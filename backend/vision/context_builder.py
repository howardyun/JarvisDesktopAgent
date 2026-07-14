"""Build context packages for the agent, including screen history timeline."""

from __future__ import annotations

MAX_OCR_CHARS = 3000
MAX_HISTORY_RECORDS = 30
DEFAULT_WINDOW_MINUTES = 15


def build_context(
    screen_text: str = "",
    active_window: str = "",
    history_minutes: int = DEFAULT_WINDOW_MINUTES,
) -> dict[str, str]:
    """Build a context dict with live OCR text, window info, and activity timeline."""

    timeline = _build_timeline(history_minutes)
    ocr_text = screen_text[:MAX_OCR_CHARS] if screen_text else "No screen content captured yet."

    return {
        "screen_text": ocr_text,
        "active_window": active_window or "unknown",
        "timeline": timeline,
    }


def build_system_prompt(
    screen_text: str = "",
    active_window: str = "",
    history_minutes: int = DEFAULT_WINDOW_MINUTES,
) -> str:
    """Build a complete system prompt with screen context + timeline."""

    context = build_context(screen_text, active_window, history_minutes)

    return f"""You are Jarvis, a personal digital twin assistant that can see the user's computer screen through real-time OCR and has access to their screen activity timeline.

=== CURRENT SCREEN CONTENT (Live OCR) ===
{context['screen_text']}
=== END CURRENT SCREEN ===

Active window: {context['active_window']}

=== SCREEN ACTIVITY TIMELINE (past {history_minutes} minutes) ===
{context['timeline']}
=== END TIMELINE ===

Guidelines:
- If the user asks about what's on their screen, use the CURRENT SCREEN CONTENT section.
- If the user asks "what was I doing", "recall", "remember", "history" — use the TIMELINE section.
- Connect the current screen with past activity when relevant.
- Use Chinese to respond if the user writes in Chinese. Keep answers concise."""


def _build_timeline(minutes: int = DEFAULT_WINDOW_MINUTES) -> str:
    """Fetch recent screen history from SQLite and format as a timeline."""
    try:
        from backend.memory.sqlite_store import get_recent_context
        records = get_recent_context(minutes=minutes)
    except Exception:
        return "No screen activity recorded."

    if not records:
        return "No screen activity recorded in the past period."

    records = records[-MAX_HISTORY_RECORDS:]
    lines: list[str] = []
    for ts, proc, title, text in records:
        title_str = f" - {title}" if title else ""
        truncated = text[:300] + "..." if len(text) > 300 else text
        lines.append(f"[{ts}] [{proc}{title_str}]\n  {truncated}")

    return "\n---\n".join(lines)
