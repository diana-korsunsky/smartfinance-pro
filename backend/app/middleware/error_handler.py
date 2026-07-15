from __future__ import annotations

import logging
from http import HTTPStatus

from flask import Flask, jsonify, request
from werkzeug.exceptions import HTTPException

logger = logging.getLogger(__name__)


class ApplicationError(Exception):
    """Base exception for controlled application errors."""

    def __init__(
        self,
        message: str,
        status_code: int = HTTPStatus.BAD_REQUEST,
        error_code: str = "application_error",
    ) -> None:
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.error_code = error_code


def _error_response(message: str, status_code: int, error_code: str) -> tuple[object, int]:
    payload = {
        "error": {
            "code": error_code,
            "message": message,
            "path": request.path,
        }
    }
    return jsonify(payload), status_code


def register_error_handlers(app: Flask) -> None:
    """Register centralized JSON error handlers."""

    @app.errorhandler(ApplicationError)
    def handle_application_error(error: ApplicationError) -> tuple[object, int]:
        return _error_response(error.message, error.status_code, error.error_code)

    @app.errorhandler(HTTPException)
    def handle_http_error(error: HTTPException) -> tuple[object, int]:
        return _error_response(error.description, error.code or 500, error.name.lower().replace(" ", "_"))

    @app.errorhandler(Exception)
    def handle_unexpected_error(error: Exception) -> tuple[object, int]:
        logger.exception("Unhandled application error")
        return _error_response(
            "An unexpected error occurred.",
            HTTPStatus.INTERNAL_SERVER_ERROR,
            "internal_server_error",
        )
