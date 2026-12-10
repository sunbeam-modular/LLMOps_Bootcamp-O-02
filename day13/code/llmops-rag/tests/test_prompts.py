import pytest

from app.prompts import PromptRegistry


def test_loads_versioned_prompts():
    reg = PromptRegistry("prompts")
    assert reg.get("system", "v1").owner == "platform-team"
    rendered = reg.get("rag_answer", "v1").render(context="[1] hello", question="Why?")
    assert "[1] hello" in rendered and "Question: Why?" in rendered


def test_unknown_prompt_raises():
    with pytest.raises(KeyError):
        PromptRegistry("prompts").get("system", "v99")


def test_missing_fields_are_rejected(tmp_path):
    (tmp_path / "bad.v1.yaml").write_text("name: bad\nversion: v1\n")
    with pytest.raises(ValueError):
        PromptRegistry(tmp_path)
