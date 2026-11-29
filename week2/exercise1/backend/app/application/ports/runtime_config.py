"""Outbound port: read runtime model settings without knowing env loaders."""

from typing import Protocol


class RuntimeConfig(Protocol):
    @property
    def model(self) -> str: ...

    @property
    def base_url(self) -> str: ...
