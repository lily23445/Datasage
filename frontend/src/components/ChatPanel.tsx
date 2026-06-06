import { ArrowUp, Loader2, MessageSquare } from "lucide-react";
import { useEffect, useRef, useState } from "react";
import type { ChatMessage, DatasetInfo } from "../types";
import AnalysisCard from "./AnalysisCard";

const SUGGESTIONS = [
  "Which category generated the highest revenue?",
  "What were our monthly sales trends?",
  "Which region has the highest growth rate?",
  "What is the average order value?",
  "Show top 5 products by revenue",
  "Compare revenue between regions",
];

interface Props {
  dataset: DatasetInfo | null;
  messages: ChatMessage[];
  onSend: (question: string) => void;
  loading: boolean;
}

export default function ChatPanel({
  dataset,
  messages,
  onSend,
  loading,
}: Props) {
  const [input, setInput] = useState("");
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    const q = input.trim();
    if (!q || loading || !dataset) return;
    setInput("");
    onSend(q);
  };

  if (!dataset) {
    return (
      <div className="flex flex-1 flex-col items-center justify-center gap-4 p-8">
        <div className="flex h-16 w-16 items-center justify-center rounded-2xl bg-sage-600/10">
          <MessageSquare className="h-8 w-8 text-sage-400" />
        </div>
        <h2 className="text-xl font-semibold text-white">
          Welcome to DataSage
        </h2>
        <p className="max-w-md text-center text-sm text-gray-400">
          Upload any CSV or use the demo dataset, then ask questions in plain
          English. Every answer is computed with verified Pandas operations.
        </p>
      </div>
    );
  }

  return (
    <div className="flex flex-1 flex-col overflow-hidden">
      <div className="flex-1 overflow-y-auto px-6 py-6">
        {messages.length === 0 ? (
          <div className="mx-auto max-w-2xl pt-8">
            <h2 className="text-2xl font-semibold text-white">
              Analyze {dataset.name}
            </h2>
            <p className="mt-2 text-sm text-gray-400">
              {dataset.row_count.toLocaleString()} rows ·{" "}
              {dataset.column_count} columns · Ask anything about your data
            </p>
            <div className="mt-8 grid gap-2 sm:grid-cols-2">
              {SUGGESTIONS.map((s) => (
                <button
                  key={s}
                  onClick={() => onSend(s)}
                  disabled={loading}
                  className="rounded-xl border border-surface-border bg-surface-card px-4 py-3 text-left text-sm text-gray-300 transition hover:border-sage-500/30 hover:bg-surface-hover hover:text-white disabled:opacity-50"
                >
                  {s}
                </button>
              ))}
            </div>
          </div>
        ) : (
          <div className="mx-auto max-w-3xl space-y-6">
            {messages.map((msg) => (
              <div key={msg.id}>
                {msg.role === "user" ? (
                  <div className="flex justify-end">
                    <div className="max-w-[80%] rounded-2xl rounded-br-md bg-sage-600 px-4 py-3 text-sm text-white">
                      {msg.content}
                    </div>
                  </div>
                ) : (
                  <div className="max-w-full">
                    {msg.loading ? (
                      <div className="flex items-center gap-2 text-sm text-gray-400">
                        <Loader2 className="h-4 w-4 animate-spin" />
                        Analyzing with Pandas…
                      </div>
                    ) : msg.response ? (
                      <AnalysisCard response={msg.response} />
                    ) : (
                      <p className="text-sm text-gray-400">{msg.content}</p>
                    )}
                  </div>
                )}
              </div>
            ))}
            <div ref={bottomRef} />
          </div>
        )}
      </div>

      <div className="border-t border-surface-border bg-surface/80 p-4 backdrop-blur">
        <form
          onSubmit={handleSubmit}
          className="mx-auto flex max-w-3xl items-end gap-2"
        >
          <div className="relative flex-1">
            <textarea
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={(e) => {
                if (e.key === "Enter" && !e.shiftKey) {
                  e.preventDefault();
                  handleSubmit(e);
                }
              }}
              placeholder="Ask a question about your data…"
              rows={1}
              className="w-full resize-none rounded-2xl border border-surface-border bg-surface-card px-4 py-3 pr-12 text-sm text-white placeholder-gray-500 outline-none focus:border-sage-500/50 focus:ring-1 focus:ring-sage-500/20"
            />
          </div>
          <button
            type="submit"
            disabled={!input.trim() || loading}
            className="flex h-11 w-11 shrink-0 items-center justify-center rounded-xl bg-sage-600 text-white transition hover:bg-sage-500 disabled:opacity-40"
          >
            {loading ? (
              <Loader2 className="h-5 w-5 animate-spin" />
            ) : (
              <ArrowUp className="h-5 w-5" />
            )}
          </button>
        </form>
        <p className="mx-auto mt-2 max-w-3xl text-center text-[10px] text-gray-600">
          AI determines intent · Pandas computes all numbers · No hallucinated
          calculations
        </p>
      </div>
    </div>
  );
}
