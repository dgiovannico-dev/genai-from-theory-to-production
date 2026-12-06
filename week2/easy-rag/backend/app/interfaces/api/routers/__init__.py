from fastapi import APIRouter

from .assistants import router as assistants_router
from .chat import router as chat_router
from .health import router as health_router


def build_api_router() -> APIRouter:
    api = APIRouter(prefix="/api")
    api.include_router(health_router)
    api.include_router(chat_router)
    api.include_router(assistants_router)
    return api
