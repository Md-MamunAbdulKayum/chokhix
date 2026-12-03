"""ORM models.

The ``request_events`` table mirrors the :class:`app.schemas.responses.RequestEvent`
schema. Only redacted data is stored; raw credentials never reach this table.
Portable across SQLite and PostgreSQL (JSON columns, timezone-aware timestamps).
"""

from __future__ import annotations

from datetime import datetime

from sqlalchemy import JSON, DateTime, Float, Index, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base


class RequestEventORM(Base):
    """A recorded request event (redacted)."""

    __tablename__ = "request_events"

    request_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    method: Mapped[str] = mapped_column(String(10), nullable=False)
    path: Mapped[str] = mapped_column(String(2048), nullable=False)
    query_params_redacted: Mapped[dict] = mapped_column(JSON, nullable=False, default=dict)
    headers_redacted: Mapped[dict] = mapped_column(JSON, nullable=False, default=dict)
    source_ip: Mapped[str | None] = mapped_column(String(64), nullable=True)
    user_agent: Mapped[str | None] = mapped_column(String(512), nullable=True)
    auth_type: Mapped[str | None] = mapped_column(String(32), nullable=True)
    auth_present: Mapped[bool | None] = mapped_column(nullable=True)
    auth_valid: Mapped[bool | None] = mapped_column(nullable=True)
    auth_error_code: Mapped[str | None] = mapped_column(String(64), nullable=True)
    response_status: Mapped[int] = mapped_column(Integer, nullable=False)
    duration_ms: Mapped[float] = mapped_column(Float, nullable=False)
    request_bytes: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    response_bytes: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    __table_args__ = (
        Index("ix_request_events_created_at", "created_at"),
        Index("ix_request_events_path", "path"),
        Index("ix_request_events_response_status", "response_status"),
        Index("ix_request_events_auth_type", "auth_type"),
        Index("ix_request_events_auth_valid", "auth_valid"),
    )
