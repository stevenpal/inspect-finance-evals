from copy import deepcopy
import json

import pytest

from inspect_finance_evals.evals import milestone_04c2_source_question_generation as source
from inspect_finance_evals.evals import milestone_04c4_summary_question_generation as summary
from inspect_finance_evals.evals import milestone_04c5_end_to_end_qag as qag
from inspect_finance_evals.evals.milestone_04c3_summary_question_answering import (
    ANSWER_RESPONSE_SCHEMA,
)


def test_dataset_has_one_stable_digest_locked_sample_per_ticker() -> None:
    benchmark = qag.load_and_validate_benchmark()
    samples = qag.load_end_to_end_samples()
    assert [sample.id for sample in samples] == [
        "aapl-end-to-end-qag",
        "msft-end-to-end-qag",
        "goog-end-to-end-qag",
    ]
    assert [sample.metadata["ticker"] for sample in samples] == ["AAPL", "MSFT", "GOOG"]
    for sample in samples:
        ticker = sample.metadata["ticker"]
        context = benchmark["contexts"][ticker]
        assert sample.input == sample.metadata["contexts"]["source"]
        assert sample.metadata["contexts"]["summary"] == context["paths"]["summary"].read_text()
        assert sample.metadata["context_identities"] == {
            kind: benchmark["manifest"]["contexts"][ticker][kind]
            for kind in ("source", "summary")
        }


def test_context_identity_drift_fails_closed() -> None:
    metadata = deepcopy(qag.load_end_to_end_samples()[0].metadata)
    metadata["context_identities"]["summary"]["sha256"] = "0" * 64
    with pytest.raises(ValueError, match="summary context identity changed"):
        qag.validate_sample_context_identities(metadata)


def test_generation_and_answer_contracts_are_canonical() -> None:
    sample = qag.load_end_to_end_samples()[0]
    coverage_prompt, coverage_schema = qag._generation_prompt("coverage", sample.metadata)
    alignment_prompt, alignment_schema = qag._generation_prompt("alignment", sample.metadata)
    assert coverage_prompt == source.build_generation_prompt(
        sample.metadata["ticker"], sample.metadata["fiscal_period"], sample.metadata["contexts"]["source"]
    )
    assert alignment_prompt == summary.build_generation_prompt(
        sample.metadata["ticker"], sample.metadata["fiscal_period"], sample.metadata["visible_summary"]
    )
    assert coverage_schema is source.QUESTION_GENERATION_RESPONSE_SCHEMA
    assert alignment_schema is summary.QUESTION_GENERATION_RESPONSE_SCHEMA
    assert qag.ANSWER_RESPONSE_SCHEMA is ANSWER_RESPONSE_SCHEMA


def test_count_and_category_breadth_failures_do_not_exclude_valid_items() -> None:
    raw = json.dumps(
        {
            "questions": [
                {"proposition": "Apple reported revenue.", "category": "quarterly_performance"}
            ]
        }
    )
    selected = qag.select_usable_questions("alignment", raw)
    assert selected["usable_count"] == 1
    assert not selected["diagnostics"]["values"]["question_count_valid"]
    assert not selected["diagnostics"]["values"]["all_categories_present"]


def test_invalid_items_are_excluded_without_repair() -> None:
    valid = {
        "proposition": "Apple reported revenue.",
        "category": "quarterly_performance",
        "materiality": "critical",
        "source_evidence": [1],
    }
    invalid = {**valid, "category": "invented", "source_evidence": [999]}
    selected = qag.select_usable_questions(
        "coverage", json.dumps({"questions": [valid, invalid]}), available_paragraph_numbers={1}
    )
    assert selected["usable_count"] == 1
    assert selected["usable_questions"][0]["proposition"] == valid["proposition"]
    assert selected["exclusions"][0]["reasons"] == ["invalid_category", "invalid_source_evidence"]
    assert qag.select_usable_questions("alignment", "not json")["usable_count"] == 0


def test_invalid_top_level_shape_makes_items_unusable() -> None:
    raw = json.dumps(
        {
            "questions": [
                {"proposition": "Apple reported revenue.", "category": "quarterly_performance"}
            ],
            "extra": True,
        }
    )
    selected = qag.select_usable_questions("alignment", raw)
    assert selected["usable_count"] == 0
    assert selected["exclusions"][0]["reasons"] == ["invalid_top_level_shape"]
