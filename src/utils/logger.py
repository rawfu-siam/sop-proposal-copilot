"""Structured JSON rotating logger for console and persistent file output."""

import json
import logging
from datetime import UTC, datetime
from logging.handlers import RotatingFileHandler
from pathlib import Path
from typing import Any

from config.settings import get_settings

_CONFIGURED_ROOTS: set[str] = set()


class JsonLogFormatter(logging.Formatter):
    """Formats log records as single-line JSON objects for log aggregators."""

    def format(self, record: logging.LogRecord) -> str:
        """Serialize a LogRecord into a structured JSON string."""
        payload: dict[str, Any] = {
            "timestamp": datetime.now(UTC).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "module": record.module,
            "line": record.lineno,
            "message": record.getMessage(),
        }

        extra_fields = getattr(record, "extra_fields", None)
        if isinstance(extra_fields, dict) and extra_fields:
            payload["context"] = extra_fields

        if record.exc_info:
            payload["exception"] = self.formatException(record.exc_info)

        return json.dumps(payload, default=str)


def _build_rotating_file_handler(
    log_file_path: Path,
    max_bytes: int,
    backup_count: int,
    formatter: JsonLogFormatter,
) -> RotatingFileHandler | None:
    """Create a RotatingFileHandler, failing safely if the filesystem is read-only."""
    try:
        log_file_path.parent.mkdir(parents=True, exist_ok=True)
        handler = RotatingFileHandler(
            filename=log_file_path,
            maxBytes=max_bytes,
            backupCount=backup_count,
            encoding="utf-8",
        )
        handler.setFormatter(formatter)
        return handler
    except OSError:
        return None


def get_logger(
    name: str, extra: dict[str, Any] | None = None
) -> logging.LoggerAdapter[logging.Logger]:
    """Return a configured LoggerAdapter emitting structured JSON logs."""
    settings = get_settings()
    logger = logging.getLogger(name)
    level = getattr(logging, settings.log_level, logging.INFO)
    logger.setLevel(level)
    logger.propagate = False

    logger_key = f"{name}:{settings.log_level}:{settings.log_file_path}"
    if logger_key not in _CONFIGURED_ROOTS:
        formatter = JsonLogFormatter()
        logger.handlers.clear()

        stream_handler = logging.StreamHandler()
        stream_handler.setLevel(level)
        stream_handler.setFormatter(formatter)
        logger.addHandler(stream_handler)

        file_handler = _build_rotating_file_handler(
            log_file_path=settings.log_file_path,
            max_bytes=settings.log_max_bytes,
            backup_count=settings.log_backup_count,
            formatter=formatter,
        )
        if file_handler is not None:
            file_handler.setLevel(level)
            logger.addHandler(file_handler)

        _CONFIGURED_ROOTS.add(logger_key)

    return logging.LoggerAdapter(logger, {"extra_fields": extra or {}})
