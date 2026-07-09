"""Build context packages for the agent."""


def build_context(screen_text: str = "", active_window: str = "") -> dict[str, str]:
    """Build a minimal context object."""
    return {"screen_text": screen_text, "active_window": active_window}
