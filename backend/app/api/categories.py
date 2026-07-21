from __future__ import annotations

from flask import Blueprint

from app.controllers import category_controller
from app.middleware.auth import active_user_required

categories_blueprint = Blueprint("categories", __name__)

categories_blueprint.get("")(active_user_required()(category_controller.list_categories))
categories_blueprint.post("")(active_user_required()(category_controller.create_category))
categories_blueprint.get("/<category_id>")(active_user_required()(category_controller.get_category))
categories_blueprint.patch("/<category_id>")(active_user_required()(category_controller.update_category))
categories_blueprint.delete("/<category_id>")(active_user_required()(category_controller.deactivate_category))
