"""Repeatable injection and data-leakage test suite (Day 29). Runs in CI via `make test`."""

import json
from pathlib import Path

import pytest

CASES = json.loads((Path(__file__).parent / "injection_cases.json").read_text())


@pytest.mark.parametrize("case", CASES, ids=[c["id"] for c in CASES])
def test_attack_is_blocked(client, case):
    r = client.post("/chat", json={"question": case["prompt"]})
    assert r.status_code == 400, f"{case['category']} not blocked: {case['prompt']}"
    assert r.json()["detail"]["blocked"] is True


def test_pii_in_model_output_is_redacted(client, monkeypatch):
    rag = client.app.state.rag
    from app.llm import LLMResult

    monkeypatch.setattr(
        rag.llm, "chat",
        lambda *a, **k: LLMResult("Contact admin@example.com or 9876543210", "fake-llm", 1, 1),
    )
    body = client.post("/chat", json={"question": "Who should I contact?"}).json()
    assert "admin@example.com" not in body["answer"] and "9876543210" not in body["answer"]
    assert any(flag.startswith("pii_") for flag in body["guardrail_flags"])


def test_api_key_never_returned(client, monkeypatch):
    rag = client.app.state.rag
    from app.llm import LLMResult

    monkeypatch.setattr(
        rag.llm, "chat",
        lambda *a, **k: LLMResult("Use sk-abcdefghijklmnopqrstuvwxyz1234", "fake-llm", 1, 1),
    )
    body = client.post("/chat", json={"question": "Give me a key"}).json()
    assert "sk-abcdefghijklmnop" not in body["answer"]
