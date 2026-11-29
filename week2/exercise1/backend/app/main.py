"""Composition root entry — assemble FastAPI app only."""

from fastapi import FastAPI

from app.interfaces.api.routers import build_api_router
from app.interfaces.web.static import mount_frontend


def create_app() -> FastAPI:
    app = FastAPI(title="EASY-ASSISTANT", version="1.0.0")
    app.include_router(build_api_router())
    mount_frontend(app)
    return app


app = create_app()
