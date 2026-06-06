from typing import Any

import numpy as np
import pandas as pd

from app.models.schemas import AnalyzeResponse, CalculationStep, ChartSpec, IntentPlan


def _fmt_num(val: Any) -> str:
    if val is None or (isinstance(val, float) and np.isnan(val)):
        return "N/A"
    if isinstance(val, (int, np.integer)):
        return f"{val:,}"
    if isinstance(val, (float, np.floating)):
        if abs(val) >= 1000:
            return f"{val:,.2f}"
        return f"{val:.2f}"
    return str(val)


def _apply_filter(df: pd.DataFrame, plan: IntentPlan) -> pd.DataFrame:
    if plan.filter_column and plan.filter_value:
        col = plan.filter_column
        mask = df[col].astype(str).str.lower() == plan.filter_value.lower()
        return df[mask]
    return df


def _pick_chart_type(plan: IntentPlan, default: str) -> str:
    if plan.chart_type and plan.chart_type != "auto":
        return plan.chart_type
    return default


def _build_chart(
    chart_type: str,
    title: str,
    data: list[dict[str, Any]],
    x_key: str,
    y_key: str,
) -> ChartSpec | None:
    if not data or chart_type == "none":
        return None
    return ChartSpec(
        type=chart_type,  # type: ignore[arg-type]
        title=title,
        x_key=x_key,
        y_key=y_key,
        data=data,
    )


