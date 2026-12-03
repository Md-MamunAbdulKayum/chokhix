"""In-memory request recorder.

A bounded, thread-safe ring buffer of redacted request events. This is a
placeholder for the SQLite/PostgreSQL repository introduced in a later
milestone; the public interface is intentionally repository-like so the
storage backend can be swapped without touching callers.

Only redacted data is ever stored here (see :mod:`app.core.redaction`).
"""

from __future__ import annotations

import threading
from collections import deque

from app.schemas.responses import RequestEvent, RequestEventPage, StatsResponse


class InMemoryRequestStore:
    """Bounded, thread-safe store of recent request events."""

    def __init__(self, max_events: int) -> None:
        self._events: deque[RequestEvent] = deque(maxlen=max_events)
        self._lock = threading.Lock()

    def add(self, event: RequestEvent) -> None:
        with self._lock:
            self._events.appendleft(event)

    def list(self, *, limit: int = 50, offset: int = 0) -> RequestEventPage:
        with self._lock:
            total = len(self._events)
            window = list(self._events)[offset : offset + limit]
        return RequestEventPage(items=window, total=total, limit=limit, offset=offset)

    def get(self, request_id: str) -> RequestEvent | None:
        with self._lock:
            for event in self._events:
                if event.request_id == request_id:
                    return event
        return None

    def clear(self) -> int:
        with self._lock:
            count = len(self._events)
            self._events.clear()
        return count

    def stats(self) -> StatsResponse:
        with self._lock:
            events = list(self._events)
        total = len(events)
        # Only count events where an auth attempt was actually evaluated.
        evaluated = [e for e in events if e.auth_valid is not None]
        successful = sum(1 for e in evaluated if e.auth_valid)
        failed = len(evaluated) - successful
        rate = (successful / len(evaluated) * 100.0) if evaluated else 0.0
        return StatsResponse(
            total_requests=total,
            successful_auth=successful,
            failed_auth=failed,
            auth_success_rate=round(rate, 2),
        )
