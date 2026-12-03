"""Request recorder package.

Chooses the store implementation from settings: an in-memory ring buffer by
default, or a SQL-backed store when ``database_url`` is configured.
"""

from __future__ import annotations

from app.core.config import Settings
from app.recorder.base import RequestStore


def build_store(settings: Settings) -> RequestStore:
    """Construct the request store for the active configuration."""

    if settings.database_url:
        from app.recorder.sql_store import SqlRequestStore

        return SqlRequestStore(settings.database_url)

    from app.recorder.store import InMemoryRequestStore

    return InMemoryRequestStore(max_events=settings.max_recorded_events)
