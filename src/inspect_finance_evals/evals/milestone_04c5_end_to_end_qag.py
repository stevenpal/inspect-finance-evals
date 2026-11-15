"""Fixed-context end-to-end QAG coverage and alignment for milestone 4C.5."""

from __future__ import annotations

from collections import Counter
import json
from time import monotonic
from typing import Any, Callable, Mapping

from inspect_ai import Task, task
from inspect_ai.dataset import Sample
from inspect_ai.model import GenerateConfig, ModelOutput, get_model
from inspect_ai.scorer import Score, Target, scorer
from inspect_ai.solver import Generate, TaskState, solver

from inspect_finance_evals.evals.milestone_04a1_structured_transcript_summaries import (
    CATEGORY_KEYS,
    parse_transcript_paragraphs,
)
from inspect_finance_evals.evals import milestone_04c2_source_question_generation as source_qag
from inspect_finance_evals.evals import milestone_04c4_summary_question_generation as summary_qag
from inspect_finance_evals.evals.milestone_04c3_summary_question_answering import (
    ANSWER_RESPONSE_SCHEMA,
    BENCHMARK_VERSION,
    load_and_validate_benchmark,
)
from inspect_finance_evals.evals.milestone_04c_qag_answering import (
    TRIAL_KINDS,
    build_answer_prompt,
    diagnose_answer_response,
)


BENCHMARK_ID = "milestone-04c5-end-to-end-qag"
GENERATION_SETTINGS = {"temperature": 0}
ANSWER_SETTINGS = {
    "temperature": 0,
    "response_schema": ANSWER_RESPONSE_SCHEMA["name"],
}
PATH_KINDS = ("coverage", "alignment")


def load_end_to_end_samples() -> list[Sample]:
    """Build one digest-locked end-to-end sample for each ticker."""
    benchmark = load_and_validate_benchmark()
    samples: list[Sample] = []
    for ticker, context in benchmark["contexts"].items():
        manifest_context = benchmark["manifest"]["contexts"][ticker]
        source = context["paths"]["source"].read_text(encoding="utf-8")
        summary = context["paths"]["summary"].read_text(encoding="utf-8")
        complete_summary = json.loads(summary)
        samples.append(
            Sample(
                id=f"{ticker.lower()}-end-to-end-qag",
                input=source,
                target="",
                metadata={
                    "benchmark_id": BENCHMARK_ID,
                    "benchmark_version": BENCHMARK_VERSION,
                    "ticker": ticker,
                    "fiscal_period": manifest_context["fiscal_period"],
                    "contexts": {"source": source, "summary": summary},
                    "visible_summary": summary_qag.visible_summary(complete_summary),
                    "context_identities": {
                        kind: dict(manifest_context[kind]) for kind in TRIAL_KINDS
                    },
                },
            )
        )
    return samples


def validate_sample_context_identities(metadata: Mapping[str, Any]) -> None:
    """Fail closed when either locked context identity has drifted."""
    manifest_context = load_and_validate_benchmark()["manifest"]["contexts"][
        metadata["ticker"]
    ]
    for kind in TRIAL_KINDS:
        if metadata["context_identities"][kind] != manifest_context[kind]:
            raise ValueError(f"{metadata['ticker']}: {kind} context identity changed")


def select_usable_questions(
    path: str,
    raw_response: str,
    *,
    available_paragraph_numbers: set[int] | None = None,
) -> dict[str, Any]:
    """Select exact-contract items without repairing malformed generated content."""
    if path not in PATH_KINDS:
        raise ValueError("path must be coverage or alignment")
    if path == "coverage":
        if available_paragraph_numbers is None:
            raise ValueError("coverage selection requires paragraph numbers")
        diagnostics = source_qag.diagnose_generation_response(
            raw_response, available_paragraph_numbers
        )
        required = {"proposition", "category", "materiality", "source_evidence"}
    else:
        diagnostics = summary_qag.diagnose_generation_response(raw_response)
        required = {"proposition", "category"}

    top_level_usable = bool(diagnostics.values.get("top_level_shape"))
    usable: list[dict[str, Any]] = []
    exclusions: list[dict[str, Any]] = []
    for index, item in enumerate(diagnostics.questions or []):
        reasons: list[str] = []
        if not top_level_usable:
            reasons.append("invalid_top_level_shape")
        if not isinstance(item, dict) or set(item) != required:
            reasons.append("invalid_item_shape")
        else:
            proposition = item.get("proposition")
            if not isinstance(proposition, str) or not proposition.strip():
                reasons.append("invalid_proposition")
            if item.get("category") not in CATEGORY_KEYS:
                reasons.append("invalid_category")
            if path == "coverage":
                if item.get("materiality") not in source_qag.MATERIALITY_STRATA:
                    reasons.append("invalid_materiality")
                evidence = item.get("source_evidence")
                if not (
                    isinstance(evidence, list)
                    and bool(evidence)
                    and all(type(number) is int for number in evidence)
                    and len(evidence) == len(set(evidence))
                    and all(number in available_paragraph_numbers for number in evidence)
                ):
                    reasons.append("invalid_source_evidence")
        if reasons:
            exclusions.append({"index": index, "item": item, "reasons": reasons})
        else:
            usable.append({**item, "generated_index": index})

    return {
        "raw_response": raw_response,
        "parsed_response": diagnostics.parsed_response,
        "diagnostics": {
            "values": diagnostics.values,
            "details": diagnostics.details,
        },
        "generated_count": len(diagnostics.questions or []),
        "usable_questions": usable,
        "usable_count": len(usable),
        "exclusions": exclusions,
    }


