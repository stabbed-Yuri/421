"""Smoke tests ensuring all public modules import cleanly."""

from __future__ import annotations


def test_app_imports() -> None:
    from booking_app.main import create_app

    app = create_app()
    assert app.title == "CinemaSeat Booking Service"