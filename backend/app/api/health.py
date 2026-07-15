from __future__ import annotations

import logging

from flask import Blueprint, current_app
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from app.database import db

logger = logging.getLogger(__name__)

health_blueprint = Blueprint("health", __name__)


@health_blueprint.get("")
def health_check() -> tuple[dict[str, object], int]:
    """Return process-level health information."""
    return (
        {
            "service": current_app.config["SERVICE_NAME"],
            "environment": current_app.config["APP_ENV"],
            "status": "ok",
        },
        200,
    )


@health_blueprint.get("/database")
def database_health_check() -> tuple[dict[str, object], int]:
    """Verify that the API can reach PostgreSQL."""
    try:
        db.session.execute(text("SELECT 1")).scalar_one()
    except SQLAlchemyError as exc:
        logger.exception("Database health check failed")
        return (
            {
                "service": current_app.config["SERVICE_NAME"],
                "status": "unhealthy",
                "database": "unavailable",
                "detail": exc.__class__.__name__,
            },
            503,
        )

    return (
        {
            "service": current_app.config["SERVICE_NAME"],
            "status": "ok",
            "database": "available",
        },
        200,
    )
