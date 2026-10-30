import json
from pathlib import Path
from typing import Any

from inspect_ai import Task, task
from inspect_ai.dataset import Sample
from inspect_ai.scorer import Score, Target, mean, scorer
from inspect_ai.solver import TaskState, generate


DATA_DIR = Path(__file__).resolve().parents[3] / "data" / "income_statements"

PERIODS = ("2023-03-31", "2022-12-31", "2022-09-30")

PROMPT = """You are a financial data extraction system. Extract Total Revenue for 2023-03-31, 2022-12-31, and 2022-09-30 from the income statement below.

Return a bare JSON object with exactly the three requested dates as keys. For a displayed numeric value, copy it exactly as a JSON string, including its commas. For a cell displayed as *, return JSON null (not the string \"null\", \"N/A\", or \"*\"). Do not include extra keys, Markdown code fences, or explanatory text.

### Income Statement
"""

STATEMENTS = {
    "AAPL": {
        "path": "aapl_quarterly_income_statement.txt",
        "target": {
            "2023-03-31": None,
            "2022-12-31": None,
            "2022-09-30": None,
        },
    },
    "MSFT": {
        "path": "msft_quarterly_income_statement.txt",
        "target": {
            "2023-03-31": None,
            "2022-12-31": None,
            "2022-09-30": "50,122,000",
        },
    },
    "GOOG": {
        "path": "goog_quarterly_income_statement.txt",
        "target": {
            "2023-03-31": None,
            "2022-12-31": "76,048,000",
            "2022-09-30": "69,092,000",
        },
    },
}


def score_response(
    response: str, expected: dict[str, str | None]
) -> dict[str, float]:
    """Return independent JSON, typed-schema, and exact period diagnostics."""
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
        and all(
            parsed[period] is None
            if expected[period] is None
            else isinstance(parsed[period], str)
            for period in PERIODS
        )
    )

    matches = 0
    for period in PERIODS:
        if period in parsed and parsed[period] == expected[period]:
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
def explicit_missing_values_scorer():
    async def score(state: TaskState, target: Target) -> Score:
        expected = json.loads(target.text)
        return Score(
            value=score_response(state.output.completion, expected),
            answer=state.output.completion,
        )

    return score


@task
def explicit_missing_values() -> Task:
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
                "missing_periods": [
                    period for period, value in item["target"].items() if value is None
                ],
                "value_contract": "exact displayed strings for values; JSON null for *",
            },
        )
        for ticker, item in STATEMENTS.items()
    ]
    return Task(
        dataset=samples,
        solver=generate(),
        scorer=explicit_missing_values_scorer(),
    )
