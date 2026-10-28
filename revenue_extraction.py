from pathlib import Path

from inspect_ai import Task, task
from inspect_ai.dataset import Sample
from inspect_ai.scorer import exact
from inspect_ai.solver import generate


PROMPT = (
    "Return only the total_revenue value for the most recent reporting period "
    "exactly as it appears in the statement."
)

STATEMENTS = {
    "AAPL": {
        "period": "2026-06-30",
        "target": "109,417,000",
        "path": "data/revenue_extraction/aapl_quarterly_income_statement.txt",
    },
    "MSFT": {
        "period": "2026-06-30",
        "target": "90,007,000",
        "path": "data/revenue_extraction/msft_quarterly_income_statement.txt",
    },
    "GOOG": {
        "period": "2026-06-30",
        "target": "119,796,000",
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
