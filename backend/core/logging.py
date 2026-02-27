"""Structured logging configuration using structlog."""
import logging
import sys
from typing import Any

import structlog

from backend.core.config import settings


def setup_logging() -> None:
    """Configure structlog with JSON output for production."""
    structlog.configure(
        processors=[
            structlog.stdlib.filter_by_level,
            structlog.stdlib.add_logger_name,
            structlog.stdlib.add_log_level,
            structlog.stdlib.PositionalArgumentsFormatter(),
            structlog.processors.TimeStamper(fmt="iso"),
            structlog.processors.StackInfoRenderer(),
            structlog.processors.format_exc_info,
            structlog.processors.UnicodeDecoder(),
            structlog.processors.JSONRenderer(),
        ],
        context_class=dict,
        logger_factory=structlog.stdlib.LoggerFactory(),
        cache_logger_on_first_use=True,
    )

    # Configure standard logging
    logging.basicConfig(
        format="%(message)s",
        stream=sys.stdout,
        level=settings.log_level,
    )


def get_logger(name: str) -> structlog.BoundLogger:
    """Get a structured logger instance."""
    return structlog.get_logger(name)


class LoggerMixin:
    """Mixin to add structured logging to classes."""

    def __init__(self) -> None:
        """Initialize logger for the class."""
        self.logger = get_logger(self.__class__.__name__)

    def log_info(self, msg: str, **kwargs: Any) -> None:
        """Log info level message."""
        self.logger.info(msg, **kwargs)

    def log_debug(self, msg: str, **kwargs: Any) -> None:
        """Log debug level message."""
        self.logger.debug(msg, **kwargs)

    def log_warning(self, msg: str, **kwargs: Any) -> None:
        """Log warning level message."""
        self.logger.warning(msg, **kwargs)

    def log_error(self, msg: str, **kwargs: Any) -> None:
        """Log error level message."""
        self.logger.error(msg, **kwargs)
