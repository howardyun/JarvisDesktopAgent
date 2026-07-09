"""LLM-based agent router.

The router decides the next action from the current AgentState. It does not
execute tools or mutate external systems.
"""

from __future__ import annotations

import json
from typing import Any, Protocol

from backend.agent.llmclient import LlmClient
from backend.agent.prompts import ROUTER_SYSTEM_PROMPT
from backend.agent.state import AgentState, AgentStatus, ToolCallState, utc_now


class LlmRouter:
    def __init__(
        self,
        llm_client: LlmClient,
        available_tools: list[dict[str, Any]] | None = None,
    ) -> None:
        self.llm_client = llm_client
        self.available_tools = available_tools or []

    def route(self, state: AgentState) -> AgentState:
        state.status = AgentStatus.PLANNING

        raw_response = self.llm_client.complete(
            messages=[
                {"role": "system", "content": ROUTER_SYSTEM_PROMPT},
                {"role": "user", "content": self._build_router_prompt(state)},
            ],
            temperature=0.0,
        )

        decision = self._parse_decision(raw_response)
        state.metadata["route_decision"] = decision

        if decision["decision"] == "use_tool":
            tool_name = decision.get("tool_name")
            if tool_name:
                state.tool_calls.append(
                    ToolCallState(
                        id=f"tool_{len(state.tool_calls) + 1}",
                        tool_name=tool_name,
                        arguments=decision.get("arguments", {}),
                    )
                )
                state.status = AgentStatus.EXECUTING_TOOL

        elif decision["decision"] == "request_permission":
            state.status = AgentStatus.WAITING_PERMISSION

        elif decision["decision"] == "stop":
            state.status = AgentStatus.COMPLETED

        else:
            state.status = AgentStatus.RESPONDING

        state.updated_at = utc_now()
        return state

    def _build_router_prompt(self, state: AgentState) -> str:
        current_step = None
        if state.plan and 0 <= state.current_step_index < len(state.plan):
            current_step = state.plan[state.current_step_index].model_dump(mode="json")

        payload = {
            "user_message": state.user_message,
            "status": state.status.value,
            "current_step": current_step,
            "plan": [step.model_dump(mode="json") for step in state.plan],
            "context": state.context.model_dump(mode="json") if state.context else None,
            "observation": (
                state.observation.model_dump(mode="json")
                if state.observation
                else None
            ),
            "tool_calls": [
                tool_call.model_dump(mode="json")
                for tool_call in state.tool_calls
            ],
            "available_tools": self.available_tools,
        }

        return json.dumps(payload, ensure_ascii=False, indent=2)

    def _parse_decision(self, raw_response: str) -> dict[str, Any]:
        data = self._loads_json(raw_response)

        if not isinstance(data, dict):
            return self._fallback_decision("Router returned non-object JSON.")

        decision = str(data.get("decision", "answer")).strip()

        if decision not in {"answer", "use_tool", "request_permission", "stop"}:
            decision = "answer"

        arguments = data.get("arguments", {})
        if not isinstance(arguments, dict):
            arguments = {}

        return {
            "decision": decision,
            "tool_name": data.get("tool_name"),
            "arguments": arguments,
            "reason": data.get("reason"),
        }

    def _loads_json(self, text: str) -> Any:
        cleaned = self._strip_code_fence(text)

        try:
            return json.loads(cleaned)
        except json.JSONDecodeError:
            pass

        json_text = self._extract_json_like_text(cleaned)
        return json.loads(json_text)

    def _strip_code_fence(self, text: str) -> str:
        stripped = text.strip()

        if not stripped.startswith("```"):
            return stripped

        lines = stripped.splitlines()

        if lines and lines[0].startswith("```"):
            lines = lines[1:]

        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]

        return "\n".join(lines).strip()

    def _extract_json_like_text(self, text: str) -> str:
        object_start = text.find("{")
        object_end = text.rfind("}")

        if object_start == -1 or object_end == -1 or object_end <= object_start:
            raise ValueError("LLM response does not contain JSON object.")

        return text[object_start : object_end + 1]

    def _fallback_decision(self, reason: str) -> dict[str, Any]:
        return {
            "decision": "answer",
            "tool_name": None,
            "arguments": {},
            "reason": reason,
        }