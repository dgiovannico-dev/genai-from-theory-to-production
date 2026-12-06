from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse

from app.application.use_cases.complete_chat import CompleteChatUseCase
from app.application.use_cases.stream_chat import StreamChatUseCase
from app.domain.errors import (
    AssistantNotFoundError,
    ChatValidationError,
    DocumentMissingError,
    LlmGatewayError,
)
from app.domain.models import ChatMessage
from app.interfaces.api.dependencies import get_complete_chat, get_stream_chat
from app.interfaces.api.schemas import ChatRequestIn
from app.interfaces.api.sse import format_sse

router = APIRouter(tags=["chat"])


def _to_domain_messages(req: ChatRequestIn) -> list[ChatMessage]:
    return [ChatMessage(role=m.role, content=m.content) for m in req.messages]


@router.post("/chat")
def chat(
    req: ChatRequestIn,
    use_case: CompleteChatUseCase = Depends(get_complete_chat),
) -> dict[str, Any]:
    try:
        result = use_case.execute(
            messages=_to_domain_messages(req),
            temperature=req.temperature,
            stream_flag=req.stream,
            assistant_id=req.assistant_id,
        )
    except ChatValidationError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except AssistantNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except DocumentMissingError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except LlmGatewayError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc

    return {
        "message": {"role": "assistant", "content": result.content},
        "usage": result.usage.to_dict() if result.usage else None,
        "finish_reason": result.finish_reason,
        "model": result.model,
        "request_echo": result.request.echo_payload() if result.request else None,
        "filled_prompt": result.filled_prompt,
        "provenance": [c.to_dict() for c in result.provenance],
        "refused": result.refused,
    }


@router.post("/chat/stream")
async def chat_stream(
    req: ChatRequestIn,
    use_case: StreamChatUseCase = Depends(get_stream_chat),
) -> StreamingResponse:
    messages = _to_domain_messages(req)

    def event_gen():
        try:
            for event in use_case.execute(
                messages,
                temperature=req.temperature,
                assistant_id=req.assistant_id,
            ):
                yield format_sse(event)
        except (
            ChatValidationError,
            AssistantNotFoundError,
            DocumentMissingError,
        ) as exc:
            from app.domain.models import StreamEvent

            yield format_sse(StreamEvent(type="error", detail=str(exc)))

    return StreamingResponse(event_gen(), media_type="text/event-stream")
