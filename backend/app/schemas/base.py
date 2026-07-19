from __future__ import annotations

from marshmallow import EXCLUDE, Schema, ValidationError

from app.middleware.error_handler import ValidationAppError


class BaseSchema(Schema):
    """Base schema with strict loading behavior by default."""

    class Meta:
        unknown = EXCLUDE


def load_validated(schema: Schema, payload: object) -> dict[str, object]:
    """Load and validate request data, raising an application error on failure."""
    try:
        return dict(schema.load(payload or {}))
    except ValidationError as exc:
        raise ValidationAppError(_format_validation_error(exc.messages)) from exc


def _format_validation_error(messages: object) -> str:
    if isinstance(messages, dict):
        parts: list[str] = []
        for field, errors in messages.items():
            if isinstance(errors, list):
                parts.append(f"{field}: {', '.join(str(error) for error in errors)}")
            else:
                parts.append(f"{field}: {errors}")
        return "; ".join(parts)
    return str(messages)
