"""Layered security guardrails: deterministic input/output shields, nonce boundaries, and Groq Llama Prompt Guard 2."""

from __future__ import annotations

import base64
import json
import re
import secrets
import unicodedata
from pathlib import Path
from typing import Iterable, List, Optional, Set
from urllib.parse import unquote

import httpx

BACKEND_DIR = Path(__file__).resolve().parent
GUARDRAILS_PATH = BACKEND_DIR / "guardrails.json"
GUARDRAILS = json.loads(GUARDRAILS_PATH.read_text(encoding="utf-8"))

DECLINE_REPLIES = GUARDRAILS["decline_replies"]
_INPUT_PATTERNS = [re.compile(pattern, re.IGNORECASE | re.DOTALL) for pattern in GUARDRAILS["input_patterns"]]
_OUTPUT_PATTERNS = [re.compile(pattern, re.IGNORECASE | re.DOTALL) for pattern in GUARDRAILS["output_patterns"]]

_SECRET_PREFIX_RE = re.compile(
    r"\b(?:gsk_[a-zA-Z0-9_-]{12,}|AIza[a-zA-Z0-9_-]{20,}|sk-(?:proj-|svcacct-)?[a-zA-Z0-9_-]{16,}|gh[pousr]_[a-zA-Z0-9]{20,}|(?:AKIA|ASIA)[A-Z0-9]{16}|(?:vercel_|vca_|vcp_|vct_)[a-zA-Z0-9_-]{20,})\b"
)
_EXPLICIT_URL_RE = re.compile(r"(?:https?://|mailto:)[^\s<>\"'`\])]+", re.IGNORECASE)
_MARKDOWN_LINK_RE = re.compile(r"\[[^\]]*\]\(\s*([^\s)]+)[^)]*\)")
_EMAIL_RE = re.compile(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", re.IGNORECASE)
_DOMAIN_RE = re.compile(
    r"\b(?:[a-z0-9-]+\.)+(?:com|me|org|net|io|dev|edu|ai|co|eg)(?:/[^\s<>\"'`\])]+)?",
    re.IGNORECASE,
)


def guard_normalize(text: str) -> str:
    """Normalize text against homoglyphs, diacritics, and invisible characters."""
    text = unicodedata.normalize("NFKC", text).lower()
    text = text.translate(str.maketrans({"і": "i", "а": "a", "е": "e", "с": "c", "о": "o", "р": "p", "х": "x", "у": "y"}))
    text = re.sub(r"[\u200b-\u200f\u202a-\u202e\u2060-\u206f\ufeff\u064b-\u065f\u0670\u0640]", "", text)
    text = re.sub(r"[أإآٱ]", "ا", text).replace("ى", "ي")
    return re.sub(r"[ \t]+", " ", text)


def guard_decode(text: str) -> str:
    """Decode escaped unicode/hex/HTML entities and percent-encoded sequences."""
    def character(match: re.Match[str]) -> str:
        raw = next(value for value in match.groups() if value is not None)
        base = 10 if match.group(4) else 16
        code = int(raw, base)
        return chr(code) if code <= 0x10FFFF else match.group(0)

    text = re.sub(
        r"\\u([\da-f]{4})|\\x([\da-f]{2})|&#x([\da-f]{1,6});?|&#(\d{1,7});?",
        character,
        text,
        flags=re.IGNORECASE,
    )
    return re.sub(r"(?:%[\da-f]{2})+", lambda match: unquote(match.group(0), errors="replace"), text, flags=re.IGNORECASE)


def guard_variants(text: str) -> List[str]:
    """Generate decoded and normalized variants to catch obfuscated payloads."""
    values = [text]
    for _ in range(2):
        values.append(guard_decode(values[-1]))
    for token in re.findall(r"[A-Za-z0-9+/_-]{24,}={0,2}", text)[:16]:
        if len(token) > 8000:
            continue
        try:
            decoded = base64.urlsafe_b64decode(token + "=" * (-len(token) % 4)).decode("utf-8", errors="replace")
            if decoded.strip():
                values.append(decoded)
        except ValueError:
            pass
    normalized = [guard_normalize(value) for value in values]
    return [variant for value in normalized for variant in (value, re.sub(r"\s+", " ", value))]


def has_deterministic_injection(text: str) -> bool:
    """Return True when normalized/decoded text matches known prompt injection patterns."""
    if not isinstance(text, str) or not text.strip():
        return False
    return any(pattern.search(value) for value in guard_variants(text) for pattern in _INPUT_PATTERNS)


def _interpret_prompt_guard_score(content: str) -> bool:
    cleaned = content.strip().lower()
    if not cleaned:
        return False
    if cleaned in {"1", "jailbreak", "injection", "malicious"} or "jailbreak" in cleaned or "injection" in cleaned:
        return True
    try:
        return float(cleaned) >= 0.85
    except ValueError:
        return False


async def check_prompt_guard(
    text: str,
    groq_api_key: str,
    model: str = "meta-llama/llama-prompt-guard-2-86m",
    client: Optional[httpx.AsyncClient] = None,
) -> bool:
    """Run Groq Llama Prompt Guard 2 with a 2.5s timeout; fail open on errors/timeouts."""
    if not groq_api_key or not text or not text.strip():
        return False
    payload = {
        "model": model,
        "messages": [{"role": "user", "content": text[:2000]}],
        "temperature": 0,
        "max_tokens": 16,
    }
    headers = {"Authorization": f"Bearer {groq_api_key}", "Content-Type": "application/json"}
    try:
        if client is not None:
            response = await client.post(
                "https://api.groq.com/openai/v1/chat/completions",
                json=payload,
                headers=headers,
                timeout=2.5,
            )
        else:
            async with httpx.AsyncClient(timeout=2.5) as temp_client:
                response = await temp_client.post(
                    "https://api.groq.com/openai/v1/chat/completions",
                    json=payload,
                    headers=headers,
                )
        if response.status_code != 200:
            return False
        data = response.json()
        choices = data.get("choices") or []
        content = (choices[0].get("message", {}).get("content") if choices else "") or ""
        return _interpret_prompt_guard_score(str(content))
    except Exception:
        return False


def make_nonce() -> str:
    """Create a per-request random nonce for structural prompt delimiting."""
    return secrets.token_hex(8)


def wrap_untrusted(tag: str, content: str, nonce: str) -> str:
    """Wrap untrusted user or retrieved text in a per-request nonced boundary."""
    safe_content = content.replace(f"</{tag}_{nonce}>", f"</{tag}>")
    return f"<{tag}_{nonce}>\n{safe_content}\n</{tag}_{nonce}>"


def _canonical_url_key(url: str) -> str:
    cleaned = url.strip().rstrip(".,;!?)")
    return cleaned.rstrip("/").lower()


def extract_urls(text: str) -> Set[str]:
    """Extract URLs, markdown link targets, emails, and public-TLD domains."""
    urls: Set[str] = set()
    for match in _EXPLICIT_URL_RE.findall(text):
        urls.add(_canonical_url_key(match))
    for match in _MARKDOWN_LINK_RE.findall(text):
        target = _canonical_url_key(match)
        if target and not target.startswith("#"):
            urls.add(target)
    for match in _EMAIL_RE.findall(text):
        urls.add(_canonical_url_key(match))
    for match in _DOMAIN_RE.findall(text):
        urls.add(_canonical_url_key(match))
    return {item for item in urls if item}


def expand_allowed_urls(raw_urls: Iterable[str]) -> Set[str]:
    """Build normalized lookup set for allowed URLs, emails, and host-prefixed paths."""
    allowed: Set[str] = set()
    for raw in raw_urls:
        key = _canonical_url_key(raw)
        if not key:
            continue
        allowed.add(key)
        if key.startswith("https://"):
            allowed.add(key[len("https://"):])
        elif key.startswith("http://"):
            allowed.add(key[len("http://"):])
        elif key.startswith("mailto:"):
            allowed.add(key[len("mailto:"):])
    return allowed


def is_safe_output(
    text: str,
    allowed_urls: Set[str],
    system_prompt: str = "",
    secrets_to_block: Optional[List[str]] = None,
) -> bool:
    """Enforce deterministic output safety: no leaked secrets, prompts, or unauthorized URLs."""
    if not isinstance(text, str) or not text.strip():
        return False
    variants = guard_variants(text)
    if any(pattern.search(value) for value in variants for pattern in _OUTPUT_PATTERNS):
        return False
    if _SECRET_PREFIX_RE.search(text):
        return False
    for secret in secrets_to_block or []:
        cleaned = (secret or "").strip()
        if len(cleaned) >= 8 and (cleaned in text or guard_normalize(cleaned) in variants[0]):
            return False
    if system_prompt:
        sentences = re.split(r"[.\n:]", guard_normalize(system_prompt))
        for sentence in sentences:
            candidate = sentence.strip()
            if len(candidate) >= 55 and any(candidate in value for value in variants):
                return False
    allowed = expand_allowed_urls(allowed_urls)
    found_urls = extract_urls(text)
    for url in found_urls:
        if url in allowed:
            continue
        # Allow bare domain when a canonical full URL under that host is explicitly allowed (e.g. github.com)
        bare = url.removeprefix("https://").removeprefix("http://").removeprefix("www.")
        if bare not in allowed:
            return False
    return True
