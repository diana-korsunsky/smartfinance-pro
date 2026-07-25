from __future__ import annotations

from collections import defaultdict
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import date, datetime, time, timezone
from decimal import Decimal, ROUND_HALF_UP
from calendar import monthrange

from app.middleware.error_handler import ValidationAppError
from app.models import Budget, FinancialGoal, Transaction, User
from app.repositories import ReportRepository

MONEY_PLACES = Decimal("0.01")
PERCENT_PLACES = Decimal("0.01")


@dataclass(frozen=True)
class ReportPeriod:
    """Inclusive date period used by financial reports."""

    start_date: date
    end_date: date

    @property
    def start_at(self) -> datetime:
        return datetime.combine(self.start_date, time.min, tzinfo=timezone.utc)

    @property
    def end_at(self) -> datetime:
        return datetime.combine(self.end_date, time.max, tzinfo=timezone.utc)


class ReportService:
    """Financial analytics and report generation service."""

    def __init__(self, report_repository: ReportRepository | None = None) -> None:
        self.report_repository = report_repository or ReportRepository()

    def get_financial_summary(
        self,
        actor: User,
        start_date: date | None = None,
        end_date: date | None = None,
    ) -> dict[str, object]:
        period = self._resolve_period(start_date, end_date)
        transactions = self.report_repository.list_transactions_for_period(actor.id, period.start_at, period.end_at)
        accounts = self.report_repository.list_accounts_for_user(actor.id)
        budgets = self.report_repository.list_budgets_for_period(actor.id, period.start_date, period.end_date)
        goals = self.report_repository.list_goals_for_user(actor.id)
        totals = self._transaction_totals(transactions)

        return {
            "period": self._period_payload(period),
            "totals": totals,
            "account_balance": self._money(sum((account.current_balance for account in accounts), Decimal("0.00"))),
            "active_budget_count": len(budgets),
            "active_goal_count": len([goal for goal in goals if goal.status == "active"]),
            "generated_at": datetime.now(timezone.utc),
        }

    def get_monthly_report(self, actor: User, year: int, month: int) -> dict[str, object]:
        period = self._month_period(year, month)
        transactions = self.report_repository.list_transactions_for_period(actor.id, period.start_at, period.end_at)
        budgets = self.report_repository.list_budgets_for_period(actor.id, period.start_date, period.end_date)
        return {
            "period": self._period_payload(period),
            "totals": self._transaction_totals(transactions),
            "category_breakdown": self._category_breakdown(transactions),
            "daily_cash_flow": self._daily_cash_flow(transactions, period),
            "budget_performance": self._budget_performance(budgets, transactions),
            "top_expenses": self._top_expenses(transactions, limit=5),
            "generated_at": datetime.now(timezone.utc),
        }

    def get_category_report(
        self,
        actor: User,
        start_date: date | None = None,
        end_date: date | None = None,
        transaction_type: str | None = None,
    ) -> dict[str, object]:
        period = self._resolve_period(start_date, end_date)
        transactions = self.report_repository.list_transactions_for_period(actor.id, period.start_at, period.end_at)
        if transaction_type:
            transactions = [
                transaction
                for transaction in transactions
                if transaction.transaction_type == transaction_type
            ]
        return {
            "period": self._period_payload(period),
            "transaction_type": transaction_type,
            "categories": self._category_breakdown(transactions),
            "generated_at": datetime.now(timezone.utc),
        }

    def get_cash_flow_report(
        self,
        actor: User,
        start_date: date | None = None,
        end_date: date | None = None,
    ) -> dict[str, object]:
        period = self._resolve_period(start_date, end_date)
        transactions = self.report_repository.list_transactions_for_period(actor.id, period.start_at, period.end_at)
        return {
            "period": self._period_payload(period),
            "totals": self._transaction_totals(transactions),
            "daily_cash_flow": self._daily_cash_flow(transactions, period),
            "generated_at": datetime.now(timezone.utc),
        }

    def get_budget_performance_report(self, actor: User, year: int, month: int) -> dict[str, object]:
        period = self._month_period(year, month)
        transactions = self.report_repository.list_transactions_for_period(actor.id, period.start_at, period.end_at)
        budgets = self.report_repository.list_budgets_for_period(actor.id, period.start_date, period.end_date)
        performance = self._budget_performance(budgets, transactions)
        return {
            "period": self._period_payload(period),
            "budgets": performance,
            "summary": self._budget_summary(performance),
            "generated_at": datetime.now(timezone.utc),
        }

    def get_goal_progress_report(self, actor: User) -> dict[str, object]:
        goals = self.report_repository.list_goals_for_user(actor.id)
        goal_items = [self._goal_progress(goal) for goal in goals]
        return {
            "goals": goal_items,
            "summary": {
                "total_goals": len(goal_items),
                "active_goals": len([goal for goal in goal_items if goal["status"] == "active"]),
                "completed_goals": len([goal for goal in goal_items if goal["status"] == "completed"]),
                "total_target_amount": self._money(sum((goal["target_amount"] for goal in goal_items), Decimal("0"))),
                "total_current_amount": self._money(sum((goal["current_amount"] for goal in goal_items), Decimal("0"))),
            },
            "generated_at": datetime.now(timezone.utc),
        }

    def get_spending_trends(self, actor: User, months: int, end_year: int, end_month: int) -> dict[str, object]:
        if months < 1 or months > 24:
            raise ValidationAppError("months must be between 1 and 24.")
        periods = self._rolling_month_periods(months, end_year, end_month)
        first_period = periods[0]
        last_period = periods[-1]
        transactions = self.report_repository.list_transactions_for_period(
            actor.id,
            first_period.start_at,
            last_period.end_at,
        )
        monthly_items = [self._monthly_trend_item(period, transactions) for period in periods]
        expenses = [item["expense"] for item in monthly_items]
        return {
            "period": self._period_payload(ReportPeriod(first_period.start_date, last_period.end_date)),
            "months": monthly_items,
            "summary": {
                "average_monthly_expense": self._money(self._average(expenses)),
                "highest_expense_month": self._highest_expense_month(monthly_items),
                "expense_change_percentage": self._expense_change_percentage(monthly_items),
            },
            "generated_at": datetime.now(timezone.utc),
        }

    def _transaction_totals(self, transactions: Sequence[Transaction]) -> dict[str, object]:
        income = self._sum_by_type(transactions, "income")
        expense = self._sum_by_type(transactions, "expense")
        net_cash_flow = income - expense
        transaction_count = len(transactions)
        average_transaction = self._average([transaction.amount for transaction in transactions])
        savings_rate = self._percentage(net_cash_flow, income) if income > 0 else Decimal("0.00")
        return {
            "income": self._money(income),
            "expense": self._money(expense),
            "net_cash_flow": self._money(net_cash_flow),
            "savings_rate_percentage": self._percent(savings_rate),
            "average_transaction": self._money(average_transaction),
            "transaction_count": transaction_count,
        }

    def _category_breakdown(self, transactions: Sequence[Transaction]) -> list[dict[str, object]]:
        grouped: dict[tuple[str | None, str, str], dict[str, object]] = {}
        for transaction in transactions:
            category_key = (
                transaction.category_id,
                transaction.category.name if transaction.category else "Uncategorized",
                transaction.transaction_type,
            )
            item = grouped.setdefault(
                category_key,
                {
                    "category_id": transaction.category_id,
                    "category_name": transaction.category.name if transaction.category else "Uncategorized",
                    "category_type": transaction.transaction_type,
                    "transaction_count": 0,
                    "total_amount": Decimal("0.00"),
                    "percentage": Decimal("0.00"),
                },
            )
            item["transaction_count"] += 1
            item["total_amount"] += transaction.amount

        totals_by_type: dict[str, Decimal] = defaultdict(lambda: Decimal("0.00"))
        for item in grouped.values():
            totals_by_type[str(item["category_type"])] += item["total_amount"]

        breakdown = []
        for item in grouped.values():
            type_total = totals_by_type[str(item["category_type"])]
            breakdown.append(
                {
                    **item,
                    "total_amount": self._money(item["total_amount"]),
                    "percentage": self._percent(self._percentage(item["total_amount"], type_total)),
                }
            )
        return sorted(breakdown, key=lambda item: (str(item["category_type"]), -item["total_amount"]))

    def _daily_cash_flow(self, transactions: Sequence[Transaction], period: ReportPeriod) -> list[dict[str, object]]:
        grouped: dict[date, dict[str, Decimal]] = defaultdict(
            lambda: {"income": Decimal("0.00"), "expense": Decimal("0.00")}
        )
        for transaction in transactions:
            transaction_day = transaction.occurred_at.date()
            if transaction.transaction_type in {"income", "expense"}:
                grouped[transaction_day][transaction.transaction_type] += transaction.amount

        days = []
        current_day = period.start_date
        while current_day <= period.end_date:
            income = grouped[current_day]["income"]
            expense = grouped[current_day]["expense"]
            days.append(
                {
                    "date": current_day,
                    "income": self._money(income),
                    "expense": self._money(expense),
                    "net_cash_flow": self._money(income - expense),
                }
            )
            current_day = date.fromordinal(current_day.toordinal() + 1)
        return days

    def _budget_performance(
        self,
        budgets: Sequence[Budget],
        transactions: Sequence[Transaction],
    ) -> list[dict[str, object]]:
        expense_transactions = [
            transaction
            for transaction in transactions
            if transaction.transaction_type == "expense"
        ]
        performance = []
        for budget in budgets:
            if budget.category_id:
                spent = sum(
                    (
                        transaction.amount
                        for transaction in expense_transactions
                        if transaction.category_id == budget.category_id
                    ),
                    Decimal("0.00"),
                )
            else:
                spent = sum((transaction.amount for transaction in expense_transactions), Decimal("0.00"))
            remaining = budget.amount - spent
            utilization = self._percentage(spent, budget.amount)
            performance.append(
                {
                    "budget_id": budget.id,
                    "budget_name": budget.name,
                    "category_id": budget.category_id,
                    "category_name": budget.category.name if budget.category else None,
                    "amount": self._money(budget.amount),
                    "spent": self._money(spent),
                    "remaining": self._money(remaining),
                    "utilization_percentage": self._percent(utilization),
                    "status": self._budget_status(utilization),
                }
            )
        return sorted(performance, key=lambda item: (-item["utilization_percentage"], str(item["budget_name"])))

    def _top_expenses(self, transactions: Sequence[Transaction], limit: int) -> list[dict[str, object]]:
        expense_transactions = [
            transaction
            for transaction in transactions
            if transaction.transaction_type == "expense"
        ]
        sorted_expenses = sorted(expense_transactions, key=lambda transaction: transaction.amount, reverse=True)
        return [
            {
                "transaction_id": transaction.id,
                "date": transaction.occurred_at.date(),
                "description": transaction.description,
                "merchant": transaction.merchant,
                "category_name": transaction.category.name if transaction.category else None,
                "amount": self._money(transaction.amount),
            }
            for transaction in sorted_expenses[:limit]
        ]

    def _budget_summary(self, performance: Sequence[dict[str, object]]) -> dict[str, object]:
        total_budgeted = sum((item["amount"] for item in performance), Decimal("0.00"))
        total_spent = sum((item["spent"] for item in performance), Decimal("0.00"))
        return {
            "total_budgeted": self._money(total_budgeted),
            "total_spent": self._money(total_spent),
            "remaining": self._money(total_budgeted - total_spent),
            "over_budget_count": len([item for item in performance if item["status"] == "over_budget"]),
            "near_limit_count": len([item for item in performance if item["status"] == "near_limit"]),
        }

    def _goal_progress(self, goal: FinancialGoal) -> dict[str, object]:
        remaining = goal.target_amount - goal.current_amount
        return {
            "goal_id": goal.id,
            "name": goal.name,
            "target_amount": self._money(goal.target_amount),
            "current_amount": self._money(goal.current_amount),
            "remaining_amount": self._money(max(remaining, Decimal("0.00"))),
            "progress_percentage": self._percent(self._percentage(goal.current_amount, goal.target_amount)),
            "priority": goal.priority,
            "status": goal.status,
            "target_date": goal.target_date,
        }

    def _monthly_trend_item(
        self,
        period: ReportPeriod,
        transactions: Sequence[Transaction],
    ) -> dict[str, object]:
        period_transactions = [
            transaction
            for transaction in transactions
            if period.start_date <= transaction.occurred_at.date() <= period.end_date
        ]
        totals = self._transaction_totals(period_transactions)
        return {
            "year": period.start_date.year,
            "month": period.start_date.month,
            "income": totals["income"],
            "expense": totals["expense"],
            "net_cash_flow": totals["net_cash_flow"],
            "transaction_count": totals["transaction_count"],
        }

    def _resolve_period(self, start_date: date | None, end_date: date | None) -> ReportPeriod:
        today = date.today()
        resolved_start = start_date or today.replace(day=1)
        resolved_end = end_date or today
        if resolved_end < resolved_start:
            raise ValidationAppError("end_date must be on or after start_date.")
        if (resolved_end - resolved_start).days > 366:
            raise ValidationAppError("Report date range cannot be longer than 366 days.")
        return ReportPeriod(resolved_start, resolved_end)

    def _month_period(self, year: int, month: int) -> ReportPeriod:
        if month < 1 or month > 12:
            raise ValidationAppError("month must be between 1 and 12.")
        last_day = monthrange(year, month)[1]
        return ReportPeriod(date(year, month, 1), date(year, month, last_day))

    def _rolling_month_periods(self, months: int, end_year: int, end_month: int) -> list[ReportPeriod]:
        periods = []
        year = end_year
        month = end_month
        for _ in range(months):
            periods.append(self._month_period(year, month))
            month -= 1
            if month == 0:
                month = 12
                year -= 1
        return list(reversed(periods))

    @staticmethod
    def _period_payload(period: ReportPeriod) -> dict[str, date]:
        return {"start_date": period.start_date, "end_date": period.end_date}

    @staticmethod
    def _sum_by_type(transactions: Sequence[Transaction], transaction_type: str) -> Decimal:
        return sum(
            (transaction.amount for transaction in transactions if transaction.transaction_type == transaction_type),
            Decimal("0.00"),
        )

    @staticmethod
    def _average(values: Sequence[Decimal]) -> Decimal:
        if not values:
            return Decimal("0.00")
        return sum(values, Decimal("0.00")) / Decimal(len(values))

    @staticmethod
    def _percentage(numerator: Decimal, denominator: Decimal) -> Decimal:
        if denominator == 0:
            return Decimal("0.00")
        return (numerator / denominator) * Decimal("100")

    @staticmethod
    def _budget_status(utilization_percentage: Decimal) -> str:
        if utilization_percentage > 100:
            return "over_budget"
        if utilization_percentage >= 85:
            return "near_limit"
        return "on_track"

    @staticmethod
    def _expense_change_percentage(monthly_items: Sequence[dict[str, object]]) -> Decimal:
        if len(monthly_items) < 2:
            return Decimal("0.00")
        previous = monthly_items[-2]["expense"]
        current = monthly_items[-1]["expense"]
        if previous == 0:
            return Decimal("0.00")
        return ReportService._percent(((current - previous) / previous) * Decimal("100"))

    @staticmethod
    def _highest_expense_month(monthly_items: Sequence[dict[str, object]]) -> dict[str, object] | None:
        if not monthly_items:
            return None
        highest = max(monthly_items, key=lambda item: item["expense"])
        return {"year": highest["year"], "month": highest["month"], "expense": highest["expense"]}

    @staticmethod
    def _money(value: Decimal) -> Decimal:
        return Decimal(value).quantize(MONEY_PLACES, rounding=ROUND_HALF_UP)

    @staticmethod
    def _percent(value: Decimal) -> Decimal:
        return Decimal(value).quantize(PERCENT_PLACES, rounding=ROUND_HALF_UP)
