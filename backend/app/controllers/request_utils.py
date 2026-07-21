from __future__ import annotations

from datetime import date

from flask import request

from app.middleware.error_handler import ValidationAppError


def query_bool(name: str, default: bool = False) -> bool:
    """Read a boolean query parameter using common web API spellings."""
    raw_value = request.args.get(name)
    if raw_value is None:
        return default
    return raw_value.strip().lower() in {"1", "true", "yes", "on"}


def query_date(name: str) -> date | None:
    """Read an ISO-8601 date query parameter."""
    raw_value = request.args.get(name)
    if not raw_value:
        return None
    try:
        return date.fromisoformat(raw_value)
    except ValueError as exc:
        raise ValidationAppError(f"{name} must be a valid ISO date.") from exc


def query_int(name: str, default: int) -> int:
    """Read an integer query parameter with a safe fallback."""
    raw_value = request.args.get(name)
    if raw_value is None:
        return default
    try:
        return int(raw_value)
    except ValueError:
        return default
