"""FastAPI Digital Twin API with Hybrid Multilingual RAG, Gemini -> Groq routing, and layered guardrails."""

from __future__ import annotations

import json
import os
import re
import sys
import threading
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional

import boto3
import httpx
from botocore.exceptions import ClientError
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Path as PathParameter
from fastapi.concurrency import run_in_threadpool
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, ConfigDict, Field, field_validator

BACKEND_DIR = Path(__file__).resolve().parent
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from providers import (  # noqa: E402
    ProviderError,
    build_system_prompt,
    detect_language,
    generate_reply,
    stream_text_chunks,
    system_instructions_header,
)
from rag import PortfolioKnowledgeBase  # noqa: E402
from security import (  # noqa: E402
    DECLINE_REPLIES,
    GUARDRAILS,
    check_prompt_guard,
    has_deterministic_injection,
    is_safe_output,
    make_nonce,
    wrap_untrusted,
)

load_dotenv(override=True)

MAX_MESSAGE_CHARS = 2_000
MAX_HISTORY_MESSAGES = 12
MAX_HISTORY_CHARS = 12_000
MAX_SESSION_ID_CHARS = 128
SESSION_ID_PATTERN = r"^[A-Za-z0-9_-]+$"

USE_S3 = os.getenv("USE_S3", "false").lower() == "true"
S3_BUCKET = os.getenv("S3_BUCKET", "")


def _resolve_memory_dir() -> Path:
    raw = os.getenv("MEMORY_DIR", ".memory").strip() or ".memory"
    path = Path(raw)
    return path if path.is_absolute() else (BACKEND_DIR / path).resolve()


MEMORY_DIR = _resolve_memory_dir()
s3_client = boto3.client("s3") if USE_S3 else None
_memory_lock = threading.RLock()

app = FastAPI(title="Yousef Alsayed Digital Twin API", version="2.0.0")
_raw_origins = os.getenv("CORS_ORIGINS", os.getenv("CORE_ORIGINS", "*")).split(",")
origins = [item.strip() for item in _raw_origins if item.strip()] or ["*"]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins if origins != ["*"] else ["*"],
    allow_credentials=False,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
    expose_headers=["X-Session-Id"],
)

kb = PortfolioKnowledgeBase()


