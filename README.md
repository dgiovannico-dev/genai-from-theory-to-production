<div align="center">

# Transformers, LLMs, RAG and Agents

**From Theory to Production** — UPC / LAMB course solutions, Docker-first.

[![License: CC BY-NC-SA 4.0](https://img.shields.io/badge/License-CC%20BY--NC--SA%204.0-lightgrey?style=flat-square)](https://creativecommons.org/licenses/by-nc-sa/4.0/)
[![Author](https://img.shields.io/badge/Author-Danilo%20Giovannico-0B6E4F?style=flat-square)](https://github.com/dgiovannico-dev)
[![Python](https://img.shields.io/badge/Python-3.x-3776AB?style=flat-square&logo=python&logoColor=white)](shared/docker/Dockerfile.python)
[![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?style=flat-square&logo=docker&logoColor=white)](shared/docker-compose.yml)
[![Ollama](https://img.shields.io/badge/Ollama-local-000000?style=flat-square)](shared/docker-compose.yml)

Week 1–2 workspace: tokenize → local models → EASY-CHATGPT → EASY-ASSISTANT (whole-document RAG).

[Shared infra](shared/README.md) · [W1 Ex5](week1/exercise5/README.md) · [W2 Ex1](week2/exercise1/README.md)

</div>

---

## Why this layout

Models stay in Docker volumes (`ollama_data`, `hf_cache`) so the Mac home cache stays clean and the same commands work on any machine.

| Principle | What you get |
|-----------|----------------|
| **Shared infra** | One Compose stack under `shared/` for Ollama + `ex-python` |
| **Per-exercise folders** | Scripts, notebooks, and notes next to each task |
| **Env-only secrets** | `.env` for API/model config; never committed |
| **Path hygiene** | Course folder uses a dash before `FROM` — Docker bind mounts break on `:` |

---

## Folder layout

```
TRANSFORMERS, LLMS, RAG AND AGENTS - FROM THEORY TO PRODUCTION/
├── shared/                    # Docker Ollama + ex-python helpers
│   ├── docker-compose.yml
│   ├── docker/Dockerfile.python
│   └── scripts/docker-run.sh
├── week1/
│   ├── exercise1/             # tokenize
│   ├── exercise2/             # base vs aligned
│   ├── exercise3/             # run local model
│   ├── exercise4/             # call the LLM
│   └── exercise5/             # EASY-CHATGPT
└── week2/
    ├── collections-manager/   # Chroma create/insert/query utility
    ├── demos/                 # course demos (embeddings / collections / RAG)
    ├── simple-dynamic-rag/    # ingest + top-K threshold chat
    ├── exercise1/             # EASY-ASSISTANT (whole-doc RAG)
    ├── exercise2/             # Embeddings Explorer
    └── exercise3/             # collections, ingestion, retrieval gate
```

---

## Quick start

**Prerequisites:** Docker Desktop (recommended).

```bash
# From the course root
./shared/scripts/docker-run.sh up
./shared/scripts/docker-run.sh pull-models
./shared/scripts/docker-run.sh build-python
```

Or from `shared/`:

```bash
cd shared
docker compose up -d ollama
docker compose run --rm ollama-init
docker compose --profile tools build ex-python
```

| Piece | Role |
|-------|------|
| `upc-ollama` | Local OpenAI-compatible API on `localhost:11434` |
| `ex-python` | Hugging Face / transformers tooling (`hf_cache`) |
| `docker-run.sh` | Shortcuts: `up`, `ex1` … `ex4`, `pull-models`, … |

Details: [shared/README.md](shared/README.md).

---

## Week 1 exercises

| # | Folder | What | Run |
|---|--------|------|-----|
| 1 | [`week1/exercise1`](week1/exercise1/) | Token counts, multilingual penalty, tokenizer compare | `./shared/scripts/docker-run.sh ex1` |
| 2 | [`week1/exercise2`](week1/exercise2/) | GPT-2 vs Qwen3-1.7B on four prompts | `./shared/scripts/docker-run.sh ex2` |
| 3 | [`week1/exercise3`](week1/exercise3/) | Chat with Ministral 3 via Ollama | `./shared/scripts/docker-run.sh ex3` |
| 4 | [`week1/exercise4`](week1/exercise4/) | Chat Completions from Python / curl | `./shared/scripts/docker-run.sh ex4` |
| 5 | [`week1/exercise5`](week1/exercise5/) | FastAPI + vanilla JS chat proxy | `docker compose up --build -d` → :6661 |

### Exercise 1 — tokenize

```bash
./shared/scripts/docker-run.sh ex1
```

### Exercise 2 — base vs aligned (Hugging Face)

```bash
./shared/scripts/docker-run.sh build-python   # once
./shared/scripts/docker-run.sh ex2            # → notes/outputs/
```

### Exercise 3 — Ministral on Ollama

```bash
./shared/scripts/docker-run.sh up
docker exec upc-ollama ollama pull ministral-3:8b   # or :14b if RAM allows
./shared/scripts/docker-run.sh ex3
```

### Exercise 3 — scripted trials (optional)

```bash
./shared/scripts/docker-run.sh ex3 --script
# or: python week1/exercise3/src/run_local_model.py
```

### Exercise 4 — call from code

`.env` → `http://localhost:11434/v1`, `MODEL=ministral-3:8b` (same weights as Ex3):

```bash
./shared/scripts/docker-run.sh ex4
# or from the exercise folder: python src/call.py && bash scripts/call.sh
```

### Exercise 5 — EASY-CHATGPT

```bash
cd "week1/exercise5"
cp .env.example .env
docker compose up --build -d
# open http://localhost:6661
```

---

## Notebooks

| Exercise | Notebook |
|----------|----------|
| 1 | `week1/exercise1/notebooks/exercise_01_tokenize.ipynb` |
| 2 | `week1/exercise2/notebooks/exercise_02_base_vs_aligned.ipynb` |
| 3 | `week1/exercise3/notebooks/exercise_03_run_local_model.ipynb` |
| 4 | `week1/exercise4/notebooks/exercise_04_call_the_llm.ipynb` |

Each exercise keeps `src/` (scripts), `notebooks/`, and `notes/`. Open notebooks from the exercise folder (or set the kernel cwd there) so `.env` and `notes/` resolve. Exercises 1–2 need `transformers` (and `torch` for 2). Exercises 3–4 need Ollama on `localhost:11434`.

---

## Ops notes

- Apple Silicon: Ollama runs on CPU inside Docker Desktop.
- Weights: `ollama_data` (Ollama) · `hf_cache` (`ex-python`).
- Prefer Compose `ex-python` for Ex1–2 so tokenizers/weights land in `hf_cache`.

---

## License & authorship

**Created by [Danilo Giovannico](https://github.com/dgiovannico-dev)** (Universitat Politècnica de Catalunya).

BSC Agents Course — *Transformers, LLMs, RAG and Agents: From Theory to Production*.  
Licensed under [Creative Commons BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).

---

<div align="center">
<sub>Docker-first · local models · created by Danilo Giovannico</sub>
</div>
