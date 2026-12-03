"""Request store contract.

Both the in-memory and SQL-backed stores implement :class:`RequestStore`, so
the recorder middleware and the admin API depend on this interface rather than a
concrete backend. Switching from in-memory to SQLite/PostgreSQL does not change
any caller.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Protocol

from app.schemas.responses import RequestEvent, RequestEventPage, StatsResponse

# Fields that may be used to sort the request history.
SORTABLE_FIELDS: frozenset[str] = frozenset(
    {"created_at", "duration_ms", "response_status", "method", "path"}
)


@dataclass(slots=True)
class RequestFilter:
    """Filter, sort, and paginate request history.

    ``path`` matches as a case-insensitive substring. All other fields are exact
    matches. ``since``/``until`` bound ``created_at`` (inclusive/exclusive).
    """

    method: str | None = None
    path: str | None = None
    response_status: int | None = None
    auth_type: str | None = None
    auth_valid: bool | None = None
    since: datetime | None = None
    until: datetime | None = None
    limit: int = 50
    offset: int = 0
    sort: str = "created_at"
    order: str = "desc"

    def normalized(self) -> RequestFilter:
        """Return a copy with sort/order validated against the allow-list."""

        sort = self.sort if self.sort in SORTABLE_FIELDS else "created_at"
        order = self.order if self.order in {"asc", "desc"} else "desc"
        return RequestFilter(
            method=self.method.upper() if self.method else None,
            path=self.path,
            response_status=self.response_status,
            auth_type=self.auth_type,
            auth_valid=self.auth_valid,
            since=self.since,
            until=self.until,
            limit=self.limit,
            offset=self.offset,
            sort=sort,
            order=order,
        )


class RequestStore(Protocol):
    """Interface implemented by every request-history backend."""

    def add(self, event: RequestEvent) -> None:
        """Persist a single (already redacted) request event."""
        ...

    def list(self, filters: RequestFilter) -> RequestEventPage:
        """Return a filtered, sorted, paginated page of request events."""
        ...

    def get(self, request_id: str) -> RequestEvent | None:
        """Return a single event by request id, or ``None``."""
        ...

    def clear(self) -> int:
        """Delete all events and return how many were removed."""
        ...

    def stats(self) -> StatsResponse:
        """Return aggregate metrics over all stored events."""
        ...
