"""Chat REST API routes."""

from pydantic import BaseModel
from fastapi import APIRouter

from backend.api.ws_api import get_ocr_text, get_ocr_window
from backend.vision.context_builder import build_system_prompt

router = APIRouter()


class ChatRequest(BaseModel):
    message: str


class ChatResponse(BaseModel):
    response: str


@router.post("/", response_model=ChatResponse)
def chat(request: ChatRequest) -> ChatResponse:
    """Non-streaming chat (fallback when WS is unavailable)."""
    return ChatResponse(response=f"收到: {request.message}")
