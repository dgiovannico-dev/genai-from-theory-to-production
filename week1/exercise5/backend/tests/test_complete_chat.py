"""Use-case unit test with a fake LlmGateway (no network)."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.application.use_cases.complete_chat import CompleteChatUseCase
from app.domain.errors import ChatValidationError
from app.domain.models import (
    ChatCompletionResult,
    ChatMessage,
    ChatTurnRequest,
    TokenUsage,
)


class FakeConfig:
    model = "fake-model"
    base_url = "http://example.test/v1"


class FakeLlm:
    def complete(self, request: ChatTurnRequest) -> ChatCompletionResult:
        return ChatCompletionResult(
            content="pong",
            model=request.model,
            finish_reason="stop",
            usage=TokenUsage(1, 1, 2),
            request=request,
        )

    def stream(self, request: ChatTurnRequest):
        yield from ()


class CompleteChatTests(unittest.TestCase):
    def test_complete_chat_returns_assistant_message(self) -> None:
        uc = CompleteChatUseCase(llm=FakeLlm(), config=FakeConfig())
        result = uc.execute([ChatMessage(role="user", content="ping")])
        self.assertEqual(result.content, "pong")
        self.assertEqual(result.request.model, "fake-model")

    def test_complete_chat_rejects_stream_flag(self) -> None:
        uc = CompleteChatUseCase(llm=FakeLlm(), config=FakeConfig())
        with self.assertRaises(ChatValidationError):
            uc.execute([ChatMessage(role="user", content="x")], stream_flag=True)


if __name__ == "__main__":
    unittest.main()
