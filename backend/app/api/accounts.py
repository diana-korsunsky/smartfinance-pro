from __future__ import annotations

from flask import Blueprint

from app.controllers import account_controller
from app.middleware.auth import active_user_required

accounts_blueprint = Blueprint("accounts", __name__)

accounts_blueprint.get("")(active_user_required()(account_controller.list_accounts))
