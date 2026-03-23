from enum import Enum
from pydantic import BaseModel, Field
from typing import Optional
import uuid


class TaskStatus(str, Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"


class SubTask(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    type: str                           # "research" | "analysis" | "summarize"
    input: str
    depends_on: list[str] = Field(default_factory=list)
    status: TaskStatus = TaskStatus.PENDING


class Task(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    input: str
    status: TaskStatus = TaskStatus.PENDING
    subtasks: list[SubTask] = Field(default_factory=list)


class TaskResult(BaseModel):
    task_id: str
    subtask_id: Optional[str] = None
    agent_role: str
    output: str
    status: TaskStatus = TaskStatus.COMPLETED
    tool_calls_made: int = 0
    error: Optional[str] = None
