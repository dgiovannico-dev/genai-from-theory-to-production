"""Health check use case — exposes configured LLM target."""

from app.application.ports.runtime_config import RuntimeConfig
from app.domain.models import HealthStatus


class GetHealthUseCase:
    def __init__(self, config: RuntimeConfig) -> None:
        self._config = config

    def execute(self) -> HealthStatus:
        return HealthStatus(
            status="ok",
            model=self._config.model,
            base_url=self._config.base_url,
        )
