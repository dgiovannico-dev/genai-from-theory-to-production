from __future__ import annotations

from typing import Protocol

from app.domain.models import Assistant, IngestedDocument


class AssistantStore(Protocol):
    def list_assistants(self) -> list[Assistant]: ...

    def get(self, assistant_id: str) -> Assistant | None: ...

    def create(
        self,
        *,
        name: str,
        system_prompt: str,
        prompt_template: str,
    ) -> Assistant: ...

    def add_document(self, assistant_id: str, document: IngestedDocument) -> Assistant: ...
