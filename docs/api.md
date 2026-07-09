# Jarvis Desktop Agent 接口文档

版本：v0.1
状态：MVP 设计稿
默认后端地址：`http://127.0.0.1:8765`

## 1. 分工边界

成员 A 负责后端、Agent、工具、记忆和权限。A 对外提供稳定 API，并定义 Agent 内部抽象。

成员 B 负责桌面观察、OCR、快捷键和前端。B 需要把桌面观察结果提交给后端，并从后端读取 Agent 状态、上下文、权限请求和回复。

建议先约定三类接口：

- HTTP API：前端、观察进程和后端之间的主通信方式。
- WebSocket Event：实时推送聊天 token、观察状态、权限请求和工具执行进度。
- Python 内部接口：后端内部 Agent、工具、权限、记忆、视觉模块之间的稳定抽象。

## 2. 通用约定

所有 HTTP 请求和响应默认使用 JSON。时间字段统一使用 ISO 8601 字符串，例如 `2026-07-09T12:30:00Z`。

所有实体都应带稳定 ID。推荐 ID 前缀：

- 会话：`sess_`
- 消息：`msg_`
- 观察帧：`frame_`
- 工具调用：`call_`
- 权限请求：`perm_`
- 任务：`task_`
- 记忆：`mem_`

通用错误响应：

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

常用状态码：

- `200`：成功。
- `201`：创建成功。
- `400`：请求参数错误。
- `403`：权限拒绝。
- `404`：资源不存在。
- `409`：资源状态冲突，例如权限请求已处理。
- `500`：服务端错误。

## 3. 核心数据模型

### 3.1 ChatMessage

```json
{
  "id": "msg_001",
  "session_id": "sess_001",
  "role": "user",
  "content": "帮我总结当前屏幕内容",
  "created_at": "2026-07-09T12:30:00Z",
  "metadata": {}
}
```

`role` 可选值：`system`、`user`、`assistant`、`tool`。

### 3.2 ObservationFrame

```json
{
  "id": "frame_001",
  "captured_at": "2026-07-09T12:30:00Z",
  "image_path": "data/screenshots/frame_001.png",
  "thumbnail_path": "data/screenshots/frame_001_thumb.png",
  "screen": {
    "width": 1920,
    "height": 1080,
    "scale": 1.0
  },
  "active_window": {
    "title": "main.py - VS Code",
    "app_name": "Visual Studio Code",
    "process_name": "Code.exe",
    "pid": 12345
  },
  "ocr": {
    "text": "visible text on screen",
    "blocks": [
      {
        "text": "visible text",
        "bbox": [10, 20, 200, 60],
        "confidence": 0.92
      }
    ]
  },
  "browser": {
    "url": "https://example.com",
    "title": "Example Domain"
  },
  "clipboard": {
    "has_text": true,
    "text_preview": "first 120 chars"
  }
}
```

### 3.3 ContextPacket

```json
{
  "session_id": "sess_001",
  "frame_id": "frame_001",
  "summary": "用户正在 VS Code 中编辑 Python 后端代码。",
  "visible_text": "visible text on screen",
  "active_window": {
    "title": "main.py - VS Code",
    "app_name": "Visual Studio Code"
  },
  "recent_frames": ["frame_001", "frame_000"],
  "created_at": "2026-07-09T12:30:01Z"
}
```

### 3.4 ToolDefinition

```json
{
  "name": "file.read_text",
  "description": "Read a UTF-8 text file.",
  "risk_level": "low",
  "input_schema": {
    "type": "object",
    "properties": {
      "path": { "type": "string" }
    },
    "required": ["path"]
  }
}
```

`risk_level` 可选值：`low`、`medium`、`high`。

### 3.5 ToolCall

```json
{
  "id": "call_001",
  "tool_name": "shell.run",
  "arguments": {
    "command": "python -m pytest"
  },
  "status": "requires_permission",
  "risk_level": "high",
  "created_at": "2026-07-09T12:30:00Z"
}
```

`status` 可选值：`pending`、`requires_permission`、`running`、`succeeded`、`failed`、`denied`、`cancelled`。

### 3.6 PermissionRequest

```json
{
  "id": "perm_001",
  "action": "shell.run",
  "risk_level": "high",
  "reason": "Agent wants to run tests before editing code.",
  "payload_preview": {
    "command": "python -m pytest"
  },
  "status": "pending",
  "created_at": "2026-07-09T12:30:00Z"
}
```

### 3.7 MemoryRecord

```json
{
  "id": "mem_001",
  "kind": "task",
  "key": "last_project",
  "value": "JarvisDesktopAgent",
  "source": "user",
  "created_at": "2026-07-09T12:30:00Z",
  "updated_at": "2026-07-09T12:30:00Z"
}
```

`kind` 可选值：`task`、`user`、`qa`、`system`。

## 4. HTTP API

### 4.1 Health

#### `GET /health`

检查后端服务是否可用。

响应：

```json
{
  "status": "ok",
  "version": "0.1.0"
}
```

### 4.2 Chat

#### `POST /api/chat/`

发送用户消息，触发 Agent 推理。

请求：

