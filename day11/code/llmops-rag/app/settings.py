"""Configuration: secrets and endpoints from the environment, tunables from config/app.yaml."""

from __future__ import annotations

from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path
from typing import Any

import yaml
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Environment-driven settings (12-factor). Nothing secret lives in the image."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    llm_base_url: str = "http://localhost:4000/v1"
    llm_api_key: str = "sk-local-dev"
    llm_model: str = "chat-default"
    embedding_model: str = "embed-default"
    use_fake_models: bool = False

    qdrant_url: str = "http://localhost:6333"
    qdrant_collection: str = "docs"

    api_key: str = ""
    app_config_path: str = "config/app.yaml"
    prompts_dir: str = "prompts"
    docs_dir: str = "data/docs"
    audit_log_path: str = ""

    langfuse_host: str = ""
    langfuse_public_key: str = ""
    langfuse_secret_key: str = ""


@dataclass
class AppConfig:
    """Tunables loaded from config/app.yaml."""

    prompt_versions: dict[str, str] = field(default_factory=lambda: {"system": "v1", "rag_answer": "v1"})
    temperature: float = 0.1
    max_tokens: int = 400
    top_k: int = 4
    chunk_size: int = 500
    chunk_overlap: int = 80
    min_score: float = 0.0
    block_prompt_injection: bool = True
    redact_pii_in_output: bool = True
    max_question_chars: int = 2000


def load_app_config(path: str | Path) -> AppConfig:
    p = Path(path)
    raw: dict[str, Any] = yaml.safe_load(p.read_text()) if p.exists() else {}
    llm, ret, gr = raw.get("llm", {}), raw.get("retrieval", {}), raw.get("guardrails", {})
    cfg = AppConfig()
    cfg.prompt_versions = {**cfg.prompt_versions, **raw.get("prompt_versions", {})}
    cfg.temperature = float(llm.get("temperature", cfg.temperature))
    cfg.max_tokens = int(llm.get("max_tokens", cfg.max_tokens))
    cfg.top_k = int(ret.get("top_k", cfg.top_k))
    cfg.chunk_size = int(ret.get("chunk_size", cfg.chunk_size))
    cfg.chunk_overlap = int(ret.get("chunk_overlap", cfg.chunk_overlap))
    cfg.min_score = float(ret.get("min_score", cfg.min_score))
    cfg.block_prompt_injection = bool(gr.get("block_prompt_injection", cfg.block_prompt_injection))
    cfg.redact_pii_in_output = bool(gr.get("redact_pii_in_output", cfg.redact_pii_in_output))
    cfg.max_question_chars = int(gr.get("max_question_chars", cfg.max_question_chars))
    return cfg


@lru_cache
def get_settings() -> Settings:
    return Settings()
