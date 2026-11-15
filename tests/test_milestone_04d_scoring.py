import asyncio
from copy import deepcopy
import json
from types import SimpleNamespace

from inspect_ai.model import ModelName, ModelOutput
from inspect_ai.scorer import Target

from inspect_finance_evals.evals import milestone_04a1_structured_transcript_summaries as a1
from inspect_finance_evals.evals import milestone_04c5_end_to_end_qag as c5
from inspect_finance_evals.evals import milestone_04d_model_generated_summary_qag as qag


def _summary_record(eligible=True):
    values = {name: 1.0 for name in a1.COMPONENT_NAMES}
    return {
        "complete_prompt": "summary prompt", "raw_response": "{}", "parsed_summary": {},
        "provider_reported_model": "mock/summarizer", "runtime_error": None,
        "elapsed_seconds": 1.0, "component_values": values, "diagnostics": {},
        "eligibility": {"eligible": eligible, "gate_components": ["json_valid", "schema_valid"], "reasons": [] if eligible else ["schema_invalid"]},
    }


def _path(kind):
    question = {"proposition": "Apple reported results.", "category": "quarterly_performance"}
    if kind == "coverage":
        question.update({"materiality": "critical", "source_evidence": [1]})
    trial = {"predicted_answer": "yes", "evaluable": True, "runtime_error": None, "elapsed_seconds": 1.0}
    return {
        "path": kind, "generation": {"runtime_error": None, "elapsed_seconds": 1.0},
        "inventory": {"generated_count": 1, "usable_count": 1, "exclusions": []},
        "propositions": [{"question": question, "trials": {"source": dict(trial), "summary": dict(trial)}}],
        "elapsed_seconds": 3.0,
    }


def _sized_path(kind, count):
    path = _path(kind)
    path["inventory"]["generated_count"] = count
    path["inventory"]["usable_count"] = count
    path["propositions"] = path["propositions"] * count
    return path


def test_eligible_qag_aggregation_is_4c5_parity() -> None:
    paths = {kind: _path(kind) for kind in c5.PATH_KINDS}
    execution = {"summary_generation": _summary_record(), "paths": paths, "elapsed_seconds": 7.0}
    aggregate = qag.aggregate_model_generated_summary(execution)
    baseline = c5.aggregate_end_to_end({"paths": paths, "elapsed_seconds": 7.0})
    assert aggregate["paths"] == baseline["paths"]
    assert aggregate["operational"]["attempted_calls"] == baseline["operational"]["attempted_calls"] + 1


def test_eligible_call_bounds_and_ineligible_skips_are_exact() -> None:
    for coverage_count, alignment_count, expected_calls in ((16, 4, 43), (24, 12, 75)):
        execution = {
            "summary_generation": _summary_record(),
            "paths": {
                "coverage": _sized_path("coverage", coverage_count),
                "alignment": _sized_path("alignment", alignment_count),
            },
            "elapsed_seconds": 1.0,
        }
        operational = qag.aggregate_model_generated_summary(execution)["operational"]
        assert operational["attempted_calls"] == expected_calls
        assert operational["completed_calls"] == expected_calls
        assert operational["skipped_calls"] == 0
    ineligible = {
        "summary_generation": _summary_record(False),
        "paths": qag._not_executed_paths("summary_ineligible"),
        "elapsed_seconds": 1.0,
    }
    operational = qag.aggregate_model_generated_summary(ineligible)["operational"]
    assert operational == {
        "elapsed_seconds": 1.0,
        "summary_elapsed_seconds": 1.0,
        "attempted_calls": 1,
        "completed_calls": 1,
        "runtime_failure_count": 0,
        "skipped_qag_paths": 2,
        "skipped_calls": 2,
    }


def test_reporting_adds_summarizer_without_losing_4c5_dimensions() -> None:
    record = {
        "ticker": "AAPL", "models": {
            "summarizer": {"resolved": "mock/summarizer"},
            "generator": {"resolved": "mock/generator"},
            "answerer": {"resolved": "mock/answerer"},
        },
        "execution": {"summary_generation": _summary_record(), "paths": {kind: _path(kind) for kind in c5.PATH_KINDS}},
    }
    report = qag.aggregate_model_generated_summary_reporting([record])
    assert report["summarizer_model"]["mock/summarizer"]["record_count"] == 1
    assert report["generator_model"]["mock/generator"]
    assert report["answerer_model"]["mock/answerer"]


def test_scorer_keeps_summary_components_and_unavailable_qag_separate() -> None:
    sample = qag.load_model_generated_summary_samples()[0]
    execution = {
        "summary_generation": _summary_record(False),
        "paths": qag._not_executed_paths("summary_ineligible"),
        "elapsed_seconds": 1.0,
    }
    roles = {role: {"requested": None, "resolved": f"mock/{role}", "settings": {}} for role in ("summarizer", "generator", "answerer")}
    state = SimpleNamespace(
        metadata={**deepcopy(sample.metadata), "model_roles": roles, "pipeline_execution": execution},
        model=ModelName("mock/task"), output=ModelOutput(model="mock/task", completion=json.dumps(execution)),
    )
    score = asyncio.run(qag.model_generated_summary_qag_scorer()(state, Target("")))
    assert score.value["summary_eligible"] == 0
    assert score.value["coverage_evaluable"] == 0 and score.value["alignment_evaluable"] == 0
    assert score.metadata["aggregate"]["paths"]["coverage"]["coverage"]["value"] is None
    assert score.metadata["execution"]["summary_generation"]["complete_prompt"] == "summary prompt"
    assert not any("elapsed" in key for key in score.value)
