"""Request recording middleware.

Captures safe, redacted metadata for every request and stores it in the request
store. A request id is generated per request, attached to ``request.state`` so
routes can reuse it, and returned to the client via the ``X-Request-ID`` header.

Secrets are redacted here, before anything is written to the store or logs.
"""

from __future__ import annotations

import time
from datetime import UTC, datetime

from starlette.concurrency import run_in_threadpool
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response

from app.core.redaction import redact_mapping
from app.core.security import new_request_id
from app.recorder.base import RequestStore
from app.schemas.responses import RequestEvent


class RequestRecorderMiddleware(BaseHTTPMiddleware):
    """Record redacted request metadata for every handled request."""

    def __init__(self, app, store: RequestStore) -> None:
        super().__init__(app)
        self._store = store

    async def dispatch(self, request: Request, call_next) -> Response:
        request_id = new_request_id()
        request.state.request_id = request_id
        started = time.perf_counter()

        response = await call_next(request)

        duration_ms = (time.perf_counter() - started) * 1000.0
        response.headers["X-Request-ID"] = request_id

        try:
            event = self._build_event(request, response, request_id, duration_ms)
            # DB writes run off the event loop; in-memory writes are trivial.
            await run_in_threadpool(self._store.add, event)
        except Exception:  # noqa: BLE001, S110 - recording must never break a response
            pass

        return response

    def _build_event(
        self,
        request: Request,
        response: Response,
        request_id: str,
        duration_ms: float,
    ) -> RequestEvent:
        headers = {k: v for k, v in request.headers.items()}
        query_params = dict(request.query_params)

        content_length = request.headers.get("content-length")
        request_bytes = int(content_length) if content_length and content_length.isdigit() else 0
        response_bytes = 0
        resp_len = response.headers.get("content-length")
        if resp_len and resp_len.isdigit():
            response_bytes = int(resp_len)

        # Auth metadata is attached by routes when they evaluate a provider.
        auth_type = getattr(request.state, "auth_type", None)
        auth_present = getattr(request.state, "auth_present", None)
        auth_valid = getattr(request.state, "auth_valid", None)
        auth_error_code = getattr(request.state, "auth_error_code", None)

        return RequestEvent(
            request_id=request_id,
            created_at=datetime.now(UTC),
            method=request.method,
            path=request.url.path,
            query_params_redacted=redact_mapping(query_params),
            headers_redacted=redact_mapping(headers),
            source_ip=request.client.host if request.client else None,
            user_agent=request.headers.get("user-agent"),
            auth_type=auth_type,
            auth_present=auth_present,
            auth_valid=auth_valid,
            auth_error_code=auth_error_code,
            response_status=response.status_code,
            duration_ms=round(duration_ms, 2),
            request_bytes=request_bytes,
            response_bytes=response_bytes,
        )
