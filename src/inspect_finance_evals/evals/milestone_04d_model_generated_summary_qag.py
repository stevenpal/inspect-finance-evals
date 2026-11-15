"""Model-generated structured summaries with end-to-end QAG for milestone 4D."""

from __future__ import annotations

from copy import deepcopy
import json
from time import monotonic
from typing import Any, Callable, Mapping

from inspect_ai import Task, task
from inspect_ai.dataset import Sample
from inspect_ai.model import GenerateConfig, ModelOutput, get_model
from inspect_ai.scorer import Score, Target, scorer
from inspect_ai.solver import Generate, TaskState, solver

from inspect_finance_evals.evals import milestone_04a1_structured_transcript_summaries as summary_eval
from inspect_finance_evals.evals import milestone_04c5_end_to_end_qag as qag


BENCHMARK_ID = "milestone-04d-model-generated-summary-qag"
SUMMARY_SETTINGS = {
    "temperature": 0,
    "response_schema": summary_eval.RESPONSE_SCHEMA["name"],
}


def load_model_generated_summary_samples() -> list[Sample]:
    """Build one source-locked sample for each ticker used by 4C.5."""
    samples: list[Sample] = []
    for fixed_sample in qag.load_end_to_end_samples():
        metadata = fixed_sample.metadata
        source = metadata["contexts"]["source"]
        samples.append(
            Sample(
                id=f"{metadata['ticker'].lower()}-model-generated-summary-qag",
                input=source,
                target="",
                metadata={
                    "benchmark_id": BENCHMARK_ID,
                    "benchmark_version": metadata["benchmark_version"],
                    "ticker": metadata["ticker"],
                    "fiscal_period": metadata["fiscal_period"],
                    "contexts": {"source": source},
                    "source_identity": deepcopy(metadata["context_identities"]["source"]),
                },
            )
        )
    return samples


def validate_source_identity(metadata: Mapping[str, Any]) -> None:
    """Fail closed when the frozen source identity has drifted."""
    fixed = {
        sample.metadata["ticker"]: sample.metadata
        for sample in qag.load_end_to_end_samples()
    }[metadata["ticker"]]
    if metadata["source_identity"] != fixed["context_identities"]["source"]:
        raise ValueError(f"{metadata['ticker']}: source context identity changed")
    if metadata["contexts"]["source"] != fixed["contexts"]["source"]:
        raise ValueError(f"{metadata['ticker']}: source context content changed")


def build_summary_prompt(source: str) -> str:
    """Reuse the exact prompt/input boundary from the 4A.1 task."""
    return f"{summary_eval.PROMPT}\n{source}"


def diagnose_candidate_summary(
    raw_response: str,
    ticker: str,
    source: str,
    *,
    runtime_error: str | None = None,
) -> dict[str, Any]:
    """Diagnose a candidate and apply only the JSON/schema QAG gate."""
    result = summary_eval.evaluate_diagnostics(
        raw_response,
        ticker,
        summary_eval.parse_transcript_paragraphs(source),
    )
    reasons: list[str] = []
    if runtime_error:
        reasons.append("summary_runtime_error")
    if not result.values["json_valid"]:
        reasons.append("json_invalid")
    if not result.values["schema_valid"]:
        reasons.append("schema_invalid")
    return {
        "parsed_summary": result.parsed_summary,
        "component_values": result.values,
        "diagnostics": result.details,
        "eligibility": {
            "eligible": not reasons,
            "gate_components": ["json_valid", "schema_valid"],
            "reasons": reasons,
        },
    }


def resolve_model_roles(
    task_model: Any,
    summarizer_model: str | Any | None,
    generator_model: str | Any | None,
    answerer_model: str | Any | None,
) -> tuple[Any, Any, Any, dict[str, Any]]:
    """Resolve three independent roles, each defaulting to the task model."""
    configured = {
        "summarizer": (summarizer_model, SUMMARY_SETTINGS),
        "generator": (generator_model, qag.GENERATION_SETTINGS),
        "answerer": (answerer_model, qag.ANSWER_SETTINGS),
    }
    resolved: dict[str, Any] = {}
    records: dict[str, Any] = {}
    for role, (requested, settings) in configured.items():
        model = get_model(requested) if requested is not None else task_model
        resolved[role] = model
        records[role] = {
            "requested": str(requested) if requested is not None else None,
            "resolved": str(model),
            "settings": settings,
        }
    return resolved["summarizer"], resolved["generator"], resolved["answerer"], records


