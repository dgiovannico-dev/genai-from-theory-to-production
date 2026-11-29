"""JSON-file assistant store — simple disk persistence, no database."""

from __future__ import annotations

import json
import re
import uuid
from pathlib import Path

from app.application.services.rag_prompt import validate_prompt_template
from app.domain.errors import (
    AssistantNotFoundError,
    AssistantValidationError,
    DocumentMissingError,
)
from app.domain.models import Assistant


class JsonAssistantStore:
    def __init__(self, data_dir: Path) -> None:
        self._data_dir = data_dir
        self._docs_dir = data_dir / "docs"
        self._index_path = data_dir / "assistants.json"
        self._data_dir.mkdir(parents=True, exist_ok=True)
        self._docs_dir.mkdir(parents=True, exist_ok=True)
        if not self._index_path.exists():
            self._write_index([])

    def list_assistants(self) -> list[Assistant]:
        return [self._from_dict(row) for row in self._read_index()]

    def get(self, assistant_id: str) -> Assistant | None:
        for row in self._read_index():
            if row.get("id") == assistant_id:
                return self._from_dict(row)
        return None

    def create(
        self,
        *,
        name: str,
        system_prompt: str,
        prompt_template: str,
    ) -> Assistant:
        name = name.strip()
        system_prompt = system_prompt.strip()
        prompt_template = prompt_template.strip()
        if not name:
            raise AssistantValidationError("name is required")
        if not system_prompt:
            raise AssistantValidationError("system_prompt is required")
        validate_prompt_template(prompt_template)

        assistant = Assistant(
            id=str(uuid.uuid4()),
            name=name,
            system_prompt=system_prompt,
            prompt_template=prompt_template,
            document_filename=None,
        )
        rows = self._read_index()
        rows.append(assistant.to_dict())
        self._write_index(rows)
        return assistant

    def save_document(
        self,
        assistant_id: str,
        *,
        filename: str,
        text: str,
    ) -> Assistant:
        assistant = self.get(assistant_id)
        if assistant is None:
            raise AssistantNotFoundError(f"assistant not found: {assistant_id}")

        clean_name = Path(filename).name.strip() or "document.txt"
        if not clean_name.lower().endswith(".txt"):
            raise AssistantValidationError("only plain-text .txt files are supported")
        body = text.strip()
        if not body:
            raise AssistantValidationError("document is empty")

        safe_stem = re.sub(r"[^a-zA-Z0-9._-]+", "_", Path(clean_name).stem) or "document"
        stored_name = f"{assistant_id}__{safe_stem}.txt"
        path = self._docs_dir / stored_name
        path.write_text(body + "\n", encoding="utf-8")

        # Drop previous document file if the name changed.
        if assistant.document_filename and assistant.document_filename != stored_name:
            old = self._docs_dir / assistant.document_filename
            if old.exists():
                old.unlink()

        updated = Assistant(
            id=assistant.id,
            name=assistant.name,
            system_prompt=assistant.system_prompt,
            prompt_template=assistant.prompt_template,
            document_filename=stored_name,
        )
        rows = self._read_index()
        for i, row in enumerate(rows):
            if row.get("id") == assistant_id:
                rows[i] = updated.to_dict()
                break
        self._write_index(rows)
        return updated

    def read_document(self, assistant_id: str) -> str:
        assistant = self.get(assistant_id)
        if assistant is None:
            raise AssistantNotFoundError(f"assistant not found: {assistant_id}")
        if not assistant.document_filename:
            raise DocumentMissingError(
                "upload a plain-text document before chatting with this assistant"
            )
        path = self._docs_dir / assistant.document_filename
        if not path.exists():
            raise DocumentMissingError("assistant document file is missing on disk")
        return path.read_text(encoding="utf-8")

    def _read_index(self) -> list[dict]:
        raw = self._index_path.read_text(encoding="utf-8")
        data = json.loads(raw or "[]")
        if not isinstance(data, list):
            return []
        return data

    def _write_index(self, rows: list[dict]) -> None:
        self._index_path.write_text(
            json.dumps(rows, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )

    @staticmethod
    def _from_dict(row: dict) -> Assistant:
        return Assistant(
            id=str(row["id"]),
            name=str(row["name"]),
            system_prompt=str(row["system_prompt"]),
            prompt_template=str(row["prompt_template"]),
            document_filename=row.get("document_filename"),
        )