```json
{
  "session_id": "sess_001",
  "message": "帮我看一下当前屏幕在做什么",
  "frame_id": "frame_001",
  "stream": false
}
```

响应：

```json
{
  "session_id": "sess_001",
  "message_id": "msg_002",
  "response": "你当前正在编辑 JarvisDesktopAgent 的后端接口文档。",
  "tool_calls": [],
  "requires_permission": []
}
```

#### `GET /api/chat/sessions/{session_id}/messages`

获取会话历史。

响应：

```json
{
  "session_id": "sess_001",
  "items": []
}
```

### 4.3 Observer

#### `POST /api/observer/frames`

B 的观察模块向后端提交一帧桌面观察结果。

请求：`ObservationFrame`

响应：

```json
{
  "id": "frame_001",
  "accepted": true
}
```

#### `GET /api/observer/frames/latest`

获取最新观察帧。

响应：`ObservationFrame`

#### `GET /api/observer/frames?limit=20`

获取最近观察帧列表。

响应：

```json
{
  "items": []
}
```

#### `GET /api/observer/frames/{frame_id}/image`

读取截图文件。MVP 阶段可以返回本地静态文件，后续再增加鉴权。

### 4.4 Context

#### `POST /api/context/build`

根据观察帧构建 Agent 上下文。

请求：

```json
{
  "session_id": "sess_001",
  "frame_id": "frame_001",
  "include_clipboard": false,
  "include_recent_frames": true
}
```

响应：`ContextPacket`

### 4.5 Tools

#### `GET /api/tools/`

获取可用工具列表。

响应：

```json
{
  "tools": []
}
```

#### `POST /api/tools/call`

请求执行工具。高风险工具必须先走权限确认。

请求：

```json
{
  "tool_name": "file.read_text",
  "arguments": {
    "path": "README.md"
  },
  "session_id": "sess_001"
}
```

响应：

```json
{
  "call_id": "call_001",
  "status": "succeeded",
  "result": {
    "content": "# Jarvis Desktop Agent"
  },
  "permission_request_id": null
}
```

需要权限时：

```json
{
  "call_id": "call_002",
  "status": "requires_permission",
  "result": null,
  "permission_request_id": "perm_001"
}
```

### 4.6 Permissions

#### `GET /api/permissions/pending`

前端获取待确认权限请求。

响应：

```json
{
  "items": []
}
```

#### `POST /api/permissions/{permission_id}/decision`

用户确认或拒绝权限请求。

请求：

```json
{
  "decision": "allow",
  "remember": false
}
```

响应：

```json
{
  "id": "perm_001",
  "status": "approved"
}
```

`decision` 可选值：`allow`、`deny`。

### 4.7 Memory

#### `GET /api/memory/`

查询记忆。

查询参数：

- `kind`：可选，过滤记忆类型。
- `q`：可选，关键词。
- `limit`：默认 `20`。

响应：

```json
{
  "items": []
}
```

#### `POST /api/memory/`

创建记忆。

请求：

```json
{
  "kind": "user",
  "key": "preferred_language",
  "value": "Chinese",
  "source": "user"
}
```

响应：`MemoryRecord`

#### `DELETE /api/memory/{memory_id}`

删除记忆。

响应：

```json
{
  "deleted": true
}
```

### 4.8 Tasks

#### `POST /api/tasks`

创建任务记录。

请求：

```json
{
  "title": "整理接口文档",
  "session_id": "sess_001"
}
```

响应：

```json
{
  "id": "task_001",
  "title": "整理接口文档",
  "status": "running",
  "created_at": "2026-07-09T12:30:00Z"
}
```

#### `PATCH /api/tasks/{task_id}`

更新任务状态。

请求：

```json
{
  "status": "completed",
  "summary": "接口文档已完成"
}
```

响应：

```json
{
  "id": "task_001",
  "status": "completed"
}
```

## 5. WebSocket Event

建议提供一个统一通道：

`WS /ws/events?session_id=sess_001`

事件格式：

```json
{
  "type": "permission.requested",
  "event_id": "evt_001",
  "created_at": "2026-07-09T12:30:00Z",
  "payload": {}
}
```

MVP 需要的事件类型：

- `chat.delta`：流式回复片段。
- `chat.completed`：一次回复完成。
- `observer.frame_created`：新观察帧已生成。
- `observer.window_changed`：当前活动窗口变化。
- `tool.started`：工具开始执行。
- `tool.completed`：工具执行完成。
- `tool.failed`：工具执行失败。
- `permission.requested`：后端请求前端弹出权限确认。
- `permission.resolved`：权限请求已处理。

## 6. Python 内部接口

### 6.1 AgentEngine

位置建议：`backend/agent/graph.py`

```python
class AgentEngine:
    def run(self, input: AgentInput) -> AgentOutput:
        ...
```

`AgentInput` 至少包含：

- `session_id`
- `message`
- `context`
- `available_tools`
- `memory`

`AgentOutput` 至少包含：

- `response`
- `tool_calls`
- `memory_updates`
- `permission_requests`

### 6.2 VlmClient

位置建议：`backend/vision/vlm_client.py`

