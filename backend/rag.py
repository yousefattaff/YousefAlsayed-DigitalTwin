"""Always-on Core Profile Card + Hybrid Multilingual RAG (Gemini embeddings + ChromaDB + Arabic-aware BM25 + RRF)."""

from __future__ import annotations

import hashlib
import math
import os
import re
import threading
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import chromadb
import httpx

from security import extract_urls, guard_normalize, has_deterministic_injection

BACKEND_DIR = Path(__file__).resolve().parent


def resolve_content_dir(raw: Optional[str] = None) -> Path:
    value = (raw or os.getenv("CONTENT_DIR") or "").strip()
    if value:
        candidate = Path(value)
        return candidate if candidate.is_absolute() else (BACKEND_DIR / candidate).resolve()
    parent_content = (BACKEND_DIR.parent / "content").resolve()
    if parent_content.is_dir():
        return parent_content
    return (BACKEND_DIR / "content").resolve()


def resolve_chroma_dir(raw: Optional[str] = None) -> Path:
    value = (raw or os.getenv("CHROMA_DIR") or ".chroma").strip()
    candidate = Path(value)
    return candidate if candidate.is_absolute() else (BACKEND_DIR / candidate).resolve()


_ARABIC_PREFIXES = ("وال", "بال", "كال", "فال", "لل", "ال")
_ARABIC_SINGLE_PREFIXES = ("و", "ب", "ل", "ف", "ك")

_ARABIC_QUERY_EXPANSIONS: List[Tuple[re.Pattern[str], str]] = [
    (re.compile(r"شغل|خبره|خبرت|خبرات|شركه|الشركه|وظيف|تشتغل|بتشتغل|شغال|اشتغل"), "experience arche robotics ischool outlier work role"),
    (re.compile(r"شهاد|شهاده|شهادات|كورسات|كورس|سيرتيفيكيت|معتمد"), "certifications aws certified ai practitioner proficient github machine learning cs50 docker"),
    (re.compile(r"مشاريع|مشروع|بروجيكت|بنيت|عملت|تطبيق"), "projects r2 waiter crewai sdr rag scout account crm atmega32"),
    (re.compile(r"تخرج|التخرج|روبوت|الروبوت|جراديويشن|مست|هاردوير"), "graduation project r2 waiter ros2 lidar realsense jetson nano must"),
    (re.compile(r"سنك|عمرك|مواليد|ميلاد|اتولدت|ولدت|كام سنه|تاريخ ميلاد"), "age 26 born august 17 2000 birthday personal"),
    (re.compile(r"تواصل|ايميل|تليفون|موبايل|رقم|لينكدان|جيتهاب|سي في|ريزومي"), "contact email linkedin github resume pdf phone"),
    (re.compile(r"مهارات|ادوات|تقنيات|ستاك|برمجه|لغات|بايثون|بتستخدم|بتعرف"), "skills python fastapi langchain langgraph crewai aws lambda dynamodb mcp chromadb pytorch"),
    (re.compile(r"تعليم|جامعه|كليه|دراسه|بكالوريوس|جيش|عسكريه|تجنيد"), "education must mechatronics military service army authority"),
    (re.compile(r"تحب|رياضه|كوره|انمي|هوايات|فراغ"), "personal football anime hobbies"),
]


def tokenize_multilingual(text: str) -> List[str]:
    """Normalize English + Arabic text into tokens, adding de-prefixed Arabic stems for better recall."""
    normalized = guard_normalize(text).replace("ة", "ه")
    raw_tokens = re.findall(r"[a-z0-9_+#.-]+|[\u0621-\u064a0-9]+", normalized)
    tokens: List[str] = []
    for tok in raw_tokens:
        cleaned = tok.strip("._-")
        if len(cleaned) < 2:
            continue
        tokens.append(cleaned)
        # Split dashed English terms like r2-waiter or multi-agent
        if "-" in cleaned:
            for part in cleaned.split("-"):
                if len(part) >= 2:
                    tokens.append(part)
        # Strip common Arabic clitics while keeping original normalized token
        if any("\u0621" <= ch <= "\u064a" for ch in cleaned) and len(cleaned) >= 4:
            for prefix in _ARABIC_PREFIXES:
                if cleaned.startswith(prefix) and len(cleaned) - len(prefix) >= 3:
                    tokens.append(cleaned[len(prefix):])
                    break
            else:
                for prefix in _ARABIC_SINGLE_PREFIXES:
                    if cleaned.startswith(prefix) and len(cleaned) - 1 >= 3:
                        tokens.append(cleaned[1:])
                        break
    return tokens


