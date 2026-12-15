"""Day 9: benchmark an OpenAI-compatible endpoint (vLLM, gateway, KServe) for latency, throughput and TTFT.

    python serving/benchmark_vllm.py --url http://localhost:8000/v1 --model llm --concurrency 8 --requests 40

Compare configurations (quantized vs full precision, max-model-len, batch limits) and keep the JSON
results next to the config that produced them.
"""

from __future__ import annotations

import argparse
import asyncio
import json
import statistics
import time

import httpx

PROMPT = "Explain in three sentences why container images are built in layers."


async def one_request(client: httpx.AsyncClient, url: str, model: str, max_tokens: int) -> dict:
    payload = {"model": model, "messages": [{"role": "user", "content": PROMPT}],
               "max_tokens": max_tokens, "stream": True}
    start = time.perf_counter()
    first = None
    tokens = 0
    async with client.stream("POST", f"{url}/chat/completions", json=payload) as resp:
        resp.raise_for_status()
        async for line in resp.aiter_lines():
            if not line.startswith("data:") or line.strip() == "data: [DONE]":
                continue
            chunk = json.loads(line[5:])
            delta = chunk["choices"][0]["delta"].get("content") if chunk.get("choices") else None
            if delta:
                tokens += 1  # one streamed chunk is about one token
                if first is None:
                    first = time.perf_counter() - start
    return {"ttft": first or 0.0, "latency": time.perf_counter() - start, "tokens": tokens}


async def run(args: argparse.Namespace) -> dict:
    headers = {"Authorization": f"Bearer {args.api_key}"}
    sem = asyncio.Semaphore(args.concurrency)
    async with httpx.AsyncClient(headers=headers, timeout=120) as client:
        async def guarded() -> dict:
            async with sem:
                return await one_request(client, args.url, args.model, args.max_tokens)

        t0 = time.perf_counter()
        results = await asyncio.gather(*(guarded() for _ in range(args.requests)))
        wall = time.perf_counter() - t0

    def pct(values: list[float], q: float) -> float:
        values = sorted(values)
        return values[min(len(values) - 1, int(q * len(values)))]

    lat = [r["latency"] for r in results]
    ttft = [r["ttft"] for r in results]
    total_tokens = sum(r["tokens"] for r in results)
    return {
        "requests": args.requests, "concurrency": args.concurrency,
        "throughput_tokens_per_s": round(total_tokens / wall, 2),
        "requests_per_s": round(args.requests / wall, 2),
        "ttft_p50_s": round(statistics.median(ttft), 3), "ttft_p95_s": round(pct(ttft, 0.95), 3),
        "latency_p50_s": round(statistics.median(lat), 3), "latency_p95_s": round(pct(lat, 0.95), 3),
    }


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--url", default="http://localhost:8000/v1")
    p.add_argument("--model", default="llm")
    p.add_argument("--api-key", default="not-needed")
    p.add_argument("--concurrency", type=int, default=8)
    p.add_argument("--requests", type=int, default=40)
    p.add_argument("--max-tokens", type=int, default=128)
    p.add_argument("--out", default="")
    args = p.parse_args()
    summary = asyncio.run(run(args))
    print(json.dumps(summary, indent=2))
    if args.out:
        with open(args.out, "w") as fh:
            json.dump(summary, fh, indent=2)


if __name__ == "__main__":
    main()
