"""Safe request inspection endpoint.

Echoes redacted request metadata back to the caller so a developer can see what
their client actually sent. Request bodies are size-limited and never echoed.
"""

from __future__ import annotations

from datetime import UTC, datetime

from fastapi import APIRouter, Depends, Request, Response, status

from app.api.dependencies import get_settings
from app.core.config import Settings
from app.core.redaction import redact_mapping
from app.schemas.responses import InspectResponse

router = APIRouter(prefix="/api/v1", tags=["inspect"])

_METHODS = ["GET", "POST", "PUT", "PATCH", "DELETE", "HEAD", "OPTIONS"]


@router.api_route("/inspect", methods=_METHODS)
async def inspect(
    request: Request,
    response: Response,
    settings: Settings = Depends(get_settings),
):
    """Return redacted metadata describing the incoming request."""

    content_length = request.headers.get("content-length")
    if (
        content_length
        and content_length.isdigit()
        and int(content_length) > settings.max_request_body_bytes
    ):
        response.status_code = status.HTTP_413_REQUEST_ENTITY_TOO_LARGE
        return {
            "success": False,
            "error": {
                "code": "PAYLOAD_TOO_LARGE",
                "message": (
                    f"Request body exceeds the {settings.max_request_body_bytes} byte limit."
                ),
            },
        }

    request_id = getattr(request.state, "request_id", "req_unknown")
    headers = {k: v for k, v in request.headers.items()}

    return InspectResponse(
        request_id=request_id,
        timestamp=datetime.now(UTC),
        method=request.method,
        path=request.url.path,
        query_params=redact_mapping(dict(request.query_params)),
        headers=redact_mapping(headers),
        source_ip=request.client.host if request.client else None,
        user_agent=request.headers.get("user-agent"),
        content_type=request.headers.get("content-type"),
        content_length=int(content_length) if content_length and content_length.isdigit() else None,
    )
