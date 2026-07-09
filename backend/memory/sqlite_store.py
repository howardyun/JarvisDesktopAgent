"""SQLite storage placeholder."""

import sqlite3


def connect(database_path: str) -> sqlite3.Connection:
    """Open a SQLite connection."""
    return sqlite3.connect(database_path)