def expand_arabic_query(query: str) -> str:
    """Append high-signal English portfolio anchors for common Arabic concepts."""
    norm = guard_normalize(query).replace("ة", "ه")
    expansions = [terms for pattern, terms in _ARABIC_QUERY_EXPANSIONS if pattern.search(norm)]
    if not expansions:
        return query
    return f"{query}\n{' '.join(expansions)}"


def _strip_frontmatter(raw_text: str) -> Tuple[Dict[str, str], str]:
    normalized = raw_text.replace("\r\n", "\n")
    meta: Dict[str, str] = {}
    if normalized.startswith("---\n"):
        end = normalized.find("\n---\n", 4)
        if end != -1:
            header = normalized[4:end]
            for line in header.splitlines():
                match = re.match(r"^([A-Za-z0-9_-]+):\s*(.+?)\s*$", line)
                if match:
                    meta[match.group(1).lower()] = match.group(2).strip().strip("\"'")
            return meta, normalized[end + 5:].strip()
    return meta, normalized.strip()


def _split_sections(body: str, default_title: str) -> List[Tuple[str, str]]:
    sections: List[Tuple[str, str]] = []
    current_section = default_title
    buffer: List[str] = []
    for line in body.splitlines():
        heading = re.match(r"^#{1,6}\s+(.+?)\s*$", line)
        if heading:
            content = "\n".join(buffer).strip()
            if content:
                sections.append((current_section, content))
            current_section = heading.group(1)[:160]
            buffer = []
        else:
            buffer.append(line)
    tail = "\n".join(buffer).strip()
    if tail:
        sections.append((current_section, tail))
    return sections


def _bounded_chunks(text: str, max_chars: int = 800, overlap: int = 120) -> List[str]:
    clean = text.strip()
    if not clean:
        return []
    if len(clean) <= max_chars:
        return [clean]
    chunks: List[str] = []
    start = 0
    while start < len(clean):
        end = min(len(clean), start + max_chars)
        if end < len(clean):
            para = clean.rfind("\n\n", start + 250, end)
            nl = clean.rfind("\n", start + 250, end)
            space = clean.rfind(" ", start + 250, end)
            split_at = para if para > start else (nl if nl > start else (space if space > start else end))
            end = split_at
        piece = clean[start:end].strip()
        if piece:
            chunks.append(piece)
        if end >= len(clean):
            break
        start = max(start + 1, end - overlap)
    return chunks


@dataclass
class KnowledgeChunk:
    chunk_id: str
    source: str
    title: str
    section: str
    category: str
    text: str
    content_hash: str


class BM25Index:
    """Pure-Python Arabic-aware BM25 scorer over KnowledgeChunks."""

    def __init__(self, chunks: List[KnowledgeChunk], k1: float = 1.5, b: float = 0.75):
        self.chunks = chunks
        self.k1 = k1
        self.b = b
        self.doc_tokens: List[Counter[str]] = []
        self.doc_lengths: List[int] = []
        self.df: Counter[str] = Counter()

        for chunk in chunks:
            full = f"{chunk.title} {chunk.section} {chunk.source} {chunk.text}"
            toks = tokenize_multilingual(full)
            counts = Counter(toks)
            self.doc_tokens.append(counts)
            self.doc_lengths.append(len(toks))
            for term in counts.keys():
                self.df[term] += 1

        self.n_docs = len(chunks)
        self.avg_len = (sum(self.doc_lengths) / self.n_docs) if self.n_docs else 1.0

    def search(self, query: str, top_k: int = 15) -> List[Tuple[int, float]]:
        if not self.n_docs:
            return []
        expanded = expand_arabic_query(query)
        q_tokens = tokenize_multilingual(expanded)
        if not q_tokens:
            return []

        scores: List[Tuple[int, float]] = []
        for idx, counts in enumerate(self.doc_tokens):
            dl = self.doc_lengths[idx] or 1
            score = 0.0
            for term in q_tokens:
                tf = counts.get(term, 0)
                if not tf:
                    continue
                df = self.df.get(term, 0)
                idf = math.log(1.0 + (self.n_docs - df + 0.5) / (df + 0.5))
                denom = tf + self.k1 * (1.0 - self.b + self.b * (dl / self.avg_len))
                score += idf * (tf * (self.k1 + 1.0)) / denom
            if score > 0.0:
                scores.append((idx, score))
        scores.sort(key=lambda item: item[1], reverse=True)
        return scores[:top_k]


