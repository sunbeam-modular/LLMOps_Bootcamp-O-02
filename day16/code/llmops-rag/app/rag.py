"""The RAG pipeline: chunk, ingest, retrieve, answer."""

from __future__ import annotations

import time
import uuid
from dataclasses import dataclass, field
from pathlib import Path

from app import guardrails
from app.embeddings import Embedder
from app.llm import LLMClient
from app.observability import (
    GUARDRAIL_BLOCKS,
    LATENCY,
    RETRIEVAL_SCORE,
    STAGE_LATENCY,
    TOKENS,
    Tracer,
    audit,
    fingerprint,
)
from app.prompts import PromptRegistry
from app.settings import AppConfig, Settings
from app.vectorstore import VectorStore

SUPPORTED = {".md", ".txt"}


def chunk_text(text: str, size: int, overlap: int) -> list[str]:
    """Split on whitespace into chunks of about `size` characters with `overlap` characters shared."""
    if size <= 0:
        raise ValueError("chunk size must be positive")
    if overlap >= size:
        raise ValueError("overlap must be smaller than chunk size")
    words = text.split()
    chunks: list[str] = []
    current: list[str] = []
    length = 0
    for word in words:
        if length + len(word) + 1 > size and current:
            chunks.append(" ".join(current))
            tail: list[str] = []
            tail_len = 0
            for w in reversed(current):
                if tail_len + len(w) + 1 > overlap:
                    break
                tail.insert(0, w)
                tail_len += len(w) + 1
            current, length = tail, tail_len
        current.append(word)
        length += len(word) + 1
    if current:
        chunks.append(" ".join(current))
    return chunks


class GuardrailError(Exception):
    def __init__(self, reasons: list[str]):
        super().__init__(",".join(reasons))
        self.reasons = reasons


@dataclass
class ChatResult:
    answer: str
    sources: list[dict]
    request_id: str
    latency_s: float
    model: str
    prompt_versions: dict[str, str]
    usage: dict[str, int] = field(default_factory=dict)
    guardrail_flags: list[str] = field(default_factory=list)


class RagService:
    def __init__(self, settings: Settings, config: AppConfig):
        self.settings = settings
        self.config = config
        self.embedder = Embedder(settings)
        self.llm = LLMClient(settings)
        self.store = VectorStore(settings.qdrant_url, settings.qdrant_collection)
        self.prompts = PromptRegistry(settings.prompts_dir)
        self.tracer = Tracer(settings)

    # ---------- ingestion ----------
    def ingest_directory(self, directory: str | Path | None = None) -> dict:
        root = Path(directory or self.settings.docs_dir)
        files = sorted(p for p in root.rglob("*") if p.suffix.lower() in SUPPORTED)
        chunks: list[dict] = []
        for path in files:
            text = path.read_text(encoding="utf-8", errors="ignore")
            for i, piece in enumerate(
                chunk_text(text, self.config.chunk_size, self.config.chunk_overlap)
            ):
                chunks.append({"text": piece, "source": str(path.relative_to(root)), "index": i})
        if not chunks:
            return {"files": 0, "chunks": 0}
        vectors = self.embedder.embed([c["text"] for c in chunks])
        self.store.ensure_collection(len(vectors[0]))
        # Replace, do not merge: drop old chunks of these files first so a changed chunk size leaves none behind.
        self.store.delete_sources(sorted({c["source"] for c in chunks}))
        self.store.upsert(chunks, vectors)
        return {"files": len(files), "chunks": len(chunks), "total_in_store": self.store.count()}

    # ---------- retrieval ----------
    def retrieve(self, question: str) -> list[dict]:
        t0 = time.perf_counter()
        vector = self.embedder.embed_one(question)
        hits = self.store.search(vector, self.config.top_k)
        STAGE_LATENCY.labels("retrieve").observe(time.perf_counter() - t0)
        return [
            {"text": h.text, "source": h.source, "score": round(h.score, 4)}
            for h in hits
            if h.score >= self.config.min_score
        ]

    # ---------- answering ----------
    def answer(self, question: str, user_id: str | None = None) -> ChatResult:
        request_id = uuid.uuid4().hex
        start = time.perf_counter()
        cfg = self.config

        verdict = guardrails.check_input(
            question, cfg.max_question_chars, cfg.block_prompt_injection
        )
        if not verdict.ok:
            for reason in verdict.reasons:
                GUARDRAIL_BLOCKS.labels(reason).inc()
            audit({"event": "blocked", "request_id": request_id, "user": fingerprint(user_id or "anon"),
                   "q_hash": fingerprint(question), "q_len": len(question), "reasons": verdict.reasons})
            raise GuardrailError(verdict.reasons)

        hits = self.retrieve(question)
        top_score = hits[0]["score"] if hits else 0.0
        RETRIEVAL_SCORE.observe(top_score)

        context = "\n".join(f"[{i}] {h['text']}" for i, h in enumerate(hits, start=1))
        system = self.prompts.get("system", cfg.prompt_versions["system"])
        user = self.prompts.get("rag_answer", cfg.prompt_versions["rag_answer"])
        messages = [
            {"role": "system", "content": system.render()},
            {"role": "user", "content": user.render(context=context or "(no context found)",
                                                    question=question)},
        ]

        t1 = time.perf_counter()
        result = self.llm.chat(messages, cfg.temperature, cfg.max_tokens)
        STAGE_LATENCY.labels("llm").observe(time.perf_counter() - t1)
        TOKENS.labels("prompt").inc(result.prompt_tokens)
        TOKENS.labels("completion").inc(result.completion_tokens)

        out = guardrails.check_output(result.text, cfg.redact_pii_in_output)
        for reason in out.reasons:
            GUARDRAIL_BLOCKS.labels(reason).inc()

        latency = time.perf_counter() - start
        LATENCY.observe(latency)
        usage = {"prompt": result.prompt_tokens, "completion": result.completion_tokens}
        audit({"event": "chat", "request_id": request_id, "user": fingerprint(user_id or "anon"),
               "q_hash": fingerprint(question), "q_len": len(question), "answer_len": len(out.text),
               "top_score": top_score, "sources": [h["source"] for h in hits], "model": result.model,
               "prompt_versions": cfg.prompt_versions, "guardrail_flags": out.reasons,
               "latency_s": round(latency, 4), **{f"tokens_{k}": v for k, v in usage.items()}})
        self.tracer.record(request_id=request_id, question=question, answer=out.text, user_id=user_id,
                           hits=hits, messages=messages, model=result.model, usage=usage,
                           prompt_versions=cfg.prompt_versions, latency_s=latency)
        return ChatResult(
            answer=out.text, sources=hits, request_id=request_id, latency_s=round(latency, 4),
            model=result.model, prompt_versions=cfg.prompt_versions, usage=usage,
            guardrail_flags=out.reasons,
        )
