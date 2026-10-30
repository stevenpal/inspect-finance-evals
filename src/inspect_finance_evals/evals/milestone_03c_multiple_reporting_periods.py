import json
from pathlib import Path
from typing import Any

from inspect_ai import Task, task
from inspect_ai.dataset import Sample
from inspect_ai.scorer import Score, Target, mean, scorer
from inspect_ai.solver import TaskState, generate


DATA_DIR = Path(__file__).resolve().parents[3] / "data" / "income_statements"

PERIODS = ("2026-06-30", "2026-03-31", "2025-12-31")

PROMPT = """You are a financial data extraction system. Extract Total Revenue for 2026-06-30, 2026-03-31, and 2025-12-31 from the income statement below.

Return a bare JSON object with exactly the three requested dates as keys. Copy each displayed Total Revenue value exactly as a JSON string, including its commas. Do not normalize units. Do not include extra keys, Markdown code fences, or explanatory text.

### Income Statement
"""

STATEMENTS = {
    "AAPL": {
        "path": "aapl_quarterly_income_statement.txt",
        "target": {
            "2026-06-30": "109,417,000",
            "2026-03-31": "111,184,000",
            "2025-12-31": "143,756,000",
        },
        "ttm_total_revenue": "466,823,000",
    },
    "MSFT": {
        "path": "msft_quarterly_income_statement.txt",
        "target": {
            "2026-06-30": "90,007,000",
            "2026-03-31": "82,886,000",
            "2025-12-31": "81,273,000",
        },
        "ttm_total_revenue": "331,839,000",
    },
    "GOOG": {
        "path": "goog_quarterly_income_statement.txt",
        "target": {
            "2026-06-30": "119,796,000",
            "2026-03-31": "109,896,000",
            "2025-12-31": "113,829,000",
        },
        "ttm_total_revenue": "445,866,000",
    },
}


def score_response(response: str, expected: dict[str, str]) -> dict[str, float]:
    """Return independent JSON, schema, and exact period diagnostics."""
    diagnostics = {
        "json_valid": 0.0,
        "schema_valid": 0.0,
        **{period: 0.0 for period in PERIODS},
        "period_accuracy": 0.0,
    }

    try:
        parsed: Any = json.loads(response)
    except (json.JSONDecodeError, TypeError):
        return diagnostics

    if not isinstance(parsed, dict):
        return diagnostics

    diagnostics["json_valid"] = 1.0
    diagnostics["schema_valid"] = float(
        set(parsed) == set(PERIODS)
        and all(isinstance(parsed[period], str) for period in PERIODS)
    )

    matches = 0
    for period in PERIODS:
        if parsed.get(period) == expected[period]:
            diagnostics[period] = 1.0
            matches += 1
    diagnostics["period_accuracy"] = matches / len(PERIODS)
    return diagnostics


@scorer(
    metrics={
        diagnostic: [mean()]
        for diagnostic in (*PERIODS, "json_valid", "schema_valid", "period_accuracy")
    }
)
def multiple_reporting_periods_scorer():
    async def score(state: TaskState, target: Target) -> Score:
        expected = json.loads(target.text)
        return Score(
            value=score_response(state.output.completion, expected),
            answer=state.output.completion,
        )

    return score


@task
def multiple_reporting_periods() -> Task:
    samples = [
        Sample(
            id=ticker,
            input=f"{PROMPT}\n{(DATA_DIR / item['path']).read_text()}",
            target=json.dumps(item["target"]),
            metadata={
                "ticker": ticker,
                "requested_row": "Total Revenue",
                "requested_periods": list(PERIODS),
                "expected_values": item["target"],
                "ttm_total_revenue": item["ttm_total_revenue"],
                "value_contract": "exact displayed strings; no unit normalization",
            },
        )
        for ticker, item in STATEMENTS.items()
    ]
    return Task(
        dataset=samples,
        solver=generate(),
        scorer=multiple_reporting_periods_scorer(),
    )