class PortfolioKnowledgeBase:
    """Loads canonical portfolio Markdown, builds Core Profile Card, and serves Hybrid RAG."""

    DEFAULT_ALLOWED_URLS = {
        "https://yousefalsayed.me",
        "https://yousefalsayed.me/resume.pdf",
        "https://github.com/yousefattaff",
        "https://www.linkedin.com/in/yousef-alsayed-abdelfattah",
        "mailto:yousefabuelkhear@gmail.com",
        "yousefabuelkhear@gmail.com",
    }

    def __init__(self, content_dir: Optional[Path] = None, chroma_dir: Optional[Path] = None):
        self.content_dir = resolve_content_dir(str(content_dir) if content_dir else None)
        self.chroma_dir = resolve_chroma_dir(str(chroma_dir) if chroma_dir else None)
        self._lock = threading.RLock()
        self.chunks: List[KnowledgeChunk] = []
        self.chunk_by_id: Dict[str, KnowledgeChunk] = {}
        self.bm25 = BM25Index([])
        self.core_profile_card: str = ""
        self.allowed_urls: set[str] = set(self.DEFAULT_ALLOWED_URLS)
        self.collection = None
        self._synced_embeddings_key: Optional[str] = None
        self.reload()

    def _init_chroma(self):
        if self.collection is not None:
            return self.collection
        try:
            self.chroma_dir.mkdir(parents=True, exist_ok=True)
            client = chromadb.PersistentClient(path=str(self.chroma_dir))
            self.collection = client.get_or_create_collection(
                name="portfolio_twin_v2_768",
                metadata={"hnsw:space": "cosine"},
            )
        except Exception:
            self.collection = None
        return self.collection

    def reload(self) -> int:
        with self._lock:
            chunks: List[KnowledgeChunk] = []
            allowed_urls = set(self.DEFAULT_ALLOWED_URLS)
            docs_by_source: Dict[str, Tuple[str, List[Tuple[str, str]]]] = {}

            if self.content_dir.is_dir():
                for path in sorted(self.content_dir.rglob("*.md")):
                    if path.name.lower() == "readme.md":
                        continue
                    relative = path.relative_to(self.content_dir).as_posix()
                    raw = path.read_text(encoding="utf-8")
                    if has_deterministic_injection(raw):
                        continue
                    allowed_urls.update(extract_urls(raw))
                    meta, body = _strip_frontmatter(raw)
                    title = meta.get("title") or path.stem.replace("-", " ").title()
                    category = relative.split("/", 1)[0] if "/" in relative else path.stem
                    sections = _split_sections(body, title)
                    docs_by_source[relative] = (title, sections)

                    chunk_num = 0
                    for section_name, section_body in sections:
                        for piece in _bounded_chunks(section_body):
                            formatted = f"[{title} — {section_name}]\n{piece}"
                            cid = f"{relative}:{chunk_num}"
                            chash = hashlib.sha256(formatted.encode("utf-8")).hexdigest()[:24]
                            chunks.append(
                                KnowledgeChunk(
                                    chunk_id=cid,
                                    source=relative,
                                    title=title,
                                    section=section_name,
                                    category=category,
                                    text=formatted,
                                    content_hash=chash,
                                )
                            )
                            chunk_num += 1

            self.chunks = chunks
            self.chunk_by_id = {c.chunk_id: c for c in chunks}
            self.bm25 = BM25Index(chunks)
            self.allowed_urls = allowed_urls
            self.core_profile_card = self._build_core_profile(docs_by_source)
            self._synced_embeddings_key = None
            return len(chunks)

    def _build_core_profile(self, docs_by_source: Dict[str, Tuple[str, List[Tuple[str, str]]]]) -> str:
        lines: List[str] = ["CORE PROFILE CARD (Verified Facts about Yousef Alsayed):"]

        # 1. English factual sections from digital-twin.md (skip duplicate (ar) sections to keep token budget compact)
        dt_entry = docs_by_source.get("digital-twin.md")
        if dt_entry:
            for section_name, section_body in dt_entry[1]:
                if section_name.endswith("(ar)"):
                    continue
                lines.append(f"## {section_name}\n{section_body.strip()}")

        # 2. Key milestones from certifications-and-learning.md & achievements.md
        cert_entry = docs_by_source.get("certifications-and-learning.md")
        if cert_entry:
            eng = [
                f"- {sec}: {body.strip()}"
                for sec, body in cert_entry[1]
                if "(ar)" not in sec and not re.search(r"[\u0600-\u06ff]", sec)
            ]
            if eng:
                lines.append("## Verified Learning Milestones\n" + "\n".join(eng))

        ach_entry = docs_by_source.get("achievements.md")
        if ach_entry:
            for sec, body in ach_entry[1]:
                if sec == "Graduation project and engineering achievement":
                    lines.append(f"## Graduation Achievement\n{body.strip()}")
                    break

        # 3. Compact 1-line project index for every project markdown
        project_lines: List[str] = []
        for source in sorted(docs_by_source):
            if not source.startswith("projects/"):
                continue
            title, sections = docs_by_source[source]
            first_body = sections[0][1] if sections else ""
            first_line = " ".join(first_body.split())[:220]
            project_lines.append(f"- {title} ({source}): {first_line}")
        if project_lines:
            lines.append("## Documented Projects Index\n" + "\n".join(project_lines))

        card = "\n\n".join(lines)
        return card[:7500]

    async def _gemini_batch_embed(
        self,
        texts: List[str],
        api_key: str,
        model: str = "gemini-embedding-001",
        task_type: str = "RETRIEVAL_DOCUMENT",
        client: Optional[httpx.AsyncClient] = None,
    ) -> Optional[List[List[float]]]:
        if not api_key or not texts:
            return None
        endpoint = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:batchEmbedContents?key={api_key}"
        payload = {
            "requests": [
                {
                    "model": f"models/{model}",
                    "content": {"parts": [{"text": t[:4000]}]},
                    "taskType": task_type,
                    "outputDimensionality": 768,
                }
                for t in texts
            ]
        }
        try:
            if client is not None:
                resp = await client.post(endpoint, json=payload, timeout=12.0)
            else:
                async with httpx.AsyncClient(timeout=12.0) as tmp:
                    resp = await tmp.post(endpoint, json=payload)
            if resp.status_code != 200:
                return None
            embeddings = resp.json().get("embeddings") or []
            vectors = [item.get("values") for item in embeddings if isinstance(item, dict) and item.get("values")]
            return vectors if len(vectors) == len(texts) else None
        except Exception:
            return None

    async def _gemini_query_embed(
        self,
        query: str,
        api_key: str,
        model: str = "gemini-embedding-001",
        client: Optional[httpx.AsyncClient] = None,
    ) -> Optional[List[float]]:
        if not api_key or not query.strip():
            return None
        endpoint = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:embedContent?key={api_key}"
        payload = {
            "model": f"models/{model}",
            "content": {"parts": [{"text": query[:2000]}]},
            "taskType": "RETRIEVAL_QUERY",
            "outputDimensionality": 768,
        }
        try:
            if client is not None:
                resp = await client.post(endpoint, json=payload, timeout=3.0)
            else:
                async with httpx.AsyncClient(timeout=3.0) as tmp:
                    resp = await tmp.post(endpoint, json=payload)
            if resp.status_code != 200:
                return None
            values = (resp.json().get("embedding") or {}).get("values")
            return values if isinstance(values, list) and values else None
        except Exception:
            return None

    async def ensure_dense_index(
        self,
        gemini_api_key: str,
        embedding_model: str = "gemini-embedding-001",
        client: Optional[httpx.AsyncClient] = None,
    ) -> bool:
        """Incrementally embed new or changed chunks into ChromaDB using Gemini embeddings."""
        if not gemini_api_key or not self.chunks:
            return False
        fingerprint = "|".join(f"{c.chunk_id}:{c.content_hash}" for c in self.chunks)
        if self._synced_embeddings_key == fingerprint:
            return True
        collection = self._init_chroma()
        if collection is None:
            return False
        try:
            existing = collection.get(include=["metadatas"])
            existing_hashes = {
                cid: (meta or {}).get("content_hash")
                for cid, meta in zip(existing.get("ids") or [], existing.get("metadatas") or [])
            }
            stale_ids = [cid for cid in existing_hashes if cid not in self.chunk_by_id]
            if stale_ids:
                collection.delete(ids=stale_ids)

            to_embed = [c for c in self.chunks if existing_hashes.get(c.chunk_id) != c.content_hash]
            for offset in range(0, len(to_embed), 32):
                batch = to_embed[offset:offset + 32]
                vectors = await self._gemini_batch_embed(
                    [c.text for c in batch],
                    api_key=gemini_api_key,
                    model=embedding_model,
                    client=client,
                )
                if not vectors:
                    return False
                collection.upsert(
                    ids=[c.chunk_id for c in batch],
                    embeddings=vectors,
                    documents=[c.text for c in batch],
                    metadatas=[
                        {
                            "source": c.source,
                            "title": c.title,
                            "section": c.section,
                            "category": c.category,
                            "content_hash": c.content_hash,
                        }
                        for c in batch
                    ],
                )
            self._synced_embeddings_key = fingerprint
            return True
        except Exception:
            return False

    async def retrieve(
        self,
        query: str,
        top_k: int = 6,
        gemini_api_key: str = "",
        embedding_model: str = "gemini-embedding-001",
        max_context_chars: int = 6000,
        client: Optional[httpx.AsyncClient] = None,
    ) -> Tuple[str, List[Dict[str, str]]]:
        """Hybrid search (Arabic-aware BM25 + ChromaDB Gemini vectors) fused via Reciprocal Rank Fusion."""
        if not self.chunks or not query.strip():
            return "", []

        # 1. Sparse Arabic-aware BM25 ranks
        bm25_hits = self.bm25.search(query, top_k=max(15, top_k * 3))
        rrf_scores: Dict[str, float] = {}
        for rank, (idx, _) in enumerate(bm25_hits, start=1):
            cid = self.chunks[idx].chunk_id
            rrf_scores[cid] = rrf_scores.get(cid, 0.0) + 1.0 / (60.0 + rank)

        # 2. Optional dense multilingual Gemini vector search (gracefully skips if unavailable/429)
        if gemini_api_key:
            ready = await self.ensure_dense_index(gemini_api_key, embedding_model=embedding_model, client=client)
            if ready and self.collection is not None:
                qvec = await self._gemini_query_embed(query, api_key=gemini_api_key, model=embedding_model, client=client)
                if qvec:
                    try:
                        count = self.collection.count()
                        if count > 0:
                            dense = self.collection.query(
                                query_embeddings=[qvec],
                                n_results=min(max(12, top_k * 3), count),
                            )
                            dense_ids = (dense.get("ids") or [[]])[0] or []
                            for rank, cid in enumerate(dense_ids, start=1):
                                if cid in self.chunk_by_id:
                                    rrf_scores[cid] = rrf_scores.get(cid, 0.0) + 1.0 / (60.0 + rank)
                    except Exception:
                        pass

        ranked_ids = [cid for cid, _ in sorted(rrf_scores.items(), key=lambda item: item[1], reverse=True)]
        blocks: List[str] = []
        sources: List[Dict[str, str]] = []
        seen_sources: set[str] = set()
        per_source_count: Dict[str, int] = {}
        remaining = max_context_chars

        # First pass: cap at 2 chunks per source for multi-document diversity
        selected_ids: List[str] = []
        deferred_ids: List[str] = []
        for cid in ranked_ids:
            chunk = self.chunk_by_id.get(cid)
            if not chunk:
                continue
            if per_source_count.get(chunk.source, 0) < 2:
                selected_ids.append(cid)
                per_source_count[chunk.source] = per_source_count.get(chunk.source, 0) + 1
            else:
                deferred_ids.append(cid)
            if len(selected_ids) >= top_k:
                break
        if len(selected_ids) < top_k:
            selected_ids.extend(deferred_ids[: top_k - len(selected_ids)])

        for cid in selected_ids:
            chunk = self.chunk_by_id.get(cid)
            if not chunk:
                continue
            block = f"[Source: {chunk.source} | Title: {chunk.title}]\n{chunk.text}"
            if len(block) > remaining and blocks:
                break
            blocks.append(block[:remaining])
            remaining -= len(block) + 2
            if chunk.source not in seen_sources:
                seen_sources.add(chunk.source)
                sources.append({"source": chunk.source, "title": chunk.title})
            if remaining < 120:
                break

        return "\n\n".join(blocks), sources
