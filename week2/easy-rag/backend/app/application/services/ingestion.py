"""Ingest a document into an assistant collection (markitdown → static → chunk → insert)."""

from __future__ import annotations

import datetime
import re
import shutil
from pathlib import Path

from markitdown import MarkItDown

from app.application.services.chunking import chunk_by_chars, chunk_by_sections
from app.domain.errors import AssistantValidationError
from app.domain.models import IngestedDocument
from collections_manager import create_collection, insert


def _safe_stem(name: str) -> str:
    stem = Path(name).stem.strip() or "document"
    return re.sub(r"[^a-zA-Z0-9._-]+", "_", stem)[:80] or "document"


def ingest_file(
    *,
    assistant_id: str,
    filename: str,
    raw_bytes: bytes,
    static_dir: Path,
    collections_dir: Path,
    strategy: str,
    chunk_size: int,
    chunk_overlap: int,
    heading_level: int,
    openai_endpoint: str,
    openai_api_key: str,
    embed_model: str,
) -> IngestedDocument:
    if not raw_bytes:
        raise AssistantValidationError("document is empty")

    clean_name = Path(filename).name.strip() or "document.bin"
    stem = _safe_stem(clean_name)
    source = f"{assistant_id}__{stem}"
    assistant_static = static_dir / assistant_id
    assistant_static.mkdir(parents=True, exist_ok=True)

    original_path = assistant_static / clean_name
    # Avoid clobbering different uploads with the same name.
    if original_path.exists():
        stamp = datetime.datetime.now().strftime("%H%M%S")
        original_path = assistant_static / f"{stem}_{stamp}{Path(clean_name).suffix}"
        clean_name = original_path.name
        source = f"{assistant_id}__{_safe_stem(clean_name)}"
    original_path.write_bytes(raw_bytes)

    # markitdown needs a path on disk
    try:
        result = MarkItDown().convert(str(original_path))
        markdown = (result.text_content or "").strip()
        title = (result.title or stem).strip() or stem
    except Exception as exc:  # noqa: BLE001
        raise AssistantValidationError(f"could not convert document: {exc}") from exc

    if not markdown:
        raise AssistantValidationError("document converted to empty markdown")

    md_name = f"{Path(clean_name).stem}.md"
    md_path = assistant_static / md_name
    md_path.write_text(markdown, encoding="utf-8")

    if strategy == "sections":
        chunks = chunk_by_sections(markdown, level=heading_level)
        strategy_label = f"sections(level={heading_level})"
    elif strategy == "chars":
        chunks = chunk_by_chars(markdown, size=chunk_size, overlap=chunk_overlap)
        strategy_label = f"chars(size={chunk_size},overlap={chunk_overlap})"
    else:
        raise AssistantValidationError("chunk_strategy must be 'chars' or 'sections'")

    if not chunks:
        raise AssistantValidationError("chunking produced no chunks")

    # collections_manager reads OPENAI_ENDPOINT / EMBED_MODEL from env.
    import os

    os.environ["OPENAI_ENDPOINT"] = openai_endpoint
    os.environ["OPENAI_API_KEY"] = openai_api_key
    os.environ["EMBED_MODEL"] = embed_model

    collection_name = f"assistant-{assistant_id}"
    collections_dir.mkdir(parents=True, exist_ok=True)
    col = create_collection(
        collection_name,
        description=f"EASY-RAG collection for {assistant_id}",
        metric="cosine",
        persist_path=str(collections_dir),
    )

    doc_url = f"/static/{assistant_id}/{clean_name}"
    md_url = f"/static/{assistant_id}/{md_name}"
    ingested_at = datetime.date.today().isoformat()

    inserted = 0
    for n, chunk in enumerate(chunks):
        meta = {
            "source": source,
            "title": title,
            "doc_url": doc_url,
            "md_url": md_url,
            "chunk_number": n,
            "chunking_strategy": strategy_label,
            "ingested_at": ingested_at,
            "assistant_id": assistant_id,
        }
        result = insert(col, chunk, meta)
        if result["ok"]:
            inserted += 1
        elif result.get("error"):
            # duplicate id — skip
            pass

    if inserted == 0:
        raise AssistantValidationError("no chunks were inserted into the collection")

    return IngestedDocument(
        source=source,
        title=title,
        filename=clean_name,
        doc_url=doc_url,
        md_url=md_url,
        chunk_count=inserted,
        chunking_strategy=strategy_label,
        ingested_at=ingested_at,
    )
