# Exercise 1 — notes

I ran `src/ex_01_tokenise.py` (and the notebook) with `gpt2` and `bert-base-uncased`.

## Demo sentence

Text: `"The model never sees the letters in strawberry."`  
Tokenizer: `gpt2`  
Token count: **9**

Even this short English sentence is already several tokens.

## Multilingual penalty (Italian vs English)

| | Tokens |
|--|--------|
| English | 38 |
| Italian | 69 |
| Penalty `(mine − en) / en` | **+81.6%** |

Italian needed roughly 82% more tokens than English for the same idea. Looking at the results, that gap is large. My reading is that GPT-2’s BPE grew mostly from English text, so accents and Italian endings get split into smaller pieces. In practice, the same content uses more of the context window in Italian.

## Tokenizer comparison

| Input | gpt2 | bert-base-uncased |
|-------|------|-------------------|
| python function | 26 | 22 |
| JSON blob | 36 | 45 |
| regex-heavy line | 41 | 44 |
| whitespace-heavy | 20 | 5 |

I noticed that the python snippet is almost a tie. JSON costs more under BERT (quotes and punctuation). The regex line is nearly tied. The clearest gap is whitespace-heavy: GPT-2 keeps newlines and tabs, while BERT drops most of that whitespace.

This helped me understand that “length” depends on the tokenizer family, not only on the text.
