"""Smoke tests ensuring all public modules import cleanly."""

from __future__ import annotations


def test_app_imports() -> None:
    from browse_app.main import create_app

    app = create_app()
    assert app.title == "CinemaSeat Browse Service"


def test_common_modules_import() -> None:
    from common.errors import error_payload
    from common.health import HealthStatus, build_health_payload
    from common.logging import configure_logging
    from common.middleware import RequestIDMiddleware

    payload = error_payload(code="x", message="y")
    assert payload["code"] == "x"
    assert isinstance(HealthStatus(status="ok", service="s", version="1"), object)
    assert callable(configure_logging)
    assert callable(RequestIDMiddleware)
    p = build_health_payload(service="s", version="1", dependencies={})
    assert p.service == "s"