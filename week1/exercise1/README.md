<div align="center">

# Exercise 1 — Tokenize, locally

**Week 1** · Count tokens, measure the multilingual penalty, compare tokenizer families.

[![License: CC BY-NC-SA 4.0](https://img.shields.io/badge/License-CC%20BY--NC--SA%204.0-lightgrey?style=flat-square)](https://creativecommons.org/licenses/by-nc-sa/4.0/)
[![Author](https://img.shields.io/badge/Author-Danilo%20Giovannico-0B6E4F?style=flat-square)](https://github.com/dgiovannico-dev)
[![Hugging Face](https://img.shields.io/badge/tokenizers-Hugging%20Face-FFD21E?style=flat-square)](https://huggingface.co/)
[![Docker](https://img.shields.io/badge/Docker-ex--python-2496ED?style=flat-square&logo=docker&logoColor=white)](../../../shared/docker-compose.yml)

Load a Hugging Face tokenizer and see what the model actually reads — no model weights, no GPU, no API key.

[Course root](../../../README.md) · [Notes](notes/) · [Notebook](notebooks/exercise_01_tokenize.ipynb)

</div>

---

## Layout

```
exercise-01-tokenize/
├── src/ex_01_tokenise.py
├── notebooks/exercise_01_tokenize.ipynb
├── notes/
├── pyproject.toml
└── README.md
```

| Goal | How |
|------|-----|
| Demo token count | Short English sentence with `gpt2` |
| Multilingual penalty | Same idea in English vs Italian → `(mine − en) / en` |
| Family compare | `gpt2` (BPE) vs `bert-base-uncased` (WordPiece) on code-ish inputs |

---

## Quick start

**Option A — local venv** (from this folder)

```bash
uv venv && source .venv/bin/activate
uv sync
python src/ex_01_tokenise.py
```

**Option B — Docker** (from course root)

```bash
./shared/scripts/docker-run.sh ex1
```

First run downloads two small tokenizers (a few hundred KB each).

---

## What to edit

| Knob | File / variable | Notes |
|------|-----------------|-------|
| Paragraphs | `PARAGRAPH_EN` / `PARAGRAPH_MINE` in `src/ex_01_tokenise.py` | Replace `PARAGRAPH_MINE` with your language |
| Tokenizers | `TOKENIZER_A` / `TOKENIZER_B` | Any HF id (`gpt2`, `bert-base-uncased`, …) |

Results and write-up: [`notes/`](notes/).

---

## License & authorship

**Created by [Danilo Giovannico](https://github.com/dgiovannico-dev)** (Universitat Politècnica de Catalunya).

BSC Agents Course — *Transformers, LLMs, RAG and Agents: From Theory to Production*.  
Licensed under [Creative Commons BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).

---

<div align="center">
<sub>Tokenizers · multilingual penalty · created by Danilo Giovannico</sub>
</div>
