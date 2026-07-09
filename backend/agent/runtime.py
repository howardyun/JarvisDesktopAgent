"""Agent runtime boundary.

A runtime executes AgentInput and returns AgentOutput. It may be backed by
LangGraph now, and later by a custom Jarvis runtime.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Iterator

from backend.agent.state import (
    AgentEvent,
    AgentEventType,
    AgentInput,
    AgentOutput,
)


class AgentRuntime(ABC):
    """Execution engine interface used by JarvisAgent."""

    @abstractmethod
    def run(self, agent_input: AgentInput) -> AgentOutput:
        """Run one complete agent turn."""
        raise NotImplementedError

    def stream(self, agent_input: AgentInput) -> Iterator[AgentEvent]:
        """Stream one agent turn.

        The default implementation is not token-streaming. It runs the turn
        synchronously and emits one final event. LangGraphRuntime can override
        this later for real streaming.
        """
        output = self.run(agent_input)
        yield self._event_from_output(output)

    @abstractmethod
    def resume_with_permission(
        self,
        session_id: str,
        turn_id: str,
        permission_request_id: str,
        approved: bool,
        reason: str | None = None,
    ) -> AgentOutput:
        """Resume a paused turn after a permission decision."""
        raise NotImplementedError

    def _event_from_output(self, output: AgentOutput) -> AgentEvent:
        if output.error is not None:
            return AgentEvent(
                type=AgentEventType.ERROR,
                session_id=output.session_id,
                turn_id=output.turn_id,
                payload={
                    "status": output.status.value,
                    "error": output.error.model_dump(mode="json"),
                },
            )

        if output.pending_permission is not None:
            return AgentEvent(
                type=AgentEventType.PERMISSION_REQUIRED,
                session_id=output.session_id,
                turn_id=output.turn_id,
                payload={
                    "status": output.status.value,
                    "permission": output.pending_permission.model_dump(mode="json"),
                },
            )

        return AgentEvent(
            type=AgentEventType.MESSAGE_COMPLETED,
            session_id=output.session_id,
            turn_id=output.turn_id,
            payload={
                "status": output.status.value,
                "response": output.response,
                "tool_calls": [
                    tool_call.model_dump(mode="json")
                    for tool_call in output.tool_calls
                ],
            },
        )