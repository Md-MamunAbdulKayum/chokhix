"""Initial schema: request_events

Revision ID: 0001_init
Revises:
Create Date: 2026-12-03
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "0001_init"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "request_events",
        sa.Column("request_id", sa.String(length=64), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("method", sa.String(length=10), nullable=False),
        sa.Column("path", sa.String(length=2048), nullable=False),
        sa.Column("query_params_redacted", sa.JSON(), nullable=False),
        sa.Column("headers_redacted", sa.JSON(), nullable=False),
        sa.Column("source_ip", sa.String(length=64), nullable=True),
        sa.Column("user_agent", sa.String(length=512), nullable=True),
        sa.Column("auth_type", sa.String(length=32), nullable=True),
        sa.Column("auth_present", sa.Boolean(), nullable=True),
        sa.Column("auth_valid", sa.Boolean(), nullable=True),
        sa.Column("auth_error_code", sa.String(length=64), nullable=True),
        sa.Column("response_status", sa.Integer(), nullable=False),
        sa.Column("duration_ms", sa.Float(), nullable=False),
        sa.Column("request_bytes", sa.Integer(), nullable=False),
        sa.Column("response_bytes", sa.Integer(), nullable=False),
        sa.PrimaryKeyConstraint("request_id"),
    )
    op.create_index("ix_request_events_created_at", "request_events", ["created_at"])
    op.create_index("ix_request_events_path", "request_events", ["path"])
    op.create_index("ix_request_events_response_status", "request_events", ["response_status"])
    op.create_index("ix_request_events_auth_type", "request_events", ["auth_type"])
    op.create_index("ix_request_events_auth_valid", "request_events", ["auth_valid"])


def downgrade() -> None:
    op.drop_index("ix_request_events_auth_valid", table_name="request_events")
    op.drop_index("ix_request_events_auth_type", table_name="request_events")
    op.drop_index("ix_request_events_response_status", table_name="request_events")
    op.drop_index("ix_request_events_path", table_name="request_events")
    op.drop_index("ix_request_events_created_at", table_name="request_events")
    op.drop_table("request_events")
