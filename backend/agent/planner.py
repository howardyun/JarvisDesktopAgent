"""Planning utilities for agent tasks."""


class Planner:
    """Produces a simple task plan."""

    def plan(self, goal: str) -> list[str]:
        """Return an initial plan for a goal."""
        return [goal]
