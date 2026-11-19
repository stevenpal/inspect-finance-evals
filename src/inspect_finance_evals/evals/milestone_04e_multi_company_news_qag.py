"""Multi-company frozen-news structured-summary QAG evaluation for milestone 4E."""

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

from inspect_finance_evals.news_fixtures import load_frozen_news_articles
from inspect_finance_evals.evals import milestone_04e_news_qag as news_qag
from inspect_finance_evals.evals import milestone_04e_news_summary as news_summary


BENCHMARK_ID = "milestone-04e-multi-company-news-qag"
SUMMARY_SETTINGS = {
    "temperature": 0,
    "response_schema": news_summary.RESPONSE_SCHEMA["name"],
}
GENERATION_SETTINGS = {"temperature": 0}
ANSWER_SETTINGS = {
    "temperature": 0,
    "response_schema": news_qag.ANSWER_RESPONSE_SCHEMA["name"],
}


def load_news_qag_samples() -> list[Sample]:
    """Build exactly one locally validated sample per frozen article."""
    samples: list[Sample] = []
    for article in load_frozen_news_articles():
        identity = deepcopy(article["metadata"])
        ticker = article["ticker"]
        samples.append(
            Sample(
                id=f"{ticker.lower()}-multi-company-news-qag",
                input=article["source"],
                target="",
                metadata={
                    "benchmark_id": BENCHMARK_ID,
                    "benchmark_version": identity["dataset_version"],
                    "ticker": ticker,
                    "article_identity": identity,
                    "article_type": identity["article_type"],
                    "contexts": {"source": article["source"]},
                    "evidence_units": deepcopy(article["evidence_units"]),
                },
            )
        )
    return samples


def validate_sample_identity(metadata: Mapping[str, Any]) -> None:
    """Reload frozen local data and fail closed on source or identity drift."""
    frozen = {item["ticker"]: item for item in load_frozen_news_articles()}
    ticker = metadata["ticker"]
    if ticker not in frozen:
        raise ValueError(f"{ticker}: frozen article is missing")
    article = frozen[ticker]
    if metadata["article_identity"] != article["metadata"]:
        raise ValueError(f"{ticker}: article identity changed")
    if metadata["contexts"]["source"] != article["source"]:
        raise ValueError(f"{ticker}: article source changed")
    if dict(metadata["evidence_units"]) != article["evidence_units"]:
        raise ValueError(f"{ticker}: evidence units changed")


def resolve_model_roles(
    task_model: Any,
    summarizer_model: str | Any | None,
    generator_model: str | Any | None,
    answerer_model: str | Any | None,
) -> tuple[Any, Any, Any, dict[str, Any]]:
    configured = {
        "summarizer": (summarizer_model, SUMMARY_SETTINGS),
        "generator": (generator_model, GENERATION_SETTINGS),
        "answerer": (answerer_model, ANSWER_SETTINGS),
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
        for path in news_qag.generic_qag.PATH_KINDS
    }


