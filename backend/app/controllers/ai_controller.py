from __future__ import annotations

import json
from collections.abc import Iterator

from flask import Response, current_app, jsonify, request, stream_with_context

from app.agents import FinanceAgent
from app.config import AppSettings
from app.controllers.request_utils import query_int
from app.middleware.auth import get_authenticated_user
from app.schemas import (
    AgentToolsResponseSchema,
    ChatHistoryQuerySchema,
    ChatHistoryResponseSchema,
    ChatRequestSchema,
    ChatResponseSchema,
    ChatSessionsResponseSchema,
    ConversationMessageSchema,
    load_validated,
)
from app.services import ConversationService
from app.tools import FinanceToolRegistry
from app.tools.serialization import to_json_ready

chat_response_schema = ChatResponseSchema()
conversation_message_schema = ConversationMessageSchema(many=True)
chat_history_response_schema = ChatHistoryResponseSchema()
chat_sessions_response_schema = ChatSessionsResponseSchema()
agent_tools_response_schema = AgentToolsResponseSchema()


def chat() -> tuple[object, int]:
    actor = get_authenticated_user()
    payload = load_validated(ChatRequestSchema(), request.get_json(silent=True))
    result = _agent().run(actor, message=payload["message"], session_id=payload.get("session_id"))
    return jsonify({"chat": chat_response_schema.dump(result)}), 200


def stream_chat() -> Response:
    actor = get_authenticated_user()
    payload = load_validated(ChatRequestSchema(), request.get_json(silent=True))

    def event_stream() -> Iterator[str]:
        try:
            result = _agent().run(actor, message=payload["message"], session_id=payload.get("session_id"))
            yield _sse("session", {"session_id": result["session_id"]})
            for tool_call in result["tool_calls"]:
                yield _sse("tool_call", tool_call)
            for chunk in _chunk_text(str(result["message"])):
                yield _sse("message", {"content": chunk})
            yield _sse("done", {"session_id": result["session_id"]})
        except Exception as exc:
            yield _sse("error", {"message": str(exc)})

    return Response(stream_with_context(event_stream()), mimetype="text/event-stream")


def get_history() -> tuple[object, int]:
    actor = get_authenticated_user()
    payload = load_validated(ChatHistoryQuerySchema(), request.args.to_dict())
    messages, total = ConversationService().get_history(
        actor,
        session_id=payload["session_id"],
        limit=payload["limit"],
        offset=payload["offset"],
    )
    response = {
        "messages": conversation_message_schema.dump(messages),
        "pagination": {"limit": payload["limit"], "offset": payload["offset"], "total": total},
    }
    return jsonify(chat_history_response_schema.dump(response)), 200


def list_sessions() -> tuple[object, int]:
    actor = get_authenticated_user()
    sessions = ConversationService().list_sessions(actor, query_int("limit", 20))
    return jsonify(chat_sessions_response_schema.dump({"sessions": sessions})), 200


def list_tools() -> tuple[object, int]:
    actor = get_authenticated_user()
    tools = [
        {
            "name": tool.name,
            "description": tool.description,
            "parameters_json_schema": tool.parameters_json_schema,
        }
        for tool in FinanceToolRegistry(actor).tools()
    ]
    return jsonify(agent_tools_response_schema.dump({"tools": tools, "total": len(tools)})), 200


def _agent() -> FinanceAgent:
    settings = current_app.config["APP_SETTINGS"]
    if not isinstance(settings, AppSettings):
        raise RuntimeError("Application settings are not configured.")
    return FinanceAgent(settings)


def _sse(event: str, payload: dict[str, object]) -> str:
    data = json.dumps(to_json_ready(payload), ensure_ascii=True)
    return f"event: {event}\ndata: {data}\n\n"


def _chunk_text(text: str, chunk_size: int = 80) -> Iterator[str]:
    if not text:
        yield ""
        return
    for index in range(0, len(text), chunk_size):
        yield text[index : index + chunk_size]
