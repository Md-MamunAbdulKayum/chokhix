"""Engine and session factory.

Creates a synchronous SQLAlchemy engine from a database URL. SQLite writes are
fast and this is a low-volume testing tool, so the store runs its DB work in a
threadpool from async callers rather than using an async driver.
"""

from __future__ import annotations

from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import Session, sessionmaker


def create_db_engine(database_url: str) -> Engine:
    """Create an engine for ``database_url``.

    For SQLite, ``check_same_thread=False`` allows use across the threadpool.
    """

    connect_args: dict[str, object] = {}
    if database_url.startswith("sqlite"):
        connect_args["check_same_thread"] = False
    return create_engine(database_url, connect_args=connect_args, future=True)


def create_session_factory(engine: Engine) -> sessionmaker[Session]:
    """Create a session factory bound to ``engine``."""

    return sessionmaker(bind=engine, expire_on_commit=False, future=True)