async def _timed_generate(
    model: Any,
    prompt: str,
    response_schema: dict[str, Any],
    *,
    clock: Callable[[], float],
) -> dict[str, Any]:
    started = clock()
    try:
        output = await model.generate(
            prompt,
            config=GenerateConfig(temperature=0, response_schema=response_schema),
        )
        return {
            "complete_prompt": prompt,
            "raw_response": output.completion,
            "provider_reported_model": output.model,
            "runtime_error": output.error,
            "elapsed_seconds": clock() - started,
        }
    except Exception as exc:
        return {
            "complete_prompt": prompt,
            "raw_response": "",
            "provider_reported_model": None,
            "runtime_error": f"{type(exc).__name__}: {exc}",
            "elapsed_seconds": clock() - started,
        }


async def _answer_question(
    model: Any,
    proposition: str,
    contexts: Mapping[str, str],
    *,
    clock: Callable[[], float],
    prompt_builder: Callable[[str, str], str] = build_answer_prompt,
) -> dict[str, Any]:
    trials: dict[str, Any] = {}
    for kind in TRIAL_KINDS:
        prompt = prompt_builder(proposition, contexts[kind])
        execution = await _timed_generate(
            model, prompt, ANSWER_RESPONSE_SCHEMA, clock=clock
        )
        diagnostics = diagnose_answer_response(execution["raw_response"])
        runtime_error = execution["runtime_error"]
        trials[kind] = {
            **execution,
            "parsed_response": diagnostics.parsed_response,
            "predicted_answer": diagnostics.predicted_answer,
            "evaluable": diagnostics.predicted_answer is not None and not runtime_error,
            "diagnostics": {
                "values": diagnostics.values,
                "details": diagnostics.details,
            },
        }
    return trials


def _generation_prompt(path: str, metadata: Mapping[str, Any]) -> tuple[str, dict[str, Any]]:
    if path == "coverage":
        return (
            source_qag.build_generation_prompt(
                metadata["ticker"], metadata["fiscal_period"], metadata["contexts"]["source"]
            ),
            source_qag.QUESTION_GENERATION_RESPONSE_SCHEMA,
        )
    return (
        summary_qag.build_generation_prompt(
            metadata["ticker"], metadata["fiscal_period"], metadata["visible_summary"]
        ),
        summary_qag.QUESTION_GENERATION_RESPONSE_SCHEMA,
    )


async def execute_qag_path(
    path: str,
    metadata: Mapping[str, Any],
    *,
    generator_model: Any,
    answerer_model: Any,
    clock: Callable[[], float] = monotonic,
) -> dict[str, Any]:
    """Execute one independently recoverable generated-question path."""
    path_started = clock()
    prompt, response_schema = _generation_prompt(path, metadata)
    generation = await _timed_generate(
        generator_model, prompt, response_schema, clock=clock
    )
    paragraph_numbers = (
        set(parse_transcript_paragraphs(metadata["contexts"]["source"]))
        if path == "coverage"
        else None
    )
    inventory = select_usable_questions(
        path,
        generation["raw_response"],
        available_paragraph_numbers=paragraph_numbers,
    )
    propositions: list[dict[str, Any]] = []
    if not generation["runtime_error"]:
        for question in inventory["usable_questions"]:
            trials = await _answer_question(
                answerer_model,
                question["proposition"],
                metadata["contexts"],
                clock=clock,
            )
            propositions.append({"question": question, "trials": trials})
    return {
        "path": path,
        "generation": generation,
        "inventory": inventory,
        "propositions": propositions,
        "elapsed_seconds": clock() - path_started,
    }


