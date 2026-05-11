from __future__ import annotations

import json
from typing import Any
from openai import OpenAI

from core.llm import LLMResponse, ToolRequest


class Ollama:
    def __init__(self, model: str, base_url: str, api_key: str = "ollama"):
        self.client = OpenAI(base_url=base_url.rstrip("/") + "/v1", api_key=api_key)
        self.model = model

    def _to_openai_tools(self, tools: list[dict[str, Any]] | None):
        if not tools:
            return None
        return [
            {
                "type": "function",
                "function": {
                    "name": tool["name"],
                    "description": tool.get("description", ""),
                    "parameters": tool.get("input_schema", {"type": "object"}),
                },
            }
            for tool in tools
        ]

    def add_user_message(self, messages: list[dict[str, Any]], message: Any):
        if isinstance(message, list):
            tool_messages = []
            for part in message:
                if part.get("type") == "tool_result":
                    tool_messages.append(
                        {
                            "role": "tool",
                            "tool_call_id": part["tool_use_id"],
                            "content": part["content"],
                        }
                    )
            messages.extend(tool_messages)
            return
        messages.append({"role": "user", "content": str(message)})

    def add_assistant_message(
        self, messages: list[dict[str, Any]], response: LLMResponse
    ):
        msg = {"role": "assistant", "content": response.text}
        if response.raw.tool_calls:
            msg["tool_calls"] = [tc.model_dump() for tc in response.raw.tool_calls]
        messages.append(msg)

    def chat(
        self,
        messages,
        system=None,
        temperature=1.0,
        stop_sequences=None,
        tools=None,
        thinking=False,
        thinking_budget=1024,
    ) -> LLMResponse:
        request_messages = list(messages)
        if system:
            request_messages = [{"role": "system", "content": system}] + request_messages

        resp = self.client.chat.completions.create(
            model=self.model,
            messages=request_messages,
            temperature=temperature,
            stop=stop_sequences,
            tools=self._to_openai_tools(tools),
        )
        msg = resp.choices[0].message
        tool_requests = []
        if msg.tool_calls:
            for call in msg.tool_calls:
                tool_requests.append(
                    ToolRequest(
                        id=call.id,
                        name=call.function.name,
                        input=json.loads(call.function.arguments or "{}"),
                    )
                )
        return LLMResponse(
            text=msg.content or "",
            stop_reason="tool_use" if tool_requests else "end_turn",
            tool_requests=tool_requests,
            raw=msg,
        )
