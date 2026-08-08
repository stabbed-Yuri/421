"""Tests for the Browse service settings."""

from __future__ import annotations

import os

from browse_app.core.config import Settings


def test_default_settings(monkeypatch: object) -> None:
    # Ensure clean env
    for key in ("ENVIRONMENT", "LOG_LEVEL", "BROWSE_DATABASE_URL"):
        os.environ.pop(key, None)
    s = Settings()
    assert s.service_name == "browse-service"
    assert s.service_version == "0.1.0"
    assert "postgresql+asyncpg" in s.database_url


def test_settings_from_env() -> None:
    os.environ["BROWSE_DATABASE_URL"] = "postgresql+asyncpg://x:y@h:5432/d"
    s = Settings()
    assert s.database_url == "postgresql+asyncpg://x:y@h:5432/d"