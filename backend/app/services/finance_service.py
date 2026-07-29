from __future__ import annotations

from collections.abc import Sequence
from datetime import datetime, timezone
from decimal import Decimal

from app.middleware.error_handler import ConflictError, ResourceNotFoundError, ValidationAppError
from app.models import Account, Budget, Category, FinancialGoal, Transaction, User
from app.repositories.finance_repository import (
    AccountRepository,
    BudgetRepository,
    CategoryRepository,
    FinancialGoalRepository,
    TransactionRepository,
)


class AccountService:
    """Application service for account lookup and first-run account provisioning."""

    default_account_name = "Personal Cash"

    def __init__(self, account_repository: AccountRepository | None = None) -> None:
        self.account_repository = account_repository or AccountRepository()

    def list_accounts(
        self,
        actor: User,
        limit: int = 50,
        offset: int = 0,
        include_inactive: bool = False,
    ) -> tuple[Sequence[Account], int]:
        self.ensure_default_account(actor)
        normalized_limit = min(max(limit, 1), 100)
        normalized_offset = max(offset, 0)
        accounts = self.account_repository.list_for_user(
            actor.id,
            normalized_limit,
            normalized_offset,
            include_inactive,
        )
        total = self.account_repository.count_for_user(actor.id, include_inactive)
        return accounts, total

    def ensure_default_account(self, actor: User) -> Account:
        if self.account_repository.count_for_user(actor.id) > 0:
            return self.account_repository.list_for_user(actor.id, limit=1, offset=0)[0]

        existing = self.account_repository.get_by_name_for_user(self.default_account_name, actor.id)
        if existing:
            existing.is_active = True
            self.account_repository.commit()
            return existing

        account = Account(
            user_id=actor.id,
            name=self.default_account_name,
            account_type="cash",
            currency="USD",
            initial_balance=Decimal("0.00"),
            current_balance=Decimal("0.00"),
            is_active=True,
        )
        self.account_repository.add(account)
        self.account_repository.commit()
        return account


class CategoryService:
    """Application service for user transaction categories."""

    def __init__(self, category_repository: CategoryRepository | None = None) -> None:
        self.category_repository = category_repository or CategoryRepository()

    def create_category(self, actor: User, data: dict[str, object]) -> Category:
        name = self._clean_name(data["name"])
        existing_category = self.category_repository.get_by_name_for_user(name, actor.id)
        if existing_category:
            raise ConflictError("A category with this name already exists.")

        category_type = str(data["category_type"])
        parent = self._resolve_parent(actor, data.get("parent_id"), category_type)
        category = Category(
            user_id=actor.id,
            parent_id=parent.id if parent else None,
            name=name,
            category_type=category_type,
            color=str(data.get("color", "#2b7a78")).strip(),
            icon=str(data.get("icon", "circle")).strip(),
            is_system=False,
            is_active=True,
        )
        self.category_repository.add(category)
        self.category_repository.commit()
        return category

    def list_categories(
        self,
        actor: User,
        limit: int = 50,
        offset: int = 0,
        category_type: str | None = None,
        include_inactive: bool = False,
    ) -> tuple[Sequence[Category], int]:
        normalized_limit = self._limit(limit)
        normalized_offset = max(offset, 0)
        categories = self.category_repository.list_for_user(
            actor.id,
            normalized_limit,
            normalized_offset,
            category_type,
            include_inactive,
        )
        total = self.category_repository.count_for_user(actor.id, category_type, include_inactive)
        return categories, total

    def get_category(self, actor: User, category_id: str) -> Category:
        return self._get_existing_category(actor, category_id)

    def update_category(self, actor: User, category_id: str, data: dict[str, object]) -> Category:
        category = self._get_existing_category(actor, category_id)

        next_type = str(data.get("category_type", category.category_type))
        if "name" in data:
            next_name = self._clean_name(data["name"])
            existing_category = self.category_repository.get_by_name_for_user(next_name, actor.id)
            if existing_category and existing_category.id != category.id:
                raise ConflictError("A category with this name already exists.")
            category.name = next_name

        if "category_type" in data:
            category.category_type = next_type
        if "parent_id" in data:
            parent = self._resolve_parent(actor, data.get("parent_id"), next_type, category.id)
            category.parent_id = parent.id if parent else None
        if "color" in data:
            category.color = str(data["color"]).strip()
        if "icon" in data:
            category.icon = str(data["icon"]).strip()
        if "is_active" in data:
            category.is_active = bool(data["is_active"])

        self.category_repository.commit()
        return category

    def deactivate_category(self, actor: User, category_id: str) -> Category:
        category = self._get_existing_category(actor, category_id)
        category.is_active = False
        self.category_repository.commit()
        return category

    def _get_existing_category(self, actor: User, category_id: str) -> Category:
        category = self.category_repository.get_by_id_for_user(category_id, actor.id)
        if category is None:
            raise ResourceNotFoundError("Category not found.")
        return category

    def _resolve_parent(
        self,
        actor: User,
        parent_id: object,
        category_type: str,
        current_category_id: str | None = None,
    ) -> Category | None:
        if parent_id in {None, ""}:
            return None
        if current_category_id and str(parent_id) == current_category_id:
            raise ValidationAppError("A category cannot be its own parent.")
        parent = self.category_repository.get_by_id_for_user(str(parent_id), actor.id)
        if parent is None or not parent.is_active:
            raise ResourceNotFoundError("Parent category not found.")
        if parent.category_type != category_type:
            raise ValidationAppError("Parent category type must match the category type.")
        return parent

    @staticmethod
    def _clean_name(value: object) -> str:
        return str(value).strip()

    @staticmethod
    def _limit(limit: int) -> int:
        return min(max(limit, 1), 100)


