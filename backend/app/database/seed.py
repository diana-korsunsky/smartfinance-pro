from __future__ import annotations

from datetime import date, datetime, timezone
from decimal import Decimal
from typing import Any

import click
from flask import Flask
from sqlalchemy import func, select

from app.database import db
from app.models import Account, Budget, Category, ConversationHistory, FinancialGoal, Transaction, User
from app.security.passwords import PasswordHasher


SeedCounts = dict[str, int]


def register_seed_commands(app: Flask) -> None:
    """Register database seed commands on the Flask CLI."""

    @app.cli.group("seed")
    def seed_group() -> None:
        """Seed database data."""

    @seed_group.command("demo-data")
    def seed_demo_data_command() -> None:
        """Insert idempotent demo data for local development."""
        counts = seed_demo_data()
        click.echo(
            "Seed complete: "
            f"{counts['users']} users, "
            f"{counts['accounts']} accounts, "
            f"{counts['categories']} categories, "
            f"{counts['transactions']} transactions, "
            f"{counts['budgets']} budgets, "
            f"{counts['goals']} goals, "
            f"{counts['conversation_messages']} conversation messages."
        )


def seed_demo_data() -> SeedCounts:
    """Create deterministic development data without duplicating records."""
    counts: SeedCounts = {
        "users": 0,
        "accounts": 0,
        "categories": 0,
        "transactions": 0,
        "budgets": 0,
        "goals": 0,
        "conversation_messages": 0,
    }

    user, created = _ensure_demo_user()
    counts["users"] += int(created)

    accounts, created_accounts = _ensure_accounts(user)
    counts["accounts"] += created_accounts

    categories, created_categories = _ensure_categories(user)
    counts["categories"] += created_categories

    counts["transactions"] += _ensure_transactions(user, accounts, categories)
    counts["budgets"] += _ensure_budgets(user, categories)
    counts["goals"] += _ensure_goals(user)
    counts["conversation_messages"] += _ensure_conversation_history(user)

    _recalculate_account_balances(accounts.values())
    db.session.commit()
    return counts


def _ensure_demo_user() -> tuple[User, bool]:
    email = "demo@smartfinance.pro"
    user = db.session.execute(select(User).where(User.email == email)).scalar_one_or_none()
    if user:
        if not PasswordHasher.verify_password("DemoUser123!", user.password_hash):
            user.password_hash = PasswordHasher.hash_password("DemoUser123!")
        return user, False

    user = User(
        email=email,
        password_hash=PasswordHasher.hash_password("DemoUser123!"),
        first_name="Demo",
        last_name="User",
        role="user",
        is_active=True,
    )
    db.session.add(user)
    db.session.flush()
    return user, True


def _ensure_accounts(user: User) -> tuple[dict[str, Account], int]:
    definitions = [
        {
            "name": "Main Checking",
            "account_type": "checking",
            "currency": "USD",
            "initial_balance": Decimal("2450.00"),
        },
        {
            "name": "Emergency Savings",
            "account_type": "savings",
            "currency": "USD",
            "initial_balance": Decimal("8000.00"),
        },
        {
            "name": "Travel Credit Card",
            "account_type": "credit",
            "currency": "USD",
            "initial_balance": Decimal("0.00"),
        },
    ]

    accounts: dict[str, Account] = {}
    created_count = 0
    for definition in definitions:
        account = db.session.execute(
            select(Account).where(Account.user_id == user.id, Account.name == definition["name"])
        ).scalar_one_or_none()
        if account is None:
            account = Account(user_id=user.id, current_balance=definition["initial_balance"], **definition)
            db.session.add(account)
            db.session.flush()
            created_count += 1
        accounts[account.name] = account

    return accounts, created_count


def _ensure_categories(user: User) -> tuple[dict[str, Category], int]:
    definitions = [
        ("Salary", "income", "#2f855a", "briefcase"),
        ("Rent", "expense", "#c05621", "home"),
        ("Groceries", "expense", "#3182ce", "shopping-cart"),
        ("Restaurants", "expense", "#d69e2e", "utensils"),
        ("Transportation", "expense", "#4a5568", "car"),
        ("Entertainment", "expense", "#805ad5", "ticket"),
        ("Utilities", "expense", "#2c7a7b", "bolt"),
        ("Healthcare", "expense", "#c53030", "heart-pulse"),
        ("Savings", "transfer", "#2b6cb0", "piggy-bank"),
        ("Travel", "expense", "#00a3c4", "plane"),
    ]

    categories: dict[str, Category] = {}
    created_count = 0
    for name, category_type, color, icon in definitions:
        category = db.session.execute(
            select(Category).where(Category.user_id == user.id, Category.name == name)
        ).scalar_one_or_none()
        if category is None:
            category = Category(
                user_id=user.id,
                name=name,
                category_type=category_type,
                color=color,
                icon=icon,
                is_system=True,
                is_active=True,
            )
            db.session.add(category)
            db.session.flush()
            created_count += 1
        categories[name] = category

    return categories, created_count


