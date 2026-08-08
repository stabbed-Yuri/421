"""Core configuration for the Browse Service."""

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
    service_name: str = "browse-service"
    service_version: str = "0.1.0"

    database_url: str = Field(
        default="postgresql+asyncpg://browse_user:browse_pass@postgres:5432/browse_db",
        alias="BROWSE_DATABASE_URL",
    )

    redis_url: str = Field(default="redis://redis:6379/0", alias="REDIS_URL")

    booking_service_url: str = Field(
        default="http://booking-service:8000", alias="BOOKING_SERVICE_URL"
    )
    payment_service_url: str = Field(
        default="http://payment-service:8000", alias="PAYMENT_SERVICE_URL"
    )
    public_base_url: str = Field(default="http://localhost:8080", alias="PUBLIC_BASE_URL")


_settings: Settings | None = None


def get_settings() -> Settings:
    """Return a cached Settings instance."""
    global _settings
    if _settings is None:
        _settings = Settings()
    return _settings