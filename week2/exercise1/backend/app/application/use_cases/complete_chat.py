"""Baseline use case: one-shot chat completion (plain or RAG)."""

from __future__ import annotations

from app.application.ports.assistant_store import AssistantStore
from app.application.ports.llm_gateway import LlmGateway
from app.application.ports.runtime_config import RuntimeConfig
from app.application.services.rag_prompt import build_rag_messages
from app.domain.errors import ChatValidationError, LlmGatewayError
from app.domain.models import ChatCompletionResult, ChatMessage, ChatTurnRequest


class CompleteChatUseCase:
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
        stream_flag: bool = False,
        assistant_id: str | None = None,
    ) -> ChatCompletionResult:
        if stream_flag:
            raise ChatValidationError("Use the stream endpoint for streaming")

        filled_prompt: str | None = None
        llm_messages = messages

        if assistant_id:
            assistant = self._store.get(assistant_id)
            if assistant is None:
                from app.domain.errors import AssistantNotFoundError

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

        try:
            result = self._llm.complete(request)
        except LlmGatewayError:
            raise
        except Exception as exc:  # noqa: BLE001
            raise LlmGatewayError(str(exc)) from exc

        return ChatCompletionResult(
            content=result.content,
            model=result.model,
            finish_reason=result.finish_reason,
            usage=result.usage,
            request=result.request,
            filled_prompt=filled_prompt,
        )