async def execute_end_to_end_pipeline(
    metadata: Mapping[str, Any],
    *,
    generator_model: Any,
    answerer_model: Any,
    clock: Callable[[], float] = monotonic,
) -> dict[str, Any]:
    """Execute both paths sequentially while retaining partial failures."""
    started = clock()
    paths = {
        path: await execute_qag_path(
            path,
            metadata,
            generator_model=generator_model,
            answerer_model=answerer_model,
            clock=clock,
        )
        for path in PATH_KINDS
    }
    return {"paths": paths, "elapsed_seconds": clock() - started}


def _ratio(numerator: int, denominator: int) -> dict[str, Any]:
    return {
        "numerator": numerator,
        "denominator": denominator,
        "value": numerator / denominator if denominator else None,
    }


def aggregate_qag_path(path_record: Mapping[str, Any]) -> dict[str, Any]:
    """Aggregate paired outcomes without treating failures as answer labels."""
    path = path_record["path"]
    if path == "coverage":
        generating_kind, comparison_kind = "source", "summary"
        labels = {"yes": "covered", "no": "contradicted", "idk": "omitted"}
        headline = "coverage"
    elif path == "alignment":
        generating_kind, comparison_kind = "summary", "source"
        labels = {"yes": "supported", "no": "contradicted", "idk": "unsupported"}
        headline = "alignment"
    else:
        raise ValueError("path must be coverage or alignment")

    propositions = list(path_record["propositions"])
    generating_evaluable = [
        record
        for record in propositions
        if record["trials"][generating_kind]["evaluable"]
    ]
    eligible = [
        record
        for record in generating_evaluable
        if record["trials"][generating_kind]["predicted_answer"] == "yes"
        and record["trials"][comparison_kind]["evaluable"]
    ]
    outcomes = Counter(
        labels[record["trials"][comparison_kind]["predicted_answer"]]
        for record in eligible
    )
    positive_label = labels["yes"]
    outcome_reports = {
        label: _ratio(outcomes[label], len(eligible)) for label in labels.values()
    }
    answer_trials = [
        trial
        for record in propositions
        for trial in record["trials"].values()
    ]
    generation = path_record["generation"]
    attempted_calls = 1 + len(answer_trials)
    runtime_failures = int(bool(generation["runtime_error"])) + sum(
        bool(trial["runtime_error"]) for trial in answer_trials
    )
    completed_calls = attempted_calls - runtime_failures
    answer_elapsed = [trial["elapsed_seconds"] for trial in answer_trials]
    report = {
        headline: _ratio(outcomes[positive_label], len(eligible)),
        "generating_context_yes_rate": _ratio(
            sum(
                record["trials"][generating_kind]["predicted_answer"] == "yes"
                for record in generating_evaluable
            ),
            len(propositions),
        ),
        "outcomes": outcome_reports,
        "counts": {
            "generated": path_record["inventory"]["generated_count"],
            "usable": path_record["inventory"]["usable_count"],
            "excluded": len(path_record["inventory"]["exclusions"]),
            "answered": len(propositions),
            "eligible": len(eligible),
            "non_evaluable_generating_context": len(propositions)
            - len(generating_evaluable),
            "non_evaluable_comparison_context": sum(
                not record["trials"][comparison_kind]["evaluable"]
                for record in propositions
            ),
        },
        "operational": {
            "elapsed_seconds": path_record["elapsed_seconds"],
            "generation_elapsed_seconds": generation["elapsed_seconds"],
            "answer_elapsed_seconds": answer_elapsed,
            "attempted_calls": attempted_calls,
            "completed_calls": completed_calls,
            "runtime_failure_count": runtime_failures,
        },
    }
    return report


def aggregate_end_to_end(execution: Mapping[str, Any]) -> dict[str, Any]:
    paths = {
        path: aggregate_qag_path(execution["paths"][path]) for path in PATH_KINDS
    }
    return {
        "paths": paths,
        "operational": {
            "elapsed_seconds": execution["elapsed_seconds"],
            "attempted_calls": sum(
                report["operational"]["attempted_calls"] for report in paths.values()
            ),
            "completed_calls": sum(
                report["operational"]["completed_calls"] for report in paths.values()
            ),
            "runtime_failure_count": sum(
                report["operational"]["runtime_failure_count"] for report in paths.values()
            ),
        },
    }


