from __future__ import annotations

from flask import jsonify, request

from app.middleware.auth import get_authenticated_user
from app.schemas import (
    BudgetReportResponseSchema,
    CashFlowReportResponseSchema,
    CategoryReportQuerySchema,
    CategoryReportResponseSchema,
    DateRangeQuerySchema,
    FinancialSummaryResponseSchema,
    GoalProgressReportResponseSchema,
    MonthlyReportQuerySchema,
    MonthlyReportResponseSchema,
    SpendingTrendReportResponseSchema,
    TrendsReportQuerySchema,
    load_validated,
)
from app.services import ReportService

monthly_report_schema = MonthlyReportResponseSchema()
category_report_schema = CategoryReportResponseSchema()
cash_flow_report_schema = CashFlowReportResponseSchema()
budget_report_schema = BudgetReportResponseSchema()
goal_progress_report_schema = GoalProgressReportResponseSchema()
spending_trend_report_schema = SpendingTrendReportResponseSchema()
financial_summary_schema = FinancialSummaryResponseSchema()


def get_summary() -> tuple[object, int]:
    actor = get_authenticated_user()
    payload = load_validated(DateRangeQuerySchema(), request.args.to_dict())
    report = ReportService().get_financial_summary(
        actor,
        start_date=payload.get("start_date"),
        end_date=payload.get("end_date"),
    )
    return jsonify({"report": financial_summary_schema.dump(report)}), 200


def get_monthly_report() -> tuple[object, int]:
    actor = get_authenticated_user()
    payload = load_validated(MonthlyReportQuerySchema(), request.args.to_dict())
    report = ReportService().get_monthly_report(actor, year=payload["year"], month=payload["month"])
    return jsonify({"report": monthly_report_schema.dump(report)}), 200


def get_category_report() -> tuple[object, int]:
    actor = get_authenticated_user()
    payload = load_validated(CategoryReportQuerySchema(), request.args.to_dict())
    report = ReportService().get_category_report(
        actor,
        start_date=payload.get("start_date"),
        end_date=payload.get("end_date"),
        transaction_type=payload.get("type"),
    )
    return jsonify({"report": category_report_schema.dump(report)}), 200


def get_cash_flow_report() -> tuple[object, int]:
    actor = get_authenticated_user()
    payload = load_validated(DateRangeQuerySchema(), request.args.to_dict())
    report = ReportService().get_cash_flow_report(
        actor,
        start_date=payload.get("start_date"),
        end_date=payload.get("end_date"),
    )
    return jsonify({"report": cash_flow_report_schema.dump(report)}), 200


def get_budget_performance_report() -> tuple[object, int]:
    actor = get_authenticated_user()
    payload = load_validated(MonthlyReportQuerySchema(), request.args.to_dict())
    report = ReportService().get_budget_performance_report(actor, year=payload["year"], month=payload["month"])
    return jsonify({"report": budget_report_schema.dump(report)}), 200


def get_goal_progress_report() -> tuple[object, int]:
    actor = get_authenticated_user()
    report = ReportService().get_goal_progress_report(actor)
    return jsonify({"report": goal_progress_report_schema.dump(report)}), 200


def get_spending_trends_report() -> tuple[object, int]:
    actor = get_authenticated_user()
    payload = load_validated(TrendsReportQuerySchema(), request.args.to_dict())
    report = ReportService().get_spending_trends(
        actor,
        months=payload["months"],
        end_year=payload["end_year"],
        end_month=payload["end_month"],
    )
    return jsonify({"report": spending_trend_report_schema.dump(report)}), 200
