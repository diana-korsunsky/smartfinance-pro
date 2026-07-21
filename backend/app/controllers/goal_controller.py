from __future__ import annotations

from flask import jsonify, request

from app.controllers.request_utils import query_int
from app.middleware.auth import get_authenticated_user
from app.schemas import GoalCreateSchema, GoalResponseSchema, GoalUpdateSchema, load_validated
from app.services import GoalService

goal_response_schema = GoalResponseSchema()
goals_response_schema = GoalResponseSchema(many=True)


def create_goal() -> tuple[object, int]:
    actor = get_authenticated_user()
    payload = load_validated(GoalCreateSchema(), request.get_json(silent=True))
    goal = GoalService().create_goal(actor, payload)
    return jsonify({"goal": goal_response_schema.dump(goal)}), 201


def list_goals() -> tuple[object, int]:
    actor = get_authenticated_user()
    limit = query_int("limit", 50)
    offset = query_int("offset", 0)
    status = request.args.get("status")
    goals, total = GoalService().list_goals(actor, limit=limit, offset=offset, status=status)
    return (
        jsonify(
            {
                "goals": goals_response_schema.dump(goals),
                "pagination": {
                    "limit": min(max(limit, 1), 100),
                    "offset": max(offset, 0),
                    "total": total,
                },
            }
        ),
        200,
    )


def get_goal(goal_id: str) -> tuple[object, int]:
    actor = get_authenticated_user()
    goal = GoalService().get_goal(actor, goal_id)
    return jsonify({"goal": goal_response_schema.dump(goal)}), 200


def update_goal(goal_id: str) -> tuple[object, int]:
    actor = get_authenticated_user()
    payload = load_validated(GoalUpdateSchema(), request.get_json(silent=True))
    goal = GoalService().update_goal(actor, goal_id, payload)
    return jsonify({"goal": goal_response_schema.dump(goal)}), 200


def cancel_goal(goal_id: str) -> tuple[object, int]:
    actor = get_authenticated_user()
    goal = GoalService().cancel_goal(actor, goal_id)
    return jsonify({"goal": goal_response_schema.dump(goal)}), 200