def aggregate_end_to_end_reporting(records: list[Mapping[str, Any]]) -> dict[str, Any]:
    """Retain requested dimensions without collapsing coverage and alignment."""
    dimensions: dict[str, dict[str, list[dict[str, Any]]]] = {
        "ticker": {},
        "generator_model": {},
        "answerer_model": {},
        "path": {},
        "category": {},
        "materiality": {},
        "answer_outcome": {},
    }
    for sample in records:
        for path, path_record in sample["execution"]["paths"].items():
            for dimension, value in (
                ("ticker", sample["ticker"]),
                ("generator_model", sample["models"]["generator"]["resolved"]),
                ("answerer_model", sample["models"]["answerer"]["resolved"]),
                ("path", path),
            ):
                dimensions[dimension].setdefault(value, []).append(path_record)
            for proposition in path_record["propositions"]:
                question = proposition["question"]
                dimensions["category"].setdefault(question["category"], []).append(proposition)
                if path == "coverage":
                    dimensions["materiality"].setdefault(
                        question["materiality"], []
                    ).append(proposition)
                for trial in proposition["trials"].values():
                    outcome = trial["predicted_answer"] or "non_evaluable"
                    dimensions["answer_outcome"].setdefault(outcome, []).append(proposition)
    return {
        name: {value: {"record_count": len(items)} for value, items in sorted(values.items())}
        for name, values in dimensions.items()
    }


def resolve_model_roles(
    task_model: Any,
    generator_model: str | Any | None,
    answerer_model: str | Any | None,
) -> tuple[Any, Any, dict[str, Any]]:
    generator = get_model(generator_model) if generator_model is not None else task_model
    answerer = get_model(answerer_model) if answerer_model is not None else task_model
    roles = {
        "generator": {
            "requested": str(generator_model) if generator_model is not None else None,
            "resolved": str(generator),
            "settings": GENERATION_SETTINGS,
        },
        "answerer": {
            "requested": str(answerer_model) if answerer_model is not None else None,
            "resolved": str(answerer),
            "settings": ANSWER_SETTINGS,
        },
    }
    return generator, answerer, roles


@solver
def run_end_to_end_qag(
    generator_model: str | None = None,
    answerer_model: str | None = None,
) -> Any:
    async def solve(state: TaskState, generate: Generate) -> TaskState:
        del generate
        validate_sample_context_identities(state.metadata)
        generator, answerer, roles = resolve_model_roles(
            get_model(), generator_model, answerer_model
        )
        state.metadata["model_roles"] = roles
        execution = await execute_end_to_end_pipeline(
            state.metadata,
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
def end_to_end_qag_scorer() -> Any:
    async def score(state: TaskState, target: Target) -> Score:
        del target
        validate_sample_context_identities(state.metadata)
        execution = state.metadata.get("pipeline_execution")
        if execution is None:
            execution = json.loads(state.output.completion)
        aggregate = aggregate_end_to_end(execution)
        coverage = aggregate["paths"]["coverage"]["coverage"]
        alignment = aggregate["paths"]["alignment"]["alignment"]
        values = {
            "coverage": coverage["value"] if coverage["value"] is not None else 0.0,
            "coverage_evaluable": 1.0 if coverage["value"] is not None else 0.0,
            "alignment": alignment["value"] if alignment["value"] is not None else 0.0,
            "alignment_evaluable": 1.0 if alignment["value"] is not None else 0.0,
        }
        metadata = {
            "benchmark": {
                "id": state.metadata["benchmark_id"],
                "version": state.metadata["benchmark_version"],
            },
            "ticker": state.metadata["ticker"],
            "fiscal_period": state.metadata["fiscal_period"],
            "context_identities": state.metadata["context_identities"],
            "models": state.metadata["model_roles"],
            "response_schemas": {
                "source_generation": source_qag.QUESTION_GENERATION_RESPONSE_SCHEMA,
                "summary_generation": summary_qag.QUESTION_GENERATION_RESPONSE_SCHEMA,
                "answer": ANSWER_RESPONSE_SCHEMA,
            },
            "execution": execution,
            "aggregate": aggregate,
            "component_values": values,
        }
        return Score(value=values, answer=state.output.completion, metadata=metadata)

    return score


@task
def end_to_end_qag(
    generator_model: str | None = None,
    answerer_model: str | None = None,
) -> Task:
    """Run both fixed-context QAG paths for one or more ticker samples."""
    return Task(
        dataset=load_end_to_end_samples(),
        solver=run_end_to_end_qag(generator_model, answerer_model),
        scorer=end_to_end_qag_scorer(),
        config=GenerateConfig(temperature=0),
    )
