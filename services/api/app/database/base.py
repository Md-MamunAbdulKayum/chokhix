"""Declarative base for ORM models.

Importing this module (and the models that use it) populates
``Base.metadata``, which Alembic autogenerate and the session layer rely on.
"""

from __future__ import annotations

from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    """Base class for all ORM models."""
