export interface User {
  id: string;
  email: string;
  name: string;
  picture: string | null;
}

export interface ColumnInfo {
  name: string;
  dtype: string;
  sample_values: string[];
  null_count: number;
  unique_count: number;
}

export interface DatasetInfo {
  id: string;
  name: string;
  row_count: number;
  column_count: number;
  columns: ColumnInfo[];
  preview: Record<string, unknown>[];
  is_demo: boolean;
}

export interface ChartSpec {
  type: "bar" | "line" | "pie" | "histogram" | "none";
  title: string;
  x_key: string;
  y_key: string;
  data: Record<string, unknown>[];
}

export interface CalculationStep {
  label: string;
  value: string;
}

export interface AnalyzeResponse {
  answer: string;
  logic: string;
  calculations: CalculationStep[];
  chart: ChartSpec | null;
  operation_used: string;
  needs_clarification: boolean;
  clarification_message: string | null;
  session_id?: string | null;
}

export interface ChatMessage {
  id: string;
  role: "user" | "assistant";
  content: string;
  response?: AnalyzeResponse;
  loading?: boolean;
}

export interface ChatSession {
  id: string;
  title: string;
  dataset_id: string;
  message_count: number;
  created_at: string;
}
