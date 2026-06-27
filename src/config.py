"""Environment-based application settings."""

from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


PROJECT_ROOT = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    """Settings loaded from the project's `.env` file."""

    gemini_api_key: str = Field(min_length=1)
    gemini_model: str = "gemini-2.5-flash"
    database_path: Path = Path("data/resume_analyzer.db")
    log_level: str = "INFO"

    model_config = SettingsConfigDict(
        env_file=PROJECT_ROOT / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    """Return one validated settings object for the running process."""
    settings = Settings()
    if not settings.database_path.is_absolute():
        settings.database_path = PROJECT_ROOT / settings.database_path
    return settings
