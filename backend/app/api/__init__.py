from __future__ import annotations

from flask import Flask

from app.api.health import health_blueprint
from app.config import AppSettings


def register_api_routes(app: Flask, settings: AppSettings) -> None:
    """Register versioned API blueprints."""
    app.register_blueprint(health_blueprint, url_prefix=f"{settings.api_prefix}/health")
