"""Advanced use case: token stream as domain StreamEvents (plain or RAG)."""

from __future__ import annotations

from collections.abc import Iterator

from app.application.ports.assistant_store import AssistantStore
from app.application.ports.llm_gateway import LlmGateway
from app.application.ports.runtime_config import RuntimeConfig
from app.application.services.rag_prompt import build_rag_messages
from app.domain.errors import (
    AssistantNotFoundError,
    ChatValidationError,
    LlmGatewayError,
)
from app.domain.models import ChatMessage, ChatTurnRequest, StreamEvent, TokenUsage


class StreamChatUseCase:
    def __init__(
        self,
        llm: LlmGateway,
        config: RuntimeConfig,
        store: AssistantStore,
    ) -> None:
        self._llm = llm
        self._config = config
        self._store = store

    def execute(
        self,
        messages: list[ChatMessage],
        temperature: float = 0.7,
        *,
        assistant_id: str | None = None,
    ) -> Iterator[StreamEvent]:
        filled_prompt: str | None = None
        llm_messages = messages

        if assistant_id:
            assistant = self._store.get(assistant_id)
            if assistant is None:
                raise AssistantNotFoundError(f"assistant not found: {assistant_id}")
            document = self._store.read_document(assistant_id)
            llm_messages, filled_prompt = build_rag_messages(
                assistant,
                document,
                messages,
            )

        try:
            request = ChatTurnRequest(
                messages=tuple(llm_messages),
                temperature=temperature,
                model=self._config.model,
            )
        except ValueError as exc:
            raise ChatValidationError(str(exc)) from exc

        yield StreamEvent(
            type="meta",
            request_echo=request.echo_payload(),
            filled_prompt=filled_prompt,
        )

        usage: TokenUsage | None = None
        finish_reason: str | None = None
        model = request.model

        try:
            for delta in self._llm.stream(request):
                if delta.usage is not None:
                    usage = delta.usage
                if delta.model:
                    model = delta.model
                if delta.finish_reason:
                    finish_reason = delta.finish_reason
                if delta.content:
                    yield StreamEvent(type="token", content=delta.content)
        except LlmGatewayError as exc:
            yield StreamEvent(type="error", detail=str(exc))
            return
        except Exception as exc:  # noqa: BLE001
            yield StreamEvent(type="error", detail=str(exc))
            return

        yield StreamEvent(
            type="done",
            usage=usage,
            finish_reason=finish_reason,
            model=model,
            filled_prompt=filled_prompt,
        )
