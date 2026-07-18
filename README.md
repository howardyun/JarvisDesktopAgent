# Jarvis Desktop Agent

Cross-platform desktop AI agent — real-time screen capture + OCR + DeepSeek LLM with a React chat interface.

```
[Screen] → MSS Capture → RapidOCR → SQLite History → WebSocket → Backend
                                                              ├── /ws/agent  (OCR ingest)
                                                              ├── /ws/chat   (streaming AI)
                                                              └── Serve React frontend
```

## Features

- **Cross-platform Screen Capture** — MSS (X11/Quartz/GDI), 20 FPS, auto-downsample
- **Lightweight OCR** — RapidOCR (ONNX Runtime, ~15 MB), CPU-only, Chinese + English
- **DeepSeek AI Chat** — Streaming token responses with screen context + activity timeline
- **Screen History DB** — SQLite time-series storage, 15-min time-window queries
- **Agent Runtime** — Plan → Route → Respond graph with permission gating
- **React Chat UI** — Dark theme, message bubbles, streaming text, live OCR sidebar, TailwindCSS

## Platform Support

| Feature | Windows | macOS | Linux |
|---------|---------|-------|-------|
| Screen Capture | MSS (GDI) | MSS (Quartz) | MSS (X11) |
| Window Tracking | pywinctl (Win32) | pywinctl (Cocoa) | pywinctl (X11) |
| OCR | RapidOCR (ONNX) | RapidOCR (ONNX) | RapidOCR (ONNX) |
| LLM | DeepSeek API | DeepSeek API | DeepSeek API |

## Quick Start

### 1. Install Dependencies

```bash
# Python (Windows / macOS / Linux)
pip install -r requirements.txt

# Frontend
cd desktop && npm install
```

### 2. Configure API Key

Edit `.env` in the project root:

```
DEEPSEEK_API_KEY=sk-your-key-here
```

