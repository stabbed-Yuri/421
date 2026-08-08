"""Shared cross-cutting infrastructure for CinemaSeat services."""

from common.errors import (
    DependencyUnavailableError,
    ErrorResponse,
    error_payload,
)
from common.health import HealthStatus, build_health_payload
from common.logging import configure_logging
from common.middleware import RequestIDMiddleware

__all__ = [
    "DependencyUnavailableError",
    "ErrorResponse",
    "HealthStatus",
    "RequestIDMiddleware",
    "build_health_payload",
    "configure_logging",
    "error_payload",
]
