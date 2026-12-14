"""Runtime configuration validated at startup via Pydantic BaseSettings."""

from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import Field, SecretStr, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Typed application settings loaded from environment variables and `.env`."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )

    openai_api_key: SecretStr = Field(..., alias="OPENAI_API_KEY")
    openai_chat_model: str = Field(default="gpt-4o-mini", alias="OPENAI_CHAT_MODEL")
    openai_embedding_model: str = Field(
        default="text-embedding-3-small",
        alias="OPENAI_EMBEDDING_MODEL",
    )

    chroma_persist_dir: Path = Field(
        default=Path("./chroma_db"),
        alias="CHROMA_PERSIST_DIR",
    )
    chroma_collection_name: str = Field(
        default="sop_proposal_knowledge",
        alias="CHROMA_COLLECTION_NAME",
    )

    slack_webhook_url: str = Field(..., alias="SLACK_WEBHOOK_URL")
    n8n_webhook_url: str = Field(..., alias="N8N_WEBHOOK_URL")

    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = Field(
        default="INFO",
        alias="LOG_LEVEL",
    )
    log_file_path: Path = Field(
        default=Path("./logs/app.log"),
        alias="LOG_FILE_PATH",
    )
    log_max_bytes: int = Field(default=52_428_800, gt=1024, alias="LOG_MAX_BYTES")
    log_backup_count: int = Field(default=5, ge=1, le=50, alias="LOG_BACKUP_COUNT")

    min_grounding_confidence: float = Field(
        default=0.65,
        ge=0.0,
        le=1.0,
        alias="MIN_GROUNDING_CONFIDENCE",
    )
    request_timeout_seconds: float = Field(
        default=30.0,
        gt=1.0,
        le=300.0,
        alias="REQUEST_TIMEOUT_SECONDS",
    )

    @field_validator("openai_api_key")
    @classmethod
    def validate_openai_api_key(cls, value: SecretStr) -> SecretStr:
        """Ensure a non-empty OpenAI API key is provided at startup."""
        secret_value = value.get_secret_value().strip()
        if not secret_value:
            raise ValueError("OPENAI_API_KEY must not be empty.")
        return value

    @field_validator("slack_webhook_url", "n8n_webhook_url")
    @classmethod
    def validate_http_webhook_url(cls, value: str) -> str:
        """Ensure configured webhook URLs use an explicit HTTP or HTTPS scheme."""
        cleaned = value.strip()
        if not cleaned.startswith(("https://", "http://")):
            raise ValueError(f"Webhook URL must start with http:// or https://, got '{cleaned}'.")
        return cleaned

    @field_validator("chroma_collection_name")
    @classmethod
    def validate_collection_name(cls, value: str) -> str:
        """Ensure Chroma collection name is non-empty without whitespace."""
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("CHROMA_COLLECTION_NAME must not be empty.")
        return cleaned


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return a cached Settings instance validated once per process."""
    return Settings()
