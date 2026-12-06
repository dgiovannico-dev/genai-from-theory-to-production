"""HTTP DTOs — stay at the edge; map to/from domain in routers."""

from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field


class ChatMessageIn(BaseModel):
    role: Literal["system", "user", "assistant"]
    content: str | list[dict[str, Any]]


class ChatRequestIn(BaseModel):
    messages: list[ChatMessageIn] = Field(min_length=1)
    stream: bool = False
    temperature: float = 0.7
    assistant_id: str | None = None


class AssistantCreateIn(BaseModel):
    name: str = Field(min_length=1)
    system_prompt: str = Field(min_length=1)
    prompt_template: str = Field(min_length=1)
