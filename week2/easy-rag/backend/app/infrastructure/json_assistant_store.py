"""JSON-file assistant store — simple disk persistence, no database."""

from __future__ import annotations

import json
import uuid
from pathlib import Path

from app.application.services.rag_prompt import validate_prompt_template
from app.domain.errors import AssistantNotFoundError, AssistantValidationError
from app.domain.models import Assistant, IngestedDocument


class JsonAssistantStore:
    def __init__(self, data_dir: Path) -> None:
        self._data_dir = data_dir
        self._index_path = data_dir / "assistants.json"
        self._data_dir.mkdir(parents=True, exist_ok=True)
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
            documents=(),
        )
        rows = self._read_index()
        rows.append(assistant.to_dict())
        self._write_index(rows)
        return assistant

    def add_document(self, assistant_id: str, document: IngestedDocument) -> Assistant:
        assistant = self.get(assistant_id)
        if assistant is None:
            raise AssistantNotFoundError(f"assistant not found: {assistant_id}")

        docs = list(assistant.documents) + [document]
        updated = Assistant(
            id=assistant.id,
            name=assistant.name,
            system_prompt=assistant.system_prompt,
            prompt_template=assistant.prompt_template,
            documents=tuple(docs),
            collection_name=f"assistant-{assistant.id}",
        )
        rows = self._read_index()
        for i, row in enumerate(rows):
            if row.get("id") == assistant_id:
                rows[i] = updated.to_dict()
                break
        self._write_index(rows)
        return updated

    def _read_index(self) -> list[dict]:
        if not self._index_path.exists():
            self._data_dir.mkdir(parents=True, exist_ok=True)
            self._write_index([])
            return []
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
        docs_raw = row.get("documents") or []
        docs: list[IngestedDocument] = []
        for d in docs_raw:
            docs.append(
                IngestedDocument(
                    source=str(d.get("source") or ""),
                    title=str(d.get("title") or ""),
                    filename=str(d.get("filename") or ""),
                    doc_url=str(d.get("doc_url") or ""),
                    md_url=str(d.get("md_url") or ""),
                    chunk_count=int(d.get("chunk_count") or 0),
                    chunking_strategy=str(d.get("chunking_strategy") or ""),
                    ingested_at=str(d.get("ingested_at") or ""),
                )
            )
        return Assistant(
            id=str(row["id"]),
            name=str(row["name"]),
            system_prompt=str(row["system_prompt"]),
            prompt_template=str(row["prompt_template"]),
            documents=tuple(docs),
            collection_name=str(row.get("collection_name") or f"assistant-{row['id']}"),
        )
