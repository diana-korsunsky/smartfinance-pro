from __future__ import annotations

from datetime import date

from marshmallow import fields, validate, validates_schema, ValidationError

from app.schemas.base import BaseSchema
from app.schemas.finance_schema import TRANSACTION_TYPES


class DateRangeQuerySchema(BaseSchema):
    start_date = fields.Date(load_default=None, allow_none=True)
    end_date = fields.Date(load_default=None, allow_none=True)

    @validates_schema
    def validate_range(self, data: dict[str, object], **_: object) -> None:
        start_date = data.get("start_date")
        end_date = data.get("end_date")
        if start_date and end_date and end_date < start_date:
            raise ValidationError("end_date must be on or after start_date.", field_name="end_date")


class CategoryReportQuerySchema(DateRangeQuerySchema):
    type = fields.String(load_default=None, allow_none=True, validate=validate.OneOf(TRANSACTION_TYPES))


class MonthlyReportQuerySchema(BaseSchema):
    year = fields.Integer(required=True, validate=validate.Range(min=2000, max=2100))
    month = fields.Integer(required=True, validate=validate.Range(min=1, max=12))


class TrendsReportQuerySchema(BaseSchema):
    months = fields.Integer(load_default=6, validate=validate.Range(min=1, max=24))
    end_year = fields.Integer(load_default=lambda: date.today().year, validate=validate.Range(min=2000, max=2100))
    end_month = fields.Integer(load_default=lambda: date.today().month, validate=validate.Range(min=1, max=12))


class ReportPeriodSchema(BaseSchema):
    start_date = fields.Date(required=True)
    end_date = fields.Date(required=True)


class TotalsSchema(BaseSchema):
    income = fields.Decimal(as_string=True, places=2)
    expense = fields.Decimal(as_string=True, places=2)
    net_cash_flow = fields.Decimal(as_string=True, places=2)
    savings_rate_percentage = fields.Decimal(as_string=True, places=2)
    average_transaction = fields.Decimal(as_string=True, places=2)
    transaction_count = fields.Integer(required=True)


class CategoryBreakdownSchema(BaseSchema):
    category_id = fields.String(allow_none=True)
    category_name = fields.String(required=True)
    category_type = fields.String(required=True)
    transaction_count = fields.Integer(required=True)
    total_amount = fields.Decimal(as_string=True, places=2)
    percentage = fields.Decimal(as_string=True, places=2)


class DailyCashFlowSchema(BaseSchema):
    date = fields.Date(required=True)
    income = fields.Decimal(as_string=True, places=2)
    expense = fields.Decimal(as_string=True, places=2)
    net_cash_flow = fields.Decimal(as_string=True, places=2)


class BudgetPerformanceSchema(BaseSchema):
    budget_id = fields.String(required=True)
    budget_name = fields.String(required=True)
    category_id = fields.String(allow_none=True)
    category_name = fields.String(allow_none=True)
    amount = fields.Decimal(as_string=True, places=2)
    spent = fields.Decimal(as_string=True, places=2)
    remaining = fields.Decimal(as_string=True, places=2)
    utilization_percentage = fields.Decimal(as_string=True, places=2)
    status = fields.String(required=True)


class TopExpenseSchema(BaseSchema):
    transaction_id = fields.String(required=True)
    date = fields.Date(required=True)
    description = fields.String(required=True)
    merchant = fields.String(allow_none=True)
    category_name = fields.String(allow_none=True)
    amount = fields.Decimal(as_string=True, places=2)


class MonthlyReportResponseSchema(BaseSchema):
    period = fields.Nested(ReportPeriodSchema, required=True)
    totals = fields.Nested(TotalsSchema, required=True)
    category_breakdown = fields.List(fields.Nested(CategoryBreakdownSchema))
    daily_cash_flow = fields.List(fields.Nested(DailyCashFlowSchema))
    budget_performance = fields.List(fields.Nested(BudgetPerformanceSchema))
    top_expenses = fields.List(fields.Nested(TopExpenseSchema))
    generated_at = fields.DateTime(format="iso")


