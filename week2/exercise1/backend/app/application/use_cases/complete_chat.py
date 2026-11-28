"""Baseline use case: one-shot chat completion."""

from __future__ import annotations

from app.application.ports.llm_gateway import LlmGateway
from app.application.ports.runtime_config import RuntimeConfig
from app.domain.errors import ChatValidationError, LlmGatewayError
from app.domain.models import ChatCompletionResult, ChatMessage, ChatTurnRequest


class CompleteChatUseCase:
    def __init__(self, llm: LlmGateway, config: RuntimeConfig) -> None:
        self._llm = llm
        self._config = config

    def execute(
        self,
        messages: list[ChatMessage],
        temperature: float = 0.7,
        *,
        stream_flag: bool = False,
    ) -> ChatCompletionResult:
        if stream_flag:
            raise ChatValidationError("Use the stream endpoint for streaming")

        try:
            request = ChatTurnRequest(
                messages=tuple(messages),
                temperature=temperature,
                model=self._config.model,
            )
        except ValueError as exc:
            raise ChatValidationError(str(exc)) from exc

        try:
            return self._llm.complete(request)
        except LlmGatewayError:
            raise
        except Exception as exc:  # noqa: BLE001 — adapt unknown adapter failures
            raise LlmGatewayError(str(exc)) from exc
