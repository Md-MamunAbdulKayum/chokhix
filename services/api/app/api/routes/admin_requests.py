"""Administrative request-history API.

Surfaces the recorded (redacted) request events so a client or the dashboard can
inspect history without querying storage directly. In this milestone the store
is in-memory; the route contract is stable across the future SQLite/PostgreSQL
backend.

NOTE: these admin routes are not yet protected. Admin authentication and rate
limiting are added in a later milestone (see PROJECT_PLAN.md, M4/M2 security).
"""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.api.dependencies import get_store
from app.recorder.store import InMemoryRequestStore
from app.schemas.responses import RequestEvent, RequestEventPage, StatsResponse

router = APIRouter(prefix="/admin/api/v1", tags=["admin"])


@router.get("/requests", response_model=RequestEventPage)
async def list_requests(
    limit: int = Query(50, ge=1, le=500),
    offset: int = Query(0, ge=0),
    store: InMemoryRequestStore = Depends(get_store),
) -> RequestEventPage:
    """List recorded request events, newest first."""

    return store.list(limit=limit, offset=offset)


@router.get("/requests/{request_id}", response_model=RequestEvent)
async def get_request(
    request_id: str,
    store: InMemoryRequestStore = Depends(get_store),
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
async def clear_requests(
    store: InMemoryRequestStore = Depends(get_store),
) -> dict[str, int]:
    """Clear the recorded request history."""

    cleared = store.clear()
    return {"cleared": cleared}


@router.get("/stats", response_model=StatsResponse)
async def stats(
    store: InMemoryRequestStore = Depends(get_store),
) -> StatsResponse:
    """Return aggregate metrics for the dashboard overview."""

    return store.stats()
