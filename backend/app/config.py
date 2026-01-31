"""Application configuration using pydantic-settings."""

import json
from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # Gemini API
    gemini_api_key: str
    default_model: str = "gemini-2.0-flash"

    # Server
    api_host: str = "0.0.0.0"
    api_port: int = 8000

    # CORS - accepts JSON string or list
    cors_origins: str = '["http://localhost:5173"]'

    # Debug
    debug: bool = False

    @property
    def cors_origins_list(self) -> list[str]:
        """Parse CORS origins from JSON string."""
        if isinstance(self.cors_origins, list):
            return self.cors_origins
        try:
            return json.loads(self.cors_origins)
        except json.JSONDecodeError:
            return ["http://localhost:5173"]


@lru_cache
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()
