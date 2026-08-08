"""Pytest fixtures for the Browse Service tests."""

from __future__ import annotations

import os

import pytest
from fastapi.testclient import TestClient


@pytest.fixture(scope="session", autouse=True)
def _env_defaults() -> None:
    os.environ.setdefault("ENVIRONMENT", "test")
    os.environ.setdefault("LOG_LEVEL", "WARNING")
    os.environ.setdefault(
        "BROWSE_DATABASE_URL",
        "postgresql+asyncpg://test:test@localhost:5432/test",
    )


@pytest.fixture()
def client() -> TestClient:
    # Import lazily so env vars are set first.
    from browse_app.main import create_app

    app = create_app()
    return TestClient(app)