import asyncio
from copy import deepcopy
import json
from types import SimpleNamespace

from inspect_ai.model import ModelName, ModelOutput
from inspect_ai.scorer import Target

from inspect_finance_evals.evals import milestone_04c5_end_to_end_qag as qag


def _path(kind):
    question = {"proposition": "Apple reported revenue.", "category": "quarterly_performance"}
    if kind == "coverage":
        question.update({"materiality": "critical", "source_evidence": [1]})
    trial = {
        "predicted_answer": "yes", "evaluable": True, "runtime_error": None,
        "elapsed_seconds": 1.0, "complete_prompt": "retained prompt",
        "raw_response": '{"answer":"yes"}',
    }
    return {
        "path": kind,
        "generation": {
            "complete_prompt": f"{kind} generation prompt", "raw_response": "{}",
            "parsed_response": {}, "provider_reported_model": "mock/generator",
            "runtime_error": None, "elapsed_seconds": 1.0,
        },
        "inventory": {
            "generated_count": 1, "usable_count": 1, "exclusions": [], "diagnostics": {},
        },
        "propositions": [{"question": question, "trials": {"source": dict(trial), "summary": dict(trial)}}],
        "elapsed_seconds": 3.0,
    }


def test_task_is_discoverable_and_has_three_samples() -> None:
    eval_task = qag.end_to_end_qag()
    assert len(eval_task.dataset) == 3
    assert eval_task.solver.__registry_info__.name.endswith("/run_end_to_end_qag")
    assert eval_task.scorer[0].__registry_info__.name.endswith("/end_to_end_qag_scorer")
    assert eval_task.config.temperature == 0


def test_scorer_retains_audit_and_keeps_timing_out_of_quality_values() -> None:
    sample = qag.load_end_to_end_samples()[0]
    execution = {
        "paths": {"coverage": _path("coverage"), "alignment": _path("alignment")},
        "elapsed_seconds": 6.0,
    }
    state = SimpleNamespace(
        metadata={
            **deepcopy(sample.metadata),
            "model_roles": {
                "generator": {"requested": None, "resolved": "mock/generator", "settings": {}},
                "answerer": {"requested": None, "resolved": "mock/answerer", "settings": {}},
            },
            "pipeline_execution": execution,
        },
        model=ModelName("mock/task"),
        output=ModelOutput(model="mock/task", completion=json.dumps(execution)),
    )
    score = asyncio.run(qag.end_to_end_qag_scorer()(state, Target("")))
    assert score.value == {
        "coverage": 1.0, "coverage_evaluable": 1.0,
        "alignment": 1.0, "alignment_evaluable": 1.0,
    }
    assert score.metadata["context_identities"] == sample.metadata["context_identities"]
    assert score.metadata["execution"] is execution
    assert score.metadata["aggregate"]["operational"]["attempted_calls"] == 6
    assert not any("elapsed" in key for key in score.value)
    assert score.metadata["execution"]["paths"]["coverage"]["propositions"][0]["trials"]["source"]["complete_prompt"]
