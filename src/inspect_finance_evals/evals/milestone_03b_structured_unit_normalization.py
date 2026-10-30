from decimal import Decimal, InvalidOperation
import json
from pathlib import Path
from typing import Any

from inspect_ai import Task, task
from inspect_ai.dataset import Sample
from inspect_ai.scorer import Score, Target, mean, scorer
from inspect_ai.solver import TaskState, generate


DATA_DIR = Path(__file__).resolve().parents[3] / "data" / "income_statements"

FIELDS = ("total_revenue", "operating_income", "net_income")

SOURCE_ROWS = {
    "total_revenue": "Total Revenue",
    "operating_income": "Operating Income",
    "net_income": "Net Income Common Stockholders",
}

PROMPT = """You are a financial data extraction system. Extract the TTM values for Total Revenue, Operating Income, and Net Income Common Stockholders from the income statement below.

The values in the income statement are in thousands of dollars. Return them in billions of dollars.

For example, a displayed value of 1,234,000 (thousands) is 1.234 (billions).

Return a bare JSON object with exactly these keys: "total_revenue", "operating_income", and "net_income". Every value must be a JSON number. Do not include extra keys, Markdown code fences, units, or explanatory text.

### Income Statement
"""

STATEMENTS = {
    "AAPL": {
        "path": "aapl_quarterly_income_statement.txt",
        "source_values": {
            "total_revenue": "466,823,000",
            "operating_income": "154,859,000",
            "net_income": "128,930,000",
        },
        "target": {
            "total_revenue": "466.823",
            "operating_income": "154.859",
            "net_income": "128.930",
        },
    },
    "MSFT": {
        "path": "msft_quarterly_income_statement.txt",
        "source_values": {
            "total_revenue": "331,839,000",
            "operating_income": "155,237,000",
            "net_income": "133,749,000",
        },
        "target": {
            "total_revenue": "331.839",
            "operating_income": "155.237",
            "net_income": "133.749",
        },
    },
    "GOOG": {
        "path": "goog_quarterly_income_statement.txt",
        "source_values": {
            "total_revenue": "445,866,000",
            "operating_income": "147,628,000",
            "net_income": "244,119,000",
        },
        "target": {
            "total_revenue": "445.866",
            "operating_income": "147.628",
            "net_income": "244.119",
        },
    },
}


def _is_json_number(value: Any) -> bool:
    return isinstance(value, (int, float, Decimal)) and not isinstance(value, bool)


def _decimal_matches(value: Any, expected: str) -> bool:
    if not _is_json_number(value):
        return False
    try:
        return Decimal(str(value)) == Decimal(expected)
    except InvalidOperation:
        return False


def score_response(response: str, expected: dict[str, str]) -> dict[str, float]:
    """Return independent JSON, schema, and exact decimal diagnostics."""
    diagnostics = {
        "json_valid": 0.0,
        "schema_valid": 0.0,
        **{field: 0.0 for field in FIELDS},
        "field_accuracy": 0.0,
    }

    try:
        parsed: Any = json.loads(response, parse_float=Decimal, parse_int=Decimal)
    except (json.JSONDecodeError, TypeError):
        return diagnostics

    if not isinstance(parsed, dict):
        return diagnostics

    diagnostics["json_valid"] = 1.0
    diagnostics["schema_valid"] = float(
        set(parsed) == set(FIELDS)
        and all(_is_json_number(parsed[field]) for field in FIELDS)
    )

    matches = 0
    for field in FIELDS:
        if _decimal_matches(parsed.get(field), expected[field]):
            diagnostics[field] = 1.0
            matches += 1
    diagnostics["field_accuracy"] = matches / len(FIELDS)
    return diagnostics


@scorer(
    metrics={
        diagnostic: [mean()]
        for diagnostic in (*FIELDS, "json_valid", "schema_valid", "field_accuracy")
    }
)
def structured_unit_normalization_scorer():
    async def score(state: TaskState, target: Target) -> Score:
        expected = json.loads(target.text, parse_float=str, parse_int=str)
        return Score(
            value=score_response(state.output.completion, expected),
            answer=state.output.completion,
        )

    return score


@task
def structured_unit_normalization() -> Task:
    samples = [
        Sample(
            id=ticker,
            input=f"{PROMPT}\n{(DATA_DIR / item['path']).read_text()}",
            target="{" + ", ".join(
                f'{json.dumps(field)}: {item["target"][field]}' for field in FIELDS
            ) + "}",
            metadata={
                "ticker": ticker,
                "requested_period": "TTM",
                "source_rows": SOURCE_ROWS,
                "source_units": "thousands of dollars",
                "source_values": item["source_values"],
                "target_units": "billions of dollars",
                "expected_billions": item["target"],
            },
        )
        for ticker, item in STATEMENTS.items()
    ]
    return Task(
        dataset=samples,
        solver=generate(),
        scorer=structured_unit_normalization_scorer(),
    )
