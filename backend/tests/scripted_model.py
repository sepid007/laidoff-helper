from __future__ import annotations

from collections.abc import Callable
from typing import Any

from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import AIMessage, BaseMessage
from langchain_core.outputs import ChatGeneration, ChatResult
from pydantic import Field


Call = dict[str, Any] | Callable[[list[BaseMessage]], dict[str, Any]]


class ScriptedChatModel(BaseChatModel):
    script: list[Call] = Field(default_factory=list)
    errors: dict[int, Exception] = Field(default_factory=dict)
    calls: list[list[BaseMessage]] = Field(default_factory=list)
    turn: int = 0

    @property
    def _llm_type(self) -> str:
        return "scripted"

    def bind_tools(self, tools: Any, **_kwargs: Any) -> ScriptedChatModel:
        return self

    def _generate(self, messages: list[BaseMessage], stop: Any = None, run_manager: Any = None, **_kwargs: Any) -> ChatResult:
        self.calls.append(list(messages))
        index = self.turn
        self.turn += 1
        if index in self.errors:
            raise self.errors[index]
        if index >= len(self.script):
            step = {"name": "finish", "args": {"reason": "The script ended."}}
        else:
            raw = self.script[index]
            step = raw(messages) if callable(raw) else raw
        message = AIMessage(
            content="",
            tool_calls=[
                {
                    "name": step["name"],
                    "args": step.get("args") or {},
                    "id": f"call-{index}",
                    "type": "tool_call",
                }
            ],
        )
        return ChatResult(generations=[ChatGeneration(message=message)])
