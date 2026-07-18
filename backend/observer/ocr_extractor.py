"""RapidOCR-based text extraction from screen images.

RapidOCR uses ONNX Runtime with a lightweight built-in model (~15 MB).
It works on CPU across Windows, macOS, and Linux with minimal RAM/VRAM.
"""

from __future__ import annotations

import logging

import numpy as np

logger = logging.getLogger("jarvis.observer.ocr")


class OcrExtractor:
    """Extracts text from screen captures via RapidOCR (ONNX Runtime)."""

    def __init__(self, min_confidence: float = 0.5) -> None:
        self._min_confidence = min_confidence
        self._engine = None

    def load(self) -> None:
        """Load the RapidOCR engine (lightweight, < 1s cold start)."""
        from rapidocr_onnxruntime import RapidOCR
        self._engine = RapidOCR()
        logger.info("RapidOCR loaded (ONNX Runtime)")

    @property
    def is_loaded(self) -> bool:
        return self._engine is not None

    def extract(self, image: np.ndarray) -> list[dict]:
        """Extract text blocks from a BGR image."""
        if self._engine is None:
            return []

        try:
            raw, _elapse = self._engine(image)
        except Exception:
            logger.exception("OCR failed")
            return []

        if raw is None:
            return []

        blocks: list[dict] = []
        for item in raw:
            bbox, text, score = item
            if score < self._min_confidence:
                continue

            xs = [p[0] for p in bbox]
            ys = [p[1] for p in bbox]

            blocks.append({
                "text": text,
                "confidence": round(float(score), 3),
                "bbox": [[float(p[0]), float(p[1])] for p in bbox],
                "center": [
                    round((min(xs) + max(xs)) / 2, 1),
                    round((min(ys) + max(ys)) / 2, 1),
                ],
            })

        return blocks
