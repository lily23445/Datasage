import { MessageSquare, Plus } from "lucide-react";
import type { ChatSession } from "../types";

interface Props {
  sessions: ChatSession[];
  activeSessionId: string | null;
  onSelect: (id: string | null) => void;
}

export default function SessionList({ sessions, activeSessionId, onSelect }: Props) {
  if (sessions.length === 0) return null;

  return (
    <div className="border-b border-surface-border px-4 py-2">
      <div className="flex items-center gap-2 overflow-x-auto pb-1">
        <button
          onClick={() => onSelect(null)}
          className={`flex shrink-0 items-center gap-1.5 rounded-lg px-3 py-1.5 text-xs transition ${
            !activeSessionId
              ? "bg-sage-600/20 text-sage-300"
              : "text-gray-500 hover:bg-surface-hover hover:text-gray-300"
          }`}
        >
          <Plus className="h-3 w-3" />
          New chat
        </button>
        {sessions.map((s) => (
          <button
            key={s.id}
            onClick={() => onSelect(s.id)}
            className={`flex shrink-0 items-center gap-1.5 rounded-lg px-3 py-1.5 text-xs transition ${
              activeSessionId === s.id
                ? "bg-sage-600/20 text-sage-300"
                : "text-gray-500 hover:bg-surface-hover hover:text-gray-300"
            }`}
          >
            <MessageSquare className="h-3 w-3" />
            <span className="max-w-[120px] truncate">{s.title}</span>
          </button>
        ))}
      </div>
    </div>
  );
}
