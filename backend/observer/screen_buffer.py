"""Rolling screen observation buffer."""

from collections import deque
from dataclasses import dataclass


@dataclass
class ScreenFrame:
    """One captured screen frame."""

    timestamp: float
    image_path: str
    ocr_text: str = ""


class ScreenBuffer:
    """Stores recent screen frames."""

    def __init__(self, max_frames: int = 20) -> None:
        self.frames: deque[ScreenFrame] = deque(maxlen=max_frames)

    def add(self, frame: ScreenFrame) -> None:
        """Add a frame to the buffer."""
        self.frames.append(frame)

    def latest(self) -> ScreenFrame | None:
        """Return the newest frame."""
        return self.frames[-1] if self.frames else None
