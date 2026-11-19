from __future__ import annotations

import asyncio
from copy import deepcopy
import json

from inspect_ai.model import ModelOutput

from inspect_finance_evals.evals import milestone_04e_multi_company_news_qag as qag
from inspect_finance_evals.evals import milestone_04e_news_summary as summary


class FakeModel:
    def __init__(self, name: str, responses: list[object]):
        self.name = name
        self.responses = list(responses)
        self.calls: list[tuple[str, object]] = []

    def __str__(self) -> str:
        return self.name

    async def generate(self, prompt, config):
        self.calls.append((prompt, config))
        response = self.responses.pop(0)
        if isinstance(response, Exception):
            raise response
        return ModelOutput(model=self.name, completion=response)


def _summary() -> str:
    return json.dumps(
        {
            "material_developments": [{"text": "Apple introduced a service.", "citations": [1]}],
            "target_company_significance": [{"text": "The service affects Apple's strategy.", "citations": [1]}],
            "comparative_context": [],
            "uncertainties_and_watch_items": [],
        }
    )


def _inventories(sample):
    evidence = next(iter(sample.metadata["evidence_units"]))
    return (
        json.dumps({"questions": [{
            "proposition": "Apple introduced a service.",
            "category": "material_developments",
            "source_evidence": [evidence],
        }]}),
        json.dumps({"questions": [{
            "proposition": "Apple introduced a service.",
            "category": "material_developments",
        }]}),
    )


def test_dataset_has_exact_stable_offline_samples(monkeypatch) -> None:
    samples = qag.load_news_qag_samples()
    assert [sample.id for sample in samples] == [
        "aapl-multi-company-news-qag",
        "googl-multi-company-news-qag",
        "msft-multi-company-news-qag",
    ]
    assert [sample.metadata["ticker"] for sample in samples] == ["AAPL", "GOOGL", "MSFT"]
    for sample in samples:
        qag.validate_sample_identity(sample.metadata)
        assert sample.input == sample.metadata["contexts"]["source"]
        assert sample.metadata["article_identity"]["sha256"]
        assert sample.metadata["article_type"]

    changed = deepcopy(samples[0].metadata)
    changed["article_identity"]["sha256"] = "changed"
    try:
        qag.validate_sample_identity(changed)
    except ValueError as exc:
        assert "identity changed" in str(exc)
    else:
        raise AssertionError("identity drift must fail closed")

    original_loader = qag.load_frozen_news_articles

    def missing():
        return [item for item in original_loader() if item["ticker"] != "AAPL"]

    monkeypatch.setattr(qag, "load_frozen_news_articles", missing)
    try:
        qag.validate_sample_identity(samples[0].metadata)
    except ValueError as exc:
        assert "missing" in str(exc)
    else:
        raise AssertionError("missing fixture must fail closed")


def test_one_summary_is_shared_unchanged_across_paths() -> None:
    sample = qag.load_news_qag_samples()[0]
    coverage, alignment = _inventories(sample)
    raw = _summary()
    summarizer = FakeModel("mock/summary", [raw])
    generator = FakeModel("mock/generator", [coverage, alignment])
    answerer = FakeModel("mock/answerer", ['{"answer":"yes"}'] * 4)
    execution = asyncio.run(
        qag.execute_news_pipeline(
            deepcopy(sample.metadata),
            summarizer_model=summarizer,
            generator_model=generator,
            answerer_model=answerer,
        )
    )
    assert execution["summary_generation"]["eligibility"]["eligible"]
    assert len(summarizer.calls) == 1 and len(generator.calls) == 2 and len(answerer.calls) == 4
    assert raw in answerer.calls[1][0] and raw in answerer.calls[3][0]
    assert "citations" not in generator.calls[1][0].split("## COMPLETE VISIBLE STRUCTURED SUMMARY", 1)[1]