def _ensure_transactions(user: User, accounts: dict[str, Account], categories: dict[str, Category]) -> int:
    rows = [
        _transaction("2026-01-salary", "Main Checking", "Salary", "income", "8500.00", "2026-01-01", "Monthly salary"),
        _transaction("2026-02-salary", "Main Checking", "Salary", "income", "8500.00", "2026-02-01", "Monthly salary"),
        _transaction("2026-03-salary", "Main Checking", "Salary", "income", "8500.00", "2026-03-01", "Monthly salary"),
        _transaction("2026-04-salary", "Main Checking", "Salary", "income", "8500.00", "2026-04-01", "Monthly salary"),
        _transaction("2026-05-salary", "Main Checking", "Salary", "income", "8500.00", "2026-05-01", "Monthly salary"),
        _transaction("2026-06-salary", "Main Checking", "Salary", "income", "8500.00", "2026-06-01", "Monthly salary"),
        _transaction("2026-07-salary", "Main Checking", "Salary", "income", "8500.00", "2026-07-01", "Monthly salary"),
        _transaction("2026-07-rent", "Main Checking", "Rent", "expense", "2200.00", "2026-07-02", "Apartment rent"),
        _transaction(
            "2026-07-groceries-1",
            "Main Checking",
            "Groceries",
            "expense",
            "186.40",
            "2026-07-04",
            "Weekly groceries",
        ),
        _transaction(
            "2026-07-restaurants-1",
            "Travel Credit Card",
            "Restaurants",
            "expense",
            "78.20",
            "2026-07-05",
            "Dinner downtown",
        ),
        _transaction(
            "2026-07-transport",
            "Main Checking",
            "Transportation",
            "expense",
            "132.00",
            "2026-07-06",
            "Transit pass",
        ),
        _transaction(
            "2026-07-utilities",
            "Main Checking",
            "Utilities",
            "expense",
            "241.70",
            "2026-07-07",
            "Electric and water",
        ),
        _transaction(
            "2026-07-entertainment",
            "Travel Credit Card",
            "Entertainment",
            "expense",
            "64.00",
            "2026-07-09",
            "Movie night",
        ),
        _transaction("2026-07-healthcare", "Main Checking", "Healthcare", "expense", "95.00", "2026-07-11", "Pharmacy"),
        _transaction(
            "2026-07-savings",
            "Emergency Savings",
            "Savings",
            "transfer",
            "900.00",
            "2026-07-12",
            "Monthly savings transfer",
        ),
        _transaction(
            "2026-06-restaurants",
            "Travel Credit Card",
            "Restaurants",
            "expense",
            "412.90",
            "2026-06-20",
            "Restaurants in June",
        ),
        _transaction(
            "2026-06-groceries",
            "Main Checking",
            "Groceries",
            "expense",
            "735.30",
            "2026-06-24",
            "Groceries in June",
        ),
        _transaction(
            "2026-05-travel",
            "Travel Credit Card",
            "Travel",
            "expense",
            "680.00",
            "2026-05-18",
            "Weekend trip",
        ),
        _transaction(
            "2026-04-restaurants",
            "Travel Credit Card",
            "Restaurants",
            "expense",
            "538.75",
            "2026-04-21",
            "Restaurants in April",
        ),
        _transaction(
            "2026-03-groceries",
            "Main Checking",
            "Groceries",
            "expense",
            "702.10",
            "2026-03-19",
            "Groceries in March",
        ),
    ]

    created_count = 0
    for row in rows:
        existing = db.session.execute(
            select(Transaction).where(Transaction.user_id == user.id, Transaction.external_id == row["external_id"])
        ).scalar_one_or_none()
        if existing:
            continue

        account = accounts[str(row["account_name"])]
        category = categories[str(row["category_name"])]
        transaction = Transaction(
            user_id=user.id,
            account_id=account.id,
            category_id=category.id,
            transaction_type=str(row["transaction_type"]),
            amount=Decimal(str(row["amount"])),
            currency="USD",
            occurred_at=datetime.fromisoformat(str(row["occurred_at"])).replace(tzinfo=timezone.utc),
            description=str(row["description"]),
            merchant=str(row["merchant"]) if row["merchant"] else None,
            external_id=str(row["external_id"]),
        )
        db.session.add(transaction)
        created_count += 1

    db.session.flush()
    return created_count


