"""DXGI-based screen capture via BetterCam.

Captures desktop frames at high speed using the Windows Desktop Duplication API.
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
    """Captures desktop screenshots via DXGI Desktop Duplication (BetterCam)."""

    def __init__(
        self,
        frame_buffer: deque,
        stop_event: threading.Event,
        target_fps: int = 30,
        monitor_index: int = 0,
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
        self._thread = threading.Thread(target=self._run, name="CaptureThread", daemon=True)
        self._thread.start()

    def join(self, timeout: float | None = None) -> None:
        if self._thread:
            self._thread.join(timeout)

    def capture(self) -> np.ndarray | None:
        """Synchronous single-frame capture for agent use."""
        try:
            import bettercam
            camera = bettercam.create(device_idx=self._monitor_index, max_buffer_len=4)
            frame = camera.grab()
            camera.stop()
            return frame
        except Exception:
            logger.exception("Single capture failed")
            return None

    def _run(self) -> None:
        import bettercam

        camera = None
        frame_count = 0
        last_report = time.time()
        target_interval = 1.0 / max(self._target_fps, 1)

        try:
            camera = bettercam.create(
                device_idx=self._monitor_index,
                max_buffer_len=64,
            )
            logger.info(
                "BetterCam ready: monitor=%d target_fps=%d",
                self._monitor_index, self._target_fps,
            )

            while not self._stop_event.is_set():
                loop_start = time.perf_counter()
                frame = camera.grab()
                if frame is None:
                    time.sleep(0.001)
                    continue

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
        finally:
            if camera:
                try:
                    camera.stop()
                except Exception:
                    pass

    def _resize(self, frame: np.ndarray) -> np.ndarray:
        h, w = frame.shape[:2]
        if self._max_dimension > 0 and max(h, w) > self._max_dimension:
            scale = self._max_dimension / max(h, w)
            new_w, new_h = int(w * scale), int(h * scale)
            return cv2.resize(frame, (new_w, new_h), interpolation=cv2.INTER_LINEAR)
        return frame
