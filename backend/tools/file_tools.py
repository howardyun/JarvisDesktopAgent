"""Filesystem tool placeholders."""

from pathlib import Path


def read_text(path: str) -> str:
    """Read text from a path."""
    return Path(path).read_text(encoding="utf-8")
