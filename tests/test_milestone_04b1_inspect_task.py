import asyncio
import json
import socket
from types import SimpleNamespace

import pytest
from inspect_ai.model import ModelName
from inspect_ai.scorer import Target

from inspect_finance_evals.evals.milestone_04a1_structured_transcript_summaries import (
    CATEGORY_INSTRUCTIONS,
    CATEGORY_KEYS,
)
from inspect_finance_evals.evals.milestone_04b1_source_supported_baseline_evaluation import (
    BENCHMARK_VERSION,
    CLEAN_RESPONSE_EXAMPLE,
    ERROR_TAXONOMY,
    ERROR_TAXONOMY_DEFINITIONS,
    EVALUATOR_COMPONENT_NAMES,
    EVALUATOR_RESPONSE_SCHEMA,
    OMISSION_RESPONSE_EXAMPLE,
    PRESENT_CLAIM_RESPONSE_EXAMPLE,
    holistic_source_supported_baseline_evaluation,
    holistic_source_supported_baseline_scorer,
)


FORBIDDEN_CASE_TERMS = (
    "expected error count",
    "expected_state",
    "mutation",
    "adjudication evidence",
    "partner summary",
)


def test_task_has_three_source_supported_samples_and_identical_provider_schema() -> None:
    eval_task = holistic_source_supported_baseline_evaluation()
    assert [sample.id for sample in eval_task.dataset] == [
        "AAPL-source-supported-v1",
        "MSFT-source-supported-v1",
        "GOOG-source-supported-v1",
    ]
    configured = eval_task.config.response_schema
    assert configured.name == EVALUATOR_RESPONSE_SCHEMA["name"]
    assert configured.strict is True
    assert configured.json_schema.model_dump(exclude_none=True) == EVALUATOR_RESPONSE_SCHEMA["json_schema"]
    assert all(sample.target == "" for sample in eval_task.dataset)


def test_every_prompt_contains_only_required_evaluation_material() -> None:
    for sample in holistic_source_supported_baseline_evaluation().dataset:
        prompt = sample.input
        metadata = sample.metadata
        candidate = metadata["candidate_summary"]
        assert json.dumps(candidate, indent=2) in prompt
        assert all(key in prompt for key in CATEGORY_KEYS)
        assert all(CATEGORY_INSTRUCTIONS[key] in prompt for key in CATEGORY_KEYS)
        assert all(error_type in prompt for error_type in ERROR_TAXONOMY)
        assert all(
            f"- `{error_type}`: {definition}" in prompt
            for error_type, definition in ERROR_TAXONOMY_DEFINITIONS.items()
        )
        assert json.dumps(CLEAN_RESPONSE_EXAMPLE, indent=2) in prompt
        assert json.dumps(PRESENT_CLAIM_RESPONSE_EXAMPLE, indent=2) in prompt
        assert json.dumps(OMISSION_RESPONSE_EXAMPLE, indent=2) in prompt
        assert "Summary Task Contract" not in prompt
        assert '"word_limit"' not in prompt
        assert '"json_schema"' not in prompt
        assert "### Complete Paragraph-Numbered Transcript" in prompt
        assert "inspect every factual claim" in prompt.lower()
        assert "inspect every required category" in prompt.lower()
        assert metadata["source_file"] in {
            "aapl_fy2026_q3.txt", "msft_fy2026_q4.txt", "goog_fy2026_q2.txt"
        }
        serialized = json.dumps({"prompt": prompt, "metadata": metadata}).lower()
        assert not any(term in serialized for term in FORBIDDEN_CASE_TERMS)


def test_task_construction_is_entirely_offline(monkeypatch: pytest.MonkeyPatch) -> None:
    def fail(*args: object, **kwargs: object) -> None:
        raise AssertionError(f"network attempted: {args!r} {kwargs!r}")

    monkeypatch.setattr(socket, "create_connection", fail)
    assert len(holistic_source_supported_baseline_evaluation().dataset) == 3


def _state(sample, raw: str):
    return SimpleNamespace(
        input=sample.input,
        metadata=sample.metadata,
        model=ModelName("ollama/test-model"),
        output=SimpleNamespace(completion=raw, model="test-model"),
    )


def _score(raw: str):
    sample = holistic_source_supported_baseline_evaluation().dataset[0]
    return asyncio.run(
        holistic_source_supported_baseline_scorer()(_state(sample, raw), Target(""))
    )


def test_scorer_empty_response_retains_complete_audit_record() -> None:
    raw = '{"errors": []}'
    sample = holistic_source_supported_baseline_evaluation().dataset[0]
    score = _score(raw)
    assert score.value == {
        "json_valid": 1.0,
        "schema_valid": 1.0,
        "clean_acceptance": 1.0,
        "alleged_error_count": 0.0,
        "claim_localization_valid": 1.0,
        "evidence_references_valid": 1.0,
    }
    assert score.answer == raw
    assert score.metadata["complete_prompt"] == sample.input
    assert score.metadata["raw_response"] == raw
    assert score.metadata["parsed_response"] == {"errors": []}
    assert score.metadata["finding_signature"] == []
    assert score.metadata["benchmark"]["version"] == BENCHMARK_VERSION
    assert score.metadata["source"]["ticker"] == "AAPL"
    assert score.metadata["candidate_summary"] == sample.metadata["candidate_summary"]
    assert "summary_contract" not in score.metadata
    assert score.metadata["evaluator"]["model"] == "ollama/test-model"
    assert score.metadata["component_values"] == score.value
    assert set(score.metadata["diagnostics"]) == set(EVALUATOR_COMPONENT_NAMES)
    assert score.metadata["pending_adjudication"] == []
    json.dumps(score.metadata)


def test_scorer_retains_nonempty_findings_as_pending_without_labels() -> None:
    sample = holistic_source_supported_baseline_evaluation().dataset[0]
    claim = sample.metadata["candidate_summary"]["quarterly_performance"]["text"]
    finding = {
        "category": "quarterly_performance",
        "claim_text": claim,
        "error_type": "incorrect_numeric_value",
        "status": "contradicted",
        "explanation": "The cited paragraph differs.",
        "evidence_paragraphs": [3],
    }
    score = _score(json.dumps({"errors": [finding]}))
    assert score.value["clean_acceptance"] == 0.0
    assert score.value["alleged_error_count"] == 1.0
    assert score.metadata["pending_adjudication"] == [finding]
    assert score.metadata["finding_signature"][0]["error_type"] == "incorrect_numeric_value"
    serialized = json.dumps(score.metadata).lower()
    assert "false_positive" not in serialized
    assert "specificity" not in serialized


def test_scorer_invalid_response_preserves_raw_and_not_evaluable_details() -> None:
    raw = "not json"
    score = _score(raw)
    assert score.metadata["raw_response"] == raw
    assert score.metadata["parsed_response"] is None
    assert score.metadata["finding_signature"] is None
    assert score.metadata["pending_adjudication"] is None
    assert score.value["json_valid"] == 0.0
    assert score.metadata["diagnostics"]["schema_valid"]["status"] == "not_evaluable"


def test_scorer_registers_exact_component_metrics_without_adjudicated_labels() -> None:
    metrics = holistic_source_supported_baseline_scorer.__registry_info__.metadata[
        "metrics"
    ]
    assert set(metrics) == set(EVALUATOR_COMPONENT_NAMES)
    assert all(len(component_metrics) == 1 for component_metrics in metrics.values())
    assert not any("false_positive" in key or "specificity" in key for key in metrics)
