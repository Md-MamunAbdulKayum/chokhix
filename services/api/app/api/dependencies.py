"""Shared FastAPI dependencies.

Resolves the settings, provider registry, and request store from application
state so routes do not reach into globals directly.
"""

from __future__ import annotations

from fastapi import Request

from app.auth.base import AuthProvider
from app.core.config import Settings
from app.recorder.store import InMemoryRequestStore


def get_settings(request: Request) -> Settings:
    return request.app.state.settings


def get_store(request: Request) -> InMemoryRequestStore:
    return request.app.state.store


def get_registry(request: Request) -> dict[str, AuthProvider]:
    return request.app.state.registry