class TransactionService:
    """Application service for transaction management and balance updates."""

    def __init__(
        self,
        transaction_repository: TransactionRepository | None = None,
        account_repository: AccountRepository | None = None,
        category_repository: CategoryRepository | None = None,
    ) -> None:
        self.transaction_repository = transaction_repository or TransactionRepository()
        self.account_repository = account_repository or AccountRepository()
        self.category_repository = category_repository or CategoryRepository()

    def create_transaction(self, actor: User, data: dict[str, object]) -> Transaction:
        account = self._get_account(actor, str(data["account_id"]))
        transaction_type = str(data["transaction_type"])
        category = self._get_optional_category(actor, data.get("category_id"), transaction_type)
        external_id = self._clean_optional(data.get("external_id"))
        if external_id and self.transaction_repository.get_by_external_id_for_user(external_id, actor.id):
            raise ConflictError("A transaction with this external ID already exists.")

        transaction = Transaction(
            user_id=actor.id,
            account_id=account.id,
            category_id=category.id if category else None,
            transaction_type=transaction_type,
            amount=data["amount"],
            currency=self._currency(data.get("currency", account.currency)),
            occurred_at=self._occurred_at(data.get("occurred_at")),
            description=str(data["description"]).strip(),
            merchant=self._clean_optional(data.get("merchant")),
            notes=self._clean_optional(data.get("notes")),
            external_id=external_id,
        )
        self._apply_balance_delta(account, transaction.transaction_type, transaction.amount)
        self.transaction_repository.add(transaction)
        self.transaction_repository.commit()
        return transaction

    def list_transactions(
        self,
        actor: User,
        limit: int = 50,
        offset: int = 0,
        filters: dict[str, object] | None = None,
    ) -> tuple[Sequence[Transaction], int]:
        normalized_filters = filters or {}
        self._validate_list_filters(actor, normalized_filters)
        normalized_limit = min(max(limit, 1), 100)
        normalized_offset = max(offset, 0)
        transactions = self.transaction_repository.list_for_user(
            actor.id,
            normalized_limit,
            normalized_offset,
            normalized_filters,
        )
        total = self.transaction_repository.count_for_user(actor.id, normalized_filters)
        return transactions, total

    def get_transaction(self, actor: User, transaction_id: str) -> Transaction:
        return self._get_existing_transaction(actor, transaction_id)

    def update_transaction(self, actor: User, transaction_id: str, data: dict[str, object]) -> Transaction:
        transaction = self._get_existing_transaction(actor, transaction_id)
        original_account = self._get_account(actor, transaction.account_id)
        original_type = transaction.transaction_type
        original_amount = transaction.amount

        if "account_id" in data:
            next_account = self._get_account(actor, str(data["account_id"]))
            transaction.account_id = next_account.id
        else:
            next_account = original_account

        next_type = str(data.get("transaction_type", transaction.transaction_type))
        next_category_id = data.get("category_id", transaction.category_id)
        category = self._get_optional_category(actor, next_category_id, next_type)

        if "external_id" in data:
            external_id = self._clean_optional(data.get("external_id"))
            existing_transaction = (
                self.transaction_repository.get_by_external_id_for_user(external_id, actor.id)
                if external_id
                else None
            )
            if existing_transaction and existing_transaction.id != transaction.id:
                raise ConflictError("A transaction with this external ID already exists.")
            transaction.external_id = external_id

        transaction.category_id = category.id if category else None
        transaction.transaction_type = next_type
        if "amount" in data:
            transaction.amount = data["amount"]
        if "currency" in data:
            transaction.currency = self._currency(data["currency"])
        if "occurred_at" in data:
            transaction.occurred_at = self._occurred_at(data["occurred_at"])
        if "description" in data:
            transaction.description = str(data["description"]).strip()
        if "merchant" in data:
            transaction.merchant = self._clean_optional(data.get("merchant"))
        if "notes" in data:
            transaction.notes = self._clean_optional(data.get("notes"))

        self._reverse_balance_delta(original_account, original_type, original_amount)
        self._apply_balance_delta(next_account, transaction.transaction_type, transaction.amount)
        self.transaction_repository.commit()
        return transaction

    def delete_transaction(self, actor: User, transaction_id: str) -> None:
        transaction = self._get_existing_transaction(actor, transaction_id)
        account = self._get_account(actor, transaction.account_id)
        self._reverse_balance_delta(account, transaction.transaction_type, transaction.amount)
        self.transaction_repository.delete(transaction)
        self.transaction_repository.commit()

    def _get_existing_transaction(self, actor: User, transaction_id: str) -> Transaction:
        transaction = self.transaction_repository.get_by_id_for_user(transaction_id, actor.id)
        if transaction is None:
            raise ResourceNotFoundError("Transaction not found.")
        return transaction

    def _validate_list_filters(self, actor: User, filters: dict[str, object]) -> None:
        if filters.get("account_id"):
            self._get_account(actor, str(filters["account_id"]))
        if filters.get("category_id"):
            category = self.category_repository.get_by_id_for_user(str(filters["category_id"]), actor.id)
            if category is None:
                raise ResourceNotFoundError("Category not found.")

    def _get_account(self, actor: User, account_id: str) -> Account:
        account = self.account_repository.get_active_for_user(account_id, actor.id)
        if account is None:
            raise ResourceNotFoundError("Account not found.")
        return account

    def _get_optional_category(
        self,
        actor: User,
        category_id: object,
        transaction_type: str,
    ) -> Category | None:
        if category_id in {None, ""}:
            return None
        category = self.category_repository.get_by_id_for_user(str(category_id), actor.id)
        if category is None or not category.is_active:
            raise ResourceNotFoundError("Category not found.")
        if category.category_type != transaction_type:
            raise ValidationAppError("Category type must match transaction type.")
        return category

    @staticmethod
    def _balance_delta(transaction_type: str, amount: Decimal) -> Decimal:
        if transaction_type == "income":
            return amount
        if transaction_type == "expense":
            return -amount
        return Decimal("0.00")

    def _apply_balance_delta(self, account: Account, transaction_type: str, amount: Decimal) -> None:
        account.current_balance += self._balance_delta(transaction_type, amount)

    def _reverse_balance_delta(self, account: Account, transaction_type: str, amount: Decimal) -> None:
        account.current_balance -= self._balance_delta(transaction_type, amount)

    @staticmethod
    def _occurred_at(value: object) -> datetime:
        if isinstance(value, datetime):
            if value.tzinfo is None:
                return value.replace(tzinfo=timezone.utc)
            return value
        return datetime.now(timezone.utc)

    @staticmethod
    def _currency(value: object) -> str:
        return str(value).strip().upper()

    @staticmethod
    def _clean_optional(value: object) -> str | None:
        if value is None:
            return None
        clean_value = str(value).strip()
        return clean_value or None


