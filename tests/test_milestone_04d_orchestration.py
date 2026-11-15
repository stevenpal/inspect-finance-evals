import asyncio
from copy import deepcopy
import json

from inspect_ai.model import ModelOutput

from inspect_finance_evals.evals import milestone_04a1_structured_transcript_summaries as a1
from inspect_finance_evals.evals import milestone_04d_model_generated_summary_qag as qag


class FakeModel:
    def __init__(self, name, responses):
        self.name = name
        self.responses = list(responses)
        self.calls = []

    def __str__(self):
        return self.name

    async def generate(self, prompt, config):
        self.calls.append((prompt, config))
        response = self.responses.pop(0)
        if isinstance(response, Exception):
            raise response
        return ModelOutput(model=self.name, completion=response)


def _summary():
    return json.dumps({
        key: {"text": f"Apple {key} fact.", "citations": [1]}
        for key in a1.CATEGORY_KEYS
    })


def _inventories(source):
    paragraph = next(iter(qag.summary_eval.parse_transcript_paragraphs(source)))
    return (
        json.dumps({"questions": [{
            "proposition": "Apple reported results.", "category": "quarterly_performance",
            "materiality": "critical", "source_evidence": [paragraph],
        }]}),
        json.dumps({"questions": [{
            "proposition": "Apple reported results.", "category": "quarterly_performance",
        }]}),
    )


def test_eligible_summary_is_shared_unchanged_with_both_qag_paths() -> None:
    sample = qag.load_model_generated_summary_samples()[0]
    coverage, alignment = _inventories(sample.input)
    raw_summary = _summary()
    summarizer = FakeModel("mock/summarizer", [raw_summary])
    generator = FakeModel("mock/generator", [coverage, alignment])
    answerer = FakeModel("mock/answerer", ['{"answer":"yes"}'] * 4)
    execution = asyncio.run(qag.execute_model_generated_summary_pipeline(
        deepcopy(sample.metadata), summarizer_model=summarizer,
        generator_model=generator, answerer_model=answerer,
    ))
    assert execution["summary_generation"]["eligibility"]["eligible"]
    assert len(summarizer.calls) == 1 and len(generator.calls) == 2 and len(answerer.calls) == 4
    assert raw_summary in answerer.calls[1][0]
    assert raw_summary in answerer.calls[3][0]
    parsed = json.loads(raw_summary)
    assert json.dumps(qag.qag.summary_qag.visible_summary(parsed), indent=2) in generator.calls[1][0]
    assert all(len(path["propositions"]) == 1 for path in execution["paths"].values())


def test_invalid_or_failed_summary_short_circuits_qag() -> None:
    sample = qag.load_model_generated_summary_samples()[0]
    for response in ("not json", TimeoutError("summary timeout")):
        generator = FakeModel("mock/generator", [])
        answerer = FakeModel("mock/answerer", [])
        execution = asyncio.run(qag.execute_model_generated_summary_pipeline(
            deepcopy(sample.metadata), summarizer_model=FakeModel("mock/summarizer", [response]),
            generator_model=generator, answerer_model=answerer,
        ))
        assert not execution["summary_generation"]["eligibility"]["eligible"]
        assert not generator.calls and not answerer.calls
        assert {path["status"] for path in execution["paths"].values()} == {"not_executed"}
        aggregate = qag.aggregate_model_generated_summary(execution)
        assert aggregate["paths"]["coverage"]["coverage"]["value"] is None
        assert aggregate["operational"]["attempted_calls"] == 1
        assert aggregate["operational"]["skipped_qag_paths"] == 2


def test_qag_failures_remain_isolated_after_summary_eligibility() -> None:
    sample = qag.load_model_generated_summary_samples()[0]
    _, alignment = _inventories(sample.input)
    execution = asyncio.run(qag.execute_model_generated_summary_pipeline(
        deepcopy(sample.metadata),
        summarizer_model=FakeModel("mock/summarizer", [_summary()]),
        generator_model=FakeModel("mock/generator", [TimeoutError("coverage"), alignment]),
        answerer_model=FakeModel("mock/answerer", [TimeoutError("source"), '{"answer":"yes"}']),
    ))
    assert execution["paths"]["coverage"]["generation"]["runtime_error"]
    assert len(execution["paths"]["alignment"]["propositions"]) == 1
    assert execution["paths"]["alignment"]["propositions"][0]["trials"]["source"]["runtime_error"]


def test_three_roles_default_or_resolve_independently(monkeypatch) -> None:
    task_model = FakeModel("mock/task", [])
    resolved = {
        name: FakeModel(name, []) for name in ("mock/summary", "mock/generator", "mock/answerer")
    }
    monkeypatch.setattr(qag, "get_model", lambda value: resolved[value])
    summary, generator, answerer, roles = qag.resolve_model_roles(task_model, None, None, None)
    assert summary is generator is answerer is task_model
    assert all(record["requested"] is None for record in roles.values())
    summary, generator, answerer, roles = qag.resolve_model_roles(
        task_model, "mock/summary", "mock/generator", "mock/answerer"
    )
    assert [summary, generator, answerer] == list(resolved.values())
    assert roles["summarizer"]["settings"]["response_schema"] == a1.RESPONSE_SCHEMA["name"]


def test_each_override_and_two_model_assignment(monkeypatch) -> None:
    task_model = FakeModel("mock/task", [])
    resolved = {
        name: FakeModel(name, []) for name in ("mock/one", "mock/two")
    }
    monkeypatch.setattr(qag, "get_model", lambda value: resolved[value])
    for index in range(3):
        overrides = [None, None, None]
        overrides[index] = "mock/one"
        models = qag.resolve_model_roles(task_model, *overrides)[:3]
        assert models[index] is resolved["mock/one"]
        assert all(model is task_model for position, model in enumerate(models) if position != index)
    summary, generator, answerer, roles = qag.resolve_model_roles(
        task_model, "mock/one", "mock/two", "mock/two"
    )
    assert summary is resolved["mock/one"]
    assert generator is answerer is resolved["mock/two"]
    assert roles["generator"]["requested"] == roles["answerer"]["requested"] == "mock/two"
