"""Frozen benchmark contracts and pure validators for milestone 4C.1."""

from __future__ import annotations

import hashlib
import json
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from inspect_ai import Task, task
from inspect_ai.dataset import Sample
from inspect_ai.model import GenerateConfig, ModelOutput, get_model
from inspect_ai.scorer import Score, Target, scorer
from inspect_ai.solver import Generate, TaskState, solver

from inspect_finance_evals.evals.milestone_04a1_structured_transcript_summaries import CATEGORY_KEYS, DATA_DIR, parse_transcript_paragraphs

QAG_DIR = Path(__file__).resolve().parents[3] / "data" / "qag_coverage_benchmark" / "v1"
MANIFEST_PATH = QAG_DIR / "manifest.json"
BENCHMARK_VERSION = "2.0.0"
MATERIALITY_STRATA = {"critical", "important", "optional"}
ANSWER_ENUM = {"yes", "no", "idk"}
ANSWERING_INSTRUCTIONS = """Decide whether the supplied context supports the proposition.
Return yes when the context supports it, no when the context contains enough information to contradict it, and idk when the context neither supports nor contradicts it.
Use only the supplied context. Return exactly one JSON object with the property answer and no explanation or additional properties."""
ANSWER_BOUNDARY_EXAMPLES = (
    {"context": "Revenue was $10 billion.", "proposition": "Revenue was $10 billion.", "answer": "yes"},
    {"context": "Revenue was $10 billion.", "proposition": "Revenue was $12 billion.", "answer": "no"},
    {"context": "Revenue was $10 billion.", "proposition": "Operating margin was 20%.", "answer": "idk"},
)
ANSWER_RESPONSE_JSON_SCHEMA = {
    "type": "object",
    "properties": {"answer": {"type": "string", "enum": ["yes", "no", "idk"]}},
    "required": ["answer"],
    "additionalProperties": False,
}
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
TRIAL_KINDS = ("source", "summary")


@dataclass(frozen=True)
class AnswerDiagnosticResult:
    raw_response: str
    parsed_response: Any | None
    predicted_answer: str | None
    values: dict[str, bool | None]
    details: dict[str, dict[str, Any]]


def build_answer_prompt(proposition: str, context: str) -> str:
    """Build a one-context prompt without benchmark annotation metadata."""
    examples = "\n\n".join(
        f"Example {index}:\nContext: {example['context']}\nProposition: {example['proposition']}\nResponse: {json.dumps({'answer': example['answer']}, separators=(',', ':'))}"
        for index, example in enumerate(ANSWER_BOUNDARY_EXAMPLES, start=1)
    )
    return (
        f"{ANSWERING_INSTRUCTIONS}\n\n"
        f"{examples}\n\n"
        f"## PROPOSITION\n{proposition}\n\n"
        f"## CONTEXT\n{context}"
    )


def parse_answer_response(raw_response: str) -> Any | None:
    """Parse JSON only; never extract, repair, or coerce an answer."""
    try:
        return json.loads(raw_response)
    except (json.JSONDecodeError, TypeError):
        return None


def diagnose_answer_response(raw_response: str) -> AnswerDiagnosticResult:
    """Report independently checkable JSON, exact-schema, and enum diagnostics."""
    parsed = parse_answer_response(raw_response)
    json_valid = parsed is not None
    exact_schema = isinstance(parsed, dict) and set(parsed) == {"answer"}
    enum_valid = isinstance(parsed, dict) and parsed.get("answer") in ANSWER_ENUM
    predicted = parsed["answer"] if exact_schema and enum_valid else None
    details = {
        "json_valid": {"status": "passed" if json_valid else "failed"},
        "exact_schema": {
            "status": "passed" if exact_schema else "failed",
            "expected_properties": ["answer"],
            "actual_properties": sorted(parsed) if isinstance(parsed, dict) else None,
        },
        "enum_valid": {
            "status": "passed" if enum_valid else "failed",
            "allowed_values": sorted(ANSWER_ENUM),
            "actual_value": parsed.get("answer") if isinstance(parsed, dict) else None,
        },
    }
    return AnswerDiagnosticResult(
        raw_response=raw_response,
        parsed_response=parsed,
        predicted_answer=predicted,
        values={"json_valid": json_valid, "exact_schema": exact_schema, "enum_valid": enum_valid},
        details=details,
    )


