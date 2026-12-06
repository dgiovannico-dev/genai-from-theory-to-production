from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.infrastructure.settings import get_settings


def resolve_frontend_dir() -> Path:
    docker_path = Path("/app/frontend")
    if docker_path.exists():
        return docker_path
    return Path(__file__).resolve().parents[4] / "frontend"


def mount_frontend(app: FastAPI) -> None:
    """Serve UI under /assets; serve ingested originals under /static (brief)."""
    settings = get_settings()
    settings.static_path.mkdir(parents=True, exist_ok=True)
    app.mount(
        "/static",
        StaticFiles(directory=str(settings.static_path)),
        name="documents",
    )

    frontend_dir = resolve_frontend_dir()
    if not frontend_dir.exists():
        return

    @app.get("/")
    def index() -> FileResponse:
        return FileResponse(frontend_dir / "index.html")

    app.mount("/assets", StaticFiles(directory=str(frontend_dir)), name="assets")
