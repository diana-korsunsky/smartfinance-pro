from __future__ import annotations

from flask import Blueprint

from app.controllers import budget_controller
from app.middleware.auth import active_user_required

budgets_blueprint = Blueprint("budgets", __name__)

budgets_blueprint.get("")(active_user_required()(budget_controller.list_budgets))
budgets_blueprint.post("")(active_user_required()(budget_controller.create_budget))
budgets_blueprint.get("/<budget_id>")(active_user_required()(budget_controller.get_budget))
budgets_blueprint.patch("/<budget_id>")(active_user_required()(budget_controller.update_budget))
budgets_blueprint.delete("/<budget_id>")(active_user_required()(budget_controller.deactivate_budget))
