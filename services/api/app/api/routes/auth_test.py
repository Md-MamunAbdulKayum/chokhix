"""Authentication test endpoints.

Each endpoint resolves the matching provider from the registry, evaluates the
incoming request, records the auth outcome on ``request.state`` (so the recorder
middleware can persist it), and returns a normalized JSON response. A failed
authentication returns ``401`` with a ``WWW-Authenticate`` header when the
provider supplies a challenge.
"""

from __future__ import annotations

from datetime import UTC, datetime

from fastapi import APIRouter, Depends, Request, Response

from app.api.dependencies import get_registry
from app.auth.base import AuthProvider, AuthResult
from app.schemas.responses import AuthResponse, ErrorDetail

router = APIRouter(prefix="/api/v1/auth", tags=["auth-test"])

_METHODS = ["GET", "POST"]


def _build_response(
    request: Request,
    response: Response,
    result: AuthResult,
) -> AuthResponse:
    """Translate an :class:`AuthResult` into a response and record metadata."""

    request_id = getattr(request.state, "request_id", "req_unknown")

    # Expose auth outcome to the recorder middleware (no secret values).
    request.state.auth_type = result.auth_type
    request.state.auth_present = result.present
    request.state.auth_valid = result.authenticated
    request.state.auth_error_code = result.error_code

    if result.authenticated:
        return AuthResponse(
            success=True,
            authenticated=True,
            auth_type=result.auth_type,
            request_id=request_id,
            timestamp=datetime.now(UTC),
            principal=result.principal,
        )

    response.status_code = 401
    if result.challenge:
        response.headers["WWW-Authenticate"] = result.challenge
    return AuthResponse(
        success=False,
        authenticated=False,
        auth_type=result.auth_type,
        request_id=request_id,
        timestamp=datetime.now(UTC),
        error=ErrorDetail(
            code=result.error_code or "UNAUTHORIZED",
            message=result.error_message or "Authentication failed.",
        ),
    )


async def _run(
    auth_type: str,
    request: Request,
    response: Response,
    registry: dict[str, AuthProvider],
) -> AuthResponse:
    provider = registry[auth_type]
    result = await provider.authenticate(request)
    return _build_response(request, response, result)


@router.api_route("/basic", methods=_METHODS, response_model=AuthResponse)
async def basic(
    request: Request,
    response: Response,
    registry: dict[str, AuthProvider] = Depends(get_registry),
) -> AuthResponse:
    return await _run("basic", request, response, registry)


@router.api_route("/bearer", methods=_METHODS, response_model=AuthResponse)
async def bearer(
    request: Request,
    response: Response,
    registry: dict[str, AuthProvider] = Depends(get_registry),
) -> AuthResponse:
    return await _run("bearer", request, response, registry)


@router.api_route("/apikey", methods=_METHODS, response_model=AuthResponse)
async def apikey(
    request: Request,
    response: Response,
    registry: dict[str, AuthProvider] = Depends(get_registry),
) -> AuthResponse:
    return await _run("apikey", request, response, registry)


@router.api_route("/custom-header", methods=_METHODS, response_model=AuthResponse)
async def custom_header(
    request: Request,
    response: Response,
    registry: dict[str, AuthProvider] = Depends(get_registry),
) -> AuthResponse:
    return await _run("custom-header", request, response, registry)
