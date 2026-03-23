import uuid
from typing import Optional

from qdrant_client import AsyncQdrantClient
from qdrant_client.models import (
    Distance,
    PointStruct,
    VectorParams,
    Filter,
    FieldCondition,
    MatchValue,
)

from agent_framework.config import Settings
from agent_framework.memory.embedder import SentenceTransformerEmbedder


class QdrantMemoryStore:
    VECTOR_SIZE = 384  # all-MiniLM-L6-v2 output size

    def __init__(self, settings: Settings, embedder: SentenceTransformerEmbedder):
        self.settings = settings
        self.embedder = embedder
        self._client = AsyncQdrantClient(
            host=settings.qdrant_host,
            port=settings.qdrant_port,
        )
        self._collection = settings.qdrant_collection

    async def init_collection(self) -> None:
        """Create collection if it doesn't exist."""
        collections = await self._client.get_collections()
        names = [c.name for c in collections.collections]
        if self._collection not in names:
            await self._client.create_collection(
                collection_name=self._collection,
                vectors_config=VectorParams(size=self.VECTOR_SIZE, distance=Distance.COSINE),
            )

    async def upsert(self, text: str, metadata: dict) -> str:
        """Embed and store a memory. Returns the point ID."""
        vector = await self.embedder.encode_one(text)
        point_id = str(uuid.uuid4())
        await self._client.upsert(
            collection_name=self._collection,
            points=[PointStruct(id=point_id, vector=vector, payload={"text": text, **metadata})],
        )
        return point_id

    async def search(
        self,
        query: str,
        top_k: int = 3,
        score_threshold: float = 0.5,
        agent_role: Optional[str] = None,
    ) -> list[dict]:
        """Semantic search. Returns list of {text, score, metadata} dicts."""
        vector = await self.embedder.encode_one(query)

        query_filter = None
        if agent_role:
            query_filter = Filter(
                must=[FieldCondition(key="agent_role", match=MatchValue(value=agent_role))]
            )

        results = await self._client.query_points(
            collection_name=self._collection,
            query=vector,
            limit=top_k,
            score_threshold=score_threshold,
            query_filter=query_filter,
            with_payload=True,
        )

        return [
            {"text": r.payload.get("text", ""), "score": r.score, **r.payload}
            for r in results.points
        ]

    async def delete(self, point_id: str) -> None:
        from qdrant_client.models import PointIdsList
        await self._client.delete(
            collection_name=self._collection,
            points_selector=PointIdsList(points=[point_id]),
        )
