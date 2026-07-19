from __future__ import annotations

from collections.abc import Sequence

from sqlalchemy import func, select

from app.database import db
from app.models import User


class UserRepository:
    """Database access for user accounts."""

    def get_by_id(self, user_id: str) -> User | None:
        return db.session.get(User, user_id)

    def get_by_email(self, email: str) -> User | None:
        normalized_email = email.strip().lower()
        return db.session.execute(select(User).where(func.lower(User.email) == normalized_email)).scalar_one_or_none()

    def list_users(self, limit: int = 50, offset: int = 0, include_inactive: bool = False) -> Sequence[User]:
        statement = select(User).order_by(User.created_at.desc()).limit(limit).offset(offset)
        if not include_inactive:
            statement = statement.where(User.is_active.is_(True))
        return db.session.execute(statement).scalars().all()

    def count_users(self, include_inactive: bool = False) -> int:
        statement = select(func.count()).select_from(User)
        if not include_inactive:
            statement = statement.where(User.is_active.is_(True))
        return int(db.session.execute(statement).scalar_one())

    def add(self, user: User) -> User:
        db.session.add(user)
        db.session.flush()
        return user

    def commit(self) -> None:
        db.session.commit()

    def rollback(self) -> None:
        db.session.rollback()
