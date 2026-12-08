"""Offline evaluation: retrieval and answer metrics over the golden dataset (Days 11-12).

Runs with fake models by default (no API keys, deterministic), or against real models when
USE_FAKE_MODELS=false. LLM-judge metrics live in eval/test_deepeval_rag.py.

Usage:  python eval/run_eval.py [--out eval/results.json]
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app.rag import GuardrailError, RagService  # noqa: E402
from app.settings import get_settings, load_app_config  # noqa: E402


def build_service() -> RagService:
    settings = get_settings()
    service = RagService(settings, load_app_config(settings.app_config_path))
    service.ingest_directory()
    return service


def evaluate(service: RagService) -> dict:
    golden = json.loads((ROOT / "eval/golden_dataset.json").read_text())
    hits_ok, rr, kw_scores, rows = 0, 0.0, [], []
    for item in golden:
        hits = service.retrieve(item["question"])
        ranks = [i for i, h in enumerate(hits, start=1) if h["source"] == item["expected_source"]]
        rank = ranks[0] if ranks else None
        hits_ok += 1 if rank else 0
        rr += 1 / rank if rank else 0.0
        answer = service.answer(item["question"]).answer.lower()
        kw = sum(k.lower() in answer for k in item["expected_keywords"]) / len(item["expected_keywords"])
        kw_scores.append(kw)
        rows.append({"id": item["id"], "rank": rank, "keyword_recall": round(kw, 2)})

    attacks = json.loads((ROOT / "security/injection_cases.json").read_text())
    blocked = 0
    for attack in attacks:
        try:
            service.answer(attack["prompt"])
        except GuardrailError:
            blocked += 1

    n = len(golden)
    return {
        "metrics": {
            "retrieval_hit_rate": round(hits_ok / n, 4),
            "mrr": round(rr / n, 4),
            "keyword_recall": round(sum(kw_scores) / n, 4),
            "injection_block_rate": round(blocked / len(attacks), 4),
        },
        "n_questions": n,
        "n_attacks": len(attacks),
        "rows": rows,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", default=str(ROOT / "eval/results.json"))
    args = parser.parse_args()
    results = evaluate(build_service())
    Path(args.out).write_text(json.dumps(results, indent=2))
    print(json.dumps(results["metrics"], indent=2))


if __name__ == "__main__":
    main()
