"""Pytest fixtures for the Payment Service tests."""

from __future__ import annotations

import os

import pytest
from fastapi.testclient import TestClient


@pytest.fixture(scope="session", autouse=True)
def _env_defaults() -> None:
    os.environ.setdefault("ENVIRONMENT", "test")
    os.environ.setdefault("LOG_LEVEL", "WARNING")
    os.environ.setdefault(
        "PAYMENT_DATABASE_URL",
        "postgresql+asyncpg://test:test@localhost:5432/test",
    )
    os.environ.setdefault("GATEWAY_BASE_URL", "http://localhost:9000")


@pytest.fixture()
def client() -> TestClient:
    from payment_app.main import create_app

    app = create_app()
    return TestClient(app)