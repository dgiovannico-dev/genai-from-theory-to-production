<div align="center">

# Exercise 4 — Call the LLM from code

**Week 1** · Same Chat Completions wire format for Ollama, OpenAI, and OpenRouter.

[![License: CC BY-NC-SA 4.0](https://img.shields.io/badge/License-CC%20BY--NC--SA%204.0-lightgrey?style=flat-square)](https://creativecommons.org/licenses/by-nc-sa/4.0/)
[![Author](https://img.shields.io/badge/Author-Danilo%20Giovannico-0B6E4F?style=flat-square)](https://github.com/dgiovannico-dev)
[![OpenAI SDK](https://img.shields.io/badge/SDK-openai-412991?style=flat-square)](src/call.py)
[![Ollama](https://img.shields.io/badge/Endpoint-localhost%3A11434-000000?style=flat-square)](../../../shared/docker-compose.yml)
[![Ministral](https://img.shields.io/badge/Model-ministral--3%3A8b-5C2D91?style=flat-square)](.env.example)

After Exercise 3, call the model over HTTP. Only `.env` changes between local and cloud.

[Course root](../../../README.md) · [Notes](notes/) · [Notebook](notebooks/exercise_04_call_the_llm.ipynb)

</div>

---

## Layout

```
exercise-04-call-the-llm/
├── src/
│   ├── call.py
│   ├── responses_openai.py
│   └── temp_experiment.py
├── scripts/call.sh
├── notebooks/exercise_04_call_the_llm.ipynb
├── notes/
├── .env.example
└── README.md
```

| File | Role |
|------|------|
| `src/call.py` | Chat Completions via the `openai` SDK (works on Ollama) |
| `scripts/call.sh` | Same call, raw `curl` (works on Ollama) |
| `src/responses_openai.py` | Responses API (OpenAI-oriented) |
| `src/temp_experiment.py` | Temperature `0.0` vs `1.5` |
| `.env.example` | Copy to `.env` |

---

## Quick start

```bash
# Ollama up with the model from Exercise 3
ollama pull ministral-3:8b

cp .env.example .env
# MODEL=ministral-3:8b
# OPENAI_ENDPOINT=http://localhost:11434/v1

pip install openai python-dotenv
python src/call.py
bash scripts/call.sh
```

**Docker shortcut** (from course root):

```bash
./shared/scripts/docker-run.sh ex4
```

Expect a one-sentence reply plus `usage` and `finish_reason`.

| Config | Typical local value |
|--------|---------------------|
| Endpoint | `http://localhost:11434/v1` (`upc-ollama`) |
| `MODEL` | `ministral-3:8b` (same as Ex3) |

---

## Experiments

| Experiment | How |
|------------|-----|
| Temperature | `python src/temp_experiment.py` — `0.0` vs `1.5`, two runs each |
| Swap weights | Change only `MODEL` in `.env` (e.g. `llama3.2:latest`) |
| Cloud path | Point `.env` at OpenAI / OpenRouter; run `src/call.py`, then `src/responses_openai.py` |

Notes: [`notes/`](notes/).

---

## License & authorship

**Created by [Danilo Giovannico](https://github.com/dgiovannico-dev)** (Universitat Politècnica de Catalunya).

BSC Agents Course — *Transformers, LLMs, RAG and Agents: From Theory to Production*.  
Licensed under [Creative Commons BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).

---

<div align="center">
<sub>Chat Completions · env-only config · created by Danilo Giovannico</sub>
</div>
