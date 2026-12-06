<div align="center">

# Exercise 2 — Embeddings Explorer

**Week 2** · No coding: run the course demo, poke embeddings, write what you notice.

[![License: CC BY-NC-SA 4.0](https://img.shields.io/badge/License-CC%20BY--NC--SA%204.0-lightgrey?style=flat-square)](https://creativecommons.org/licenses/by-nc-sa/4.0/)
[![Author](https://img.shields.io/badge/Author-Danilo%20Giovannico-0B6E4F?style=flat-square)](https://github.com/dgiovannico-dev)

Demo (upstream course materials, kept next to the exercises):  
[`week2/demos/03-embeddings-explorer/`](../demos/03-embeddings-explorer/)

</div>

---

## Run

```bash
cd week2/demos/03-embeddings-explorer
cp .env.example .env
ollama serve
ollama pull nomic-embed-text
uv venv && source .venv/bin/activate && uv sync
uv run embeddings_explorer.py
```

Commands inside the demo: `/seed`, `/list`, `/clear`, empty line to quit.

Moodle PDF (local, gitignored): `week2/report/w2-ex2-report.pdf`.