```python
class VlmClient:
    def describe_image(self, image_path: str, prompt: str) -> str:
        ...
```

成员 A 定义模型调用参数和返回结构，成员 B 只需要提供稳定的截图路径和 OCR 结果。

### 6.3 ToolRegistry

位置建议：`backend/tools/tool_registry.py`

```python
class ToolRegistry:
    def register(self, definition: ToolDefinition, handler: Callable[..., object]) -> None:
        ...

    def list_tools(self) -> list[ToolDefinition]:
        ...

    def call(self, name: str, arguments: dict) -> ToolCallResult:
        ...
```

### 6.4 PermissionPolicy

位置建议：`backend/permissions/policy.py`

```python
class PermissionPolicy:
    def evaluate(self, action: str, payload: dict) -> PermissionDecision:
        ...
```

返回值应包含：

- `decision`：`allow`、`ask`、`deny`
- `risk_level`
- `reason`

### 6.5 MemoryStore

位置建议：`backend/memory/sqlite_store.py`

```python
class MemoryStore:
    def add(self, record: MemoryRecord) -> MemoryRecord:
        ...

    def search(self, query: str, kind: str | None = None, limit: int = 20) -> list[MemoryRecord]:
        ...

    def delete(self, memory_id: str) -> bool:
        ...
```

### 6.6 ScreenCapture

位置建议：`backend/observer/screen_capture.py`

```python
class ScreenCapture:
    def capture(self) -> CapturedImage:
        ...
```

`CapturedImage` 至少包含：

- `image_path`
- `captured_at`
- `width`
- `height`
- `scale`

### 6.7 ScreenBuffer

位置建议：`backend/observer/screen_buffer.py`

```python
class ScreenBuffer:
    def add(self, frame: ObservationFrame) -> None:
        ...

    def latest(self) -> ObservationFrame | None:
        ...

    def list(self, limit: int = 20) -> list[ObservationFrame]:
        ...
```

### 6.8 WindowTracker

位置建议：`backend/observer/window_tracker.py`

```python
class WindowTracker:
    def current_window(self) -> WindowInfo:
        ...
```

### 6.9 ClipboardTracker

位置建议：`backend/observer/clipboard_tracker.py`

```python
class ClipboardTracker:
    def current_text(self) -> str:
        ...
```

注意：剪贴板属于敏感数据。默认只提交 `has_text` 和 `text_preview`，完整内容需要用户授权。

### 6.10 OcrExtractor

位置建议：`backend/observer/ocr_extractor.py`

```python
class OcrExtractor:
    def extract(self, image_path: str) -> OcrResult:
        ...
```

## 7. A/B 对接清单

成员 A 需要优先定义并实现：

- `POST /api/chat/`
- `GET /api/tools/`
- `POST /api/tools/call`
- `GET /api/permissions/pending`
- `POST /api/permissions/{permission_id}/decision`
- `GET /api/memory/`
- `POST /api/memory/`
- `AgentEngine`
- `ToolRegistry`
- `PermissionPolicy`
- `MemoryStore`

成员 B 需要优先定义并实现：

- `POST /api/observer/frames`
- `GET /api/observer/frames/latest`
- `WS /ws/events`
- `ScreenCapture`
- `ScreenBuffer`
- `WindowTracker`
- `ClipboardTracker`
- `OcrExtractor`
- 前端 `PermissionDialog`
- 前端 `ScreenPreview`
- 前端 `ChatPanel`

双方必须一起确认的数据结构：

- `ObservationFrame`
- `ContextPacket`
- `ToolDefinition`
- `ToolCall`
- `PermissionRequest`
- `MemoryRecord`
- `ChatMessage`

## 8. MVP 调用流程

### 8.1 用户问当前屏幕内容

1. B 定时截屏并 OCR。
2. B 调用 `POST /api/observer/frames` 提交观察帧。
3. 用户在前端发送消息。
4. 前端调用 `POST /api/chat/`，携带最新 `frame_id`。
5. A 构建 `ContextPacket`。
6. Agent 生成回答。
7. 前端显示回答。

### 8.2 Agent 执行高风险工具

1. Agent 决定调用 `shell.run`。
2. `PermissionPolicy` 返回 `ask`。
3. 后端创建 `PermissionRequest`。
4. 通过 `permission.requested` WebSocket 事件通知前端。
5. B 弹出 `PermissionDialog`。
6. 用户允许或拒绝。
7. 前端调用 `POST /api/permissions/{permission_id}/decision`。
8. 后端继续执行工具或标记为 `denied`。

## 9. 当前优先级建议

P0：

- 固定 `ObservationFrame`、`ChatMessage`、`PermissionRequest` 三个模型。
- 跑通 `POST /api/observer/frames` 到 `POST /api/chat/`。
- 跑通权限弹窗闭环。

P1：

- SQLite 存储会话、任务、问答历史和记忆。
- 工具注册和工具调用 API。
- WebSocket 流式回复和实时观察状态。

P2：

- VLM 屏幕理解。
- 向量记忆检索。
- 浏览器上下文增强。
- 更细粒度的权限策略和审计日志。
