import json
import re
from typing import Any, Optional

from agent_framework.models.tool import ToolCall


def parse_json_block(text: str) -> Optional[dict]:
    """Extract the first JSON object from a string (handles ```json blocks too)."""
    # Try code fence first
    fence = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", text, re.DOTALL)
    if fence:
        try:
            return json.loads(fence.group(1))
        except json.JSONDecodeError:
            pass

    # Try bare JSON object
    match = re.search(r"\{.*\}", text, re.DOTALL)
    if match:
        try:
            return json.loads(match.group())
        except json.JSONDecodeError:
            pass

    return None


def parse_tool_call(text: str) -> Optional[ToolCall]:
    """
    Fallback parser when the LLM returns tool calls as plain JSON text
    instead of using the native tool_calls field.

    Expected format:
        {"tool": "search", "arguments": {"query": "..."}}
    """
    data = parse_json_block(text)
    if not data:
        return None

    name = data.get("tool") or data.get("name") or data.get("function")
    args = data.get("arguments") or data.get("args") or data.get("parameters") or {}

    if not name or not isinstance(args, dict):
        return None

    import time
    return ToolCall(id=str(time.time()), name=name, arguments=args)


def parse_subtask_list(text: str) -> list[dict[str, Any]]:
    """
    Parse a JSON array of subtask objects from LLM output.
    Returns empty list on failure.
    """
    # Try array extraction
    match = re.search(r"\[.*\]", text, re.DOTALL)
    if match:
        try:
            result = json.loads(match.group())
            if isinstance(result, list):
                return result
        except json.JSONDecodeError:
            pass
    return []
