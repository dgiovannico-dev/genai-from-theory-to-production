from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Env-backed settings; implements RuntimeConfig via properties."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    openai_base_url: str = "http://host.docker.internal:11434/v1"
    openai_api_key: str = "ollama"
    openai_model: str = "qwen3:1.7b"
    embed_model: str = "nomic-embed-text"
    data_dir: str = "/app/data"
    collections_dir: str = "/app/collections-store"

    # Retrieval / chunking — configuration, not hard-coded constants.
    top_k: int = 4
    similarity_threshold: float = 0.50
    chunk_strategy: str = "sections"  # chars | sections
    chunk_size: int = 800
    chunk_overlap: int = 100
    chunk_heading_level: int = 2

    @property
    def model(self) -> str:
        return self.openai_model

    @property
    def base_url(self) -> str:
        return self.openai_base_url

    @property
    def api_key(self) -> str:
        return self.openai_api_key

    @property
    def data_path(self) -> Path:
        return Path(self.data_dir)

    @property
    def static_path(self) -> Path:
        return self.data_path / "static"

    @property
    def collections_path(self) -> Path:
        return Path(self.collections_dir)


@lru_cache
def get_settings() -> Settings:
    return Settings()
