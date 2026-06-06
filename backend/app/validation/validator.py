import pandas as pd

from app.models.schemas import IntentPlan


NUMERIC_OPS = {
    "sum", "avg", "mean", "median", "min", "max",
    "groupby_sum", "groupby_avg", "groupby_mean", "groupby_median",
    "groupby_min", "groupby_max", "top_n", "time_series",
    "compare_periods", "distribution",
}

GROUP_OPS = {
    "groupby_sum", "groupby_avg", "groupby_mean", "groupby_count",
    "groupby_median", "groupby_min", "groupby_max", "top_n", "distribution",
}


def _find_column(name: str | None, columns: list[str]) -> str | None:
    if not name:
        return None
    lower_map = {c.lower(): c for c in columns}
    return lower_map.get(name.lower())


def validate_intent(plan: IntentPlan, df: pd.DataFrame) -> IntentPlan:
    columns = [str(c) for c in df.columns]

    if plan.needs_clarification:
        return plan

    plan.target_column = _find_column(plan.target_column, columns)
    plan.group_column = _find_column(plan.group_column, columns)
    plan.filter_column = _find_column(plan.filter_column, columns)
    plan.time_column = _find_column(plan.time_column, columns)

    if not plan.time_column:
        for col in columns:
            if col.lower() in ("date", "timestamp", "order_date", "created_at"):
                if pd.api.types.is_datetime64_any_dtype(df[col]):
                    plan.time_column = col
                    break

    if plan.operation in NUMERIC_OPS and plan.operation != "count":
        if plan.operation.startswith("groupby") or plan.operation in ("top_n", "time_series", "distribution"):
            if not plan.target_column:
                numeric_cols = [
                    c for c in columns
                    if pd.api.types.is_numeric_dtype(df[c])
                ]
                if len(numeric_cols) == 1:
                    plan.target_column = numeric_cols[0]
                elif numeric_cols:
                    plan.needs_clarification = True
                    plan.clarification_message = (
                        f"Which numeric column should I analyze? "
                        f"Available: {', '.join(numeric_cols)}"
                    )
                    return plan
        elif not plan.target_column:
            numeric_cols = [c for c in columns if pd.api.types.is_numeric_dtype(df[c])]
            if len(numeric_cols) == 1:
                plan.target_column = numeric_cols[0]
            elif numeric_cols:
                plan.needs_clarification = True
                plan.clarification_message = (
                    f"Which metric would you like to analyze? "
                    f"Options: {', '.join(numeric_cols)}"
                )
                return plan

    if plan.operation in GROUP_OPS and not plan.group_column:
        text_cols = [
            c for c in columns
            if not pd.api.types.is_numeric_dtype(df[c])
            and c != plan.time_column
        ]
        if text_cols:
            plan.group_column = text_cols[0]

    if plan.target_column and plan.target_column not in columns:
        plan.needs_clarification = True
        plan.clarification_message = (
            f"Column '{plan.target_column}' not found. "
            f"Available columns: {', '.join(columns)}"
        )

    if plan.group_column and plan.group_column not in columns:
        plan.group_column = None

    return plan
