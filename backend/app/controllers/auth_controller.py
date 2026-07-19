from __future__ import annotations

from flask import jsonify, request

from app.middleware.auth import get_authenticated_user
from app.schemas import (
    AuthResponseSchema,
    LoginSchema,
    ProfileUpdateSchema,
    RegisterSchema,
    TokenPairSchema,
    UserResponseSchema,
    load_validated,
)
from app.services import AuthResult, AuthService, AuthTokens, UserService

auth_response_schema = AuthResponseSchema()
token_pair_schema = TokenPairSchema()
user_response_schema = UserResponseSchema()


def register() -> tuple[object, int]:
    payload = load_validated(RegisterSchema(), request.get_json(silent=True))
    result = AuthService().register(payload)
    return jsonify(auth_response_schema.dump(_auth_response(result))), 201


def login() -> tuple[object, int]:
    payload = load_validated(LoginSchema(), request.get_json(silent=True))
    result = AuthService().login(payload)
    return jsonify(auth_response_schema.dump(_auth_response(result))), 200


def refresh_token() -> tuple[object, int]:
    user = get_authenticated_user()
    tokens = AuthService().refresh_access_token(user)
    return jsonify(token_pair_schema.dump(_token_response(tokens))), 200


def get_profile() -> tuple[object, int]:
    user = get_authenticated_user()
    return jsonify({"user": user_response_schema.dump(user)}), 200


def update_profile() -> tuple[object, int]:
    user = get_authenticated_user()
    payload = load_validated(ProfileUpdateSchema(), request.get_json(silent=True))
    updated_user = UserService().update_user(user, user.id, payload)
    return jsonify({"user": user_response_schema.dump(updated_user)}), 200


def _auth_response(result: AuthResult) -> dict[str, object]:
    return {
        "user": result.user,
        "tokens": _token_response(result.tokens),
    }


def _token_response(tokens: AuthTokens) -> dict[str, str]:
    return {
        "access_token": tokens.access_token,
        "refresh_token": tokens.refresh_token,
        "token_type": tokens.token_type,
    }
