"""Agent runtime state models.

This file only defines data structures used during one agent turn.
It should not contain the JarvisAgent class, LangGraph code, or concrete
tool/planner/router implementations.
"""

from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum
from typing import Any

from pydantic import BaseModel, Field

from backend.permissions.risk_level import RiskLevel


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class AgentStatus(str, Enum):
    IDLE = "idle"
    RECEIVED = "received"
    BUILDING_CONTEXT = "building_context"
    PLANNING = "planning"
    WAITING_PERMISSION = "waiting_permission"
    EXECUTING_TOOL = "executing_tool"
    RESPONDING = "responding"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class MessageRole(str, Enum):
    SYSTEM = "system"
    USER = "user"
    ASSISTANT = "assistant"
    TOOL = "tool"


class StepStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    SKIPPED = "skipped"


class ToolCallStatus(str, Enum):
    PENDING = "pending"
    REQUIRES_PERMISSION = "requires_permission"
    RUNNING = "running"
    SUCCEEDED = "succeeded"
    FAILED = "failed"
    DENIED = "denied"
    CANCELLED = "cancelled"


class PermissionStatus(str, Enum):
    PENDING = "pending"
    APPROVED = "approved"
    DENIED = "denied"
    EXPIRED = "expired"


class AgentEventType(str, Enum):
    STATE_CHANGED = "state_changed"
    MESSAGE_DELTA = "message_delta"
    MESSAGE_COMPLETED = "message_completed"
    TOOL_STARTED = "tool_started"
    TOOL_COMPLETED = "tool_completed"
    TOOL_FAILED = "tool_failed"
    PERMISSION_REQUIRED = "permission_required"
    ERROR = "error"


class AgentMessage(BaseModel):
    id: str
    role: MessageRole
    content: str
    created_at: datetime = Field(default_factory=utc_now)
    metadata: dict[str, Any] = Field(default_factory=dict)


class ObservationState(BaseModel):
    # 帧数
    frame_id: str | None = None
    captured_at: datetime | None = None

    # 照片
    image_path: str | None = None
    thumbnail_path: str | None = None

    # 屏幕
    screen_width: int | None = None
    screen_height: int | None = None
    screen_scale: float | None = None

    # 当下的页面
    active_window_title: str | None = None
    active_app_name: str | None = None
    active_process_name: str | None = None
    active_pid: int | None = None

    # OCR结果
    ocr_text: str = ""
    ocr_blocks: list[dict[str, Any]] = Field(default_factory=list)

    # 浏览器网页
    browser_url: str | None = None
    browser_title: str | None = None

    # 粘贴版
    clipboard_has_text: bool = False
    clipboard_preview: str | None = None


class ContextState(BaseModel):
    summary: str = ""
    visible_text: str = ""

    active_window: str | None = None
    active_app_name: str | None = None
    browser_url: str | None = None

    selected_text: str | None = None
    recent_frame_ids: list[str] = Field(default_factory=list)

    metadata: dict[str, Any] = Field(default_factory=dict)


class PlanStep(BaseModel):
    id: str
    description: str

    status: StepStatus = StepStatus.PENDING
    tool_name: str | None = None
    reason: str | None = None
    result_summary: str | None = None

    created_at: datetime = Field(default_factory=utc_now)
    updated_at: datetime = Field(default_factory=utc_now)


class ToolCallState(BaseModel):
    id: str
    tool_name: str
    arguments: dict[str, Any] = Field(default_factory=dict)

    risk_level: RiskLevel = RiskLevel.LOW
    status: ToolCallStatus = ToolCallStatus.PENDING

    result: dict[str, Any] | None = None
    error: str | None = None

    permission_request_id: str | None = None

    created_at: datetime = Field(default_factory=utc_now)
    updated_at: datetime = Field(default_factory=utc_now)


class PermissionRequestState(BaseModel):
    id: str
    action: str
    risk_level: RiskLevel
    reason: str

    payload_preview: dict[str, Any] = Field(default_factory=dict)
    status: PermissionStatus = PermissionStatus.PENDING

    created_at: datetime = Field(default_factory=utc_now)
    resolved_at: datetime | None = None


class MemoryHitState(BaseModel):
    id: str
    kind: str
    key: str
    value: str

    score: float | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)


class MemoryWriteState(BaseModel):
    kind: str
    key: str
    value: str

    source: str = "agent"
    metadata: dict[str, Any] = Field(default_factory=dict)


class ErrorState(BaseModel):
    code: str
    message: str
    details: dict[str, Any] = Field(default_factory=dict)


class AgentInput(BaseModel):
    session_id: str
    message: str

    turn_id: str | None = None
    observation: ObservationState | None = None
    context: ContextState | None = None

    metadata: dict[str, Any] = Field(default_factory=dict)


class AgentState(BaseModel):
    session_id: str
    turn_id: str
    user_message: str

    status: AgentStatus = AgentStatus.RECEIVED
    messages: list[AgentMessage] = Field(default_factory=list)

    observation: ObservationState | None = None
    context: ContextState | None = None

    plan: list[PlanStep] = Field(default_factory=list)
    current_step_index: int = 0

    tool_calls: list[ToolCallState] = Field(default_factory=list)
    pending_permission: PermissionRequestState | None = None

    memory_hits: list[MemoryHitState] = Field(default_factory=list)
    memory_writes: list[MemoryWriteState] = Field(default_factory=list)

    final_response: str | None = None
    error: ErrorState | None = None

    created_at: datetime = Field(default_factory=utc_now)
    updated_at: datetime = Field(default_factory=utc_now)

    metadata: dict[str, Any] = Field(default_factory=dict)


class AgentOutput(BaseModel):
    session_id: str
    turn_id: str
    status: AgentStatus

    response: str | None = None
    tool_calls: list[ToolCallState] = Field(default_factory=list)
    pending_permission: PermissionRequestState | None = None

    error: ErrorState | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)


class AgentEvent(BaseModel):
    type: AgentEventType
    session_id: str
    turn_id: str

    payload: dict[str, Any] = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=utc_now)