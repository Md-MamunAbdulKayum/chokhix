"""Administrative request-history API.

Surfaces the recorded (redacted) request events so a client or the dashboard can
inspect history: list with filters/sorting/pagination, fetch a single event,
clear history, and read aggregate stats. Works the same whether the store is
in-memory or SQL-backed.

NOTE: these admin routes are not yet protected. Admin authentication and rate
limiting are added in a later milestone.

Handlers are synchronous so Starlette runs them in a threadpool, keeping
blocking database calls off the event loop.
"""

from __future__ import annotations

from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.api.dependencies import get_store
from app.recorder.base import RequestFilter, RequestStore
from app.schemas.responses import RequestEvent, RequestEventPage, StatsResponse

router = APIRouter(prefix="/admin/api/v1", tags=["admin"])


@router.get("/requests", response_model=RequestEventPage)
def list_requests(
    method: str | None = Query(None, description="Exact HTTP method, e.g. GET"),
    path: str | None = Query(None, description="Case-insensitive path substring"),
    response_status: int | None = Query(None, description="Exact HTTP status code"),
    auth_type: str | None = Query(None, description="e.g. basic, bearer, apikey"),
    auth_valid: bool | None = Query(None, description="Filter by auth result"),
    since: datetime | None = Query(None, description="created_at >= since (ISO 8601)"),
    until: datetime | None = Query(None, description="created_at < until (ISO 8601)"),
    sort: str = Query("created_at"),
    order: str = Query("desc", pattern="^(asc|desc)$"),
    limit: int = Query(50, ge=1, le=500),
    offset: int = Query(0, ge=0),
    store: RequestStore = Depends(get_store),
) -> RequestEventPage:
    """List recorded request events with filters, sorting, and pagination."""

    filters = RequestFilter(
        method=method,
        path=path,
        response_status=response_status,
        auth_type=auth_type,
        auth_valid=auth_valid,
        since=since,
        until=until,
        sort=sort,
        order=order,
        limit=limit,
        offset=offset,
    )
    return store.list(filters)


@router.get("/requests/{request_id}", response_model=RequestEvent)
def get_request(
    request_id: str,
    store: RequestStore = Depends(get_store),
) -> RequestEvent:
    """Return a single recorded request event by id."""

    event = store.get(request_id)
    if event is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Request event not found.",
        )
    return event


@router.delete("/requests", status_code=status.HTTP_200_OK)
def clear_requests(
    store: RequestStore = Depends(get_store),
) -> dict[str, int]:
    """Clear the recorded request history."""

    cleared = store.clear()
    return {"cleared": cleared}


@router.get("/stats", response_model=StatsResponse)
def stats(
    store: RequestStore = Depends(get_store),
) -> StatsResponse:
    """Return aggregate metrics for the dashboard overview."""

    return store.stats()
