"""Two plain chunking strategies — same idea as simple-dynamic-rag."""

from __future__ import annotations

import re


def chunk_by_chars(text: str, size: int = 800, overlap: int = 100) -> list[str]:
    step = max(1, size - overlap)
    chunks: list[str] = []
    i = 0
    while i < len(text):
        piece = text[i : i + size].strip()
        if piece:
            chunks.append(piece)
        i += step
    return chunks


def chunk_by_sections(markdown: str, level: int = 2) -> list[str]:
    heading = re.compile(rf"^#{{{level}}}\s", flags=re.MULTILINE)
    starts = [m.start() for m in heading.finditer(markdown)]
    if not starts:
        return [markdown.strip()] if markdown.strip() else []
    cuts = [0] + starts + [len(markdown)]
    chunks: list[str] = []
    for a, b in zip(cuts, cuts[1:]):
        piece = markdown[a:b].strip()
        if piece:
            chunks.append(piece)
    return chunks
