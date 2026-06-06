import { Table } from "lucide-react";
import type { DatasetInfo } from "../types";

interface Props {
  dataset: DatasetInfo;
  collapsed: boolean;
  onToggle: () => void;
}

export default function DataPreview({ dataset, collapsed, onToggle }: Props) {
  const cols = dataset.columns.map((c) => c.name);
  const rows = dataset.preview.slice(0, 8);

  return (
    <div className="border-t border-surface-border bg-surface-card">
      <button
        onClick={onToggle}
        className="flex w-full items-center gap-2 px-4 py-2 text-xs font-medium text-gray-400 hover:text-gray-200"
      >
        <Table className="h-3.5 w-3.5" />
        {collapsed ? "Show" : "Hide"} Data Preview —{" "}
        {dataset.row_count.toLocaleString()} rows × {dataset.column_count} columns
      </button>
      {!collapsed && (
      <div className="overflow-x-auto px-4 pb-4">
        <table className="w-full text-left text-xs">
          <thead>
            <tr className="border-b border-surface-border">
              {cols.map((col) => (
                <th
                  key={col}
                  className="whitespace-nowrap px-3 py-2 font-medium text-gray-400"
                >
                  {col}
                  <span className="ml-1 text-gray-600">
                    ({dataset.columns.find((c) => c.name === col)?.dtype})
                  </span>
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {rows.map((row, i) => (
              <tr
                key={i}
                className="border-b border-surface-border/50 hover:bg-surface-hover"
              >
                {cols.map((col) => (
                  <td
                    key={col}
                    className="whitespace-nowrap px-3 py-1.5 text-gray-300"
                  >
                    {String(row[col] ?? "—")}
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      )}
    </div>
  );
}
