"""Day 7: turn the golden dataset into a chat-format JSONL file for supervised fine-tuning.

    python finetune/prepare_dataset.py            # writes finetune/data/train.jsonl and eval.jsonl

This is a toy dataset so the lab finishes on a free Colab GPU. For real work, build far more
examples from curated, reviewed data and keep a held-out split.
"""

from __future__ import annotations

import json
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "finetune" / "data"
SYSTEM = "You are a careful technical assistant for an LLMOps course. Answer concisely."


def main() -> None:
    golden = json.loads((ROOT / "eval/golden_dataset.json").read_text())
    rows = [
        {"messages": [
            {"role": "system", "content": SYSTEM},
            {"role": "user", "content": g["question"]},
            {"role": "assistant", "content": g["reference"]},
        ]}
        for g in golden
    ]
    random.Random(42).shuffle(rows)
    split = max(1, int(len(rows) * 0.8))
    OUT.mkdir(parents=True, exist_ok=True)
    for name, subset in (("train", rows[:split]), ("eval", rows[split:])):
        with open(OUT / f"{name}.jsonl", "w") as fh:
            fh.writelines(json.dumps(r) + "\n" for r in subset)
        print(f"{name}: {len(subset)} examples -> {OUT / (name + '.jsonl')}")


if __name__ == "__main__":
    main()
