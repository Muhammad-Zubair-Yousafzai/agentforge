import asyncio
from pathlib import Path
from typing import Any

from agent_framework.config import Settings
from agent_framework.models.tool import ToolResult
from agent_framework.tools.base import BaseTool


class FileReaderTool(BaseTool):
    def __init__(self, settings: Settings):
        self.whitelist = [Path(p) for p in settings.file_read_whitelist]

    @property
    def name(self) -> str:
        return "file_reader"

    @property
    def description(self) -> str:
        return "Read the contents of a local file. Only files in allowed directories can be read."

    @property
    def input_schema(self) -> dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "path": {
                    "type": "string",
                    "description": "Absolute path to the file to read",
                },
                "max_chars": {
                    "type": "integer",
                    "description": "Maximum characters to return (default 4000)",
                    "default": 4000,
                },
            },
            "required": ["path"],
        }

    def _is_allowed(self, path: Path) -> bool:
        return any(
            str(path.resolve()).startswith(str(p.resolve())) for p in self.whitelist
        )

    async def execute(self, tool_call_id: str, path: str, max_chars: int = 4000, **kwargs) -> ToolResult:
        file_path = Path(path)

        if not self._is_allowed(file_path):
            return ToolResult(
                tool_call_id=tool_call_id,
                name=self.name,
                output="",
                success=False,
                error=f"Access denied: {path} is not in an allowed directory.",
            )

        try:
            loop = asyncio.get_event_loop()
            content = await loop.run_in_executor(None, file_path.read_text)
            return ToolResult(
                tool_call_id=tool_call_id,
                name=self.name,
                output=content[:max_chars],
            )
        except FileNotFoundError:
            return ToolResult(
                tool_call_id=tool_call_id,
                name=self.name,
                output="",
                success=False,
                error=f"File not found: {path}",
            )
        except Exception as e:
            return ToolResult(
                tool_call_id=tool_call_id,
                name=self.name,
                output="",
                success=False,
                error=str(e),
            )
