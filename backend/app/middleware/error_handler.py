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


class ValidationAppError(ApplicationError):
    """Raised when incoming request data is invalid."""

    def __init__(self, message: str = "Request validation failed.") -> None:
        super().__init__(message, HTTPStatus.BAD_REQUEST, "validation_error")


class AuthenticationError(ApplicationError):
    """Raised when credentials or authentication state are invalid."""

    def __init__(self, message: str = "Authentication failed.") -> None:
        super().__init__(message, HTTPStatus.UNAUTHORIZED, "authentication_error")


class AuthorizationError(ApplicationError):
    """Raised when a user does not have permission for an action."""

    def __init__(self, message: str = "You do not have permission to perform this action.") -> None:
        super().__init__(message, HTTPStatus.FORBIDDEN, "authorization_error")


class ResourceNotFoundError(ApplicationError):
    """Raised when a requested resource does not exist."""

    def __init__(self, message: str = "Resource not found.") -> None:
        super().__init__(message, HTTPStatus.NOT_FOUND, "not_found")


class ConflictError(ApplicationError):
    """Raised when a request conflicts with existing state."""

    def __init__(self, message: str = "Resource already exists.") -> None:
        super().__init__(message, HTTPStatus.CONFLICT, "conflict")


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
