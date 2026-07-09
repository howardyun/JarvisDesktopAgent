"""LLM-based agent planner.

The planner only creates plan steps. It does not execute tools, request
permissions, or write memory.
"""

from __future__ import annotations

import json
from typing import Any, Protocol
from uuid import uuid4

from backend.agent.llmclient import LlmClient
from backend.agent.prompts import PLANNER_SYSTEM_PROMPT
from backend.agent.state import AgentState, AgentStatus, PlanStep, utc_now





class LlmPlanner:
    """Create plan steps with an LLM."""

    def __init__(
        self,
        llm_client: LlmClient,
        available_tools: list[dict[str, Any]] | None = None,
        max_steps: int = 5,
    ) -> None:
        self.llm_client = llm_client
        self.available_tools = available_tools or []
        self.max_steps = max_steps

    def plan(self, state: AgentState) -> AgentState:
        """Fill state.plan using the LLM."""
        state.status = AgentStatus.PLANNING

        if state.plan:
            return state

        try:
            raw_response = self.llm_client.complete(
                messages=[
                    {"role": "system", "content": PLANNER_SYSTEM_PROMPT},
                    {"role": "user", "content": self._build_planner_prompt(state)},
                ],
                temperature=0.2,
            )
            step_items = self._parse_plan(raw_response)
        except Exception as exc:
            step_items = [
                {
                    "description": self._fallback_description(state),
                    "tool_name": None,
                    "reason": f"Fallback plan because planner failed: {exc}",
                }
            ]

        if not step_items:
            step_items = [
                {
                    "description": self._fallback_description(state),
                    "tool_name": None,
                    "reason": "Fallback plan because planner returned no steps.",
                }
            ]

        state.plan = [
            PlanStep(
                id=self._new_id("step"),
                description=item["description"],
                tool_name=item.get("tool_name"),
                reason=item.get("reason"),
            )
            for item in step_items[: self.max_steps]
        ]
        state.updated_at = utc_now()
        return state

    def _build_planner_prompt(self, state: AgentState) -> str:
        context = state.context
        observation = state.observation

        payload = {
            "user_message": state.user_message,
            "context": {
                "summary": context.summary if context else "",
                "visible_text": context.visible_text if context else "",
                "active_window": context.active_window if context else None,
                "active_app_name": context.active_app_name if context else None,
                "browser_url": context.browser_url if context else None,
            },
            "observation": {
                "frame_id": observation.frame_id if observation else None,
                "active_window_title": observation.active_window_title if observation else None,
                "active_app_name": observation.active_app_name if observation else None,
                "ocr_text": observation.ocr_text if observation else "",
                "browser_url": observation.browser_url if observation else None,
            },
            "available_tools": self.available_tools,
        }

        return json.dumps(payload, ensure_ascii=False, indent=2)

    def _parse_plan(self, raw_response: str) -> list[dict[str, Any]]:
        data = self._loads_json(raw_response)

        if isinstance(data, list):
            raw_steps = data
        elif isinstance(data, dict):
            raw_steps = data.get("steps", [])
        else:
            return []

        steps: list[dict[str, Any]] = []

        for item in raw_steps:
            if not isinstance(item, dict):
                continue

            description = str(item.get("description", "")).strip()
            if not description:
                continue

            tool_name = item.get("tool_name")
            if tool_name == "":
                tool_name = None

            reason = item.get("reason")
            if reason is not None:
                reason = str(reason).strip() or None

            steps.append(
                {
                    "description": description,
                    "tool_name": tool_name,
                    "reason": reason,
                }
            )

        return steps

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

        array_start = text.find("[")
        array_end = text.rfind("]")

        candidates: list[tuple[int, str]] = []

        if object_start != -1 and object_end != -1 and object_end > object_start:
            candidates.append((object_start, text[object_start : object_end + 1]))

        if array_start != -1 and array_end != -1 and array_end > array_start:
            candidates.append((array_start, text[array_start : array_end + 1]))

        if not candidates:
            raise ValueError("LLM response does not contain JSON.")

        candidates.sort(key=lambda item: item[0])
        return candidates[0][1]

    def _fallback_description(self, state: AgentState) -> str:
        message = state.user_message.strip()
        if not message:
            return "Respond to the empty user request."
        return f"Respond to user request: {message}"

    def _new_id(self, prefix: str) -> str:
        return f"{prefix}_{uuid4().hex}"