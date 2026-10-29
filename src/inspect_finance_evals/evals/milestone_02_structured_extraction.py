import json
from pathlib import Path
from typing import Any

from inspect_ai import Task, task
from inspect_ai.dataset import Sample
from inspect_ai.scorer import Score, Target, mean, scorer
from inspect_ai.solver import TaskState, generate


DATA_DIR = Path(__file__).resolve().parents[3] / "data" / "income_statements"

FIELDS = (
    "total_revenue",
    "operating_income",
    "net_income",
    "diluted_eps",
)

SOURCE_ROWS = {
    "total_revenue": "Total Revenue",
    "operating_income": "Operating Income",
    "net_income": "Net Income Common Stockholders",
    "diluted_eps": "Diluted EPS",
}

PROMPT = """You are a financial data extraction system. Extract the values in the TTM column from these four income-statement rows:
- Total Revenue
- Operating Income
- Net Income Common Stockholders
- Diluted EPS

Return a bare JSON object with exactly these four keys: "total_revenue", "operating_income", "net_income", and "diluted_eps". Every value must be a JSON string copied exactly as displayed in the statement. Do not include extra keys, Markdown code fences, or explanatory text.

### Income Statement
"""

STATEMENTS = {
    "AAPL": {
        "period": "TTM",
        "path": "aapl_quarterly_income_statement.txt",
        "target": {
            "total_revenue": "466,823,000",
            "operating_income": "154,859,000",
            "net_income": "128,930,000",
            "diluted_eps": "8.72",
        },
    },
    "MSFT": {
        "period": "TTM",
        "path": "msft_quarterly_income_statement.txt",
        "target": {
            "total_revenue": "331,839,000",
            "operating_income": "155,237,000",
            "net_income": "133,749,000",
            "diluted_eps": "16.79",
        },
    },
    "GOOG": {
        "period": "TTM",
        "path": "goog_quarterly_income_statement.txt",
        "target": {
            "total_revenue": "445,866,000",
            "operating_income": "147,628,000",
            "net_income": "244,119,000",
            "diluted_eps": "19.93",
        },
    },
}


def score_response(response: str, expected: dict[str, str]) -> dict[str, float]:
    """Return independent format and exact field-level diagnostics."""
    diagnostics = {
        "json_valid": 0.0,
        "schema_valid": 0.0,
        **{field: 0.0 for field in FIELDS},
        "field_accuracy": 0.0,
    }

    try:
        parsed: Any = json.loads(response)
    except (json.JSONDecodeError, TypeError):
        return diagnostics

    if not isinstance(parsed, dict):
        return diagnostics

    diagnostics["json_valid"] = 1.0
    diagnostics["schema_valid"] = float(
        set(parsed) == set(FIELDS)
        and all(isinstance(parsed[field], str) for field in FIELDS)
    )

    matches = 0
    for field in FIELDS:
        if isinstance(parsed.get(field), str) and parsed[field] == expected[field]:
            diagnostics[field] = 1.0
            matches += 1
    diagnostics["field_accuracy"] = matches / len(FIELDS)
    return diagnostics


@scorer(metrics={diagnostic: [mean()] for diagnostic in (*FIELDS, "json_valid", "schema_valid", "field_accuracy")})
def structured_extraction_scorer():
    async def score(state: TaskState, target: Target) -> Score:
        expected = json.loads(target.text)
        return Score(
            value=score_response(state.output.completion, expected),
            answer=state.output.completion,
        )

    return score


@task
def structured_extraction() -> Task:
    samples = [
        Sample(
            id=ticker,
            input=f"{PROMPT}\n{(DATA_DIR / item['path']).read_text()}",
            target=json.dumps(item["target"], sort_keys=True),
            metadata={
                "ticker": ticker,
                "period": item["period"],
                "source_rows": SOURCE_ROWS,
            },
        )
        for ticker, item in STATEMENTS.items()
    ]
    return Task(
        dataset=samples,
        solver=generate(),
        scorer=structured_extraction_scorer(),
    )
