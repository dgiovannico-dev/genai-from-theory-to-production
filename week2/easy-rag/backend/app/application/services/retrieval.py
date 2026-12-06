"""Query an assistant collection via collections-manager."""

from __future__ import annotations

import os
from pathlib import Path

from app.domain.models import RetrievedChunk
from collections_manager import create_collection, query


def retrieve_chunks(
    *,
    assistant_id: str,
    query_text: str,
    collections_dir: Path,
    top_k: int,
    threshold: float,
    openai_endpoint: str,
    openai_api_key: str,
    embed_model: str,
) -> list[RetrievedChunk]:
    os.environ["OPENAI_ENDPOINT"] = openai_endpoint
    os.environ["OPENAI_API_KEY"] = openai_api_key
    os.environ["EMBED_MODEL"] = embed_model

    collections_dir.mkdir(parents=True, exist_ok=True)
    col = create_collection(
        f"assistant-{assistant_id}",
        metric="cosine",
        persist_path=str(collections_dir),
    )
    if col.count() == 0:
        return []

    hits = query(col, query_text, top_k=top_k, threshold=threshold)
    out: list[RetrievedChunk] = []
    for h in hits:
        meta = h.get("metadata") or {}
        out.append(
            RetrievedChunk(
                source=str(meta.get("source") or ""),
                title=str(meta.get("title") or meta.get("source") or "document"),
                chunk_number=int(meta.get("chunk_number") or 0),
                similarity=float(h.get("similarity") or 0.0),
                doc_url=str(meta.get("doc_url") or ""),
                md_url=str(meta.get("md_url") or ""),
                text=str(h.get("chunk") or ""),
                chunking_strategy=str(meta.get("chunking_strategy") or ""),
            )
        )
    return out
