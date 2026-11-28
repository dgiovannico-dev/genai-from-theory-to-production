# Exercise 3 — notes

## Setup

Apple Silicon Mac, 16 GB. Ollama in Docker (`upc-ollama`).  
Model: **ministral-3:8b** (~6 GB). The sheet also lists `:14b` (~9 GB). With Docker already using RAM I stayed on 8b.

## What worked

- Zero-shot summary + keywords  
- Few-shot reverse+uppercase → `ELPPA`  
- Italian answer on transformers  
- Usable `is_palindrome`  
- Did not play along with the Great Wall / Moon myth  

## What surprised me

I expected the made-up reverse rule to invent some other pattern. It answered `ELPPA` on the first try. That helped me understand in-context learning in a concrete way.

## Weak spots

One limitation I noticed was JSON purity. I asked for raw JSON only, but the reply still came inside a markdown fence.

Tokyo population came out as `15.74`, which looks too low next to the metro estimates people usually quote.

While correcting the myth it still threw in a very specific “NASA, 2003” claim. The main point (it is a myth) was right, but that detail felt over-confident.
