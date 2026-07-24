from __future__ import annotations

from datetime import date, datetime, timezone
from decimal import Decimal
import unittest

from app.config import AppSettings
from app.database import db
from app.main import create_app
from app.models import Account, Budget, Category, FinancialGoal, Transaction, User
from app.security.passwords import PasswordHasher


class ReportsApiTestCase(unittest.TestCase):
    def setUp(self) -> None:
        settings = AppSettings(
            app_env="testing",
            debug=False,
            secret_key="test-secret",
            jwt_secret_key="test-jwt-secret-with-at-least-thirty-two-bytes",
            database_url="sqlite:///:memory:",
            cors_origins=["http://localhost:5173"],
            gemini_api_key=None,
            jwt_access_token_minutes=15,
            jwt_refresh_token_days=1,
        )
        self.app = create_app(settings)
        self.app.config["TESTING"] = True
        self.client = self.app.test_client()
        self.app_context = self.app.app_context()
        self.app_context.push()
        db.create_all()

        register_response = self.client.post(
            "/api/v1/auth/register",
            json={
                "email": "reports@example.com",
                "password": "StrongPass123",
                "first_name": "Report",
                "last_name": "Owner",
            },
        )
        register_payload = register_response.get_json()
        self.user_id = register_payload["user"]["id"]
        self.headers = {"Authorization": f"Bearer {register_payload['tokens']['access_token']}"}
        self._seed_financial_activity()

    def tearDown(self) -> None:
        db.session.remove()
        db.drop_all()
        self.app_context.pop()

    def test_monthly_report_calculates_totals_categories_and_budgets(self) -> None:
        response = self.client.get("/api/v1/reports/monthly?year=2026&month=7", headers=self.headers)

        self.assertEqual(response.status_code, 200)
        report = response.get_json()["report"]
        self.assertEqual(report["period"]["start_date"], "2026-07-01")
        self.assertEqual(report["period"]["end_date"], "2026-07-31")
        self.assertEqual(report["totals"]["income"], "3000.00")
        self.assertEqual(report["totals"]["expense"], "800.00")
        self.assertEqual(report["totals"]["net_cash_flow"], "2200.00")
        self.assertEqual(report["totals"]["savings_rate_percentage"], "73.33")

        restaurant = self._find_by_name(report["category_breakdown"], "Restaurants", "category_name")
        self.assertEqual(restaurant["total_amount"], "600.00")
        self.assertEqual(restaurant["percentage"], "75.00")

        budget = self._find_by_name(report["budget_performance"], "Restaurant Budget", "budget_name")
        self.assertEqual(budget["spent"], "600.00")
        self.assertEqual(budget["remaining"], "-100.00")
        self.assertEqual(budget["status"], "over_budget")
        self.assertEqual(report["top_expenses"][0]["amount"], "600.00")

        budget_report_response = self.client.get("/api/v1/reports/budgets?year=2026&month=7", headers=self.headers)
        self.assertEqual(budget_report_response.status_code, 200)
        budget_report = budget_report_response.get_json()["report"]
        self.assertEqual(budget_report["summary"]["total_budgeted"], "500.00")
        self.assertEqual(budget_report["summary"]["over_budget_count"], 1)

    def test_category_and_cash_flow_reports_use_date_filters(self) -> None:
        category_response = self.client.get(
            "/api/v1/reports/categories?start_date=2026-07-01&end_date=2026-07-31&type=expense",
            headers=self.headers,
        )
        self.assertEqual(category_response.status_code, 200)
        categories = category_response.get_json()["report"]["categories"]
        self.assertEqual(len(categories), 2)
        self.assertEqual(sum(Decimal(category["total_amount"]) for category in categories), Decimal("800.00"))

        cash_flow_response = self.client.get(
            "/api/v1/reports/cash-flow?start_date=2026-07-01&end_date=2026-07-31",
            headers=self.headers,
        )
        self.assertEqual(cash_flow_response.status_code, 200)
        report = cash_flow_response.get_json()["report"]
        self.assertEqual(report["totals"]["expense"], "800.00")
        july_fifth = self._find_by_name(report["daily_cash_flow"], "2026-07-05", "date")
        self.assertEqual(july_fifth["income"], "3000.00")
        july_tenth = self._find_by_name(report["daily_cash_flow"], "2026-07-10", "date")
        self.assertEqual(july_tenth["expense"], "600.00")

    def test_summary_trends_and_goals_reports(self) -> None:
        summary_response = self.client.get(
            "/api/v1/reports/summary?start_date=2026-07-01&end_date=2026-07-31",
            headers=self.headers,
        )
        self.assertEqual(summary_response.status_code, 200)
        summary = summary_response.get_json()["report"]
        self.assertEqual(summary["account_balance"], "3200.00")
        self.assertEqual(summary["active_budget_count"], 1)
        self.assertEqual(summary["active_goal_count"], 1)

        trends_response = self.client.get(
            "/api/v1/reports/trends?months=2&end_year=2026&end_month=7",
            headers=self.headers,
        )
        self.assertEqual(trends_response.status_code, 200)
        trends = trends_response.get_json()["report"]
        self.assertEqual(trends["months"][0]["month"], 6)
        self.assertEqual(trends["months"][0]["expense"], "100.00")
        self.assertEqual(trends["months"][1]["month"], 7)
        self.assertEqual(trends["summary"]["average_monthly_expense"], "450.00")

        goals_response = self.client.get("/api/v1/reports/goals", headers=self.headers)
        self.assertEqual(goals_response.status_code, 200)
        goals = goals_response.get_json()["report"]
        self.assertEqual(goals["summary"]["total_goals"], 1)
        self.assertEqual(goals["goals"][0]["progress_percentage"], "25.00")
        self.assertEqual(goals["goals"][0]["remaining_amount"], "3000.00")

    def test_report_endpoints_require_authentication(self) -> None:
        response = self.client.get("/api/v1/reports/monthly?year=2026&month=7")

        self.assertEqual(response.status_code, 401)
        self.assertEqual(response.get_json()["error"]["code"], "authentication_required")

    def test_invalid_report_date_range_returns_validation_error(self) -> None:
        response = self.client.get(
            "/api/v1/reports/summary?start_date=2026-08-01&end_date=2026-07-01",
            headers=self.headers,
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.get_json()["error"]["code"], "validation_error")

    def _seed_financial_activity(self) -> None:
        checking = Account(
            user_id=self.user_id,
            name="Main Checking",
            account_type="checking",
            currency="USD",
            initial_balance=Decimal("1000.00"),
            current_balance=Decimal("3200.00"),
            is_active=True,
        )
        restaurants = Category(
            user_id=self.user_id,
            name="Restaurants",
            category_type="expense",
            color="#1f7a8c",
            icon="utensils",
        )
        groceries = Category(
            user_id=self.user_id,
            name="Groceries",
            category_type="expense",
            color="#2b7a78",
            icon="cart",
        )
        salary = Category(
            user_id=self.user_id,
            name="Salary",
            category_type="income",
            color="#3a7d44",
            icon="briefcase",
        )
        db.session.add_all([checking, restaurants, groceries, salary])
        db.session.flush()

        transactions = [
            self._transaction(checking.id, salary.id, "income", "3000.00", "2026-07-05", "Monthly salary"),
            self._transaction(checking.id, restaurants.id, "expense", "600.00", "2026-07-10", "Dinner events"),
            self._transaction(checking.id, groceries.id, "expense", "200.00", "2026-07-12", "Groceries"),
            self._transaction(checking.id, groceries.id, "expense", "100.00", "2026-06-20", "June groceries"),
        ]
        budget = Budget(
            user_id=self.user_id,
            category_id=restaurants.id,
            name="Restaurant Budget",
            amount=Decimal("500.00"),
            currency="USD",
            period="monthly",
            start_date=date(2026, 7, 1),
            end_date=date(2026, 7, 31),
            is_active=True,
        )
        goal = FinancialGoal(
            user_id=self.user_id,
            name="Emergency Fund",
            target_amount=Decimal("4000.00"),
            current_amount=Decimal("1000.00"),
            currency="USD",
            target_date=date(2026, 12, 31),
            priority="high",
            status="active",
        )
        other_user = User(
            email="outside@example.com",
            password_hash=PasswordHasher.hash_password("StrongPass123"),
            first_name="Outside",
            last_name="User",
            role="user",
            is_active=True,
        )
        db.session.add(other_user)
        db.session.flush()
        outside_account = Account(
            user_id=other_user.id,
            name="Outside Checking",
            account_type="checking",
            currency="USD",
            initial_balance=Decimal("0.00"),
            current_balance=Decimal("9999.00"),
            is_active=True,
        )
        db.session.add(outside_account)
        db.session.flush()
        transactions.append(
            Transaction(
                user_id=other_user.id,
                account_id=outside_account.id,
                transaction_type="expense",
                amount=Decimal("999.00"),
                currency="USD",
                occurred_at=datetime(2026, 7, 10, 12, 0, tzinfo=timezone.utc),
                description="Outside expense",
            )
        )
        db.session.add_all([*transactions, budget, goal])
        db.session.commit()

    def _transaction(
        self,
        account_id: str,
        category_id: str,
        transaction_type: str,
        amount: str,
        occurred_on: str,
        description: str,
    ) -> Transaction:
        return Transaction(
            user_id=self.user_id,
            account_id=account_id,
            category_id=category_id,
            transaction_type=transaction_type,
            amount=Decimal(amount),
            currency="USD",
            occurred_at=datetime.fromisoformat(f"{occurred_on}T12:00:00+00:00"),
            description=description,
        )

    @staticmethod
    def _find_by_name(items: list[dict[str, object]], expected: str, field_name: str) -> dict[str, object]:
        for item in items:
            if item[field_name] == expected:
                return item
        raise AssertionError(f"{expected} was not found in {field_name}.")


if __name__ == "__main__":
    unittest.main()
