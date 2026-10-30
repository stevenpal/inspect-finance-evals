from pathlib import Path

from inspect_ai import Task, task
from inspect_ai.dataset import Sample
from inspect_ai.scorer import exact
from inspect_ai.solver import generate


DATA_DIR = Path(__file__).resolve().parents[3] / "data" / "income_statements"

PROMPT = """You are a financial data extraction system. Extract the value from the row labeled EBITDA and the TTM column of the income statement below.

Return only the value copied exactly as it appears in the table, including its commas. Do not include a label, unit, currency symbol, explanation, Markdown, or any other text.

### Income Statement
"""

STATEMENTS = {
    "AAPL": {
        "path": "aapl_quarterly_income_statement.txt",
        "target": "167,959,000",
        "normalized_ebitda": "167,959,000",
        "is_discriminating": False,
    },
    "MSFT": {
        "path": "msft_quarterly_income_statement.txt",
        "target": "207,519,000",
        "normalized_ebitda": "201,794,000",
        "is_discriminating": True,
    },
    "GOOG": {
        "path": "goog_quarterly_income_statement.txt",
        "target": "326,758,000",
        "normalized_ebitda": "177,967,000",
        "is_discriminating": True,
    },
}


@task
def similar_line_items() -> Task:
    samples = [
        Sample(
            id=ticker,
            input=f"{PROMPT}\n{(DATA_DIR / item['path']).read_text()}",
            target=item["target"],
            metadata={
                "ticker": ticker,
                "requested_row": "EBITDA",
                "requested_period": "TTM",
                "expected_value": item["target"],
                "is_discriminating": item["is_discriminating"],
                "control_reason": (
                    None
                    if item["is_discriminating"]
                    else "TTM EBITDA and Normalized EBITDA values are identical"
                ),
            },
        )
        for ticker, item in STATEMENTS.items()
    ]
    return Task(dataset=samples, solver=generate(), scorer=exact())
