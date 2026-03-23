import { useState } from "react";
import { MessageSquare, Plus, Trash2, Search } from "lucide-react";
import { useChatStore } from "../store/chatStore";
import type { Conversation } from "../types";

export default function Sidebar() {
  const { conversations, activeId, newConversation, setActive, deleteConversation } =
    useChatStore();
  const [search, setSearch] = useState("");
  const [hovered, setHovered] = useState<string | null>(null);

  const filtered = conversations.filter((c) =>
    c.title.toLowerCase().includes(search.toLowerCase())
  );

  // Group by date
  const today = new Date();
  const yesterday = new Date(today);
  yesterday.setDate(yesterday.getDate() - 1);

  const groups: { label: string; items: Conversation[] }[] = [
    {
      label: "Today",
      items: filtered.filter(
        (c) => new Date(c.updatedAt).toDateString() === today.toDateString()
      ),
    },
    {
      label: "Yesterday",
      items: filtered.filter(
        (c) => new Date(c.updatedAt).toDateString() === yesterday.toDateString()
      ),
    },
    {
      label: "Older",
      items: filtered.filter((c) => {
        const d = new Date(c.updatedAt);
        return (
          d.toDateString() !== today.toDateString() &&
          d.toDateString() !== yesterday.toDateString()
        );
      }),
    },
  ].filter((g) => g.items.length > 0);

  return (
    <aside className="w-64 flex-shrink-0 bg-sidebar h-screen flex flex-col border-r border-border">
      {/* Logo */}
      <div className="px-4 py-5 flex items-center gap-2 border-b border-border">
        <div className="w-8 h-8 flex items-center justify-center">
          <img src="/favicon.svg" alt="logo" className="w-7 h-7" />
        </div>
        <span className="font-semibold text-white text-sm tracking-wide">
          AgentForge
        </span>
      </div>

      {/* New Chat */}
      <div className="px-3 pt-3">
        <button
          onClick={() => newConversation()}
          className="w-full flex items-center gap-2 px-3 py-2 rounded-lg text-sm text-gray-300 hover:bg-card hover:text-white transition-colors border border-border"
        >
          <Plus size={15} />
          New Chat
        </button>
      </div>

      {/* Search */}
      <div className="px-3 pt-2">
        <div className="relative">
          <Search size={13} className="absolute left-2.5 top-2.5 text-muted" />
          <input
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="Search chats..."
            className="w-full bg-card border border-border rounded-lg pl-8 pr-3 py-1.5 text-xs text-gray-300 placeholder-muted focus:outline-none focus:border-accent"
          />
        </div>
      </div>

      {/* Conversation list */}
      <div className="flex-1 overflow-y-auto px-2 py-2 mt-1">
        {filtered.length === 0 && (
          <p className="text-center text-muted text-xs mt-8">No chats yet</p>
        )}

        {groups.map((group) => (
          <div key={group.label} className="mb-3">
            <p className="text-muted text-xs px-2 py-1 font-medium uppercase tracking-wider">
              {group.label}
            </p>
            {group.items.map((conv) => (
              <div
                key={conv.id}
                onMouseEnter={() => setHovered(conv.id)}
                onMouseLeave={() => setHovered(null)}
                className={`group relative flex items-center gap-2 px-2 py-2 rounded-lg cursor-pointer text-sm transition-colors mb-0.5 ${
                  activeId === conv.id
                    ? "bg-card text-white"
                    : "text-gray-400 hover:bg-card hover:text-gray-200"
                }`}
                onClick={() => setActive(conv.id)}
              >
                <MessageSquare size={13} className="flex-shrink-0 text-muted" />
                <span className="flex-1 truncate text-xs">{conv.title}</span>
                {hovered === conv.id && (
                  <button
                    onClick={(e) => {
                      e.stopPropagation();
                      deleteConversation(conv.id);
                    }}
                    className="p-0.5 rounded hover:text-red-400 text-muted transition-colors"
                  >
                    <Trash2 size={12} />
                  </button>
                )}
              </div>
            ))}
          </div>
        ))}
      </div>

      {/* Footer */}
      <div className="px-3 py-3 border-t border-border">
        <div className="flex items-center gap-2 px-2 py-1.5 rounded-lg text-xs text-muted">
          <div className="w-2 h-2 rounded-full bg-green-500 animate-pulse" />
          <span>qwen2.5:7b · local</span>
        </div>
      </div>
    </aside>
  );
}
