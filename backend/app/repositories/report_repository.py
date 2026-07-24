from __future__ import annotations

from collections.abc import Sequence
from datetime import date, datetime

from sqlalchemy import select
from sqlalchemy.orm import joinedload

from app.database import db
from app.models import Account, Budget, FinancialGoal, Transaction


class ReportRepository:
    """Read-only database access optimized for financial reports."""

    def list_accounts_for_user(self, user_id: str) -> Sequence[Account]:
        statement = (
            select(Account)
            .where(Account.user_id == user_id, Account.is_active.is_(True))
            .order_by(Account.name.asc())
        )
        return db.session.execute(statement).scalars().all()

    def list_budgets_for_period(self, user_id: str, start_date: date, end_date: date) -> Sequence[Budget]:
        statement = (
            select(Budget)
            .options(joinedload(Budget.category))
            .where(
                Budget.user_id == user_id,
                Budget.is_active.is_(True),
                Budget.start_date <= end_date,
            )
            .where((Budget.end_date.is_(None)) | (Budget.end_date >= start_date))
            .order_by(Budget.name.asc())
        )
        return db.session.execute(statement).scalars().all()

    def list_goals_for_user(self, user_id: str) -> Sequence[FinancialGoal]:
        statement = (
            select(FinancialGoal)
            .where(FinancialGoal.user_id == user_id)
            .order_by(FinancialGoal.status.asc(), FinancialGoal.priority.desc(), FinancialGoal.created_at.desc())
        )
        return db.session.execute(statement).scalars().all()

    def list_transactions_for_period(
        self,
        user_id: str,
        start_at: datetime,
        end_at: datetime,
    ) -> Sequence[Transaction]:
        statement = (
            select(Transaction)
            .options(joinedload(Transaction.account), joinedload(Transaction.category))
            .where(
                Transaction.user_id == user_id,
                Transaction.occurred_at >= start_at,
                Transaction.occurred_at <= end_at,
            )
            .order_by(Transaction.occurred_at.asc())
        )
        return db.session.execute(statement).scalars().all()
