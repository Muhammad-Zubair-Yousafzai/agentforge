from enum import Enum
from pydantic import BaseModel, Field
from typing import Optional
import uuid


class MessageRole(str, Enum):
    SYSTEM = "system"
    USER = "user"
    ASSISTANT = "assistant"
    TOOL = "tool"


class TokenUsage(BaseModel):
    prompt_tokens: int = 0
    completion_tokens: int = 0

    @property
    def total(self) -> int:
        return self.prompt_tokens + self.completion_tokens


class Message(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    role: MessageRole
    content: str
    tool_call_id: Optional[str] = None

    def to_ollama_dict(self) -> dict:
        d = {"role": self.role.value, "content": self.content}
        if self.tool_call_id:
            d["tool_call_id"] = self.tool_call_id
        return d


class Conversation(BaseModel):
    messages: list[Message] = Field(default_factory=list)

    def add(self, role: MessageRole, content: str, tool_call_id: Optional[str] = None) -> Message:
        msg = Message(role=role, content=content, tool_call_id=tool_call_id)
        self.messages.append(msg)
        return msg

    def to_ollama_list(self) -> list[dict]:
        return [m.to_ollama_dict() for m in self.messages]

    def token_estimate(self) -> int:
        """Rough estimate: 1 token ≈ 4 characters."""
        return sum(len(m.content) // 4 for m in self.messages)
