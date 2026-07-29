from __future__ import annotations

from decimal import Decimal
import unittest

from app.config import AppSettings
from app.database import db
from app.main import create_app
from app.models import Account, User
from app.security.passwords import PasswordHasher


class FinanceApiTestCase(unittest.TestCase):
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
                "email": "owner@example.com",
                "password": "StrongPass123",
                "first_name": "Account",
                "last_name": "Owner",
            },
        )
        register_payload = register_response.get_json()
        self.user_id = register_payload["user"]["id"]
        self.headers = {"Authorization": f"Bearer {register_payload['tokens']['access_token']}"}

        self.account = Account(
            user_id=self.user_id,
            name="Main Checking",
            account_type="checking",
            currency="USD",
            initial_balance=Decimal("1000.00"),
            current_balance=Decimal("1000.00"),
            is_active=True,
        )
        db.session.add(self.account)
        db.session.commit()

    def tearDown(self) -> None:
        db.session.remove()
        db.drop_all()
        self.app_context.pop()

    def test_category_budget_and_goal_crud_flow(self) -> None:
        category_response = self.client.post(
            "/api/v1/categories",
            headers=self.headers,
            json={
                "name": "Restaurants",
                "category_type": "expense",
                "color": "#1f7a8c",
                "icon": "utensils",
            },
        )
        self.assertEqual(category_response.status_code, 201)
        category_payload = category_response.get_json()["category"]
        self.assertEqual(category_payload["name"], "Restaurants")

        categories_response = self.client.get("/api/v1/categories", headers=self.headers)
        self.assertEqual(categories_response.status_code, 200)
        self.assertEqual(categories_response.get_json()["pagination"]["total"], 1)

        budget_response = self.client.post(
            "/api/v1/budgets",
            headers=self.headers,
            json={
                "name": "Restaurant Budget",
                "category_id": category_payload["id"],
                "amount": "450.00",
                "currency": "USD",
                "period": "monthly",
                "start_date": "2026-07-01",
                "end_date": "2026-07-31",
            },
        )
        self.assertEqual(budget_response.status_code, 201)
        budget_payload = budget_response.get_json()["budget"]
        self.assertEqual(budget_payload["amount"], "450.00")

        budget_update_response = self.client.patch(
            f"/api/v1/budgets/{budget_payload['id']}",
            headers=self.headers,
            json={"amount": "500.00"},
        )
        self.assertEqual(budget_update_response.status_code, 200)
        self.assertEqual(budget_update_response.get_json()["budget"]["amount"], "500.00")

        goal_response = self.client.post(
            "/api/v1/goals",
            headers=self.headers,
            json={
                "name": "Emergency Fund",
                "target_amount": "5000.00",
                "current_amount": "1000.00",
                "priority": "high",
            },
        )
        self.assertEqual(goal_response.status_code, 201)
        goal_payload = goal_response.get_json()["goal"]
        self.assertEqual(goal_payload["status"], "active")

        goal_update_response = self.client.patch(
            f"/api/v1/goals/{goal_payload['id']}",
            headers=self.headers,
            json={"current_amount": "1250.00"},
        )
        self.assertEqual(goal_update_response.status_code, 200)
        self.assertEqual(goal_update_response.get_json()["goal"]["current_amount"], "1250.00")

        goal_delete_response = self.client.delete(f"/api/v1/goals/{goal_payload['id']}", headers=self.headers)
        self.assertEqual(goal_delete_response.status_code, 200)
        self.assertEqual(goal_delete_response.get_json()["goal"]["status"], "cancelled")

    def test_transaction_crud_updates_account_balance(self) -> None:
        category_id = self._create_expense_category("Groceries")
        create_response = self.client.post(
            "/api/v1/transactions",
            headers=self.headers,
            json={
                "account_id": self.account.id,
                "category_id": category_id,
                "transaction_type": "expense",
                "amount": "45.25",
                "currency": "USD",
                "occurred_at": "2026-07-15T12:00:00+00:00",
                "description": "Weekly groceries",
                "merchant": "Local Market",
            },
        )
        self.assertEqual(create_response.status_code, 201)
        transaction_payload = create_response.get_json()["transaction"]
        self.assertEqual(transaction_payload["amount"], "45.25")
        self.assertEqual(self._fresh_account_balance(), Decimal("954.75"))

        update_response = self.client.patch(
            f"/api/v1/transactions/{transaction_payload['id']}",
            headers=self.headers,
            json={"amount": "50.25", "description": "Weekly groceries and cleaning supplies"},
        )
        self.assertEqual(update_response.status_code, 200)
        self.assertEqual(update_response.get_json()["transaction"]["amount"], "50.25")
        self.assertEqual(self._fresh_account_balance(), Decimal("949.75"))

        list_response = self.client.get("/api/v1/transactions?search=cleaning", headers=self.headers)
        self.assertEqual(list_response.status_code, 200)
        self.assertEqual(list_response.get_json()["pagination"]["total"], 1)

        delete_response = self.client.delete(
            f"/api/v1/transactions/{transaction_payload['id']}",
            headers=self.headers,
        )
        self.assertEqual(delete_response.status_code, 200)
        self.assertEqual(self._fresh_account_balance(), Decimal("1000.00"))

    def test_accounts_endpoint_lists_user_accounts(self) -> None:
        response = self.client.get("/api/v1/accounts", headers=self.headers)
        payload = response.get_json()

        self.assertEqual(response.status_code, 200)
        self.assertGreaterEqual(payload["pagination"]["total"], 2)
        account_names = {account["name"] for account in payload["accounts"]}
        self.assertIn("Personal Cash", account_names)
        self.assertIn("Main Checking", account_names)

    def test_transaction_rejects_foreign_account(self) -> None:
        other_user = User(
            email="other@example.com",
            password_hash=PasswordHasher.hash_password("StrongPass123"),
            first_name="Other",
            last_name="User",
            role="user",
            is_active=True,
        )
        db.session.add(other_user)
        db.session.flush()
        foreign_account = Account(
            user_id=other_user.id,
            name="Foreign Checking",
            account_type="checking",
            currency="USD",
            initial_balance=Decimal("100.00"),
            current_balance=Decimal("100.00"),
            is_active=True,
        )
        db.session.add(foreign_account)
        db.session.commit()

        response = self.client.post(
            "/api/v1/transactions",
            headers=self.headers,
            json={
                "account_id": foreign_account.id,
                "transaction_type": "expense",
                "amount": "10.00",
                "description": "Not allowed",
            },
        )
        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.get_json()["error"]["code"], "not_found")

    def test_budget_rejects_income_category(self) -> None:
        income_category_response = self.client.post(
            "/api/v1/categories",
            headers=self.headers,
            json={"name": "Salary", "category_type": "income"},
        )
        category_id = income_category_response.get_json()["category"]["id"]

        response = self.client.post(
            "/api/v1/budgets",
            headers=self.headers,
            json={
                "name": "Salary Budget",
                "category_id": category_id,
                "amount": "200.00",
                "period": "monthly",
                "start_date": "2026-07-01",
            },
        )
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.get_json()["error"]["code"], "validation_error")

    def _create_expense_category(self, name: str) -> str:
        response = self.client.post(
            "/api/v1/categories",
            headers=self.headers,
            json={"name": name, "category_type": "expense"},
        )
        self.assertEqual(response.status_code, 201)
        return response.get_json()["category"]["id"]

    def _fresh_account_balance(self) -> Decimal:
        db.session.expire_all()
        account = db.session.get(Account, self.account.id)
        return account.current_balance


if __name__ == "__main__":
    unittest.main()
