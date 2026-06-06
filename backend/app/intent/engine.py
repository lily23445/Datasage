import json
import re

from groq import Groq

from app.config import settings
from app.models.schemas import IntentPlan


SYSTEM_PROMPT = """You are the DataSage Intent Engine. Your ONLY job is to translate natural language analytics questions into a structured JSON execution plan.

CRITICAL RULES:
- NEVER compute or invent numbers. Only identify intent, columns, and operations.
- Use EXACT column names from the schema when possible (case-insensitive match).
- If the question is ambiguous, set needs_clarification=true and ask a helpful question.
- Pick the most appropriate operation from the list below.

OPERATIONS:
- sum, avg, count, median, min, max — single aggregate on one column
- groupby_sum, groupby_avg, groupby_count, groupby_max, groupby_min — group then aggregate
- top_n — rank groups/rows by a metric (set limit, default 5)
- time_series — trend over time (set time_column and time_granularity: day|week|month|quarter|year)
- distribution — value distribution / breakdown of a column
- compare_periods — compare two time periods (compare_period_a, compare_period_b like "Q1" "Q2" or "2024-01" "2024-02")
- filter_count — count rows matching a filter

OUTPUT JSON ONLY (no markdown):
{
  "operation": "groupby_sum",
  "target_column": "Revenue",
  "group_column": "Category",
  "filter_column": null,
  "filter_value": null,
  "sort_order": "desc",
  "limit": null,
  "time_column": null,
  "time_granularity": null,
  "compare_period_a": null,
  "compare_period_b": null,
  "needs_clarification": false,
  "clarification_message": null,
  "chart_type": "auto"
}

chart_type: bar | line | pie | histogram | auto"""


def _build_schema_context(columns: list[dict]) -> str:
    lines = ["Dataset schema:"]
    for col in columns:
        samples = ", ".join(col.get("sample_values", [])[:2])
        lines.append(
            f"  - {col['name']} ({col['dtype']})"
            + (f" e.g. {samples}" if samples else "")
        )
    return "\n".join(lines)


def _parse_json_response(text: str) -> dict:
    text = text.strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?\s*", "", text)
        text = re.sub(r"\s*```$", "", text)
    return json.loads(text)


def _match_column(question: str, names: list[str]) -> str | None:
    q = question.lower()
    for name in names:
        tokens = re.split(r"[_\s]+", name.lower())
        if name.lower() in q or any(t in q for t in tokens if len(t) > 2):
            return name
    return None


def _context_from_history(history: list[dict] | None, columns: list[dict]) -> tuple[str | None, str | None]:
    if not history:
        return None, None
    numeric = [c["name"] for c in columns if c["dtype"] == "numeric"]
    text_cols = [c["name"] for c in columns if c["dtype"] == "text"]
    user_blob = " ".join(
        m["content"].lower() for m in history if m["role"] == "user"
    )
    target = _match_column(user_blob, numeric)
    group = _match_column(user_blob, text_cols)
    return target, group


def _fallback_plan(
    question: str, columns: list[dict], history: list[dict] | None = None
) -> IntentPlan:
    q = question.lower()
    numeric = [c["name"] for c in columns if c["dtype"] == "numeric"]
    text_cols = [c["name"] for c in columns if c["dtype"] == "text"]
    hist_target, hist_group = _context_from_history(history, columns)
    is_followup = any(w in q for w in ("now", "that", "those", "same", "break", "drill"))
    target = _match_column(question, numeric)
    if not target and is_followup and hist_target:
        target = hist_target
    if not target and numeric:
        for n in numeric:
            if "revenue" in n.lower() or "sales" in n.lower() or "amount" in n.lower():
                target = n
                break
        if not target:
            target = numeric[0]
    group = _match_column(question, text_cols)
    if not group and is_followup and hist_group:
        group = hist_group
    if not group and text_cols:
        group = text_cols[0]

    if any(w in q for w in ("trend", "monthly", "over time", "time series")):
        return IntentPlan(
            operation="time_series",
            target_column=target,
            time_granularity="month",
            chart_type="line",
        )
    if re.search(r"top\s+\d+", q) or ("top" in q and any(w in q for w in ("product", "region", "category"))):
        limit = 5
        m = re.search(r"top\s+(\d+)", q)
        if m:
            limit = int(m.group(1))
        return IntentPlan(
            operation="top_n",
            target_column=target,
            group_column=group,
            limit=limit,
            sort_order="desc",
            chart_type="bar",
        )
    if any(w in q for w in ("highest", "best", "most", "maximum", "largest")):
        return IntentPlan(
            operation="groupby_sum",
            target_column=target,
            group_column=group,
            sort_order="desc",
            chart_type="bar",
        )
    if any(w in q for w in ("average", "avg", "mean")):
        return IntentPlan(operation="avg", target_column=target)
    if any(w in q for w in ("total", "sum")):
        return IntentPlan(operation="sum", target_column=target)
    if any(w in q for w in ("count", "how many")):
        return IntentPlan(operation="count")
    if any(w in q for w in ("compare", "vs", "versus", "between")):
        return IntentPlan(
            operation="compare_periods",
            target_column=target,
            chart_type="bar",
        )
    if is_followup and ("break" in q or "drill" in q or "down by" in q):
        return IntentPlan(
            operation="groupby_sum",
            target_column=target,
            group_column=group,
            chart_type="bar",
        )
    if group and target:
        return IntentPlan(
            operation="groupby_sum",
            target_column=target,
            group_column=group,
            chart_type="bar",
        )
    return IntentPlan(
        operation="count",
        needs_clarification=not columns,
        clarification_message="Could you specify what you'd like to analyze?",
    )


class IntentEngine:
    def __init__(self) -> None:
        self._client: Groq | None = None
        if settings.groq_api_key:
            self._client = Groq(api_key=settings.groq_api_key)

    def parse(
        self,
        question: str,
        columns: list[dict],
        history: list[dict] | None = None,
    ) -> IntentPlan:
        if not self._client:
            return _fallback_plan(question, columns, history)

        schema_ctx = _build_schema_context(columns)
        messages: list[dict] = [{"role": "system", "content": SYSTEM_PROMPT}]
        if history:
            context = "Previous conversation (for follow-up context):\n"
            for turn in history[-6:]:
                context += f"{turn['role']}: {turn['content']}\n"
            messages.append({"role": "user", "content": context})
            messages.append({
                "role": "assistant",
                "content": "Understood. I'll use that context for the follow-up.",
            })
        messages.append({
            "role": "user",
            "content": f"{schema_ctx}\n\nQuestion: {question}",
        })
        try:
            response = self._client.chat.completions.create(
                model=settings.groq_model,
                messages=messages,
                temperature=0.1,
                max_tokens=512,
            )
            raw = response.choices[0].message.content or "{}"
            data = _parse_json_response(raw)
            return IntentPlan(**data)
        except Exception:
            return _fallback_plan(question, columns, history)


intent_engine = IntentEngine()
