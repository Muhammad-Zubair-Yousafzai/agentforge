from agent_framework.tools.base import BaseTool
from agent_framework.models.tool import ToolResult, ToolSchema, ToolCall


class ToolRegistry:
    def __init__(self):
        self._tools: dict[str, BaseTool] = {}

    def register(self, tool: BaseTool) -> None:
        self._tools[tool.name] = tool

    def get(self, name: str) -> BaseTool | None:
        return self._tools.get(name)

    def all_names(self) -> list[str]:
        return list(self._tools.keys())

    def schemas(self) -> list[ToolSchema]:
        return [t.to_schema() for t in self._tools.values()]

    async def execute(self, tool_call: ToolCall) -> ToolResult:
        tool = self._tools.get(tool_call.name)
        if not tool:
            return ToolResult(
                tool_call_id=tool_call.id,
                name=tool_call.name,
                output="",
                success=False,
                error=f"Unknown tool: {tool_call.name}. Available: {self.all_names()}",
            )
        try:
            return await tool.execute(tool_call_id=tool_call.id, **tool_call.arguments)
        except Exception as e:
            return ToolResult(
                tool_call_id=tool_call.id,
                name=tool_call.name,
                output="",
                success=False,
                error=str(e),
            )
