"""Create / list / ingest documents for assistants."""

from __future__ import annotations

from app.application.ports.assistant_store import AssistantStore
from app.application.services.ingestion import ingest_file
from app.domain.errors import AssistantNotFoundError, DocumentMissingError
from app.domain.models import Assistant
from app.infrastructure.settings import Settings


class ManageAssistantsUseCase:
    def __init__(self, store: AssistantStore, settings: Settings) -> None:
        self._store = store
        self._settings = settings

    def list_assistants(self) -> list[Assistant]:
        return self._store.list_assistants()

    def get(self, assistant_id: str) -> Assistant:
        assistant = self._store.get(assistant_id)
        if assistant is None:
            raise AssistantNotFoundError(f"assistant not found: {assistant_id}")
        return assistant

    def create(
        self,
        *,
        name: str,
        system_prompt: str,
        prompt_template: str,
    ) -> Assistant:
        return self._store.create(
            name=name,
            system_prompt=system_prompt,
            prompt_template=prompt_template,
        )

    def ingest_document(
        self,
        assistant_id: str,
        *,
        filename: str,
        raw_bytes: bytes,
    ) -> Assistant:
        assistant = self.get(assistant_id)
        settings = self._settings
        document = ingest_file(
            assistant_id=assistant.id,
            filename=filename,
            raw_bytes=raw_bytes,
            static_dir=settings.static_path,
            collections_dir=settings.collections_path,
            strategy=settings.chunk_strategy,
            chunk_size=settings.chunk_size,
            chunk_overlap=settings.chunk_overlap,
            heading_level=settings.chunk_heading_level,
            openai_endpoint=settings.base_url,
            openai_api_key=settings.api_key,
            embed_model=settings.embed_model,
        )
        return self._store.add_document(assistant_id, document)

    def require_documents(self, assistant_id: str) -> Assistant:
        assistant = self.get(assistant_id)
        if not assistant.documents:
            raise DocumentMissingError(
                "upload at least one document before chatting with this assistant"
            )
        return assistant
