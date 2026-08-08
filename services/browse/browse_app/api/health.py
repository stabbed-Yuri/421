"""Health endpoints for the Browse Service."""

from __future__ import annotations

import asyncio
from typing import Any

from common.health import HealthStatus, build_health_payload
from fastapi import APIRouter, status
from sqlalchemy import text

from browse_app.core.config import get_settings
from browse_app.db.session import get_sessionmaker

router = APIRouter(tags=["health"])


@router.get("/health/live", status_code=status.HTTP_200_OK)
async def liveness() -> dict[str, Any]:
    """Liveness probe: process is up. Must not touch dependencies."""
    settings = get_settings()
    return {"status": "ok", "service": settings.service_name}


@router.get("/health/ready", response_model=HealthStatus)
async def readiness() -> HealthStatus:
    """Readiness probe: verify owned dependencies only."""
    settings = get_settings()

    async def _check_db() -> bool:
        try:
            sm = get_sessionmaker()
            async with sm() as session:
                await asyncio.wait_for(
                    session.execute(text("SELECT 1")), timeout=0.5
                )
            return True
        except Exception:  # noqa: BLE001
            return False

    db_ok = await _check_db()
    return build_health_payload(
        service=settings.service_name,
        version=settings.service_version,
        dependencies={"postgres": db_ok},
    )