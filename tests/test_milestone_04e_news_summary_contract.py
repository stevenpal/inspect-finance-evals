from __future__ import annotations

from copy import deepcopy
import json

import pytest

from inspect_finance_evals.evals import milestone_04e_news_summary as news


EVIDENCE = {
    1: "Example Devices launched Orion on May 4, 2026 and reported 12% growth.",
    2: "The launch expanded Example Devices' subscription offering.",
    3: "Sample Systems already offered a comparable service.",
}


def _valid() -> dict:
    return {
        "material_developments": [
            {"text": "Example Devices launched Orion on May 4, 2026.", "citations": [1]}
        ],
        "target_company_significance": [
            {"text": "The launch expanded Example Devices' subscription offering.", "citations": [2]}
        ],
        "comparative_context": [],
        "uncertainties_and_watch_items": [],
    }


def test_schema_is_exact_and_optional_categories_may_be_empty() -> None:
    schema = news.STRUCTURED_NEWS_SUMMARY_SCHEMA
    assert tuple(schema["required"]) == news.CATEGORY_KEYS
    assert schema["additionalProperties"] is False
    assert all("maxItems" not in schema["properties"][key] for key in news.CATEGORY_KEYS)
    valid, errors = news.validate_response(_valid())
    assert valid and not errors


@pytest.mark.parametrize(
    "mutate, message",
    [
        (lambda value: value.pop("comparative_context"), "missing property"),
        (lambda value: value.__setitem__("extra", []), "unexpected property"),
        (lambda value: value["material_developments"][0].__setitem__("extra", True), "unexpected property"),
        (lambda value: value["material_developments"][0].__setitem__("text", " "), "non-empty string"),
        (lambda value: value["material_developments"][0].__setitem__("citations", []), "non-empty array"),
        (lambda value: value["material_developments"][0].__setitem__("citations", [0]), "positive integers"),
        (lambda value: value["material_developments"][0].__setitem__("citations", [True]), "positive integers"),
    ],
)
def test_schema_rejects_missing_extra_empty_and_invalid_claims(mutate, message) -> None:
    value = _valid()
    mutate(value)
    valid, errors = news.validate_response(value)
    assert not valid
    assert any(message in error["message"] for error in errors)


def test_per_category_overflow_is_schema_valid_but_diagnostically_out_of_target() -> None:
    value = _valid()
    value["comparative_context"] = [
        {"text": f"Comparator fact {index}.", "citations": [3]}
        for index in range(1, 5)
    ]
    valid, errors = news.validate_response(value)
    assert valid and not errors
    result = news.evaluate_diagnostics(json.dumps(value), EVIDENCE)
    assert result.values["schema_valid"]
    assert not result.values["per_category_claim_count"]
    assert result.details["per_category_claim_count"]["counts"]["comparative_context"] == 4
    assert news.diagnose_candidate_summary(json.dumps(value), EVIDENCE)["eligibility"]["eligible"]


def test_prompt_covers_every_behavioral_boundary_without_fixture_facts() -> None:
    prompt = news.build_summary_prompt("ZZZZ", "[1] Unique fixture secret 918273.")
    for phrase in (
        "already owns the target ticker",
        "Use only the supplied article",
        "at most 160 content words",
        "at most two claims",
        "empty array",
        "analyst or author views",
        "sector or comparator facts",
        "outside knowledge",
        "price targets",
        "buy, sell, or hold recommendations",
        "actual, estimated, forecast, disputed, or uncertain status",
    ):
        assert phrase in prompt
    assert "Unique fixture secret 918273" not in news.PROMPT_INSTRUCTIONS
    assert all(name not in news.PROMPT_INSTRUCTIONS for name in ("Apple", "Alphabet", "Microsoft"))


def test_diagnostics_retain_raw_and_independent_partial_results() -> None:
    partial = _valid()
    partial.pop("comparative_context")
    partial["material_developments"][0]["citations"] = [999]
    partial["target_company_significance"][0]["text"] = "Revenue was $77 billion. Margin was 10%."
    partial["uncertainties_and_watch_items"] = [
        deepcopy(partial["target_company_significance"][0])
    ]
    raw = json.dumps(partial)
    result = news.evaluate_diagnostics(raw, EVIDENCE)
    assert result.raw_response == raw
    assert result.parsed_summary == partial
    assert not result.values["schema_valid"]
    assert not result.values["category_presence"]
    assert result.values["required_category_content"]
    assert not result.values["atomic_sentence_form"]
    assert not result.values["citation_existence"]
    assert not result.values["duplicate_claims"]
    assert not result.values["cited_numeric_date_surface_fidelity"]
    assert set(result.values) == set(news.COMPONENT_NAMES)


def test_malformed_json_retains_raw_without_repair() -> None:
    result = news.evaluate_diagnostics("```json\n{}\n```", EVIDENCE)
    assert result.raw_response.startswith("```")
    assert result.parsed_summary is None
    assert not result.values["json_valid"]
    assert all(name in result.details for name in news.COMPONENT_NAMES)


def test_atomicity_does_not_treat_decimals_abbreviations_or_dotted_ids_as_sentences() -> None:
    value = _valid()
    value["material_developments"][0]["text"] = (
        "Example Devices reported $11.2 billion and remained the No. 1 platform."
    )
    value["target_company_significance"][0]["text"] = (
        "ANTH.PVT supplied 1.7 times more capacity."
    )
    assert news.evaluate_diagnostics(json.dumps(value), EVIDENCE).values["atomic_sentence_form"]
    value["target_company_significance"][0]["text"] = "Revenue rose. Margin fell."
    assert not news.evaluate_diagnostics(json.dumps(value), EVIDENCE).values["atomic_sentence_form"]


def test_eligibility_gates_only_runtime_json_schema_and_required_content() -> None:
    valid = _valid()
    valid["material_developments"][0]["citations"] = [999]
    valid["target_company_significance"][0]["text"] = "Repeated $77 billion claim."
    valid["material_developments"][0]["text"] = "Repeated $77 billion claim."
    eligible = news.diagnose_candidate_summary(json.dumps(valid), EVIDENCE)
    assert eligible["eligibility"]["eligible"]
    assert not eligible["component_values"]["citation_existence"]
    assert not eligible["component_values"]["duplicate_claims"]
    assert not eligible["component_values"]["cited_numeric_date_surface_fidelity"]

    too_many_words = _valid()
    too_many_words["material_developments"][0]["text"] = "word " * 161 + "."
    assert news.diagnose_candidate_summary(json.dumps(too_many_words), EVIDENCE)["eligibility"]["eligible"]

    missing_required = _valid()
    missing_required["target_company_significance"] = []
    diagnosis = news.diagnose_candidate_summary(json.dumps(missing_required), EVIDENCE)
    assert not diagnosis["eligibility"]["eligible"]
    assert "required_category_content_missing" in diagnosis["eligibility"]["reasons"]

    runtime = news.diagnose_candidate_summary(json.dumps(_valid()), EVIDENCE, runtime_error="boom")
    assert not runtime["eligibility"]["eligible"]
    assert runtime["eligibility"]["reasons"] == ["summary_runtime_error"]
