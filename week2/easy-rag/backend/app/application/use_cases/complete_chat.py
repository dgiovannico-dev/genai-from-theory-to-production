"""Baseline chat: retrieve top-K over threshold, fill template, answer or refuse."""

from __future__ import annotations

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
from app.domain.models import ChatCompletionResult, ChatMessage, ChatTurnRequest, TokenUsage
from app.infrastructure.settings import Settings


class CompleteChatUseCase:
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
        stream_flag: bool = False,
        assistant_id: str | None = None,
    ) -> ChatCompletionResult:
        if stream_flag:
            raise ChatValidationError("Use the stream endpoint for streaming")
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

        if not chunks:
            empty = ChatTurnRequest(
                messages=tuple(messages),
                temperature=temperature,
                model=self._settings.model,
            )
            return ChatCompletionResult(
                content=REFUSAL_TEXT,
                model=self._settings.model,
                finish_reason="stop",
                usage=TokenUsage(0, 0, 0),
                request=empty,
                filled_prompt=None,
                provenance=(),
                refused=True,
            )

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
            provenance=tuple(chunks),
            refused=False,
        )
