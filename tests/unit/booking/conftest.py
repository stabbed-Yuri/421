"""Pytest fixtures for the Booking Service tests."""

from __future__ import annotations

import os

import pytest
from fastapi.testclient import TestClient


@pytest.fixture(scope="session", autouse=True)
def _env_defaults() -> None:
    os.environ.setdefault("ENVIRONMENT", "test")
    os.environ.setdefault("LOG_LEVEL", "WARNING")
    os.environ.setdefault(
        "BOOKING_DATABASE_URL",
        "postgresql+asyncpg://test:test@localhost:5432/test",
    )
    os.environ.setdefault("REDIS_URL", "redis://localhost:6379/0")


@pytest.fixture()
def client() -> TestClient:
    from booking_app.main import create_app

    app = create_app()
    return TestClient(app)