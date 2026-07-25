from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass


ToolHandler = Callable[..., dict[str, object]]


@dataclass(frozen=True)
class ToolSpec:
    """Executable tool exposed to the finance agent."""

    name: str
    description: str
    parameters_json_schema: dict[str, object]
    handler: ToolHandler

    def execute(self, arguments: dict[str, object]) -> dict[str, object]:
        """Run the tool with model-provided arguments."""
        return self.handler(**arguments)
