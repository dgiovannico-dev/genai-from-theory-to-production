"""Fill the assistant prompt template with whole-document context."""

from __future__ import annotations

from typing import Any

from app.domain.errors import AssistantValidationError, ChatValidationError
from app.domain.models import Assistant, ChatMessage


REQUIRED_GAPS = ("{context}", "{user_input}")


def validate_prompt_template(template: str) -> None:
    missing = [gap for gap in REQUIRED_GAPS if gap not in template]
    if missing:
        raise AssistantValidationError(
            "prompt_template must include " + " and ".join(REQUIRED_GAPS)
        )


def _user_text(content: str | list[dict[str, Any]]) -> str:
    if isinstance(content, str):
        return content
    parts: list[str] = []
    for part in content:
        if isinstance(part, dict) and part.get("type") == "text":
            parts.append(str(part.get("text") or ""))
    return "\n".join(p for p in parts if p).strip()


def fill_template(template: str, *, context: str, user_input: str) -> str:
    return (
        template.replace("{context}", context).replace("{user_input}", user_input)
    )


def build_rag_messages(
    assistant: Assistant,
    document_text: str,
    conversation: list[ChatMessage],
) -> tuple[list[ChatMessage], str]:
    """Build LLM messages: system + history with every user turn filled.

    Returns (messages_for_llm, latest_filled_prompt).
    """
    if not conversation:
        raise ChatValidationError("messages must not be empty")

    llm_messages: list[ChatMessage] = [
        ChatMessage(role="system", content=assistant.system_prompt),
    ]
    latest_filled = ""

    for message in conversation:
        if message.role == "system":
            continue
        if message.role == "user":
            text = _user_text(message.content).strip()
            if not text:
                raise ChatValidationError("user message must not be empty")
            filled = fill_template(
                assistant.prompt_template,
                context=document_text,
                user_input=text,
            )
            latest_filled = filled
            llm_messages.append(ChatMessage(role="user", content=filled))
        else:
            llm_messages.append(message)

    if not latest_filled:
        raise ChatValidationError("conversation must include a user message")

    return llm_messages, latest_filled
