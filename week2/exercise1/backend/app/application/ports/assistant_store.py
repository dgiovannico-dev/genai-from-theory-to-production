"""Outbound port: persist assistants and their plain-text documents."""

from __future__ import annotations

from typing import Protocol

from app.domain.models import Assistant


class AssistantStore(Protocol):
    def list_assistants(self) -> list[Assistant]:
        """Return all assistants."""

    def get(self, assistant_id: str) -> Assistant | None:
        """Return one assistant or None."""

    def create(
        self,
        *,
        name: str,
        system_prompt: str,
        prompt_template: str,
    ) -> Assistant:
        """Create and persist a new assistant."""

    def save_document(
        self,
        assistant_id: str,
        *,
        filename: str,
        text: str,
    ) -> Assistant:
        """Store the assistant document and update metadata."""

    def read_document(self, assistant_id: str) -> str:
        """Return the full document text for an assistant."""
