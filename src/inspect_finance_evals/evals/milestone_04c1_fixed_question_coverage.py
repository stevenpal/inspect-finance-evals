"""Frozen benchmark contracts and pure validators for milestone 4C.1."""

from __future__ import annotations

import hashlib
import json
from collections import Counter
from pathlib import Path
from typing import Any

from inspect_ai import Task, task
from inspect_ai.dataset import Sample
from inspect_ai.model import GenerateConfig, get_model
from inspect_ai.scorer import Score, Target, scorer
from inspect_ai.solver import Generate, TaskState, solver

from inspect_finance_evals.evals.milestone_04a1_structured_transcript_summaries import CATEGORY_KEYS, DATA_DIR, parse_transcript_paragraphs
from inspect_finance_evals.evals.milestone_04c_qag_answering import (
    ANSWER_BOUNDARY_EXAMPLES,
    ANSWER_ENUM,
    ANSWERING_INSTRUCTIONS,
    ANSWER_RESPONSE_JSON_SCHEMA,
    TRIAL_KINDS,
    AnswerDiagnosticResult,
    build_answer_prompt,
    diagnose_answer_response,
    evaluate_context_answer,
    evaluate_paired_trial_execution,
    parse_answer_response,
    read_trial_execution,
    run_paired_context_trials,
)

QAG_DIR = Path(__file__).resolve().parents[3] / "data" / "qag_coverage_benchmark" / "v1"
MANIFEST_PATH = QAG_DIR / "manifest.json"
BENCHMARK_VERSION = "2.0.1"
MATERIALITY_STRATA = {"critical", "important", "optional"}
ANSWER_RESPONSE_SCHEMA = {
    "name": "milestone_04c1_answer",
    "description": "One closed-proposition answer from the supplied context.",
    "json_schema": ANSWER_RESPONSE_JSON_SCHEMA,
    "strict": True,
}
GENERATION_SETTINGS = {
    "temperature": 0,
    "response_schema": ANSWER_RESPONSE_SCHEMA["name"],
}
BENCHMARK_ID = "milestone-04c1-fixed-question-answering"


def _read_json(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"{path}: expected a JSON object")
    return value


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _require_keys(value: dict[str, Any], keys: set[str], label: str) -> None:
    if set(value) != keys:
        raise ValueError(f"{label}: fields must be exactly {sorted(keys)}")


def validate_bank(bank: dict[str, Any], transcript_text: str) -> dict[str, Any]:
    """Validate one versioned, evidence-linked, dual-gold question bank."""
    _require_keys(bank, {"bank_id", "version", "ticker", "fiscal_period", "questions"}, "bank")
    if bank["version"] != BENCHMARK_VERSION:
        raise ValueError("bank: unsupported version")
    questions = bank["questions"]
    if not isinstance(questions, list) or not 24 <= len(questions) <= 36:
        raise ValueError("bank: question count must be between 24 and 36")
    paragraphs = parse_transcript_paragraphs(transcript_text)
    ids: set[str] = set()
    categories: Counter[str] = Counter()
    strata: Counter[str] = Counter()
    source_answers: Counter[str] = Counter()
    summary_answers: Counter[str] = Counter()
    item_keys = {"id", "proposition", "category", "materiality", "source_evidence", "source_expected_answer", "summary_expected_answer", "annotation_note"}
    for index, item in enumerate(questions):
        label = f"question {index}"
        _require_keys(item, item_keys, label)
        expected_id = f"{bank['ticker'].lower()}-q{index + 1:02d}"
        if item["id"] != expected_id or item["id"] in ids:
            raise ValueError(f"{label}: unstable or duplicate id")
        ids.add(item["id"])
        if not isinstance(item["proposition"], str) or not item["proposition"].strip():
            raise ValueError(f"{label}: proposition must be a non-empty string")
        if item["category"] not in CATEGORY_KEYS:
            raise ValueError(f"{label}: invalid category")
        if item["materiality"] not in MATERIALITY_STRATA:
            raise ValueError(f"{label}: invalid materiality")
        for context in ("source", "summary"):
            answer = item[f"{context}_expected_answer"]
            if answer not in ANSWER_ENUM:
                raise ValueError(f"{label}: invalid {context} expected answer")
        evidence = item["source_evidence"]
        if not isinstance(evidence, list) or not evidence or any(number not in paragraphs for number in evidence):
            raise ValueError(f"{label}: evidence reference is unavailable")
        if not isinstance(item["annotation_note"], str):
            raise ValueError(f"{label}: annotation note must be a string")
        categories[item["category"]] += 1
        strata[item["materiality"]] += 1
        source_answers[item["source_expected_answer"]] += 1
        summary_answers[item["summary_expected_answer"]] += 1
    if any(categories[key] == 0 for key in CATEGORY_KEYS) or any(strata[key] == 0 for key in MATERIALITY_STRATA):
        raise ValueError("bank: every category and materiality stratum must be represented")
    if any(source_answers[key] == 0 for key in ANSWER_ENUM) or any(summary_answers[key] == 0 for key in ANSWER_ENUM):
        raise ValueError("bank: every expected answer must be represented in both contexts")
    return {
        "question_count": len(questions),
        "category_counts": {key: categories[key] for key in CATEGORY_KEYS},
        "materiality_counts": {key: strata[key] for key in sorted(MATERIALITY_STRATA)},
        "source_answer_counts": {key: source_answers[key] for key in sorted(ANSWER_ENUM)},
        "summary_answer_counts": {key: summary_answers[key] for key in sorted(ANSWER_ENUM)},
    }


