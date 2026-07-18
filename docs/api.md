# Jarvis Desktop Agent — API Reference

Version: v0.3
Cross-platform: Windows / macOS / Linux
Base URL: `http://127.0.0.1:8765`

## WebSocket Endpoints (primary)

### `/ws/chat` — Streaming AI Chat

Frontend connects here for all chat interaction.

**Send (Frontend → Backend):**

```json
{ "type": "chat_question", "text": "What is on my screen?", "timestamp": 1234567890.0 }
```

**Receive (Backend → Frontend):**

| Type | Description |
|------|-------------|
| `chat_token` | One streaming token: `{"type": "chat_token", "token": "The", "index": 0}` |
| `chat_done` | Stream complete: `{"type": "chat_done", "question": "...", "full_answer": "..."}` |
| `chat_error` | Error: `{"type": "chat_error", "error": "message", "code": "..."}` |
| `frame_ocr` | Live OCR broadcast: `{"type": "frame_ocr", "full_text": "...", "process_name": "Code.exe", ...}` |
| `agent_status` | Observer state: `{"type": "agent_status", "status": "connected", "client_count": 1}` |

### `/ws/agent` — Observer Frame Ingestion

The observer process (screen capture + OCR) connects here and pushes `frame_ocr` messages. The backend caches these as context for the chat endpoint.

**Send (Observer → Backend):**

```json
{
  "type": "frame_ocr",
  "timestamp": 1234567890.0,
  "ocr_latency_ms": 45.2,
  "image_shape": [1080, 1920, 3],
  "text_blocks": [
    { "text": "visible text", "confidence": 0.95, "bbox": [[10,20],[200,20],[200,60],[10,60]], "center": [105, 40] }
  ],
  "full_text": "visible text on screen\nmore text...",
  "window_title": "main.py - VS Code",
  "process_name": "Code.exe"
}
```

## REST Endpoints

### Chat

#### `POST /api/chat/`

Non-streaming fallback for chat.

```json
// Request
{ "message": "Hello" }
// Response
{ "response": "收到: Hello" }
```

### Observer

#### `GET /api/observer/status`

Current observer state.

```json
{ "status": "running", "ocr_text_preview": "visible text...", "active_window": "Code.exe" }
```

### Memory

#### `GET /api/memory/`

Query memories.

Params: `kind`, `q`, `limit` (default 20)

```json
{ "items": [{ "kind": "user", "key": "preference", "value": "..." }] }
```

#### `POST /api/memory/`

Create memory record.

```json
// Request
{ "kind": "user", "key": "preferred_language", "value": "Chinese", "source": "user" }
// Response
{ "id": 1, "kind": "user", "key": "preferred_language", "value": "Chinese" }
```

### Tools

#### `GET /api/tools/`

List available tools.

```json
{ "tools": [{ "name": "file.read_text", "description": "...", "risk_level": "low" }] }
```

## Error Format

```json
{
  "error": {
    "code": "permission_denied",
    "message": "This action requires user approval.",
    "details": {},
    "request_id": "req_123"
  }
}
```

## System Prompt Builder

The chat endpoint constructs system prompts via `backend/vision/context_builder.py`:

1. **Live OCR** — Cached from the most recent `/ws/agent` frame
2. **Screen Timeline** — Past 15 minutes of screen history from SQLite (`screen_history` table)
3. **Window Info** — Active process name and window title

```
=== CURRENT SCREEN CONTENT (Live OCR) ===
{latest OCR text}
=== END CURRENT SCREEN ===

=== SCREEN ACTIVITY TIMELINE (past 15 minutes) ===
[14:05:30] [Code.exe - main.py]
  print("hello world")
---
[14:10:15] [chrome.exe - DeepSeek API Docs]
  Getting started with the DeepSeek API...
=== END TIMELINE ===
```

## Static Files

In production mode (`desktop/dist/` exists), the backend serves the React frontend at `/`. Assets are served from `/assets/`. In development, run the Vite dev server separately on port 5173 (proxy auto-configures WebSocket forwarding).
