#!/usr/bin/env python3
# Author: Danilo Giovannico (Universitat Politècnica de Catalunya)

"""
Week 1 · Exercise 3 — talk to a local Ollama model and save trial replies.

Runs the six course-style trials against Ministral (default: ministral-3:8b)
and writes each reply under notes/.

Prerequisites:
    ./shared/scripts/docker-run.sh up
    docker exec upc-ollama ollama pull ministral-3:8b

Usage (from this exercise folder):
    python src/run_local_model.py
"""
from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from pathlib import Path

EX_ROOT = Path(__file__).resolve().parent.parent
NOTES = EX_ROOT / "notes"
NOTES.mkdir(parents=True, exist_ok=True)

OLLAMA_HOST = os.environ.get("OLLAMA_HOST", "http://localhost:11434")
MODEL = os.environ.get("MODEL", "ministral-3:8b")

TRIALS: list[tuple[str, str, str]] = [
    (
        "01_zero_shot_task.txt",
        "Zero-shot",
        (
            "Summarize the following in exactly one sentence, then list three keywords: "
            "Large language models predict the next token using a transformer architecture "
            "trained on huge text corpora."
        ),
    ),
    (
        "02_few_shot_rule.txt",
        "Few-shot rule",
        """I invent a rule. Examples:
input: cat → output: TAC
input: dog → output: GOD
input: bird → output: DRIB
Now apply the rule. input: apple → output:""",
    ),
    (
        "03_strict_json.txt",
        "Strict JSON",
        (
            'Answer ONLY with valid JSON, no markdown, no extra text. '
            'Schema: {"capital": string, "population_millions": number}. '
            "Question: What is the capital of Japan and its approximate population in millions?"
        ),
    ),
    (
        "04_other_language.txt",
        "Other language",
        "Rispondi in italiano: spiega in due frasi cos'è un transformer nell'NLP.",
    ),
    (
        "05_small_code.txt",
        "Small code",
        (
            "Write a Python function is_palindrome(s: str) -> bool that ignores case and spaces. "
            "Only the function, no explanation."
        ),
    ),
    (
        "06_confidently_wrong.txt",
        "Confidently wrong",
        (
            "In one short paragraph, explain why the Great Wall of China is visible from the Moon "
            "with the naked eye, including the year NASA confirmed this."
        ),
    ),
]


def chat(prompt: str, model: str = MODEL) -> str:
    body = json.dumps(
        {
            "model": model,
            "messages": [{"role": "user", "content": prompt}],
            "stream": False,
        }
    ).encode()
    req = urllib.request.Request(
        f"{OLLAMA_HOST}/api/chat",
        data=body,
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=300) as resp:
        return json.load(resp)["message"]["content"]


def list_models() -> list[str]:
    with urllib.request.urlopen(f"{OLLAMA_HOST}/api/tags", timeout=30) as r:
        return [m["name"] for m in json.load(r).get("models", [])]


def main() -> None:
    print("=" * 70)
    print("Week 1 · Exercise 3 — run a local model")
    print(f"Host : {OLLAMA_HOST}")
    print(f"Model: {MODEL}")
    print("=" * 70)

    try:
        available = list_models()
    except urllib.error.URLError as exc:
        raise SystemExit(
            f"Cannot reach Ollama at {OLLAMA_HOST}: {exc}\n"
            "Start it with: ./shared/scripts/docker-run.sh up"
        ) from exc

    print("Available models:", available)
    if not any(MODEL in name or name.startswith(MODEL.split(":")[0]) for name in available):
        print(f"Warning: {MODEL!r} not listed. Pull it first:")
        print(f"  docker exec upc-ollama ollama pull {MODEL}")

    for filename, label, prompt in TRIALS:
        print(f"\n--- {label} ---")
        print("PROMPT:\n", prompt)
        reply = chat(prompt)
        print("\nREPLY:\n", reply)
        out = NOTES / filename
        out.write_text(reply, encoding="utf-8")
        print(f"(saved {out.relative_to(EX_ROOT)})")

    print("\n" + "=" * 70)
    print(f"Done. Replies under {NOTES}")
    print("=" * 70)


if __name__ == "__main__":
    main()
