from __future__ import annotations

from marshmallow import ValidationError, fields, validate, validates

from app.schemas.base import BaseSchema

PASSWORD_MIN_LENGTH = 8
PASSWORD_MAX_LENGTH = 128
VALID_ROLES = ("user", "admin")


def _validate_display_name(value: str) -> None:
    cleaned_value = value.strip()
    if len(cleaned_value) < 2:
        raise ValidationError("Name must contain at least two non-space characters.")
    if len(cleaned_value) > 100:
        raise ValidationError("Name cannot be longer than 100 characters.")


class UserResponseSchema(BaseSchema):
    id = fields.String(required=True)
    email = fields.Email(required=True)
    first_name = fields.String(required=True)
    last_name = fields.String(required=True)
    role = fields.String(required=True)
    is_active = fields.Boolean(required=True)
    created_at = fields.DateTime(required=True)
    updated_at = fields.DateTime(required=True)


class RegisterSchema(BaseSchema):
    email = fields.Email(required=True)
    password = fields.String(
        required=True,
        load_only=True,
        validate=validate.Length(min=PASSWORD_MIN_LENGTH, max=PASSWORD_MAX_LENGTH),
    )
    first_name = fields.String(required=True, validate=_validate_display_name)
    last_name = fields.String(required=True, validate=_validate_display_name)

    @validates("password")
    def validate_password(self, value: str) -> None:
        _validate_password_strength(value)


class LoginSchema(BaseSchema):
    email = fields.Email(required=True)
    password = fields.String(
        required=True,
        load_only=True,
        validate=validate.Length(min=1, max=PASSWORD_MAX_LENGTH),
    )


class CreateUserSchema(RegisterSchema):
    role = fields.String(load_default="user", validate=validate.OneOf(VALID_ROLES))
    is_active = fields.Boolean(load_default=True)


class UpdateUserSchema(BaseSchema):
    email = fields.Email()
    password = fields.String(load_only=True, validate=validate.Length(min=PASSWORD_MIN_LENGTH, max=PASSWORD_MAX_LENGTH))
    first_name = fields.String(validate=_validate_display_name)
    last_name = fields.String(validate=_validate_display_name)
    role = fields.String(validate=validate.OneOf(VALID_ROLES))
    is_active = fields.Boolean()

    @validates("password")
    def validate_password(self, value: str) -> None:
        _validate_password_strength(value)


class ProfileUpdateSchema(BaseSchema):
    email = fields.Email()
    password = fields.String(load_only=True, validate=validate.Length(min=PASSWORD_MIN_LENGTH, max=PASSWORD_MAX_LENGTH))
    first_name = fields.String(validate=_validate_display_name)
    last_name = fields.String(validate=_validate_display_name)

    @validates("password")
    def validate_password(self, value: str) -> None:
        _validate_password_strength(value)


def _validate_password_strength(value: str) -> None:
    if any(character.isspace() for character in value):
        raise ValidationError("Password cannot contain spaces.")
    if not any(character.islower() for character in value):
        raise ValidationError("Password must contain at least one lowercase letter.")
    if not any(character.isupper() for character in value):
        raise ValidationError("Password must contain at least one uppercase letter.")
    if not any(character.isdigit() for character in value):
        raise ValidationError("Password must contain at least one number.")
