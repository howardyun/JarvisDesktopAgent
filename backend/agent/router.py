"""Route user intents to tools or agent flows."""


class Router:
    """Simple intent router placeholder."""

    def route(self, message: str) -> str:
        """Return a route name for a message."""
        return "chat" if message else "idle"
