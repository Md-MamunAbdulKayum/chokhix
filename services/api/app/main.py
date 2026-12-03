"""Chokhix API application factory.

Wires configuration, the provider registry, the in-memory request store, the
recording middleware, CORS, and the API routers together.
"""

from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app import __version__
from app.api.routes import (
    admin_requests,
    admin_settings,
    auth_test,
    health,
    inspect,
    public,
)
from app.auth.registry import build_registry
from app.core.config import Settings, get_settings
from app.middleware.recorder import RequestRecorderMiddleware
from app.recorder import build_store


def create_app(settings: Settings | None = None) -> FastAPI:
    """Create and configure a :class:`FastAPI` application instance."""

    settings = settings or get_settings()

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        if settings.database_url and settings.run_migrations_on_startup:
            from app.database.migrations import run_migrations

            run_migrations(settings.database_url)
        yield

    app = FastAPI(
        title="Chokhix API",
        version=__version__,
        description="Self-hosted API authentication testing server. "
        "See what your API client sends.",
        lifespan=lifespan,
    )

    # Shared state resolved by dependencies.
    app.state.settings = settings
    app.state.store = build_store(settings)
    app.state.registry = build_registry(settings)

    # Record every request (redacted) before it reaches the store.
    app.add_middleware(RequestRecorderMiddleware, store=app.state.store)

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
        expose_headers=["X-Request-ID"],
    )

    app.include_router(health.router)
    app.include_router(public.router)
    app.include_router(auth_test.router)
    app.include_router(inspect.router)
    app.include_router(admin_requests.router)
    app.include_router(admin_settings.router)

    return app


app = create_app()
