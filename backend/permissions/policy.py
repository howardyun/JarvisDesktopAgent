"""Permission policy evaluator."""


class PermissionPolicy:
    """Evaluates whether an action should be allowed."""

    def decide(self, action: str) -> str:
        """Return allow, ask, or deny."""
        return "ask" if action else "deny"
