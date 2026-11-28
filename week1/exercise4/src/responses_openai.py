# Author: Danilo Giovannico (Universitat Politècnica de Catalunya)

"""
Responses API — OpenAI ONLY.

Chat Completions (/v1/chat/completions) is the shared wire format.
/v1/responses is OpenAI-oriented (may fail on older Ollama builds).

Needs a real OpenAI key in .env:
  OPENAI_ENDPOINT=https://api.openai.com/v1
  OPENAI_API_KEY=sk-...
  MODEL=gpt-4.1-mini
"""
import os
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

EX_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(EX_ROOT / ".env")

client = OpenAI(
    base_url=os.environ.get("OPENAI_ENDPOINT", "https://api.openai.com/v1"),
    api_key=os.environ.get("OPENAI_API_KEY"),
)
model = os.environ.get("MODEL", "gpt-4.1-mini")

resp = client.responses.create(
    model=model,
    input="Say hello in one sentence.",
)

print(resp.output_text)
print("---")
print(resp)
