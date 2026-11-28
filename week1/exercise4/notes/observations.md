# Exercise 4 — notes

## Machine / model

Apple Silicon Mac, 16 GB. Ollama in Docker (`upc-ollama`).  
Model for the main runs: **`ministral-3:8b`** (same as Exercise 3).  
Endpoint: `http://localhost:11434/v1`.

## src/call.py

```
Hello!
---
usage        : CompletionUsage(completion_tokens=3, prompt_tokens=18, total_tokens=21, ...)
finish_reason: stop
```

## scripts/call.sh

Same Chat Completions request. Reply in the saved JSON was `Hi!`  
`usage`: prompt 18, completion 3, total 21; `finish_reason: stop`.  
Full file: `call_sh.txt`.

## Temperature (same prompt, 2× each)

| temp | run 1 | run 2 |
|------|-------|-------|
| 0.0 | Hello! | Hello! |
| 1.5 | Hi! How’s your day? | Hello there! |

At 0.0 it stuck to the same short greeting. At 1.5 the wording and length moved. The result was still a greeting, but not identical.

## Same code, other model

I only changed `MODEL=llama3.2:latest` for one run of `src/call.py` and got `Hello.` (`finish_reason: stop`). Looking at the results, the client and the JSON shape stayed the same. Config picks the weights.

## src/responses_openai.py

I do not have an OpenAI cloud key here. Against local Ollama 0.40.x, `client.responses.create` actually returned a reply. This build seems to expose `/v1/responses`. One limitation of my test is that I could not show the hard fail on Ollama that the sheet describes for older setups.
