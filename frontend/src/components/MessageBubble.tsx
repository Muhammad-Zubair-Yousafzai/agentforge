import { Bot, User } from "lucide-react";
import type { Message } from "../types";
import AgentTrace from "./AgentTrace";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";

interface Props {
  message: Message;
}

export default function MessageBubble({ message }: Props) {
  const isUser = message.role === "user";

  return (
    <div className={`flex gap-3 ${isUser ? "flex-row-reverse" : "flex-row"} mb-6`}>
      {/* Avatar */}
      <div
        className={`w-8 h-8 rounded-full flex-shrink-0 flex items-center justify-center text-white text-xs font-medium ${
          isUser ? "bg-accent" : "bg-surface border border-border"
        }`}
      >
        {isUser ? <User size={14} /> : <Bot size={14} />}
      </div>

      {/* Content */}
      <div className={`flex flex-col max-w-[80%] ${isUser ? "items-end" : "items-start"}`}>
        {/* Agent trace (only on assistant messages) */}
        {!isUser && (message.traceSteps?.length ?? 0) > 0 && (
          <div className="w-full mb-1">
            <AgentTrace
              steps={message.traceSteps ?? []}
              summary={message.summary}
              isStreaming={message.isStreaming ?? false}
            />
          </div>
        )}

        {/* Message bubble */}
        <div
          className={`rounded-2xl px-4 py-3 text-sm leading-relaxed chat-message ${
            isUser
              ? "bg-accent text-white rounded-tr-sm"
              : "bg-card text-gray-200 rounded-tl-sm border border-border"
          }`}
        >
          {message.isStreaming && !message.content ? (
            <TypingIndicator />
          ) : isUser ? (
            <span className="whitespace-pre-wrap">{message.content}</span>
          ) : (
            <ReactMarkdown
              remarkPlugins={[remarkGfm]}
              components={{
                h1: ({ children }) => <h1 className="text-lg font-bold text-white mt-4 mb-2 first:mt-0">{children}</h1>,
                h2: ({ children }) => <h2 className="text-base font-semibold text-white mt-3 mb-2 first:mt-0">{children}</h2>,
                h3: ({ children }) => <h3 className="text-sm font-semibold text-gray-100 mt-3 mb-1 first:mt-0">{children}</h3>,
                p: ({ children }) => <p className="mb-2 last:mb-0">{children}</p>,
                ul: ({ children }) => <ul className="list-disc list-outside ml-4 mb-2 space-y-1">{children}</ul>,
                ol: ({ children }) => <ol className="list-decimal list-outside ml-4 mb-2 space-y-1">{children}</ol>,
                li: ({ children }) => <li className="text-gray-200">{children}</li>,
                strong: ({ children }) => <strong className="font-semibold text-white">{children}</strong>,
                em: ({ children }) => <em className="italic text-gray-300">{children}</em>,
                code: ({ children, className }) => {
                  const isBlock = className?.includes("language-");
                  return isBlock
                    ? <code className="block bg-surface border border-border rounded-lg px-3 py-2 text-xs font-mono text-gray-300 my-2 overflow-x-auto">{children}</code>
                    : <code className="bg-surface border border-border rounded px-1 py-0.5 text-xs font-mono text-accent">{children}</code>;
                },
                pre: ({ children }) => <pre className="my-2">{children}</pre>,
                blockquote: ({ children }) => <blockquote className="border-l-2 border-accent pl-3 text-gray-400 italic my-2">{children}</blockquote>,
                table: ({ children }) => (
                  <div className="overflow-x-auto my-3">
                    <table className="w-full text-xs border-collapse border border-border">{children}</table>
                  </div>
                ),
                thead: ({ children }) => <thead className="bg-surface">{children}</thead>,
                th: ({ children }) => <th className="border border-border px-3 py-2 text-left font-semibold text-gray-100">{children}</th>,
                td: ({ children }) => <td className="border border-border px-3 py-2 text-gray-300">{children}</td>,
                hr: () => <hr className="border-border my-3" />,
              }}
            >
              {message.content}
            </ReactMarkdown>
          )}
        </div>

        {/* Timestamp */}
        <span className="text-muted text-xs mt-1 px-1">
          {new Date(message.timestamp).toLocaleTimeString([], {
            hour: "2-digit",
            minute: "2-digit",
          })}
        </span>
      </div>
    </div>
  );
}

function TypingIndicator() {
  return (
    <span className="flex gap-1 items-center py-0.5">
      <span className="typing-dot w-1.5 h-1.5 rounded-full bg-muted" />
      <span className="typing-dot w-1.5 h-1.5 rounded-full bg-muted" />
      <span className="typing-dot w-1.5 h-1.5 rounded-full bg-muted" />
    </span>
  );
}
