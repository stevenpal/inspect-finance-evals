from pathlib import Path

import pytest

from inspect_finance_evals.evals.milestone_03f_transcript_extraction import (
    DATA_DIR,
    TRANSCRIPTS,
    score_response,
)


@pytest.mark.parametrize(
    ("response", "expected"),
    [
        ("$109.4 billion", "$109.4 billion"),
        ("$90 billion", "$90 billion"),
        ("$119.8 billion", "$119.8 billion"),
        ("\n $109.4 billion \n", "$109.4 billion"),
    ],
)
def test_exact_reported_revenue_passes(response: str, expected: str) -> None:
    assert score_response(response, expected) == 1.0


@pytest.mark.parametrize(
    "response",
    [
        "109.4 billion",
        "$109.4B",
        "$109.4 million",
        "$109,400,000,000",
        "Revenue was $109.4 billion",
        "$109.4 billion in revenue",
        '"$109.4 billion"',
    ],
)
def test_wrong_format_units_or_surrounding_prose_fails(response: str) -> None:
    assert score_response(response, "$109.4 billion") == 0.0


@pytest.mark.parametrize("ticker", TRANSCRIPTS)
def test_fixture_and_auditable_source_location(ticker: str) -> None:
    item = TRANSCRIPTS[ticker]
    path = DATA_DIR / item["path"]

    assert path.is_file()
    transcript = path.read_text(encoding="utf-8")
    assert transcript.strip()
    assert f"Ticker: {ticker}" in transcript
    assert f"[{item['source_paragraph']}] {item['source_speaker']}" in transcript
    assert item["source_quote"] in transcript
    assert item["target"] in item["source_quote"]


def test_exactly_three_non_empty_transcript_fixtures_are_selected() -> None:
    selected_paths = {item["path"] for item in TRANSCRIPTS.values()}
    frozen_paths = {path.name for path in DATA_DIR.glob("*.txt") if path.stat().st_size}

    assert set(TRANSCRIPTS) == {"AAPL", "MSFT", "GOOG"}
    assert selected_paths == frozen_paths
