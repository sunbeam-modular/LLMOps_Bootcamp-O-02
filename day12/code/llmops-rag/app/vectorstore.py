"""Qdrant wrapper. Use QDRANT_URL=:memory: for an in-process store (tests, CI)."""

from __future__ import annotations

import uuid
from dataclasses import dataclass

from qdrant_client import QdrantClient
from qdrant_client.models import Distance, FieldCondition, Filter, MatchAny, PointStruct, VectorParams

NAMESPACE = uuid.UUID("6f1c5a0e-3b57-4c53-9d0b-1a2b3c4d5e6f")


@dataclass
class Hit:
    text: str
    source: str
    score: float


class VectorStore:
    def __init__(self, url: str, collection: str):
        self.collection = collection
        self.client = QdrantClient(":memory:") if url == ":memory:" else QdrantClient(url=url, timeout=30)

    def ensure_collection(self, dim: int) -> None:
        if not self.client.collection_exists(self.collection):
            self.client.create_collection(
                self.collection, vectors_config=VectorParams(size=dim, distance=Distance.COSINE)
            )

    def delete_sources(self, sources: list[str]) -> None:
        """Remove every chunk that came from these source files, so a re-ingest leaves no stale chunks."""
        if not sources or not self.client.collection_exists(self.collection):
            return
        self.client.delete(
            self.collection,
            points_selector=Filter(must=[FieldCondition(key="source", match=MatchAny(any=sources))]),
        )

    def upsert(self, chunks: list[dict], vectors: list[list[float]]) -> int:
        """chunks: [{"text", "source", "index"}]. Ids are deterministic, so re-ingesting is idempotent."""
        points = [
            PointStruct(
                id=str(uuid.uuid5(NAMESPACE, f"{c['source']}:{c['index']}")),
                vector=vec,
                payload={"text": c["text"], "source": c["source"], "index": c["index"]},
            )
            for c, vec in zip(chunks, vectors, strict=True)
        ]
        if points:
            self.client.upsert(self.collection, points=points)
        return len(points)

    def search(self, vector: list[float], k: int) -> list[Hit]:
        result = self.client.query_points(
            self.collection, query=vector, limit=k, with_payload=True
        )
        return [
            Hit(text=p.payload["text"], source=p.payload["source"], score=float(p.score))
            for p in result.points
        ]

    def count(self) -> int:
        if not self.client.collection_exists(self.collection):
            return 0
        return self.client.count(self.collection, exact=True).count

    def healthy(self) -> bool:
        try:
            self.client.get_collections()
            return True
        except Exception:  # noqa: BLE001 - readiness must never raise
            return False
