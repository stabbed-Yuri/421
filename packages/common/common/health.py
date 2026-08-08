"""Shared health response models."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


class HealthStatus(BaseModel):
    """Health probe response."""

    status: Literal["ok", "degraded", "unavailable"] = Field(
        default="ok", description="Aggregate service health"
    )
    service: str = Field(..., description="Logical service name")
    version: str = Field(..., description="Service version string")
    dependencies: dict[str, Literal["ok", "fail"]] = Field(
        default_factory=dict,
        description="Per-dependency health status",
    )


def build_health_payload(
    *,
    service: str,
    version: str,
    dependencies: dict[str, bool] | None = None,
) -> HealthStatus:
    """Build a HealthStatus payload from raw dep checks."""
    raw = dependencies or {}
    dep_status: dict[str, Literal["ok", "fail"]] = {
        name: "ok" if ok else "fail" for name, ok in raw.items()
    }
    overall: Literal["ok", "degraded", "unavailable"] = "ok"
    if any(v == "fail" for v in dep_status.values()):
        overall = "degraded"
    return HealthStatus(
        status=overall, service=service, version=version, dependencies=dep_status
    )