def _transaction(
    external_id: str,
    account_name: str,
    category_name: str,
    transaction_type: str,
    amount: str,
    occurred_at: str,
    description: str,
    merchant: str | None = None,
) -> dict[str, Any]:
    return {
        "external_id": f"seed-{external_id}",
        "account_name": account_name,
        "category_name": category_name,
        "transaction_type": transaction_type,
        "amount": amount,
        "occurred_at": f"{occurred_at}T12:00:00",
        "description": description,
        "merchant": merchant,
    }


def _ensure_budgets(user: User, categories: dict[str, Category]) -> int:
    definitions = [
        ("Groceries Monthly", "Groceries", "900.00"),
        ("Restaurants Monthly", "Restaurants", "500.00"),
        ("Transportation Monthly", "Transportation", "250.00"),
        ("Entertainment Monthly", "Entertainment", "220.00"),
        ("Travel Monthly", "Travel", "450.00"),
    ]

    created_count = 0
    for name, category_name, amount in definitions:
        category = categories[category_name]
        existing = db.session.execute(
            select(Budget).where(
                Budget.user_id == user.id,
                Budget.category_id == category.id,
                Budget.period == "monthly",
                Budget.start_date == date(2026, 7, 1),
            )
        ).scalar_one_or_none()
        if existing:
            continue

        db.session.add(
            Budget(
                user_id=user.id,
                category_id=category.id,
                name=name,
                amount=Decimal(amount),
                currency="USD",
                period="monthly",
                start_date=date(2026, 7, 1),
                is_active=True,
            )
        )
        created_count += 1

    db.session.flush()
    return created_count


def _ensure_goals(user: User) -> int:
    definitions = [
        {
            "name": "Emergency Fund",
            "target_amount": Decimal("25000.00"),
            "current_amount": Decimal("8000.00"),
            "target_date": date(2026, 12, 31),
            "priority": "high",
            "description": "Build six months of essential expenses.",
        },
        {
            "name": "Vacation Fund",
            "target_amount": Decimal("4200.00"),
            "current_amount": Decimal("1250.00"),
            "target_date": date(2026, 10, 15),
            "priority": "medium",
            "description": "Save for a fall vacation without using credit.",
        },
    ]

    created_count = 0
    for definition in definitions:
        existing = db.session.execute(
            select(FinancialGoal).where(FinancialGoal.user_id == user.id, FinancialGoal.name == definition["name"])
        ).scalar_one_or_none()
        if existing:
            continue

        db.session.add(FinancialGoal(user_id=user.id, currency="USD", status="active", **definition))
        created_count += 1

    db.session.flush()
    return created_count


def _ensure_conversation_history(user: User) -> int:
    session_id = "seed-welcome-session"
    existing = db.session.execute(
        select(ConversationHistory).where(
            ConversationHistory.user_id == user.id,
            ConversationHistory.session_id == session_id,
        )
    ).first()
    if existing:
        return 0

    messages = [
        ConversationHistory(
            user_id=user.id,
            session_id=session_id,
            message_role="user",
            content="What should I watch in my spending this month?",
            token_count=12,
            metadata_json={"seed": True},
        ),
        ConversationHistory(
            user_id=user.id,
            session_id=session_id,
            message_role="assistant",
            content="Restaurants and travel are the categories most likely to exceed their monthly budgets.",
            token_count=17,
            metadata_json={"seed": True},
        ),
    ]
    db.session.add_all(messages)
    db.session.flush()
    return len(messages)


def _recalculate_account_balances(accounts: list[Account] | Any) -> None:
    for account in accounts:
        income_total = _transaction_total(account.id, "income")
        expense_total = _transaction_total(account.id, "expense")
        transfer_total = _transaction_total(account.id, "transfer")
        account.current_balance = account.initial_balance + income_total + transfer_total - expense_total


def _transaction_total(account_id: str, transaction_type: str) -> Decimal:
    total = db.session.execute(
        select(func.coalesce(func.sum(Transaction.amount), Decimal("0.00"))).where(
            Transaction.account_id == account_id,
            Transaction.transaction_type == transaction_type,
        )
    ).scalar_one()
    return Decimal(total)
