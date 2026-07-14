"""FastAPI server factory — CORS, WebSocket, REST routers, static files, observer lifecycle."""

from __future__ import annotations

import logging
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from backend.api.chat_api import router as chat_router
from backend.api.memory_api import router as memory_router
from backend.api.observer_api import router as observer_router
from backend.api.tool_api import router as tool_router
from backend.api.ws_api import router as ws_router, set_vlm_client
from backend.memory.sqlite_store import init_db, prune_old_data
from backend.vision.vlm_client import VlmClient

logger = logging.getLogger("jarvis.server")

FRONTEND_DIR = Path(__file__).parent.parent / "desktop" / "dist"


def create_app() -> FastAPI:
    """Create and configure the full backend application."""
    app = FastAPI(title="Jarvis Desktop Agent", version="0.2.0")

    # ── CORS ──────────────────────────────────────────────
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # ── REST routers ──────────────────────────────────────
    app.include_router(chat_router, prefix="/api/chat", tags=["chat"])
    app.include_router(observer_router, prefix="/api/observer", tags=["observer"])
    app.include_router(memory_router, prefix="/api/memory", tags=["memory"])
    app.include_router(tool_router, prefix="/api/tools", tags=["tools"])

    # ── WebSocket router (no prefix — direct paths) ───────
    app.include_router(ws_router)

    # ── Startup / Shutdown ────────────────────────────────
    @app.on_event("startup")
    async def startup():
        init_db()
        prune_old_data(days=7)
        logger.info("Database initialized")

        try:
            vlm = VlmClient()
            set_vlm_client(vlm)
            logger.info("VLM client ready: model=%s", vlm.model)
        except Exception as e:
            logger.warning("VLM client not available: %s", e)

    # ── Static files (production) ─────────────────────────
    if FRONTEND_DIR.exists() and (FRONTEND_DIR / "index.html").exists():
        app.mount("/assets", StaticFiles(directory=FRONTEND_DIR / "assets"), name="assets")

        @app.get("/{full_path:path}")
        async def serve_frontend(full_path: str):
            from fastapi.responses import FileResponse
            path = FRONTEND_DIR / full_path
            if path.exists() and path.is_file():
                return FileResponse(path)
            return FileResponse(FRONTEND_DIR / "index.html")

    return app
