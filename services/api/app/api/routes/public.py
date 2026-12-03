"""Public (no authentication) test endpoint."""

from __future__ import annotations

from datetime import UTC, datetime

from fastapi import APIRouter, Request

from app.schemas.responses import AuthResponse

router = APIRouter(prefix="/api/v1", tags=["auth-test"])


@router.api_route("/public", methods=["GET", "POST"], response_model=AuthResponse)
async def public(request: Request) -> AuthResponse:
    """Always succeeds; useful to confirm connectivity without credentials."""

    request_id = getattr(request.state, "request_id", "req_unknown")
    # No auth evaluated: leave auth_* unset so stats ignore this request.
    return AuthResponse(
        success=True,
        authenticated=False,
        auth_type="none",
        request_id=request_id,
        timestamp=datetime.now(UTC),
    )
