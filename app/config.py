from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


BASE_DIR = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    app_env: str = "development"
    google_api_key: str | None = None
    gemini_api_key: str | None = None
    llm_model: str = "gemini/gemini-2.5-flash-lite"

    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @property
    def llm_api_key(self) -> str | None:
        return self.google_api_key or self.gemini_api_key


@lru_cache
def get_settings() -> Settings:
    return Settings()
