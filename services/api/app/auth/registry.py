"""Provider registry.

Maps an ``auth_type`` string to a provider instance so routes can resolve the
right provider without importing each one directly. Adding a provider here is
the only wiring needed; the recorder and response layers are untouched.
"""

from __future__ import annotations

from app.auth.api_key import ApiKeyAuthProvider
from app.auth.base import AuthProvider
from app.auth.basic import BasicAuthProvider
from app.auth.bearer import BearerAuthProvider
from app.auth.custom_header import CustomHeaderAuthProvider
from app.core.config import Settings


def build_registry(settings: Settings) -> dict[str, AuthProvider]:
    """Construct the provider registry from ``settings``."""

    providers: list[AuthProvider] = [
        BasicAuthProvider(settings),
        BearerAuthProvider(settings),
        ApiKeyAuthProvider(settings),
        CustomHeaderAuthProvider(settings),
    ]
    return {provider.auth_type: provider for provider in providers}
