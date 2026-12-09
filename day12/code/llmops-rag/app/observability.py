"""Observability: Prometheus metrics, Langfuse traces (optional) and a JSON audit trail."""

from __future__ import annotations

import hashlib
import json
import logging
import sys
import time
from typing import Any

from prometheus_client import Counter, Histogram

from app.settings import Settings

REQUESTS = Counter("rag_requests_total", "HTTP requests", ["endpoint", "status"])
LATENCY = Histogram(
    "rag_request_latency_seconds",
    "End-to-end latency of /chat",
    buckets=(0.05, 0.1, 0.25, 0.5, 1, 2, 5, 10, 30),
)
STAGE_LATENCY = Histogram(
    "rag_stage_latency_seconds", "Latency per pipeline stage", ["stage"],
    buckets=(0.005, 0.01, 0.05, 0.1, 0.25, 0.5, 1, 2, 5, 10),
)
TOKENS = Counter("rag_llm_tokens_total", "LLM tokens used", ["type"])
GUARDRAIL_BLOCKS = Counter("rag_guardrail_blocks_total", "Requests blocked by guardrails", ["reason"])
RETRIEVAL_SCORE = Histogram(
    "rag_top_retrieval_score", "Top-1 similarity score per request",
    buckets=(0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0),
)

log = logging.getLogger("llmops.app")
audit_log = logging.getLogger("llmops.audit")


def setup_logging(settings: Settings) -> None:
    """Structured audit lines go to a file if AUDIT_LOG_PATH is set, otherwise to stdout."""
    if audit_log.handlers:
        return
    handler: logging.Handler
    if settings.audit_log_path:
        from pathlib import Path

        Path(settings.audit_log_path).parent.mkdir(parents=True, exist_ok=True)
        handler = logging.FileHandler(settings.audit_log_path)
    else:
        handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(logging.Formatter("%(message)s"))
    audit_log.addHandler(handler)
    audit_log.setLevel(logging.INFO)
    audit_log.propagate = False


def audit(event: dict[str, Any]) -> None:
    """Write one audit record. Raw questions are never stored: only a hash and length."""
    event = {"ts": round(time.time(), 3), **event}
    audit_log.info(json.dumps(event, default=str))


def fingerprint(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()[:16]


class Tracer:
    """Thin Langfuse wrapper (SDK v2). Disabled when keys are missing; never breaks a request."""

    def __init__(self, settings: Settings):
        self.client = None
        if settings.langfuse_public_key and settings.langfuse_secret_key and settings.langfuse_host:
            try:
                from langfuse import Langfuse

                self.client = Langfuse(
                    public_key=settings.langfuse_public_key,
                    secret_key=settings.langfuse_secret_key,
                    host=settings.langfuse_host,
                )
            except Exception as exc:  # noqa: BLE001
                log.warning("Langfuse disabled: %s", exc)

    def record(self, *, request_id: str, question: str, answer: str, user_id: str | None,
               hits: list[dict], messages: list[dict], model: str, usage: dict[str, int],
               prompt_versions: dict[str, str], latency_s: float) -> None:
        if not self.client:
            return
        try:
            trace = self.client.trace(
                id=request_id, name="rag-chat", user_id=user_id, input=question, output=answer,
                metadata={"prompt_versions": prompt_versions, "latency_s": latency_s},
            )
            trace.span(name="retrieve", input=question, output=hits)
            trace.generation(name="llm", model=model, input=messages, output=answer,
                             usage={"input": usage["prompt"], "output": usage["completion"]})
            self.client.flush()
        except Exception as exc:  # noqa: BLE001
            log.warning("Langfuse trace failed: %s", exc)
