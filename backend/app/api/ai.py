from __future__ import annotations

from flask import Blueprint

from app.controllers import ai_controller
from app.middleware.auth import active_user_required

ai_blueprint = Blueprint("ai", __name__)

ai_blueprint.post("/chat")(active_user_required()(ai_controller.chat))
ai_blueprint.post("/chat/stream")(active_user_required()(ai_controller.stream_chat))
ai_blueprint.get("/history")(active_user_required()(ai_controller.get_history))
ai_blueprint.get("/sessions")(active_user_required()(ai_controller.list_sessions))
ai_blueprint.get("/tools")(active_user_required()(ai_controller.list_tools))
