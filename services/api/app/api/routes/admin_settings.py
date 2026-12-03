"""Administrative settings API.

Exposes non-secret runtime settings so the dashboard can show how the server is
configured (storage backend, limits, header names). Secret values (passwords,
tokens, keys) are never returned.
"""

from __future__ import annotations

from fastapi import APIRouter, Depends

from app.api.dependencies import get_settings
from app.core.config import Settings

router = APIRouter(prefix="/admin/api/v1", tags=["admin"])


@router.get("/settings")
def read_settings(settings: Settings = Depends(get_settings)) -> dict[str, object]:
    """Return non-secret settings safe to display in the dashboard."""

    return settings.public_dict()
