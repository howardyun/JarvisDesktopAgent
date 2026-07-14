# Agent Runtime

The Jarvis agent resolves user intent through a three-node graph:

```
User Input → Planner → Router → Responder → Output
                              ↘ Permission Check
```

## Nodes

- **Planner** (`planner.py`) — Breaks user intent into a sequence of `PlanStep` items. Uses LLM with structured JSON output. Each step may reference a tool name.

- **Router** (`router.py`) — Decides the next action per turn: `answer` (respond directly), `use_tool` (execute a tool), `request_permission` (pause for user approval), `stop`.

- **Responder** (in `graph.py` `_respond`) — Generates the final user-facing answer using the LLM, incorporating the plan, tool results, and observation context.

- **Reflection** (`reflection.py`) — Post-turn summarization and memory extraction. Produces structured `MemoryWriteState` candidates.

## State Model

All state types live in `state.py` as Pydantic models:

| Model | Purpose |
|-------|---------|
| `AgentState` | Full turn state (messages, plan, tools, permissions, etc.) |
| `AgentInput` | Incoming user message + observation + context |
| `AgentOutput` | Final response + tool calls + permission requests |
| `ObservationState` | Screen snapshot metadata (frame, window, OCR, browser, clipboard) |
| `ContextState` | Aggregated context from multiple observations |
| `PlanStep` | One planned action with status tracking |
| `ToolCallState` | Tool invocation with risk level, status, and result |
| `PermissionRequestState` | Pending permission with risk and payload preview |
| `MemoryHitState` / `MemoryWriteState` | Memory reads and writes |

## LLM Client

`llmclient.py` provides an OpenAI-compatible client (`LlmClient`) that reads API keys from environment variables (`LLM_API_KEY`, `LLM_MODEL_ID`, `LLM_BASE_URL`) with `.env` support via `python-dotenv`.

## Prompts

All system prompt templates live in `prompts.py`:
- `JARVIS_SYSTEM_PROMPT` — Core agent identity
- `PLANNER_SYSTEM_PROMPT` — Structured JSON plan generation
- `ROUTER_SYSTEM_PROMPT` — Decision between answer/tool/permission/stop
- `ANSWER_SYSTEM_PROMPT` — Final response generation
- `REFLECTION_SYSTEM_PROMPT` — Turn summary + memory extraction

## Related Modules

- `backend/vision/context_builder.py` — Builds the live OCR + timeline context for the system prompt
- `backend/vision/vlm_client.py` — DeepSeek streaming API client
- `backend/memory/sqlite_store.py` — Persistent memory storage
- `backend/permissions/` — Risk evaluation and user confirmation guard
