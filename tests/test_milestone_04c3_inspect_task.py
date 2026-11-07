import asyncio
import json
from copy import deepcopy
from types import SimpleNamespace

import pytest
from inspect_ai.model import ModelName, ModelOutput
from inspect_ai.scorer import Target

from inspect_finance_evals.evals import milestone_04c3_summary_question_answering as qag


def _state(sample, source='{"answer":"yes"}', summary='{"answer":"yes"}'):
    trials = {
        "source": {
            "prompt": qag.build_answer_prompt(
                sample.input, sample.metadata["contexts"]["source"]
            ),
            "raw_response": source,
            "provider_reported_model": "test-model",
            "runtime_error": None,
        },
        "summary": {
            "prompt": qag.build_answer_prompt(
                sample.input, sample.metadata["contexts"]["summary"]
            ),
            "raw_response": summary,
            "provider_reported_model": "test-model",
            "runtime_error": None,
        },
    }
    return SimpleNamespace(
        metadata=deepcopy(sample.metadata),
        model=ModelName("mockllm/test-model"),
        output=SimpleNamespace(completion=json.dumps(trials)),
    )


def _score(sample, source='{"answer":"yes"}', summary='{"answer":"yes"}'):
    return asyncio.run(
        qag.summary_question_answering_scorer()(
            _state(sample, source, summary), Target("")
        )
    )


def test_dataset_has_36_stably_ordered_samples_and_reuses_canonical_contexts() -> None:
    benchmark = qag.load_and_validate_benchmark()
    samples = qag.load_benchmark_samples()
    expected_ids = [
        item["id"]
        for context in benchmark["contexts"].values()
        for item in context["bank"]["items"]
    ]
    assert len(samples) == 36
    assert [sample.id for sample in samples] == expected_ids
    assert [sample.id for sample in samples[::12]] == ["aapl-a01", "msft-a01", "goog-a01"]
    for ticker_index, ticker in enumerate(("AAPL", "MSFT", "GOOG")):
        ticker_samples = samples[ticker_index * 12 : (ticker_index + 1) * 12]
        assert {sample.metadata["ticker"] for sample in ticker_samples} == {ticker}
        assert len({sample.metadata["contexts"]["source"] for sample in ticker_samples}) == 1
        assert len({sample.metadata["contexts"]["summary"] for sample in ticker_samples}) == 1
        assert all(
            set(sample.metadata["context_identities"]) == {"source", "summary"}
            for sample in ticker_samples
        )
    assert {
        sample.metadata["question"]["proposition_kind"] for sample in samples
    } == qag.PROPOSITION_KINDS


def test_visible_prompts_isolate_context_and_hide_gold_annotations() -> None:
    for sample in qag.load_benchmark_samples():
        source = sample.metadata["contexts"]["source"]
        summary = sample.metadata["contexts"]["summary"]
        source_prompt = qag.build_answer_prompt(sample.input, source)
        summary_prompt = qag.build_answer_prompt(sample.input, summary)
        assert source in source_prompt and summary not in source_prompt
        assert summary in summary_prompt and source not in summary_prompt
        for annotation_field in (
            "proposition_kind", "annotation_note", "source_evidence", "expected_answer"
        ):
            assert annotation_field not in source_prompt
            assert annotation_field not in summary_prompt


def test_task_contract_represents_72_calls_per_complete_epoch() -> None:
    eval_task = qag.summary_question_answering()
    assert len(eval_task.dataset) * len(qag.TRIAL_KINDS) == 72
    assert eval_task.solver.__registry_info__.name.endswith("/paired_context_answering")
    assert eval_task.scorer[0].__registry_info__.name.endswith(
        "/summary_question_answering_scorer"
    )
    assert eval_task.config.temperature == 0
    assert eval_task.config.response_schema.name == qag.ANSWER_RESPONSE_SCHEMA["name"]