class CategoryReportResponseSchema(BaseSchema):
    period = fields.Nested(ReportPeriodSchema, required=True)
    transaction_type = fields.String(allow_none=True)
    categories = fields.List(fields.Nested(CategoryBreakdownSchema))
    generated_at = fields.DateTime(format="iso")


class CashFlowReportResponseSchema(BaseSchema):
    period = fields.Nested(ReportPeriodSchema, required=True)
    totals = fields.Nested(TotalsSchema, required=True)
    daily_cash_flow = fields.List(fields.Nested(DailyCashFlowSchema))
    generated_at = fields.DateTime(format="iso")


class BudgetSummarySchema(BaseSchema):
    total_budgeted = fields.Decimal(as_string=True, places=2)
    total_spent = fields.Decimal(as_string=True, places=2)
    remaining = fields.Decimal(as_string=True, places=2)
    over_budget_count = fields.Integer(required=True)
    near_limit_count = fields.Integer(required=True)


class BudgetReportResponseSchema(BaseSchema):
    period = fields.Nested(ReportPeriodSchema, required=True)
    budgets = fields.List(fields.Nested(BudgetPerformanceSchema))
    summary = fields.Nested(BudgetSummarySchema, required=True)
    generated_at = fields.DateTime(format="iso")


class GoalProgressSchema(BaseSchema):
    goal_id = fields.String(required=True)
    name = fields.String(required=True)
    target_amount = fields.Decimal(as_string=True, places=2)
    current_amount = fields.Decimal(as_string=True, places=2)
    remaining_amount = fields.Decimal(as_string=True, places=2)
    progress_percentage = fields.Decimal(as_string=True, places=2)
    priority = fields.String(required=True)
    status = fields.String(required=True)
    target_date = fields.Date(allow_none=True)


class GoalSummarySchema(BaseSchema):
    total_goals = fields.Integer(required=True)
    active_goals = fields.Integer(required=True)
    completed_goals = fields.Integer(required=True)
    total_target_amount = fields.Decimal(as_string=True, places=2)
    total_current_amount = fields.Decimal(as_string=True, places=2)


class GoalProgressReportResponseSchema(BaseSchema):
    goals = fields.List(fields.Nested(GoalProgressSchema))
    summary = fields.Nested(GoalSummarySchema, required=True)
    generated_at = fields.DateTime(format="iso")


class MonthlyTrendSchema(BaseSchema):
    year = fields.Integer(required=True)
    month = fields.Integer(required=True)
    income = fields.Decimal(as_string=True, places=2)
    expense = fields.Decimal(as_string=True, places=2)
    net_cash_flow = fields.Decimal(as_string=True, places=2)
    transaction_count = fields.Integer(required=True)


class HighestExpenseMonthSchema(BaseSchema):
    year = fields.Integer(required=True)
    month = fields.Integer(required=True)
    expense = fields.Decimal(as_string=True, places=2)


class TrendSummarySchema(BaseSchema):
    average_monthly_expense = fields.Decimal(as_string=True, places=2)
    highest_expense_month = fields.Nested(HighestExpenseMonthSchema, allow_none=True)
    expense_change_percentage = fields.Decimal(as_string=True, places=2)


class SpendingTrendReportResponseSchema(BaseSchema):
    period = fields.Nested(ReportPeriodSchema, required=True)
    months = fields.List(fields.Nested(MonthlyTrendSchema))
    summary = fields.Nested(TrendSummarySchema, required=True)
    generated_at = fields.DateTime(format="iso")


class FinancialSummaryResponseSchema(BaseSchema):
    period = fields.Nested(ReportPeriodSchema, required=True)
    totals = fields.Nested(TotalsSchema, required=True)
    account_balance = fields.Decimal(as_string=True, places=2)
    active_budget_count = fields.Integer(required=True)
    active_goal_count = fields.Integer(required=True)
    generated_at = fields.DateTime(format="iso")
