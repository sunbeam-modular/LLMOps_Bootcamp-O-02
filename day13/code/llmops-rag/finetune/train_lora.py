"""Day 7: LoRA / QLoRA fine-tuning with PEFT + TRL, tracked in MLflow. Run on a GPU (Colab or Kaggle).

    pip install -r finetune/requirements.txt
    python finetune/prepare_dataset.py
    python finetune/train_lora.py --qlora            # 4-bit QLoRA (needs bitsandbytes + CUDA)
    python finetune/train_lora.py                    # plain LoRA

Outputs the LoRA adapter to finetune/outputs/adapter. Library APIs move quickly: if a keyword
changed in your TRL/PEFT version, check the release notes (this script targets TRL >= 0.12).
"""

from __future__ import annotations

import argparse
import os
from pathlib import Path

import torch
from datasets import load_dataset
from peft import LoraConfig
from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig
from trl import SFTConfig, SFTTrainer

import mlflow

ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--base-model", default="Qwen/Qwen2.5-0.5B-Instruct")
    p.add_argument("--qlora", action="store_true", help="load the base model in 4-bit (QLoRA)")
    p.add_argument("--epochs", type=int, default=3)
    p.add_argument("--lr", type=float, default=2e-4)
    p.add_argument("--rank", type=int, default=16)
    p.add_argument("--output-dir", default=str(ROOT / "finetune/outputs"))
    args = p.parse_args()

    mlflow.set_tracking_uri(os.getenv("MLFLOW_TRACKING_URI", f"sqlite:///{ROOT / 'mlflow.db'}"))
    mlflow.set_experiment("llmops-rag-finetune")

    tokenizer = AutoTokenizer.from_pretrained(args.base_model)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token

    quant = None
    if args.qlora:
        quant = BitsAndBytesConfig(
            load_in_4bit=True, bnb_4bit_quant_type="nf4", bnb_4bit_use_double_quant=True,
            bnb_4bit_compute_dtype=torch.bfloat16 if torch.cuda.is_bf16_supported() else torch.float16,
        )
    model = AutoModelForCausalLM.from_pretrained(
        args.base_model, quantization_config=quant,
        torch_dtype=None if quant else (torch.bfloat16 if torch.cuda.is_available() else torch.float32),
        device_map="auto",
    )

    data = load_dataset("json", data_files={
        "train": str(ROOT / "finetune/data/train.jsonl"),
        "eval": str(ROOT / "finetune/data/eval.jsonl"),
    })

    peft_config = LoraConfig(
        r=args.rank, lora_alpha=2 * args.rank, lora_dropout=0.05, bias="none", task_type="CAUSAL_LM",
        target_modules=["q_proj", "k_proj", "v_proj", "o_proj"],
    )
    config = SFTConfig(
        output_dir=args.output_dir, num_train_epochs=args.epochs, learning_rate=args.lr,
        per_device_train_batch_size=2, gradient_accumulation_steps=4, logging_steps=1,
        eval_strategy="epoch", save_strategy="epoch", save_total_limit=2,
        bf16=torch.cuda.is_available() and torch.cuda.is_bf16_supported(),
        fp16=torch.cuda.is_available() and not torch.cuda.is_bf16_supported(),
        max_length=512, report_to="mlflow", run_name=f"lora-r{args.rank}-{'q' if args.qlora else 'fp'}",
    )
    trainer = SFTTrainer(
        model=model, args=config, train_dataset=data["train"], eval_dataset=data["eval"],
        processing_class=tokenizer, peft_config=peft_config,
    )
    trainer.train()

    adapter_dir = Path(args.output_dir) / "adapter"
    trainer.model.save_pretrained(adapter_dir)
    tokenizer.save_pretrained(adapter_dir)
    print(f"Adapter saved to {adapter_dir}")


if __name__ == "__main__":
    main()