def _not_executed_paths(reason: str) -> dict[str, dict[str, Any]]:
    return {
        path: {"path": path, "status": "not_executed", "reason": reason}
        for path in qag.PATH_KINDS
    }


async def execute_model_generated_summary_pipeline(
    metadata: Mapping[str, Any],
    *,
    summarizer_model: Any,
    generator_model: Any,
    answerer_model: Any,
    clock: Callable[[], float] = monotonic,
) -> dict[str, Any]:
    """Generate one summary and run QAG only when its structure is usable."""
    started = clock()
    source = metadata["contexts"]["source"]
    prompt = build_summary_prompt(source)
    generation = await qag._timed_generate(
        summarizer_model,
        prompt,
        summary_eval.RESPONSE_SCHEMA,
        clock=clock,
    )
    diagnosis = diagnose_candidate_summary(
        generation["raw_response"],
        metadata["ticker"],
        source,
        runtime_error=generation["runtime_error"],
    )
    summary_record = {**generation, **diagnosis}
    if not diagnosis["eligibility"]["eligible"]:
        return {
            "summary_generation": summary_record,
            "paths": _not_executed_paths("summary_ineligible"),
            "elapsed_seconds": clock() - started,
        }

    qag_metadata = deepcopy(dict(metadata))
    qag_metadata["contexts"] = {
        "source": source,
        "summary": generation["raw_response"],
    }
    qag_metadata["visible_summary"] = qag.summary_qag.visible_summary(
        diagnosis["parsed_summary"]
    )
    qag_execution = await qag.execute_end_to_end_pipeline(
        qag_metadata,
        generator_model=generator_model,
        answerer_model=answerer_model,
        clock=clock,
    )
    return {
        "summary_generation": summary_record,
        "paths": qag_execution["paths"],
        "elapsed_seconds": clock() - started,
    }


def _unavailable_path(path: str) -> dict[str, Any]:
    headline = "coverage" if path == "coverage" else "alignment"
    return {
        headline: {"numerator": 0, "denominator": 0, "value": None},
        "status": "not_executed",
        "reason": "summary_ineligible",
    }


def aggregate_model_generated_summary(execution: Mapping[str, Any]) -> dict[str, Any]:
    """Combine summary telemetry with unchanged 4C.5 QAG aggregation."""
    summary = execution["summary_generation"]
    eligible = summary["eligibility"]["eligible"]
    if eligible:
        qag_aggregate = qag.aggregate_end_to_end(
            {"paths": execution["paths"], "elapsed_seconds": execution["elapsed_seconds"]}
        )
        paths = qag_aggregate["paths"]
        qag_operational = qag_aggregate["operational"]
    else:
        paths = {path: _unavailable_path(path) for path in qag.PATH_KINDS}
        qag_operational = {
            "attempted_calls": 0,
            "completed_calls": 0,
            "runtime_failure_count": 0,
        }
    summary_failed = int(bool(summary["runtime_error"]))
    return {
        "summary": {
            "eligible": eligible,
            "component_values": summary["component_values"],
            "eligibility": summary["eligibility"],
        },
        "paths": paths,
        "operational": {
            "elapsed_seconds": execution["elapsed_seconds"],
            "summary_elapsed_seconds": summary["elapsed_seconds"],
            "attempted_calls": 1 + qag_operational["attempted_calls"],
            "completed_calls": 1 - summary_failed + qag_operational["completed_calls"],
            "runtime_failure_count": summary_failed
            + qag_operational["runtime_failure_count"],
            "skipped_qag_paths": 0 if eligible else len(qag.PATH_KINDS),
            "skipped_calls": 0 if eligible else len(qag.PATH_KINDS),
        },
    }


