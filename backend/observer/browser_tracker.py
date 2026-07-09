"""Browser context tracking integration point."""


class BrowserTracker:
    """Tracks browser URL and page context when permitted."""

    def current_context(self) -> dict[str, str]:
        """Return browser context metadata."""
        return {}
