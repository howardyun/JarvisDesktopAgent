"""Security utility helpers."""

from pathlib import Path


def is_within_path(path: str, root: str) -> bool:
    """Return whether path resolves inside root."""
    resolved_path = Path(path).resolve()
    resolved_root = Path(root).resolve()
    return resolved_path == resolved_root or resolved_root in resolved_path.parents
