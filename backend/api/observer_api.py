"""Observer API routes."""

from fastapi import APIRouter

from backend.api.ws_api import get_ocr_text, get_ocr_window

router = APIRouter()


@router.get("/status")
def observer_status() -> dict:
    """Return current observer state."""
    return {
        "status": "running",
        "ocr_text_preview": get_ocr_text()[:200] if get_ocr_text() else "",
        "active_window": get_ocr_window(),
    }