class BudgetService:
    """Application service for budget management."""

    def __init__(
        self,
        budget_repository: BudgetRepository | None = None,
        category_repository: CategoryRepository | None = None,
    ) -> None:
        self.budget_repository = budget_repository or BudgetRepository()
        self.category_repository = category_repository or CategoryRepository()

    def create_budget(self, actor: User, data: dict[str, object]) -> Budget:
        category = self._get_optional_expense_category(actor, data.get("category_id"))
        self._ensure_unique_budget(actor, data, category.id if category else None)
        budget = Budget(
            user_id=actor.id,
            category_id=category.id if category else None,
            name=str(data["name"]).strip(),
            amount=data["amount"],
            currency=self._currency(data.get("currency", "USD")),
            period=str(data.get("period", "monthly")),
            start_date=data["start_date"],
            end_date=data.get("end_date"),
            is_active=True,
        )
        self.budget_repository.add(budget)
        self.budget_repository.commit()
        return budget

    def list_budgets(
        self,
        actor: User,
        limit: int = 50,
        offset: int = 0,
        is_active: bool | None = None,
    ) -> tuple[Sequence[Budget], int]:
        normalized_limit = min(max(limit, 1), 100)
        normalized_offset = max(offset, 0)
        budgets = self.budget_repository.list_for_user(actor.id, normalized_limit, normalized_offset, is_active)
        total = self.budget_repository.count_for_user(actor.id, is_active)
        return budgets, total

    def get_budget(self, actor: User, budget_id: str) -> Budget:
        return self._get_existing_budget(actor, budget_id)

    def update_budget(self, actor: User, budget_id: str, data: dict[str, object]) -> Budget:
        budget = self._get_existing_budget(actor, budget_id)
        next_category_id = data.get("category_id", budget.category_id)
        category = self._get_optional_expense_category(actor, next_category_id)
        next_data = {
            "period": data.get("period", budget.period),
            "start_date": data.get("start_date", budget.start_date),
        }
        self._ensure_unique_budget(actor, next_data, category.id if category else None, budget.id)

        budget.category_id = category.id if category else None
        if "name" in data:
            budget.name = str(data["name"]).strip()
        if "amount" in data:
            budget.amount = data["amount"]
        if "currency" in data:
            budget.currency = self._currency(data["currency"])
        if "period" in data:
            budget.period = str(data["period"])
        if "start_date" in data:
            budget.start_date = data["start_date"]
        if "end_date" in data:
            budget.end_date = data.get("end_date")
        if "is_active" in data:
            budget.is_active = bool(data["is_active"])

        if budget.end_date and budget.end_date < budget.start_date:
            raise ValidationAppError("end_date must be on or after start_date.")

        self.budget_repository.commit()
        return budget

    def deactivate_budget(self, actor: User, budget_id: str) -> Budget:
        budget = self._get_existing_budget(actor, budget_id)
        budget.is_active = False
        self.budget_repository.commit()
        return budget

    def _get_existing_budget(self, actor: User, budget_id: str) -> Budget:
        budget = self.budget_repository.get_by_id_for_user(budget_id, actor.id)
        if budget is None:
            raise ResourceNotFoundError("Budget not found.")
        return budget

    def _get_optional_expense_category(self, actor: User, category_id: object) -> Category | None:
        if category_id in {None, ""}:
            return None
        category = self.category_repository.get_by_id_for_user(str(category_id), actor.id)
        if category is None or not category.is_active:
            raise ResourceNotFoundError("Category not found.")
        if category.category_type != "expense":
            raise ValidationAppError("Budgets can only be attached to expense categories.")
        return category

    def _ensure_unique_budget(
        self,
        actor: User,
        data: dict[str, object],
        category_id: str | None,
        current_budget_id: str | None = None,
    ) -> None:
        existing_budget = self.budget_repository.find_matching_budget(
            actor.id,
            category_id,
            str(data["period"]),
            data["start_date"],
        )
        if existing_budget and existing_budget.id != current_budget_id:
            raise ConflictError("A budget already exists for this category, period, and start date.")

    @staticmethod
    def _currency(value: object) -> str:
        return str(value).strip().upper()