def evaluate_context_answer(raw_response: str, question: dict[str, Any], context_kind: str) -> dict[str, Any]:
    """Compare a valid prediction only with the gold label for its supplied context."""
    if context_kind not in {"source", "summary"}:
        raise ValueError("context kind must be source or summary")
    expected = question[f"{context_kind}_expected_answer"]
    diagnostics = diagnose_answer_response(raw_response)
    evaluable = diagnostics.predicted_answer is not None
    return {
        "question_id": question["id"],
        "context_kind": context_kind,
        "expected_answer": expected,
        "predicted_answer": diagnostics.predicted_answer,
        "evaluable": evaluable,
        "correct": diagnostics.predicted_answer == expected if evaluable else None,
        "gold_provenance": "human_reviewed_context_specific_annotation",
        "hidden_annotation": {
            "source_expected_answer": question["source_expected_answer"],
            "summary_expected_answer": question["summary_expected_answer"],
            "source_evidence": list(question["source_evidence"]),
            "category": question["category"],
            "materiality": question["materiality"],
        },
        "aggregate_dimensions": {
            "ticker": question["id"].split("-", 1)[0].upper(),
            "category": question["category"],
            "materiality": question["materiality"],
        },
        "raw_response": diagnostics.raw_response,
        "parsed_response": diagnostics.parsed_response,
        "diagnostics": {"values": diagnostics.values, "details": diagnostics.details},
    }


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
        model = get_model()
        trials: dict[str, dict[str, Any]] = {}
        for kind in TRIAL_KINDS:
            prompt = build_answer_prompt(
                state.metadata["question"]["proposition"],
                state.metadata["contexts"][kind],
            )
            try:
                output = await model.generate(
                    prompt,
                    config=GenerateConfig(
                        temperature=GENERATION_SETTINGS["temperature"],
                        response_schema=ANSWER_RESPONSE_SCHEMA,
                    ),
                )
                trials[kind] = {
                    "prompt": prompt,
                    "raw_response": output.completion,
                    "provider_reported_model": output.model,
                    "runtime_error": output.error,
                }
            except Exception as exc:  # Preserve one failed call without erasing its pair.
                trials[kind] = {
                    "prompt": prompt,
                    "raw_response": "",
                    "provider_reported_model": None,
                    "runtime_error": f"{type(exc).__name__}: {exc}",
                }
        state.metadata["trial_execution"] = trials
        state.output = ModelOutput(
            model=str(state.model),
            completion=json.dumps(trials, separators=(",", ":")),
        )
        return state
    return solve


def _trial_execution(state: TaskState) -> dict[str, dict[str, Any]]:
    trials = state.metadata.get("trial_execution")
    if trials is None:
        trials = json.loads(state.output.completion)
    if not isinstance(trials, dict) or set(trials) != set(TRIAL_KINDS):
        raise ValueError("paired trial output must contain exactly source and summary")
    return trials


@scorer(metrics={})
def fixed_question_answering_scorer() -> Any:
    """Score each context independently and retain a complete paired audit record."""
    async def score(state: TaskState, target: Target) -> Score:
        del target
        _validate_sample_context_identities(state.metadata)
        executions = _trial_execution(state)
        trial_records: dict[str, dict[str, Any]] = {}
        values: dict[str, float] = {}
        for kind in TRIAL_KINDS:
            execution = executions[kind]
            result = evaluate_context_answer(
                execution.get("raw_response", ""), state.metadata["question"], kind
            )
            runtime_error = execution.get("runtime_error")
            result["complete_prompt"] = execution["prompt"]
            result["runtime_error"] = runtime_error
            result["provider_reported_model"] = execution.get("provider_reported_model")
            trial_records[kind] = result
            values[f"{kind}_correct"] = 1.0 if result["correct"] is True else 0.0
            values[f"{kind}_evaluable"] = 1.0 if result["evaluable"] and not runtime_error else 0.0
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
