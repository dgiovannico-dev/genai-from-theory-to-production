from __future__ import annotations

from pathlib import Path
from typing import Protocol


class RuntimeConfig(Protocol):
    @property
    def model(self) -> str: ...

    @property
    def base_url(self) -> str: ...

    @property
    def api_key(self) -> str: ...

    @property
    def data_path(self) -> Path: ...
