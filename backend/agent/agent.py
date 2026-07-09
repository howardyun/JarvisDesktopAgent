"""Jarvis Agent facade.

JarvisAgent is the stable entrypoint used by the backend API. It delegates
execution to an AgentRuntime so the runtime can be LangGraph now and a custom
Jarvis runtime later.
"""

from __future__ import annotations

from collections.abc import Iterator

from backend.agent.runtime import AgentRuntime
from backend.agent.state import AgentEvent, AgentInput, AgentOutput


class JarvisAgent:
    """Stable facade for running agent turns."""

    def __init__(self, runtime: AgentRuntime) -> None:
        self.runtime = runtime

    def run(self, agent_input: AgentInput) -> AgentOutput:
        """Run one complete agent turn."""
        return self.runtime.run(agent_input)

    def stream(self, agent_input: AgentInput) -> Iterator[AgentEvent]:
        """Stream one agent turn as events."""
        return self.runtime.stream(agent_input)

    def resume_with_permission(
        self,
        session_id: str,
        turn_id: str,
        permission_request_id: str,
        approved: bool,
        reason: str | None = None,
    ) -> AgentOutput:
        """Resume a paused turn after the user answers a permission request."""
        return self.runtime.resume_with_permission(
            session_id=session_id,
            turn_id=turn_id,
            permission_request_id=permission_request_id,
            approved=approved,
            reason=reason,
        )