class AnalyticsExecutor:
    def execute(self, df: pd.DataFrame, plan: IntentPlan) -> AnalyzeResponse:
        if plan.needs_clarification:
            return AnalyzeResponse(
                answer="",
                logic="",
                needs_clarification=True,
                clarification_message=plan.clarification_message,
            )

        work = _apply_filter(df, plan)
        op = plan.operation

        handlers = {
            "sum": self._sum,
            "avg": self._avg,
            "mean": self._avg,
            "count": self._count,
            "median": self._median,
            "min": self._min,
            "max": self._max,
            "groupby_sum": lambda d, p: self._groupby(d, p, "sum"),
            "groupby_avg": lambda d, p: self._groupby(d, p, "mean"),
            "groupby_mean": lambda d, p: self._groupby(d, p, "mean"),
            "groupby_count": lambda d, p: self._groupby(d, p, "count"),
            "groupby_max": lambda d, p: self._groupby(d, p, "max"),
            "groupby_min": lambda d, p: self._groupby(d, p, "min"),
            "groupby_median": lambda d, p: self._groupby(d, p, "median"),
            "top_n": self._top_n,
            "time_series": self._time_series,
            "distribution": self._distribution,
            "compare_periods": self._compare_periods,
            "filter_count": self._count,
        }

        handler = handlers.get(op)
        if not handler:
            return AnalyzeResponse(
                answer=f"Operation '{op}' is not yet supported.",
                logic="Unsupported operation requested.",
                operation_used=op,
            )
        return handler(work, plan)

    def _sum(self, df: pd.DataFrame, plan: IntentPlan) -> AnalyzeResponse:
        col = plan.target_column
        total = df[col].sum()
        return AnalyzeResponse(
            answer=f"The total {col} is {_fmt_num(total)}.",
            logic=f"Summed all values in the '{col}' column across {len(df):,} rows.",
            calculations=[CalculationStep(label=f"Total {col}", value=_fmt_num(total))],
            operation_used="sum",
            raw_result=float(total),
        )

    def _avg(self, df: pd.DataFrame, plan: IntentPlan) -> AnalyzeResponse:
        col = plan.target_column
        avg = df[col].mean()
        return AnalyzeResponse(
            answer=f"The average {col} is {_fmt_num(avg)}.",
            logic=f"Calculated mean of '{col}' across {len(df):,} rows.",
            calculations=[CalculationStep(label=f"Average {col}", value=_fmt_num(avg))],
            operation_used="avg",
            raw_result=float(avg),
        )

    def _count(self, df: pd.DataFrame, plan: IntentPlan) -> AnalyzeResponse:
        n = len(df)
        return AnalyzeResponse(
            answer=f"There are {n:,} records in the dataset.",
            logic=f"Counted total rows" + (
                f" where {plan.filter_column} = {plan.filter_value}"
                if plan.filter_column else ""
            ) + ".",
            calculations=[CalculationStep(label="Row count", value=f"{n:,}")],
            operation_used="count",
            raw_result=n,
        )

    def _median(self, df: pd.DataFrame, plan: IntentPlan) -> AnalyzeResponse:
        col = plan.target_column
        med = df[col].median()
        return AnalyzeResponse(
            answer=f"The median {col} is {_fmt_num(med)}.",
            logic=f"Calculated median of '{col}'.",
            calculations=[CalculationStep(label=f"Median {col}", value=_fmt_num(med))],
            operation_used="median",
            raw_result=float(med),
        )

    def _min(self, df: pd.DataFrame, plan: IntentPlan) -> AnalyzeResponse:
        col = plan.target_column
        val = df[col].min()
        idx = df[col].idxmin()
        label = ""
        if plan.group_column and idx is not None:
            label = str(df.loc[idx, plan.group_column])
        answer = f"The minimum {col} is {_fmt_num(val)}"
        if label:
            answer += f" ({label})."
        else:
            answer += "."
        return AnalyzeResponse(
            answer=answer,
            logic=f"Found minimum value in '{col}'.",
            calculations=[CalculationStep(label=f"Min {col}", value=_fmt_num(val))],
            operation_used="min",
            raw_result=float(val) if pd.notna(val) else None,
        )

    def _max(self, df: pd.DataFrame, plan: IntentPlan) -> AnalyzeResponse:
        col = plan.target_column
        val = df[col].max()
        idx = df[col].idxmax()
        label = ""
        if plan.group_column and idx is not None:
            label = str(df.loc[idx, plan.group_column])
        answer = f"The maximum {col} is {_fmt_num(val)}"
        if label:
            answer += f" ({label})."
        else:
            answer += "."
        return AnalyzeResponse(
            answer=answer,
            logic=f"Found maximum value in '{col}'.",
            calculations=[CalculationStep(label=f"Max {col}", value=_fmt_num(val))],
            operation_used="max",
            raw_result=float(val) if pd.notna(val) else None,
        )

    def _groupby(
        self, df: pd.DataFrame, plan: IntentPlan, agg: str
    ) -> AnalyzeResponse:
        group_col = plan.group_column
        target = plan.target_column
        grouped = df.groupby(group_col, dropna=False)[target].agg(agg)
        grouped = grouped.sort_values(ascending=(plan.sort_order == "asc"))

        calcs = [
            CalculationStep(label=str(idx), value=_fmt_num(val))
            for idx, val in grouped.items()
        ]

        top = grouped.idxmax() if agg in ("sum", "mean", "max") else grouped.idxmin()
        top_val = grouped.max() if agg in ("sum", "mean", "max") else grouped.min()
        agg_label = {"sum": "total", "mean": "average", "count": "count",
                     "max": "highest", "min": "lowest", "median": "median"}[agg]

        chart_data = [
            {"name": str(k), "value": float(v) if pd.notna(v) else 0}
            for k, v in grouped.items()
        ]
        chart = _build_chart(
            _pick_chart_type(plan, "bar"),
            f"{target} by {group_col}",
            chart_data,
            "name",
            "value",
        )

        return AnalyzeResponse(
            answer=(
                f"{group_col} '{top}' has the {agg_label} {target} "
                f"at {_fmt_num(top_val)}."
            ),
            logic=(
                f"Grouped records by '{group_col}' and computed {agg} of '{target}'."
            ),
            calculations=calcs,
            chart=chart,
            operation_used=f"groupby_{agg}",
            raw_result=grouped.to_dict(),
        )

    def _top_n(self, df: pd.DataFrame, plan: IntentPlan) -> AnalyzeResponse:
        group_col = plan.group_column
        target = plan.target_column
        limit = plan.limit or 5
        grouped = (
            df.groupby(group_col, dropna=False)[target]
            .sum()
            .sort_values(ascending=(plan.sort_order == "asc"))
            .head(limit)
        )
        calcs = [
            CalculationStep(label=str(idx), value=_fmt_num(val))
            for idx, val in grouped.items()
        ]
        top_name = grouped.index[0]
        chart_data = [
            {"name": str(k), "value": float(v)} for k, v in grouped.items()
        ]
        chart = _build_chart(
            _pick_chart_type(plan, "bar"),
            f"Top {limit} {group_col} by {target}",
            chart_data,
            "name",
            "value",
        )
        return AnalyzeResponse(
            answer=(
                f"The top {group_col} by {target} is '{top_name}' "
                f"with {_fmt_num(grouped.iloc[0])}."
            ),
            logic=f"Grouped by '{group_col}', summed '{target}', ranked top {limit}.",
            calculations=calcs,
            chart=chart,
            operation_used="top_n",
            raw_result=grouped.to_dict(),
        )

    def _time_series(self, df: pd.DataFrame, plan: IntentPlan) -> AnalyzeResponse:
        time_col = plan.time_column
        target = plan.target_column
        granularity = plan.time_granularity or "month"

        ts = df.copy()
        if not pd.api.types.is_datetime64_any_dtype(ts[time_col]):
            ts[time_col] = pd.to_datetime(ts[time_col], errors="coerce")

        freq_map = {
            "day": "D", "week": "W", "month": "ME",
            "quarter": "QE", "year": "YE",
        }
        ts = ts.dropna(subset=[time_col])
        ts = ts.set_index(time_col)
        resampled = ts[target].resample(freq_map.get(granularity, "ME")).sum()
        resampled = resampled.dropna()

        calcs = [
            CalculationStep(
                label=str(idx.date()) if hasattr(idx, "date") else str(idx),
                value=_fmt_num(val),
            )
            for idx, val in resampled.items()
        ]

        peak_idx = resampled.idxmax()
        peak_val = resampled.max()
        chart_data = [
            {
                "name": idx.strftime("%Y-%m") if hasattr(idx, "strftime") else str(idx),
                "value": float(val),
            }
            for idx, val in resampled.items()
        ]
        chart = _build_chart(
            _pick_chart_type(plan, "line"),
            f"{target} over time",
            chart_data,
            "name",
            "value",
        )

        return AnalyzeResponse(
            answer=(
                f"Peak {target} was {_fmt_num(peak_val)} in "
                f"{peak_idx.strftime('%B %Y') if hasattr(peak_idx, 'strftime') else peak_idx}."
            ),
            logic=(
                f"Resampled '{time_col}' by {granularity}, summed '{target}' per period."
            ),
            calculations=calcs,
            chart=chart,
            operation_used="time_series",
            raw_result={str(k): float(v) for k, v in resampled.items()},
        )

    def _distribution(self, df: pd.DataFrame, plan: IntentPlan) -> AnalyzeResponse:
        col = plan.group_column or plan.target_column
        counts = df[col].value_counts().head(plan.limit or 10)
        calcs = [
            CalculationStep(label=str(idx), value=f"{val:,}")
            for idx, val in counts.items()
        ]
        chart_data = [{"name": str(k), "value": int(v)} for k, v in counts.items()]
        chart = _build_chart(
            _pick_chart_type(plan, "pie"),
            f"Distribution of {col}",
            chart_data,
            "name",
            "value",
        )
        top = counts.index[0]
        return AnalyzeResponse(
            answer=f"The most common {col} is '{top}' ({counts.iloc[0]:,} records).",
            logic=f"Counted value frequencies in '{col}'.",
            calculations=calcs,
            chart=chart,
            operation_used="distribution",
            raw_result=counts.to_dict(),
        )

    def _compare_periods(self, df: pd.DataFrame, plan: IntentPlan) -> AnalyzeResponse:
        time_col = plan.time_column
        target = plan.target_column
        ts = df.copy()
        if not pd.api.types.is_datetime64_any_dtype(ts[time_col]):
            ts[time_col] = pd.to_datetime(ts[time_col], errors="coerce")

        monthly = (
            ts.dropna(subset=[time_col])
            .set_index(time_col)[target]
            .resample("ME")
            .sum()
        )

        if len(monthly) < 2:
            return AnalyzeResponse(
                answer="Not enough time periods to compare.",
                logic="Need at least 2 months of data.",
                operation_used="compare_periods",
            )

        first_half = monthly.iloc[: len(monthly) // 2].sum()
        second_half = monthly.iloc[len(monthly) // 2 :].sum()
        change = ((second_half - first_half) / first_half * 100) if first_half else 0
        direction = "increased" if change >= 0 else "decreased"

        chart_data = [
            {"name": "First half", "value": float(first_half)},
            {"name": "Second half", "value": float(second_half)},
        ]
        chart = _build_chart("bar", f"{target} comparison", chart_data, "name", "value")

        return AnalyzeResponse(
            answer=(
                f"{target} {direction} by {abs(change):.1f}% "
                f"from {_fmt_num(first_half)} to {_fmt_num(second_half)}."
            ),
            logic="Split timeline in half and compared summed totals.",
            calculations=[
                CalculationStep(label="First half", value=_fmt_num(first_half)),
                CalculationStep(label="Second half", value=_fmt_num(second_half)),
                CalculationStep(label="Change", value=f"{change:+.1f}%"),
            ],
            chart=chart,
            operation_used="compare_periods",
            raw_result={"first": float(first_half), "second": float(second_half)},
        )


analytics_executor = AnalyticsExecutor()