def aggregate_model_generated_summary_reporting(
    records: list[Mapping[str, Any]],
) -> dict[str, Any]:
    """Extend 4C.5 reporting dimensions with the summarizer role."""
    eligible = [record for record in records if record["execution"]["summary_generation"]["eligibility"]["eligible"]]
    dimensions = qag.aggregate_end_to_end_reporting(eligible) if eligible else {
        name: {} for name in (
            "ticker", "generator_model", "answerer_model", "path", "category",
            "materiality", "answer_outcome",
        )
    }
    summarizers: dict[str, int] = {}
    for record in records:
        model = record["models"]["summarizer"]["resolved"]
        summarizers[model] = summarizers.get(model, 0) + 1
    dimensions["summarizer_model"] = {
        model: {"record_count": count} for model, count in sorted(summarizers.items())
    }
    return dimensions


@solver
def run_model_generated_summary_qag(
    summarizer_model: str | None = None,
    generator_model: str | None = None,
    answerer_model: str | None = None,
) -> Any:
    async def solve(state: TaskState, generate: Generate) -> TaskState:
        del generate
        validate_source_identity(state.metadata)
        summarizer, generator, answerer, roles = resolve_model_roles(
            get_model(), summarizer_model, generator_model, answerer_model
        )
        state.metadata["model_roles"] = roles
        execution = await execute_model_generated_summary_pipeline(
            state.metadata,
            summarizer_model=summarizer,
            generator_model=generator,
            answerer_model=answerer,
        )
        state.metadata["pipeline_execution"] = execution
        state.output = ModelOutput(
            model=str(state.model),
            completion=json.dumps(execution, separators=(",", ":")),
        )
        return state

    return solve


@scorer(metrics={})
def model_generated_summary_qag_scorer() -> Any:
    async def score(state: TaskState, target: Target) -> Score:
        del target
        validate_source_identity(state.metadata)
        execution = state.metadata.get("pipeline_execution")
        if execution is None:
            execution = json.loads(state.output.completion)
        aggregate = aggregate_model_generated_summary(execution)
        coverage = aggregate["paths"]["coverage"]["coverage"]
        alignment = aggregate["paths"]["alignment"]["alignment"]
        values = {
            **aggregate["summary"]["component_values"],
            "summary_eligible": float(aggregate["summary"]["eligible"]),
            "coverage": coverage["value"] if coverage["value"] is not None else 0.0,
            "coverage_evaluable": float(coverage["value"] is not None),
            "alignment": alignment["value"] if alignment["value"] is not None else 0.0,
            "alignment_evaluable": float(alignment["value"] is not None),
        }
        return Score(
            value=values,
            answer=state.output.completion,
            metadata={
                "benchmark": {
                    "id": state.metadata["benchmark_id"],
                    "version": state.metadata["benchmark_version"],
                },
                "ticker": state.metadata["ticker"],
                "fiscal_period": state.metadata["fiscal_period"],
                "source_identity": state.metadata["source_identity"],
                "models": state.metadata["model_roles"],
                "response_schemas": {
                    "summary": summary_eval.RESPONSE_SCHEMA,
                    "source_generation": qag.source_qag.QUESTION_GENERATION_RESPONSE_SCHEMA,
                    "summary_generation": qag.summary_qag.QUESTION_GENERATION_RESPONSE_SCHEMA,
                    "answer": qag.ANSWER_RESPONSE_SCHEMA,
                },
                "execution": execution,
                "aggregate": aggregate,
                "component_values": values,
            },
        )

    return score


@task
def model_generated_summary_qag(
    summarizer_model: str | None = None,
    generator_model: str | None = None,
    answerer_model: str | None = None,
) -> Task:
    """Generate structured summaries and evaluate eligible output with QAG."""
    return Task(
        dataset=load_model_generated_summary_samples(),
        solver=run_model_generated_summary_qag(
            summarizer_model, generator_model, answerer_model
        ),
        scorer=model_generated_summary_qag_scorer(),
        config=GenerateConfig(temperature=0),
    )