> Get a key from [platform.deepseek.com](https://platform.deepseek.com/api_keys)

### 3. Run

Three terminals:

```powershell
# Terminal 1: Backend API server
python scripts/run_backend.py

# Terminal 2: Observer (screen capture + OCR)
python scripts/run_observer.py

# Terminal 3: Frontend dev server (optional)
cd desktop && npm run dev
# → http://localhost:5173
```

Or access the production build at `http://127.0.0.1:8765` directly.

## Architecture

```
┌─────────────────────────────────────────────────────┐
│                   JarvisDesktopAgent                │
├───────────────┬──────────────────┬──────────────────┤
│   observer/   │     agent/       │     desktop/     │
│               │                  │                  │
│ screen_capture│   agent.py       │   App.tsx        │
│ ocr_extractor │   graph.py       │   ChatView       │
│ window_tracker│   planner.py     │   ScreenPreview  │
│ orchestrator  │   router.py      │   StatusSidebar  │
│ screen_buffer │   llmclient.py   │   useChat hook   │
│               │   prompts.py     │                  │
├───────────────┼──────────────────┼──────────────────┤
│   memory/     │   vision/        │   api/           │
│               │                  │                  │
│ sqlite_store  │ context_builder  │ ws_api (WS)      │
│ memory_schema │ vlm_client       │ chat_api (REST)  │
│               │                  │ observer_api     │
├───────────────┴──────────────────┴──────────────────┤
│   tools/         permissions/        utils/         │
│   tool_registry  confirm_guard       config_loader  │
│   shell_tools    policy              logger         │
│   file_tools     risk_level          image_utils    │
└─────────────────────────────────────────────────────┘
```

### Data Flow

```
Observer Process (scripts/run_observer.py)
  │
  ├── CaptureThread: BetterCam DXGI → frame_buffer (deque[2])
  ├── OCR: EasyOCR → text_blocks
  ├── Window: Windows API → process_name, window_title
  ├── DB: dedup → screen_history table
  └── WS: frame_ocr → /ws/agent → Backend cache

Backend (scripts/run_backend.py)
  │
  ├── /ws/agent  ← Observer pushes frame_ocr → caches OCR context
  ├── /ws/chat   ← Frontend sends chat_question
  │                   → builds system prompt (OCR + timeline)
  │                   → DeepSeek streaming → chat_token tokens
  └── /           → Serves React static files

Frontend (desktop/)
  │
  ├── useChat hook → /ws/chat WebSocket
  ├── ChatView → streaming message bubbles
  ├── ScreenPreview → live OCR text
  └── StatusSidebar → connection status + stats
```

## Endpoints

| Path | Type | Description |
|------|------|-------------|
| `/ws/agent` | WebSocket | Observer pushes OCR frames |
| `/ws/chat` | WebSocket | Frontend streaming AI chat |
| `/api/chat/` | POST | Non-streaming chat fallback |
| `/api/observer/status` | GET | Current OCR preview |
| `/api/memory/` | GET/POST | Memory records CRUD |
| `/api/tools/` | GET | Available tools list |

### WebSocket Protocol (/ws/chat)

**Frontend → Backend:**
```json
{ "type": "chat_question", "text": "What is on my screen?", "timestamp": 1234567890 }
```

**Backend → Frontend:**
```json
{ "type": "chat_token", "token": "Your", "index": 0 }
{ "type": "chat_done", "question": "...", "full_answer": "..." }
{ "type": "chat_error", "error": "API key not set" }
{ "type": "frame_ocr", "full_text": "...", "process_name": "Code.exe", ... }
{ "type": "agent_status", "status": "connected" }
```

## Project Structure

```
JarvisDesktopAgent/
├── backend/
│   ├── main.py                    # App entrypoint
│   ├── server.py                  # FastAPI factory (CORS, WS, static)
│   ├── agent/                     # Agent runtime + graph
│   │   ├── agent.py               # JarvisAgent facade
│   │   ├── graph.py               # AgentGraphRuntime
│   │   ├── planner.py, router.py  # LLM sub-agents
│   │   ├── prompts.py             # System prompt templates
│   │   ├── state.py               # Pydantic data models
│   │   └── llmclient.py           # OpenAI-compatible client
│   ├── observer/                  # Screen capture pipeline
│   │   ├── orchestrator.py        # Capture + OCR + WS orchestrator
│   │   ├── screen_capture.py      # BetterCam DXGI capture
│   │   ├── ocr_extractor.py       # EasyOCR text extraction
│   │   ├── window_tracker.py      # Windows API window detection
│   │   └── screen_buffer.py       # Rolling frame buffer
│   ├── api/
│   │   ├── ws_api.py              # WebSocket endpoints
│   │   ├── chat_api.py            # REST chat
│   │   └── observer_api.py        # Observer status
│   ├── memory/
│   │   ├── sqlite_store.py        # SQLite CRUD + schema
│   │   └── memory_schema.py       # Memory record models
│   ├── vision/
│   │   ├── vlm_client.py          # DeepSeek streaming client
│   │   └── context_builder.py     # Prompt builder (OCR + timeline)
│   ├── tools/                     # Tool registry + implementations
│   ├── permissions/               # Permission policy + guard
│   └── utils/                     # Config, logger, image utils
├── desktop/                       # React frontend
│   ├── src/
│   │   ├── App.tsx                # Root layout
│   │   ├── hooks/useChat.ts       # WebSocket state management
│   │   ├── types/chat.ts          # Message type definitions
│   │   └── components/
│   │       ├── ChatView.tsx       # Message list + streaming
│   │       ├── ChatBubble.tsx     # User/assistant bubbles
│   │       ├── StreamingBubble.tsx # Live token rendering
│   │       ├── ChatInput.tsx      # Input + send button
│   │       ├── ScreenPreview.tsx  # Live OCR preview
│   │       └── StatusSidebar.tsx  # Connection + stats
│   └── tailwind.config.js
├── configs/
│   └── app.yaml                   # App configuration
├── scripts/
│   ├── run_backend.py             # Start backend server
│   └── run_observer.py            # Start observer pipeline
├── data/                          # Runtime artifacts
├── .env                           # API keys
└── requirements.txt
```

## Configuration

Edit `configs/app.yaml`:

```yaml
capture:
  target_fps: 20
  max_dimension: 1920       # 4K→1080p downsample

ocr:
  min_confidence: 0.5

llm:
  model: deepseek-chat
  max_tokens: 4096
  temperature: 0.7

memory:
  history_window_minutes: 15
  prune_after_days: 7
```

## Latency Reference

| Stage | Method | Latency |
|-------|--------|---------|
| Capture | MSS (cross-platform) | ~50ms |
| Downsample | OpenCV (4K→1080p) | ~2ms |
| OCR | RapidOCR (ONNX, CPU) | ~500ms |
| LLM first token | DeepSeek stream | ~500ms |
| WS transport | Local WebSocket | ~5ms |

> Note: MSS latency varies by platform (Windows GDI is fastest). RapidOCR runs on CPU only; latency scales with screen text density.

## License

MIT
