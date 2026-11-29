<div align="center">

# Exercise 1 — EASY-ASSISTANT

**Week 2** · Whole-document RAG on top of the Week 1 FastAPI proxy.

[![License: CC BY-NC-SA 4.0](https://img.shields.io/badge/License-CC%20BY--NC--SA%204.0-lightgrey?style=flat-square)](https://creativecommons.org/licenses/by-nc-sa/4.0/)
[![Author](https://img.shields.io/badge/Author-Danilo%20Giovannico-0B6E4F?style=flat-square)](https://github.com/dgiovannico-dev)
[![FastAPI](https://img.shields.io/badge/FastAPI-API-009688?style=flat-square&logo=fastapi&logoColor=white)](backend/)
[![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?style=flat-square&logo=docker&logoColor=white)](docker-compose.yml)
[![Port](https://img.shields.io/badge/UI-localhost%3A6662-0B6E4F?style=flat-square)](http://localhost:6662)

Create an assistant (name + system prompt + prompt template), upload one `.txt` document, chat with the whole file injected into `{context}` every turn, and watch `prompt_tokens` in the context panel.

[Course root](../../README.md) · [Backend](backend/) · [Frontend](frontend/) · [Sample doc](data/sample-robot-company.txt)

</div>

---

## What this is

EASY-CHATGPT only knew what the model already learned. EASY-ASSISTANT puts **your document into the prompt** on every turn — the simplest possible RAG. No embeddings, no chunking: the full file fills `{context}`, the user question fills `{user_input}`.

---

## Quick start

```bash
# terminal 1 — local answering model (course example)
ollama serve
ollama pull qwen3:1.7b

# terminal 2
cd "week2/exercise1"
cp .env.example .env
docker compose up --build -d
```

| Service | URL |
|---------|-----|
| UI | http://localhost:6662 |
| Health | `curl http://localhost:6662/api/health` |

Stop: `docker compose down`.

---

## Config (`.env`, not committed)

| Variable | Meaning |
|----------|---------|
| `OPENAI_BASE_URL` | OpenAI-compatible base URL |
| `OPENAI_API_KEY` | API key (Ollama ignores the value) |
| `OPENAI_MODEL` | Answering model id (`qwen3:1.7b`, …) |
| `HOST_PORT` | Host port (`6662` by default) |
| `DATA_DIR` | Assistants + docs path inside the container |

---

## Try this

1. Create an assistant (defaults already include `{context}` / `{user_input}`).
2. Upload `data/sample-robot-company.txt`.
3. Ask: *Who is the CEO of NovaBot Robotics?* → should answer from the file.
4. Ask: *Who is the president of France?* → should refuse / say it does not know.
5. Watch **Prompt** tokens: they stay large even for short questions, because the whole file is resent every turn.

---

## Layout

```
backend/            # FastAPI proxy + assistants JSON store
frontend/           # vanilla JS: assistants, chat, context view
data/               # sample doc + runtime assistants/docs volume
docker-compose.yml
.env.example
```

---

## License & authorship

**Created by [Danilo Giovannico](https://github.com/dgiovannico-dev)** (Universitat Politècnica de Catalunya).

BSC Agents Course — *Transformers, LLMs, RAG and Agents: From Theory to Production*.  
Licensed under [Creative Commons BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).
