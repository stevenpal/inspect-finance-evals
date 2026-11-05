import asyncio
import json
from types import SimpleNamespace

from inspect_ai.model import ModelName
from inspect_ai.scorer import Target

from inspect_finance_evals.evals.milestone_04b1_source_supported_baseline_evaluation import (
    EVALUATOR_RESPONSE_SCHEMA,
    GENERATION_SETTINGS,
)
from inspect_finance_evals.evals.milestone_04b3_multi_mutation_evaluation import (
    BENCHMARK_VERSION,
    EVALUATOR_INSTRUCTIONS,
    EVALUATOR_PROTOCOL,
    _prompt,
    aggregate_benchmark_reporting,
    constituent_control_comparisons,
    holistic_multi_mutation_evaluation,
    holistic_multi_mutation_scorer,
)


def _state(sample, response):
    return SimpleNamespace(
        input=sample.input,
        metadata=sample.metadata,
        model=ModelName("ollama/test-model"),
        output=SimpleNamespace(completion=json.dumps(response), model="test-model"),
    )


def _score(sample, response):
    return asyncio.run(holistic_multi_mutation_scorer()(_state(sample, response), Target("")))


def _record(case_id, kind, labels, matched_indexes):
    assignments = [{"known_error_index": index} for index in matched_indexes]
    return {
        "benchmark": {"case_id": case_id},
        "case_kind": kind,
        "known_errors": labels,
        "detection_diagnostics": {"matching": {"assignments": assignments}},
    }


def test_task_has_one_stable_protocol_path_for_exactly_eighteen_cases():
    task = holistic_multi_mutation_evaluation()
    kinds = [sample.metadata["case_kind"] for sample in task.dataset]
    assert kinds == ["source_supported"] * 3 + ["single_mutation"] * 9 + ["multi_mutation"] * 6
    assert all(sample.metadata["benchmark_version"] == BENCHMARK_VERSION for sample in task.dataset)
    assert all(sample.metadata["evaluator_protocol"] == EVALUATOR_PROTOCOL for sample in task.dataset)
    assert all(sample.metadata["prompt_builder"] == f"{_prompt.__module__}.{_prompt.__name__}" for sample in task.dataset)
    assert all(sample.metadata["evaluator_instructions"] == EVALUATOR_INSTRUCTIONS for sample in task.dataset)
    assert all(sample.metadata["scorer_path"].endswith(".holistic_multi_mutation_scorer") for sample in task.dataset)
    assert task.solver.__registry_info__.name == "inspect_ai/generate"
    assert task.scorer[0].__registry_info__.name.endswith("/holistic_multi_mutation_scorer")
    assert task.config.temperature == GENERATION_SETTINGS["temperature"] == 0
    assert task.config.response_schema.name == EVALUATOR_RESPONSE_SCHEMA["name"]


def test_hidden_labels_are_metadata_only_and_multi_scoring_is_auditable():
    samples = holistic_multi_mutation_evaluation().dataset
    for sample in samples:
        visible = json.dumps({"input": sample.input, "target": sample.target})
        assert '"hidden_labels"' not in visible
        assert '"mutation_id"' not in visible
    multi = samples[-1]
    findings = [
        {
            "category": label["affected_category"],
            "claim_text": label["mutated_claim"],
            "error_type": label["expected_error_type"],
            "status": "material_omission" if label["mutated_claim"] is None else "contradicted",
            "explanation": "Known mutation.",
            "evidence_paragraphs": label["evidence_paragraphs"],
        }
        for label in multi.metadata["hidden_labels"]
    ]
    score = _score(multi, {"errors": findings})
    assert score.value["strict_error_recall"] == 1.0
    assert len(score.metadata["detection_diagnostics"]["matching"]["assignments"]) == len(findings)
    assert len(score.metadata["mutation_diagnostics"]) == len(findings)


def test_aggregate_reporting_separates_case_kinds_and_has_no_composite_score():
    scores = [_score(sample, {"errors": []}) for sample in holistic_multi_mutation_evaluation().dataset]
    report = aggregate_benchmark_reporting([score.metadata for score in scores])
    assert report["clean_behavior"]["case_count"] == 3
    assert report["single_mutation_detection"]["case_count"] == 9
    assert report["multi_mutation_detection"]["case_count"] == 6
    assert len(report["per_error_type"]) == 9
    assert "summary_quality_score" not in json.dumps(report)


def test_constituent_comparisons_cover_four_outcomes_and_only_one_is_interaction():
    labels = [
        {"mutation_id": f"mutation-{index}", "control_case_id": f"control-{index}"}
        for index in range(4)
    ]
    records = [
        _record(f"control-{index}", "single_mutation", [label], [0] if index in {0, 1} else [])
        for index, label in enumerate(labels)
    ]
    records.append(_record("multi", "multi_mutation", labels, [0, 2]))
    comparisons = constituent_control_comparisons(records)
    assert {item["outcome"] for item in comparisons} == {
        "detected_alone_detected_combined",
        "detected_alone_missed_combined",
        "missed_alone_detected_combined",
        "missed_alone_missed_combined",
    }
    interactions = [item for item in comparisons if item["potential_interaction"]]
    assert [item["outcome"] for item in interactions] == ["detected_alone_missed_combined"]
    missed_both = next(item for item in comparisons if item["outcome"] == "missed_alone_missed_combined")
    assert missed_both["interpretation"] == "no_interaction_attribution"
