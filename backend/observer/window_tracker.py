"""Cross-platform active window metadata via pywinctl.

Works on Windows (Win32), macOS (Quartz/Cocoa), and Linux (X11/Wayland).
"""

from __future__ import annotations

import logging

logger = logging.getLogger("jarvis.observer.window")


class WindowTracker:
    """Tracks foreground window metadata using pywinctl."""

    def current_window(self) -> dict[str, str]:
        """Return the active window's title and process name."""
        try:
            import pywinctl as pwc
            win = pwc.getActiveWindow()
            if win is None:
                return {"window_title": "", "process_name": "unknown"}

            title = win.title or ""
            app_name = ""
            try:
                app_name = win.getAppName()
            except Exception:
                pass

            return {
                "window_title": title,
                "process_name": app_name or "unknown",
            }
        except Exception:
            return {"window_title": "", "process_name": "unknown"}
