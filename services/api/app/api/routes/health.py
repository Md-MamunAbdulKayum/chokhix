"""Health endpoints: liveness and readiness."""

from __future__ import annotations

from fastapi import APIRouter

from app import __version__
from app.schemas.responses import HealthResponse

router = APIRouter(tags=["health"])


@router.get("/health/live", response_model=HealthResponse)
async def live() -> HealthResponse:
    """Liveness probe: the process is up."""

    return HealthResponse(status="alive", service="chokhix-api", version=__version__)


@router.get("/health/ready", response_model=HealthResponse)
async def ready() -> HealthResponse:
    """Readiness probe: the service is ready to accept traffic."""

    return HealthResponse(status="ready", service="chokhix-api", version=__version__)
