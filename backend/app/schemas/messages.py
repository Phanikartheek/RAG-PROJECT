from datetime import datetime, timezone
from enum import Enum
from typing import Any
from uuid import uuid4

from pydantic import BaseModel, Field


class AgentRole(str, Enum):
    manager = "manager"
    research = "research"
    architecture = "architecture"
    coding = "coding"
    testing = "testing"
    documentation = "documentation"
    evaluation = "evaluation"


class MessageType(str, Enum):
    task_request = "task_request"
    task_response = "task_response"
    agent_status = "agent_status"
    shared_context = "shared_context"


class AgentMessage(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid4()))
    type: MessageType
    sender: AgentRole
    recipient: AgentRole | None = None
    task_id: str | None = None
    content: str
    metadata: dict[str, Any] = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class WorkflowRequest(BaseModel):
    goal: str
    project_id: str | None = None
    top_k: int = 4
    model: str | None = None


class AgentOutput(BaseModel):
    role: AgentRole
    title: str
    content: str
    score: float | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)


class WorkflowResponse(BaseModel):
    goal: str
    final_response: str
    outputs: list[AgentOutput]
    messages: list[AgentMessage]
    metrics: dict[str, Any] = Field(default_factory=dict)
