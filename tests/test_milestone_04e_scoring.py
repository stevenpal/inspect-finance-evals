from __future__ import annotations

import asyncio
from copy import deepcopy
import json
from types import SimpleNamespace

from inspect_ai.model import ModelName, ModelOutput
from inspect_ai.scorer import Target

from inspect_finance_evals.evals import milestone_04e_multi_company_news_qag as qag
from inspect_finance_evals.evals import milestone_04e_news_summary as summary


def _trial(answer=None, *, evaluable=True, runtime_error=None):
    return {"predicted_answer": answer, "evaluable": evaluable, "runtime_error": runtime_error, "elapsed_seconds": 1.0}


def _path(path, pairs):
    propositions = []
    for index, (source_answer, summary_answer) in enumerate(pairs):
        question = {"proposition": f"Fact {index}", "category": "material_developments"}
        if path == "coverage":
            question["source_evidence"] = [1]
        propositions.append({"question": question, "trials": {
            "source": _trial(source_answer, evaluable=source_answer is not None),
            "summary": _trial(summary_answer, evaluable=summary_answer is not None),
        }})
    return {
        "path": path,
        "generation": {"runtime_error": None, "elapsed_seconds": 1.0},
        "inventory": {"generated_count": len(pairs), "usable_count": len(pairs), "exclusions": []},
        "propositions": propositions,
        "elapsed_seconds": 5.0,
    }


def _summary_record(eligible=True):
    return {
        "complete_prompt": "summary prompt", "raw_response": "{}", "parsed_summary": {},
        "provider_reported_model": "mock/summary", "runtime_error": None,
        "elapsed_seconds": 1.0,
        "component_values": {name: True for name in summary.COMPONENT_NAMES},
        "diagnostics": {},
        "eligibility": {"eligible": eligible, "gate_components": [], "reasons": [] if eligible else ["schema_invalid"]},
    }


def test_ratios_outcomes_and_contamination_reconcile_with_records() -> None:
    execution = {
        "summary_generation": _summary_record(),
        "paths": {
            "coverage": _path("coverage", [("yes", "yes"), ("yes", "idk"), ("yes", "no"), (None, "yes")]),
            "alignment": _path("alignment", [("yes", "yes"), ("idk", "yes"), ("no", "yes"), ("yes", "no")]),
        },
        "elapsed_seconds": 12.0,
    }
    aggregate = qag.aggregate_news_pipeline(execution)
    coverage = aggregate["paths"]["coverage"]
    alignment = aggregate["paths"]["alignment"]
    assert coverage["coverage"] == {"numerator": 1, "denominator": 3, "value": 1 / 3}
    assert alignment["alignment"] == {"numerator": 1, "denominator": 3, "value": 1 / 3}
    assert coverage["generating_context_yes_rate"] == {"numerator": 3, "denominator": 4, "value": 0.75}
    assert alignment["generating_context_yes_rate"] == {"numerator": 3, "denominator": 4, "value": 0.75}
    assert aggregate["contamination"]["coverage_contradiction"] == coverage["outcomes"]["contradicted"]
    assert aggregate["contamination"]["alignment_unsupported"] == alignment["outcomes"]["unsupported"]
    assert sum(item["numerator"] for item in coverage["outcomes"].values()) == coverage["coverage"]["denominator"]
    assert sum(item["numerator"] for item in alignment["outcomes"].values()) == alignment["alignment"]["denominator"]


def test_zero_denominators_are_unavailable_not_semantic_zero() -> None:
    execution = {
        "summary_generation": _summary_record(),
        "paths": {
            "coverage": _path("coverage", [("no", "yes"), (None, "yes")]),
            "alignment": _path("alignment", [("yes", "no"), ("yes", "idk")]),
        },
        "elapsed_seconds": 1.0,
    }
    aggregate = qag.aggregate_news_pipeline(execution)
    assert aggregate["paths"]["coverage"]["coverage"] == {"numerator": 0, "denominator": 0, "value": None}
    assert aggregate["paths"]["alignment"]["alignment"] == {"numerator": 0, "denominator": 0, "value": None}


def test_ineligible_summary_preserves_unavailable_paths_and_no_qag_calls() -> None:
    execution = {
        "summary_generation": _summary_record(False),
        "paths": qag._not_executed_paths("summary_ineligible"),
        "elapsed_seconds": 1.0,
    }
    aggregate = qag.aggregate_news_pipeline(execution)
    assert aggregate["paths"]["coverage"]["coverage"]["value"] is None
    assert aggregate["paths"]["alignment"]["alignment"]["value"] is None
    assert aggregate["operational"]["attempted_calls"] == 1
    assert aggregate["operational"]["skipped_qag_paths"] == 2


def test_scorer_retains_complete_and_partial_audit_records() -> None:
    sample = qag.load_news_qag_samples()[0]
    execution = {
        "summary_generation": _summary_record(False),
        "paths": qag._not_executed_paths("summary_ineligible"),
        "elapsed_seconds": 1.0,
    }
    roles = {role: {"requested": None, "resolved": f"mock/{role}", "settings": {}} for role in ("summarizer", "generator", "answerer")}
    state = SimpleNamespace(
        metadata={**deepcopy(sample.metadata), "model_roles": roles, "pipeline_execution": execution},
        model=ModelName("mock/task"),
        output=ModelOutput(model="mock/task", completion=json.dumps(execution)),
    )
    score = asyncio.run(qag.multi_company_news_qag_scorer()(state, Target("")))
    assert score.value["summary_eligible"] == 0
    assert score.value["coverage_evaluable"] == score.value["alignment_evaluable"] == 0
    for field in ("article_identity", "article_type", "models", "response_schemas", "execution", "aggregate"):
        assert field in score.metadata
    assert score.metadata["execution"]["summary_generation"]["complete_prompt"] == "summary prompt"


def test_reporting_exposes_all_required_strata() -> None:
    sample = qag.load_news_qag_samples()[0]
    record = {
        "ticker": sample.metadata["ticker"],
        "article_identity": sample.metadata["article_identity"],
        "article_type": sample.metadata["article_type"],
        "models": {role: {"resolved": f"mock/{role}"} for role in ("summarizer", "generator", "answerer")},
        "execution": {"paths": {"coverage": _path("coverage", [("yes", "yes")]), "alignment": _path("alignment", [("yes", "yes")])}},
    }
    report = qag.aggregate_news_reporting([record])
    for dimension in ("ticker", "article_identity", "article_type", "path", "category", "answer_outcome", "summarizer_model", "generator_model", "answerer_model"):
        assert report[dimension]
