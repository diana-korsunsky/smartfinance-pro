from __future__ import annotations

from flask import jsonify, request

from app.middleware.auth import get_authenticated_user
from app.schemas import CreateUserSchema, UpdateUserSchema, UserResponseSchema, load_validated
from app.services import UserService

user_response_schema = UserResponseSchema()
users_response_schema = UserResponseSchema(many=True)


def create_user() -> tuple[object, int]:
    actor = get_authenticated_user()
    payload = load_validated(CreateUserSchema(), request.get_json(silent=True))
    user = UserService().create_user(actor, payload)
    return jsonify({"user": user_response_schema.dump(user)}), 201


def list_users() -> tuple[object, int]:
    actor = get_authenticated_user()
    limit = _query_int("limit", 50)
    offset = _query_int("offset", 0)
    include_inactive = request.args.get("include_inactive", "false").lower() == "true"
    users, total = UserService().list_users(actor, limit=limit, offset=offset, include_inactive=include_inactive)
    return (
        jsonify(
            {
                "users": users_response_schema.dump(users),
                "pagination": {
                    "limit": min(max(limit, 1), 100),
                    "offset": max(offset, 0),
                    "total": total,
                },
            }
        ),
        200,
    )


def get_user(user_id: str) -> tuple[object, int]:
    actor = get_authenticated_user()
    user = UserService().get_user(actor, user_id)
    return jsonify({"user": user_response_schema.dump(user)}), 200


def update_user(user_id: str) -> tuple[object, int]:
    actor = get_authenticated_user()
    payload = load_validated(UpdateUserSchema(), request.get_json(silent=True))
    user = UserService().update_user(actor, user_id, payload)
    return jsonify({"user": user_response_schema.dump(user)}), 200


def deactivate_user(user_id: str) -> tuple[object, int]:
    actor = get_authenticated_user()
    user = UserService().deactivate_user(actor, user_id)
    return jsonify({"user": user_response_schema.dump(user)}), 200


def _query_int(name: str, default: int) -> int:
    raw_value = request.args.get(name)
    if raw_value is None:
        return default
    try:
        return int(raw_value)
    except ValueError:
        return default
