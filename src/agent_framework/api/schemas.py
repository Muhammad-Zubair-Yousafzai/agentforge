from pydantic import BaseModel, Field
from typing import Optional
from agent_framework.models.task import TaskStatus


class RunTaskRequest(BaseModel):
    task: str = Field(..., description="The task for the agent system to execute", min_length=1)


class TaskResultResponse(BaseModel):
    task_id: str
    status: TaskStatus
    output: str
    agent_role: str
    tool_calls_made: int
    error: Optional[str] = None


class MemorySearchRequest(BaseModel):
    query: str
    agent_role: Optional[str] = None
    top_k: int = Field(default=5, ge=1, le=20)


class MemorySearchResult(BaseModel):
    text: str
    score: float
    agent_role: Optional[str] = None
    task_id: Optional[str] = None


class TraceSummaryResponse(BaseModel):
    trace_id: str
    total_spans: int
    llm_calls: int
    tool_calls: int
    total_tokens: int
    total_duration_ms: float


class HealthResponse(BaseModel):
    status: str = "ok"
    ollama_host: str
    qdrant_host: str
