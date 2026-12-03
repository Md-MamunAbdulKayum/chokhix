"""In-memory request store.

A bounded, thread-safe ring buffer of redacted request events. Used when no
database is configured (zero-config local runs and tests). History is not
durable across restarts; configure ``database_url`` for persistence.

Only redacted data is ever stored here (see :mod:`app.core.redaction`).
"""

from __future__ import annotations

import threading
from collections import deque
from operator import attrgetter

from app.recorder.base import RequestFilter
from app.schemas.responses import RequestEvent, RequestEventPage, StatsResponse


class InMemoryRequestStore:
    """Bounded, thread-safe store of recent request events."""

    def __init__(self, max_events: int) -> None:
        self._events: deque[RequestEvent] = deque(maxlen=max_events)
        self._lock = threading.Lock()

    def add(self, event: RequestEvent) -> None:
        with self._lock:
            self._events.appendleft(event)

    def _matches(self, event: RequestEvent, f: RequestFilter) -> bool:
        if f.method and event.method != f.method:
            return False
        if f.path and f.path.lower() not in event.path.lower():
            return False
        if f.response_status is not None and event.response_status != f.response_status:
            return False
        if f.auth_type and event.auth_type != f.auth_type:
            return False
        if f.auth_valid is not None and event.auth_valid is not f.auth_valid:
            return False
        if f.since and event.created_at < f.since:
            return False
        if f.until and event.created_at >= f.until:
            return False
        return True

    def list(self, filters: RequestFilter) -> RequestEventPage:
        f = filters.normalized()
        with self._lock:
            matched = [e for e in self._events if self._matches(e, f)]
        matched.sort(key=attrgetter(f.sort), reverse=(f.order == "desc"))
        total = len(matched)
        window = matched[f.offset : f.offset + f.limit]
        return RequestEventPage(items=window, total=total, limit=f.limit, offset=f.offset)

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