async def execute_news_pipeline(
    metadata: Mapping[str, Any],
    *,
    summarizer_model: Any,
    generator_model: Any,
    answerer_model: Any,
    clock: Callable[[], float] = monotonic,
) -> dict[str, Any]:
    """Generate one summary, gate it, then independently execute both QAG paths."""
    started = clock()
    source = metadata["contexts"]["source"]
    prompt = news_summary.build_summary_prompt(metadata["ticker"], source)
    generation = await news_qag.timed_generate(
        summarizer_model, prompt, news_summary.RESPONSE_SCHEMA, clock=clock
    )
    diagnosis = news_summary.diagnose_candidate_summary(
        generation["raw_response"],
        metadata["evidence_units"],
        runtime_error=generation["runtime_error"],
    )
    summary_record = {**generation, **diagnosis}
    if not diagnosis["eligibility"]["eligible"]:
        return {
            "summary_generation": summary_record,
            "paths": _not_executed_paths("summary_ineligible"),
            "elapsed_seconds": clock() - started,
        }

    parsed = diagnosis["parsed_summary"]
    # The exact raw response is the answer context; only citations are removed from
    # the deterministic alignment-generation view.
    qag_metadata = deepcopy(dict(metadata))
    qag_metadata["contexts"] = {"source": source, "summary": generation["raw_response"]}
    qag_metadata["visible_summary"] = news_qag.visible_summary(parsed)
    qag_execution = await news_qag.execute_news_qag_pipeline(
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


def aggregate_news_pipeline(execution: Mapping[str, Any]) -> dict[str, Any]:
    """Preserve QAG ratios, outcomes, contamination, diagnostics, and operations."""
    summary = execution["summary_generation"]
    eligible = summary["eligibility"]["eligible"]
    if eligible:
        qag_aggregate = news_qag.aggregate_end_to_end(
            {"paths": execution["paths"], "elapsed_seconds": execution["elapsed_seconds"]}
        )
        paths = qag_aggregate["paths"]
        qag_operations = qag_aggregate["operational"]
    else:
        paths = {
            path: _unavailable_path(path)
            for path in news_qag.generic_qag.PATH_KINDS
        }
        qag_operations = {
            "attempted_calls": 0,
            "completed_calls": 0,
            "runtime_failure_count": 0,
        }

    # Contamination is kept as named paired outcomes, not folded into either score.
    contamination = {
        "coverage_contradiction": paths["coverage"].get("outcomes", {}).get(
            "contradicted", {"numerator": 0, "denominator": 0, "value": None}
        ),
        "alignment_contradiction": paths["alignment"].get("outcomes", {}).get(
            "contradicted", {"numerator": 0, "denominator": 0, "value": None}
        ),
        "alignment_unsupported": paths["alignment"].get("outcomes", {}).get(
            "unsupported", {"numerator": 0, "denominator": 0, "value": None}
        ),
    }
    summary_failed = int(bool(summary["runtime_error"]))
    return {
        "summary": {
            "eligible": eligible,
            "component_values": summary["component_values"],
            "eligibility": summary["eligibility"],
        },
        "paths": paths,
        "contamination": contamination,
        "operational": {
            "elapsed_seconds": execution["elapsed_seconds"],
            "summary_elapsed_seconds": summary["elapsed_seconds"],
            "attempted_calls": 1 + qag_operations["attempted_calls"],
            "completed_calls": 1 - summary_failed + qag_operations["completed_calls"],
            "runtime_failure_count": summary_failed + qag_operations["runtime_failure_count"],
            "skipped_qag_paths": 0 if eligible else 2,
        },
    }


def aggregate_news_reporting(records: list[Mapping[str, Any]]) -> dict[str, Any]:
    """Expose all required investigation strata without discarding partial runs."""
    dimensions: dict[str, dict[str, int]] = {
        name: {} for name in (
            "ticker", "article_identity", "article_type", "path", "category",
            "answer_outcome", "summarizer_model", "generator_model", "answerer_model",
        )
    }

    def add(name: str, value: str) -> None:
        dimensions[name][value] = dimensions[name].get(value, 0) + 1

    for record in records:
        add("ticker", record["ticker"])
        add("article_identity", record["article_identity"]["uuid"])
        add("article_type", record["article_type"])
        for role in ("summarizer", "generator", "answerer"):
            add(f"{role}_model", record["models"][role]["resolved"])
        for path, path_record in record["execution"]["paths"].items():
            add("path", path)
            for proposition in path_record.get("propositions", []):
                add("category", proposition["question"]["category"])
                for trial in proposition["trials"].values():
                    add("answer_outcome", trial["predicted_answer"] or "non_evaluable")
    return {
        name: {value: {"record_count": count} for value, count in sorted(values.items())}
        for name, values in dimensions.items()
    }


@solver
def run_multi_company_news_qag(
    summarizer_model: str | None = None,
    generator_model: str | None = None,
    answerer_model: str | None = None,
) -> Any:
    async def solve(state: TaskState, generate: Generate) -> TaskState:
        del generate
        validate_sample_identity(state.metadata)
        summarizer, generator, answerer, roles = resolve_model_roles(
            get_model(), summarizer_model, generator_model, answerer_model
        )
        state.metadata["model_roles"] = roles
        execution = await execute_news_pipeline(
            state.metadata,
            summarizer_model=summarizer,
            generator_model=generator,
            answerer_model=answerer,
        )
        state.metadata["pipeline_execution"] = execution
        state.output = ModelOutput(
            model=str(state.model), completion=json.dumps(execution, separators=(",", ":"))
        )
        return state

    return solve


@scorer(metrics={})
def multi_company_news_qag_scorer() -> Any:
    async def score(state: TaskState, target: Target) -> Score:
        del target
        validate_sample_identity(state.metadata)
        execution = state.metadata.get("pipeline_execution")
        if execution is None:
            execution = json.loads(state.output.completion)
        aggregate = aggregate_news_pipeline(execution)
        coverage = aggregate["paths"]["coverage"]["coverage"]
        alignment = aggregate["paths"]["alignment"]["alignment"]
        values = {
            **{name: float(value) for name, value in aggregate["summary"]["component_values"].items()},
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
                "article_identity": state.metadata["article_identity"],
                "article_type": state.metadata["article_type"],
                "models": state.metadata["model_roles"],
                "response_schemas": {
                    "summary": news_summary.RESPONSE_SCHEMA,
                    "source_generation": news_qag.SOURCE_RESPONSE_SCHEMA,
                    "summary_generation": news_qag.SUMMARY_RESPONSE_SCHEMA,
                    "answer": news_qag.ANSWER_RESPONSE_SCHEMA,
                },
                "execution": execution,
                "aggregate": aggregate,
                "component_values": values,
            },
        )

    return score


@task
def multi_company_news_qag(
    summarizer_model: str | None = None,
    generator_model: str | None = None,
    answerer_model: str | None = None,
) -> Task:
    """Run sequential-safe structured-summary QAG over three frozen news articles."""
    return Task(
        dataset=load_news_qag_samples(),
        solver=run_multi_company_news_qag(summarizer_model, generator_model, answerer_model),
        scorer=multi_company_news_qag_scorer(),
        config=GenerateConfig(temperature=0),
    )