def test_every_summary_gate_short_circuits_both_paths() -> None:
    sample = qag.load_news_qag_samples()[0]
    candidates = [
        (TimeoutError("summary timeout"), "summary_runtime_error"),
        ("not json", "json_invalid"),
        (json.dumps({}), "schema_invalid"),
        (json.dumps({
            "material_developments": [{"text": "Apple changed.", "citations": [1]}],
            "target_company_significance": [],
            "comparative_context": [],
            "uncertainties_and_watch_items": [],
        }), "required_category_content_missing"),
    ]
    for response, reason in candidates:
        generator = FakeModel("mock/generator", [])
        answerer = FakeModel("mock/answerer", [])
        execution = asyncio.run(qag.execute_news_pipeline(
            deepcopy(sample.metadata),
            summarizer_model=FakeModel("mock/summary", [response]),
            generator_model=generator,
            answerer_model=answerer,
        ))
        assert reason in execution["summary_generation"]["eligibility"]["reasons"]
        assert not generator.calls and not answerer.calls
        assert {record["status"] for record in execution["paths"].values()} == {"not_executed"}


def test_path_and_individual_answer_failures_are_isolated() -> None:
    sample = qag.load_news_qag_samples()[0]
    _, alignment = _inventories(sample)
    execution = asyncio.run(qag.execute_news_pipeline(
        deepcopy(sample.metadata),
        summarizer_model=FakeModel("mock/summary", [_summary()]),
        generator_model=FakeModel("mock/generator", [TimeoutError("coverage"), alignment]),
        answerer_model=FakeModel("mock/answerer", [TimeoutError("source"), '{"answer":"yes"}']),
    ))
    assert execution["paths"]["coverage"]["generation"]["runtime_error"]
    proposition = execution["paths"]["alignment"]["propositions"][0]
    assert proposition["trials"]["source"]["runtime_error"]
    assert proposition["trials"]["summary"]["predicted_answer"] == "yes"


def test_comparator_heavy_over_budget_summary_executes_both_qag_paths() -> None:
    sample = qag.load_news_qag_samples()[1]
    evidence = next(iter(sample.metadata["evidence_units"]))
    candidate = {
        "material_developments": [{"text": "Alphabet reported a YouTube development.", "citations": [evidence]}],
        "target_company_significance": [{"text": "The development matters to Alphabet.", "citations": [evidence]}],
        "comparative_context": [
            {"text": f"Comparator {index} challenged YouTube.", "citations": [evidence]}
            for index in range(1, 5)
        ],
        "uncertainties_and_watch_items": [{"text": "Competition remains a watch item.", "citations": [evidence]}],
    }
    coverage = json.dumps({"questions": [{
        "proposition": "Alphabet reported a YouTube development.",
        "category": "material_developments",
        "source_evidence": [evidence],
    }]})
    alignment = json.dumps({"questions": [
        {"proposition": claim["text"], "category": category}
        for category, claims in candidate.items()
        for claim in claims
    ]})
    generator = FakeModel("mock/generator", [coverage, alignment])
    answerer = FakeModel("mock/answerer", ['{"answer":"yes"}'] * 16)
    execution = asyncio.run(qag.execute_news_pipeline(
        deepcopy(sample.metadata),
        summarizer_model=FakeModel("mock/summary", [json.dumps(candidate)]),
        generator_model=generator,
        answerer_model=answerer,
    ))
    summary_record = execution["summary_generation"]
    assert summary_record["eligibility"]["eligible"]
    assert summary_record["component_values"]["schema_valid"]
    assert not summary_record["component_values"]["total_claim_count"]
    assert not summary_record["component_values"]["per_category_claim_count"]
    assert set(execution["paths"]) == {"coverage", "alignment"}
    assert all("status" not in path for path in execution["paths"].values())
    assert len(generator.calls) == 2 and len(answerer.calls) == 16


def test_model_roles_support_one_two_and_three_assignments(monkeypatch) -> None:
    task_model = FakeModel("mock/task", [])
    resolved = {name: FakeModel(name, []) for name in ("one", "two", "three")}
    monkeypatch.setattr(qag, "get_model", lambda value: resolved[value])
    models = qag.resolve_model_roles(task_model, None, None, None)
    assert models[:3] == (task_model, task_model, task_model)
    models = qag.resolve_model_roles(task_model, "one", "two", "two")
    assert models[:3] == (resolved["one"], resolved["two"], resolved["two"])
    models = qag.resolve_model_roles(task_model, "one", "two", "three")
    assert models[:3] == (resolved["one"], resolved["two"], resolved["three"])
    assert models[3]["summarizer"]["settings"]["response_schema"] == summary.RESPONSE_SCHEMA["name"]
