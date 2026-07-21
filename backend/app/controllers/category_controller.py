from __future__ import annotations

from flask import jsonify, request

from app.controllers.request_utils import query_bool, query_int
from app.middleware.auth import get_authenticated_user
from app.schemas import (
    CategoryCreateSchema,
    CategoryResponseSchema,
    CategoryUpdateSchema,
    load_validated,
)
from app.services import CategoryService

category_response_schema = CategoryResponseSchema()
categories_response_schema = CategoryResponseSchema(many=True)


def create_category() -> tuple[object, int]:
    actor = get_authenticated_user()
    payload = load_validated(CategoryCreateSchema(), request.get_json(silent=True))
    category = CategoryService().create_category(actor, payload)
    return jsonify({"category": category_response_schema.dump(category)}), 201


def list_categories() -> tuple[object, int]:
    actor = get_authenticated_user()
    limit = query_int("limit", 50)
    offset = query_int("offset", 0)
    category_type = request.args.get("type")
    include_inactive = query_bool("include_inactive", False)
    categories, total = CategoryService().list_categories(
        actor,
        limit=limit,
        offset=offset,
        category_type=category_type,
        include_inactive=include_inactive,
    )
    return (
        jsonify(
            {
                "categories": categories_response_schema.dump(categories),
                "pagination": {
                    "limit": min(max(limit, 1), 100),
                    "offset": max(offset, 0),
                    "total": total,
                },
            }
        ),
        200,
    )


def get_category(category_id: str) -> tuple[object, int]:
    actor = get_authenticated_user()
    category = CategoryService().get_category(actor, category_id)
    return jsonify({"category": category_response_schema.dump(category)}), 200


def update_category(category_id: str) -> tuple[object, int]:
    actor = get_authenticated_user()
    payload = load_validated(CategoryUpdateSchema(), request.get_json(silent=True))
    category = CategoryService().update_category(actor, category_id, payload)
    return jsonify({"category": category_response_schema.dump(category)}), 200


def deactivate_category(category_id: str) -> tuple[object, int]:
    actor = get_authenticated_user()
    category = CategoryService().deactivate_category(actor, category_id)
    return jsonify({"category": category_response_schema.dump(category)}), 200
