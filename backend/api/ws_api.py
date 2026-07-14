"""WebSocket endpoints — mounted directly (no prefix) in server.py.

/ws/agent — Observer pushes OCR frames; backend caches and broadcasts to chat clients.
/ws/chat  — Frontend chat: receives streaming LLM + frame_ocr broadcasts + agent_status.
"""

from __future__ import annotations

import json
import logging
import time

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from backend.vision.context_builder import build_system_prompt
from backend.vision.vlm_client import VlmClient

logger = logging.getLogger("jarvis.ws")

router = APIRouter()

# ── Shared state (set by app factory) ───────────────────────
_ocr_cache: dict[str, str] = {}
_vlm_client: VlmClient | None = None
_chat_clients: set[WebSocket] = set()
_agent_online: bool = False


def set_vlm_client(client: VlmClient) -> None:
    global _vlm_client
    _vlm_client = client


def update_ocr_cache(text: str, window: str = "") -> None:
    _ocr_cache["text"] = text
    _ocr_cache["window"] = window


def get_ocr_text() -> str:
    return _ocr_cache.get("text", "")


def get_ocr_window() -> str:
    return _ocr_cache.get("window", "unknown")


# ── Helpers ──────────────────────────────────────────────────


async def _broadcast_to_chat_clients(msg: dict) -> None:
    dead: list[WebSocket] = []
    for ws in _chat_clients:
        try:
            await ws.send_json(msg)
        except Exception:
            dead.append(ws)
    for ws in dead:
        _chat_clients.discard(ws)


async def _send_agent_status() -> None:
    await _broadcast_to_chat_clients({
        "type": "agent_status",
        "status": "connected" if _agent_online else "disconnected",
        "timestamp": time.time(),
        "client_count": len(_chat_clients),
    })


# ── /ws/agent — Observer pushes OCR frames ───────────────────


@router.websocket("/ws/agent")
async def ws_agent(ws: WebSocket):
    global _agent_online
    await ws.accept()
    _agent_online = True
    logger.info("Observer connected — broadcasting status to %d chat clients", len(_chat_clients))
    await _send_agent_status()

    try:
        while True:
            raw = await ws.receive_text()
            try:
                data = json.loads(raw)
            except json.JSONDecodeError:
                continue

            if data.get("type") == "frame_ocr":
                update_ocr_cache(
                    data.get("full_text", ""),
                    data.get("process_name", "unknown"),
                )
                # Forward OCR data to all connected chat clients
                await _broadcast_to_chat_clients(data)

    except WebSocketDisconnect:
        pass
    finally:
        _agent_online = False
        logger.info("Observer disconnected")
        await _send_agent_status()


# ── /ws/chat — Frontend chat with streaming LLM ──────────────


@router.websocket("/ws/chat")
async def ws_chat(ws: WebSocket):
    await ws.accept()
    _chat_clients.add(ws)
    logger.info("Chat client connected (total: %d)", len(_chat_clients))

    # Send current status immediately so the frontend knows
    await ws.send_json({
        "type": "agent_status",
        "status": "connected" if _agent_online else "disconnected",
        "timestamp": time.time(),
        "client_count": len(_chat_clients),
    })

    try:
        while True:
            raw = await ws.receive_text()
            try:
                data = json.loads(raw)
            except json.JSONDecodeError:
                continue

            if data.get("type") != "chat_question":
                continue

            text = data.get("text", "").strip()
            if not text:
                continue

            logger.info("Chat question: %s", text[:80])

            ocr_text = get_ocr_text() or "No screen content available."
            window_info = get_ocr_window()

            system_prompt = build_system_prompt(ocr_text, window_info)

            if _vlm_client is None:
                await ws.send_json({"type": "chat_error", "error": "LLM client not configured."})
                continue

            index = 0
            full: list[str] = []
            try:
                async for token in _vlm_client.stream_chat([
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": text},
                ]):
                    full.append(token)
                    await ws.send_json({"type": "chat_token", "token": token, "index": index})
                    index += 1

                await ws.send_json({
                    "type": "chat_done",
                    "question": text,
                    "full_answer": "".join(full),
                    "question_ts": data.get("timestamp", time.time()),
                })
            except Exception as e:
                await ws.send_json({"type": "chat_error", "error": str(e)[:500]})

    except WebSocketDisconnect:
        pass
    finally:
        _chat_clients.discard(ws)
        logger.info("Chat client disconnected (total: %d)", len(_chat_clients))
