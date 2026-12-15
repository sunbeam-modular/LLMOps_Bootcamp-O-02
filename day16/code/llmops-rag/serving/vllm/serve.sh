#!/usr/bin/env bash
# Day 8: serve an open model with vLLM (needs an NVIDIA GPU, or Colab/Kaggle).
#   pip install vllm
#   serving/vllm/serve.sh                      # small model, good for a free GPU
#   MODEL=Qwen/Qwen2.5-7B-Instruct-AWQ QUANT=awq serving/vllm/serve.sh   # quantized 7B
set -euo pipefail

MODEL="${MODEL:-Qwen/Qwen2.5-0.5B-Instruct}"
QUANT="${QUANT:-}"
PORT="${PORT:-8000}"
MAX_LEN="${MAX_LEN:-4096}"
GPU_UTIL="${GPU_UTIL:-0.85}"

ARGS=(--port "$PORT" --max-model-len "$MAX_LEN" --gpu-memory-utilization "$GPU_UTIL"
      --served-model-name "${SERVED_NAME:-llm}")
[ -n "$QUANT" ] && ARGS+=(--quantization "$QUANT")

echo "Serving $MODEL on :$PORT (quantization: ${QUANT:-none})"
exec vllm serve "$MODEL" "${ARGS[@]}"
