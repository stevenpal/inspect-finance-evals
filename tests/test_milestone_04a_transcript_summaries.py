import asyncio
import json
import re
import socket
from types import SimpleNamespace

import pytest
from inspect_ai.scorer import Target

from inspect_finance_evals.evals.milestone_04a_transcript_summaries import (
    CATEGORY_INSTRUCTIONS,
    COMPANY_ALIASES,
    DATA_DIR,
    PROMPT,
    SUMMARY_CATEGORIES,
    SUMMARY_CONTRACT_METADATA,
    TRANSCRIPTS,
    count_content_words,
    evaluate_diagnostics,
    parse_response,
    parse_transcript_paragraphs,
    transcript_summary_scorer,
    transcript_summaries,
)


def test_fixed_four_line_summary_contract_is_in_prompt() -> None:
    contract_lines = [
        line for line in PROMPT.splitlines() if line.startswith("- ")
    ]

    assert [line.split(":", 1)[0].removeprefix("- ") for line in contract_lines] == list(
        SUMMARY_CATEGORIES
    )
    assert all(CATEGORY_INSTRUCTIONS[category] in PROMPT for category in SUMMARY_CATEGORIES)
    assert "no more than 180 words" in PROMPT
    assert "Return exactly four non-empty Markdown bullets" in PROMPT
    assert "Apple/AAPL" not in PROMPT
    assert "Microsoft/MSFT" not in PROMPT
    assert "Alphabet/Google/GOOG" not in PROMPT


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


@pytest.mark.parametrize("ticker", TRANSCRIPTS)
def test_every_frozen_paragraph_is_recovered(ticker: str) -> None:
    transcript = (DATA_DIR / TRANSCRIPTS[ticker]["path"]).read_text(encoding="utf-8")
    paragraphs = parse_transcript_paragraphs(transcript)
    marker_numbers = [
        int(number) for number in re.findall(r"^\[(\d+)\] .+$", transcript, re.MULTILINE)
    ]

    assert list(paragraphs) == marker_numbers
    assert all(text.strip() for text in paragraphs.values())


@pytest.mark.parametrize(
    "transcript",
    [
        "Ticker: TEST\n\n[1] Speaker\nFirst.\n\n[1] Speaker\nDuplicate.",
        "Ticker: TEST\n\n[one] Speaker\nText.",
        "Ticker: TEST\n\n[1]Speaker\nText.",
        "Ticker: TEST\n\n[1] \nText.",
        "Ticker: TEST\n\n[1] Speaker\n\n[2] Other\nText.",
        "Ticker: TEST with no marked paragraphs.",
        "   \n",
    ],
)
def test_invalid_frozen_transcript_is_rejected(transcript: str) -> None:
    with pytest.raises(ValueError):
        parse_transcript_paragraphs(transcript)


def test_all_selected_fixtures_exist_and_are_non_empty() -> None:
    for item in TRANSCRIPTS.values():
        fixture = DATA_DIR / item["path"]
        assert fixture.is_file()
        assert fixture.read_text(encoding="utf-8").strip()


COMPLIANT_RESPONSE = """- Quarterly performance: Apple posted record revenue. [P3]
- Product or segment: Services reached a quarterly record. [P12][P13]
- Outlook: Management expects continued growth. [P25]
- Risk or uncertainty: Supply constraints remain a risk. [P3][P7]"""


def test_compliant_response_is_parsed_with_trailing_citations() -> None:
    bullets = parse_response(f"\n  {COMPLIANT_RESPONSE}  \n")

    assert bullets is not None
    assert [bullet.category for bullet in bullets] == list(SUMMARY_CATEGORIES)
    assert bullets[0].body == "Apple posted record revenue."
    assert bullets[1].citations == (12, 13)
    assert bullets[3].citations == (3, 7)


