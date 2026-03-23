import asyncio
from functools import lru_cache
from typing import List

from sentence_transformers import SentenceTransformer

from agent_framework.config import Settings


class SentenceTransformerEmbedder:
    def __init__(self, settings: Settings):
        self._model_name = settings.embed_model
        self._model: SentenceTransformer | None = None

    def _load(self) -> SentenceTransformer:
        if self._model is None:
            self._model = SentenceTransformer(self._model_name)
        return self._model

    async def encode(self, texts: list[str]) -> list[list[float]]:
        """Run embedding in a thread so we don't block the event loop."""
        loop = asyncio.get_event_loop()
        model = self._load()
        embeddings = await loop.run_in_executor(
            None, lambda: model.encode(texts, convert_to_numpy=True).tolist()
        )
        return embeddings

    async def encode_one(self, text: str) -> list[float]:
        results = await self.encode([text])
        return results[0]
