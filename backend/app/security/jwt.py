from __future__ import annotations

from flask import jsonify, request
from flask_jwt_extended import JWTManager

from app.database import db
from app.models import User

jwt = JWTManager()


def configure_jwt_handlers(jwt_manager: JWTManager) -> None:
    """Configure JWT user loading and consistent JSON error responses."""

    @jwt_manager.user_lookup_loader
    def load_user_from_token(_jwt_header: dict[str, object], jwt_data: dict[str, object]) -> User | None:
        user_id = str(jwt_data["sub"])
        return db.session.get(User, user_id)

    @jwt_manager.unauthorized_loader
    def handle_missing_token(reason: str) -> tuple[object, int]:
        return _jwt_error("authentication_required", reason, 401)

    @jwt_manager.invalid_token_loader
    def handle_invalid_token(reason: str) -> tuple[object, int]:
        return _jwt_error("invalid_token", reason, 422)

    @jwt_manager.expired_token_loader
    def handle_expired_token(_jwt_header: dict[str, object], _jwt_data: dict[str, object]) -> tuple[object, int]:
        return _jwt_error("token_expired", "The authentication token has expired.", 401)

    @jwt_manager.needs_fresh_token_loader
    def handle_needs_fresh_token(_jwt_header: dict[str, object], _jwt_data: dict[str, object]) -> tuple[object, int]:
        return _jwt_error("fresh_token_required", "A fresh authentication token is required.", 401)

    @jwt_manager.revoked_token_loader
    def handle_revoked_token(_jwt_header: dict[str, object], _jwt_data: dict[str, object]) -> tuple[object, int]:
        return _jwt_error("token_revoked", "The authentication token has been revoked.", 401)


def _jwt_error(error_code: str, message: str, status_code: int) -> tuple[object, int]:
    return (
        jsonify(
            {
                "error": {
                    "code": error_code,
                    "message": message,
                    "path": request.path,
                }
            }
        ),
        status_code,
    )
