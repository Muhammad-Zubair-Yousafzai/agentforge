from enum import Enum
from pydantic import BaseModel, Field
from typing import Any, Optional
import time
import uuid


class EventType(str, Enum):
    LLM_CALL_START = "llm_call_start"
    LLM_CALL_END = "llm_call_end"
    TOOL_CALL_START = "tool_call_start"
    TOOL_CALL_END = "tool_call_end"
    AGENT_START = "agent_start"
    AGENT_END = "agent_end"
    HANDOFF = "handoff"
    MEMORY_READ = "memory_read"
    MEMORY_WRITE = "memory_write"
    ORCHESTRATOR_START = "orchestrator_start"
    ORCHESTRATOR_END = "orchestrator_end"


class Span(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    trace_id: str
    parent_id: Optional[str] = None
    event_type: EventType
    name: str
    start_time: float = Field(default_factory=time.time)
    end_time: Optional[float] = None
    metadata: dict[str, Any] = Field(default_factory=dict)
    error: Optional[str] = None

    @property
    def duration_ms(self) -> Optional[float]:
        if self.end_time is None:
            return None
        return round((self.end_time - self.start_time) * 1000, 2)

    def finish(self, metadata: Optional[dict] = None, error: Optional[str] = None) -> None:
        self.end_time = time.time()
        if metadata:
            self.metadata.update(metadata)
        if error:
            self.error = error


class TraceEvent(BaseModel):
    trace_id: str
    span: Span
