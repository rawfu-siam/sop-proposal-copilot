"""Structured JSON rotating logger for console and persistent file output."""

import json
import logging
from datetime import UTC, datetime

# from logging.handlers import RotatingFileHandler
# from pathlib import Path
from typing import Any

# from config.settings import get_settings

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
