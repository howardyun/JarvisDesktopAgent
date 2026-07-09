"""Clipboard tracking integration point."""


class ClipboardTracker:
    """Tracks clipboard state when permitted."""

    def current_text(self) -> str:
        """Return clipboard text if available."""
        return ""
