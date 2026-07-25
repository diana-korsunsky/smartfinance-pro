from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal

from app.models import User
from app.repositories import ReportRepository
from app.schemas import TransactionResponseSchema
from app.services import GoalService, ReportService, TransactionService
from app.tools.serialization import to_json_ready
from app.tools.tool_spec import ToolSpec


class FinanceToolRegistry:
    """Creates user-scoped finance tools for the autonomous agent."""

    def __init__(
        self,
        actor: User,
        transaction_service: TransactionService | None = None,
        goal_service: GoalService | None = None,
        report_service: ReportService | None = None,
        report_repository: ReportRepository | None = None,
    ) -> None:
        self.actor = actor
        self.transaction_service = transaction_service or TransactionService()
        self.goal_service = goal_service or GoalService()
        self.report_service = report_service or ReportService()
        self.report_repository = report_repository or ReportRepository()
        self.transaction_schema = TransactionResponseSchema()
        self.transactions_schema = TransactionResponseSchema(many=True)

    def tools(self) -> list[ToolSpec]:
        """Return all finance tools available to the model."""
        return [
            self._create_transaction_tool(),
            self._update_transaction_tool(),
            self._delete_transaction_tool(),
            self._search_transactions_tool(),
            self._calculate_balance_tool(),
            self._analyze_budget_tool(),
            self._generate_monthly_report_tool(),
            self._create_goal_tool(),
            self._compare_monthly_spending_tool(),
            self._category_statistics_tool(),
            self._forecast_monthly_expenses_tool(),
            self._detect_overspending_tool(),
        ]

    def get_tool(self, name: str) -> ToolSpec | None:
        return next((tool for tool in self.tools() if tool.name == name), None)

    def execute(self, name: str, arguments: dict[str, object]) -> dict[str, object]:
        tool = self.get_tool(name)
        if tool is None:
            return {"error": f"Unknown tool: {name}"}
        try:
            return {"ok": True, "data": to_json_ready(tool.execute(arguments))}
        except Exception as exc:
            return {"ok": False, "error": str(exc)}

    def _create_transaction_tool(self) -> ToolSpec:
        return ToolSpec(
            name="create_transaction",
            description="Create a new income, expense, or transfer transaction for the authenticated user.",
            parameters_json_schema={
                "type": "object",
                "properties": {
                    "account_id": {"type": "string"},
                    "transaction_type": {"type": "string", "enum": ["income", "expense", "transfer"]},
                    "amount": {"type": "number"},
                    "description": {"type": "string"},
                    "category_id": {"type": "string"},
                    "currency": {"type": "string"},
                    "occurred_at": {"type": "string"},
                    "merchant": {"type": "string"},
                    "notes": {"type": "string"},
                },
                "required": ["account_id", "transaction_type", "amount", "description"],
            },
            handler=self.create_transaction,
        )

    def _update_transaction_tool(self) -> ToolSpec:
        return ToolSpec(
            name="update_transaction",
            description="Update fields on an existing user-owned transaction.",
            parameters_json_schema={
                "type": "object",
                "properties": {
                    "transaction_id": {"type": "string"},
                    "account_id": {"type": "string"},
                    "category_id": {"type": "string"},
                    "transaction_type": {"type": "string", "enum": ["income", "expense", "transfer"]},
                    "amount": {"type": "number"},
                    "currency": {"type": "string"},
                    "occurred_at": {"type": "string"},
                    "description": {"type": "string"},
                    "merchant": {"type": "string", "nullable": True},
                    "notes": {"type": "string", "nullable": True},
                },
                "required": ["transaction_id"],
            },
            handler=self.update_transaction,
        )

    def _delete_transaction_tool(self) -> ToolSpec:
        return ToolSpec(
            name="delete_transaction",
            description="Delete a user-owned transaction and reverse its account balance impact.",
            parameters_json_schema={
                "type": "object",
                "properties": {"transaction_id": {"type": "string"}},
                "required": ["transaction_id"],
            },
            handler=self.delete_transaction,
        )

    def _search_transactions_tool(self) -> ToolSpec:
        return ToolSpec(
            name="search_transactions",
            description="Search user transactions using dates, type, category, account, or text.",
            parameters_json_schema={
                "type": "object",
                "properties": {
                    "start_date": {"type": "string"},
                    "end_date": {"type": "string"},
                    "transaction_type": {"type": "string", "enum": ["income", "expense", "transfer"]},
                    "category_id": {"type": "string"},
                    "account_id": {"type": "string"},
                    "search": {"type": "string"},
                    "limit": {"type": "integer"},
                },
            },
            handler=self.search_transactions,
        )

    def _calculate_balance_tool(self) -> ToolSpec:
        return ToolSpec(
            name="calculate_balance",
            description="Calculate active account balances and total net worth for the authenticated user.",
            parameters_json_schema={"type": "object", "properties": {}},
            handler=self.calculate_balance,
        )

    def _analyze_budget_tool(self) -> ToolSpec:
        return ToolSpec(
            name="analyze_budget",
            description="Analyze active budget utilization for a selected month.",
            parameters_json_schema={
                "type": "object",
                "properties": {"year": {"type": "integer"}, "month": {"type": "integer"}},
                "required": ["year", "month"],
            },
            handler=self.analyze_budget,
        )

    def _generate_monthly_report_tool(self) -> ToolSpec:
        return ToolSpec(
            name="generate_monthly_report",
            description="Generate a complete monthly finance report with totals, categories, budgets, and expenses.",
            parameters_json_schema={
                "type": "object",
                "properties": {"year": {"type": "integer"}, "month": {"type": "integer"}},
                "required": ["year", "month"],
            },
            handler=self.generate_monthly_report,
        )

    def _create_goal_tool(self) -> ToolSpec:
        return ToolSpec(
            name="create_goal",
            description="Create a new financial goal for savings or debt planning.",
            parameters_json_schema={
                "type": "object",
                "properties": {
                    "name": {"type": "string"},
                    "target_amount": {"type": "number"},
                    "current_amount": {"type": "number"},
                    "currency": {"type": "string"},
                    "target_date": {"type": "string"},
                    "priority": {"type": "string", "enum": ["low", "medium", "high"]},
                    "description": {"type": "string"},
                },
                "required": ["name", "target_amount"],
            },
            handler=self.create_goal,
        )

    def _compare_monthly_spending_tool(self) -> ToolSpec:
        return ToolSpec(
            name="compare_monthly_spending",
            description="Compare spending totals between two months.",
            parameters_json_schema={
                "type": "object",
                "properties": {
                    "current_year": {"type": "integer"},
                    "current_month": {"type": "integer"},
                    "previous_year": {"type": "integer"},
                    "previous_month": {"type": "integer"},
                },
                "required": ["current_year", "current_month", "previous_year", "previous_month"],
            },
            handler=self.compare_monthly_spending,
        )

    def _category_statistics_tool(self) -> ToolSpec:
        return ToolSpec(
            name="category_statistics",
            description="Calculate category-level totals and percentages for a date range.",
            parameters_json_schema={
                "type": "object",
                "properties": {
                    "start_date": {"type": "string"},
                    "end_date": {"type": "string"},
                    "transaction_type": {"type": "string", "enum": ["income", "expense", "transfer"]},
                },
            },
            handler=self.category_statistics,
        )

    def _forecast_monthly_expenses_tool(self) -> ToolSpec:
        return ToolSpec(
            name="forecast_monthly_expenses",
            description="Forecast next-month expenses from recent monthly spending trends.",
            parameters_json_schema={
                "type": "object",
                "properties": {
                    "months": {"type": "integer"},
                    "end_year": {"type": "integer"},
                    "end_month": {"type": "integer"},
                },
            },
            handler=self.forecast_monthly_expenses,
        )

    def _detect_overspending_tool(self) -> ToolSpec:
        return ToolSpec(
            name="detect_overspending",
            description="Detect budgets that are near the limit or already over budget for a selected month.",
            parameters_json_schema={
                "type": "object",
                "properties": {"year": {"type": "integer"}, "month": {"type": "integer"}},
                "required": ["year", "month"],
            },
            handler=self.detect_overspending,
        )

    def create_transaction(
        self,
        account_id: str,
        transaction_type: str,
        amount: float,
        description: str,
        category_id: str | None = None,
        currency: str = "USD",
        occurred_at: str | None = None,
        merchant: str | None = None,
        notes: str | None = None,
    ) -> dict[str, object]:
        data = {
            "account_id": account_id,
            "category_id": category_id,
            "transaction_type": transaction_type,
            "amount": Decimal(str(amount)),
            "currency": currency,
            "occurred_at": self._parse_datetime(occurred_at) if occurred_at else datetime.now(),
            "description": description,
            "merchant": merchant,
            "notes": notes,
        }
        transaction = self.transaction_service.create_transaction(self.actor, data)
        return {"transaction": self.transaction_schema.dump(transaction)}

    def update_transaction(self, transaction_id: str, **changes: object) -> dict[str, object]:
        data = self._normalize_transaction_changes(changes)
        transaction = self.transaction_service.update_transaction(self.actor, transaction_id, data)
        return {"transaction": self.transaction_schema.dump(transaction)}

    def delete_transaction(self, transaction_id: str) -> dict[str, object]:
        self.transaction_service.delete_transaction(self.actor, transaction_id)
        return {"deleted": True, "transaction_id": transaction_id}

    def search_transactions(
        self,
        start_date: str | None = None,
        end_date: str | None = None,
        transaction_type: str | None = None,
        category_id: str | None = None,
        account_id: str | None = None,
        search: str | None = None,
        limit: int = 20,
    ) -> dict[str, object]:
        filters = {
            "start_date": self._parse_date(start_date) if start_date else None,
            "end_date": self._parse_date(end_date) if end_date else None,
            "transaction_type": transaction_type,
            "category_id": category_id,
            "account_id": account_id,
            "search": search,
        }
        transactions, total = self.transaction_service.list_transactions(
            self.actor,
            limit=min(max(int(limit), 1), 100),
            offset=0,
            filters=filters,
        )
        return {"transactions": self.transactions_schema.dump(transactions), "total": total}

    def calculate_balance(self) -> dict[str, object]:
        accounts = self.report_repository.list_accounts_for_user(self.actor.id)
        total_balance = sum((account.current_balance for account in accounts), Decimal("0.00"))
        return {
            "total_balance": total_balance,
            "accounts": [
                {
                    "account_id": account.id,
                    "name": account.name,
                    "account_type": account.account_type,
                    "currency": account.currency,
                    "current_balance": account.current_balance,
                }
                for account in accounts
            ],
        }

    def analyze_budget(self, year: int, month: int) -> dict[str, object]:
        return self.report_service.get_budget_performance_report(self.actor, int(year), int(month))

    def generate_monthly_report(self, year: int, month: int) -> dict[str, object]:
        return self.report_service.get_monthly_report(self.actor, int(year), int(month))

    def create_goal(
        self,
        name: str,
        target_amount: float,
        current_amount: float = 0.0,
        currency: str = "USD",
        target_date: str | None = None,
        priority: str = "medium",
        description: str | None = None,
    ) -> dict[str, object]:
        goal = self.goal_service.create_goal(
            self.actor,
            {
                "name": name,
                "target_amount": Decimal(str(target_amount)),
                "current_amount": Decimal(str(current_amount)),
                "currency": currency,
                "target_date": self._parse_date(target_date) if target_date else None,
                "priority": priority,
                "description": description,
            },
        )
        return {
            "goal": {
                "goal_id": goal.id,
                "name": goal.name,
                "target_amount": goal.target_amount,
                "current_amount": goal.current_amount,
                "currency": goal.currency,
                "priority": goal.priority,
                "status": goal.status,
            }
        }

    def compare_monthly_spending(
        self,
        current_year: int,
        current_month: int,
        previous_year: int,
        previous_month: int,
    ) -> dict[str, object]:
        current = self.report_service.get_monthly_report(self.actor, int(current_year), int(current_month))
        previous = self.report_service.get_monthly_report(self.actor, int(previous_year), int(previous_month))
        current_expense = current["totals"]["expense"]
        previous_expense = previous["totals"]["expense"]
        difference = current_expense - previous_expense
        percentage = Decimal("0.00")
        if previous_expense > 0:
            percentage = (difference / previous_expense) * Decimal("100")
        return {
            "current_month": {"year": current_year, "month": current_month, "expense": current_expense},
            "previous_month": {"year": previous_year, "month": previous_month, "expense": previous_expense},
            "difference": difference,
            "change_percentage": percentage.quantize(Decimal("0.01")),
        }

    def category_statistics(
        self,
        start_date: str | None = None,
        end_date: str | None = None,
        transaction_type: str | None = "expense",
    ) -> dict[str, object]:
        return self.report_service.get_category_report(
            self.actor,
            start_date=self._parse_date(start_date) if start_date else None,
            end_date=self._parse_date(end_date) if end_date else None,
            transaction_type=transaction_type,
        )

    def forecast_monthly_expenses(
        self,
        months: int = 3,
        end_year: int | None = None,
        end_month: int | None = None,
    ) -> dict[str, object]:
        today = date.today()
        trends = self.report_service.get_spending_trends(
            self.actor,
            months=int(months),
            end_year=int(end_year or today.year),
            end_month=int(end_month or today.month),
        )
        average_expense = trends["summary"]["average_monthly_expense"]
        return {
            "forecast_monthly_expense": average_expense,
            "basis_months": trends["months"],
            "method": "recent_month_average",
        }

    def detect_overspending(self, year: int, month: int) -> dict[str, object]:
        report = self.report_service.get_budget_performance_report(self.actor, int(year), int(month))
        watched_budgets = [
            budget
            for budget in report["budgets"]
            if budget["status"] in {"near_limit", "over_budget"}
        ]
        return {
            "period": report["period"],
            "overspending_detected": len(watched_budgets) > 0,
            "budgets": watched_budgets,
            "summary": report["summary"],
        }

    @staticmethod
    def _normalize_transaction_changes(changes: dict[str, object]) -> dict[str, object]:
        normalized = {key: value for key, value in changes.items() if value is not None}
        if "amount" in normalized:
            normalized["amount"] = Decimal(str(normalized["amount"]))
        if "occurred_at" in normalized:
            normalized["occurred_at"] = FinanceToolRegistry._parse_datetime(str(normalized["occurred_at"]))
        return normalized

    @staticmethod
    def _parse_date(value: str | None) -> date:
        if value is None:
            raise ValueError("Date value is required.")
        return date.fromisoformat(value)

    @staticmethod
    def _parse_datetime(value: str) -> datetime:
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
