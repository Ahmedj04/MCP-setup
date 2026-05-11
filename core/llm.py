from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Protocol


@dataclass
class ToolRequest:
    id: str
    name: str
    input: dict[str, Any]


@dataclass
class LLMResponse:
    text: str
    stop_reason: str
    tool_requests: list[ToolRequest]
    raw: Any = None


class LLMService(Protocol):
    def add_user_message(self, messages: list[dict[str, Any]], message: Any) -> None: ...

    def add_assistant_message(self, messages: list[dict[str, Any]], response: LLMResponse) -> None: ...

    def chat(
        self,
        messages: list[dict[str, Any]],
        system: str | None = None,
        temperature: float = 1.0,
        stop_sequences: list[str] | None = None,
        tools: list[dict[str, Any]] | None = None,
        thinking: bool = False,
        thinking_budget: int = 1024,
    ) -> LLMResponse: ...
