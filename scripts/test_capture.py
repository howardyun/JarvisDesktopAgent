"""Smoke test screen capture placeholder."""

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from backend.observer.screen_capture import ScreenCapture


def main() -> None:
    """Run a capture smoke test."""
    capture = ScreenCapture()
    result = capture.capture()
    print("Capture available:", result is not None)


if __name__ == "__main__":
    main()
