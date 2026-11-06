import asyncio
from copy import deepcopy
import json
from types import SimpleNamespace

import pytest
from inspect_ai.model import ModelName, ModelOutput
from inspect_ai.scorer import Target

from inspect_finance_evals.evals import milestone_04c2_source_question_generation as qag


def _item(paragraph: int) -> dict[str, object]:
    return {
        "proposition": "Example Corp reported quarterly revenue of $12.4 billion.",
        "category": "quarterly_performance",
        "materiality": "critical",
        "source_evidence": [paragraph],
    }


def _valid_response(sample) -> str:
    first_paragraph = next(iter(qag.parse_transcript_paragraphs(sample.input)))
    return json.dumps(
        {"questions": [_item(first_paragraph) for _ in range(qag.MIN_QUESTIONS)]}
    )


def _state(sample, raw_response: str | None = None):
    raw = raw_response if raw_response is not None else _valid_response(sample)
    prompt = qag.build_generation_prompt(
        sample.metadata["ticker"],
        sample.metadata["fiscal_period"],
        sample.metadata["complete_transcript"],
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
        qag.source_question_generation_scorer()(
            _state(sample, raw_response), Target("")
        )
    )


def test_dataset_has_one_stably_ordered_sample_per_locked_context() -> None:
    benchmark = qag.load_and_validate_benchmark()
    samples = qag.load_generation_samples()
    assert [sample.id for sample in samples] == [
        "aapl-source-question-generation",
        "msft-source-question-generation",
        "goog-source-question-generation",
    ]
    assert [sample.metadata["ticker"] for sample in samples] == ["AAPL", "MSFT", "GOOG"]
    for sample in samples:
        ticker = sample.metadata["ticker"]
        manifest_context = benchmark["manifest"]["contexts"][ticker]
        assert sample.input == sample.metadata["complete_transcript"]
        assert qag.parse_transcript_paragraphs(sample.input)
        assert sample.metadata["source_identity"] == manifest_context["source"]
        assert sample.metadata["fiscal_period"] == manifest_context["fiscal_period"]


def test_hidden_reference_inventory_contains_only_source_yes_items() -> None:
    benchmark = qag.load_and_validate_benchmark()
    for sample in qag.load_generation_samples():
        ticker = sample.metadata["ticker"]
        bank_questions = benchmark["contexts"][ticker]["bank"]["questions"]
        expected = {
            item["id"] for item in bank_questions if item["source_expected_answer"] == "yes"
        }
        excluded = {
            item["id"] for item in bank_questions if item["source_expected_answer"] != "yes"
        }
        retained = sample.metadata["hidden_reference_inventory"]
        assert {item["id"] for item in retained} == expected
        assert not ({item["id"] for item in retained} & excluded)
        assert all(
            set(item) == {"id", "proposition", "category", "materiality", "source_evidence"}
            for item in retained
        )


def test_prompt_contains_source_inputs_without_hidden_benchmark_artifacts() -> None:
    benchmark = qag.load_and_validate_benchmark()
    for sample in qag.load_generation_samples():
        ticker = sample.metadata["ticker"]
        prompt = qag.build_generation_prompt(
            ticker,
            sample.metadata["fiscal_period"],
            sample.metadata["complete_transcript"],
        )
        context = benchmark["contexts"][ticker]
        assert sample.metadata["complete_transcript"] in prompt
        assert ticker in prompt and sample.metadata["fiscal_period"] in prompt
        assert json.dumps(context["summary"], indent=2) not in prompt
        assert context["bank"]["bank_id"] not in prompt
        assert "source_expected_answer" not in prompt
        assert "summary_expected_answer" not in prompt
        assert "annotation_note" not in prompt
        assert "hidden_reference_inventory" not in prompt


def test_changed_source_identity_is_rejected() -> None:
    sample = qag.load_generation_samples()[0]
    metadata = deepcopy(sample.metadata)
    metadata["source_identity"]["sha256"] = "0" * 64
    with pytest.raises(ValueError, match="source context identity changed"):
        qag._validate_source_identity(metadata)


def test_task_is_discoverable_and_preserves_audit_data_without_semantic_score() -> None:
    eval_task = qag.source_question_generation()
    assert len(eval_task.dataset) == 3
    assert eval_task.solver.__registry_info__.name.endswith("/generate_source_questions")
    assert eval_task.scorer[0].__registry_info__.name.endswith(
        "/source_question_generation_scorer"
    )
    assert eval_task.config.temperature == 0
    assert eval_task.config.max_tokens == qag.MAX_OUTPUT_TOKENS
    assert (
        eval_task.config.response_schema.name
        == qag.QUESTION_GENERATION_RESPONSE_SCHEMA["name"]
    )
    sample = eval_task.dataset[0]
    score = _score(sample)
    assert all(value == 1.0 for value in score.value.values())
    assert score.metadata["source_identity"] == sample.metadata["source_identity"]
    assert score.metadata["hidden_reference_inventory"] == sample.metadata[
        "hidden_reference_inventory"
    ]
    assert score.metadata["evaluator"]["settings"] == qag.GENERATION_SETTINGS
    generation = score.metadata["generation"]
    assert generation["complete_prompt"]
    assert generation["raw_response"] == score.answer
    assert generation["parsed_response"] == json.loads(score.answer)
    assert generation["runtime_error"] is None
    serialized = json.dumps(score.metadata).lower()
    assert "coverage_score" not in serialized
    assert "semantic_score" not in serialized
    assert "summary_expected_answer" not in generation["complete_prompt"]


def test_solver_makes_one_source_only_structured_call(monkeypatch) -> None:
    sample = qag.load_generation_samples()[0]
    calls = []

    class FakeModel:
        async def generate(self, prompt, config):
            calls.append((prompt, config))
            return ModelOutput(
                model="mockllm/test-model", completion=_valid_response(sample)
            )

    monkeypatch.setattr(qag, "get_model", lambda: FakeModel())
    state = SimpleNamespace(
        metadata=deepcopy(sample.metadata),
        model=ModelName("mockllm/test-model"),
        output=ModelOutput(),
    )
    solved = asyncio.run(qag.generate_source_questions()(state, None))
    assert len(calls) == 1
    prompt, config = calls[0]
    assert sample.metadata["complete_transcript"] in prompt
    assert config.temperature == 0
    assert config.max_tokens == qag.MAX_OUTPUT_TOKENS
    assert config.response_schema.name == qag.QUESTION_GENERATION_RESPONSE_SCHEMA["name"]
    assert solved.metadata["generation_execution"]["runtime_error"] is None


def test_runtime_error_is_retained_and_components_are_non_evaluable() -> None:
    sample = qag.load_generation_samples()[0]
    state = _state(sample, raw_response="")
    state.metadata["generation_execution"]["runtime_error"] = "TimeoutError: timed out"
    score = asyncio.run(
        qag.source_question_generation_scorer()(state, Target(""))
    )
    assert score.metadata["generation"]["runtime_error"] == "TimeoutError: timed out"
    assert all(value == 0.0 for value in score.value.values())
