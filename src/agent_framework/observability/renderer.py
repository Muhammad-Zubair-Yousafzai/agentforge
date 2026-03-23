from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text
from rich import box

from agent_framework.models.trace import EventType, Span

# Color map per event type
_EVENT_COLORS = {
    EventType.ORCHESTRATOR_START: "bold cyan",
    EventType.ORCHESTRATOR_END: "bold cyan",
    EventType.AGENT_START: "bold green",
    EventType.AGENT_END: "bold green",
    EventType.LLM_CALL_START: "yellow",
    EventType.LLM_CALL_END: "yellow",
    EventType.TOOL_CALL_START: "magenta",
    EventType.TOOL_CALL_END: "magenta",
    EventType.HANDOFF: "bold blue",
    EventType.MEMORY_READ: "dim cyan",
    EventType.MEMORY_WRITE: "dim cyan",
}

_ICONS = {
    EventType.ORCHESTRATOR_START: "🧠",
    EventType.ORCHESTRATOR_END: "✅",
    EventType.AGENT_START: "🤖",
    EventType.AGENT_END: "✓",
    EventType.LLM_CALL_START: "💭",
    EventType.LLM_CALL_END: "💬",
    EventType.TOOL_CALL_START: "🔧",
    EventType.TOOL_CALL_END: "✓",
    EventType.HANDOFF: "↗",
    EventType.MEMORY_READ: "📖",
    EventType.MEMORY_WRITE: "💾",
}


class RichRenderer:
    def __init__(self):
        self.console = Console()

    def on_span(self, span: Span) -> None:
        """Called by Tracer listener on every span event."""
        color = _EVENT_COLORS.get(span.event_type, "white")
        icon = _ICONS.get(span.event_type, "•")

        # Only print on END spans to avoid duplicates, except START for important events
        is_start = span.event_type.value.endswith("_start")
        is_end = span.event_type.value.endswith("_end")

        if is_start and span.event_type in (
            EventType.AGENT_START,
            EventType.ORCHESTRATOR_START,
        ):
            self.console.print(
                f"[{color}]{icon} {span.name}[/{color}]",
                highlight=False,
            )

        elif is_end or span.event_type == EventType.HANDOFF:
            duration = f" ({span.duration_ms}ms)" if span.duration_ms else ""
            extra = ""
            if span.event_type == EventType.LLM_CALL_END:
                tokens = span.metadata.get("total_tokens", "?")
                extra = f" [dim]tokens={tokens}[/dim]"
            if span.event_type == EventType.TOOL_CALL_END:
                tool = span.metadata.get("tool_name", "")
                success = span.metadata.get("success", True)
                status = "✓" if success else "✗"
                extra = f" [dim]{tool} {status}[/dim]"
            if span.error:
                extra += f" [red]ERROR: {span.error[:80]}[/red]"

            self.console.print(
                f"  [{color}]{icon} {span.name}[/{color}][dim]{duration}[/dim]{extra}",
                highlight=False,
            )

    def print_summary(self, summary: dict) -> None:
        table = Table(title="Trace Summary", box=box.ROUNDED)
        table.add_column("Metric", style="cyan")
        table.add_column("Value", style="white")

        for k, v in summary.items():
            table.add_row(str(k).replace("_", " ").title(), str(v))

        self.console.print(table)

    def print_result(self, result: str) -> None:
        self.console.print(
            Panel(result, title="[bold green]Final Result[/bold green]", border_style="green")
        )
