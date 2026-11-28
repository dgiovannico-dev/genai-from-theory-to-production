"""Backward-compatible re-export; prefer infrastructure.settings."""

from app.infrastructure.settings import Settings, get_settings

__all__ = ["Settings", "get_settings"]
