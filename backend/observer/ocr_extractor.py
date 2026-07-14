"""EasyOCR-based text extraction from screen images."""

from __future__ import annotations

import logging

import numpy as np

logger = logging.getLogger("jarvis.observer.ocr")


class OcrExtractor:
    """Extracts text from screen captures via EasyOCR."""

    def __init__(self, min_confidence: float = 0.5) -> None:
        self._min_confidence = min_confidence
        self._reader = None

    def load(self) -> None:
        """Load the EasyOCR model (call once; may take 10-60s on first run)."""
        import easyocr
        self._reader = easyocr.Reader(["ch_sim", "en"], gpu=True)
        logger.info("EasyOCR loaded: lang=ch_sim+en")

    @property
    def is_loaded(self) -> bool:
        return self._reader is not None

    def extract(self, image: np.ndarray) -> list[dict]:
        """Extract text blocks from an image and return structured results."""
        if self._reader is None:
            return []

        # BGRA/BGR -> RGB
        if image.shape[-1] == 4:
            image = image[..., :3]
        image = image[..., ::-1]

        try:
            raw_results = self._reader.readtext(image)
        except Exception:
            logger.exception("OCR failed")
            return []

        blocks: list[dict] = []
        for bbox, text, conf in raw_results:
            if conf < self._min_confidence:
                continue

            xs = [p[0] for p in bbox]
            ys = [p[1] for p in bbox]

            blocks.append({
                "text": text,
                "confidence": round(float(conf), 3),
                "bbox": [[float(p[0]), float(p[1])] for p in bbox],
                "center": [round((min(xs) + max(xs)) / 2, 1), round((min(ys) + max(ys)) / 2, 1)],
            })

        return blocks
