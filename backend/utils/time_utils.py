"""Time utility helpers."""

from datetime import UTC, datetime


def utc_now_iso() -> str:
    """Return the current UTC time in ISO format."""
    return datetime.now(UTC).isoformat()
