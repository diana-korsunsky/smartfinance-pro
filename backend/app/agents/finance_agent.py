from __future__ import annotations

import json

from app.agents.gemini_client import AgentMessage, AgentModelResult, GeminiFunctionCallingClient
from app.config import AppSettings
from app.models import User
from app.services import ConversationService
from app.tools import FinanceToolRegistry
from app.tools.serialization import to_json_ready


class FinanceAgent:
    """Coordinates memory, tools, and Gemini function calling."""

    def __init__(
        self,
        settings: AppSettings,
        conversation_service: ConversationService | None = None,
        model_client: GeminiFunctionCallingClient | None = None,
    ) -> None:
        self.settings = settings
        self.conversation_service = conversation_service or ConversationService()
        self.model_client = model_client or GeminiFunctionCallingClient(
            api_key=settings.gemini_api_key,
            model_name=settings.gemini_model,
        )

    def run(self, actor: User, message: str, session_id: str | None = None) -> dict[str, object]:
        resolved_session_id = session_id or self.conversation_service.create_session_id()
        self.conversation_service.add_message(actor, resolved_session_id, "user", message)

        context = self.conversation_service.get_recent_context(actor, resolved_session_id)
        model_messages = [
            AgentMessage(role=memory.message_role, content=memory.content)
            for memory in context
            if memory.message_role in {"user", "assistant"}
        ]
        tool_registry = FinanceToolRegistry(actor)
        result = self.model_client.generate(model_messages, tool_registry.tools())
        self._persist_tool_calls(actor, resolved_session_id, result)
        self.conversation_service.add_message(actor, resolved_session_id, "assistant", result.text)

        return {
            "session_id": resolved_session_id,
            "message": result.text,
            "tool_calls": [
                {
                    "name": tool_call.name,
                    "arguments": to_json_ready(tool_call.arguments),
                    "result": to_json_ready(tool_call.result),
                }
                for tool_call in result.tool_calls
            ],
        }

    def _persist_tool_calls(self, actor: User, session_id: str, result: AgentModelResult) -> None:
        for tool_call in result.tool_calls:
            self.conversation_service.add_message(
                actor,
                session_id,
                "tool",
                json.dumps(to_json_ready(tool_call.result), ensure_ascii=True),
                tool_name=tool_call.name,
                metadata={"arguments": to_json_ready(tool_call.arguments)},
            )
