#!/usr/bin/env bash
# Short cuts for the shared Docker commands.
# Example: ./shared/scripts/docker-run.sh up
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
INFRA="$(cd "$SCRIPT_DIR/.." && pwd)"   # .../shared
ROOT="$(cd "$INFRA/.." && pwd)"         # course root
cd "$INFRA"

cmd="${1:-}"
shift || true

case "$cmd" in
  up)
    docker compose up -d ollama
    ;;
  pull-models)
    docker compose run --rm ollama-init
    ;;
  build-python)
    docker compose --profile tools build ex-python
    ;;
  ex1)
    docker compose --profile tools run --rm ex-python \
      python "week1/exercise1/src/ex_01_tokenise.py"
    ;;
  ex2)
    docker compose --profile tools run --rm ex-python \
      python "week1/exercise2/src/run_prompts.py"
    ;;
  ex3)
    if [[ "${1:-}" == "--script" ]]; then
      # Mac-safe: hit the published Ollama port on the host (not Linux --network host).
      docker compose --profile tools run --rm \
        -e OLLAMA_HOST=http://host.docker.internal:11434 \
        ex-python \
        python "week1/exercise3/src/run_local_model.py"
    else
      docker exec -it upc-ollama ollama run "${1:-ministral-3:8b}"
    fi
    ;;
  ex4)
    # .env may say localhost; -e wins because load_dotenv does not override.
    docker compose --profile tools run --rm \
      -e OPENAI_ENDPOINT=http://host.docker.internal:11434/v1 \
      -e OPENAI_API_KEY=ollama \
      ex-python \
      python "week1/exercise4/src/call.py"
    ;;
  *)
    echo "Usage: $0 {up|pull-models|build-python|ex1|ex2|ex3|ex4}"
    echo "  ex3 [model]     interactive ollama run (default: ministral-3:8b)"
    echo "  ex3 --script    run src/run_local_model.py against the API"
    echo "Course root: $ROOT"
    exit 1
    ;;
esac
