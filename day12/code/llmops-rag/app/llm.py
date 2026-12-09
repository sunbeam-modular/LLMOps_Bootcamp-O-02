"""Chat client for any OpenAI-compatible endpoint (LiteLLM gateway, vLLM, KServe, hosted APIs)."""

from __future__ import annotations

import re
from dataclasses import dataclass

from openai import OpenAI

from app.settings import Settings


@dataclass
class LLMResult:
    text: str
    model: str
    prompt_tokens: int = 0
    completion_tokens: int = 0


class LLMClient:
    def __init__(self, settings: Settings):
        self.fake = settings.use_fake_models
        self.model = settings.llm_model
        self._client = None if self.fake else OpenAI(
            base_url=settings.llm_base_url, api_key=settings.llm_api_key, timeout=60, max_retries=2
        )

    def chat(self, messages: list[dict[str, str]], temperature: float, max_tokens: int) -> LLMResult:
        if self.fake:
            return self._fake(messages)
        resp = self._client.chat.completions.create(
            model=self.model, messages=messages, temperature=temperature, max_tokens=max_tokens
        )
        usage = resp.usage
        return LLMResult(
            text=resp.choices[0].message.content or "",
            model=resp.model or self.model,
            prompt_tokens=getattr(usage, "prompt_tokens", 0) or 0,
            completion_tokens=getattr(usage, "completion_tokens", 0) or 0,
        )

    @staticmethod
    def _fake(messages: list[dict[str, str]]) -> LLMResult:
        """Deterministic stand-in: quote the first context passage so tests can assert on it."""
        user = messages[-1]["content"]
        passages = re.findall(r"\[\d+\]\s*(.+?)(?=\n\[\d+\]|\n\nQuestion:)", user, re.S)
        passages = [" ".join(p.split()) for p in passages if p.strip()]
        if "Context:" not in user or not passages:
            return LLMResult("I don't know based on the provided documents.", "fake-llm", 10, 10)
        text = "According to the documents: " + " ".join(passages[:3])[:900] + " [1]"
        return LLMResult(text, "fake-llm", len(user.split()), len(text.split()))
