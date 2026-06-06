import {
  ChevronLeft,
  ChevronRight,
  Database,
  FileSpreadsheet,
  Plus,
  Sparkles,
  Trash2,
  Upload,
} from "lucide-react";
import { useRef } from "react";
import type { DatasetInfo } from "../types";
import UserMenu from "./UserMenu";

interface Props {
  datasets: DatasetInfo[];
  activeId: string | null;
  collapsed: boolean;
  onToggle: () => void;
  onSelect: (id: string) => void;
  onUpload: (file: File) => void;
  onDelete: (id: string) => void;
  uploading: boolean;
}

export default function Sidebar({
  datasets,
  activeId,
  collapsed,
  onToggle,
  onSelect,
  onUpload,
  onDelete,
  uploading,
}: Props) {
  const fileRef = useRef<HTMLInputElement>(null);

  if (collapsed) {
    return (
      <div className="flex w-12 flex-col items-center border-r border-surface-border bg-surface py-4">
        <button
          onClick={onToggle}
          className="rounded-lg p-2 text-gray-400 hover:bg-surface-hover hover:text-white"
        >
          <ChevronRight className="h-5 w-5" />
        </button>
        <button
          onClick={() => fileRef.current?.click()}
          className="mt-4 rounded-lg p-2 text-gray-400 hover:bg-surface-hover hover:text-sage-400"
          title="Upload CSV"
        >
          <Upload className="h-5 w-5" />
        </button>
        <input
          ref={fileRef}
          type="file"
          accept=".csv"
          className="hidden"
          onChange={(e) => {
            const f = e.target.files?.[0];
            if (f) onUpload(f);
            e.target.value = "";
          }}
        />
      </div>
    );
  }

  return (
    <aside className="flex w-72 shrink-0 flex-col border-r border-surface-border bg-surface">
      <div className="flex items-center justify-between border-b border-surface-border px-4 py-4">
        <div className="flex items-center gap-2">
          <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-sage-600">
            <Sparkles className="h-4 w-4 text-white" />
          </div>
          <div>
            <h1 className="text-sm font-bold text-white">DataSage</h1>
            <p className="text-[10px] text-gray-500">AI Analytics</p>
          </div>
        </div>
        <button
          onClick={onToggle}
          className="rounded-lg p-1.5 text-gray-400 hover:bg-surface-hover hover:text-white"
        >
          <ChevronLeft className="h-4 w-4" />
        </button>
      </div>

      <div className="p-3">
        <button
          onClick={() => fileRef.current?.click()}
          disabled={uploading}
          className="flex w-full items-center justify-center gap-2 rounded-xl border border-dashed border-surface-border bg-surface-card px-4 py-3 text-sm font-medium text-gray-300 transition hover:border-sage-500/50 hover:bg-surface-hover hover:text-white disabled:opacity-50"
        >
          {uploading ? (
            <span className="animate-pulse">Uploading…</span>
          ) : (
            <>
              <Plus className="h-4 w-4" />
              Upload CSV
            </>
          )}
        </button>
        <input
          ref={fileRef}
          type="file"
          accept=".csv"
          className="hidden"
          onChange={(e) => {
            const f = e.target.files?.[0];
            if (f) onUpload(f);
            e.target.value = "";
          }}
        />
      </div>

      <div className="flex-1 overflow-y-auto px-3 pb-3">
        <p className="mb-2 px-1 text-[10px] font-semibold uppercase tracking-wider text-gray-600">
          Datasets
        </p>
        {datasets.length === 0 && (
          <p className="px-1 text-xs text-gray-600">No datasets yet</p>
        )}
        <div className="space-y-1">
          {datasets.map((ds) => (
            <div
              key={ds.id}
              className={`group flex items-center gap-2 rounded-xl px-3 py-2.5 transition cursor-pointer ${
                activeId === ds.id
                  ? "bg-sage-600/15 border border-sage-500/30"
                  : "hover:bg-surface-hover border border-transparent"
              }`}
              onClick={() => onSelect(ds.id)}
            >
              {ds.is_demo ? (
                <FileSpreadsheet className="h-4 w-4 shrink-0 text-sage-400" />
              ) : (
                <Database className="h-4 w-4 shrink-0 text-blue-400" />
              )}
              <div className="min-w-0 flex-1">
                <p className="truncate text-sm font-medium text-gray-200">
                  {ds.name}
                </p>
                <p className="text-[10px] text-gray-500">
                  {ds.row_count.toLocaleString()} rows · {ds.column_count} cols
                  {ds.is_demo && " · Demo"}
                </p>
              </div>
              {!ds.is_demo && (
                <button
                  onClick={(e) => {
                    e.stopPropagation();
                    onDelete(ds.id);
                  }}
                  className="hidden rounded p-1 text-gray-500 hover:bg-red-500/10 hover:text-red-400 group-hover:block"
                >
                  <Trash2 className="h-3.5 w-3.5" />
                </button>
              )}
            </div>
          ))}
        </div>
      </div>
      <UserMenu />
    </aside>
  );
}
