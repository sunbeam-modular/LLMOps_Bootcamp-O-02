"""Release gate (Day 13): exit non-zero if evaluation scores are too low or regressed.

Plug this into Jenkins (Day 24). Update the baseline deliberately with --update-baseline
after a reviewed improvement.

Usage:  python eval/gate.py [--update-baseline]
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from eval.run_eval import build_service, evaluate  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--update-baseline", action="store_true")
    args = parser.parse_args()

    thresholds = yaml.safe_load((ROOT / "eval/thresholds.yaml").read_text())
    results = evaluate(build_service())
    metrics = results["metrics"]
    (ROOT / "eval/results.json").write_text(json.dumps(results, indent=2))

    baseline_path = ROOT / "eval/baseline.json"
    baseline = json.loads(baseline_path.read_text()) if baseline_path.exists() else {}
    failures: list[str] = []

    print(f"{'metric':<24}{'score':>8}{'min':>8}{'baseline':>10}")
    for name, minimum in thresholds["minimums"].items():
        score = metrics[name]
        base = baseline.get(name)
        print(f"{name:<24}{score:>8.3f}{minimum:>8.2f}{(base if base is not None else float('nan')):>10.3f}")
        if score < minimum:
            failures.append(f"{name} {score:.3f} is below the minimum {minimum:.2f}")
        if base is not None and score < base - thresholds["max_regression"]:
            failures.append(f"{name} regressed from {base:.3f} to {score:.3f}")

    if args.update_baseline:
        baseline_path.write_text(json.dumps(metrics, indent=2))
        print("baseline updated")

    if failures:
        print("\nGATE FAILED:\n  - " + "\n  - ".join(failures))
        return 1
    print("\nGATE PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
