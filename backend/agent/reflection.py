"""Agent reflection module.

Reflection summarizes a finished turn and extracts memory write candidates.
It does not directly write to the database.
"""

from __future__ import annotations

import json
from typing import Any, Protocol

from backend.agent.llmclient import LlmClient
from backend.agent.prompts import REFLECTION_SYSTEM_PROMPT
from backend.agent.state import AgentState, MemoryWriteState, utc_now




class LlmReflection:
    """Reflect on a completed agent turn with an LLM."""

    def __init__(self, llm_client: LlmClient, max_memories: int = 5) -> None:
        self.llm_client = llm_client
        self.max_memories = max_memories

    def reflect(self, state: AgentState) -> AgentState:
        """Add turn summary and memory candidates to state."""
        try:
            raw_response = self.llm_client.complete(
                messages=[
                    {"role": "system", "content": REFLECTION_SYSTEM_PROMPT},
                    {"role": "user", "content": self._build_reflection_prompt(state)},
                ],
                temperature=0.2,
            )
            result = self._parse_reflection(raw_response)
        except Exception as exc:
            result = {
                "summary": self._fallback_summary(state),
                "memories": [],
                "error": str(exc),
            }

        state.metadata["turn_summary"] = result.get("summary") or self._fallback_summary(state)

        memory_items = result.get("memories", [])
        if isinstance(memory_items, list):
            for item in memory_items[: self.max_memories]:
                memory = self._to_memory_write(item)
                if memory is not None:
                    state.memory_writes.append(memory)

        state.updated_at = utc_now()
        return state

    def _build_reflection_prompt(self, state: AgentState) -> str:
        payload = {
            "session_id": state.session_id,
            "turn_id": state.turn_id,
            "user_message": state.user_message,
            "final_response": state.final_response,
            "status": state.status.value,
            "error": state.error.model_dump(mode="json") if state.error else None,
            "plan": [step.model_dump(mode="json") for step in state.plan],
            "tool_calls": [
                tool_call.model_dump(mode="json")
                for tool_call in state.tool_calls
            ],
            "context": state.context.model_dump(mode="json") if state.context else None,
        }

        return json.dumps(payload, ensure_ascii=False, indent=2)

    def _parse_reflection(self, raw_response: str) -> dict[str, Any]:
        data = self._loads_json(raw_response)
        if not isinstance(data, dict):
            return {"summary": "", "memories": []}
        return data

    def _to_memory_write(self, item: Any) -> MemoryWriteState | None:
        if not isinstance(item, dict):
            return None

        kind = str(item.get("kind", "")).strip()
        key = str(item.get("key", "")).strip()
        value = str(item.get("value", "")).strip()

        if not kind or not key or not value:
            return None

        return MemoryWriteState(
            kind=kind,
            key=key,
            value=value,
            source="reflection",
            metadata={
                "reason": item.get("reason"),
            },
        )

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

    def _fallback_summary(self, state: AgentState) -> str:
        if state.final_response:
            return f"User asked: {state.user_message}. Agent answered: {state.final_response}"
        return f"User asked: {state.user_message}."