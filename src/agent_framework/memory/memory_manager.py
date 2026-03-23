from agent_framework.config import Settings
from agent_framework.memory.short_term import ConversationBuffer
from agent_framework.memory.long_term import QdrantMemoryStore
from agent_framework.memory.embedder import SentenceTransformerEmbedder
from agent_framework.models.message import MessageRole


class MemoryManager:
    def __init__(self, settings: Settings):
        self.settings = settings
        self.embedder = SentenceTransformerEmbedder(settings)
        self.long_term = QdrantMemoryStore(settings, self.embedder)

    async def init(self) -> None:
        await self.long_term.init_collection()

    def new_buffer(self) -> ConversationBuffer:
        """Create a fresh short-term buffer for a new agent run."""
        return ConversationBuffer(self.settings)

    async def search_relevant(self, query: str, agent_role: str) -> str:
        """
        Search long-term memory and return a formatted memory block string.
        Returns empty string if no relevant memories found.
        """
        results = await self.long_term.search(
            query=query,
            top_k=self.settings.memory_top_k,
            score_threshold=self.settings.memory_score_threshold,
            agent_role=agent_role,
        )

        if not results:
            return ""

        lines = []
        for i, r in enumerate(results, 1):
            lines.append(f"{i}. {r['text'][:500]}")  # cap per memory at 500 chars
        return "\n".join(lines)

    async def persist(self, text: str, agent_role: str, task_id: str) -> str:
        """Store agent output in long-term memory. Returns point ID."""
        return await self.long_term.upsert(
            text=text,
            metadata={"agent_role": agent_role, "task_id": task_id},
        )
