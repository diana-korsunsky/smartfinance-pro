from __future__ import annotations

from flask import Flask

from app.api.accounts import accounts_blueprint
from app.api.ai import ai_blueprint
from app.api.auth import auth_blueprint
from app.api.budgets import budgets_blueprint
from app.api.categories import categories_blueprint
from app.api.goals import goals_blueprint
from app.api.health import health_blueprint
from app.api.reports import reports_blueprint
from app.api.transactions import transactions_blueprint
from app.api.users import users_blueprint
from app.config import AppSettings


def register_api_routes(app: Flask, settings: AppSettings) -> None:
    """Register versioned API blueprints."""
    app.register_blueprint(accounts_blueprint, url_prefix=f"{settings.api_prefix}/accounts")
    app.register_blueprint(ai_blueprint, url_prefix=f"{settings.api_prefix}/ai")
    app.register_blueprint(auth_blueprint, url_prefix=f"{settings.api_prefix}/auth")
    app.register_blueprint(budgets_blueprint, url_prefix=f"{settings.api_prefix}/budgets")
    app.register_blueprint(categories_blueprint, url_prefix=f"{settings.api_prefix}/categories")
    app.register_blueprint(goals_blueprint, url_prefix=f"{settings.api_prefix}/goals")
    app.register_blueprint(health_blueprint, url_prefix=f"{settings.api_prefix}/health")
    app.register_blueprint(reports_blueprint, url_prefix=f"{settings.api_prefix}/reports")
    app.register_blueprint(transactions_blueprint, url_prefix=f"{settings.api_prefix}/transactions")
    app.register_blueprint(users_blueprint, url_prefix=f"{settings.api_prefix}/users")
