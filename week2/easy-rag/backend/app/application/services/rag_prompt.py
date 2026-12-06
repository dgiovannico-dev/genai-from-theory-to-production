"""Fill {context}/{user_input}; format retrieved chunks with provenance."""

from __future__ import annotations

from typing import Any

from app.domain.errors import AssistantValidationError, ChatValidationError
from app.domain.models import Assistant, ChatMessage, RetrievedChunk

REQUIRED_GAPS = ("{context}", "{user_input}")
REFUSAL_TEXT = (
    "I don't know — none of the uploaded documents passed the similarity "
    "threshold for this question, so I will not answer from noise."
)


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
    return template.replace("{context}", context).replace("{user_input}", user_input)


def format_context(chunks: list[RetrievedChunk]) -> str:
    blocks: list[str] = []
    for h in chunks:
        blocks.append(
            f"[{h.title} · chunk {h.chunk_number} · {h.doc_url} "
            f"· similarity {h.similarity:.3f}]\n{h.text}"
        )
    return "\n\n".join(blocks)


def latest_user_text(conversation: list[ChatMessage]) -> str:
    for message in reversed(conversation):
        if message.role == "user":
            text = _user_text(message.content).strip()
            if text:
                return text
    raise ChatValidationError("conversation must include a user message")


def build_dynamic_rag_messages(
    assistant: Assistant,
    conversation: list[ChatMessage],
    chunks: list[RetrievedChunk],
) -> tuple[list[ChatMessage], str]:
    """System + bare history + current user turn filled with retrieved context."""
    if not conversation:
        raise ChatValidationError("messages must not be empty")

    user_input = latest_user_text(conversation)
    context = format_context(chunks)
    filled = fill_template(
        assistant.prompt_template,
        context=context,
        user_input=user_input,
    )

    llm_messages: list[ChatMessage] = [
        ChatMessage(role="system", content=assistant.system_prompt),
    ]
    # Keep prior turns bare (no re-injection of old retrieval).
    for message in conversation[:-1]:
        if message.role == "system":
            continue
        llm_messages.append(message)

    last = conversation[-1]
    if last.role != "user":
        raise ChatValidationError("last message must be from the user")
    llm_messages.append(ChatMessage(role="user", content=filled))
    return llm_messages, filled
