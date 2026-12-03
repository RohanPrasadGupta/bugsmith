from functools import lru_cache
from typing import Literal
from pydantic import model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=True,
    )

    APP_NAME: str = "BUG-SMITH"
    APP_VERSION: str = "1.0.0"
    ENVIRONMENT: Literal["development", "production"] = "development"
    DEBUG: bool = False

    LLM_PROVIDER: Literal["ollama", "anthropic"] = "ollama"
    LLM_TEMPERATURE: float = 0.0
    LLM_MODEL: str = "qwen3:8b"
    ANTHROPIC_API_KEY: str = ""
    OLLAMA_BASE_URL: str = "http://localhost:11434"

    EMBED_PROVIDER: Literal["local", "voyage"] = "local"
    EMBED_MODEL: str = "nomic-embed-text:latest"
    VOYAGE_API_KEY: str = ""

    @model_validator(mode="after")
    def _check_provider_keys(self) -> "Settings":
        if self.LLM_PROVIDER == "anthropic" and not self.ANTHROPIC_API_KEY:
            raise ValueError("ANTHROPIC_API_KEY is required")
        if self.EMBED_PROVIDER == "voyage" and not self.VOYAGE_API_KEY:
            raise ValueError("VOYAGE_API_KEY is required")
        return self


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