@pytest.mark.parametrize(
    "response",
    [
        f"Summary\n{COMPLIANT_RESPONSE}",
        COMPLIANT_RESPONSE.replace("\n- Product", "\ncontinued detail\n- Product"),
        "\n".join(COMPLIANT_RESPONSE.splitlines()[:3]),
        f"{COMPLIANT_RESPONSE}\n- Extra: prose [P1]",
        "\n".join(
            [COMPLIANT_RESPONSE.splitlines()[1], COMPLIANT_RESPONSE.splitlines()[0]]
            + COMPLIANT_RESPONSE.splitlines()[2:]
        ),
        COMPLIANT_RESPONSE.replace("Apple posted record revenue.", ""),
        COMPLIANT_RESPONSE.replace("[P3]", "(paragraph 3)", 1),
        COMPLIANT_RESPONSE.replace("Apple posted record revenue. [P3]", "Apple [P3] posted record revenue. [P4]"),
        COMPLIANT_RESPONSE.replace("Quarterly performance", "Performance"),
    ],
)
def test_malformed_response_is_rejected(response: str) -> None:
    assert parse_response(response) is None


def test_content_word_counter_ignores_contract_syntax_and_counts_word_forms() -> None:
    response = """- Quarterly performance: Apple's year-over-year revenue was $109.4 billion. [P3]
- Product or segment: A19-powered devices grew. [P6]
- Outlook: Management expects growth. [P25]
- Risk or uncertainty: Foreign-exchange pressure remains. [P3]"""

    assert count_content_words(response) == 15


