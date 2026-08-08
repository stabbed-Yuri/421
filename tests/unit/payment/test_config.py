"""Tests for the Payment service settings."""

from __future__ import annotations

import os

from payment_app.core.config import Settings


def test_default_settings() -> None:
    for key in ("ENVIRONMENT", "LOG_LEVEL", "PAYMENT_DATABASE_URL", "GATEWAY_BASE_URL"):
        os.environ.pop(key, None)
    s = Settings()
    assert s.service_name == "payment-service"
    assert "postgresql+asyncpg" in s.database_url


def test_settings_from_env() -> None:
    os.environ["PAYMENT_DATABASE_URL"] = "postgresql+asyncpg://x:y@h:5432/d"
    s = Settings()
    assert s.database_url == "postgresql+asyncpg://x:y@h:5432/d"