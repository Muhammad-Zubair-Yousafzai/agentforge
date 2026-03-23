from pydantic import BaseModel, Field
from typing import Any, Optional


class ToolSchema(BaseModel):
    name: str
    description: str
    parameters: dict[str, Any]          # JSON Schema object


class ToolCall(BaseModel):
    id: str
    name: str
    arguments: dict[str, Any] = Field(default_factory=dict)


class ToolResult(BaseModel):
    tool_call_id: str
    name: str
    output: str
    success: bool = True
    error: Optional[str] = None
