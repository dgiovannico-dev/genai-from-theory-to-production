"""Map domain StreamEvent → SSE wire format."""

from __future__ import annotations

import json

from app.domain.models import StreamEvent


def format_sse(event: StreamEvent) -> str:
    return f"data: {json.dumps(event.to_dict())}\n\n"
