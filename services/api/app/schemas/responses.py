"""Pydantic response schemas shared across routes."""

from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class ErrorDetail(BaseModel):
    """Normalized error body. Never contains credential material."""

    code: str
    message: str


class AuthResponse(BaseModel):
    """Response returned by every auth-test endpoint."""

    success: bool
    authenticated: bool
    auth_type: str
    request_id: str
    timestamp: datetime
    principal: str | None = None
    error: ErrorDetail | None = None


class InspectResponse(BaseModel):
    """Safe echo of request metadata (values redacted)."""

    request_id: str
    timestamp: datetime
    method: str
    path: str
    query_params: dict[str, str]
    headers: dict[str, str]
    source_ip: str | None = None
    user_agent: str | None = None
    content_type: str | None = None
    content_length: int | None = None


class HealthResponse(BaseModel):
    """Liveness/readiness response."""

    status: str
    service: str
    version: str


class RequestEvent(BaseModel):
    """A single recorded request (redacted), surfaced via the admin API."""

    model_config = ConfigDict(from_attributes=True)

    request_id: str
    created_at: datetime
    method: str
    path: str
    query_params_redacted: dict[str, str]
    headers_redacted: dict[str, str]
    source_ip: str | None = None
    user_agent: str | None = None
    auth_type: str | None = None
    auth_present: bool | None = None
    auth_valid: bool | None = None
    auth_error_code: str | None = None
    response_status: int
    duration_ms: float
    request_bytes: int
    response_bytes: int


class RequestEventPage(BaseModel):
    """Paginated list of recorded request events."""

    items: list[RequestEvent]
    total: int
    limit: int
    offset: int


class StatsResponse(BaseModel):
    """Aggregate metrics for the dashboard overview."""

    total_requests: int = Field(0)
    successful_auth: int = Field(0)
    failed_auth: int = Field(0)
    auth_success_rate: float = Field(0.0)
