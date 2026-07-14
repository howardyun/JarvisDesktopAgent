"""Active window metadata via Windows API."""

from __future__ import annotations

import ctypes
import logging
from ctypes import wintypes

logger = logging.getLogger("jarvis.observer.window")

_user32 = ctypes.windll.user32
_kernel32 = ctypes.windll.kernel32


class WindowTracker:
    """Tracks foreground window metadata using Windows API."""

    def current_window(self) -> dict[str, str]:
        """Return the active window's title and process name."""
        try:
            hwnd = _user32.GetForegroundWindow()
            length = _user32.GetWindowTextLengthW(hwnd)
            title_buf = ctypes.create_unicode_buffer(length + 1)
            _user32.GetWindowTextW(hwnd, title_buf, length + 1)
            title = title_buf.value or ""

            pid = wintypes.DWORD()
            _user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))

            process_name = "unknown"
            if pid.value:
                h_process = _kernel32.OpenProcess(0x0400 | 0x0010, False, pid.value)
                if h_process:
                    exe_buf = ctypes.create_unicode_buffer(260)
                    exe_len = wintypes.DWORD(260)
                    if _kernel32.QueryFullProcessImageNameW(h_process, 0, exe_buf, ctypes.byref(exe_len)):
                        process_name = exe_buf.value.rsplit("\\", 1)[-1]
                    _kernel32.CloseHandle(h_process)

            return {"window_title": title, "process_name": process_name}
        except Exception:
            return {"window_title": "", "process_name": "unknown"}
