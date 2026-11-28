"""Outbound port: talk to an OpenAI-compatible chat model."""

from __future__ import annotations

from collections.abc import Iterator
from typing import Protocol

from app.domain.models import ChatCompletionResult, ChatTurnRequest, LlmStreamDelta


class LlmGateway(Protocol):
    def complete(self, request: ChatTurnRequest) -> ChatCompletionResult:
        """Return a full assistant message for the turn."""

    def stream(self, request: ChatTurnRequest) -> Iterator[LlmStreamDelta]:
        """Yield incremental deltas for the same turn."""
