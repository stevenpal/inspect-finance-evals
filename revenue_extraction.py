from pathlib import Path

from inspect_ai import Task, task
from inspect_ai.dataset import Sample
from inspect_ai.scorer import exact
from inspect_ai.solver import generate


PROMPT = """
You are a financial data extraction system. Your task is to extract the Trailing Twelve Months (TTM) total revenue from the provided quarterly income statement.

INSTRUCTIONS:
1. Identify the TTM Revenue: Look for the row labeled "Total Revenue" and the column labeled "TTM" or "Trailing Twelve Months".
2. Extraction: Return the value exactly as it appears in the table. If you are unable to find the value, do not create one. Instead, return "N/A".
3. Format: Return only the numerical value (e.g., "123,456"), without units like "M" or "B", and without currency symbols.

### Income Statement
"""

STATEMENTS = {
    "AAPL": {
        "period": "2026-06-30",
        "target": "466,823,000",
        "path": "data/revenue_extraction/aapl_quarterly_income_statement.txt",
    },
    "MSFT": {
        "period": "2026-06-30",
        "target": "331,839,000",
        "path": "data/revenue_extraction/msft_quarterly_income_statement.txt",
    },
    "GOOG": {
        "period": "2026-06-30",
        "target": "445,866,000",
        "path": "data/revenue_extraction/goog_quarterly_income_statement.txt",
    },
}


@task
def revenue_extraction() -> Task:
    samples = [
        Sample(
            id=ticker,
            input=f"{PROMPT}\n\n{(Path(__file__).parent / item['path']).read_text()}",
            target=item["target"],
            metadata={"ticker": ticker, "period": item["period"]},
        )
        for ticker, item in STATEMENTS.items()
    ]
    return Task(dataset=samples, solver=generate(), scorer=exact())
