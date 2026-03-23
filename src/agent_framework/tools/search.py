from typing import Any

try:
    from ddgs import DDGS
except ImportError:
    from duckduckgo_search import DDGS

from agent_framework.config import Settings
from agent_framework.models.tool import ToolResult
from agent_framework.tools.base import BaseTool


class DuckDuckGoSearchTool(BaseTool):
    def __init__(self, settings: Settings):
        self.max_results = settings.search_max_results

    @property
    def name(self) -> str:
        return "search"

    @property
    def description(self) -> str:
        return "Search the web for current information. Use this to find facts, news, or any information you don't already know."

    @property
    def input_schema(self) -> dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "The search query",
                }
            },
            "required": ["query"],
        }

    async def execute(self, tool_call_id: str, query: str, **kwargs) -> ToolResult:
        try:
            results = []
            with DDGS() as ddgs:
                for r in ddgs.text(query, max_results=self.max_results):
                    results.append(f"**{r['title']}**\n{r['href']}\n{r['body']}")

            if not results:
                output = "No results found."
            else:
                output = "\n\n---\n\n".join(results)

            return ToolResult(tool_call_id=tool_call_id, name=self.name, output=output)
        except Exception as e:
            return ToolResult(
                tool_call_id=tool_call_id,
                name=self.name,
                output="",
                success=False,
                error=f"Search failed: {e}",
            )
