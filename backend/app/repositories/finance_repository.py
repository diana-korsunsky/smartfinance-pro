from __future__ import annotations

from collections.abc import Sequence
from datetime import date, datetime, time, timezone

from sqlalchemy import Select, func, or_, select

from app.database import db
from app.models import Account, Budget, Category, FinancialGoal, Transaction


class AccountRepository:
    """Database access for user-owned accounts."""

    def add(self, account: Account) -> Account:
        db.session.add(account)
        db.session.flush()
        return account

    def commit(self) -> None:
        db.session.commit()

    def get_active_for_user(self, account_id: str, user_id: str) -> Account | None:
        statement = select(Account).where(
            Account.id == account_id,
            Account.user_id == user_id,
            Account.is_active.is_(True),
        )
        return db.session.execute(statement).scalar_one_or_none()

    def get_by_name_for_user(self, name: str, user_id: str) -> Account | None:
        statement = select(Account).where(
            Account.user_id == user_id,
            func.lower(Account.name) == name.strip().lower(),
        )
        return db.session.execute(statement).scalar_one_or_none()

    def list_for_user(
        self,
        user_id: str,
        limit: int,
        offset: int,
        include_inactive: bool = False,
    ) -> Sequence[Account]:
        statement = select(Account).where(Account.user_id == user_id)
        if not include_inactive:
            statement = statement.where(Account.is_active.is_(True))
        statement = statement.order_by(Account.name.asc()).limit(limit).offset(offset)
        return db.session.execute(statement).scalars().all()

    def count_for_user(self, user_id: str, include_inactive: bool = False) -> int:
        statement = select(func.count()).select_from(Account).where(Account.user_id == user_id)
        if not include_inactive:
            statement = statement.where(Account.is_active.is_(True))
        return int(db.session.execute(statement).scalar_one())


class CategoryRepository:
    """Database access for transaction categories."""

    def add(self, category: Category) -> Category:
        db.session.add(category)
        db.session.flush()
        return category

    def commit(self) -> None:
        db.session.commit()

    def get_by_id_for_user(self, category_id: str, user_id: str) -> Category | None:
        statement = select(Category).where(Category.id == category_id, Category.user_id == user_id)
        return db.session.execute(statement).scalar_one_or_none()

    def get_by_name_for_user(self, name: str, user_id: str) -> Category | None:
        statement = select(Category).where(
            Category.user_id == user_id,
            func.lower(Category.name) == name.strip().lower(),
        )
        return db.session.execute(statement).scalar_one_or_none()

    def list_for_user(
        self,
        user_id: str,
        limit: int,
        offset: int,
        category_type: str | None = None,
        include_inactive: bool = False,
    ) -> Sequence[Category]:
        statement = self._filtered_statement(user_id, category_type, include_inactive)
        statement = statement.order_by(Category.name.asc()).limit(limit).offset(offset)
        return db.session.execute(statement).scalars().all()

    def count_for_user(
        self,
        user_id: str,
        category_type: str | None = None,
        include_inactive: bool = False,
    ) -> int:
        statement = select(func.count()).select_from(Category).where(Category.user_id == user_id)
        if category_type:
            statement = statement.where(Category.category_type == category_type)
        if not include_inactive:
            statement = statement.where(Category.is_active.is_(True))
        return int(db.session.execute(statement).scalar_one())

    @staticmethod
    def _filtered_statement(
        user_id: str,
        category_type: str | None,
        include_inactive: bool,
    ) -> Select[tuple[Category]]:
        statement = select(Category).where(Category.user_id == user_id)
        if category_type:
            statement = statement.where(Category.category_type == category_type)
        if not include_inactive:
            statement = statement.where(Category.is_active.is_(True))
        return statement


