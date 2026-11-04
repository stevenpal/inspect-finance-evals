import json
from pathlib import Path

from inspect_finance_evals.evals.milestone_04a1_structured_transcript_summaries import (
    CATEGORY_KEYS,
    DATA_DIR,
    TRANSCRIPTS,
    count_content_words,
    evaluate_diagnostics,
    parse_transcript_paragraphs,
    validate_response,
)


BENCHMARK_DIR = (
    Path(__file__).resolve().parents[1]
    / "data"
    / "holistic_summary_benchmark"
    / "v1"
)


def _manifest() -> dict[str, object]:
    return json.loads((BENCHMARK_DIR / "manifest.json").read_text(encoding="utf-8"))


def _summary(case: dict[str, str]) -> dict[str, dict[str, object]]:
    return json.loads((BENCHMARK_DIR / case["summary_file"]).read_text(encoding="utf-8"))


def _source_supported_cases() -> list[dict[str, str]]:
    return [
        case
        for case in _manifest()["cases"]
        if case.get("kind") == "source_supported"
    ]


def test_manifest_has_one_source_supported_offline_case_per_ticker() -> None:
    manifest = _manifest()
    cases = _source_supported_cases()

    assert manifest["benchmark_id"] == "holistic-summary-evaluator-benchmark"
    assert manifest["benchmark_version"] == "1.0.0"
    assert len(cases) == 3
    assert {case["ticker"] for case in cases} == set(TRANSCRIPTS)
    assert len({case["ticker"] for case in cases}) == len(cases)
    assert {
        path.relative_to(BENCHMARK_DIR).as_posix()
        for path in (BENCHMARK_DIR / "source_supported").glob("*.json")
    } == {case["summary_file"] for case in cases}


def test_source_supported_fixtures_match_sources_and_structured_summary_contract() -> None:
    for case in _source_supported_cases():
        ticker = case["ticker"]
        transcript_info = TRANSCRIPTS[ticker]
        transcript = (DATA_DIR / case["source_file"]).read_text(encoding="utf-8")
        paragraphs = parse_transcript_paragraphs(transcript)
        summary = _summary(case)
        schema_valid, schema_errors = validate_response(summary)
        diagnostics = evaluate_diagnostics(json.dumps(summary), ticker, paragraphs)

        assert case["source_file"] == transcript_info["path"]
        assert case["fiscal_period"] == transcript_info["fiscal_period"]
        assert case["report_date"] == transcript_info["report_date"]
        assert tuple(summary) == CATEGORY_KEYS
        assert schema_valid, schema_errors
        assert count_content_words(summary) <= 180
        assert diagnostics.values["target_identity"] == 1.0
        assert diagnostics.values["citation_coverage"] == 1.0
        assert diagnostics.values["citation_existence"] == 1.0
        assert diagnostics.values["empty_content"] == 1.0
        assert diagnostics.values["duplicate_content"] == 1.0
        assert all(
            citation in paragraphs
            for category in CATEGORY_KEYS
            for citation in summary[category]["citations"]
        )


def test_source_supported_status_does_not_require_exact_financial_surface_identity() -> None:
    case = next(
        case for case in _source_supported_cases() if case["ticker"] == "AAPL"
    )
    summary = _summary(case)
    transcript = (DATA_DIR / case["source_file"]).read_text(encoding="utf-8")
    diagnostics = evaluate_diagnostics(
        json.dumps(summary), case["ticker"], parse_transcript_paragraphs(transcript)
    )
    adjudication = (BENCHMARK_DIR / "ADJUDICATION.md").read_text(encoding="utf-8")

    assert "$109.4B" in summary["quarterly_performance"]["text"]
    assert "$109.4 billion" in transcript
    assert diagnostics.values["cited_financial_token_fidelity"] == 0.0
    assert "`$109.4B` is equivalent to\n`$109.4 billion`" in adjudication
