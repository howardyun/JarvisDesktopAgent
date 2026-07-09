"""Chat API routes."""

from pydantic import BaseModel
from fastapi import APIRouter


router = APIRouter()


class ChatRequest(BaseModel):
    """Incoming chat request."""

    message: str


class ChatResponse(BaseModel):
    """Chat response payload."""

    response: str


@router.post("/", response_model=ChatResponse)
def chat(request: ChatRequest) -> ChatResponse:
    """Handle a chat message."""
    return ChatResponse(response=request.message)
