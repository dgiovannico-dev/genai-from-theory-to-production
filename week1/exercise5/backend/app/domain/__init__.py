"""Domain layer — pure types and rules, no frameworks."""

from .errors import ChatValidationError, LlmGatewayError
from .models import (
    ChatCompletionResult,
    ChatMessage,
    ChatRole,
    ChatTurnRequest,
    HealthStatus,
    LlmStreamDelta,
    StreamEvent,
    TokenUsage,
)

__all__ = [
    "ChatCompletionResult",
    "ChatMessage",
    "ChatRole",
    "ChatTurnRequest",
    "ChatValidationError",
    "HealthStatus",
    "LlmGatewayError",
    "LlmStreamDelta",
    "StreamEvent",
    "TokenUsage",
]
