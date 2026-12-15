import os

# Must be set before the app is imported: offline fake models and in-memory Qdrant.
os.environ.setdefault("USE_FAKE_MODELS", "true")
os.environ.setdefault("QDRANT_URL", ":memory:")
os.environ.setdefault("API_KEY", "")
os.environ.setdefault("LANGFUSE_PUBLIC_KEY", "")
os.environ.setdefault("LANGFUSE_SECRET_KEY", "")

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app.main import app  # noqa: E402


@pytest.fixture(scope="session")
def client():
    with TestClient(app) as c:
        c.post("/ingest")
        yield c
