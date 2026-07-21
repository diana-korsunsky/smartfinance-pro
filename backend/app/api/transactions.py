from __future__ import annotations

from flask import Blueprint

from app.controllers import transaction_controller
from app.middleware.auth import active_user_required

transactions_blueprint = Blueprint("transactions", __name__)

transactions_blueprint.get("")(active_user_required()(transaction_controller.list_transactions))
transactions_blueprint.post("")(active_user_required()(transaction_controller.create_transaction))
transactions_blueprint.get("/<transaction_id>")(active_user_required()(transaction_controller.get_transaction))
transactions_blueprint.patch("/<transaction_id>")(active_user_required()(transaction_controller.update_transaction))
transactions_blueprint.delete("/<transaction_id>")(active_user_required()(transaction_controller.delete_transaction))
