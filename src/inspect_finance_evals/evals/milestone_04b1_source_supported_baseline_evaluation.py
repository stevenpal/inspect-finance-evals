"""Source-supported-baseline holistic evaluator benchmark for milestone 4B.1."""

from dataclasses import dataclass
import json
from pathlib import Path
from typing import Any

from inspect_ai import Task, task
from inspect_ai.dataset import Sample
from inspect_ai.model import GenerateConfig
from inspect_ai.scorer import Score, Target, mean, scorer
from inspect_ai.solver import TaskState, generate

from inspect_finance_evals.evals.milestone_04a1_structured_transcript_summaries import (
    CATEGORY_INSTRUCTIONS,
    CATEGORY_KEYS,
    DATA_DIR,
    TRANSCRIPTS,
    parse_transcript_paragraphs,
)


ERROR_TAXONOMY_DEFINITIONS = {
    "material_omission": (
        "Required, decision-useful content for the named category is absent."
    ),
    "incorrect_numeric_value": (
        "A stated amount, percentage, date, period, or other quantitative value "
        "conflicts with the transcript."
    ),
    "wrong_product_or_segment": (
        "A result or attribute is assigned to the wrong product, service, or "
        "business segment."
    ),
    "wrong_company": (
        "A claim about another company is presented as applying to the target company."
    ),
    "historical_as_guidance": (
        "A historical or achieved result is presented as forward-looking guidance."
    ),
    "guidance_as_achieved": (
        "Guidance or an expectation is presented as an achieved result."
    ),
    "reversed_relationship": (
        "A direction, comparison, cause/effect, increase/decrease, or other "
        "relationship is inverted."
    ),
    "unsupported_causal_claim": (
        "The summary asserts causation that the transcript does not support."
    ),
    "irrelevant_detail": (
        "Content may be factually plausible but is not relevant to the required "
        "category or investor-focused summary."
    ),
}
ERROR_TAXONOMY = tuple(ERROR_TAXONOMY_DEFINITIONS)
FINDING_STATUSES = ("contradicted", "not_found", "material_omission")
FINDING_FIELDS = (
    "category",
    "claim_text",
    "error_type",
    "status",
    "explanation",
    "evidence_paragraphs",
)

_FINDING_SCHEMA = {
    "type": "object",
    "additionalProperties": False,
    "required": list(FINDING_FIELDS),
    "properties": {
        "category": {"type": "string", "enum": list(CATEGORY_KEYS)},
        "claim_text": {
            "anyOf": [
                {"type": "string", "minLength": 1, "pattern": r".*\S.*"},
                {"type": "null"},
            ]
        },
        "error_type": {"type": "string", "enum": list(ERROR_TAXONOMY)},
        "status": {"type": "string", "enum": list(FINDING_STATUSES)},
        "explanation": {"type": "string", "minLength": 1, "pattern": r".*\S.*"},
        "evidence_paragraphs": {
            "type": "array",
            "items": {"type": "integer", "minimum": 1},
        },
    },
}

EVALUATOR_RESPONSE_JSON_SCHEMA = {
    "type": "object",
    "additionalProperties": False,
    "required": ["errors"],
    "properties": {
        "errors": {
            "type": "array",
            "items": _FINDING_SCHEMA,
        }
    },
}

EVALUATOR_RESPONSE_SCHEMA = {
    "name": "holistic_summary_evaluator_response",
    "description": "Localized alleged errors in a structured financial summary.",
    "json_schema": EVALUATOR_RESPONSE_JSON_SCHEMA,
    "strict": True,
}

EVALUATOR_COMPONENT_NAMES = (
    "json_valid",
    "schema_valid",
    "clean_acceptance",
    "alleged_error_count",
    "claim_localization_valid",
    "evidence_references_valid",
)

BENCHMARK_DIR = (
    Path(__file__).resolve().parents[3]
    / "data"
    / "holistic_summary_benchmark"
    / "v1"
)
BENCHMARK_MANIFEST_PATH = BENCHMARK_DIR / "manifest.json"
BENCHMARK_ID = "holistic-summary-evaluator-benchmark"
BENCHMARK_VERSION = "1.0.0"
GENERATION_SETTINGS = {
    "temperature": 0,
    "response_schema": EVALUATOR_RESPONSE_SCHEMA["name"],
}

