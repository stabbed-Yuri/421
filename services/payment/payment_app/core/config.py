"""Core configuration for the Payment Service."""

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Typed environment configuration."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    environment: str = Field(default="development", alias="ENVIRONMENT")
    log_level: str = Field(default="INFO", alias="LOG_LEVEL")
    service_name: str = "payment-service"
    service_version: str = "0.1.0"

    database_url: str = Field(
        default="postgresql+asyncpg://payment_user:payment_pass@postgres:5432/payment_db",
        alias="PAYMENT_DATABASE_URL",
    )
    redis_url: str = Field(default="redis://redis:6379/0", alias="REDIS_URL")

    gateway_base_url: str = Field(
        default="http://gateway:9000", alias="GATEWAY_BASE_URL"
    )
    payment_pending_ttl_seconds: int = Field(
        default=600, alias="PAYMENT_PENDING_TTL_SECONDS"
    )

    browse_service_url: str = Field(
        default="http://browse-service:8000", alias="BROWSE_SERVICE_URL"
    )
    booking_service_url: str = Field(
        default="http://booking-service:8000", alias="BOOKING_SERVICE_URL"
    )
    public_base_url: str = Field(default="http://localhost:8080", alias="PUBLIC_BASE_URL")
    internal_service_token: str = Field(
        default="change-me-in-production", alias="INTERNAL_SERVICE_TOKEN"
    )


_settings: Settings | None = None


def get_settings() -> Settings:
    global _settings
    if _settings is None:
        _settings = Settings()
    return _settings