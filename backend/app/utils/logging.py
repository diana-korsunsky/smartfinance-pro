from __future__ import annotations

import logging.config

from app.config import AppSettings


def configure_logging(settings: AppSettings) -> None:
    """Configure application logging with consistent formatting."""
    log_level = "DEBUG" if settings.debug else "INFO"

    logging.config.dictConfig(
        {
            "version": 1,
            "disable_existing_loggers": False,
            "formatters": {
                "default": {
                    "format": "%(asctime)s %(levelname)s [%(name)s] %(message)s",
                }
            },
            "handlers": {
                "console": {
                    "class": "logging.StreamHandler",
                    "formatter": "default",
                }
            },
            "root": {
                "handlers": ["console"],
                "level": log_level,
            },
        }
    )
