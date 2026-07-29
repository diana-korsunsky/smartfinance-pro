from __future__ import annotations

import unittest

from app.config import AppSettings
from app.database import db
from app.main import create_app
from app.models import User
from app.security.passwords import PasswordHasher
from app.tools.finance_tools import FinanceToolRegistry


class FinalQualityTestCase(unittest.TestCase):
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

    def tearDown(self) -> None:
        db.session.remove()
        db.drop_all()
        self.app_context.pop()

    def test_health_endpoints_and_missing_routes_use_json(self) -> None:
        health_response = self.client.get("/api/v1/health")
        self.assertEqual(health_response.status_code, 200)
        self.assertEqual(health_response.get_json()["status"], "ok")
        self.assertEqual(health_response.get_json()["service"], "SmartFinance Pro API")

        database_response = self.client.get("/api/v1/health/database")
        self.assertEqual(database_response.status_code, 200)
        self.assertEqual(database_response.get_json()["database"], "available")

        missing_response = self.client.get("/api/v1/not-found")
        missing_payload = missing_response.get_json()
        self.assertEqual(missing_response.status_code, 404)
        self.assertEqual(missing_payload["error"]["code"], "not_found")
        self.assertEqual(missing_payload["error"]["path"], "/api/v1/not-found")

    def test_password_hashes_are_bcrypt_and_verifiable(self) -> None:
        password_hash = PasswordHasher.hash_password("StrongPass123")

        self.assertNotEqual(password_hash, "StrongPass123")
        self.assertTrue(password_hash.startswith("$2"))
        self.assertTrue(PasswordHasher.verify_password("StrongPass123", password_hash))
        self.assertFalse(PasswordHasher.verify_password("WrongPass123", password_hash))
        self.assertFalse(PasswordHasher.verify_password("StrongPass123", "invalid-hash"))

    def test_invalid_jwt_uses_centralized_error_shape(self) -> None:
        response = self.client.get(
            "/api/v1/auth/me",
            headers={"Authorization": "Bearer not-a-real-token"},
        )
        payload = response.get_json()

        self.assertEqual(response.status_code, 422)
        self.assertEqual(payload["error"]["code"], "invalid_token")
        self.assertEqual(payload["error"]["path"], "/api/v1/auth/me")

    def test_finance_tool_contract_is_complete_and_unique(self) -> None:
        user = User(
            email="quality@example.com",
            password_hash=PasswordHasher.hash_password("StrongPass123"),
            first_name="Quality",
            last_name="Review",
        )
        db.session.add(user)
        db.session.commit()

        tools = FinanceToolRegistry(user).tools()
        tool_names = [tool.name for tool in tools]

        self.assertGreaterEqual(len(tools), 10)
        self.assertEqual(len(tool_names), len(set(tool_names)))
        for tool in tools:
            self.assertTrue(tool.name)
            self.assertTrue(tool.description)
            self.assertIsInstance(tool.parameters_json_schema, dict)
            self.assertEqual(tool.parameters_json_schema["type"], "object")


if __name__ == "__main__":
    unittest.main()
