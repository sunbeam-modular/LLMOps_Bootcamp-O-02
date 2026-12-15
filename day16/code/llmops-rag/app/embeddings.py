"""Embeddings: an OpenAI-compatible endpoint (via the gateway) or a deterministic fake for offline use."""

from __future__ import annotations

import hashlib
import math
import re

from openai import OpenAI

from app.settings import Settings

FAKE_DIM = 256
_TOKEN = re.compile(r"[a-z0-9]+")
_STOP = frozenset(
    "a an the is are was were be of in on at to for and or it its this that these those with as by "
    "from what which who how why when does do did can could should would will not no into than then "
    "so such also each any all more most use used using one two".split()
)


def fake_embed(text: str, dim: int = FAKE_DIM) -> list[float]:
    """Hashed bag-of-words vector. Texts sharing words have high cosine similarity.

    Good enough to test retrieval logic and CI gates without any model or network.
    """
    vec = [0.0] * dim
    for token in _TOKEN.findall(text.lower()):
        if token in _STOP:
            continue
        h = int(hashlib.md5(token.encode()).hexdigest(), 16)
        vec[h % dim] += 1.0
    norm = math.sqrt(sum(v * v for v in vec)) or 1.0
    return [v / norm for v in vec]


class Embedder:
    def __init__(self, settings: Settings):
        self.fake = settings.use_fake_models
        self.model = settings.embedding_model
        self._client = None if self.fake else OpenAI(base_url=settings.llm_base_url, api_key=settings.llm_api_key)

    def embed(self, texts: list[str]) -> list[list[float]]:
        if self.fake:
            return [fake_embed(t) for t in texts]
        resp = self._client.embeddings.create(model=self.model, input=texts)
        return [item.embedding for item in resp.data]

    def embed_one(self, text: str) -> list[float]:
        return self.embed([text])[0]
