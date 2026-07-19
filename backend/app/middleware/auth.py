from __future__ import annotations

from collections.abc import Callable
from functools import wraps
from typing import Any, TypeVar

from flask_jwt_extended import current_user, verify_jwt_in_request

from app.middleware.error_handler import AuthenticationError, AuthorizationError
from app.models import User

ViewFunction = TypeVar("ViewFunction", bound=Callable[..., Any])


def active_user_required(refresh: bool = False) -> Callable[[ViewFunction], ViewFunction]:
    """Require a valid token attached to an active user."""

    def decorator(view: ViewFunction) -> ViewFunction:
        @wraps(view)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            verify_jwt_in_request(refresh=refresh)
            user = get_authenticated_user()
            if not user.is_active:
                raise AuthenticationError("The authenticated user is inactive.")
            return view(*args, **kwargs)

        return wrapper  # type: ignore[return-value]

    return decorator


def admin_required(view: ViewFunction) -> ViewFunction:
    """Require an active administrator account."""

    @wraps(view)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        verify_jwt_in_request()
        user = get_authenticated_user()
        if not user.is_active:
            raise AuthenticationError("The authenticated user is inactive.")
        if user.role != "admin":
            raise AuthorizationError("Administrator access is required.")
        return view(*args, **kwargs)

    return wrapper  # type: ignore[return-value]


def get_authenticated_user() -> User:
    user = current_user
    if user is None:
        raise AuthenticationError("Authentication is required.")
    return user
