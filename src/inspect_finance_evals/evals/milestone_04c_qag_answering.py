"""Shared milestone 4C closed-proposition contracts and paired-trial mechanics."""

from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any, Callable, Mapping

from inspect_ai.model import GenerateConfig, ModelOutput
from inspect_ai.solver import TaskState

ANSWER_ENUM = {"yes", "no", "idk"}
TRIAL_KINDS = ("source", "summary")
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


def evaluate_context_answer(
    raw_response: str,
    question: Mapping[str, Any],
    context_kind: str,
    *,
    annotation_fields: tuple[str, ...] = (
        "source_expected_answer",
        "summary_expected_answer",
        "source_evidence",
        "category",
        "materiality",
    ),
    aggregate_fields: tuple[str, ...] = ("category", "materiality"),
) -> dict[str, Any]:
    """Compare a valid prediction only with the gold label for its supplied context."""
    if context_kind not in TRIAL_KINDS:
        raise ValueError("context kind must be source or summary")
    expected = question[f"{context_kind}_expected_answer"]
    diagnostics = diagnose_answer_response(raw_response)
    evaluable = diagnostics.predicted_answer is not None
    hidden_annotation = {
        field: list(question[field]) if field == "source_evidence" else question[field]
        for field in annotation_fields
    }
    aggregate_dimensions = {
        "ticker": question["id"].split("-", 1)[0].upper(),
        **{field: question[field] for field in aggregate_fields},
    }
    return {
        "question_id": question["id"],
        "context_kind": context_kind,
        "expected_answer": expected,
        "predicted_answer": diagnostics.predicted_answer,
        "evaluable": evaluable,
        "correct": diagnostics.predicted_answer == expected if evaluable else None,
        "gold_provenance": "human_reviewed_context_specific_annotation",
        "hidden_annotation": hidden_annotation,
        "aggregate_dimensions": aggregate_dimensions,
        "raw_response": diagnostics.raw_response,
        "parsed_response": diagnostics.parsed_response,
        "diagnostics": {"values": diagnostics.values, "details": diagnostics.details},
    }


async def run_paired_context_trials(
    state: TaskState,
    *,
    model: Any,
    response_schema: dict[str, Any],
    temperature: int | float,
    prompt_builder: Callable[[str, str], str] = build_answer_prompt,
) -> TaskState:
    """Run fresh source and summary calls and retain each output or runtime error."""
    trials: dict[str, dict[str, Any]] = {}
    for kind in TRIAL_KINDS:
        prompt = prompt_builder(
            state.metadata["question"]["proposition"],
            state.metadata["contexts"][kind],
        )
        try:
            output = await model.generate(
                prompt,
                config=GenerateConfig(
                    temperature=temperature,
                    response_schema=response_schema,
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


def read_trial_execution(state: TaskState) -> dict[str, dict[str, Any]]:
    """Read and validate the retained paired-trial envelope."""
    trials = state.metadata.get("trial_execution")
    if trials is None:
        trials = json.loads(state.output.completion)
    if not isinstance(trials, dict) or set(trials) != set(TRIAL_KINDS):
        raise ValueError("paired trial output must contain exactly source and summary")
    return trials


def evaluate_paired_trial_execution(
    executions: Mapping[str, Mapping[str, Any]],
    question: Mapping[str, Any],
    *,
    answer_evaluator: Callable[[str, Mapping[str, Any], str], dict[str, Any]] = evaluate_context_answer,
) -> tuple[dict[str, dict[str, Any]], dict[str, float]]:
    """Evaluate both retained trials and attach their execution audit fields."""
    trial_records: dict[str, dict[str, Any]] = {}
    values: dict[str, float] = {}
    for kind in TRIAL_KINDS:
        execution = executions[kind]
        result = answer_evaluator(execution.get("raw_response", ""), question, kind)
        runtime_error = execution.get("runtime_error")
        result["complete_prompt"] = execution["prompt"]
        result["runtime_error"] = runtime_error
        result["provider_reported_model"] = execution.get("provider_reported_model")
        trial_records[kind] = result
        values[f"{kind}_correct"] = 1.0 if result["correct"] is True else 0.0
        values[f"{kind}_evaluable"] = 1.0 if result["evaluable"] and not runtime_error else 0.0
    return trial_records, values
