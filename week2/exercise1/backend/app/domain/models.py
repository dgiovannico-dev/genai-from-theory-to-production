"""Chat + assistant domain models — no FastAPI / OpenAI imports."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Literal

ChatRole = Literal["system", "user", "assistant"]
StreamEventType = Literal["meta", "token", "done", "error"]


@dataclass(frozen=True)
class ChatMessage:
    role: ChatRole
    content: str | list[dict[str, Any]]

    def to_dict(self) -> dict[str, Any]:
        return {"role": self.role, "content": self.content}


@dataclass(frozen=True)
class TokenUsage:
    prompt_tokens: int
    completion_tokens: int
    total_tokens: int

    def to_dict(self) -> dict[str, int]:
        return {
            "prompt_tokens": self.prompt_tokens,
            "completion_tokens": self.completion_tokens,
            "total_tokens": self.total_tokens,
        }


@dataclass(frozen=True)
class ChatTurnRequest:
    messages: tuple[ChatMessage, ...]
    temperature: float = 0.7
    model: str = ""

    def __post_init__(self) -> None:
        if not self.messages:
            raise ValueError("messages must not be empty")
        if not (0.0 <= self.temperature <= 2.0):
            raise ValueError("temperature must be between 0 and 2")

    def messages_as_dicts(self) -> list[dict[str, Any]]:
        return [m.to_dict() for m in self.messages]

    def echo_payload(self) -> dict[str, Any]:
        return {
            "model": self.model,
            "messages": self.messages_as_dicts(),
            "temperature": self.temperature,
        }


@dataclass(frozen=True)
class ChatCompletionResult:
    content: str
    model: str
    finish_reason: str | None
    usage: TokenUsage | None
    request: ChatTurnRequest
    filled_prompt: str | None = None


@dataclass(frozen=True)
class LlmStreamDelta:
    """One piece of a streamed LLM response (adapter → use case)."""

    content: str | None = None
    finish_reason: str | None = None
    usage: TokenUsage | None = None
    model: str | None = None


@dataclass(frozen=True)
class StreamEvent:
    """Event the application emits toward the presentation layer."""

    type: StreamEventType
    content: str | None = None
    request_echo: dict[str, Any] | None = None
    usage: TokenUsage | None = None
    finish_reason: str | None = None
    model: str | None = None
    detail: str | None = None
    filled_prompt: str | None = None

    def to_dict(self) -> dict[str, Any]:
        payload: dict[str, Any] = {"type": self.type}
        if self.content is not None:
            payload["content"] = self.content
        if self.request_echo is not None:
            payload["request_echo"] = self.request_echo
        if self.usage is not None:
            payload["usage"] = self.usage.to_dict()
        if self.finish_reason is not None:
            payload["finish_reason"] = self.finish_reason
        if self.model is not None:
            payload["model"] = self.model
        if self.detail is not None:
            payload["detail"] = self.detail
        if self.filled_prompt is not None:
            payload["filled_prompt"] = self.filled_prompt
        return payload


@dataclass(frozen=True)
class HealthStatus:
    status: str
    model: str
    base_url: str

    def to_dict(self) -> dict[str, str]:
        return {
            "status": self.status,
            "model": self.model,
            "base_url": self.base_url,
        }


@dataclass(frozen=True)
class Assistant:
    id: str
    name: str
    system_prompt: str
    prompt_template: str
    document_filename: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "name": self.name,
            "system_prompt": self.system_prompt,
            "prompt_template": self.prompt_template,
            "document_filename": self.document_filename,
            "has_document": bool(self.document_filename),
        }
