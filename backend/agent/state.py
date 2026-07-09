"""Shared agent state definitions."""

from dataclasses import dataclass, field


@dataclass
class AgentState:
    """Minimal state carried through an agent turn."""

    messages: list[dict[str, str]] = field(default_factory=list)
    active_task: str | None = None
