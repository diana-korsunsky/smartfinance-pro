from __future__ import annotations

from flask import Blueprint

from app.controllers import user_controller
from app.middleware.auth import active_user_required, admin_required

users_blueprint = Blueprint("users", __name__)

users_blueprint.get("")(admin_required(user_controller.list_users))
users_blueprint.post("")(admin_required(user_controller.create_user))
users_blueprint.get("/<user_id>")(active_user_required()(user_controller.get_user))
users_blueprint.patch("/<user_id>")(active_user_required()(user_controller.update_user))
users_blueprint.delete("/<user_id>")(admin_required(user_controller.deactivate_user))
