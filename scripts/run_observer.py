"""Run the observer pipeline (screen capture + OCR) as a standalone process.

The observer connects to the backend via WebSocket at ws://127.0.0.1:8765/ws/agent
so OCR frames are pushed to the API server, cached for LLM context,
and broadcast to frontend clients.

Cross-platform: Windows, macOS, Linux (requires MSS + pywinctl + RapidOCR).

Usage:  python scripts/run_observer.py
"""

from __future__ import annotations

import logging
import signal
import sys
import threading
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(name)-24s] %(levelname)-5s %(message)s",
    datefmt="%H:%M:%S",
    stream=sys.stdout,
)
for lib in ("asyncio", "websockets"):
    logging.getLogger(lib).setLevel(logging.WARNING)

from backend.observer.orchestrator import ObserverOrchestrator
from backend.utils.config_loader import load_config

logger = logging.getLogger("jarvis.observer.main")


def main() -> None:
    config = load_config(str(ROOT / "configs" / "app.yaml"))

    orchestrator = ObserverOrchestrator(
        target_fps=config.get("capture", {}).get("target_fps", 20),
        max_dimension=config.get("capture", {}).get("max_dimension", 1920),
        ocr_min_confidence=config.get("ocr", {}).get("min_confidence", 0.5),
        backend_ws_url=f"ws://{config.get('app', {}).get('host', '127.0.0.1')}:{config.get('app', {}).get('port', 8765)}/ws/agent",
    )

    stop_event = threading.Event()

    def shutdown(signum=None, frame=None):
        logger.info("Shutting down observer...")
        orchestrator.stop()
        stop_event.set()

    try:
        signal.signal(signal.SIGINT, shutdown)
        signal.signal(signal.SIGTERM, shutdown)
    except (ValueError, OSError, AttributeError):
        pass

    orchestrator.start()
    logger.info(
        "Observer running — FPS: target=%d, OCR: confidence>=%.1f (cross-platform)",
        config.get("capture", {}).get("target_fps", 20),
        config.get("ocr", {}).get("min_confidence", 0.5),
    )

    try:
        stop_event.wait()
    except KeyboardInterrupt:
        pass
    finally:
        orchestrator.stop()
        orchestrator.join(timeout=3.0)
        logger.info("Observer stopped")


if __name__ == "__main__":
    main()
