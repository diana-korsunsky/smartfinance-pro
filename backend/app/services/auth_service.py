from __future__ import annotations

from dataclasses import dataclass

from flask_jwt_extended import create_access_token, create_refresh_token

from app.middleware.error_handler import AuthenticationError, ConflictError
from app.models import User
from app.repositories import UserRepository
from app.security.passwords import PasswordHasher
from app.services.finance_service import AccountService


@dataclass(frozen=True)
class AuthTokens:
    access_token: str
    refresh_token: str
    token_type: str = "Bearer"


@dataclass(frozen=True)
class AuthResult:
    user: User
    tokens: AuthTokens


class AuthService:
    """Application service for registration and sign-in flows."""

    def __init__(self, user_repository: UserRepository | None = None) -> None:
        self.user_repository = user_repository or UserRepository()

    def register(self, data: dict[str, object]) -> AuthResult:
        email = str(data["email"]).strip().lower()
        if self.user_repository.get_by_email(email):
            raise ConflictError("A user with this email already exists.")

        user = User(
            email=email,
            password_hash=PasswordHasher.hash_password(str(data["password"])),
            first_name=str(data["first_name"]).strip(),
            last_name=str(data["last_name"]).strip(),
            role="user",
            is_active=True,
        )
        self.user_repository.add(user)
        self.user_repository.commit()
        AccountService().ensure_default_account(user)
        return AuthResult(user=user, tokens=self._create_tokens(user))

    def login(self, data: dict[str, object]) -> AuthResult:
        email = str(data["email"]).strip().lower()
        user = self.user_repository.get_by_email(email)
        if user is None or not PasswordHasher.verify_password(str(data["password"]), user.password_hash):
            raise AuthenticationError("Invalid email or password.")
        if not user.is_active:
            raise AuthenticationError("This account is inactive.")

        return AuthResult(user=user, tokens=self._create_tokens(user))

    def refresh_access_token(self, user: User) -> AuthTokens:
        return AuthTokens(
            access_token=create_access_token(identity=user.id, additional_claims=self._claims_for(user)),
            refresh_token=create_refresh_token(identity=user.id, additional_claims=self._claims_for(user)),
        )

    def _create_tokens(self, user: User) -> AuthTokens:
        claims = self._claims_for(user)
        return AuthTokens(
            access_token=create_access_token(identity=user.id, additional_claims=claims),
            refresh_token=create_refresh_token(identity=user.id, additional_claims=claims),
        )

    @staticmethod
    def _claims_for(user: User) -> dict[str, str]:
        return {
            "role": user.role,
            "email": user.email,
        }
