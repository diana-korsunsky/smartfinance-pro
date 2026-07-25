from __future__ import annotations

from datetime import date, datetime, timezone
from decimal import Decimal
import unittest

from sqlalchemy import select

from app.agents import AgentMessage, AgentModelResult, FinanceAgent, ToolCallTrace
from app.config import AppSettings
from app.database import db
from app.main import create_app
from app.models import Account, Budget, Category, ConversationHistory, Transaction, User
from app.security.passwords import PasswordHasher
from app.tools import FinanceToolRegistry, ToolSpec
from app.tools.serialization import to_json_ready


class ToolCallingModelClient:
    """Small deterministic model client used to verify agent orchestration."""

    def generate(self, messages: list[AgentMessage], tools: list[ToolSpec]) -> AgentModelResult:
        balance_tool = next(tool for tool in tools if tool.name == "calculate_balance")
        result = {"ok": True, "data": to_json_ready(balance_tool.execute({}))}
        return AgentModelResult(
            text="Your active account balance is available in the tool result.",
            tool_calls=[ToolCallTrace(name="calculate_balance", arguments={}, result=result)],
        )


class AiAgentTestCase(unittest.TestCase):
    def setUp(self) -> None:
        self.settings = AppSettings(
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
        self.app = create_app(self.settings)
        self.app.config["TESTING"] = True
        self.client = self.app.test_client()
        self.app_context = self.app.app_context()
        self.app_context.push()
        db.create_all()

        self.user = User(
            email="agent@example.com",
            password_hash=PasswordHasher.hash_password("StrongPass123"),
            first_name="Agent",
            last_name="Owner",
            role="user",
            is_active=True,
        )
        db.session.add(self.user)
        db.session.flush()
        self.account = Account(
            user_id=self.user.id,
            name="Main Checking",
            account_type="checking",
            currency="USD",
            initial_balance=Decimal("1000.00"),
            current_balance=Decimal("875.00"),
            is_active=True,
        )
        self.restaurant_category = Category(
            user_id=self.user.id,
            name="Restaurants",
            category_type="expense",
            color="#1f7a8c",
            icon="utensils",
        )
        db.session.add_all([self.account, self.restaurant_category])
        db.session.flush()
        db.session.add(
            Transaction(
                user_id=self.user.id,
                account_id=self.account.id,
                category_id=self.restaurant_category.id,
                transaction_type="expense",
                amount=Decimal("125.00"),
                currency="USD",
                occurred_at=datetime(2026, 7, 10, 12, 0, tzinfo=timezone.utc),
                description="Restaurant dinner",
            )
        )
        db.session.add(
            Budget(
                user_id=self.user.id,
                category_id=self.restaurant_category.id,
                name="Restaurant Budget",
                amount=Decimal("100.00"),
                currency="USD",
                period="monthly",
                start_date=date(2026, 7, 1),
                end_date=date(2026, 7, 31),
                is_active=True,
            )
        )
        db.session.commit()

    def tearDown(self) -> None:
        db.session.remove()
        db.drop_all()
        self.app_context.pop()

    def test_finance_tool_registry_exposes_required_tools(self) -> None:
        registry = FinanceToolRegistry(self.user)
        tool_names = {tool.name for tool in registry.tools()}

        self.assertGreaterEqual(len(tool_names), 10)
        self.assertIn("create_transaction", tool_names)
        self.assertIn("search_transactions", tool_names)
        self.assertIn("calculate_balance", tool_names)
        self.assertIn("generate_monthly_report", tool_names)
        self.assertIn("forecast_monthly_expenses", tool_names)
        self.assertIn("detect_overspending", tool_names)

    def test_tools_execute_financial_calculations_and_actions(self) -> None:
        registry = FinanceToolRegistry(self.user)

        balance = registry.calculate_balance()
        self.assertEqual(balance["total_balance"], Decimal("875.00"))

        overspending = registry.detect_overspending(2026, 7)
        self.assertTrue(overspending["overspending_detected"])
        self.assertEqual(overspending["budgets"][0]["status"], "over_budget")

        goal = registry.create_goal(
            name="Emergency Fund",
            target_amount=5000.0,
            current_amount=1000.0,
            priority="high",
        )
        self.assertEqual(goal["goal"]["name"], "Emergency Fund")

    def test_agent_persists_user_tool_and_assistant_messages(self) -> None:
        agent = FinanceAgent(self.settings, model_client=ToolCallingModelClient())

        result = agent.run(self.user, "What is my current balance?")

        self.assertEqual(result["message"], "Your active account balance is available in the tool result.")
        self.assertEqual(result["tool_calls"][0]["name"], "calculate_balance")
        messages = db.session.execute(
            select(ConversationHistory).order_by(ConversationHistory.created_at.asc())
        ).scalars().all()
        roles = [message.message_role for message in messages]
        self.assertCountEqual(roles, ["user", "tool", "assistant"])


if __name__ == "__main__":
    unittest.main()
