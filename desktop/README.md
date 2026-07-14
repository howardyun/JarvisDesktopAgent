# Desktop Client

React chat UI for Jarvis Desktop Agent — dark theme, streaming AI responses, live screen preview.

## Quick Start

```bash
npm install
npm run dev        # → http://localhost:5173
npm run build      # Production build → dist/
```

## Architecture

```
App
├── useChat("/ws/chat")          — WebSocket state + auto-reconnect
│
├── ScreenPreview                — Live OCR text from agent
│   └── props: latestOcr (window name + full text)
│
├── ChatView                     — Scrollable message feed
│   ├── ChatBubble (user)        — Right-aligned, accent blue
│   ├── ChatBubble (assistant)   — Left-aligned, card bg
│   └── StreamingBubble          — Live token render + cursor
│
├── ChatInput                    — Textarea + send button
│   └── disabled while streaming or disconnected
│
└── StatusSidebar                — Right panel
    ├── Connection dots (backend + observer)
    ├── Client count + uptime
    └── OCR stats (latency, resolution, block count)
```

## WebSocket Protocol

Connects to `/ws/chat` (proxied to backend in dev, same origin in production).

| Direction | Type | Purpose |
|-----------|------|---------|
| Send | `chat_question` | User asks a question |
| Receive | `chat_token` | Streaming LLM response token |
| Receive | `chat_done` | Response complete |
| Receive | `chat_error` | Error from backend |
| Receive | `frame_ocr` | Live OCR from observer |
| Receive | `agent_status` | Observer connection state |

## Styling

Uses TailwindCSS v3 with a custom `jarvis-*` dark color palette defined in `tailwind.config.js`. All styles are utility classes + component-level CSS in `styles/global.css`.

Customizations in `global.css`:
- Scrollbar styling (`.custom-scrollbar`)
- Blinking cursor animation for streaming text (`.animate-cursor`)
