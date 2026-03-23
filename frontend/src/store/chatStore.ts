import { create } from "zustand";
import { persist } from "zustand/middleware";
import type { Conversation, Message, TraceStep, TraceSummary } from "../types";

interface ChatState {
  conversations: Conversation[];
  activeId: string | null;

  // Actions
  newConversation: () => string;
  setActive: (id: string) => void;
  deleteConversation: (id: string) => void;
  addMessage: (convId: string, msg: Message) => void;
  appendStreamingContent: (convId: string, msgId: string, chunk: string) => void;
  addTraceStep: (convId: string, msgId: string, step: TraceStep) => void;
  updateTraceStep: (convId: string, msgId: string, stepId: string, update: Partial<TraceStep>) => void;
  finalizeMessage: (convId: string, msgId: string, content: string, summary?: TraceSummary) => void;
  getActive: () => Conversation | null;
}

const generateId = () => Math.random().toString(36).slice(2, 10);

export const useChatStore = create<ChatState>()(
  persist(
    (set, get) => ({
      conversations: [],
      activeId: null,

      newConversation: () => {
        const id = generateId();
        const conv: Conversation = {
          id,
          title: "New Chat",
          messages: [],
          createdAt: new Date(),
          updatedAt: new Date(),
        };
        set((s) => ({ conversations: [conv, ...s.conversations], activeId: id }));
        return id;
      },

      setActive: (id) => set({ activeId: id }),

      deleteConversation: (id) =>
        set((s) => {
          const filtered = s.conversations.filter((c) => c.id !== id);
          const newActive =
            s.activeId === id ? (filtered[0]?.id ?? null) : s.activeId;
          return { conversations: filtered, activeId: newActive };
        }),

      addMessage: (convId, msg) =>
        set((s) => ({
          conversations: s.conversations.map((c) =>
            c.id === convId
              ? {
                  ...c,
                  messages: [...c.messages, msg],
                  title:
                    c.messages.length === 0 && msg.role === "user"
                      ? msg.content.slice(0, 40)
                      : c.title,
                  updatedAt: new Date(),
                }
              : c
          ),
        })),

      appendStreamingContent: (convId, msgId, chunk) =>
        set((s) => ({
          conversations: s.conversations.map((c) =>
            c.id === convId
              ? {
                  ...c,
                  messages: c.messages.map((m) =>
                    m.id === msgId ? { ...m, content: m.content + chunk } : m
                  ),
                }
              : c
          ),
        })),

      addTraceStep: (convId, msgId, step) =>
        set((s) => ({
          conversations: s.conversations.map((c) =>
            c.id === convId
              ? {
                  ...c,
                  messages: c.messages.map((m) =>
                    m.id === msgId
                      ? { ...m, traceSteps: [...(m.traceSteps ?? []), step] }
                      : m
                  ),
                }
              : c
          ),
        })),

      updateTraceStep: (convId, msgId, stepId, update) =>
        set((s) => ({
          conversations: s.conversations.map((c) =>
            c.id === convId
              ? {
                  ...c,
                  messages: c.messages.map((m) =>
                    m.id === msgId
                      ? {
                          ...m,
                          traceSteps: (m.traceSteps ?? []).map((ts) =>
                            ts.id === stepId ? { ...ts, ...update } : ts
                          ),
                        }
                      : m
                  ),
                }
              : c
          ),
        })),

      finalizeMessage: (convId, msgId, content, summary) =>
        set((s) => ({
          conversations: s.conversations.map((c) =>
            c.id === convId
              ? {
                  ...c,
                  messages: c.messages.map((m) =>
                    m.id === msgId
                      ? { ...m, content, summary, isStreaming: false }
                      : m
                  ),
                }
              : c
          ),
        })),

      getActive: () => {
        const { conversations, activeId } = get();
        return conversations.find((c) => c.id === activeId) ?? null;
      },
    }),
    {
      name: "agentforge-chats",
      // Don't persist streaming state
      partialize: (s) => ({
        conversations: s.conversations.map((c) => ({
          ...c,
          messages: c.messages.map((m) => ({ ...m, isStreaming: false })),
        })),
        activeId: s.activeId,
      }),
    }
  )
);
