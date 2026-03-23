import { useEffect, useRef } from "react";
import { useChatStore } from "../store/chatStore";
import MessageBubble from "./MessageBubble";
import InputBar, { type AttachedFile } from "./InputBar";
import { useAgentStream } from "../hooks/useAgentStream";

const SUGGESTIONS = [
  "Research the latest advances in quantum computing",
  "Analyze the pros and cons of microservices architecture",
  "Research AI agent frameworks and compare their approaches",
  "What are the key trends in large language models for 2025?",
];

export default function ChatWindow() {
  const { getActive, activeId, newConversation } = useChatStore();
  const { sendMessage } = useAgentStream();
  const bottomRef = useRef<HTMLDivElement>(null);

  const conversation = getActive();
  const messages = conversation?.messages ?? [];

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages.length, messages[messages.length - 1]?.content]);

  const handleSend = async (text: string, attachment?: AttachedFile) => {
    let convId = activeId;
    if (!convId) {
      convId = newConversation();
    }
    await sendMessage(convId, text, attachment);
  };

  const isEmpty = messages.length === 0;

  return (
    <div className="flex-1 flex flex-col h-screen bg-surface overflow-hidden">
      {/* Header */}
      <div className="border-b border-border px-6 py-3 flex items-center gap-2">
        <img src="/favicon.svg" alt="logo" className="w-5 h-5" />
        <span className="text-sm font-medium text-gray-200">
          {conversation?.title ?? "AgentForge"}
        </span>
      </div>

      {/* Messages */}
      <div className="flex-1 overflow-y-auto px-6 py-6">
        {isEmpty ? (
          <EmptyState onSuggestion={handleSend} />
        ) : (
          <>
            {messages.map((msg) => (
              <MessageBubble key={msg.id} message={msg} />
            ))}
            <div ref={bottomRef} />
          </>
        )}
      </div>

      {/* Input */}
      <div className="border-t border-border px-6 py-4">
        <InputBar onSend={handleSend} disabled={messages.some((m) => m.isStreaming)} />
        <p className="text-center text-muted text-xs mt-2">
          Powered by qwen2.5:7b · Multi-agent orchestration
        </p>
      </div>
    </div>
  );
}

function EmptyState({ onSuggestion }: { onSuggestion: (s: string) => void }) {
  return (
    <div className="flex flex-col items-center justify-center h-full text-center gap-6">
      <div>
        <div className="w-14 h-14 rounded-2xl bg-accent/20 border border-accent/30 flex items-center justify-center mx-auto mb-4">
          <img src="/favicon.svg" alt="logo" className="w-9 h-9" />
        </div>
        <h2 className="text-xl font-semibold text-white mb-1">AgentForge</h2>
        <p className="text-muted text-sm max-w-sm">
          A multi-agent AI system. Each task is broken down and solved by
          specialized agents working together.
        </p>
      </div>

      <div className="grid grid-cols-2 gap-2 max-w-xl w-full">
        {SUGGESTIONS.map((s) => (
          <button
            key={s}
            onClick={() => onSuggestion(s)}
            className="text-left px-3 py-3 rounded-xl border border-border bg-card text-xs text-gray-400 hover:border-accent/50 hover:text-gray-200 transition-colors"
          >
            {s}
          </button>
        ))}
      </div>
    </div>
  );
}