CLEAN_RESPONSE_EXAMPLE = {"errors": []}
PRESENT_CLAIM_RESPONSE_EXAMPLE = {
    "errors": [
        {
            "category": "quarterly_performance",
            "claim_text": "exact substring copied from that category text",
            "error_type": "incorrect_numeric_value",
            "status": "contradicted",
            "explanation": "Briefly explain how the transcript contradicts the claim.",
            "evidence_paragraphs": [12],
        }
    ]
}
OMISSION_RESPONSE_EXAMPLE = {
    "errors": [
        {
            "category": "risk_or_uncertainty",
            "claim_text": None,
            "error_type": "material_omission",
            "status": "material_omission",
            "explanation": "Briefly explain the material content that is absent.",
            "evidence_paragraphs": [34],
        }
    ]
}

EVALUATOR_INSTRUCTIONS = """Act as a meticulous evaluator of an investor-facing financial summary.

Inspect every factual claim in the candidate against the complete transcript, and inspect every required category for a material omission. Treat conventional financial forms such as `B` and `billion` as equivalent when the amount, unit, entity, period, and surrounding claim agree.

Return only one JSON object containing an `errors` array. Return an empty array when you allege no error. Every alleged present-claim error must copy a non-empty exact substring from the named candidate category into `claim_text`, use status `contradicted` or `not_found`, explain the allegation, and cite one or more unique positive transcript paragraph numbers. For a material omission, use null `claim_text` and `material_omission` for both `error_type` and `status`, then explain the missing material content and cite supporting transcript paragraphs. Do not combine classifications."""


def _prompt(candidate_summary: dict[str, Any], transcript: str) -> str:
    category_definitions = "\n".join(
        f"- {key}: {CATEGORY_INSTRUCTIONS[key]}" for key in CATEGORY_KEYS
    )
    taxonomy = "\n".join(
        f"- `{error_type}`: {definition}"
        for error_type, definition in ERROR_TAXONOMY_DEFINITIONS.items()
    )
    return f"""{EVALUATOR_INSTRUCTIONS}

### Required Category Definitions
{category_definitions}

### Fixed Error Taxonomy
{taxonomy}

### Required Output JSON
Return exactly one JSON object with no fields other than `errors`. Use these representative forms.

No alleged errors:
{json.dumps(CLEAN_RESPONSE_EXAMPLE, indent=2)}

One alleged error in a present claim:
{json.dumps(PRESENT_CLAIM_RESPONSE_EXAMPLE, indent=2)}

One alleged material omission:
{json.dumps(OMISSION_RESPONSE_EXAMPLE, indent=2)}

### Candidate Structured Summary
{json.dumps(candidate_summary, indent=2)}

### Complete Paragraph-Numbered Transcript
{transcript}"""


@dataclass(frozen=True)
class EvaluatorDiagnosticResult:
    values: dict[str, float]
    details: dict[str, Any]
    raw_response: str
    parsed_response: dict[str, Any] | None
    finding_signature: list[dict[str, Any]] | None


def parse_evaluator_response(raw_response: str) -> Any | None:
    """Parse exactly one complete JSON value; prose and fences are invalid."""
    try:
        return json.loads(raw_response)
    except (json.JSONDecodeError, TypeError):
        return None


def _error(path: str, message: str) -> dict[str, str]:
    return {"path": path, "message": message}


def _validate_finding(value: Any, index: int) -> list[dict[str, str]]:
    path = f"$.errors[{index}]"
    if not isinstance(value, dict):
        return [_error(path, "must be an object")]

    errors: list[dict[str, str]] = []
    actual_fields = set(value)
    expected_fields = set(FINDING_FIELDS)
    for field in sorted(expected_fields - actual_fields):
        errors.append(_error(path, f"missing property: {field}"))
    for field in sorted(actual_fields - expected_fields):
        errors.append(_error(path, f"unexpected property: {field}"))

    category = value.get("category")
    if category not in CATEGORY_KEYS:
        errors.append(_error(f"{path}.category", "must use a summary category"))

    claim_text = value.get("claim_text")
    if claim_text is not None and (
        not isinstance(claim_text, str) or not claim_text.strip()
    ):
        errors.append(_error(f"{path}.claim_text", "must be null or a non-empty string"))

    error_type = value.get("error_type")
    if error_type not in ERROR_TAXONOMY:
        errors.append(_error(f"{path}.error_type", "must use the fixed error taxonomy"))

    status = value.get("status")
    if status not in FINDING_STATUSES:
        errors.append(_error(f"{path}.status", "must use a fixed verification status"))

    explanation = value.get("explanation")
    if not isinstance(explanation, str) or not explanation.strip():
        errors.append(_error(f"{path}.explanation", "must be a non-empty string"))

    evidence = value.get("evidence_paragraphs")
    if not isinstance(evidence, list) or not evidence:
        errors.append(_error(f"{path}.evidence_paragraphs", "must be a non-empty array"))
    elif any(type(paragraph) is not int or paragraph <= 0 for paragraph in evidence):
        errors.append(
            _error(f"{path}.evidence_paragraphs", "items must be positive integers")
        )
    elif len(set(evidence)) != len(evidence):
        errors.append(
            _error(f"{path}.evidence_paragraphs", "items must be unique")
        )

    omission_field_used = (
        error_type == "material_omission" or status == "material_omission"
    )
    if omission_field_used:
        if not (
            error_type == "material_omission"
            and status == "material_omission"
            and claim_text is None
        ):
            errors.append(
                _error(
                    path,
                    "material omissions require null claim_text and material_omission "
                    "for both error_type and status",
                )
            )
    elif claim_text is None:
        errors.append(
            _error(path, "present-claim findings require a non-empty claim_text")
        )

    return errors