class TransactionRepository:
    """Database access for transactions."""

    def add(self, transaction: Transaction) -> Transaction:
        db.session.add(transaction)
        db.session.flush()
        return transaction

    def commit(self) -> None:
        db.session.commit()

    def delete(self, transaction: Transaction) -> None:
        db.session.delete(transaction)

    def get_by_external_id_for_user(self, external_id: str, user_id: str) -> Transaction | None:
        statement = select(Transaction).where(
            Transaction.user_id == user_id,
            Transaction.external_id == external_id,
        )
        return db.session.execute(statement).scalar_one_or_none()

    def get_by_id_for_user(self, transaction_id: str, user_id: str) -> Transaction | None:
        statement = select(Transaction).where(
            Transaction.id == transaction_id,
            Transaction.user_id == user_id,
        )
        return db.session.execute(statement).scalar_one_or_none()

    def list_for_user(
        self,
        user_id: str,
        limit: int,
        offset: int,
        filters: dict[str, object],
    ) -> Sequence[Transaction]:
        statement = self._filtered_statement(user_id, filters)
        statement = statement.order_by(Transaction.occurred_at.desc()).limit(limit).offset(offset)
        return db.session.execute(statement).scalars().all()

    def count_for_user(self, user_id: str, filters: dict[str, object]) -> int:
        statement = select(func.count()).select_from(Transaction).where(Transaction.user_id == user_id)
        statement = self._apply_filters(statement, filters)
        return int(db.session.execute(statement).scalar_one())

    @classmethod
    def _filtered_statement(cls, user_id: str, filters: dict[str, object]) -> Select[tuple[Transaction]]:
        statement = select(Transaction).where(Transaction.user_id == user_id)
        return cls._apply_filters(statement, filters)

    @staticmethod
    def _apply_filters(statement: Select, filters: dict[str, object]) -> Select:
        if filters.get("account_id"):
            statement = statement.where(Transaction.account_id == str(filters["account_id"]))
        if filters.get("category_id"):
            statement = statement.where(Transaction.category_id == str(filters["category_id"]))
        if filters.get("transaction_type"):
            statement = statement.where(Transaction.transaction_type == str(filters["transaction_type"]))
        if filters.get("start_date"):
            start_at = datetime.combine(filters["start_date"], time.min, tzinfo=timezone.utc)
            statement = statement.where(Transaction.occurred_at >= start_at)
        if filters.get("end_date"):
            end_at = datetime.combine(filters["end_date"], time.max, tzinfo=timezone.utc)
            statement = statement.where(Transaction.occurred_at <= end_at)
        if filters.get("search"):
            search = f"%{str(filters['search']).strip().lower()}%"
            statement = statement.where(
                or_(
                    func.lower(Transaction.description).like(search),
                    func.lower(Transaction.merchant).like(search),
                )
            )
        return statement


class BudgetRepository:
    """Database access for user budgets."""

    def add(self, budget: Budget) -> Budget:
        db.session.add(budget)
        db.session.flush()
        return budget

    def commit(self) -> None:
        db.session.commit()

    def find_matching_budget(
        self,
        user_id: str,
        category_id: str | None,
        period: str,
        start_date: date,
    ) -> Budget | None:
        statement = select(Budget).where(
            Budget.user_id == user_id,
            Budget.period == period,
            Budget.start_date == start_date,
        )
        if category_id is None:
            statement = statement.where(Budget.category_id.is_(None))
        else:
            statement = statement.where(Budget.category_id == category_id)
        return db.session.execute(statement).scalar_one_or_none()

    def get_by_id_for_user(self, budget_id: str, user_id: str) -> Budget | None:
        statement = select(Budget).where(Budget.id == budget_id, Budget.user_id == user_id)
        return db.session.execute(statement).scalar_one_or_none()

    def list_for_user(
        self,
        user_id: str,
        limit: int,
        offset: int,
        is_active: bool | None = None,
    ) -> Sequence[Budget]:
        statement = select(Budget).where(Budget.user_id == user_id)
        if is_active is not None:
            statement = statement.where(Budget.is_active.is_(is_active))
        statement = statement.order_by(Budget.start_date.desc(), Budget.name.asc()).limit(limit).offset(offset)
        return db.session.execute(statement).scalars().all()

    def count_for_user(self, user_id: str, is_active: bool | None = None) -> int:
        statement = select(func.count()).select_from(Budget).where(Budget.user_id == user_id)
        if is_active is not None:
            statement = statement.where(Budget.is_active.is_(is_active))
        return int(db.session.execute(statement).scalar_one())


class FinancialGoalRepository:
    """Database access for user financial goals."""

    def add(self, goal: FinancialGoal) -> FinancialGoal:
        db.session.add(goal)
        db.session.flush()
        return goal

    def commit(self) -> None:
        db.session.commit()

    def get_by_id_for_user(self, goal_id: str, user_id: str) -> FinancialGoal | None:
        statement = select(FinancialGoal).where(
            FinancialGoal.id == goal_id,
            FinancialGoal.user_id == user_id,
        )
        return db.session.execute(statement).scalar_one_or_none()

    def list_for_user(
        self,
        user_id: str,
        limit: int,
        offset: int,
        status: str | None = None,
    ) -> Sequence[FinancialGoal]:
        statement = select(FinancialGoal).where(FinancialGoal.user_id == user_id)
        if status:
            statement = statement.where(FinancialGoal.status == status)
        statement = statement.order_by(FinancialGoal.created_at.desc()).limit(limit).offset(offset)
        return db.session.execute(statement).scalars().all()

    def count_for_user(self, user_id: str, status: str | None = None) -> int:
        statement = select(func.count()).select_from(FinancialGoal).where(FinancialGoal.user_id == user_id)
        if status:
            statement = statement.where(FinancialGoal.status == status)
        return int(db.session.execute(statement).scalar_one())
