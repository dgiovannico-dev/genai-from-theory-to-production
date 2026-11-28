"""Advanced use case: token stream as domain StreamEvents."""

from __future__ import annotations

from collections.abc import Iterator

from app.application.ports.llm_gateway import LlmGateway
from app.application.ports.runtime_config import RuntimeConfig
from app.domain.errors import ChatValidationError, LlmGatewayError
from app.domain.models import ChatMessage, ChatTurnRequest, StreamEvent, TokenUsage


class StreamChatUseCase:
    def __init__(self, llm: LlmGateway, config: RuntimeConfig) -> None:
        self._llm = llm
        self._config = config

    def execute(
        self,
        messages: list[ChatMessage],
        temperature: float = 0.7,
    ) -> Iterator[StreamEvent]:
        try:
            request = ChatTurnRequest(
                messages=tuple(messages),
                temperature=temperature,
                model=self._config.model,
            )
        except ValueError as exc:
            raise ChatValidationError(str(exc)) from exc

        yield StreamEvent(type="meta", request_echo=request.echo_payload())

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
        )
