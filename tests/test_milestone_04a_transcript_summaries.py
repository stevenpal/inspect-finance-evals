from inspect_finance_evals.evals.milestone_04a_transcript_summaries import (
    COMPANY_ALIASES,
    DATA_DIR,
    PROMPT,
    SUMMARY_CATEGORIES,
    TRANSCRIPTS,
    transcript_summaries,
)


def test_fixed_four_line_summary_contract_is_in_prompt() -> None:
    contract_lines = [
        line for line in PROMPT.splitlines() if line.startswith("- ")
    ]

    assert contract_lines == [
        f"- {category}: ... [P<n>]" for category in SUMMARY_CATEGORIES
    ]
    assert "no more than 180 words" in PROMPT
    assert "Return exactly four non-empty Markdown bullets" in PROMPT


def test_task_has_exactly_the_three_expected_sample_ids() -> None:
    eval_task = transcript_summaries()

    assert len(eval_task.dataset) == 3
    assert [sample.id for sample in eval_task.dataset] == ["AAPL", "MSFT", "GOOG"]


def test_samples_use_complete_frozen_transcripts_and_fixture_metadata() -> None:
    samples = {sample.id: sample for sample in transcript_summaries().dataset}

    assert set(TRANSCRIPTS) == set(COMPANY_ALIASES) == set(samples)
    for ticker, item in TRANSCRIPTS.items():
        transcript = (DATA_DIR / item["path"]).read_text(encoding="utf-8")
        sample = samples[ticker]

        assert sample.input == f"{PROMPT}\n{transcript}"
        assert sample.metadata["ticker"] == ticker
        assert sample.metadata["company_aliases"] == list(COMPANY_ALIASES[ticker])
        assert sample.metadata["fiscal_period"] == item["fiscal_period"]
        assert sample.metadata["report_date"] == item["report_date"]
        assert sample.metadata["source_file"] == item["path"]
