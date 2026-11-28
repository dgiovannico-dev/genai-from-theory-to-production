"""Driven adapter: OpenAI Python SDK → LlmGateway port."""

from __future__ import annotations

from collections.abc import Iterator

from openai import OpenAI

from app.domain.errors import LlmGatewayError
from app.domain.models import (
    ChatCompletionResult,
    ChatTurnRequest,
    LlmStreamDelta,
    TokenUsage,
)


class OpenAILlmGateway:
    def __init__(self, *, base_url: str, api_key: str) -> None:
        self._client = OpenAI(base_url=base_url, api_key=api_key)

    def complete(self, request: ChatTurnRequest) -> ChatCompletionResult:
        try:
            resp = self._client.chat.completions.create(
                model=request.model,
                messages=request.messages_as_dicts(),  # type: ignore[arg-type]
                temperature=request.temperature,
            )
        except Exception as exc:  # noqa: BLE001
            raise LlmGatewayError(str(exc)) from exc

        choice = resp.choices[0]
        usage = None
        if resp.usage is not None:
            usage = TokenUsage(
                prompt_tokens=resp.usage.prompt_tokens or 0,
                completion_tokens=resp.usage.completion_tokens or 0,
                total_tokens=resp.usage.total_tokens or 0,
            )

        return ChatCompletionResult(
            content=choice.message.content or "",
            model=resp.model,
            finish_reason=choice.finish_reason,
            usage=usage,
            request=request,
        )

    def stream(self, request: ChatTurnRequest) -> Iterator[LlmStreamDelta]:
        try:
            try:
                stream = self._client.chat.completions.create(
                    model=request.model,
                    messages=request.messages_as_dicts(),  # type: ignore[arg-type]
                    temperature=request.temperature,
                    stream=True,
                    stream_options={"include_usage": True},
                )
            except TypeError:
                stream = self._client.chat.completions.create(
                    model=request.model,
                    messages=request.messages_as_dicts(),  # type: ignore[arg-type]
                    temperature=request.temperature,
                    stream=True,
                )
        except Exception as exc:  # noqa: BLE001
            raise LlmGatewayError(str(exc)) from exc

        try:
            for chunk in stream:
                usage = None
                if chunk.usage is not None:
                    usage = TokenUsage(
                        prompt_tokens=chunk.usage.prompt_tokens or 0,
                        completion_tokens=chunk.usage.completion_tokens or 0,
                        total_tokens=chunk.usage.total_tokens or 0,
                    )
                content = None
                finish_reason = None
                if chunk.choices:
                    delta = chunk.choices[0].delta
                    finish_reason = chunk.choices[0].finish_reason
                    content = delta.content or None
                yield LlmStreamDelta(
                    content=content,
                    finish_reason=finish_reason,
                    usage=usage,
                    model=getattr(chunk, "model", None) or request.model,
                )
        except Exception as exc:  # noqa: BLE001
            raise LlmGatewayError(str(exc)) from exc