def validate_context_reference(reference: dict[str, Any], ticker: str, fiscal_period: str) -> None:
    """Validate the manifest identity fields for one local source or summary."""
    _require_keys(reference, {"file", "sha256", "ticker", "fiscal_period"}, "context reference")
    if reference["ticker"] != ticker or reference["fiscal_period"] != fiscal_period:
        raise ValueError(f"{ticker}: context ticker-period link mismatch")
    digest = reference["sha256"]
    if not isinstance(digest, str) or len(digest) != 64:
        raise ValueError(f"{ticker}: invalid context digest")


def load_and_validate_benchmark() -> dict[str, Any]:
    """Load all local artifacts, validating identities and cross-file references."""
    manifest = _read_json(MANIFEST_PATH)
    _require_keys(manifest, {"benchmark_id", "version", "contexts"}, "manifest")
    if manifest["version"] != BENCHMARK_VERSION:
        raise ValueError("manifest: unsupported version")
    contexts = manifest["contexts"]
    if set(contexts) != {"AAPL", "MSFT", "GOOG"}:
        raise ValueError("manifest: contexts must be exactly AAPL, MSFT, and GOOG")
    result: dict[str, Any] = {"manifest": manifest, "contexts": {}}
    for ticker, entry in contexts.items():
        _require_keys(entry, {"fiscal_period", "bank", "source", "summary"}, f"{ticker} context")
        fiscal_period = entry["fiscal_period"]
        for kind in ("bank", "source", "summary"):
            validate_context_reference(entry[kind], ticker, fiscal_period)
            root = QAG_DIR if kind != "source" else DATA_DIR
            path = root / entry[kind]["file"]
            if not path.is_file():
                raise ValueError(f"{ticker} {kind} reference is unavailable")
            if sha256_file(path) != entry[kind]["sha256"]:
                raise ValueError(f"{ticker} {kind} digest mismatch")
        bank = _read_json(QAG_DIR / entry["bank"]["file"])
        if bank["ticker"] != ticker or bank["fiscal_period"] != fiscal_period:
            raise ValueError(f"{ticker}: bank ticker-period link mismatch")
        transcript = (DATA_DIR / entry["source"]["file"]).read_text(encoding="utf-8")
        summary = _read_json(QAG_DIR / entry["summary"]["file"])
        distribution = validate_bank(bank, transcript)
        result["contexts"][ticker] = {"bank": bank, "source_path": DATA_DIR / entry["source"]["file"], "summary": summary, "summary_path": QAG_DIR / entry["summary"]["file"], "distribution": distribution}
    return result


def load_benchmark_samples() -> list[Sample]:
    """Build one stable sample per question, in manifest and bank order."""
    benchmark = load_and_validate_benchmark()
    samples: list[Sample] = []
    for ticker, context in benchmark["contexts"].items():
        source_text = context["source_path"].read_text(encoding="utf-8")
        summary_text = json.dumps(context["summary"], indent=2)
        manifest_context = benchmark["manifest"]["contexts"][ticker]
        for question in context["bank"]["questions"]:
            samples.append(Sample(
                id=question["id"],
                input=question["proposition"],
                target="",
                metadata={
                    "benchmark_id": BENCHMARK_ID,
                    "benchmark_version": BENCHMARK_VERSION,
                    "bank_id": context["bank"]["bank_id"],
                    "question": question,
                    "ticker": ticker,
                    "fiscal_period": manifest_context["fiscal_period"],
                    "contexts": {"source": source_text, "summary": summary_text},
                    "context_identities": {
                        kind: dict(manifest_context[kind]) for kind in TRIAL_KINDS
                    },
                    "prompt_builder": f"{build_answer_prompt.__module__}.{build_answer_prompt.__name__}",
                    "scorer_path": f"{__name__}.fixed_question_answering_scorer",
                    "generation_settings": dict(GENERATION_SETTINGS),
                },
            ))
    return samples


