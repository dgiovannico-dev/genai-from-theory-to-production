#!/usr/bin/env python3
"""Run the same Exercise 4 prompt at temperature 0.0 and 1.5 a couple of times each."""
import os
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

EX_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(EX_ROOT / ".env")

client = OpenAI(
    base_url=os.environ.get("OPENAI_ENDPOINT", "http://localhost:11434/v1"),
    api_key=os.environ.get("OPENAI_API_KEY", "ollama"),
)
model = os.environ.get("MODEL", "ministral-3:8b")

for t in [0.0, 0.0, 1.5, 1.5]:
    resp = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": "You are a terse assistant."},
            {"role": "user", "content": "Say hello in one sentence."},
        ],
        temperature=t,
    )
    print(f"temperature={t}")
    print(resp.choices[0].message.content)
    print("usage:", resp.usage)
    print("finish_reason:", resp.choices[0].finish_reason)
    print("---")
