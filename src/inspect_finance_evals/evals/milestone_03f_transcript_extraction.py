from pathlib import Path

from inspect_ai import Task, task
from inspect_ai.dataset import Sample
from inspect_ai.scorer import Score, Target, accuracy, scorer
from inspect_ai.solver import TaskState, generate


DATA_DIR = Path(__file__).resolve().parents[3] / "data" / "earnings_call_transcripts"

PROMPT = """You are a financial data extraction system. Extract the consolidated quarterly revenue reported for the quarter discussed in the complete earnings-call transcript below.

Return only the revenue value copied exactly as it is stated in the transcript, including its currency symbol, decimal point when present, and unit. Do not include a label, explanation, Markdown, or any other text.

### Earnings-Call Transcript
"""

TRANSCRIPTS = {
    "AAPL": {
        "path": "aapl_fy2026_q3.txt",
        "target": "$109.4 billion",
        "fiscal_period": "FY2026 Q3",
        "report_date": "2026-07-30",
        "source_paragraph": 3,
        "source_speaker": "Tim Cook",
        "source_quote": (
            "Today, Apple is pleased to report $109.4 billion in revenue, up 16% "
            "from a year ago and a June quarter record."
        ),
    },
    "MSFT": {
        "path": "msft_fy2026_q4.txt",
        "target": "$90 billion",
        "fiscal_period": "FY2026 Q4",
        "report_date": "2026-07-29",
        "source_paragraph": 23,
        "source_speaker": "Amy Hood",
        "source_quote": (
            "This quarter, revenue was $90 billion, up 18% and 17% in constant "
            "currency."
        ),
    },
    "GOOG": {
        "path": "goog_fy2026_q2.txt",
        "target": "$119.8 billion",
        "fiscal_period": "FY2026 Q2",
        "report_date": "2026-07-22",
        "source_paragraph": 25,
        "source_speaker": "Anat Ashkenazi",
        "source_quote": (
            "Consolidated revenues were $119.8 billion, up 24%, or 23% in "
            "constant currency."
        ),
    },
}


def score_response(response: str, expected: str) -> float:
    """Score only the exact reported value, allowing insignificant whitespace."""
    return float(response.strip() == expected)


@scorer(metrics=[accuracy()])
def transcript_revenue_scorer():
    async def score(state: TaskState, target: Target) -> Score:
        return Score(
            value=score_response(state.output.completion, target.text),
            answer=state.output.completion,
        )

    return score


@task
def transcript_extraction() -> Task:
    samples = [
        Sample(
            id=ticker,
            input=f"{PROMPT}\n{(DATA_DIR / item['path']).read_text(encoding='utf-8')}",
            target=item["target"],
            metadata={
                "ticker": ticker,
                "requested_metric": "consolidated quarterly revenue",
                "requested_period": item["fiscal_period"],
                "report_date": item["report_date"],
                "expected_value": item["target"],
                "source_file": item["path"],
                "source_paragraph": item["source_paragraph"],
                "source_speaker": item["source_speaker"],
                "source_quote": item["source_quote"],
                "value_contract": "exact stated string, including currency and unit",
            },
        )
        for ticker, item in TRANSCRIPTS.items()
    ]
    return Task(
        dataset=samples,
        solver=generate(),
        scorer=transcript_revenue_scorer(),
    )
