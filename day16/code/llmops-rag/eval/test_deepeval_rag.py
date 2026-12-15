"""DeepEval test suite with LLM-as-judge metrics (Day 12).

Needs a judge model. By default DeepEval uses OpenAI, so set OPENAI_API_KEY, or point it at the gateway with
USE_LOCAL_MODEL=true LOCAL_MODEL_NAME LOCAL_MODEL_BASE_URL LOCAL_MODEL_API_KEY. Run with:

    pip install deepeval
    USE_FAKE_MODELS=false deepeval test run eval/test_deepeval_rag.py
    # or: pytest eval/test_deepeval_rag.py

The tests are skipped when no judge key is available so CI stays green offline.
"""

from __future__ import annotations

import json
import os
from pathlib import Path

import pytest

pytest.importorskip("deepeval")
# A judge is configured if there is an OpenAI key, or a local/gateway judge (USE_LOCAL_MODEL=true)
if not (os.getenv("OPENAI_API_KEY") or os.getenv("USE_LOCAL_MODEL", "").lower() in ("1", "true", "yes")):
    pytest.skip("No judge model configured (set OPENAI_API_KEY or USE_LOCAL_MODEL=true)", allow_module_level=True)

from deepeval import assert_test  # noqa: E402
from deepeval.metrics import AnswerRelevancyMetric, FaithfulnessMetric, GEval  # noqa: E402
from deepeval.test_case import LLMTestCase, LLMTestCaseParams  # noqa: E402

from eval.run_eval import build_service  # noqa: E402

GOLDEN = json.loads((Path(__file__).parent / "golden_dataset.json").read_text())
THRESHOLD = 0.7


@pytest.fixture(scope="module")
def service():
    return build_service()


@pytest.mark.parametrize("item", GOLDEN, ids=[g["id"] for g in GOLDEN])
def test_rag_quality(service, item):
    result = service.answer(item["question"])
    case = LLMTestCase(
        input=item["question"],
        actual_output=result.answer,
        expected_output=item["reference"],
        retrieval_context=[s["text"] for s in result.sources],
    )
    correctness = GEval(
        name="Correctness",
        criteria="Is the actual output factually consistent with the expected output?",
        evaluation_params=[LLMTestCaseParams.ACTUAL_OUTPUT, LLMTestCaseParams.EXPECTED_OUTPUT],
        threshold=THRESHOLD,
    )
    assert_test(
        case,
        [FaithfulnessMetric(threshold=THRESHOLD), AnswerRelevancyMetric(threshold=THRESHOLD), correctness],
    )
