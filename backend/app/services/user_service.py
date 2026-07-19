from __future__ import annotations

from collections.abc import Sequence

from app.middleware.error_handler import AuthorizationError, ConflictError, ResourceNotFoundError
from app.models import User
from app.repositories import UserRepository
from app.security.passwords import PasswordHasher


class UserService:
    """Application service for user account management."""

    def __init__(self, user_repository: UserRepository | None = None) -> None:
        self.user_repository = user_repository or UserRepository()

    def create_user(self, actor: User, data: dict[str, object]) -> User:
        self._ensure_admin(actor)
        email = str(data["email"]).strip().lower()
        if self.user_repository.get_by_email(email):
            raise ConflictError("A user with this email already exists.")

        user = User(
            email=email,
            password_hash=PasswordHasher.hash_password(str(data["password"])),
            first_name=str(data["first_name"]).strip(),
            last_name=str(data["last_name"]).strip(),
            role=str(data.get("role", "user")),
            is_active=bool(data.get("is_active", True)),
        )
        self.user_repository.add(user)
        self.user_repository.commit()
        return user

    def list_users(
        self,
        actor: User,
        limit: int = 50,
        offset: int = 0,
        include_inactive: bool = False,
    ) -> tuple[Sequence[User], int]:
        self._ensure_admin(actor)
        normalized_limit = min(max(limit, 1), 100)
        normalized_offset = max(offset, 0)
        users = self.user_repository.list_users(normalized_limit, normalized_offset, include_inactive)
        total = self.user_repository.count_users(include_inactive)
        return users, total

    def get_user(self, actor: User, user_id: str) -> User:
        user = self._get_existing_user(user_id)
        self._ensure_self_or_admin(actor, user)
        return user

    def update_user(self, actor: User, user_id: str, data: dict[str, object]) -> User:
        user = self._get_existing_user(user_id)
        self._ensure_self_or_admin(actor, user)

        protected_fields = {"role", "is_active"}
        if actor.role != "admin" and any(field in data for field in protected_fields):
            raise AuthorizationError("Only administrators can update role or active status.")

        if "email" in data:
            new_email = str(data["email"]).strip().lower()
            existing_user = self.user_repository.get_by_email(new_email)
            if existing_user and existing_user.id != user.id:
                raise ConflictError("A user with this email already exists.")
            user.email = new_email

        if "password" in data:
            user.password_hash = PasswordHasher.hash_password(str(data["password"]))
        if "first_name" in data:
            user.first_name = str(data["first_name"]).strip()
        if "last_name" in data:
            user.last_name = str(data["last_name"]).strip()
        if "role" in data:
            user.role = str(data["role"])
        if "is_active" in data:
            user.is_active = bool(data["is_active"])

        self.user_repository.commit()
        return user

    def deactivate_user(self, actor: User, user_id: str) -> User:
        self._ensure_admin(actor)
        user = self._get_existing_user(user_id)
        user.is_active = False
        self.user_repository.commit()
        return user

    def _get_existing_user(self, user_id: str) -> User:
        user = self.user_repository.get_by_id(user_id)
        if user is None:
            raise ResourceNotFoundError("User not found.")
        return user

    @staticmethod
    def _ensure_admin(actor: User) -> None:
        if actor.role != "admin":
            raise AuthorizationError("Administrator access is required.")

    @staticmethod
    def _ensure_self_or_admin(actor: User, target: User) -> None:
        if actor.role != "admin" and actor.id != target.id:
            raise AuthorizationError("You can only access your own user profile.")
