from __future__ import annotations

from flask import Blueprint

from app.controllers import report_controller
from app.middleware.auth import active_user_required

reports_blueprint = Blueprint("reports", __name__)

reports_blueprint.get("/summary")(active_user_required()(report_controller.get_summary))
reports_blueprint.get("/monthly")(active_user_required()(report_controller.get_monthly_report))
reports_blueprint.get("/categories")(active_user_required()(report_controller.get_category_report))
reports_blueprint.get("/cash-flow")(active_user_required()(report_controller.get_cash_flow_report))
reports_blueprint.get("/budgets")(active_user_required()(report_controller.get_budget_performance_report))
reports_blueprint.get("/goals")(active_user_required()(report_controller.get_goal_progress_report))
reports_blueprint.get("/trends")(active_user_required()(report_controller.get_spending_trends_report))
