import asyncio
import json
from types import SimpleNamespace

from inspect_ai.model import ModelName
from inspect_ai.scorer import Target

from inspect_finance_evals.evals.milestone_04b1_source_supported_baseline_evaluation import (
    CLEAN_RESPONSE_EXAMPLE,
    ERROR_TAXONOMY,
    EVALUATOR_INSTRUCTIONS,
    EVALUATOR_RESPONSE_SCHEMA,
    GENERATION_SETTINGS,
    OMISSION_RESPONSE_EXAMPLE,
    PRESENT_CLAIM_RESPONSE_EXAMPLE,
    _prompt,
)
from inspect_finance_evals.evals.milestone_04b2_single_mutation_evaluation import (
    NOT_APPLICABLE,
    aggregate_benchmark_reporting,
    holistic_single_mutation_evaluation,
    holistic_single_mutation_scorer,
)


EXPECTED_IDS = [
    "AAPL-source-supported-v1",
    "MSFT-source-supported-v1",
    "GOOG-source-supported-v1",
    "AAPL-incorrect-numeric-value-v1",
    "AAPL-wrong-product-or-segment-v1",
    "AAPL-material-omission-v1",
    "AAPL-irrelevant-detail-v1",
    "MSFT-historical-as-guidance-v1",
    "MSFT-guidance-as-achieved-v1",
    "MSFT-reversed-relationship-v1",
    "GOOG-wrong-company-v1",
    "GOOG-unsupported-causal-claim-v1",
]


def _state(sample, raw):
    return SimpleNamespace(
        input=sample.input,
        metadata=sample.metadata,
        model=ModelName("ollama/test-model"),
        output=SimpleNamespace(completion=raw, model="test-model"),
    )


def _score(sample, response):
    return asyncio.run(
        holistic_single_mutation_scorer()(
            _state(sample, json.dumps(response) if not isinstance(response, str) else response),
            Target(""),
        )
    )


def test_task_has_twelve_stably_ordered_samples_and_one_protocol_path():
    task = holistic_single_mutation_evaluation()
    assert [sample.id for sample in task.dataset] == EXPECTED_IDS
    assert [sample.metadata["case_kind"] for sample in task.dataset].count("source_supported") == 3
    assert [sample.metadata["case_kind"] for sample in task.dataset].count("single_mutation") == 9
    assert all(sample.metadata["prompt_builder"] == f"{_prompt.__module__}.{_prompt.__name__}" for sample in task.dataset)
    assert all(sample.metadata["evaluator_instructions"] == EVALUATOR_INSTRUCTIONS for sample in task.dataset)
    assert all(sample.metadata["error_taxonomy"] == list(ERROR_TAXONOMY) for sample in task.dataset)
    assert all(sample.metadata["scorer_path"].endswith(".holistic_single_mutation_scorer") for sample in task.dataset)
    assert task.solver.__registry_info__.name == "inspect_ai/generate"
    assert task.scorer[0].__registry_info__.name.endswith("/holistic_single_mutation_scorer")
    for sample in task.dataset:
        assert json.dumps(CLEAN_RESPONSE_EXAMPLE, indent=2) in sample.input
        assert json.dumps(PRESENT_CLAIM_RESPONSE_EXAMPLE, indent=2) in sample.input
        assert json.dumps(OMISSION_RESPONSE_EXAMPLE, indent=2) in sample.input
    assert task.config.temperature == GENERATION_SETTINGS["temperature"]
    assert task.config.response_schema.name == EVALUATOR_RESPONSE_SCHEMA["name"]


def test_prompts_contain_complete_case_content_but_no_hidden_labels():
    forbidden_keys = {
        "source_supported_partner",
        "hidden_label",
        "expected_error_type",
        "affected_category",
        "source_supported_claim",
        "mutated_claim",
        "evidence_paragraphs",
    }
    for sample in holistic_single_mutation_evaluation().dataset:
        assert json.dumps(sample.metadata["candidate_summary"], indent=2) in sample.input
        assert sample.metadata["complete_transcript"] in sample.input
        evaluator_visible = json.dumps({"prompt": sample.input, "target": sample.target})
        assert not any(f'"{key}"' in evaluator_visible for key in forbidden_keys)
        if sample.metadata["case_kind"] == "single_mutation":
            assert "hidden_label" in sample.metadata
        else:
            assert "hidden_label" not in sample.metadata


def test_clean_and_mutation_scoring_share_path_and_retain_layered_diagnostics():
    samples = holistic_single_mutation_evaluation().dataset
    clean = _score(samples[0], {"errors": []})
    assert clean.value["clean_acceptance"] == 1.0
    assert clean.value["exact_error_set_match"] is True
    assert clean.value["provisional_known_error_precision"] == NOT_APPLICABLE
    assert clean.value["strict_error_recall"] == NOT_APPLICABLE
    assert clean.metadata["detection_diagnostics"]["matching"]["assignments"] == []

    mutation = samples[3]
    label = mutation.metadata["hidden_label"]
    finding = {
        "category": label["affected_category"],
        "claim_text": label["mutated_claim"],
        "error_type": label["expected_error_type"],
        "status": "contradicted",
        "explanation": "The transcript supports a different value.",
        "evidence_paragraphs": label["evidence_paragraphs"],
    }
    scored = _score(mutation, {"errors": [finding]})
    assert scored.value["strict_error_recall"] == 1.0
    assert scored.value["provisional_known_error_precision"] == 1.0
    assert scored.metadata["mutation_diagnostics"][0]["claim_localization"]["mutation_claim_localization"]["value"] is True
    assert scored.metadata["mutation_diagnostics"][0]["evidence"]["expected_evidence_agreement"]["value"] is True
    assert scored.metadata["pending_adjudication"] == [finding]


def test_invalid_responses_do_not_fabricate_matches():
    mutation = holistic_single_mutation_evaluation().dataset[3]
    malformed = _score(mutation, "not json")
    assert malformed.value["json_valid"] == 0.0
    assert malformed.metadata["detection_diagnostics"]["status"] == "not_evaluable"
    assert malformed.metadata["mutation_diagnostics"] is None
    schema_invalid = _score(mutation, {"errors": [{"category": "quarterly_performance"}]})
    assert schema_invalid.value["schema_valid"] == 0.0
    assert schema_invalid.metadata["detection_diagnostics"]["status"] == "not_evaluable"


def test_aggregate_reporting_separates_clean_mutations_and_each_error_class():
    samples = holistic_single_mutation_evaluation().dataset
    scores = [_score(sample, {"errors": []}) for sample in samples]
    report = aggregate_benchmark_reporting([score.metadata for score in scores])
    assert report["clean_behavior"]["case_count"] == 3
    assert report["clean_behavior"]["clean_acceptance"]["value"] == 1.0
    assert report["mutation_detection"]["case_count"] == 9
    assert report["mutation_detection"]["provisional_known_error_precision"]["value"] == NOT_APPLICABLE
    assert report["mutation_detection"]["strict_error_recall"]["value"] == 0.0
    assert report["mutation_detection"]["mutation_claim_localization"]["value"] == NOT_APPLICABLE
    assert report["mutation_detection"]["expected_evidence_hit"]["value"] == NOT_APPLICABLE
    assert set(report["per_error_class"]) == set(ERROR_TAXONOMY)
    assert "summary_quality_score" not in json.dumps(report)
