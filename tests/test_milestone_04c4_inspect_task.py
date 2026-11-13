import asyncio
from copy import deepcopy
import json
from types import SimpleNamespace

import pytest
from inspect_ai.model import ModelName, ModelOutput
from inspect_ai.scorer import Target

from inspect_finance_evals.evals import milestone_04c4_summary_question_generation as qag


def _valid_response() -> str:
    categories = list(qag.CATEGORY_KEYS)
    return json.dumps(
        {
            "questions": [
                {
                    "proposition": f"Example Corp has fact {index}.",
                    "category": categories[index % 4],
                }
                for index in range(qag.TARGET_QUESTIONS)
            ]
        }
    )


def _state(sample, raw_response: str | None = None):
    raw = raw_response if raw_response is not None else _valid_response()
    prompt = qag.build_generation_prompt(
        sample.metadata["ticker"],
        sample.metadata["fiscal_period"],
        sample.metadata["complete_summary"],
    )
    return SimpleNamespace(
        metadata={
            **deepcopy(sample.metadata),
            "generation_execution": {
                "complete_prompt": prompt,
                "raw_response": raw,
                "provider_reported_model": "mockllm/test-model",
                "runtime_error": None,
            },
        },
        model=ModelName("mockllm/test-model"),
        output=ModelOutput(model="mockllm/test-model", completion=raw),
    )


def _score(sample, raw_response: str | None = None):
    return asyncio.run(
        qag.summary_question_generation_scorer()(_state(sample, raw_response), Target(""))
    )


def test_dataset_has_three_stably_ordered_summary_only_samples() -> None:
    samples = qag.load_generation_samples()
    assert [sample.id for sample in samples] == [
        "aapl-summary-question-generation",
        "msft-summary-question-generation",
        "goog-summary-question-generation",
    ]
    assert [sample.metadata["ticker"] for sample in samples] == ["AAPL", "MSFT", "GOOG"]
    for sample in samples:
        assert sample.metadata["complete_summary"] == json.loads(sample.input)
        assert list(sample.metadata["complete_summary"]) == list(qag.CATEGORY_KEYS)
        assert all(isinstance(value, str) and value for value in sample.metadata["complete_summary"].values())


def test_hidden_inventory_contains_only_eight_positive_items() -> None:
    benchmark = qag.load_and_validate_benchmark()
    for sample in qag.load_generation_samples():
        bank = benchmark["contexts"][sample.metadata["ticker"]]["bank"]["items"]
        expected = {item["id"] for item in bank if item["proposition_kind"] == "positive"}
        retained = sample.metadata["hidden_reference_inventory"]
        assert len(retained) == 8
        assert {item["id"] for item in retained} == expected
        assert all(set(item) == {"id", "proposition", "category", "materiality"} for item in retained)


def test_prompt_excludes_hidden_and_source_artifacts() -> None:
    benchmark = qag.load_and_validate_benchmark()
    for sample in qag.load_generation_samples():
        prompt = qag.build_generation_prompt(
            sample.metadata["ticker"],
            sample.metadata["fiscal_period"],
            sample.metadata["complete_summary"],
        )
        context = benchmark["contexts"][sample.metadata["ticker"]]
        assert json.dumps(sample.metadata["complete_summary"], indent=2) in prompt
        assert context["paths"]["source"].read_text(encoding="utf-8") not in prompt
        assert "citations" not in prompt
        for forbidden in (
            "proposition_kind", "source_expected_answer", "summary_expected_answer",
            "annotation_note", "source_evidence", "hidden_reference_inventory",
        ):
            assert forbidden not in prompt


def test_changed_summary_identity_is_rejected() -> None:
    sample = qag.load_generation_samples()[0]
    metadata = deepcopy(sample.metadata)
    metadata["summary_identity"]["sha256"] = "0" * 64
    with pytest.raises(ValueError, match="summary context identity changed"):
        qag._validate_summary_identity(metadata)


def test_task_and_scorer_preserve_audit_data_and_numeric_count() -> None:
    eval_task = qag.summary_question_generation()
    assert len(eval_task.dataset) == 3
    assert eval_task.config.temperature == 0
    assert eval_task.config.max_tokens is None
    schema = qag.QUESTION_GENERATION_JSON_SCHEMA
    assert "minItems" not in schema["properties"]["questions"]
    sample = eval_task.dataset[0]
    score = _score(sample)
    assert score.value["proposition_count"] == 8.0
    assert all(value == 1.0 for key, value in score.value.items() if key != "proposition_count")
    assert score.metadata["summary_identity"] == sample.metadata["summary_identity"]
    assert score.metadata["complete_summary"] == sample.metadata["complete_summary"]
    assert score.metadata["hidden_reference_inventory"] == sample.metadata["hidden_reference_inventory"]
    assert score.metadata["generation"]["parsed_response"] == json.loads(score.answer)
    serialized = json.dumps(score.metadata).lower()
    assert "alignment_score" not in serialized
    assert "semantic_score" not in serialized


def test_solver_makes_one_summary_only_structured_call(monkeypatch) -> None:
    sample = qag.load_generation_samples()[0]
    calls = []

    class FakeModel:
        async def generate(self, prompt, config):
            calls.append((prompt, config))
            return ModelOutput(model="mockllm/test-model", completion=_valid_response())

    monkeypatch.setattr(qag, "get_model", lambda: FakeModel())
    state = SimpleNamespace(
        metadata=deepcopy(sample.metadata),
        model=ModelName("mockllm/test-model"),
        output=ModelOutput(),
    )
    solved = asyncio.run(qag.generate_summary_questions()(state, None))
    assert len(calls) == 1
    prompt, config = calls[0]
    assert json.dumps(sample.metadata["complete_summary"], indent=2) in prompt
    assert config.temperature == 0 and config.max_tokens is None
    assert "minItems" not in qag.QUESTION_GENERATION_JSON_SCHEMA["properties"]["questions"]
    assert solved.metadata["generation_execution"]["runtime_error"] is None


def test_runtime_error_makes_compliance_non_evaluable_and_count_zero() -> None:
    sample = qag.load_generation_samples()[0]
    state = _state(sample, raw_response="")
    state.metadata["generation_execution"]["runtime_error"] = "TimeoutError: timed out"
    score = asyncio.run(qag.summary_question_generation_scorer()(state, Target("")))
    assert score.value["proposition_count"] == 0.0
    assert all(value == 0.0 for value in score.value.values())

