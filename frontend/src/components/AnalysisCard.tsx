import { Calculator, Lightbulb } from "lucide-react";
import type { AnalyzeResponse } from "../types";
import ChartRenderer from "./ChartRenderer";

interface Props {
  response: AnalyzeResponse;
}

export default function AnalysisCard({ response }: Props) {
  if (response.needs_clarification) {
    return (
      <div className="rounded-xl border border-amber-500/30 bg-amber-500/10 p-4">
        <p className="text-sm text-amber-200">
          {response.clarification_message}
        </p>
      </div>
    );
  }

  return (
    <div className="space-y-4">
      <div className="rounded-xl border border-sage-500/20 bg-sage-500/5 p-4">
        <p className="text-base font-medium text-white">{response.answer}</p>
      </div>

      {response.logic && (
        <div className="flex gap-3 rounded-xl border border-surface-border bg-surface-card p-4">
          <Lightbulb className="mt-0.5 h-4 w-4 shrink-0 text-sage-400" />
          <div>
            <p className="text-xs font-semibold uppercase tracking-wide text-gray-500">
              Logic
            </p>
            <p className="mt-1 text-sm text-gray-300">{response.logic}</p>
          </div>
        </div>
      )}

      {response.calculations.length > 0 && (
        <div className="rounded-xl border border-surface-border bg-surface-card p-4">
          <div className="mb-3 flex items-center gap-2">
            <Calculator className="h-4 w-4 text-sage-400" />
            <p className="text-xs font-semibold uppercase tracking-wide text-gray-500">
              Calculation
            </p>
          </div>
          <div className="space-y-2">
            {response.calculations.map((step, i) => (
              <div
                key={i}
                className="flex items-center justify-between rounded-lg bg-surface-hover px-3 py-2"
              >
                <span className="text-sm text-gray-400">{step.label}</span>
                <span className="font-mono text-sm font-medium text-white">
                  {step.value}
                </span>
              </div>
            ))}
          </div>
        </div>
      )}

      {response.chart && response.chart.type !== "none" && (
        <ChartRenderer chart={response.chart} />
      )}

      {response.operation_used && (
        <p className="text-xs text-gray-600">
          Operation: {response.operation_used} · Verified via Pandas
        </p>
      )}
    </div>
  );
}
