<div align="center">

# Exercise 5 — EASY-CHATGPT

**Week 1** · FastAPI proxy between the browser and an OpenAI-compatible LLM.

[![License: CC BY-NC-SA 4.0](https://img.shields.io/badge/License-CC%20BY--NC--SA%204.0-lightgrey?style=flat-square)](https://creativecommons.org/licenses/by-nc-sa/4.0/)
[![Author](https://img.shields.io/badge/Author-Danilo%20Giovannico-0B6E4F?style=flat-square)](https://github.com/dgiovannico-dev)
[![FastAPI](https://img.shields.io/badge/FastAPI-API-009688?style=flat-square&logo=fastapi&logoColor=white)](backend/)
[![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?style=flat-square&logo=docker&logoColor=white)](docker-compose.yml)
[![Port](https://img.shields.io/badge/UI-localhost%3A6661-0B6E4F?style=flat-square)](http://localhost:6661)

Vanilla HTML/CSS/JS UI with Markdown replies, context panel (payload + tokens), SSE streaming, and optional image attach.

[Course root](../../../README.md) · [Backend](backend/) · [Frontend](frontend/)

</div>

---

## Features

| Level | What |
|-------|------|
| Baseline | Full reply in one shot — `POST /api/chat` |
| Advanced | SSE streaming — `POST /api/chat/stream` (Stream toggle) |
| Best | Optional image attach for vision models |

Browser → FastAPI `/api/*` only. Secrets and model URL stay on the server. That proxy shape is what later weeks reuse.

Default LLM on this machine: Docker Ollama (`llama3.2`) via `host.docker.internal:11434`.

---

## Quick start

```bash
cd "week2/exercise1"
cp .env.example .env
docker compose up --build -d
```

| Service | URL |
|---------|-----|
| UI | http://localhost:6661 |
| Health | `curl http://localhost:6661/api/health` |

Stop: `docker compose down`.

---

## Config (`.env`, not committed)

| Variable | Meaning |
|----------|---------|
| `OPENAI_BASE_URL` | OpenAI-compatible base URL |
| `OPENAI_API_KEY` | API key (Ollama ignores the value) |
| `OPENAI_MODEL` | Model id |
| `HOST_PORT` | Host port (`6661`, `6662`, …) |

---

## Layout

```
backend/            # FastAPI proxy (domain / application / infrastructure / interfaces)
frontend/           # vanilla JS features: chat, context-view, vision, health
docker-compose.yml
.env.example
```

### Mac Docker note

`localhost` inside the app container is not the host. Use `host.docker.internal` and `extra_hosts` in Compose so the proxy can reach Ollama.

---

## License & authorship

**Created by [Danilo Giovannico](https://github.com/dgiovannico-dev)** (Universitat Politècnica de Catalunya).

BSC Agents Course — *Transformers, LLMs, RAG and Agents: From Theory to Production*.  
Licensed under [Creative Commons BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).

---

<div align="center">
<sub>FastAPI proxy · SSE · created by Danilo Giovannico</sub>
</div>
