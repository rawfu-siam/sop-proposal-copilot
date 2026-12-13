"""Runtime configuration validated at startup via Pydantic BaseSettings."""

# from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import Field, SecretStr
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
