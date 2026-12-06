<div align="center">

# EASY-RAG — Week 2 Final Project

**Dynamic RAG** on top of EASY-CHATGPT / EASY-ASSISTANT: many documents, one collection per assistant, retrieve by meaning, show provenance.

[![License: CC BY-NC-SA 4.0](https://img.shields.io/badge/License-CC%20BY--NC--SA%204.0-lightgrey?style=flat-square)](https://creativecommons.org/licenses/by-nc-sa/4.0/)
[![Author](https://img.shields.io/badge/Author-Danilo%20Giovannico-0B6E4F?style=flat-square)](https://github.com/dgiovannico-dev)
[![Port](https://img.shields.io/badge/UI-localhost%3A6663-0B6E4F?style=flat-square)](http://localhost:6663)

[Course root](../../README.md) · Builds on [`collections-manager`](../collections-manager/) · Study sibling [`simple-dynamic-rag`](../simple-dynamic-rag/)

</div>

---

## What this is

Upload several documents to an assistant. On upload the backend **ingests**: convert (markitdown) → store under `/static` → chunk (chars or sections) → insert into that assistant’s Chroma collection via `collections-manager`.

On every chat turn the user message is the **query**: top-K over a similarity threshold → fill `{context}` / `{user_input}` → answer. The UI shows **provenance** (source link, chunk number, similarity) and token usage. If nothing passes the threshold, the app **refuses** without answering from noise.

---

## Quick start

```bash
# terminal 1
ollama serve
ollama pull qwen3:1.7b
ollama pull nomic-embed-text

# terminal 2
cd week2/easy-rag
cp .env.example .env
# For local (non-Docker) Ollama, set OPENAI_BASE_URL=http://localhost:11434/v1
docker compose up --build -d
```

| Service | URL |
|---------|-----|
| UI | http://localhost:6663 |
| Health | `curl http://localhost:6663/api/health` |
| Documents | http://localhost:6663/static/… |

Stop: `docker compose down`.

### Local uvicorn (no Docker)

```bash
cd week2/easy-rag
python3 -m venv .venv && source .venv/bin/activate
pip install -r backend/requirements.txt
pip install -e ../collections-manager
cp .env.example .env
# edit .env: OPENAI_BASE_URL=http://localhost:11434/v1
#           DATA_DIR=./data  COLLECTIONS_DIR=./collections-store
cd backend && DATA_DIR=../data COLLECTIONS_DIR=../collections-store \
  OPENAI_BASE_URL=http://localhost:11434/v1 \
  uvicorn app.main:app --reload --port 6663
```

---

## Config (`.env`)

| Variable | Meaning |
|----------|---------|
| `OPENAI_BASE_URL` / `OPENAI_MODEL` | Chat model (Ollama) |
| `EMBED_MODEL` | Embeddings model (`nomic-embed-text`) |
| `TOP_K` | How many chunks to retrieve |
| `SIMILARITY_THRESHOLD` | Cosine gate (default `0.50`) |
| `CHUNK_STRATEGY` | `sections` or `chars` |
| `CHUNK_SIZE` / `CHUNK_OVERLAP` | chars strategy |
| `CHUNK_HEADING_LEVEL` | sections strategy (`2` = `##`) |

---

## Try this

1. Create an assistant (defaults already include `{context}` / `{user_input}`).
2. Upload `data/samples/novabot-handbook.md`, `shelf-owl-manual.md`, and `transformer-class-notes.pdf`.
3. Ask: *Who is the CEO of NovaBot Robotics?* → provenance should point at the NovaBot file.
4. Ask: *How do I make carbonara?* → honest refusal (nothing over threshold).
5. Compare `prompt_tokens` with Exercise 1 (whole file every turn) — here only a few chunks ride along.

---

## Layout

```
backend/            # FastAPI + ingest + dynamic RAG
frontend/           # vanilla JS: assistants, chat, provenance
data/samples/       # example documents for the try-this
data/static/        # ingested originals + markdown (served at /static)
collections-store/  # Chroma persistence
docker-compose.yml
```

Moodle PDF (local, gitignored): `week2/report/w2-final-easy-rag.pdf`.
