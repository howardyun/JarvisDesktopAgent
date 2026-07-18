# Design

Jarvis Desktop Agent is organized around four layers:

## 1. Observer Layer (`backend/observer/`)

Continuous desktop monitoring (cross-platform: Windows / macOS / Linux):
- **ScreenCapture** — Screen capture via MSS (X11/Quartz/GDI), 20 FPS, BGR output
- **OcrExtractor** — RapidOCR text extraction (ONNX Runtime, ~15 MB model, CPU)
- **WindowTracker** — Foreground window detection via pywinctl
- **ScreenBuffer** — Rolling deque of recent frames
- **Orchestrator** — Background thread that runs capture→OCR→DB→WebSocket

## 2. Memory Layer (`backend/memory/`)

Persistent storage for screen history and agent memory:
- **SQLite** — `screen_history` table (timestamped OCR snapshots) + `memory_records` table (key-value memories)
- Time-window queries for LLM context building
- Deduplication (90% similarity threshold)
- Self-window filtering (to avoid observing the agent itself)
- Automatic pruning (7-day retention)

## 3. Agent Layer (`backend/agent/`)

Intent resolution via a plan-route-respond graph:
- **Planner** — Decomposes user intent into executable steps
- **Router** — Decides per-turn action: answer, tool use, permission, or stop
- **Responder** — Generates final user-facing response
- **Reflection** — Post-turn memory extraction
- **Permission Guard** — Risk-based tool authorization

## 4. API Layer (`backend/api/`)

Communication:
- **WebSocket** — Primary transport for streaming chat and OCR ingest
- **REST** — Fallback endpoints for status, memory, and tools
- **Static Files** — React frontend served in production

## Data Flow

```
Observer Process               Backend Process              Frontend
─────────────────             ─────────────────            ──────────
Capture → OCR → DB             /ws/agent ← frame_ocr       /ws/chat ↔ chat
        ↓                      /ws/chat  → DeepSeek         ScreenPreview
   WindowTracker               /api/*    → REST             StatusSidebar
        ↓                      /         → static files
   screen_history
```

## Design Principles

- **Observer/Agent separation** — Capture pipeline and agent runtime are independent processes, connected via WebSocket
- **Streaming-first** — All user-facing responses use token-level streaming for low perceived latency
- **Context-rich prompts** — System prompts always include live OCR + activity timeline
- **Permission gating** — Tool execution requires risk evaluation; high-risk actions pause for user approval
- **Cross-platform** — MSS + pywinctl + RapidOCR work on Windows, macOS, and Linux
- **Local-first** — Everything runs on-device; only LLM calls go to the cloud
