"""Image utility helpers."""

from pathlib import Path


def image_exists(path: str) -> bool:
    """Return whether an image path exists."""
    return Path(path).is_file()
