export type MessageRole = "user" | "assistant";

export type AgentEvent =
  | { event: "task_started"; task_id: string; input: string }
  | { event: "plan_ready"; subtasks: SubTask[] }
  | { event: "wave_start"; wave: number; tasks: string[] }
  | { event: "agent_dispatched"; agent: string; subtask_id: string }
  | { event: "agent_completed"; agent: string; subtask_id: string; status: string }
  | { event: "task_completed"; task_id: string; summary: TraceSummary }
  | { event: "done"; output: string }
  | { event: "error"; message: string };

export interface SubTask {
  id: string;
  type: string;
  input: string;
  depends_on: string[];
  status: string;
}

export interface TraceSummary {
  trace_id: string;
  total_spans: number;
  llm_calls: number;
  tool_calls: number;
  total_tokens: number;
  total_duration_ms: number;
}

export interface TraceStep {
  id: string;
  agent: string;
  status: "running" | "done" | "error";
  subtask_id?: string;
}

export interface Message {
  id: string;
  role: MessageRole;
  content: string;
  timestamp: Date;
  traceSteps?: TraceStep[];
  summary?: TraceSummary;
  isStreaming?: boolean;
}

export interface Conversation {
  id: string;
  title: string;
  messages: Message[];
  createdAt: Date;
  updatedAt: Date;
}
