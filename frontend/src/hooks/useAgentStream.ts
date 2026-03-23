import { useCallback } from "react";
import { useChatStore } from "../store/chatStore";
import type { AgentEvent, Message, TraceStep } from "../types";
import type { AttachedFile } from "../components/InputBar";

const generateId = () => Math.random().toString(36).slice(2, 10);

function buildTaskInput(userInput: string, attachment?: AttachedFile): string {
  if (!attachment) return userInput;

  // Cap file content at 12k chars to stay within context window
  const cap = 12000;
  const truncated = attachment.text.length > cap
    ? attachment.text.slice(0, cap) + `\n\n[... truncated at ${cap} chars]`
    : attachment.text;

  const header = `[Attached file: ${attachment.name}]\n${"─".repeat(40)}\n${truncated}\n${"─".repeat(40)}\n\n`;
  return header + (userInput || `Analyze the attached file "${attachment.name}" and provide a detailed summary.`);
}

export function useAgentStream() {
  const store = useChatStore();

  const sendMessage = useCallback(
    async (convId: string, userInput: string, attachment?: AttachedFile) => {
      const taskInput = buildTaskInput(userInput, attachment);

      // User message shows only what the user typed + filename chip
      const displayContent = attachment
        ? (userInput ? `📎 ${attachment.name}\n\n${userInput}` : `📎 ${attachment.name}`)
        : userInput;

      const userMsg: Message = {
        id: generateId(),
        role: "user",
        content: displayContent,
        timestamp: new Date(),
      };
      store.addMessage(convId, userMsg);

      // Add placeholder assistant message
      const assistantMsgId = generateId();
      const assistantMsg: Message = {
        id: assistantMsgId,
        role: "assistant",
        content: "",
        timestamp: new Date(),
        traceSteps: [],
        isStreaming: true,
      };
      store.addMessage(convId, assistantMsg);

      try {
        const response = await fetch(`/tasks/stream`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ task: taskInput }),
        });

        if (!response.ok) throw new Error(`HTTP ${response.status}`);

        const reader = response.body!.getReader();
        const decoder = new TextDecoder();
        let buffer = "";

        while (true) {
          const { done, value } = await reader.read();
          if (done) break;

          buffer += decoder.decode(value, { stream: true });
          const lines = buffer.split("\n");
          buffer = lines.pop() ?? "";

          for (const line of lines) {
            if (!line.startsWith("data: ")) continue;
            const raw = line.slice(6).trim();
            if (!raw) continue;

            try {
              const event: AgentEvent = JSON.parse(raw);
              handleEvent(event, convId, assistantMsgId, store);
            } catch {
              // malformed chunk, skip
            }
          }
        }
      } catch (err: any) {
        store.finalizeMessage(
          convId,
          assistantMsgId,
          `Error: ${err.message ?? "Failed to connect to AgentForge API. Is the server running?"}`
        );
      }
    },
    [store]
  );

  return { sendMessage };
}

function handleEvent(
  event: AgentEvent,
  convId: string,
  msgId: string,
  store: ReturnType<typeof useChatStore.getState>
) {
  switch (event.event) {
    case "agent_dispatched": {
      const step: TraceStep = {
        id: event.subtask_id,
        agent: event.agent,
        status: "running",
        subtask_id: event.subtask_id,
      };
      store.addTraceStep(convId, msgId, step);
      break;
    }

    case "agent_completed": {
      store.updateTraceStep(convId, msgId, event.subtask_id, {
        status: event.status === "completed" ? "done" : "error",
      });
      break;
    }

    case "done": {
      store.finalizeMessage(convId, msgId, event.output);
      break;
    }

    case "task_completed": {
      // summary will be set when "done" fires, but store it early
      break;
    }

    case "error": {
      store.finalizeMessage(convId, msgId, `Error: ${event.message}`);
      break;
    }
  }
}
