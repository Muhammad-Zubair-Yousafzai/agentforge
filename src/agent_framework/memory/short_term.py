from agent_framework.config import Settings
from agent_framework.models.message import Conversation, Message, MessageRole


class ConversationBuffer:
    """
    Sliding-window conversation history with a token budget.
    When the budget is exceeded, the oldest non-system messages are dropped.
    """

    def __init__(self, settings: Settings):
        self.max_tokens = settings.max_short_term_tokens
        self.conversation = Conversation()

    def add(self, role: MessageRole, content: str, tool_call_id: str | None = None) -> Message:
        msg = self.conversation.add(role, content, tool_call_id=tool_call_id)
        self._trim()
        return msg

    def set_system(self, content: str) -> None:
        """Replace or set the system message (always kept at position 0)."""
        if self.conversation.messages and self.conversation.messages[0].role == MessageRole.SYSTEM:
            self.conversation.messages[0] = Message(role=MessageRole.SYSTEM, content=content)
        else:
            self.conversation.messages.insert(0, Message(role=MessageRole.SYSTEM, content=content))

    def get_messages(self) -> list[Message]:
        return self.conversation.messages

    def to_ollama_list(self) -> list[dict]:
        return self.conversation.to_ollama_list()

    def token_count(self) -> int:
        return self.conversation.token_estimate()

    def _trim(self) -> None:
        """Drop oldest non-system messages when over budget."""
        while self.token_count() > self.max_tokens and len(self.conversation.messages) > 2:
            # Find first non-system message and remove it
            for i, msg in enumerate(self.conversation.messages):
                if msg.role != MessageRole.SYSTEM:
                    self.conversation.messages.pop(i)
                    break

    def clear(self) -> None:
        system = None
        if self.conversation.messages and self.conversation.messages[0].role == MessageRole.SYSTEM:
            system = self.conversation.messages[0]
        self.conversation.messages = [system] if system else []