class GoalService:
    """Application service for financial goal management."""

    def __init__(self, goal_repository: FinancialGoalRepository | None = None) -> None:
        self.goal_repository = goal_repository or FinancialGoalRepository()

    def create_goal(self, actor: User, data: dict[str, object]) -> FinancialGoal:
        self._validate_amount_progress(data.get("current_amount"), data["target_amount"])
        goal = FinancialGoal(
            user_id=actor.id,
            name=str(data["name"]).strip(),
            target_amount=data["target_amount"],
            current_amount=data.get("current_amount", Decimal("0.00")),
            currency=str(data.get("currency", "USD")).strip().upper(),
            target_date=data.get("target_date"),
            priority=str(data.get("priority", "medium")),
            status=str(data.get("status", "active")),
            description=self._clean_optional(data.get("description")),
        )
        self.goal_repository.add(goal)
        self.goal_repository.commit()
        return goal

    def list_goals(
        self,
        actor: User,
        limit: int = 50,
        offset: int = 0,
        status: str | None = None,
    ) -> tuple[Sequence[FinancialGoal], int]:
        normalized_limit = min(max(limit, 1), 100)
        normalized_offset = max(offset, 0)
        goals = self.goal_repository.list_for_user(actor.id, normalized_limit, normalized_offset, status)
        total = self.goal_repository.count_for_user(actor.id, status)
        return goals, total

    def get_goal(self, actor: User, goal_id: str) -> FinancialGoal:
        return self._get_existing_goal(actor, goal_id)

    def update_goal(self, actor: User, goal_id: str, data: dict[str, object]) -> FinancialGoal:
        goal = self._get_existing_goal(actor, goal_id)
        next_current = data.get("current_amount", goal.current_amount)
        next_target = data.get("target_amount", goal.target_amount)
        self._validate_amount_progress(next_current, next_target)

        if "name" in data:
            goal.name = str(data["name"]).strip()
        if "target_amount" in data:
            goal.target_amount = data["target_amount"]
        if "current_amount" in data:
            goal.current_amount = data["current_amount"]
        if "currency" in data:
            goal.currency = str(data["currency"]).strip().upper()
        if "target_date" in data:
            goal.target_date = data.get("target_date")
        if "priority" in data:
            goal.priority = str(data["priority"])
        if "status" in data:
            goal.status = str(data["status"])
        if "description" in data:
            goal.description = self._clean_optional(data.get("description"))

        self.goal_repository.commit()
        return goal

    def cancel_goal(self, actor: User, goal_id: str) -> FinancialGoal:
        goal = self._get_existing_goal(actor, goal_id)
        goal.status = "cancelled"
        self.goal_repository.commit()
        return goal

    def _get_existing_goal(self, actor: User, goal_id: str) -> FinancialGoal:
        goal = self.goal_repository.get_by_id_for_user(goal_id, actor.id)
        if goal is None:
            raise ResourceNotFoundError("Financial goal not found.")
        return goal

    @staticmethod
    def _validate_amount_progress(current_amount: object, target_amount: object) -> None:
        if Decimal(current_amount or "0.00") > Decimal(target_amount):
            raise ValidationAppError("current_amount cannot be greater than target_amount.")

    @staticmethod
    def _clean_optional(value: object) -> str | None:
        if value is None:
            return None
        clean_value = str(value).strip()
        return clean_value or None
