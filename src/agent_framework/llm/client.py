import asyncio
import json
import time
from typing import AsyncIterator, Optional

import ollama
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type

from agent_framework.config import Settings
from agent_framework.models.message import Conversation, TokenUsage
from agent_framework.models.tool import ToolCall, ToolSchema


class OllamaClient:
    def __init__(self, settings: Settings):
        self.settings = settings
        self._client = ollama.AsyncClient(host=settings.ollama_host)

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        retry=retry_if_exception_type((ConnectionError, TimeoutError, Exception)),
        reraise=True,
    )
    async def chat(
        self,
        conversation: Conversation,
        model: Optional[str] = None,
        tools: Optional[list[ToolSchema]] = None,
    ) -> tuple[str, Optional[ToolCall], TokenUsage]:
        """
        Send conversation to Ollama and return (response_text, tool_call_or_none, token_usage).
        """
        model = model or self.settings.orchestrator_model
        messages = conversation.to_ollama_list()

        kwargs: dict = {"model": model, "messages": messages}

        if tools:
            kwargs["tools"] = [self._format_tool(t) for t in tools]

        response = await self._client.chat(**kwargs)

        message = response.message
        usage = TokenUsage(
            prompt_tokens=getattr(response, "prompt_eval_count", 0) or 0,
            completion_tokens=getattr(response, "eval_count", 0) or 0,
        )

        tool_call = self._extract_tool_call(message)
        text = message.content or ""

        return text, tool_call, usage

    async def chat_stream(
        self,
        conversation: Conversation,
        model: Optional[str] = None,
    ) -> AsyncIterator[str]:
        """Stream tokens from Ollama."""
        model = model or self.settings.orchestrator_model
        messages = conversation.to_ollama_list()

        async for chunk in await self._client.chat(
            model=model,
            messages=messages,
            stream=True,
        ):
            token = chunk.message.content or ""
            if token:
                yield token

    def _format_tool(self, tool: ToolSchema) -> dict:
        return {
            "type": "function",
            "function": {
                "name": tool.name,
                "description": tool.description,
                "parameters": tool.parameters,
            },
        }

    def _extract_tool_call(self, message) -> Optional[ToolCall]:
        if not hasattr(message, "tool_calls") or not message.tool_calls:
            return None
        tc = message.tool_calls[0]
        return ToolCall(
            id=str(time.time()),
            name=tc.function.name,
            arguments=tc.function.arguments if isinstance(tc.function.arguments, dict)
                      else json.loads(tc.function.arguments or "{}"),
        )
