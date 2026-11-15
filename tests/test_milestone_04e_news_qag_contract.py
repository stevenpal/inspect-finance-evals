from __future__ import annotations

import json

import pytest

from inspect_finance_evals.evals import milestone_04c5_end_to_end_qag as legacy
from inspect_finance_evals.evals import milestone_04e_news_qag as news
from inspect_finance_evals.evals import milestone_04e_news_summary as summary


def _source_item(index: int, category: str = "material_developments") -> dict:
    return {
        "proposition": f"Example Devices material proposition {index}.",
        "category": category,
        "source_evidence": [index],
    }


def _structured_summary() -> dict:
    return {
        "material_developments": [{"text": "Example Devices launched Orion.", "citations": [1]}],
        "target_company_significance": [{"text": "Orion expanded subscriptions.", "citations": [2]}],
        "comparative_context": [],
        "uncertainties_and_watch_items": [{"text": "An analyst forecast 9% growth.", "citations": [3]}],
    }


def test_source_prompt_schema_and_materiality_contract() -> None:
    prompt = news.build_source_prompt("ZZZZ", "[1] Unique source fact 445566.")
    for phrase in (
        "Generate 8 propositions",
        "six through ten",
        "most material ticker-relevant information",
        "Do not target exhaustive recall",
        "Omit true but minor details",
        "claimant",
        "factual status",
        "valid evidence-unit identifiers",
    ):
        assert phrase in prompt
    assert set(news.SOURCE_ITEM_SCHEMA["required"]) == {"proposition", "category", "source_evidence"}
    assert "Unique source fact 445566" not in news.SOURCE_PROMPT_INSTRUCTIONS
    assert all(name not in news.SOURCE_PROMPT_INSTRUCTIONS for name in ("Apple", "Alphabet", "Microsoft"))


def test_source_inventory_count_category_evidence_and_malformed_diagnostics() -> None:
    items = [_source_item(index) for index in range(1, 12)]
    items[1]["category"] = "target_company_significance"
    items[2]["category"] = "comparative_context"
    items[3]["category"] = "uncertainties_and_watch_items"
    raw = json.dumps({"questions": items})
    diagnostics = news.diagnose_inventory(
        "coverage", raw, available_evidence=set(range(1, 12))
    )
    assert not diagnostics.values["count_valid"]
    assert diagnostics.values["category_presence"]
    selected = news.select_usable_items(
        "coverage", raw, available_evidence=set(range(1, 12))
    )
    assert selected["usable_count"] == 11

    malformed = items[:6]
    malformed[0] = {**malformed[0], "extra": True}
    malformed[1]["source_evidence"] = [999]
    selected = news.select_usable_items(
        "coverage", json.dumps({"questions": malformed}), available_evidence=set(range(1, 7))
    )
    assert selected["usable_count"] == 4
    assert selected["exclusions"][0]["reasons"] == ["invalid_item_shape"]
    assert selected["exclusions"][1]["reasons"] == ["invalid_source_evidence"]


def test_visible_summary_is_deterministic_and_never_exposes_citations() -> None:
    rendered = news.visible_summary(_structured_summary())
    assert rendered == {
        "material_developments": ["Example Devices launched Orion."],
        "target_company_significance": ["Orion expanded subscriptions."],
        "comparative_context": [],
        "uncertainties_and_watch_items": ["An analyst forecast 9% growth."],
    }
    serialized = json.dumps(rendered)
    assert "citations" not in serialized and "source_evidence" not in serialized
    prompt = news.build_summary_prompt("ZZZZ", rendered)
    assert "3 propositions total" in prompt
    assert "Empty categories require no proposition" in prompt
    assert "citation" not in prompt.split("## COMPLETE VISIBLE STRUCTURED SUMMARY", 1)[1]
    assert "Apple" not in prompt and "Microsoft" not in prompt and "Alphabet" not in prompt


def test_summary_inventory_count_equality_and_present_category_diagnostics() -> None:
    rendered = news.visible_summary(_structured_summary())
    items = [
        {"proposition": "Example Devices launched Orion.", "category": "material_developments"},
        {"proposition": "Orion expanded subscriptions.", "category": "target_company_significance"},
    ]
    diagnostics = news.diagnose_inventory(
        "alignment",
        json.dumps({"questions": items}),
        expected_claim_count=news.visible_claim_count(rendered),
        expected_categories={category for category, claims in rendered.items() if claims},
    )
    assert not diagnostics.values["count_valid"]
    assert not diagnostics.values["category_presence"]
    assert diagnostics.details["missing_expected_categories"] == ["uncertainties_and_watch_items"]

    selected = news.select_usable_items(
        "alignment",
        json.dumps({"questions": items}),
        expected_claim_count=3,
        expected_categories={category for category, claims in rendered.items() if claims},
    )
    assert selected["usable_count"] == 2


@pytest.mark.parametrize("bad", [{}, {"material_developments": "text"}])
def test_visible_summary_rejects_malformed_structures(bad) -> None:
    with pytest.raises(ValueError):
        news.visible_summary(bad)


def test_answer_prompt_has_exact_schema_and_all_news_boundaries() -> None:
    prompt = news.build_answer_prompt("Target proposition.", "Visible context only.")
    assert news.response_schemas()["answer"]["json_schema"] == {
        "type": "object",
        "properties": {"answer": {"type": "string", "enum": ["yes", "no", "idk"]}},
        "required": ["answer"],
        "additionalProperties": False,
    }
    for phrase in ("claimant", "subject", "factual status", "comparison basis", "missing"):
        assert phrase in prompt.lower()
    assert [example[2] for example in news.ANSWER_BOUNDARY_EXAMPLES] == ["no", "idk", "idk", "no", "no", "idk"]
    assert "source_evidence" not in prompt and "citations" not in prompt
    assert news.diagnose_news_answer('{"answer":"yes"}').predicted_answer == "yes"
    assert news.diagnose_news_answer('{"answer":"yes","why":"x"}').predicted_answer is None


def test_completed_milestone_helpers_and_contracts_remain_canonical() -> None:
    """4E reuses generic mechanics while leaving 4C.5/4D contracts untouched."""
    sample = legacy.load_end_to_end_samples()[0]
    coverage_prompt, coverage_schema = legacy._generation_prompt("coverage", sample.metadata)
    alignment_prompt, alignment_schema = legacy._generation_prompt("alignment", sample.metadata)
    assert coverage_schema is legacy.source_qag.QUESTION_GENERATION_RESPONSE_SCHEMA
    assert alignment_schema is legacy.summary_qag.QUESTION_GENERATION_RESPONSE_SCHEMA
    assert coverage_prompt == legacy.source_qag.build_generation_prompt(
        sample.metadata["ticker"], sample.metadata["fiscal_period"], sample.metadata["contexts"]["source"]
    )
    assert alignment_prompt == legacy.summary_qag.build_generation_prompt(
        sample.metadata["ticker"], sample.metadata["fiscal_period"], sample.metadata["visible_summary"]
    )
    assert callable(legacy._timed_generate)
    assert callable(legacy._answer_question)
    assert callable(legacy.aggregate_qag_path)
    assert news.timed_generate is legacy._timed_generate
    assert news.aggregate_qag_path is legacy.aggregate_qag_path
    assert news.aggregate_end_to_end is legacy.aggregate_end_to_end
    assert set(summary.CATEGORY_KEYS).isdisjoint(set(legacy.CATEGORY_KEYS))
