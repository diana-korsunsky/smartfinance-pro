from __future__ import annotations

import unittest

from app.config import AppSettings
from app.database import db
from app.main import create_app
from app.middleware.error_handler import AuthorizationError
from app.models import User
from app.security.passwords import PasswordHasher
from app.services import UserService


class UserServiceTestCase(unittest.TestCase):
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
        self.app_context = self.app.app_context()
        self.app_context.push()
        db.create_all()

        self.admin = User(
            email="admin@example.com",
            password_hash=PasswordHasher.hash_password("AdminPass123"),
            first_name="Admin",
            last_name="User",
            role="admin",
            is_active=True,
        )
        self.user = User(
            email="user@example.com",
            password_hash=PasswordHasher.hash_password("UserPass123"),
            first_name="Regular",
            last_name="User",
            role="user",
            is_active=True,
        )
        db.session.add_all([self.admin, self.user])
        db.session.commit()

    def tearDown(self) -> None:
        db.session.remove()
        db.drop_all()
        self.app_context.pop()

    def test_admin_can_create_and_deactivate_user(self) -> None:
        service = UserService()
        created_user = service.create_user(
            self.admin,
            {
                "email": "new-user@example.com",
                "password": "NewUser123",
                "first_name": "New",
                "last_name": "User",
                "role": "user",
                "is_active": True,
            },
        )

        self.assertEqual(created_user.email, "new-user@example.com")
        self.assertTrue(created_user.is_active)

        deactivated_user = service.deactivate_user(self.admin, created_user.id)
        self.assertFalse(deactivated_user.is_active)

    def test_regular_user_cannot_list_users(self) -> None:
        service = UserService()

        with self.assertRaises(AuthorizationError):
            service.list_users(self.user)

    def test_password_hasher_verifies_passwords(self) -> None:
        password_hash = PasswordHasher.hash_password("StrongPass123")

        self.assertTrue(PasswordHasher.verify_password("StrongPass123", password_hash))
        self.assertFalse(PasswordHasher.verify_password("WrongPass123", password_hash))


if __name__ == "__main__":
    unittest.main()