def _validate_sample_context_identities(metadata: dict[str, Any]) -> None:
    """Fail closed if a sample's retained identities differ from the manifest."""
    manifest_context = load_and_validate_benchmark()["manifest"]["contexts"][metadata["ticker"]]
    for kind in TRIAL_KINDS:
        if metadata["context_identities"][kind] != manifest_context[kind]:
            raise ValueError(f"{metadata['question']['id']}: {kind} context identity changed")


@solver
def paired_context_answering() -> Any:
    """Run two independent, one-context generations and retain either output or error."""
    async def solve(state: TaskState, generate: Generate) -> TaskState:
        del generate  # Direct calls guarantee a fresh message list for each trial.
        _validate_sample_context_identities(state.metadata)
        return await run_paired_context_trials(
            state,
            model=get_model(),
            response_schema=ANSWER_RESPONSE_SCHEMA,
            temperature=GENERATION_SETTINGS["temperature"],
            prompt_builder=build_answer_prompt,
        )
    return solve


def _trial_execution(state: TaskState) -> dict[str, dict[str, Any]]:
    return read_trial_execution(state)


@scorer(metrics={})
def fixed_question_answering_scorer() -> Any:
    """Score each context independently and retain a complete paired audit record."""
    async def score(state: TaskState, target: Target) -> Score:
        del target
        _validate_sample_context_identities(state.metadata)
        executions = _trial_execution(state)
        trial_records, values = evaluate_paired_trial_execution(
            executions,
            state.metadata["question"],
            answer_evaluator=evaluate_context_answer,
        )
        metadata = {
            "benchmark": {
                "id": state.metadata["benchmark_id"],
                "version": state.metadata["benchmark_version"],
                "bank_id": state.metadata["bank_id"],
                "question_id": state.metadata["question"]["id"],
            },
            "question": state.metadata["question"],
            "context_identities": state.metadata["context_identities"],
            "evaluator": {"model": str(state.model), "settings": GENERATION_SETTINGS},
            "response_schema": ANSWER_RESPONSE_SCHEMA,
            "trials": trial_records,
            "component_values": values,
        }
        return Score(value=values, answer=state.output.completion, metadata=metadata)
    return score


def _ratio_report(numerator: int, denominator: int) -> dict[str, Any]:
    return {
        "numerator": numerator,
        "denominator": denominator,
        "value": numerator / denominator if denominator else None,
    }


def aggregate_calibration_reporting(records: list[dict[str, Any]]) -> dict[str, Any]:
    """Report context calibration separately, including all requested strata."""
    def report(selected: list[dict[str, Any]], kind: str) -> dict[str, Any]:
        trials = [record["trials"][kind] for record in selected]
        evaluable = [trial for trial in trials if trial["evaluable"] and not trial.get("runtime_error")]
        matrix = {
            expected: {predicted: 0 for predicted in sorted(ANSWER_ENUM)}
            for expected in sorted(ANSWER_ENUM)
        }
        for trial in evaluable:
            matrix[trial["expected_answer"]][trial["predicted_answer"]] += 1
        recall = {
            label: _ratio_report(matrix[label][label], sum(matrix[label].values()))
            for label in sorted(ANSWER_ENUM)
        }
        return {
            "question_count": len(selected),
            "trial_count": len(trials),
            "evaluable_count": len(evaluable),
            "non_evaluable_count": len(trials) - len(evaluable),
            "accuracy": _ratio_report(sum(t["correct"] is True for t in evaluable), len(evaluable)),
            "confusion_matrix": matrix,
            "per_label_recall": recall,
        }

    def dimensions(record: dict[str, Any]) -> dict[str, str]:
        question = record["question"]
        return {
            "ticker": record["trials"]["source"]["aggregate_dimensions"]["ticker"],
            "category": question["category"],
            "materiality": question["materiality"],
        }

    result: dict[str, Any] = {
        "source": report(records, "source"),
        "summary": report(records, "summary"),
        "strata": {},
    }
    for dimension in ("ticker", "category", "materiality"):
        values = sorted({dimensions(record)[dimension] for record in records})
        result["strata"][dimension] = {
            value: {
                kind: report([r for r in records if dimensions(r)[dimension] == value], kind)
                for kind in TRIAL_KINDS
            }
            for value in values
        }
    return result


@task
def fixed_question_coverage_answering() -> Task:
    """Calibrate fixed-question answering over paired source and summary contexts."""
    return Task(
        dataset=load_benchmark_samples(),
        solver=paired_context_answering(),
        scorer=fixed_question_answering_scorer(),
        config=GenerateConfig(
            temperature=GENERATION_SETTINGS["temperature"],
            response_schema=ANSWER_RESPONSE_SCHEMA,
        ),
    )
