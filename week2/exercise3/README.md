<div align="center">

# Exercise 3 — Collections, ingestion, retrieval gate

**Week 2** · No coding: run the course demos, ingest a document two ways, calibrate the threshold.

[![License: CC BY-NC-SA 4.0](https://img.shields.io/badge/License-CC%20BY--NC--SA%204.0-lightgrey?style=flat-square)](https://creativecommons.org/licenses/by-nc-sa/4.0/)
[![Author](https://img.shields.io/badge/Author-Danilo%20Giovannico-0B6E4F?style=flat-square)](https://github.com/dgiovannico-dev)

</div>

---

## Demos used

| Task | Folder |
|------|--------|
| 1 Collection persistence | [`week2/demos/04-collections-explorer/`](../demos/04-collections-explorer/) |
| 2 Ingest + dual chunking | [`week2/simple-dynamic-rag/`](../simple-dynamic-rag/) |
| 3 Threshold band | [`week2/demos/05-embeddings-rag-explorer/`](../demos/05-embeddings-rag-explorer/) |
| Shared util | [`week2/collections-manager/`](../collections-manager/) |

```bash
ollama serve
ollama pull nomic-embed-text
ollama pull qwen3:1.7b   # chat model; llama3.2 also works in .env
```

## Document (Task 2)

Same PDF for both strategies (as in the Moodle brief):

```bash
cd week2/simple-dynamic-rag
uv run ingest.py docs/transformer-class-notes.pdf --strategy chars --collection bychars
uv run ingest.py docs/transformer-class-notes.pdf --strategy sections --collection bysections
```

Class notes on the Transformer (from Vaswani et al.). Extra arXiv PDFs may also sit in `docs/`.

## Task 3 tip

```bash
cd week2/demos/05-embeddings-rag-explorer
PERSIST_PATH=../../simple-dynamic-rag/collections-store \
COLLECTION=bysections \
uv run embeddings_rag_explorer.py
```

Then play with `/threshold` on a real vs off-topic question.

Moodle PDF (local, gitignored): `week2/report/w2-ex3-report.pdf`.
