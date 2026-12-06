"""Stream chat with dynamic RAG retrieval + provenance on done."""

from __future__ import annotations

from collections.abc import Iterator

from app.application.ports.assistant_store import AssistantStore
from app.application.ports.llm_gateway import LlmGateway
from app.application.services.rag_prompt import (
    REFUSAL_TEXT,
    build_dynamic_rag_messages,
    latest_user_text,
)
from app.application.services.retrieval import retrieve_chunks
from app.domain.errors import (
    AssistantNotFoundError,
    ChatValidationError,
    DocumentMissingError,
    LlmGatewayError,
)
from app.domain.models import ChatMessage, ChatTurnRequest, StreamEvent, TokenUsage
from app.infrastructure.settings import Settings


class StreamChatUseCase:
    def __init__(
        self,
        llm: LlmGateway,
        settings: Settings,
        store: AssistantStore,
    ) -> None:
        self._llm = llm
        self._settings = settings
        self._store = store

    def execute(
        self,
        messages: list[ChatMessage],
        temperature: float = 0.7,
        *,
        assistant_id: str | None = None,
    ) -> Iterator[StreamEvent]:
        if not assistant_id:
            raise ChatValidationError("assistant_id is required for EASY-RAG")

        assistant = self._store.get(assistant_id)
        if assistant is None:
            raise AssistantNotFoundError(f"assistant not found: {assistant_id}")
        if not assistant.documents:
            raise DocumentMissingError(
                "upload at least one document before chatting with this assistant"
            )

        query_text = latest_user_text(messages)
        chunks = retrieve_chunks(
            assistant_id=assistant_id,
            query_text=query_text,
            collections_dir=self._settings.collections_path,
            top_k=self._settings.top_k,
            threshold=self._settings.similarity_threshold,
            openai_endpoint=self._settings.base_url,
            openai_api_key=self._settings.api_key,
            embed_model=self._settings.embed_model,
        )
        provenance = [c.to_dict() for c in chunks]

        if not chunks:
            yield StreamEvent(
                type="meta",
                request_echo={"model": self._settings.model, "messages": [], "temperature": temperature},
                filled_prompt=None,
                provenance=[],
                refused=True,
            )
            yield StreamEvent(type="token", content=REFUSAL_TEXT)
            yield StreamEvent(
                type="done",
                usage=TokenUsage(0, 0, 0),
                finish_reason="stop",
                model=self._settings.model,
                provenance=[],
                refused=True,
            )
            return

        llm_messages, filled_prompt = build_dynamic_rag_messages(
            assistant, messages, chunks
        )
        try:
            request = ChatTurnRequest(
                messages=tuple(llm_messages),
                temperature=temperature,
                model=self._settings.model,
            )
        except ValueError as exc:
            raise ChatValidationError(str(exc)) from exc

        yield StreamEvent(
            type="meta",
            request_echo=request.echo_payload(),
            filled_prompt=filled_prompt,
            provenance=provenance,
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
            provenance=provenance,
        )
