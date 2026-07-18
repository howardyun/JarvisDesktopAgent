"""Cross-platform screen capture via MSS.

Captures desktop frames using the MSS library, which wraps platform-native
APIs: X11/XCB (Linux), Quartz/CoreGraphics (macOS), and GDI (Windows).

All frames are converted to BGR numpy arrays for downstream OpenCV / OCR use.
"""

from __future__ import annotations

import threading
import time
import logging
from collections import deque

import cv2
import numpy as np

logger = logging.getLogger("jarvis.observer.capture")


class ScreenCapture:
    """Captures desktop screenshots via MSS (cross-platform)."""

    def __init__(
        self,
        frame_buffer: deque,
        stop_event: threading.Event,
        target_fps: int = 20,
        monitor_index: int = 1,
        max_dimension: int = 1920,
    ) -> None:
        self._frame_buffer = frame_buffer
        self._stop_event = stop_event
        self._target_fps = target_fps
        self._monitor_index = monitor_index
        self._max_dimension = max_dimension
        self._thread: threading.Thread | None = None
        self._fps: float = 0.0

    @property
    def fps(self) -> float:
        return self._fps

    def start(self) -> None:
        self._thread = threading.Thread(
            target=self._run, name="CaptureThread", daemon=True
        )
        self._thread.start()

    def join(self, timeout: float | None = None) -> None:
        if self._thread:
            self._thread.join(timeout)

    def capture(self) -> np.ndarray | None:
        """Synchronous single-frame capture."""
        try:
            import mss
            with mss.mss() as sct:
                raw = sct.grab(sct.monitors[self._monitor_index])
                frame = np.array(raw)
                frame = cv2.cvtColor(frame, cv2.COLOR_BGRA2BGR)
                return self._resize(frame)
        except Exception:
            logger.exception("Single capture failed")
            return None

    def _run(self) -> None:
        import mss

        target_interval = 1.0 / max(self._target_fps, 1)
        frame_count = 0
        last_report = time.time()

        try:
            with mss.mss() as sct:
                monitor = sct.monitors[self._monitor_index]
                logger.info(
                    "MSS ready: monitor=%d (%dx%d) target_fps=%d",
                    self._monitor_index,
                    monitor["width"],
                    monitor["height"],
                    self._target_fps,
                )

                while not self._stop_event.is_set():
                    loop_start = time.perf_counter()
                    raw = sct.grab(monitor)
                    frame = np.array(raw)
                    frame = cv2.cvtColor(frame, cv2.COLOR_BGRA2BGR)
                    frame = self._resize(frame)

                    self._frame_buffer.append({
                        "image": frame,
                        "timestamp": time.time(),
                        "shape": frame.shape,
                    })
                    frame_count += 1

                    now = time.time()
                    elapsed = now - last_report
                    if elapsed >= 2.0:
                        self._fps = frame_count / elapsed
                        frame_count = 0
                        last_report = now

                    work_time = time.perf_counter() - loop_start
                    sleep_time = target_interval - work_time
                    if sleep_time > 0:
                        time.sleep(sleep_time)

        except Exception:
            logger.exception("CaptureThread exited abnormally")

    def _resize(self, frame: np.ndarray) -> np.ndarray:
        h, w = frame.shape[:2]
        if self._max_dimension > 0 and max(h, w) > self._max_dimension:
            scale = self._max_dimension / max(h, w)
            new_w, new_h = int(w * scale), int(h * scale)
            return cv2.resize(frame, (new_w, new_h), interpolation=cv2.INTER_LINEAR)
        return frame
