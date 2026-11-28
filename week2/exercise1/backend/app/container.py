"""Composition root — wires adapters into use cases (DIP)."""

from __future__ import annotations

from dataclasses import dataclass

from app.application.use_cases.complete_chat import CompleteChatUseCase
from app.application.use_cases.get_health import GetHealthUseCase
from app.application.use_cases.stream_chat import StreamChatUseCase
from app.infrastructure.openai_llm_gateway import OpenAILlmGateway
from app.infrastructure.settings import Settings, get_settings


@dataclass(frozen=True)
class AppContainer:
    settings: Settings
    complete_chat: CompleteChatUseCase
    stream_chat: StreamChatUseCase
    get_health: GetHealthUseCase


def build_container(settings: Settings | None = None) -> AppContainer:
    cfg = settings or get_settings()
    llm = OpenAILlmGateway(base_url=cfg.base_url, api_key=cfg.api_key)
    return AppContainer(
        settings=cfg,
        complete_chat=CompleteChatUseCase(llm=llm, config=cfg),
        stream_chat=StreamChatUseCase(llm=llm, config=cfg),
        get_health=GetHealthUseCase(config=cfg),
    )
