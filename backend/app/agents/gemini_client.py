from __future__ import annotations

import logging
from collections.abc import Sequence
from dataclasses import dataclass

from app.agents.prompts import FINANCE_AGENT_SYSTEM_PROMPT
from app.middleware.error_handler import ApplicationError
from app.tools.serialization import to_json_ready
from app.tools import ToolSpec

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class AgentMessage:
    """Conversation message passed to the model."""

    role: str
    content: str


@dataclass(frozen=True)
class ToolCallTrace:
    """Executed function call trace."""

    name: str
    arguments: dict[str, object]
    result: dict[str, object]


@dataclass(frozen=True)
class AgentModelResult:
    """Final model output plus executed tools."""

    text: str
    tool_calls: list[ToolCallTrace]


class GeminiFunctionCallingClient:
    """Gemini API adapter with manual function-calling orchestration."""

    def __init__(self, api_key: str | None, model_name: str, max_tool_rounds: int = 6) -> None:
        self.api_key = api_key
        self.model_name = model_name
        self.max_tool_rounds = max_tool_rounds

    def generate(
        self,
        messages: Sequence[AgentMessage],
        tools: Sequence[ToolSpec],
    ) -> AgentModelResult:
        if not self.api_key:
            return self._configuration_response()

        try:
            return self._generate_with_gemini(messages, tools)
        except Exception as exc:
            logger.exception("Gemini function-calling request failed")
            raise ApplicationError("AI service is temporarily unavailable.", 502, "ai_service_error") from exc

    def _generate_with_gemini(
        self,
        messages: Sequence[AgentMessage],
        tools: Sequence[ToolSpec],
    ) -> AgentModelResult:
        from google import genai
        from google.genai import types

        client = genai.Client(api_key=self.api_key)
        tool_map = {tool.name: tool for tool in tools}
        gemini_tools = [
            types.Tool(
                function_declarations=[
                    {
                        "name": tool.name,
                        "description": tool.description,
                        "parameters": tool.parameters_json_schema,
                    }
                    for tool in tools
                ]
            )
        ]
        contents = [self._to_gemini_content(message, types) for message in messages]
        tool_calls: list[ToolCallTrace] = []

        for _ in range(self.max_tool_rounds):
            response = client.models.generate_content(
                model=self.model_name,
                contents=contents,
                config=types.GenerateContentConfig(
                    system_instruction=FINANCE_AGENT_SYSTEM_PROMPT,
                    tools=gemini_tools,
                    automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True),
                ),
            )
            function_calls = list(getattr(response, "function_calls", None) or [])
            if not function_calls:
                return AgentModelResult(text=response.text or "", tool_calls=tool_calls)

            contents.append(response.candidates[0].content)
            for function_call in function_calls:
                tool = tool_map.get(function_call.name)
                arguments = dict(function_call.args or {})
                if tool is None:
                    result = {"ok": False, "error": f"Unknown tool: {function_call.name}"}
                else:
                    try:
                        result = {"ok": True, "data": to_json_ready(tool.execute(arguments))}
                    except Exception as exc:
                        result = {"ok": False, "error": str(exc)}
                tool_calls.append(ToolCallTrace(function_call.name, arguments, result))
                contents.append(
                    types.Content(
                        role="user",
                        parts=[
                            types.Part.from_function_response(
                                name=function_call.name,
                                response=result,
                            )
                        ],
                    )
                )

        return AgentModelResult(
            text="I reached the tool-call limit before a final answer was produced.",
            tool_calls=tool_calls,
        )

    @staticmethod
    def _to_gemini_content(message: AgentMessage, types: object) -> object:
        role = "model" if message.role == "assistant" else "user"
        return types.Content(role=role, parts=[types.Part.from_text(text=message.content)])

    @staticmethod
    def _configuration_response() -> AgentModelResult:
        return AgentModelResult(
            text=(
                "The finance agent is ready, but Gemini is not configured yet. "
                "Set GEMINI_API_KEY in the backend environment to enable autonomous tool use."
            ),
            tool_calls=[],
        )
