import asyncio
import json
from copy import deepcopy
from types import SimpleNamespace

import pytest
from inspect_ai.model import ModelName, ModelOutput
from inspect_ai.scorer import Target

from inspect_finance_evals.evals import milestone_04c1_fixed_question_coverage as qag


def _state(sample, source='{"answer":"yes"}', summary='{"answer":"idk"}'):
    trials = {
        "source": {"prompt": qag.build_answer_prompt(sample.metadata["question"]["proposition"], sample.metadata["contexts"]["source"]), "raw_response": source, "provider_reported_model": "test-model", "runtime_error": None},
        "summary": {"prompt": qag.build_answer_prompt(sample.metadata["question"]["proposition"], sample.metadata["contexts"]["summary"]), "raw_response": summary, "provider_reported_model": "test-model", "runtime_error": None},
    }
    return SimpleNamespace(metadata=deepcopy(sample.metadata), model=ModelName("mockllm/test-model"), output=SimpleNamespace(completion=json.dumps(trials)))


def _score(sample, source='{"answer":"yes"}', summary='{"answer":"idk"}'):
    return asyncio.run(qag.fixed_question_answering_scorer()(_state(sample, source, summary), Target("")))


def test_dataset_has_one_stably_ordered_sample_and_two_isolated_contexts_per_question():
    benchmark = qag.load_and_validate_benchmark()
    samples = qag.load_benchmark_samples()
    expected_ids = [question["id"] for context in benchmark["contexts"].values() for question in context["bank"]["questions"]]
    assert [sample.id for sample in samples] == expected_ids
    assert len(samples) == sum(context["distribution"]["question_count"] for context in benchmark["contexts"].values())
    for sample in samples:
        assert set(sample.metadata["contexts"]) == {"source", "summary"}
        source_prompt = qag.build_answer_prompt(sample.input, sample.metadata["contexts"]["source"])
        summary_prompt = qag.build_answer_prompt(sample.input, sample.metadata["contexts"]["summary"])
        assert sample.metadata["contexts"]["source"] in source_prompt
        assert sample.metadata["contexts"]["summary"] not in source_prompt
        assert sample.metadata["contexts"]["summary"] in summary_prompt
        assert sample.metadata["contexts"]["source"] not in summary_prompt


def test_changed_context_identity_is_rejected_before_scoring():
    sample = qag.load_benchmark_samples()[0]
    state = _state(sample)
    state.metadata["context_identities"]["source"]["sha256"] = "0" * 64
    with pytest.raises(ValueError, match="source context identity changed"):
        asyncio.run(qag.fixed_question_answering_scorer()(state, Target("")))


def test_task_discovery_contract_and_paired_score_preserve_complete_audit_data():
    task = qag.fixed_question_coverage_answering()
    assert task.solver.__registry_info__.name.endswith("/paired_context_answering")
    assert task.scorer[0].__registry_info__.name.endswith("/fixed_question_answering_scorer")
    assert task.config.temperature == 0
    assert task.config.response_schema.name == qag.ANSWER_RESPONSE_SCHEMA["name"]
    sample = task.dataset[0]
    score = _score(sample)
    assert set(score.metadata["trials"]) == {"source", "summary"}
    assert all(trial["complete_prompt"] and "raw_response" in trial and "parsed_response" in trial for trial in score.metadata["trials"].values())
    assert score.metadata["context_identities"] == sample.metadata["context_identities"]
    assert score.metadata["evaluator"]["settings"] == qag.GENERATION_SETTINGS
    assert score.metadata["question"] == sample.metadata["question"]
    assert all("diagnostics" in trial and "gold_provenance" in trial and "runtime_error" in trial for trial in score.metadata["trials"].values())


def test_reporting_is_separate_stratified_and_exposes_answer_collapse():
    records = []
    for sample in qag.load_benchmark_samples():
        records.append(_score(sample, '{"answer":"yes"}', '{"answer":"yes"}').metadata)
    report = qag.aggregate_calibration_reporting(records)
    assert set(report) == {"source", "summary", "strata"}
    assert set(report["strata"]) == {"ticker", "category", "materiality"}
    assert report["source"]["question_count"] == len(records)
    for kind in qag.TRIAL_KINDS:
        matrix = report[kind]["confusion_matrix"]
        assert sum(matrix[label]["yes"] for label in qag.ANSWER_ENUM) == len(records)
        assert report[kind]["per_label_recall"]["no"]["value"] == 0
        assert report[kind]["per_label_recall"]["idk"]["value"] == 0
    serialized = json.dumps(report).lower()
    assert "coverage_score" not in serialized
    assert "alignment" not in serialized
    assert "composite" not in serialized


def test_runtime_error_is_retained_and_non_evaluable():
    sample = qag.load_benchmark_samples()[0]
    state = _state(sample)
    state.metadata["trial_execution"] = json.loads(state.output.completion)
    state.metadata["trial_execution"]["source"].update(raw_response="", runtime_error="TimeoutError: timed out")
    score = asyncio.run(qag.fixed_question_answering_scorer()(state, Target("")))
    assert score.metadata["trials"]["source"]["runtime_error"] == "TimeoutError: timed out"
    assert score.value["source_evaluable"] == 0.0


def test_paired_solver_sends_both_isolated_prompts_to_active_model(monkeypatch):
    sample = qag.load_benchmark_samples()[0]
    prompts = []

    class FakeModel:
        async def generate(self, prompt, config):
            prompts.append((prompt, config))
            return ModelOutput(model="mockllm/test-model", completion='{"answer":"yes"}')

    monkeypatch.setattr(qag, "get_model", lambda: FakeModel())
    state = SimpleNamespace(
        metadata=deepcopy(sample.metadata),
        model=ModelName("mockllm/test-model"),
        output=ModelOutput(),
    )
    solved = asyncio.run(qag.paired_context_answering()(state, None))
    assert len(prompts) == 2
    assert sample.metadata["contexts"]["source"] in prompts[0][0]
    assert sample.metadata["contexts"]["summary"] not in prompts[0][0]
    assert sample.metadata["contexts"]["summary"] in prompts[1][0]
    assert sample.metadata["contexts"]["source"] not in prompts[1][0]
    assert all(config.response_schema.name == qag.ANSWER_RESPONSE_SCHEMA["name"] for _, config in prompts)
    assert all(trial["runtime_error"] is None for trial in solved.metadata["trial_execution"].values())
