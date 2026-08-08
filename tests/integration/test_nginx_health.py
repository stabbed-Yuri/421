"""Integration tests for the public-facing Nginx routes.

These tests are skipped automatically when the services are not reachable,
so the unit-test phase never depends on the Docker stack being up.
"""

from __future__ import annotations

import os

import pytest


def _service_reachable(name: str, url: str) -> bool:
    import socket
    from urllib.parse import urlparse

    parsed = urlparse(url)
    host = parsed.hostname or "localhost"
    port = parsed.port or (443 if parsed.scheme == "https" else 80)
    try:
        with socket.create_connection((host, port), timeout=0.5):
            return True
    except OSError:
        return False


@pytest.mark.skipif(
    not _service_reachable("nginx", os.environ.get("PUBLIC_BASE_URL", "http://localhost:8080")),
    reason="Nginx / stack not running",
)
def test_nginx_health_proxies_to_booking() -> None:
    import httpx

    base = os.environ.get("PUBLIC_BASE_URL", "http://localhost:8080")
    with httpx.Client(base_url=base, timeout=2.0) as client:
        r = client.get("/health")
        assert r.status_code == 200
        body = r.json()
        assert body["status"] == "ok"
        assert body["service"] == "booking-service"
