"""Configuration for BlackBird. Personal, educational, and legitimate research use only."""

from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "BlackBird"
    app_env: str = "local"

    default_depth: int = Field(default=2, ge=1, le=5)
    strict_robots: bool = True
    min_delay_seconds: int = Field(default=2, ge=1)
    max_delay_seconds: int = Field(default=5, ge=2)
    request_timeout_ms: int = Field(default=30000, ge=1000)
    max_pages_per_job: int = Field(default=80, ge=1, le=500)

    browser_concurrency: int = Field(default=1, ge=1, le=4)
    headless: bool = True
    memory_soft_limit_gb: int = Field(default=12, ge=4)

    db_path: Path = Path("./data/blackbird.db")
    encryption_enabled: bool = True
    encryption_key: str | None = None

    ollama_base_url: str = "http://127.0.0.1:11434"
    ollama_model: str = "qwen2.5:14b-instruct-q4_K_M"

    frontend_dist: Path = Path("../frontend/dist/blackbird/browser")

    model_config = SettingsConfigDict(
        env_prefix="BLACKBIRD_",
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    settings = Settings()
    settings.db_path.parent.mkdir(parents=True, exist_ok=True)
    return settings
