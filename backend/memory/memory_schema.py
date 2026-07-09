"""Memory schema definitions."""

from dataclasses import dataclass


@dataclass
class MemoryRecord:
    """One memory item."""

    key: str
    value: str
    source: str = "user"
