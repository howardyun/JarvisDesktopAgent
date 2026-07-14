"""Observer orchestrator — runs capture + OCR pipeline in background threads.

The Demo Agent plumbing: a CaptureThread and a ProcessingThread share a ring
buffer and push OCR frames to a WebSocket relay.  This module provides a
single-process version that hooks into the JarvisDesktopAgent architecture.
"""

from __future__ import annotations

import asyncio
import json
import logging
import queue
import threading
import time
from collections import deque
from difflib import SequenceMatcher

from backend.observer.screen_buffer import ScreenBuffer, ScreenFrame
from backend.observer.screen_capture import ScreenCapture
from backend.observer.ocr_extractor import OcrExtractor
from backend.observer.window_tracker import WindowTracker

logger = logging.getLogger("jarvis.observer")

# Jarvis self-window detection keywords
_SELF_WINDOW_KEYWORDS = [
    "Jarvis", "localhost:5173", "127.0.0.1:8765",
    "Jarvis Backend", "Jarvis AI Agent",
]


class ObserverOrchestrator:
    """Runs the screen capture + OCR pipeline in a background thread.

    Frames flow:  CaptureThread → frame_buffer (deque[2]) → OCR → WebSocket relay.

    A reference WebSocket connection is maintained so OCR results are pushed to
    the backend server, which broadcasts them to frontend clients and caches
    the latest screen context for LLM use.
    """

    def __init__(
        self,
        target_fps: int = 30,
        max_dimension: int = 1920,
        ocr_min_confidence: float = 0.5,
        backend_ws_url: str = "ws://127.0.0.1:8765/ws/agent",
        max_buffer_frames: int = 2,
    ) -> None:
        self._frame_buffer: deque = deque(maxlen=max_buffer_frames)
        self._stop_event = threading.Event()
        self._thread: threading.Thread | None = None

        self._capture = ScreenCapture(
            frame_buffer=self._frame_buffer,
            stop_event=self._stop_event,
            target_fps=target_fps,
            max_dimension=max_dimension,
        )
        self._ocr = OcrExtractor(min_confidence=ocr_min_confidence)
        self._window = WindowTracker()
        self._screen_buffer = ScreenBuffer()
        self._backend_ws_url = backend_ws_url

        # Stats
        self._ocr_latency_ms: float = 0.0
        self._last_saved_text: str = ""

    @property
    def ocr_latency(self) -> float:
        return self._ocr_latency_ms

    @property
    def fps(self) -> float:
        return self._capture.fps

    def start(self) -> None:
        self._ocr.load()
        self._capture.start()
        self._thread = threading.Thread(target=self._run, name="ObserverThread", daemon=True)
        self._thread.start()
        logger.info("Observer orchestrator started")

    def stop(self) -> None:
        self._stop_event.set()

    def join(self, timeout: float | None = None) -> None:
        self._capture.join(timeout=0.5)
        if self._thread:
            self._thread.join(timeout)

    # ── Background loop ─────────────────────────────────────

    def _run(self) -> None:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            loop.run_until_complete(self._async_run())
        except Exception:
            logger.exception("Observer orchestrator exited abnormally")
        finally:
            loop.close()

    async def _async_run(self) -> None:
        import websockets

        ws = None
        while not self._stop_event.is_set():
            if ws is None:
                try:
                    ws = await asyncio.wait_for(
                        websockets.connect(self._backend_ws_url, ping_interval=10, ping_timeout=5),
                        timeout=5.0,
                    )
                    logger.info("Observer WS connected: %s", self._backend_ws_url)
                except Exception:
                    await asyncio.sleep(3.0)
                    continue

            try:
                await self._tick(ws)
            except Exception:
                ws = None
                await asyncio.sleep(3.0)

    async def _tick(self, ws) -> None:
        if not self._frame_buffer:
            await asyncio.sleep(0.01)
            return

        latest = self._frame_buffer[-1]
        frame = latest["image"]

        t0 = time.perf_counter()
        text_blocks = self._ocr.extract(frame)
        self._ocr_latency_ms = (time.perf_counter() - t0) * 1000

        window_info = self._window.current_window()
        full_text = "\n".join(b.get("text", "") for b in text_blocks)

        # Write to DB (deduplicated, self-filtered)
        if full_text and not self._is_self(window_info.get("window_title", "")):
            if self._should_save(full_text):
                self._save_to_db(window_info, full_text)

        # Push to WebSocket
        payload = {
            "type": "frame_ocr",
            "timestamp": latest["timestamp"],
            "ocr_latency_ms": round(self._ocr_latency_ms, 1),
            "image_shape": list(latest["shape"]),
            "text_blocks": text_blocks,
            "full_text": full_text,
            **window_info,
        }
        try:
            await asyncio.wait_for(ws.send(json.dumps(payload, ensure_ascii=False)), timeout=2.0)
        except asyncio.TimeoutError:
            pass

        # Update ScreenBuffer for agent observation
        self._screen_buffer.add(ScreenFrame(
            timestamp=latest["timestamp"],
            image_path="",
            ocr_text=full_text,
        ))

        await asyncio.sleep(0.001)

    # ── Helpers ──────────────────────────────────────────────

    def _is_self(self, title: str) -> bool:
        for kw in _SELF_WINDOW_KEYWORDS:
            if kw.lower() in title.lower():
                return True
        return False

    def _should_save(self, text: str) -> bool:
        if _similarity(text, self._last_saved_text) >= 0.90:
            return False
        self._last_saved_text = text
        return True

    def _save_to_db(self, window_info: dict, ocr_text: str) -> None:
        try:
            from backend.memory.sqlite_store import insert_screen_context
            insert_screen_context(
                window_info.get("process_name", "unknown"),
                window_info.get("window_title", ""),
                ocr_text,
            )
        except Exception:
            pass


def _similarity(a: str, b: str) -> float:
    if not a or not b:
        return 0.0
    return SequenceMatcher(None, a, b).ratio()
