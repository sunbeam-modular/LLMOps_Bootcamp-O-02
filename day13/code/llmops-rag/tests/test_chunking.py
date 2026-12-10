import pytest

from app.rag import chunk_text


def test_chunks_respect_size():
    text = " ".join(f"word{i}" for i in range(500))
    chunks = chunk_text(text, size=200, overlap=40)
    assert len(chunks) > 5
    assert all(len(c) <= 200 + 20 for c in chunks)


def test_overlap_shares_words():
    text = " ".join(f"w{i}" for i in range(200))
    chunks = chunk_text(text, size=100, overlap=30)
    first_tail = set(chunks[0].split()[-3:])
    assert first_tail & set(chunks[1].split())


def test_all_words_are_kept():
    text = " ".join(f"w{i}" for i in range(120))
    chunks = chunk_text(text, size=80, overlap=20)
    assert {w for c in chunks for w in c.split()} == set(text.split())


def test_empty_text():
    assert chunk_text("", 100, 10) == []


def test_invalid_arguments():
    with pytest.raises(ValueError):
        chunk_text("a b c", size=0, overlap=0)
    with pytest.raises(ValueError):
        chunk_text("a b c", size=10, overlap=10)


def test_reingest_replaces_old_chunks(tmp_path):
    """Changing the chunk size and re-ingesting must not leave stale chunks behind."""
    from app.rag import RagService
    from app.settings import get_settings, load_app_config

    settings = get_settings()
    service = RagService(settings, load_app_config(settings.app_config_path))
    service.store.collection = "test_reingest"
    (tmp_path / "doc.md").write_text(" ".join(f"word{i}" for i in range(400)))
    service.config.chunk_size, service.config.chunk_overlap = 200, 20
    first = service.ingest_directory(tmp_path)["total_in_store"]
    service.config.chunk_size, service.config.chunk_overlap = 1000, 20
    second = service.ingest_directory(tmp_path)
    assert second["total_in_store"] == second["chunks"] < first
