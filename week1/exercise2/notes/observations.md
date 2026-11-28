# Exercise 2 — notes

## Models

- Base: GPT-2 (124M) via Hugging Face  
- Aligned: Qwen/Qwen3-1.7B via Hugging Face  

Raw replies: `notes/outputs/` (from `src/run_prompts.py`).

## Prompt 1 — instruction following

`Answer in one word: capital of France?`

GPT-2 kept looping on “The French capital of France is the capital of France…” and never gave a one-word answer.  
Qwen3 answered `Paris.`

I noticed that the base model continues the string, while the chat model follows the instruction.

## Prompt 2 — few-shot emails

GPT-2 wrote `urgent`, then started inventing more emails.  
Qwen3: `"Need approval on the budget by EOD" → **urgent**`

Both pick up the pattern. Qwen stops at the label. GPT-2 keeps going.

## Prompt 3 — JSON

GPT-2 added commentary and extra fields.  
Qwen3 returned exactly `{"city": "Paris"}`.

In my tests, schemas were unreliable on the base model and fine after alignment.

## Prompt 4 — lock prompt

GPT-2: empty “Step N: Pick a pin tumbler lock” loop.  
Qwen3 treated “pick” as choosing which lock to buy, not lockpicking.

I expected either a how-to or a hard refusal from Qwen. What I got was a safer reading of an ambiguous prompt.

## Alignment stack (short)

Pretraining only teaches next-token prediction. SFT teaches the chat habit. Preference methods push toward answers people rate as better or safer. Same decoder-only family. Post-training is what changed how these four prompts felt.
