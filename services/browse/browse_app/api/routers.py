"""API router aggregator for the Browse Service."""

from fastapi import APIRouter

from browse_app.api.health import router as health_router

api_router = APIRouter()
api_router.include_router(health_router)