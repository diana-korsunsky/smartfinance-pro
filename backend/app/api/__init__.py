from __future__ import annotations

from flask import Flask

from app.api.auth import auth_blueprint
from app.api.health import health_blueprint
from app.api.users import users_blueprint
from app.config import AppSettings


def register_api_routes(app: Flask, settings: AppSettings) -> None:
    """Register versioned API blueprints."""
    app.register_blueprint(auth_blueprint, url_prefix=f"{settings.api_prefix}/auth")
    app.register_blueprint(health_blueprint, url_prefix=f"{settings.api_prefix}/health")
    app.register_blueprint(users_blueprint, url_prefix=f"{settings.api_prefix}/users")
