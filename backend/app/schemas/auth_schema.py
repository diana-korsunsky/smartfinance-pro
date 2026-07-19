from __future__ import annotations

from marshmallow import fields

from app.schemas.base import BaseSchema
from app.schemas.user_schema import UserResponseSchema


class TokenPairSchema(BaseSchema):
    access_token = fields.String(required=True)
    refresh_token = fields.String(required=True)
    token_type = fields.String(required=True)


class AuthResponseSchema(BaseSchema):
    user = fields.Nested(UserResponseSchema, required=True)
    tokens = fields.Nested(TokenPairSchema, required=True)
