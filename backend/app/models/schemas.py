from typing import Any, Literal

from pydantic import BaseModel, Field


class ColumnInfo(BaseModel):
    name: str
    dtype: str
    sample_values: list[str] = []
    null_count: int = 0
    unique_count: int = 0


class DatasetInfo(BaseModel):
    id: str
    name: str
    row_count: int
    column_count: int
    columns: list[ColumnInfo]
    preview: list[dict[str, Any]]
    is_demo: bool = False


class AnalyzeRequest(BaseModel):
    question: str
    session_id: str | None = None


class ChartSpec(BaseModel):
    type: Literal["bar", "line", "pie", "histogram", "none"] = "none"
    title: str = ""
    x_key: str = ""
    y_key: str = ""
    data: list[dict[str, Any]] = []


class CalculationStep(BaseModel):
    label: str
    value: str


class AnalyzeResponse(BaseModel):
    answer: str
    logic: str
    calculations: list[CalculationStep] = []
    chart: ChartSpec | None = None
    operation_used: str = ""
    needs_clarification: bool = False
    clarification_message: str | None = None
    raw_result: Any = None
    session_id: str | None = None


class IntentPlan(BaseModel):
    operation: str
    target_column: str | None = None
    group_column: str | None = None
    filter_column: str | None = None
    filter_value: str | None = None
    sort_order: Literal["asc", "desc"] = "desc"
    limit: int | None = None
    time_column: str | None = None
    time_granularity: Literal["day", "week", "month", "quarter", "year"] | None = None
    compare_period_a: str | None = None
    compare_period_b: str | None = None
    needs_clarification: bool = False
    clarification_message: str | None = None
    chart_type: Literal["bar", "line", "pie", "histogram", "auto"] = "auto"


class ChatSessionOut(BaseModel):
    id: str
    title: str
    dataset_id: str
    message_count: int
    created_at: str


class ChatMessageOut(BaseModel):
    id: str
    role: Literal["user", "assistant"]
    content: str
    response: AnalyzeResponse | None = None
    created_at: str
