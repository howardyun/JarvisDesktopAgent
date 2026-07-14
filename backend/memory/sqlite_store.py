"""SQLite storage for screen history and memory records."""

from __future__ import annotations

import logging
import os
import sqlite3
import threading

logger = logging.getLogger("jarvis.memory.sqlite")

DB_PATH = os.path.join(os.path.dirname(__file__), "..", "..", "data", "memory", "jarvis_memory.db")

_write_lock = threading.Lock()


def _resolve_db_path() -> str:
    """Resolve and ensure parent dir exists."""
    path = os.path.abspath(DB_PATH)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    return path


def connect(database_path: str | None = None) -> sqlite3.Connection:
    """Open a SQLite connection with WAL mode."""
    path = database_path or _resolve_db_path()
    conn = sqlite3.connect(path)
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA synchronous=NORMAL")
    return conn


def init_db(database_path: str | None = None) -> None:
    """Initialize database tables (idempotent)."""
    path = database_path or _resolve_db_path()
    with _write_lock:
        conn = sqlite3.connect(path)
        conn.execute("PRAGMA journal_mode=WAL")
        conn.execute("PRAGMA synchronous=NORMAL")
        cursor = conn.cursor()

        # Screen history table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS screen_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                process_name TEXT,
                window_title TEXT,
                ocr_text TEXT
            )
        """)
        cursor.execute(
            "CREATE INDEX IF NOT EXISTS idx_screen_history_ts ON screen_history(timestamp)"
        )

        # Memory records table (for agent memory)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS memory_records (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                kind TEXT NOT NULL,
                key TEXT NOT NULL,
                value TEXT NOT NULL,
                source TEXT DEFAULT 'agent',
                score REAL,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                metadata TEXT DEFAULT '{}'
            )
        """)
        cursor.execute(
            "CREATE INDEX IF NOT EXISTS idx_memory_key ON memory_records(key)"
        )

        conn.commit()
        conn.close()
    logger.info("SQLite database initialized: %s", path)


# ── Screen history CRUD ────────────────────────────────────

def insert_screen_context(process_name: str, window_title: str, ocr_text: str) -> None:
    """Insert a screen history record."""
    if not ocr_text.strip():
        return
    try:
        with _write_lock:
            conn = connect()
            conn.execute(
                "INSERT INTO screen_history (timestamp, process_name, window_title, ocr_text) "
                "VALUES (datetime('now'), ?, ?, ?)",
                (process_name, window_title, ocr_text),
            )
            conn.commit()
            conn.close()
    except Exception:
        logger.exception("Failed to insert screen context")


def get_recent_context(minutes: int = 15) -> list[tuple]:
    """Return recent screen history records within the time window."""
    try:
        conn = connect()
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute(
            "SELECT datetime(timestamp, 'localtime') as ts, process_name, "
            "window_title, ocr_text "
            "FROM screen_history "
            "WHERE timestamp >= datetime('now', ?) "
            "ORDER BY timestamp ASC",
            (f"-{minutes} minutes",),
        )
        rows = cursor.fetchall()
        conn.close()
        return [(r["ts"], r["process_name"], r["window_title"], r["ocr_text"]) for r in rows]
    except Exception:
        logger.exception("Failed to query screen history")
        return []


def prune_old_data(days: int = 7) -> int:
    """Delete records older than N days. Returns deleted count."""
    try:
        with _write_lock:
            conn = connect()
            cursor = conn.cursor()
            cursor.execute(
                "DELETE FROM screen_history WHERE timestamp < datetime('now', ?)",
                (f"-{days} days",),
            )
            deleted = cursor.rowcount
            conn.commit()
            if deleted > 0:
                conn.execute("VACUUM")
            conn.close()
        if deleted > 0:
            logger.info("Pruned %d old screen records (>%d days)", deleted, days)
        return deleted
    except Exception:
        logger.exception("Failed to prune old data")
        return 0


# ── Memory record CRUD ─────────────────────────────────────

def insert_memory(kind: str, key: str, value: str, source: str = "agent", metadata: dict | None = None) -> None:
    """Insert a memory record."""
    import json
    try:
        with _write_lock:
            conn = connect()
            conn.execute(
                "INSERT INTO memory_records (kind, key, value, source, metadata) VALUES (?, ?, ?, ?, ?)",
                (kind, key, value, source, json.dumps(metadata or {}, ensure_ascii=False)),
            )
            conn.commit()
            conn.close()
    except Exception:
        logger.exception("Failed to insert memory")


def search_memory(query: str, limit: int = 10) -> list[dict]:
    """Simple keyword search over memory records."""
    try:
        conn = connect()
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute(
            "SELECT kind, key, value, source, created_at FROM memory_records "
            "WHERE key LIKE ? OR value LIKE ? ORDER BY created_at DESC LIMIT ?",
            (f"%{query}%", f"%{query}%", limit),
        )
        rows = cursor.fetchall()
        conn.close()
        return [dict(r) for r in rows]
    except Exception:
        return []
