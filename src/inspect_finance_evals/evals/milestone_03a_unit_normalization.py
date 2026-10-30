from decimal import Decimal, InvalidOperation
from pathlib import Path
import re

from inspect_ai import Task, task
from inspect_ai.dataset import Sample
from inspect_ai.scorer import CORRECT, INCORRECT, Score, Target, accuracy, scorer
from inspect_ai.solver import TaskState, generate


DATA_DIR = Path(__file__).resolve().parents[3] / "data" / "income_statements"

DECIMAL_PATTERN = re.compile(r"[+-]?(?:\d+(?:\.\d*)?|\.\d+)")

PROMPT = """You are a financial data extraction system. Extract the Total Revenue value from the TTM column of the income statement below.

The displayed statement values are in thousands of dollars. Convert the TTM Total Revenue to billions of dollars by dividing the displayed value by 1,000,000.

Return only the resulting decimal number. Do not include a currency symbol, unit, label, explanation, Markdown, or any other text.

### Income Statement
"""

STATEMENTS = {
    "AAPL": {
        "path": "aapl_quarterly_income_statement.txt",
        "source_value": "466,823,000",
        "target": "466.823",
    },
    "MSFT": {
        "path": "msft_quarterly_income_statement.txt",
        "source_value": "331,839,000",
        "target": "331.839",
    },
    "GOOG": {
        "path": "goog_quarterly_income_statement.txt",
        "source_value": "445,866,000",
        "target": "445.866",
    },
}


def decimal_response_matches(response: str, expected: str) -> bool:
    """Compare a bare decimal response exactly, without binary floats or rounding."""
    candidate = response.strip()
    if DECIMAL_PATTERN.fullmatch(candidate) is None:
        return False

    try:
        return Decimal(candidate) == Decimal(expected)
    except InvalidOperation:
        return False


@scorer(metrics=[accuracy()])
def decimal_normalization_scorer():
    async def score(state: TaskState, target: Target) -> Score:
        completion = state.output.completion
        return Score(
            value=CORRECT if decimal_response_matches(completion, target.text) else INCORRECT,
            answer=completion,
        )

    return score


@task
def unit_normalization() -> Task:
    samples = [
        Sample(
            id=ticker,
            input=f"{PROMPT}\n{(DATA_DIR / item['path']).read_text()}",
            target=item["target"],
            metadata={
                "ticker": ticker,
                "requested_row": "Total Revenue",
                "requested_period": "TTM",
                "source_units": "thousands of dollars",
                "source_value": item["source_value"],
                "conversion": "divide by 1,000,000",
                "expected_billions": item["target"],
            },
        )
        for ticker, item in STATEMENTS.items()
    ]
    return Task(dataset=samples, solver=generate(), scorer=decimal_normalization_scorer())
