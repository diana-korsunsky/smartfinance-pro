from __future__ import annotations

from flask import Flask
from flask_cors import CORS

from app.api import register_api_routes
from app.config import AppSettings, get_settings
from app.database import db, migrate
from app.database.seed import register_seed_commands
from app.middleware.error_handler import register_error_handlers
from app.security.jwt import configure_jwt_handlers, jwt
from app.utils.logging import configure_logging


def create_app(settings: AppSettings | None = None) -> Flask:
    """Create and configure the Flask application."""
    active_settings = settings or get_settings()
    configure_logging(active_settings)

    app = Flask(__name__)
    app.config.from_mapping(active_settings.to_flask_config())
    app.config["APP_SETTINGS"] = active_settings

    CORS(
        app,
        resources={f"{active_settings.api_prefix}/*": {"origins": active_settings.cors_origins}},
        supports_credentials=True,
    )

    db.init_app(app)
    from app import models as _models

    migrate.init_app(app, db)
    jwt.init_app(app)
    configure_jwt_handlers(jwt)
    register_seed_commands(app)
    register_error_handlers(app)
    register_api_routes(app, active_settings)

    @app.get("/")
    def root() -> tuple[dict[str, str], int]:
        return (
            {
                "service": active_settings.service_name,
                "status": "ok",
                "api": active_settings.api_prefix,
            },
            200,
        )

    @app.get("/favicon.ico")
    def favicon() -> tuple[str, int]:
        return "", 204

    return app
