from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Env-backed settings; implements RuntimeConfig via properties."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    openai_base_url: str = "http://host.docker.internal:11434/v1"
    openai_api_key: str = "ollama"
    openai_model: str = "qwen3:1.7b"
    data_dir: str = "/app/data"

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


@lru_cache
def get_settings() -> Settings:
    return Settings()
