"""Programmatic Alembic migration runner.

Lets the application apply migrations on startup without requiring the operator
to run the Alembic CLI. The migration scripts live in ``services/api/migrations``
and remain the single source of truth for the schema.
"""

from __future__ import annotations

from pathlib import Path

from alembic import command
from alembic.config import Config

# services/api/app/database/migrations.py -> services/api
_API_ROOT = Path(__file__).resolve().parents[2]
_MIGRATIONS_DIR = _API_ROOT / "migrations"
_ALEMBIC_INI = _API_ROOT / "alembic.ini"


def build_alembic_config(database_url: str) -> Config:
    """Build an Alembic ``Config`` targeting ``database_url``."""

    cfg = Config(str(_ALEMBIC_INI)) if _ALEMBIC_INI.exists() else Config()
    cfg.set_main_option("script_location", str(_MIGRATIONS_DIR))
    cfg.set_main_option("sqlalchemy.url", database_url)
    return cfg


def run_migrations(database_url: str) -> None:
    """Upgrade the database at ``database_url`` to the latest revision."""

    command.upgrade(build_alembic_config(database_url), "head")
