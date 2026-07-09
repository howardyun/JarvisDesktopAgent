"""Agent graph runtime implementation."""

from __future__ import annotations

import json
from typing import Any, Protocol
from uuid import uuid4

from backend.agent.llmclient import LlmClient
from backend.agent.planner import LlmPlanner
from backend.agent.prompts import ANSWER_SYSTEM_PROMPT
from backend.agent.reflection import LlmReflection
from backend.agent.router import LlmRouter
from backend.agent.runtime import AgentRuntime
from backend.agent.state import (
    AgentInput,
    AgentMessage,
    AgentOutput,
    AgentState,
    AgentStatus,
    ErrorState,
    MessageRole,
    PermissionStatus,
    ToolCallStatus,
    utc_now,
)


class AgentGraphRuntime(AgentRuntime):
    """Small executable graph for one agent turn."""

    def __init__(
        self,
        planner: LlmPlanner,
        router: LlmRouter,
        llm_client: LlmClient | None = None,
        reflection: LlmReflection | None = None,
    ) -> None:
        self.planner = planner
        self.router = router
        self.llm_client = llm_client
        self.reflection = reflection
        self._states: dict[tuple[str, str], AgentState] = {}

    def run(self, agent_input: AgentInput) -> AgentOutput:
        state = self._create_state(agent_input)

        try:
            state = self.planner.plan(state)
            self._save_state(state)

            state = self.router.route(state)
            self._save_state(state)

            if state.status == AgentStatus.EXECUTING_TOOL:
                state = self._mark_tools_not_connected(state)

            if state.status not in {
                AgentStatus.WAITING_PERMISSION,
                AgentStatus.COMPLETED,
                AgentStatus.FAILED,
                AgentStatus.CANCELLED,
            }:
                state = self._respond(state)

            if state.status == AgentStatus.COMPLETED and self.reflection is not None:
                state = self.reflection.reflect(state)

        except Exception as exc:
            state.status = AgentStatus.FAILED
            state.error = ErrorState(
                code="agent_runtime_error",
                message=str(exc),
            )

        self._save_state(state)
        return self._to_output(state)

    def resume_with_permission(
        self,
        session_id: str,
        turn_id: str,
        permission_request_id: str,
        approved: bool,
        reason: str | None = None,
    ) -> AgentOutput:
        state = self._states.get((session_id, turn_id))
        if state is None:
            return AgentOutput(
                session_id=session_id,
                turn_id=turn_id,
                status=AgentStatus.FAILED,
                error=ErrorState(
                    code="state_not_found",
                    message="Agent state was not found.",
                ),
            )

        permission = state.pending_permission
        if permission is None or permission.id != permission_request_id:
            state.status = AgentStatus.FAILED
            state.error = ErrorState(
                code="permission_not_found",
                message="Permission request was not found on this turn.",
            )
            return self._to_output(state)

        permission.status = PermissionStatus.APPROVED if approved else PermissionStatus.DENIED
        permission.resolved_at = utc_now()
        state.metadata["permission_decision_reason"] = reason

        if not approved:
            state.status = AgentStatus.COMPLETED
            state.final_response = "操作已取消。"
        else:
            state.status = AgentStatus.RESPONDING
            state = self._respond(state)

        self._save_state(state)
        return self._to_output(state)

    def get_state(self, session_id: str, turn_id: str) -> AgentState | None:
        return self._states.get((session_id, turn_id))

    def _create_state(self, agent_input: AgentInput) -> AgentState:
        turn_id = agent_input.turn_id or self._new_id("turn")
        state = AgentState(
            session_id=agent_input.session_id,
            turn_id=turn_id,
            user_message=agent_input.message,
            observation=agent_input.observation,
            context=agent_input.context,
            metadata=dict(agent_input.metadata),
        )
        state.messages.append(
            AgentMessage(
                id=self._new_id("msg"),
                role=MessageRole.USER,
                content=agent_input.message,
            )
        )
        return state

    def _respond(self, state: AgentState) -> AgentState:
        state.status = AgentStatus.RESPONDING

        if self.llm_client is None:
            response = self._fallback_response(state)
        else:
            response = self.llm_client.complete(
                messages=[
                    {"role": "system", "content": ANSWER_SYSTEM_PROMPT},
                    {"role": "user", "content": self._build_answer_prompt(state)},
                ],
                temperature=0.2,
            ).strip()

        state.final_response = response
        state.messages.append(
            AgentMessage(
                id=self._new_id("msg"),
                role=MessageRole.ASSISTANT,
                content=response,
            )
        )
        state.status = AgentStatus.COMPLETED
        state.updated_at = utc_now()
        return state

    def _mark_tools_not_connected(self, state: AgentState) -> AgentState:
        for tool_call in state.tool_calls:
            if tool_call.status == ToolCallStatus.PENDING:
                tool_call.status = ToolCallStatus.FAILED
                tool_call.error = "Tool execution is not connected yet."
                tool_call.updated_at = utc_now()

        state.status = AgentStatus.RESPONDING
        state.updated_at = utc_now()
        return state

    def _build_answer_prompt(self, state: AgentState) -> str:
        payload: dict[str, Any] = {
            "user_message": state.user_message,
            "plan": [step.model_dump(mode="json") for step in state.plan],
            "tool_calls": [call.model_dump(mode="json") for call in state.tool_calls],
            "context": state.context.model_dump(mode="json") if state.context else None,
            "observation": state.observation.model_dump(mode="json") if state.observation else None,
        }
        return json.dumps(payload, ensure_ascii=False, indent=2)

    def _fallback_response(self, state: AgentState) -> str:
        if state.context and state.context.summary:
            return f"{state.context.summary}\n\n我收到了你的请求：{state.user_message}"
        return f"我收到了你的请求：{state.user_message}"

    def _to_output(self, state: AgentState) -> AgentOutput:
        return AgentOutput(
            session_id=state.session_id,
            turn_id=state.turn_id,
            status=state.status,
            response=state.final_response,
            tool_calls=state.tool_calls,
            pending_permission=state.pending_permission,
            error=state.error,
            metadata={
                "turn_summary": state.metadata.get("turn_summary"),
            },
        )

    def _save_state(self, state: AgentState) -> None:
        self._states[(state.session_id, state.turn_id)] = state.model_copy(deep=True)

    def _new_id(self, prefix: str) -> str:
        return f"{prefix}_{uuid4().hex}"