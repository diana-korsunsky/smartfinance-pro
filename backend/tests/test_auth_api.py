from __future__ import annotations

import unittest

from app.config import AppSettings
from app.database import db
from app.main import create_app


class AuthApiTestCase(unittest.TestCase):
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

    def test_register_login_and_profile_flow(self) -> None:
        register_response = self.client.post(
            "/api/v1/auth/register",
            json={
                "email": "student@example.com",
                "password": "StrongPass123",
                "first_name": "Finance",
                "last_name": "Student",
            },
        )

        self.assertEqual(register_response.status_code, 201)
        register_payload = register_response.get_json()
        self.assertEqual(register_payload["user"]["email"], "student@example.com")
        self.assertIn("access_token", register_payload["tokens"])
        self.assertIn("refresh_token", register_payload["tokens"])

        login_response = self.client.post(
            "/api/v1/auth/login",
            json={"email": "student@example.com", "password": "StrongPass123"},
        )
        self.assertEqual(login_response.status_code, 200)
        login_payload = login_response.get_json()
        access_token = login_payload["tokens"]["access_token"]

        profile_response = self.client.get(
            "/api/v1/auth/me",
            headers={"Authorization": f"Bearer {access_token}"},
        )
        self.assertEqual(profile_response.status_code, 200)
        self.assertEqual(profile_response.get_json()["user"]["email"], "student@example.com")

    def test_profile_requires_token(self) -> None:
        response = self.client.get("/api/v1/auth/me")

        self.assertEqual(response.status_code, 401)
        self.assertEqual(response.get_json()["error"]["code"], "authentication_required")

    def test_registration_rejects_weak_password(self) -> None:
        response = self.client.post(
            "/api/v1/auth/register",
            json={
                "email": "weak@example.com",
                "password": "password",
                "first_name": "Weak",
                "last_name": "Password",
            },
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.get_json()["error"]["code"], "validation_error")

    def test_registration_rejects_password_without_uppercase(self) -> None:
        response = self.client.post(
            "/api/v1/auth/register",
            json={
                "email": "lowercase@example.com",
                "password": "strongpass123",
                "first_name": "Lower",
                "last_name": "Case",
            },
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn("uppercase", response.get_json()["error"]["message"])

    def test_registration_rejects_invalid_email_and_blank_name(self) -> None:
        response = self.client.post(
            "/api/v1/auth/register",
            json={
                "email": "not-an-email",
                "password": "StrongPass123",
                "first_name": " ",
                "last_name": "Student",
            },
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.get_json()["error"]["code"], "validation_error")

    def test_login_rejects_empty_password_input(self) -> None:
        response = self.client.post(
            "/api/v1/auth/login",
            json={"email": "student@example.com", "password": ""},
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.get_json()["error"]["code"], "validation_error")


if __name__ == "__main__":
    unittest.main()
