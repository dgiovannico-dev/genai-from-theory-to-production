#!/usr/bin/env bash
# Author: Danilo Giovannico (Universitat Politècnica de Catalunya)

# The same Chat Completions call, raw HTTP — no SDK, just curl.
# Defaults to your local Ollama. Override with env vars to hit a cloud provider.
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
EX_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
ENV_FILE="$EX_ROOT/.env"
[ -f "$ENV_FILE" ] && { set -a; . "$ENV_FILE"; set +a; }
ENDPOINT="${OPENAI_ENDPOINT:-http://localhost:11434/v1}"
API_KEY="${OPENAI_API_KEY:-ollama}"
MODEL="${MODEL:-ministral-3:8b}"

curl -sS --max-time 120 "$ENDPOINT/chat/completions" \
  -H "Authorization: Bearer $API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "'"$MODEL"'",
    "messages": [
      {"role": "system", "content": "You are a terse assistant."},
      {"role": "user",   "content": "Say hello in one sentence."}
    ],
    "temperature": 0.7
  }'
