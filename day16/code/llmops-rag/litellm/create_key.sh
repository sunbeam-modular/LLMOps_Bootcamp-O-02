#!/usr/bin/env bash
# Day 5: create a virtual key with a budget and rate limit, then look at its spend.
# Usage: litellm/create_key.sh [gateway-url] [master-key]
set -euo pipefail

URL="${1:-http://localhost:4000}"
MASTER="${2:-${LITELLM_MASTER_KEY:-sk-change-me}}"

echo "==> creating a key: max budget \$1, 30 requests/minute, only chat + embeddings"
curl -fsS -X POST "$URL/key/generate" \
  -H "Authorization: Bearer $MASTER" -H "Content-Type: application/json" \
  -d '{
        "models": ["chat-default", "embed-default"],
        "max_budget": 1.0,
        "rpm_limit": 30,
        "metadata": {"team": "bootcamp", "purpose": "day5-lab"}
      }'
echo
echo "==> try the cache: send the same request twice and compare latency"
for i in 1 2; do
  /usr/bin/time -f "request $i: %es" curl -fsS -o /dev/null -X POST "$URL/v1/chat/completions" \
    -H "Authorization: Bearer $MASTER" -H "Content-Type: application/json" \
    -d '{"model": "chat-default", "messages": [{"role": "user", "content": "Say hello in five words."}]}'
done
