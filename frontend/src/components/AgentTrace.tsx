import { useState } from "react";
import { ChevronDown, ChevronRight, Loader2, CheckCircle2, XCircle, Cpu } from "lucide-react";
import type { TraceStep, TraceSummary } from "../types";

const AGENT_COLORS: Record<string, string> = {
  researcher: "text-blue-400",
  analyst: "text-yellow-400",
  summarizer: "text-green-400",
};

const AGENT_ICONS: Record<string, string> = {
  researcher: "🔍",
  analyst: "📊",
  summarizer: "✍️",
};

interface Props {
  steps: TraceStep[];
  summary?: TraceSummary;
  isStreaming: boolean;
}

export default function AgentTrace({ steps, summary, isStreaming }: Props) {
  const [open, setOpen] = useState(true);

  if (steps.length === 0 && !isStreaming) return null;

  return (
    <div className="mb-3 rounded-lg border border-border bg-card overflow-hidden text-xs">
      {/* Header */}
      <button
        onClick={() => setOpen((o) => !o)}
        className="w-full flex items-center gap-2 px-3 py-2 text-muted hover:text-gray-300 transition-colors"
      >
        <Cpu size={12} />
        <span className="font-medium">Agent Activity</span>
        {isStreaming && (
          <span className="ml-1 text-accent flex items-center gap-1">
            <Loader2 size={10} className="animate-spin" />
            running
          </span>
        )}
        <span className="ml-auto">
          {open ? <ChevronDown size={12} /> : <ChevronRight size={12} />}
        </span>
      </button>

      {open && (
        <div className="px-3 pb-2 space-y-1 border-t border-border pt-2">
          {steps.map((step) => (
            <div
              key={step.id}
              className="trace-item flex items-center gap-2 py-0.5"
            >
              {step.status === "running" ? (
                <Loader2 size={11} className="animate-spin text-accent flex-shrink-0" />
              ) : step.status === "done" ? (
                <CheckCircle2 size={11} className="text-green-500 flex-shrink-0" />
              ) : (
                <XCircle size={11} className="text-red-400 flex-shrink-0" />
              )}
              <span className={`font-medium ${AGENT_COLORS[step.agent] ?? "text-gray-400"}`}>
                {AGENT_ICONS[step.agent] ?? "•"} {step.agent}
              </span>
              <span className="text-muted capitalize">{step.status}</span>
            </div>
          ))}

          {/* Summary stats */}
          {summary && (
            <div className="mt-2 pt-2 border-t border-border flex gap-4 text-muted">
              <span>⚡ {summary.total_duration_ms}ms</span>
              <span>🔤 {summary.total_tokens} tokens</span>
              <span>🔧 {summary.tool_calls} tools</span>
              <span>💭 {summary.llm_calls} LLM calls</span>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
