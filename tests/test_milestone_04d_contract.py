from copy import deepcopy
import json

import pytest

from inspect_finance_evals.evals import milestone_04a1_structured_transcript_summaries as a1
from inspect_finance_evals.evals import milestone_04d_model_generated_summary_qag as qag


def _summary(*, text: str = "Apple reported quarterly results.", citation: int = 1):
    return {
        key: {"text": text if key == "quarterly_performance" else f"Apple {key} update.", "citations": [citation]}
        for key in a1.CATEGORY_KEYS
    }


def test_dataset_has_stable_source_locked_samples() -> None:
    samples = qag.load_model_generated_summary_samples()
    assert [sample.id for sample in samples] == [
        "aapl-model-generated-summary-qag",
        "msft-model-generated-summary-qag",
        "goog-model-generated-summary-qag",
    ]
    assert all(sample.input == sample.metadata["contexts"]["source"] for sample in samples)
    assert all(sample.metadata["fiscal_period"] for sample in samples)
    metadata = deepcopy(samples[0].metadata)
    qag.validate_source_identity(metadata)
    metadata["source_identity"]["sha256"] = "changed"
    with pytest.raises(ValueError, match="source context identity changed"):
        qag.validate_source_identity(metadata)


def test_summary_contract_is_canonical_4a1() -> None:
    sample = qag.load_model_generated_summary_samples()[0]
    assert qag.build_summary_prompt(sample.input) == f"{a1.PROMPT}\n{sample.input}"
    assert qag.summary_eval.RESPONSE_SCHEMA is a1.RESPONSE_SCHEMA
    assert qag.summary_eval.COMPONENT_NAMES is a1.COMPONENT_NAMES
    assert qag.summary_eval.evaluate_diagnostics is a1.evaluate_diagnostics


@pytest.mark.parametrize(
    "mutate",
    [
        lambda value: "not json",
        lambda value: json.dumps({key: item for key, item in value.items() if key != "outlook"}),
        lambda value: json.dumps({**value, "extra": {"text": "x", "citations": [1]}}),
        lambda value: json.dumps({**value, "outlook": {"text": "", "citations": [1]}}),
        lambda value: json.dumps({**value, "outlook": {"text": "x", "citations": []}}),
        lambda value: json.dumps({**value, "outlook": {"text": "x", "citations": [0]}}),
        lambda value: json.dumps({**value, "outlook": {"text": "x", "citations": ["1"]}}),
    ],
)
def test_only_exact_structured_contract_is_eligible(mutate) -> None:
    sample = qag.load_model_generated_summary_samples()[0]
    raw = mutate(_summary())
    result = qag.diagnose_candidate_summary(raw, "AAPL", sample.input)
    assert not result["eligibility"]["eligible"]
    assert result["eligibility"]["reasons"]


def test_non_gating_diagnostics_remain_visible() -> None:
    sample = qag.load_model_generated_summary_samples()[0]
    cases = [
        _summary(text="Apple " + "word " * 181),
        _summary(citation=999999),
    ]
    duplicate = _summary()
    for key in a1.CATEGORY_KEYS:
        duplicate[key]["text"] = "Apple repeated content."
    cases.append(duplicate)
    for candidate in cases:
        result = qag.diagnose_candidate_summary(json.dumps(candidate), "AAPL", sample.input)
        assert result["eligibility"]["eligible"]
        assert set(result["component_values"]) == set(a1.COMPONENT_NAMES)
    assert qag.diagnose_candidate_summary(json.dumps(cases[0]), "AAPL", sample.input)["component_values"]["word_limit"] == 0
    assert qag.diagnose_candidate_summary(json.dumps(cases[1]), "AAPL", sample.input)["component_values"]["citation_existence"] == 0
    assert qag.diagnose_candidate_summary(json.dumps(cases[2]), "AAPL", sample.input)["component_values"]["duplicate_content"] == 0
