"""FastAPI application factory for the Browse Service."""

from __future__ import annotations

import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Any

from common.errors import error_payload
from common.logging import configure_logging
from common.middleware import RequestIDMiddleware, get_request_id
from fastapi import FastAPI, Request, Response, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from browse_app.api.routers import api_router
from browse_app.core.config import get_settings
from browse_app.db.session import dispose_engine, get_engine

_logger = logging.getLogger(__name__)


@asynccontextmanager
async def _lifespan(app: FastAPI) -> AsyncIterator[None]:
    settings = get_settings()
    configure_logging(settings.log_level)
    _logger.info(
        "service_starting",
        extra={"service": settings.service_name, "version": settings.service_version},
    )
    # Eagerly construct the engine so misconfigurations fail fast.
    get_engine()
    try:
        yield
    finally:
        _logger.info("service_stopping", extra={"service": settings.service_name})
        await dispose_engine()


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(
        title="CinemaSeat Browse Service",
        description="Read-only catalogue of movies, theatres, showtimes, and seat layouts.",
        version=settings.service_version,
        lifespan=_lifespan,
    )

    app.add_middleware(RequestIDMiddleware)
    _register_exception_handlers(app)

    @app.get("/", include_in_schema=False)
    async def root() -> dict[str, Any]:
        return {
            "service": settings.service_name,
            "version": settings.service_version,
            "docs": "/docs",
        }

    app.include_router(api_router)
    return app


def _register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(StarletteHTTPException)
    async def http_exc_handler(request: Request, exc: StarletteHTTPException) -> Response:
        rid = get_request_id()
        detail: Any = exc.detail
        if isinstance(detail, dict) and {"code", "message"} <= set(detail.keys()):
            payload = error_payload(
                code=str(detail.get("code", "http_error")),
                message=str(detail.get("message", "HTTP error")),
                details=detail.get("details"),
                request_id=rid,
            )
        else:
            payload = error_payload(
                code="http_error",
                message=str(detail) if detail else "HTTP error",
                request_id=rid,
            )
        return JSONResponse(status_code=exc.status_code, content=payload)

    @app.exception_handler(RequestValidationError)
    async def validation_handler(request: Request, exc: RequestValidationError) -> Response:
        rid = get_request_id()
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            content=error_payload(
                code="validation_error",
                message="Request validation failed",
                details={"errors": exc.errors()},
                request_id=rid,
            ),
        )

    @app.exception_handler(Exception)
    async def unhandled_handler(request: Request, exc: Exception) -> Response:
        rid = get_request_id()
        _logger.exception("unhandled_exception", extra={"request_id": rid})
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=error_payload(
                code="internal_error",
                message="Internal server error",
                request_id=rid,
            ),
        )


app = create_app()