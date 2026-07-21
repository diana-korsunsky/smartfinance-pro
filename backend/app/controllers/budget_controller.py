from __future__ import annotations

from flask import jsonify, request

from app.controllers.request_utils import query_bool, query_int
from app.middleware.auth import get_authenticated_user
from app.schemas import BudgetCreateSchema, BudgetResponseSchema, BudgetUpdateSchema, load_validated
from app.services import BudgetService

budget_response_schema = BudgetResponseSchema()
budgets_response_schema = BudgetResponseSchema(many=True)


def create_budget() -> tuple[object, int]:
    actor = get_authenticated_user()
    payload = load_validated(BudgetCreateSchema(), request.get_json(silent=True))
    budget = BudgetService().create_budget(actor, payload)
    return jsonify({"budget": budget_response_schema.dump(budget)}), 201


def list_budgets() -> tuple[object, int]:
    actor = get_authenticated_user()
    limit = query_int("limit", 50)
    offset = query_int("offset", 0)
    is_active = query_bool("is_active", True) if "is_active" in request.args else None
    budgets, total = BudgetService().list_budgets(actor, limit=limit, offset=offset, is_active=is_active)
    return (
        jsonify(
            {
                "budgets": budgets_response_schema.dump(budgets),
                "pagination": {
                    "limit": min(max(limit, 1), 100),
                    "offset": max(offset, 0),
                    "total": total,
                },
            }
        ),
        200,
    )


def get_budget(budget_id: str) -> tuple[object, int]:
    actor = get_authenticated_user()
    budget = BudgetService().get_budget(actor, budget_id)
    return jsonify({"budget": budget_response_schema.dump(budget)}), 200


def update_budget(budget_id: str) -> tuple[object, int]:
    actor = get_authenticated_user()
    payload = load_validated(BudgetUpdateSchema(), request.get_json(silent=True))
    budget = BudgetService().update_budget(actor, budget_id, payload)
    return jsonify({"budget": budget_response_schema.dump(budget)}), 200


def deactivate_budget(budget_id: str) -> tuple[object, int]:
    actor = get_authenticated_user()
    budget = BudgetService().deactivate_budget(actor, budget_id)
    return jsonify({"budget": budget_response_schema.dump(budget)}), 200
