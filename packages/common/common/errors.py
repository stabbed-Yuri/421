"""Common error response models and helpers."""

from __future__ import annotations

from typing import Any

from fastapi import HTTPException, status
from pydantic import BaseModel, Field


class ErrorResponse(BaseModel):
    """Canonical JSON error payload returned by every service."""

    code: str = Field(..., description="Application-level error code")
    message: str = Field(..., description="Human-readable error message")
    details: dict[str, Any] | None = Field(
        default=None, description="Optional structured details"
    )
    request_id: str | None = Field(
        default=None, description="Request-ID correlating logs and responses"
    )


class DependencyUnavailableError(HTTPException):
    """Raised when a service-owned dependency is not reachable."""

    def __init__(self, dependency: str, message: str | None = None) -> None:
        super().__init__(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail={
                "code": "dependency_unavailable",
                "message": message or f"Dependency '{dependency}' is unavailable",
                "details": {"dependency": dependency},
            },
        )


def error_payload(
    code: str,
    message: str,
    *,
    details: dict[str, Any] | None = None,
    request_id: str | None = None,
) -> dict[str, Any]:
    """Build a JSON-serializable error payload."""
    payload: dict[str, Any] = {"code": code, "message": message}
    if details is not None:
        payload["details"] = details
    if request_id is not None:
        payload["request_id"] = request_id
    return payload
