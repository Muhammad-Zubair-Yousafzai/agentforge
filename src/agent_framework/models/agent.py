from enum import Enum
from pydantic import BaseModel, Field
from typing import Optional


class AgentRole(str, Enum):
    ORCHESTRATOR = "orchestrator"
    RESEARCHER = "researcher"
    ANALYST = "analyst"
    SUMMARIZER = "summarizer"


class AgentConfig(BaseModel):
    role: AgentRole
    model: str
    max_iterations: int = 10
    tools: list[str] = Field(default_factory=list)  # tool names


class HandoffRequest(BaseModel):
    from_agent: AgentRole
    to_agent: AgentRole
    task_id: str
    subtask_id: str
    context: str                        # structured context block for next agent
    prior_results: list[str] = Field(default_factory=list)
