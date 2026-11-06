"""Regression tests for shared milestone 4C answering mechanics."""

import asyncio
from types import SimpleNamespace

from inspect_ai.model import ModelName, ModelOutput

from inspect_finance_evals.evals import milestone_04c1_fixed_question_coverage as coverage
from inspect_finance_evals.evals import milestone_04c_qag_answering as qag_answering


def test_coverage_module_preserves_public_contract_through_shared_primitives() -> None:
    assert coverage.ANSWER_ENUM is qag_answering.ANSWER_ENUM
    assert coverage.ANSWER_RESPONSE_JSON_SCHEMA is qag_answering.ANSWER_RESPONSE_JSON_SCHEMA
    assert coverage.build_answer_prompt is qag_answering.build_answer_prompt
    assert coverage.parse_answer_response is qag_answering.parse_answer_response
    assert coverage.diagnose_answer_response is qag_answering.diagnose_answer_response
    assert coverage.evaluate_context_answer is qag_answering.evaluate_context_answer


def test_shared_paired_runner_retains_one_failure_and_continues_other_trial() -> None:
    prompts = []

    class OneFailureModel:
        async def generate(self, prompt, config):
            prompts.append((prompt, config))
            if len(prompts) == 1:
                raise TimeoutError("source timed out")
            return ModelOutput(model="mockllm/test-model", completion='{"answer":"yes"}')

    state = SimpleNamespace(
        metadata={
            "question": {"proposition": "Revenue was $10 billion."},
            "contexts": {"source": "SOURCE-CONTEXT", "summary": "SUMMARY-CONTEXT"},
        },
        model=ModelName("mockllm/test-model"),
        output=ModelOutput(),
    )
    solved = asyncio.run(
        qag_answering.run_paired_context_trials(
            state,
            model=OneFailureModel(),
            response_schema=coverage.ANSWER_RESPONSE_SCHEMA,
            temperature=0,
        )
    )

    trials = qag_answering.read_trial_execution(solved)
    assert len(prompts) == 2
    assert trials["source"]["runtime_error"] == "TimeoutError: source timed out"
    assert trials["source"]["raw_response"] == ""
    assert trials["summary"]["runtime_error"] is None
    assert trials["summary"]["raw_response"] == '{"answer":"yes"}'
    assert "SOURCE-CONTEXT" in trials["source"]["prompt"]
    assert "SUMMARY-CONTEXT" in trials["summary"]["prompt"]