class ClientHistoryEntry(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    role: str = Field(pattern=r"^(user|assistant)$")
    content: str = Field(min_length=1, max_length=MAX_MESSAGE_CHARS)


class ChatRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    message: str = Field(..., min_length=1, max_length=MAX_MESSAGE_CHARS)
    session_id: Optional[str] = Field(
        default=None, min_length=1, max_length=MAX_SESSION_ID_CHARS, pattern=SESSION_ID_PATTERN
    )
    stream: bool = False
    history: List[ClientHistoryEntry] = Field(default_factory=list, max_length=MAX_HISTORY_MESSAGES)
    topic: Optional[str] = Field(default=None, min_length=1, max_length=300)

    @field_validator("message", "topic")
    @classmethod
    def valid_text(cls, value: Optional[str]) -> Optional[str]:
        if value is not None and (
            not value.strip() or re.search(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", value)
        ):
            raise ValueError("Invalid chat text")
        return value.strip() if value is not None else value

    @field_validator("history")
    @classmethod
    def bounded_client_history(cls, value: List[ClientHistoryEntry]) -> List[ClientHistoryEntry]:
        if sum(len(item.content) for item in value) > MAX_HISTORY_CHARS:
            raise ValueError("Conversation history is too long")
        return value


class ChatResponse(BaseModel):
    response: str
    session_id: str
    topic: Optional[str] = None
    sources: List[Dict[str, str]] = Field(default_factory=list)
    provider: str = ""
    model: str = ""
    answer_mode: str = "conversational_hybrid_rag"
    reply_kind: str = "answer"
    grounding_method: str = "hybrid_rag"


def _guardrail_error(status: int = 403) -> HTTPException:
    return HTTPException(
        status_code=status,
        detail={
            "code": "guardrail",
            "error": DECLINE_REPLIES["en"],
            "error_ar": DECLINE_REPLIES["ar"],
        },
    )


def _memory_key(session_id: str) -> str:
    return f"{session_id}.json"


def load_conversation(session_id: str) -> List[Dict]:
    if USE_S3 and s3_client and S3_BUCKET:
        try:
            response = s3_client.get_object(Bucket=S3_BUCKET, Key=_memory_key(session_id))
            data = json.loads(response["Body"].read().decode("utf-8"))
            return data if isinstance(data, list) else []
        except ClientError as error:
            if error.response["Error"]["Code"] == "NoSuchKey":
                return []
            raise
    file_path = MEMORY_DIR / _memory_key(session_id)
    if file_path.exists():
        data = json.loads(file_path.read_text(encoding="utf-8"))
        return data if isinstance(data, list) else []
    return []


def save_conversation(session_id: str, messages: List[Dict]) -> None:
    if USE_S3 and s3_client and S3_BUCKET:
        s3_client.put_object(
            Bucket=S3_BUCKET,
            Key=_memory_key(session_id),
            Body=json.dumps(messages, ensure_ascii=False),
            ContentType="application/json",
        )
        return
    file_path = MEMORY_DIR / _memory_key(session_id)
    file_path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = file_path.with_name(f".{file_path.name}.{uuid.uuid4().hex}.tmp")
    try:
        tmp_path.write_text(json.dumps(messages, ensure_ascii=False, indent=2), encoding="utf-8")
        tmp_path.replace(file_path)
    finally:
        tmp_path.unlink(missing_ok=True)


def persist_exchange(session_id: str, question: str, answer: str, topic: Optional[str] = None) -> None:
    with _memory_lock:
        conversation = load_conversation(session_id)
        timestamp = datetime.now(timezone.utc).isoformat()
        conversation.extend(
            [
                {
                    "role": "user",
                    "content": question[:MAX_MESSAGE_CHARS],
                    "timestamp": timestamp,
                    "retrieval_topic": (topic or question)[:300],
                },
                {
                    "role": "assistant",
                    "content": answer,
                    "timestamp": timestamp,
                },
            ]
        )
        save_conversation(session_id, conversation[-40:])


def _bounded_history(history: List[Dict]) -> List[Dict[str, str]]:
    items: List[Dict[str, str]] = []
    remaining = MAX_HISTORY_CHARS
    for entry in reversed(history[-MAX_HISTORY_MESSAGES:]):
        if not isinstance(entry, dict) or entry.get("role") not in {"user", "assistant"}:
            continue
        content = entry.get("content")
        if not isinstance(content, str) or not content.strip() or remaining <= 0:
            continue
        trimmed = content.strip()[: min(MAX_MESSAGE_CHARS, remaining)]
        items.append({"role": entry["role"], "content": trimmed})
        remaining -= len(trimmed)
    return list(reversed(items))


async def _run_chat_turn(request: ChatRequest, client: Optional[httpx.AsyncClient] = None) -> ChatResponse:
    # 1. Deterministic input injection check across message, topic, and client history
    inputs_to_check = [request.message]
    if request.topic:
        inputs_to_check.append(request.topic)
    inputs_to_check.extend(item.content for item in request.history)
    if any(has_deterministic_injection(text) for text in inputs_to_check):
        raise _guardrail_error(403)

    groq_key = os.getenv("GROQ_API_KEY", "").strip()
    gemini_key = os.getenv("GEMINI_API_KEY", "").strip()
    guard_model = os.getenv("GROQ_GUARD_MODEL", "meta-llama/llama-prompt-guard-2-86m").strip()

    # 2. Semantic prompt-guard check (Groq Llama Prompt Guard 2, fail-open on unavailable/429)
    if await check_prompt_guard(request.message, groq_api_key=groq_key, model=guard_model, client=client):
        raise _guardrail_error(403)

    session_id = request.session_id or str(uuid.uuid4())
    stored_history = await run_in_threadpool(load_conversation, session_id)
    for item in stored_history:
        if isinstance(item, dict) and item.get("role") in {"user", "assistant"}:
            content = item.get("content")
            if isinstance(content, str) and has_deterministic_injection(content):
                raise _guardrail_error(403)

    merged_history = _bounded_history(
        stored_history if stored_history else [item.model_dump() for item in request.history]
    )

    # Build topic-enriched retrieval query for follow-ups while keeping user_query clean
    retrieval_query = request.message
    if request.topic and request.topic != request.message and len(request.message.split()) <= 8:
        retrieval_query = f"{request.topic}\n{request.message}"

    top_k = max(1, int(os.getenv("RAG_TOP_K", "6")))
    embed_model = os.getenv("GEMINI_EMBEDDING_MODEL", "gemini-embedding-001").strip()
    retrieved_context, sources = await kb.retrieve(
        retrieval_query,
        top_k=top_k,
        gemini_api_key=gemini_key,
        embedding_model=embed_model,
        client=client,
    )

    nonce = make_nonce()
    lang = detect_language(request.message)
    system_prompt = build_system_prompt(kb.core_profile_card, retrieved_context, nonce, target_language=lang)
    user_block = wrap_untrusted("user_query", request.message, nonce)

    try:
        result = await generate_reply(
            system_prompt=system_prompt,
            history=merged_history,
            user_block=user_block,
            gemini_api_key=gemini_key,
            groq_api_key=groq_key,
            client=client,
        )
    except ProviderError as error:
        raise HTTPException(status_code=error.status_code, detail={"code": error.code, "error": str(error)}) from error

    secrets_to_block = [key for key in (gemini_key, groq_key) if key]
    if not is_safe_output(
        result.text,
        allowed_urls=kb.allowed_urls,
        system_prompt=system_instructions_header(nonce, target_language=lang),
        secrets_to_block=secrets_to_block,
    ):
        safe_decline = DECLINE_REPLIES["ar"] if lang == "ar" else DECLINE_REPLIES["en"]
        return ChatResponse(
            response=safe_decline,
            session_id=session_id,
            topic=request.topic or request.message,
            sources=[],
            provider=result.provider,
            model=result.model,
            reply_kind="declined",
            grounding_method="hybrid_rag",
        )

    await run_in_threadpool(persist_exchange, session_id, request.message, result.text, request.topic)
    return ChatResponse(
        response=result.text,
        session_id=session_id,
        topic=request.topic or request.message,
        sources=sources,
        provider=result.provider,
        model=result.model,
        reply_kind="answer",
        grounding_method="hybrid_rag",
    )


@app.get("/")
async def root():
    return {
        "message": "Yousef Alsayed AI Digital Twin API",
        "version": "2.0.0",
        "memory_enabled": True,
        "storage": "S3" if USE_S3 else "local",
    }


@app.get("/health")
async def health_check():
    gemini_configured = bool(os.getenv("GEMINI_API_KEY", "").strip())
    groq_configured = bool(os.getenv("GROQ_API_KEY", "").strip())
    primary_provider = "gemini" if gemini_configured else ("groq" if groq_configured else "none")
    primary_model = (
        os.getenv("GEMINI_MODEL", "gemini-2.5-flash").strip()
        if gemini_configured
        else os.getenv("GROQ_MODEL", "qwen/qwen3-32b").strip()
    )
    return {
        "status": "healthy",
        "use_s3": USE_S3,
        "rag_documents": len(kb.chunks),
        "llm_configured": gemini_configured or groq_configured,
        "provider": primary_provider,
        "model": primary_model,
        "gemini_configured": gemini_configured,
        "groq_configured": groq_configured,
        "guardrail_policy": GUARDRAILS.get("version", 8),
        "answer_mode": "conversational_hybrid_rag",
        "grounding_method": "hybrid_rag",
    }


@app.post("/chat")
async def chat(request: ChatRequest):
    reply = await _run_chat_turn(request)
    if request.stream:
        return StreamingResponse(
            stream_text_chunks(reply.response),
            media_type="text/plain",
            headers={"X-Session-Id": reply.session_id},
        )
    return reply


@app.post("/chat/stream")
async def chat_stream(request: ChatRequest):
    reply = await _run_chat_turn(request)
    return StreamingResponse(
        stream_text_chunks(reply.response),
        media_type="text/plain",
        headers={"X-Session-Id": reply.session_id},
    )


@app.get("/conversation/{session_id}")
async def get_conversation(
    session_id: str = PathParameter(
        min_length=1, max_length=MAX_SESSION_ID_CHARS, pattern=SESSION_ID_PATTERN
    )
):
    try:
        messages = await run_in_threadpool(load_conversation, session_id)
        return {"session_id": session_id, "messages": messages}
    except Exception as error:
        raise HTTPException(status_code=500, detail="Conversation history is temporarily unavailable.") from error


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=int(os.getenv("PORT", "8000")))
