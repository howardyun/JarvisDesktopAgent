"""FastAPI server factory."""

from fastapi import FastAPI

from backend.api.chat_api import router as chat_router
from backend.api.memory_api import router as memory_router
from backend.api.observer_api import router as observer_router
from backend.api.tool_api import router as tool_router


def create_app() -> FastAPI:
    """Create and configure the backend application."""
    app = FastAPI(title="Jarvis Desktop Agent", version="0.1.0")
    app.include_router(chat_router, prefix="/api/chat", tags=["chat"])
    app.include_router(observer_router, prefix="/api/observer", tags=["observer"])
    app.include_router(memory_router, prefix="/api/memory", tags=["memory"])
    app.include_router(tool_router, prefix="/api/tools", tags=["tools"])
    return app