def test_content_word_counter_enforces_180_word_boundary() -> None:
    def response_with_word_count(word_count: int) -> str:
        bodies = ["word"] * word_count
        sizes = [word_count // 4 + (index < word_count % 4) for index in range(4)]
        lines = []
        offset = 0
        for category, size in zip(SUMMARY_CATEGORIES, sizes, strict=True):
            body = " ".join(bodies[offset : offset + size])
            lines.append(f"- {category}: {body} [P1]")
            offset += size
        return "\n".join(lines)

    response_180 = response_with_word_count(180)
    response_181 = response_with_word_count(181)

    assert parse_response(response_180) is not None
    assert count_content_words(response_180) == 180
    assert count_content_words(response_181) == 181


EVIDENCE = {
    1: "Apple reported $10.5 billion in revenue, up 12.5%, on July 30, 2026.",
    2: "Services generated $1,234 million on 2026-07-30.",
    3: "Management expects growth despite supply constraints.",
    4: "Foreign exchange remains a risk.",
}


def diagnostic_response(
    quarterly: str = "Apple reported $10.5 billion in revenue, up 12.5%, on July 30, 2026. [P1]",
    product: str = "Services generated $1,234 million on 2026-07-30. [P2]",
    outlook: str = "Management expects growth. [P3]",
    risk: str = "Foreign exchange remains a risk. [P4]",
) -> str:
    return "\n".join(
        (
            f"- Quarterly performance: {quarterly}",
            f"- Product or segment: {product}",
            f"- Outlook: {outlook}",
            f"- Risk or uncertainty: {risk}",
        )
    )


def test_valid_multiple_citations_pass_all_citation_diagnostics() -> None:
    result = evaluate_diagnostics(
        diagnostic_response(outlook="Management expects growth. [P3][P4]"),
        "AAPL",
        EVIDENCE,
    )

    assert result.values["citation_syntax"] == 1.0
    assert result.values["citation_coverage"] == 1.0
    assert result.values["citation_existence"] == 1.0
    assert result.details["citation_existence"]["invalid_references"] == []


def test_missing_citation_fails_coverage_independently() -> None:
    result = evaluate_diagnostics(
        diagnostic_response(outlook="Management expects growth."), "AAPL", EVIDENCE
    )

    assert result.values["citation_syntax"] == 1.0
    assert result.values["citation_coverage"] == 0.0
    assert result.details["citation_coverage"]["missing_categories"] == ["Outlook"]


@pytest.mark.parametrize("alternate", ["[3]", "P3", "paragraph 3", "source.txt"])
def test_malformed_citation_is_reported(alternate: str) -> None:
    result = evaluate_diagnostics(
        diagnostic_response(outlook=f"Management expects growth. {alternate}"),
        "AAPL",
        EVIDENCE,
    )

    assert result.values["citation_syntax"] == 0.0
    assert result.details["citation_syntax"]["invalid_tokens"] == [
        {"category": "Outlook", "token": alternate}
    ]


def test_nonexistent_citation_has_detailed_invalid_reference() -> None:
    result = evaluate_diagnostics(
        diagnostic_response(risk="Foreign exchange remains a risk. [P999]"),
        "AAPL",
        EVIDENCE,
    )

    assert result.values["citation_existence"] == 0.0
    assert result.details["citation_existence"]["invalid_references"] == [
        {"category": "Risk or uncertainty", "paragraph": 999}
    ]


@pytest.mark.parametrize(
    ("ticker", "identity"),
    [
        ("AAPL", "Apple"),
        ("AAPL", "aapl"),
        ("MSFT", "Microsoft"),
        ("MSFT", "msft"),
        ("GOOG", "Alphabet"),
        ("GOOG", "Google"),
        ("GOOG", "goog"),
    ],
)
def test_target_company_aliases_are_case_insensitive(ticker: str, identity: str) -> None:
    response = diagnostic_response(
        quarterly=f"{identity} reported strong quarterly performance. [P1]",
        product="The main segment grew. [P2]",
    )

    result = evaluate_diagnostics(response, ticker, EVIDENCE)

    assert result.values["target_identity"] == 1.0
    assert result.details["target_identity"]["matched_target_aliases"]


def test_missing_target_and_non_target_aliases_fail_identity() -> None:
    missing = evaluate_diagnostics(
        diagnostic_response(quarterly="The company reported growth. [P1]"),
        "AAPL",
        EVIDENCE,
    )
    non_target = evaluate_diagnostics(
        diagnostic_response(product="Microsoft also grew. [P2]"), "AAPL", EVIDENCE
    )

    assert missing.values["target_identity"] == 0.0
    assert missing.details["target_identity"]["matched_target_aliases"] == []
    assert non_target.values["target_identity"] == 0.0
    assert non_target.details["target_identity"]["matched_non_target_aliases"] == [
        {"ticker": "MSFT", "alias": "Microsoft"}
    ]


def test_company_aliases_embedded_in_longer_words_do_not_match() -> None:
    response = diagnostic_response(
        quarterly="Pineapple sales grew while the company performed well. [P1]",
        product="Microsoftware demand increased. [P2]",
    )

    result = evaluate_diagnostics(response, "AAPL", EVIDENCE)

    assert result.values["target_identity"] == 0.0
    assert result.details["target_identity"]["matched_non_target_aliases"] == []


def test_supported_financial_tokens_match_exact_cited_surfaces() -> None:
    result = evaluate_diagnostics(diagnostic_response(), "AAPL", EVIDENCE)
    records = result.details["cited_financial_token_fidelity"]["recognized_tokens"]

    assert result.values["cited_financial_token_fidelity"] == 1.0
    assert [(record["type"], record["surface"]) for record in records] == [
        ("monetary_value", "$10.5 billion"),
        ("percentage", "12.5%"),
        ("calendar_date", "July 30, 2026"),
        ("monetary_value", "$1,234 million"),
        ("calendar_date", "2026-07-30"),
    ]
    assert all(record["matched"] for record in records)


@pytest.mark.parametrize(
    ("surface", "paragraph"),
    [
        ("$90B", "The company reported $90B."),
        ("US$ 2.4 trillion", "The market reached US$ 2.4 trillion."),
        ("€500 million", "Revenue was €500 million."),
        ("£20K", "Costs were £20K."),
        ("16%", "Revenue increased 16%."),
        ("March 4", "The product launched March 4."),
        ("2026-03-04", "The product launched 2026-03-04."),
    ],
)
def test_each_supported_financial_token_form(surface: str, paragraph: str) -> None:
    result = evaluate_diagnostics(
        diagnostic_response(product=f"The reported value was {surface}. [P2]"),
        "AAPL",
        {**EVIDENCE, 2: paragraph},
    )

    records = result.details["cited_financial_token_fidelity"]["recognized_tokens"]
    product_records = [record for record in records if record["category"] == "Product or segment"]
    assert [record["surface"] for record in product_records] == [surface]
    assert product_records[0]["matched"] is True


def test_financial_token_matching_normalizes_only_whitespace() -> None:
    whitespace_match = evaluate_diagnostics(
        diagnostic_response(product="Services generated $1,234 million. [P2]"),
        "AAPL",
        {**EVIDENCE, 2: "Services generated $1,234   million."},
    )
    wrong_case = evaluate_diagnostics(
        diagnostic_response(product="Services generated $1,234 Million. [P2]"),
        "AAPL",
        {**EVIDENCE, 2: "Services generated $1,234 million."},
    )

    assert whitespace_match.values["cited_financial_token_fidelity"] == 1.0
    assert wrong_case.values["cited_financial_token_fidelity"] == 0.0


def test_uncited_and_wrongly_cited_tokens_are_unmatched() -> None:
    uncited = evaluate_diagnostics(
        diagnostic_response(product="Services generated $1,234 million."),
        "AAPL",
        EVIDENCE,
    )
    wrong = evaluate_diagnostics(
        diagnostic_response(product="Services generated $1,234 million. [P3]"),
        "AAPL",
        EVIDENCE,
    )

    assert uncited.details["cited_financial_token_fidelity"]["status"] == "not_evaluable"
    assert uncited.details["cited_financial_token_fidelity"]["unmatched_tokens"]
    assert wrong.values["cited_financial_token_fidelity"] == 0.0
    assert wrong.details["cited_financial_token_fidelity"]["unmatched_tokens"]


def test_bullet_without_supported_tokens_is_not_penalized() -> None:
    result = evaluate_diagnostics(
        diagnostic_response(
            product="Services grew strongly. [P2]",
            outlook="Management discussed the next quarter and 50 basis points. [P3]",
        ),
        "AAPL",
        EVIDENCE,
    )

    assert result.values["cited_financial_token_fidelity"] == 1.0
    surfaces = {
        record["surface"]
        for record in result.details["cited_financial_token_fidelity"]["recognized_tokens"]
    }
    assert "50" not in surfaces


def test_empty_and_normalized_duplicate_content_are_detailed() -> None:
    empty = evaluate_diagnostics(
        diagnostic_response(outlook=" [P3]"), "AAPL", EVIDENCE
    )
    duplicate = evaluate_diagnostics(
        diagnostic_response(
            outlook="Management expects growth. [P3]",
            risk="Management   expects growth. [P4]",
        ),
        "AAPL",
        EVIDENCE,
    )

    assert empty.values["empty_content"] == 0.0
    assert empty.details["empty_content"]["empty_categories"] == ["Outlook"]
    assert duplicate.values["duplicate_content"] == 0.0
    assert duplicate.details["duplicate_content"]["duplicate_category_pairs"] == [
        ["Outlook", "Risk or uncertainty"]
    ]


def test_word_limit_failure_does_not_change_unrelated_components() -> None:
    short = diagnostic_response(
        quarterly="Apple performed well. [P1]",
        product="Services grew. [P2]",
        outlook="Management expects growth. [P3]",
        risk="Supply remains constrained. [P4]",
    )
    long = diagnostic_response(
        quarterly=f"Apple {'performed ' * 171}well. [P1]",
        product="Services grew. [P2]",
        outlook="Management expects growth. [P3]",
        risk="Supply remains constrained. [P4]",
    )
    short_result = evaluate_diagnostics(short, "AAPL", EVIDENCE)
    long_result = evaluate_diagnostics(long, "AAPL", EVIDENCE)

    assert short_result.values["word_limit"] == 1.0
    assert long_result.values["word_limit"] == 0.0
    for component in (
        "parseability",
        "required_structure",
        "target_identity",
        "citation_syntax",
        "citation_existence",
        "citation_coverage",
        "empty_content",
        "duplicate_content",
    ):
        assert long_result.values[component] == short_result.values[component]


def test_structurally_malformed_output_marks_parse_dependencies_not_evaluable() -> None:
    result = evaluate_diagnostics(f"Summary\n{diagnostic_response()}", "AAPL", EVIDENCE)

    assert result.values["parseability"] == 0.0
    assert result.values["required_structure"] == 0.0
    assert result.details["word_limit"]["status"] in {"passed", "failed"}
    for component in (
        "target_identity",
        "citation_syntax",
        "citation_existence",
        "citation_coverage",
        "cited_financial_token_fidelity",
        "empty_content",
        "duplicate_content",
    ):
        assert result.values[component] == 0.0
        assert result.details[component]["status"] == "not_evaluable"


def test_diagnostic_result_has_components_and_details_but_no_aggregate() -> None:
    result = evaluate_diagnostics(diagnostic_response(), "AAPL", EVIDENCE)

    assert set(result.values) == {
        "parseability",
        "required_structure",
        "word_limit",
        "target_identity",
        "citation_syntax",
        "citation_existence",
        "citation_coverage",
        "cited_financial_token_fidelity",
        "empty_content",
        "duplicate_content",
    }
    assert set(result.details) == set(result.values)
    assert not any("aggregate" in key or "quality" in key for key in result.values)


def test_sample_metadata_is_complete_serializable_and_matches_frozen_fixtures() -> None:
    samples = {sample.id: sample for sample in transcript_summaries().dataset}

    for ticker, item in TRANSCRIPTS.items():
        sample = samples[ticker]
        transcript = (DATA_DIR / item["path"]).read_text(encoding="utf-8")
        paragraphs = parse_transcript_paragraphs(transcript)

        assert sample.metadata == {
            "ticker": ticker,
            "company_aliases": list(COMPANY_ALIASES[ticker]),
            "dataset_company_aliases": {
                company_ticker: list(aliases)
                for company_ticker, aliases in COMPANY_ALIASES.items()
            },
            "fiscal_period": item["fiscal_period"],
            "report_date": item["report_date"],
            "source_file": item["path"],
            "available_paragraph_numbers": list(paragraphs),
            "summary_contract": SUMMARY_CONTRACT_METADATA,
        }
        json.dumps(sample.metadata)


def test_task_construction_performs_no_network_operation(monkeypatch: pytest.MonkeyPatch) -> None:
    def unexpected_network(*args: object, **kwargs: object) -> None:
        raise AssertionError(f"unexpected network operation: {args!r} {kwargs!r}")

    monkeypatch.setattr(socket, "create_connection", unexpected_network)

    eval_task = transcript_summaries()

    assert len(eval_task.dataset) == 3


def test_inspect_scorer_retains_answer_components_and_diagnostic_details() -> None:
    response = """- Quarterly performance: Apple reported $109.4 billion in revenue, up 16%. [P3]
- Product or segment: iPhone revenue reached $54.3 billion, up 22%. [P6]
- Outlook: Management expects continued momentum. [P25]
- Risk or uncertainty: Supply constraints and foreign exchange remain risks. [P3]"""
    sample = transcript_summaries().dataset[0]
    state = SimpleNamespace(
        metadata=sample.metadata,
        output=SimpleNamespace(completion=response),
    )

    score = asyncio.run(transcript_summary_scorer()(state, Target("")))

    assert score.answer == response
    assert set(score.value) == {
        "parseability",
        "required_structure",
        "word_limit",
        "target_identity",
        "citation_syntax",
        "citation_existence",
        "citation_coverage",
        "cited_financial_token_fidelity",
        "empty_content",
        "duplicate_content",
    }
    assert set(score.metadata["diagnostics"]) == set(score.value)
    assert score.metadata["diagnostics"]["word_limit"]["word_count"] > 0


def test_inspect_scorer_registers_only_named_component_mean_metrics() -> None:
    metrics = transcript_summary_scorer.__registry_info__.metadata["metrics"]

    assert set(metrics) == {
        "parseability",
        "required_structure",
        "word_limit",
        "target_identity",
        "citation_syntax",
        "citation_existence",
        "citation_coverage",
        "cited_financial_token_fidelity",
        "empty_content",
        "duplicate_content",
    }
    assert all(len(component_metrics) == 1 for component_metrics in metrics.values())
    assert not any("aggregate" in key or "quality" in key for key in metrics)
