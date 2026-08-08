"""Tests for the common package."""

from __future__ import annotations

from common.errors import DependencyUnavailableError, error_payload
from common.health import build_health_payload
from common.middleware import current_request_id


def test_error_payload_includes_request_id() -> None:
    payload = error_payload(code="x", message="y", request_id="abc")
    assert payload["code"] == "x"
    assert payload["message"] == "y"
    assert payload["request_id"] == "abc"


def test_dependency_unavailable_error() -> None:
    err = DependencyUnavailableError("redis", "down")
    # DependencyUnavailableError inherits from HTTPException; status_code 503.
    assert err.status_code == 503
    # The dependency name is carried inside detail.details.dependency.
    assert err.detail["details"]["dependency"] == "redis"


def test_build_health_payload_reports_failures() -> None:
    payload = build_health_payload(
        service="svc", version="1.0", dependencies={"redis": False, "db": True}
    )
    assert payload.status == "degraded"
    assert payload.dependencies["redis"] == "fail"
    assert payload.dependencies["db"] == "ok"


def test_build_health_payload_all_ok() -> None:
    payload = build_health_payload(
        service="svc", version="1.0", dependencies={"redis": True}
    )
    assert payload.status == "ok"
    assert payload.service == "svc"


def test_current_request_id_default() -> None:
    assert current_request_id.get() is None