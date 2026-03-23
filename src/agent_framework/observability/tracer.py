import contextvars
import json
import time
import uuid
from pathlib import Path
from typing import Optional

from agent_framework.config import Settings
from agent_framework.models.trace import EventType, Span, TraceEvent

# Async-safe context var carries trace_id across coroutines without explicit passing
_current_trace_id: contextvars.ContextVar[Optional[str]] = contextvars.ContextVar(
    "current_trace_id", default=None
)
_current_span_id: contextvars.ContextVar[Optional[str]] = contextvars.ContextVar(
    "current_span_id", default=None
)


class Tracer:
    """
    Singleton-style tracer. Spans are stored in memory and optionally
    exported to JSONL for post-run analysis.
    """

    def __init__(self, settings: Settings):
        self._spans: list[Span] = []
        self._output_dir = Path(settings.trace_output_dir)
        self._output_dir.mkdir(parents=True, exist_ok=True)
        self._listeners: list = []  # callables(Span) for live rendering

    # ── Trace lifecycle ──────────────────────────────────────────────────────

    def new_trace(self) -> str:
        trace_id = str(uuid.uuid4())
        _current_trace_id.set(trace_id)
        _current_span_id.set(None)
        return trace_id

    def current_trace_id(self) -> Optional[str]:
        return _current_trace_id.get()

    # ── Span management ──────────────────────────────────────────────────────

    def start_span(
        self,
        event_type: EventType,
        name: str,
        metadata: Optional[dict] = None,
    ) -> Span:
        trace_id = _current_trace_id.get() or self.new_trace()
        parent_id = _current_span_id.get()

        span = Span(
            trace_id=trace_id,
            parent_id=parent_id,
            event_type=event_type,
            name=name,
            metadata=metadata or {},
        )
        self._spans.append(span)
        _current_span_id.set(span.id)

        for listener in self._listeners:
            listener(span)

        return span

    def end_span(
        self,
        span: Span,
        metadata: Optional[dict] = None,
        error: Optional[str] = None,
    ) -> None:
        span.finish(metadata=metadata, error=error)
        _current_span_id.set(span.parent_id)

        for listener in self._listeners:
            listener(span)

    def add_listener(self, fn) -> None:
        """Register a callable(Span) that fires on every span event."""
        self._listeners.append(fn)

    # ── Export ───────────────────────────────────────────────────────────────

    def export_jsonl(self, trace_id: Optional[str] = None) -> Path:
        spans = [s for s in self._spans if trace_id is None or s.trace_id == trace_id]
        ts = int(time.time())
        path = self._output_dir / f"trace_{trace_id or 'all'}_{ts}.jsonl"
        with open(path, "w") as f:
            for span in spans:
                f.write(json.dumps(span.model_dump()) + "\n")
        return path

    def get_spans(self, trace_id: Optional[str] = None) -> list[Span]:
        if trace_id is None:
            return list(self._spans)
        return [s for s in self._spans if s.trace_id == trace_id]

    def summary(self, trace_id: str) -> dict:
        spans = self.get_spans(trace_id)
        llm_spans = [s for s in spans if s.event_type == EventType.LLM_CALL_END]
        tool_spans = [s for s in spans if s.event_type == EventType.TOOL_CALL_END]
        total_tokens = sum(s.metadata.get("total_tokens", 0) for s in llm_spans)
        total_duration = sum(s.duration_ms or 0 for s in spans if s.end_time)
        return {
            "trace_id": trace_id,
            "total_spans": len(spans),
            "llm_calls": len(llm_spans),
            "tool_calls": len(tool_spans),
            "total_tokens": total_tokens,
            "total_duration_ms": round(total_duration, 2),
        }
