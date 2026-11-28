<div align="center">

# Exercise 3 — Run a local model

**Week 1** · Install an open-weight model, chat with it, write down what happens.

[![License: CC BY-NC-SA 4.0](https://img.shields.io/badge/License-CC%20BY--NC--SA%204.0-lightgrey?style=flat-square)](https://creativecommons.org/licenses/by-nc-sa/4.0/)
[![Author](https://img.shields.io/badge/Author-Danilo%20Giovannico-0B6E4F?style=flat-square)](https://github.com/dgiovannico-dev)
[![Ollama](https://img.shields.io/badge/Ollama-local-000000?style=flat-square)](../../../shared/docker-compose.yml)
[![Ministral](https://img.shields.io/badge/Model-ministral--3%3A8b-5C2D91?style=flat-square)](https://ollama.com/)
[![Docker](https://img.shields.io/badge/Docker-upc--ollama-2496ED?style=flat-square&logo=docker&logoColor=white)](../../../shared/docker-compose.yml)

Interactive chat + a Python runner that saves the six trials under `notes/`.

[Course root](../../../README.md) · [Notes](notes/) · [Script](src/run_local_model.py) · [Notebook](notebooks/exercise_03_run_local_model.ipynb)

</div>

---

## Layout

```
exercise-03-run-local-model/
├── src/run_local_model.py
├── notebooks/exercise_03_run_local_model.ipynb
├── notes/
└── README.md
```

---

## Model choice

Course sheet default: `ministral-3:14b`. Rough 4-bit guide: ~0.5–0.7 GB per billion parameters (~8 GB → 8B, ~16 GB → 14B).

| Machine | Suggested tag | Approx. size |
|---------|---------------|--------------|
| Light / Docker already using RAM | `ministral-3:8b` | ~6 GB |
| Comfortable 16 GB free | `ministral-3:14b` | ~9 GB |

If Ministral is missing: update Ollama, or fall back to `ollama run mistral`.

This workspace uses **`ministral-3:8b`** inside Docker (`upc-ollama`).

---

## Quick start

**Interactive chat (Docker)**

```bash
./shared/scripts/docker-run.sh up
docker exec upc-ollama ollama pull ministral-3:8b
./shared/scripts/docker-run.sh ex3
# or: docker exec -it upc-ollama ollama run ministral-3:8b
```

**Scripted six trials** (writes `notes/01_…` … `06_…`)

```bash
# from course root
./shared/scripts/docker-run.sh ex3 --script

# or from this folder
python src/run_local_model.py
```

Notebook / HTTP API: `http://localhost:11434`.

---

## What to try

| # | Trial |
|---|-------|
| 1 | Zero-shot task |
| 2 | Few-shot with a made-up rule |
| 3 | Strict JSON |
| 4 | Another language |
| 5 | Small piece of code |
| 6 | Prompt that invites a confident wrong answer |

Session log + observations: [`notes/`](notes/).

---

## License & authorship

**Created by [Danilo Giovannico](https://github.com/dgiovannico-dev)** (Universitat Politècnica de Catalunya).

BSC Agents Course — *Transformers, LLMs, RAG and Agents: From Theory to Production*.  
Licensed under [Creative Commons BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).

---

<div align="center">
<sub>Local Ministral · Ollama · created by Danilo Giovannico</sub>
</div>
