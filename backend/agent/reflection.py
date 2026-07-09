"""Reflection hooks for completed agent turns."""


def summarize_turn(message: str, response: str) -> str:
    """Create a compact turn summary."""
    return f"user={message!r}; assistant={response!r}"
