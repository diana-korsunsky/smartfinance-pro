from __future__ import annotations

from marshmallow import ValidationError, fields, validate, validates

from app.schemas.base import BaseSchema

PASSWORD_MIN_LENGTH = 8
PASSWORD_MAX_LENGTH = 128
VALID_ROLES = ("user", "admin")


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
    first_name = fields.String(required=True, validate=validate.Length(min=1, max=100))
    last_name = fields.String(required=True, validate=validate.Length(min=1, max=100))

    @validates("password")
    def validate_password(self, value: str) -> None:
        _validate_password_strength(value)


class LoginSchema(BaseSchema):
    email = fields.Email(required=True)
    password = fields.String(required=True, load_only=True)


class CreateUserSchema(RegisterSchema):
    role = fields.String(load_default="user", validate=validate.OneOf(VALID_ROLES))
    is_active = fields.Boolean(load_default=True)


class UpdateUserSchema(BaseSchema):
    email = fields.Email()
    password = fields.String(load_only=True, validate=validate.Length(min=PASSWORD_MIN_LENGTH, max=PASSWORD_MAX_LENGTH))
    first_name = fields.String(validate=validate.Length(min=1, max=100))
    last_name = fields.String(validate=validate.Length(min=1, max=100))
    role = fields.String(validate=validate.OneOf(VALID_ROLES))
    is_active = fields.Boolean()

    @validates("password")
    def validate_password(self, value: str) -> None:
        _validate_password_strength(value)


class ProfileUpdateSchema(BaseSchema):
    email = fields.Email()
    password = fields.String(load_only=True, validate=validate.Length(min=PASSWORD_MIN_LENGTH, max=PASSWORD_MAX_LENGTH))
    first_name = fields.String(validate=validate.Length(min=1, max=100))
    last_name = fields.String(validate=validate.Length(min=1, max=100))

    @validates("password")
    def validate_password(self, value: str) -> None:
        _validate_password_strength(value)


def _validate_password_strength(value: str) -> None:
    has_letter = any(character.isalpha() for character in value)
    has_number = any(character.isdigit() for character in value)
    if not has_letter or not has_number:
        raise ValidationError("Password must contain at least one letter and one number.")