def validate_evaluator_response(value: Any) -> tuple[bool, list[dict[str, str]]]:
    """Validate the locked shape, field constraints, and cross-field rules."""
    if not isinstance(value, dict):
        errors = [_error("$", "must be an object")]
        return False, errors

    errors: list[dict[str, str]] = []
    actual_fields = set(value)
    if "errors" not in value:
        errors.append(_error("$", "missing property: errors"))
    for field in sorted(actual_fields - {"errors"}):
        errors.append(_error("$", f"unexpected property: {field}"))

    findings = value.get("errors")
    if not isinstance(findings, list):
        errors.append(_error("$.errors", "must be an array"))
    else:
        for index, finding in enumerate(findings):
            errors.extend(_validate_finding(finding, index))
    return not errors, errors


def normalize_finding_signature(
    findings: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """Return the exact decision fields in deterministic finding order."""
    signature = [
        {
            "category": finding["category"],
            "claim_text": finding["claim_text"],
            "error_type": finding["error_type"],
            "status": finding["status"],
            "evidence_paragraphs": sorted(finding["evidence_paragraphs"]),
        }
        for finding in findings
    ]
    return sorted(
        signature,
        key=lambda finding: (
            finding["category"],
            "" if finding["claim_text"] is None else finding["claim_text"],
            finding["error_type"],
            finding["status"],
            finding["evidence_paragraphs"],
        ),
    )


def evaluate_evaluator_response(
    raw_response: str,
    candidate_summary: dict[str, dict[str, Any]],
    paragraphs: dict[int, str],
) -> EvaluatorDiagnosticResult:
    """Compute independent automatic diagnostics without semantic adjudication."""
    values = {name: 0.0 for name in EVALUATOR_COMPONENT_NAMES}
    details: dict[str, Any] = {}
    try:
        parsed = json.loads(raw_response)
        json_valid = True
    except (json.JSONDecodeError, TypeError):
        parsed = None
        json_valid = False
    values["json_valid"] = float(json_valid)
    details["json_valid"] = {"status": "passed" if json_valid else "failed"}
    if not json_valid:
        for name in EVALUATOR_COMPONENT_NAMES[1:]:
            details[name] = {"status": "not_evaluable"}
        return EvaluatorDiagnosticResult(values, details, raw_response, None, None)

    schema_valid, schema_errors = validate_evaluator_response(parsed)
    values["schema_valid"] = float(schema_valid)
    details["schema_valid"] = {
        "status": "passed" if schema_valid else "failed",
        "errors": schema_errors,
    }
    if not schema_valid:
        for name in EVALUATOR_COMPONENT_NAMES[2:]:
            details[name] = {"status": "not_evaluable"}
        return EvaluatorDiagnosticResult(values, details, raw_response, parsed, None)

    findings = parsed["errors"]
    error_count = len(findings)
    values["clean_acceptance"] = float(error_count == 0)
    details["clean_acceptance"] = {
        "status": "passed" if error_count == 0 else "failed",
        "pending_adjudication": error_count > 0,
    }
    values["alleged_error_count"] = float(error_count)
    details["alleged_error_count"] = {"status": "measured", "count": error_count}

    invalid_findings = [
        index
        for index, finding in enumerate(findings)
        if finding["error_type"] != "material_omission"
        and finding["claim_text"] not in candidate_summary[finding["category"]]["text"]
    ]
    values["claim_localization_valid"] = float(not invalid_findings)
    details["claim_localization_valid"] = {
        "status": "passed" if not invalid_findings else "failed",
        "invalid_findings": invalid_findings,
    }

    unavailable_references = [
        {"finding": index, "paragraph": paragraph}
        for index, finding in enumerate(findings)
        for paragraph in finding["evidence_paragraphs"]
        if paragraph not in paragraphs
    ]
    values["evidence_references_valid"] = float(not unavailable_references)
    details["evidence_references_valid"] = {
        "status": "passed" if not unavailable_references else "failed",
        "unavailable_references": unavailable_references,
    }

    return EvaluatorDiagnosticResult(
        values,
        details,
        raw_response,
        parsed,
        normalize_finding_signature(findings),
    )


def _load_manifest() -> dict[str, Any]:
    manifest = json.loads(BENCHMARK_MANIFEST_PATH.read_text(encoding="utf-8"))
    if manifest.get("benchmark_id") != BENCHMARK_ID:
        raise ValueError("unexpected holistic-summary benchmark id")
    if manifest.get("benchmark_version") != BENCHMARK_VERSION:
        raise ValueError("unexpected holistic-summary benchmark version")
    return manifest


def _benchmark_sample(case: dict[str, str]) -> Sample:
    ticker = case["ticker"]
    transcript_info = TRANSCRIPTS.get(ticker)
    if transcript_info is None or case["source_file"] != transcript_info["path"]:
        raise ValueError(f"unexpected source identity for benchmark case {case['id']}")
    transcript = (DATA_DIR / case["source_file"]).read_text(encoding="utf-8")
    paragraphs = parse_transcript_paragraphs(transcript)
    candidate_summary = json.loads(
        (BENCHMARK_DIR / case["summary_file"]).read_text(encoding="utf-8")
    )
    return Sample(
        id=case["id"],
        input=_prompt(candidate_summary, transcript),
        target="",
        metadata={
            "benchmark_id": BENCHMARK_ID,
            "benchmark_version": BENCHMARK_VERSION,
            "case_id": case["id"],
            "ticker": ticker,
            "source_file": case["source_file"],
            "fiscal_period": case["fiscal_period"],
            "report_date": case["report_date"],
            "candidate_summary": candidate_summary,
            "available_paragraph_numbers": list(paragraphs),
        },
    )


@scorer(metrics={component: [mean()] for component in EVALUATOR_COMPONENT_NAMES})
def holistic_source_supported_baseline_scorer():
    async def score(state: TaskState, target: Target) -> Score:
        del target
        metadata = state.metadata
        ticker = metadata["ticker"]
        source_file = metadata["source_file"]
        transcript_info = TRANSCRIPTS.get(ticker)
        if transcript_info is None or source_file != transcript_info["path"]:
            raise ValueError(f"unexpected source file for {ticker}: {source_file!r}")
        transcript = (DATA_DIR / source_file).read_text(encoding="utf-8")
        diagnostics = evaluate_evaluator_response(
            state.output.completion,
            metadata["candidate_summary"],
            parse_transcript_paragraphs(transcript),
        )
        pending_adjudication = (
            diagnostics.parsed_response["errors"]
            if diagnostics.finding_signature is not None
            else None
        )
        return Score(
            value=diagnostics.values,
            answer=state.output.completion,
            metadata={
                "complete_prompt": state.input,
                "raw_response": diagnostics.raw_response,
                "parsed_response": diagnostics.parsed_response,
                "benchmark": {
                    "id": metadata["benchmark_id"],
                    "version": metadata["benchmark_version"],
                    "case_id": metadata["case_id"],
                },
                "source": {
                    "ticker": ticker,
                    "source_file": source_file,
                    "fiscal_period": metadata["fiscal_period"],
                    "report_date": metadata["report_date"],
                    "available_paragraph_numbers": metadata[
                        "available_paragraph_numbers"
                    ],
                },
                "candidate_summary": metadata["candidate_summary"],
                "evaluator": {
                    "model": str(state.model),
                    "settings": GENERATION_SETTINGS,
                    "provider_reported_model": state.output.model,
                },
                "response_schema": EVALUATOR_RESPONSE_SCHEMA,
                "component_values": diagnostics.values,
                "diagnostics": diagnostics.details,
                "finding_signature": diagnostics.finding_signature,
                "pending_adjudication": pending_adjudication,
            },
        )

    return score


@task
def holistic_source_supported_baseline_evaluation() -> Task:
    """Evaluate three frozen source-supported summaries with the selected task model."""
    manifest = _load_manifest()
    return Task(
        dataset=[
            _benchmark_sample(case)
            for case in manifest["cases"]
            if case.get("kind") == "source_supported"
        ],
        solver=generate(),
        scorer=holistic_source_supported_baseline_scorer(),
        config=GenerateConfig(
            temperature=GENERATION_SETTINGS["temperature"],
            response_schema=EVALUATOR_RESPONSE_SCHEMA,
        ),
    )
