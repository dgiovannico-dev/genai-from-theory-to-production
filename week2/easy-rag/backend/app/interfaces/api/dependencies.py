"""FastAPI dependency providers — thin access to the composition root."""

from __future__ import annotations

from functools import lru_cache

from app.application.use_cases.complete_chat import CompleteChatUseCase
from app.application.use_cases.get_health import GetHealthUseCase
from app.application.use_cases.manage_assistants import ManageAssistantsUseCase
from app.application.use_cases.stream_chat import StreamChatUseCase
from app.container import AppContainer, build_container


@lru_cache
def get_container() -> AppContainer:
    return build_container()


def get_complete_chat() -> CompleteChatUseCase:
    return get_container().complete_chat


def get_stream_chat() -> StreamChatUseCase:
    return get_container().stream_chat


def get_health() -> GetHealthUseCase:
    return get_container().get_health


def get_manage_assistants() -> ManageAssistantsUseCase:
    return get_container().manage_assistants
