from __future__ import annotations

from flask import Blueprint

from app.controllers import auth_controller
from app.middleware.auth import active_user_required

auth_blueprint = Blueprint("auth", __name__)

auth_blueprint.post("/register")(auth_controller.register)
auth_blueprint.post("/login")(auth_controller.login)
auth_blueprint.post("/refresh")(active_user_required(refresh=True)(auth_controller.refresh_token))
auth_blueprint.get("/me")(active_user_required()(auth_controller.get_profile))
auth_blueprint.patch("/me")(active_user_required()(auth_controller.update_profile))
