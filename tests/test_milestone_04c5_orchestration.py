import asyncio
from copy import deepcopy
import json

from inspect_ai.model import ModelOutput

from inspect_finance_evals.evals import milestone_04c5_end_to_end_qag as qag


class FakeGenerator:
    def __init__(self, coverage_response: str, alignment_response: str):
        self.responses = [coverage_response, alignment_response]
        self.calls = []

    async def generate(self, prompt, config):
        self.calls.append((prompt, config))
        response = self.responses[len(self.calls) - 1]
        if isinstance(response, Exception):
            raise response
        return ModelOutput(model="mockllm/generator", completion=response)


class FakeAnswerer:
    def __init__(self, responses):
        self.responses = list(responses)
        self.calls = []

    async def generate(self, prompt, config):
        self.calls.append((prompt, config))
        response = self.responses[len(self.calls) - 1]
        if isinstance(response, Exception):
            raise response
        return ModelOutput(model="mockllm/answerer", completion=response)


def _responses(sample):
    paragraph = next(iter(qag.parse_transcript_paragraphs(sample.metadata["contexts"]["source"])))
    coverage = json.dumps(
        {
            "questions": [
                {
                    "proposition": "Apple reported quarterly revenue.",
                    "category": "quarterly_performance",
                    "materiality": "critical",
                    "source_evidence": [paragraph],
                }
            ]
        }
    )
    alignment = json.dumps(
        {
            "questions": [
                {
                    "proposition": "Apple reported quarterly revenue.",
                    "category": "quarterly_performance",
                }
            ]
        }
    )
    return coverage, alignment


def test_both_paths_use_fresh_context_isolated_answer_calls() -> None:
    sample = qag.load_end_to_end_samples()[0]
    coverage, alignment = _responses(sample)
    generator = FakeGenerator(coverage, alignment)
    answerer = FakeAnswerer(['{"answer":"yes"}'] * 4)
    execution = asyncio.run(
        qag.execute_end_to_end_pipeline(
            deepcopy(sample.metadata), generator_model=generator, answerer_model=answerer
        )
    )
    assert len(generator.calls) == 2
    assert sample.metadata["contexts"]["source"] in generator.calls[0][0]
    assert sample.metadata["contexts"]["summary"] not in generator.calls[0][0]
    assert json.dumps(sample.metadata["visible_summary"], indent=2) in generator.calls[1][0]
    assert len(answerer.calls) == 4
    for index in (0, 2):
        assert sample.metadata["contexts"]["source"] in answerer.calls[index][0]
        assert sample.metadata["contexts"]["summary"] not in answerer.calls[index][0]
    for index in (1, 3):
        assert sample.metadata["contexts"]["summary"] in answerer.calls[index][0]
    assert all(len(path["propositions"]) == 1 for path in execution["paths"].values())


def test_generation_failure_isolated_and_answer_failure_retained() -> None:
    sample = qag.load_end_to_end_samples()[0]
    _, alignment = _responses(sample)
    generator = FakeGenerator(TimeoutError("coverage timeout"), alignment)
    answerer = FakeAnswerer([TimeoutError("source timeout"), '{"answer":"yes"}'])
    execution = asyncio.run(
        qag.execute_end_to_end_pipeline(
            deepcopy(sample.metadata), generator_model=generator, answerer_model=answerer
        )
    )
    coverage_path = execution["paths"]["coverage"]
    alignment_path = execution["paths"]["alignment"]
    assert coverage_path["generation"]["runtime_error"] == "TimeoutError: coverage timeout"
    assert not coverage_path["propositions"]
    assert len(alignment_path["propositions"]) == 1
    trials = alignment_path["propositions"][0]["trials"]
    assert trials["source"]["runtime_error"] == "TimeoutError: source timeout"
    assert trials["summary"]["predicted_answer"] == "yes"


def test_timing_and_call_counts_are_separate_from_quality() -> None:
    sample = qag.load_end_to_end_samples()[0]
    coverage, alignment = _responses(sample)
    ticks = iter(range(100))
    execution = asyncio.run(
        qag.execute_end_to_end_pipeline(
            deepcopy(sample.metadata),
            generator_model=FakeGenerator(coverage, alignment),
            answerer_model=FakeAnswerer(['{"answer":"yes"}'] * 4),
            clock=lambda: float(next(ticks)),
        )
    )
    aggregate = qag.aggregate_end_to_end(execution)
    assert aggregate["operational"]["attempted_calls"] == 6
    assert aggregate["operational"]["completed_calls"] == 6
    assert aggregate["operational"]["elapsed_seconds"] > 0
    assert set(aggregate["paths"]["coverage"]) >= {"coverage", "operational"}
    assert "elapsed_seconds" not in aggregate["paths"]["coverage"]["coverage"]
