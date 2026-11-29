"""Create / list / upload document for assistants."""

from __future__ import annotations

from app.application.ports.assistant_store import AssistantStore
from app.domain.errors import AssistantNotFoundError
from app.domain.models import Assistant


class ManageAssistantsUseCase:
    def __init__(self, store: AssistantStore) -> None:
        self._store = store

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

    def upload_document(
        self,
        assistant_id: str,
        *,
        filename: str,
        text: str,
    ) -> Assistant:
        return self._store.save_document(
            assistant_id,
            filename=filename,
            text=text,
        )