def test_scorer_uses_context_gold_and_retains_complete_reconstruction_metadata() -> None:
    omission = next(
        sample
        for sample in qag.load_benchmark_samples()
        if sample.metadata["question"]["proposition_kind"] == "source_omission_control"
    )
    score = _score(omission, '{"answer":"yes"}', '{"answer":"idk"}')
    assert score.value == {
        "source_correct": 1.0,
        "source_evaluable": 1.0,
        "summary_correct": 1.0,
        "summary_evaluable": 1.0,
    }
    assert score.metadata["benchmark"]["question_id"] == omission.id
    assert score.metadata["question"] == omission.metadata["question"]
    assert score.metadata["context_identities"] == omission.metadata["context_identities"]
    assert score.metadata["evaluator"]["settings"] == qag.GENERATION_SETTINGS
    for trial in score.metadata["trials"].values():
        assert trial["complete_prompt"]
        assert "raw_response" in trial and "parsed_response" in trial
        assert "diagnostics" in trial and "gold_provenance" in trial
        assert "provider_reported_model" in trial and "runtime_error" in trial
        assert trial["aggregate_dimensions"]["proposition_kind"] == "source_omission_control"


def test_malformed_response_and_one_sided_runtime_error_remain_non_evaluable() -> None:
    sample = qag.load_benchmark_samples()[0]
    malformed = _score(sample, '{"answer":"yes","extra":true}', "not json")
    assert malformed.value["source_evaluable"] == 0.0
    assert malformed.value["summary_evaluable"] == 0.0
    assert malformed.metadata["trials"]["source"]["diagnostics"]["values"] == {
        "json_valid": True,
        "exact_schema": False,
        "enum_valid": True,
    }
    state = _state(sample)
    state.metadata["trial_execution"] = json.loads(state.output.completion)
    state.metadata["trial_execution"]["source"].update(
        raw_response="", runtime_error="TimeoutError: timed out"
    )
    score = asyncio.run(qag.summary_question_answering_scorer()(state, Target("")))
    assert score.metadata["trials"]["source"]["runtime_error"] == "TimeoutError: timed out"
    assert score.value["source_evaluable"] == 0.0
    assert score.value["summary_evaluable"] == 1.0


def test_changed_context_identity_is_rejected_before_scoring() -> None:
    sample = qag.load_benchmark_samples()[0]
    state = _state(sample)
    state.metadata["context_identities"]["summary"]["sha256"] = "0" * 64
    with pytest.raises(ValueError, match="summary context identity changed"):
        asyncio.run(qag.summary_question_answering_scorer()(state, Target("")))


def test_paired_solver_makes_fresh_isolated_calls_in_source_summary_order(monkeypatch) -> None:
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
    source = sample.metadata["contexts"]["source"]
    summary = sample.metadata["contexts"]["summary"]
    assert source in prompts[0][0] and summary not in prompts[0][0]
    assert summary in prompts[1][0] and source not in prompts[1][0]
    assert all(config.temperature == 0 for _, config in prompts)
    assert all(
        config.response_schema.name == qag.ANSWER_RESPONSE_SCHEMA["name"]
        for _, config in prompts
    )
    assert set(solved.metadata["trial_execution"]) == {"source", "summary"}


def test_reporting_is_separate_complete_stratified_and_exposes_answer_collapse() -> None:
    records = [
        _score(sample, '{"answer":"yes"}', '{"answer":"yes"}').metadata
        for sample in qag.load_benchmark_samples()
    ]
    report = qag.aggregate_calibration_reporting(records)
    assert set(report) == {"source", "summary", "strata"}
    assert set(report["strata"]) == {
        "ticker", "expected_answer", "category", "materiality", "proposition_kind"
    }
    assert report["source"]["sample_count"] == 36
    for kind in qag.TRIAL_KINDS:
        matrix = report[kind]["confusion_matrix"]
        assert sum(matrix[label]["yes"] for label in qag.ANSWER_ENUM) == 36
        assert report[kind]["per_label_recall"]["no"]["value"] == 0
        assert report[kind]["per_label_recall"]["idk"]["value"] == 0
        assert report["strata"]["expected_answer"]["yes"][kind]["trial_count"] > 0
    serialized = json.dumps(report).lower()
    for forbidden in ("alignment_score", "candidate_summary", "coverage_score", "composite"):
        assert forbidden not in serialized
