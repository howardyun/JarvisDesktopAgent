"""User memory helpers."""


class UserMemory:
    """Stores user preferences and stable facts."""

    def remember(self, key: str, value: str) -> dict[str, str]:
        """Record a user memory."""
        return {"key": key, "value": value}
