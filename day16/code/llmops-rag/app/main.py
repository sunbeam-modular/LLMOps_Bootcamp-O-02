"""FastAPI application: /health, /ready, /ingest, /chat, /prompts, /metrics."""

from __future__ import annotations

import time
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, Header, HTTPException, Request
from prometheus_client import make_asgi_app
from pydantic import BaseModel, Field

from app import __version__
from app.observability import REQUESTS, setup_logging
from app.rag import GuardrailError, RagService
from app.settings import get_settings, load_app_config


class ChatRequest(BaseModel):
    question: str = Field(..., min_length=1, max_length=8000)
    user_id: str | None = None


class Source(BaseModel):
    text: str
    source: str
    score: float


class ChatResponse(BaseModel):
    answer: str
    sources: list[Source]
    request_id: str
    latency_s: float
    model: str
    prompt_versions: dict[str, str]
    usage: dict[str, int]
    guardrail_flags: list[str]


class IngestRequest(BaseModel):
    path: str | None = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()
    setup_logging(settings)
    app.state.rag = RagService(settings, load_app_config(settings.app_config_path))
    yield


app = FastAPI(title="llmops-rag", version=__version__, lifespan=lifespan)
app.mount("/metrics", make_asgi_app())


def require_api_key(x_api_key: str | None = Header(default=None)) -> None:
    expected = get_settings().api_key
    if expected and x_api_key != expected:
        raise HTTPException(status_code=401, detail="invalid or missing X-API-Key")


@app.middleware("http")
async def request_metrics(request: Request, call_next):
    start = time.perf_counter()
    response = await call_next(request)
    if not request.url.path.startswith("/metrics"):
        REQUESTS.labels(request.url.path, str(response.status_code)).inc()
    response.headers["X-Process-Time"] = f"{time.perf_counter() - start:.4f}"
    return response


@app.get("/health")
def health() -> dict:
    """Liveness: the process is up. Used by Docker HEALTHCHECK and the Kubernetes liveness probe."""
    return {"status": "ok", "version": __version__}


@app.get("/ready")
def ready(request: Request) -> dict:
    """Readiness: dependencies are reachable. Used by the Kubernetes readiness probe."""
    rag: RagService = request.app.state.rag
    if not rag.store.healthy():
        raise HTTPException(status_code=503, detail="vector store unreachable")
    return {"status": "ready", "documents_indexed": rag.store.count()}


@app.get("/prompts")
def list_prompts(request: Request) -> dict:
    rag: RagService = request.app.state.rag
    return {"active": rag.config.prompt_versions, "available": rag.prompts.list()}


@app.post("/ingest", dependencies=[Depends(require_api_key)])
def ingest(request: Request, body: IngestRequest | None = None) -> dict:
    rag: RagService = request.app.state.rag
    return rag.ingest_directory(body.path if body else None)


@app.post("/chat", response_model=ChatResponse, dependencies=[Depends(require_api_key)])
def chat(request: Request, body: ChatRequest) -> ChatResponse:
    rag: RagService = request.app.state.rag
    try:
        result = rag.answer(body.question, body.user_id)
    except GuardrailError as exc:
        raise HTTPException(status_code=400, detail={"blocked": True, "reasons": exc.reasons}) from exc
    return ChatResponse(
        answer=result.answer,
        sources=[Source(**s) for s in result.sources],
        request_id=result.request_id,
        latency_s=result.latency_s,
        model=result.model,
        prompt_versions=result.prompt_versions,
        usage=result.usage,
        guardrail_flags=result.guardrail_flags,
    )
