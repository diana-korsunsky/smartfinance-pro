from __future__ import annotations

from flask import Blueprint

from app.controllers import goal_controller
from app.middleware.auth import active_user_required

goals_blueprint = Blueprint("goals", __name__)

goals_blueprint.get("")(active_user_required()(goal_controller.list_goals))
goals_blueprint.post("")(active_user_required()(goal_controller.create_goal))
goals_blueprint.get("/<goal_id>")(active_user_required()(goal_controller.get_goal))
goals_blueprint.patch("/<goal_id>")(active_user_required()(goal_controller.update_goal))
goals_blueprint.delete("/<goal_id>")(active_user_required()(goal_controller.cancel_goal))
