"""Shared twelve-case task and layered diagnostics for milestone 4B.2."""

from dataclasses import dataclass
import json
from typing import Any, Literal

from inspect_ai import Task, task
from inspect_ai.dataset import Sample
from inspect_ai.model import GenerateConfig
from inspect_ai.scorer import Score, Target, scorer
from inspect_ai.solver import TaskState, generate

from inspect_finance_evals.evals.milestone_04a1_structured_transcript_summaries import (
    DATA_DIR,
    TRANSCRIPTS,
    parse_transcript_paragraphs,
)
from inspect_finance_evals.evals.milestone_04b1_source_supported_baseline_evaluation import (
    BENCHMARK_DIR,
    BENCHMARK_ID,
    BENCHMARK_VERSION,
    ERROR_TAXONOMY,
    EVALUATOR_INSTRUCTIONS,
    EVALUATOR_RESPONSE_SCHEMA,
    GENERATION_SETTINGS,
    _load_manifest,
    _prompt,
    evaluate_evaluator_response,
)


NOT_APPLICABLE = "not_applicable"


@dataclass(frozen=True)
class KnownErrorDiagnosticResult:
    """Auditable result of deterministic known-error matching."""

    values: dict[str, float | str | bool]
    details: dict[str, Any]


def _ratio(
    numerator: int, denominator: int, formula: str
) -> tuple[float | str, dict[str, Any]]:
    value: float | str = (
        numerator / denominator if denominator else NOT_APPLICABLE
    )
    return value, {
        "status": "measured" if denominator else NOT_APPLICABLE,
        "formula": formula,
        "numerator": numerator,
        "denominator": denominator,
        "value": value,
    }


def match_known_errors(
    known_errors: list[dict[str, Any]], findings: list[dict[str, Any]]
) -> KnownErrorDiagnosticResult:
    """Match category and error type one-to-one in stable input order."""
    unmatched_prediction_indexes = list(range(len(findings)))
    assignments: list[dict[str, Any]] = []
    unmatched_known_error_indexes: list[int] = []

    for known_index, known_error in enumerate(known_errors):
        matched_prediction_index = next(
            (
                prediction_index
                for prediction_index in unmatched_prediction_indexes
                if findings[prediction_index].get("category")
                == known_error.get("affected_category")
                and findings[prediction_index].get("error_type")
                == known_error.get("expected_error_type")
            ),
            None,
        )
        if matched_prediction_index is None:
            unmatched_known_error_indexes.append(known_index)
            continue
        unmatched_prediction_indexes.remove(matched_prediction_index)
        prediction = findings[matched_prediction_index]
        assignments.append(
            {
                "known_error_index": known_index,
                "prediction_index": matched_prediction_index,
                "rule": "category_and_error_type_equality",
                "expected": {
                    "category": known_error.get("affected_category"),
                    "error_type": known_error.get("expected_error_type"),
                },
                "predicted": {
                    "category": prediction.get("category"),
                    "error_type": prediction.get("error_type"),
                },
                "matched": True,
            }
        )

    matched_count = len(assignments)
    precision, precision_details = _ratio(
        matched_count,
        len(findings),
        "matched_predictions / all_predictions",
    )
    recall, recall_details = _ratio(
        matched_count,
        len(known_errors),
        "matched_known_errors / all_known_errors",
    )
    if isinstance(precision, float) and isinstance(recall, float):
        f1 = 0.0 if precision + recall == 0 else 2 * precision * recall / (precision + recall)
        f1_status = "measured"
    else:
        f1 = NOT_APPLICABLE
        f1_status = NOT_APPLICABLE
    exact_set_match = not unmatched_known_error_indexes and not unmatched_prediction_indexes
    values: dict[str, float | str | bool] = {
        "matched_error_count": float(matched_count),
        "provisional_known_error_precision": precision,
        "strict_error_recall": recall,
        "f1": f1,
        "exact_error_set_match": exact_set_match,
    }
    details = {
        "matching": {
            "rule": "deterministic_one_to_one_category_and_error_type",
            "assignments": assignments,
            "unmatched_known_error_indexes": unmatched_known_error_indexes,
            "unmatched_prediction_indexes": unmatched_prediction_indexes,
            "unmatched_known_errors": [
                known_errors[index] for index in unmatched_known_error_indexes
            ],
            "unmatched_predictions": [
                findings[index] for index in unmatched_prediction_indexes
            ],
        },
        "provisional_known_error_precision": precision_details,
        "strict_error_recall": recall_details,
        "f1": {
            "status": f1_status,
            "formula": "2 * precision * recall / (precision + recall)",
            "precision": precision,
            "recall": recall,
            "value": f1,
        },
        "exact_error_set_match": {
            "formula": "no_unmatched_known_errors and no_unmatched_predictions",
            "unmatched_known_error_count": len(unmatched_known_error_indexes),
            "unmatched_prediction_count": len(unmatched_prediction_indexes),
            "value": exact_set_match,
        },
    }
    return KnownErrorDiagnosticResult(values=values, details=details)


def diagnose_claim_localization(
    known_error: dict[str, Any],
    finding: dict[str, Any],
    candidate_summary: dict[str, dict[str, Any]],
) -> dict[str, Any]:
    """Report response-contract and mutation-claim localization independently."""
    category = finding.get("category")
    claim_text = finding.get("claim_text")
    candidate_text = candidate_summary.get(category, {}).get("text")
    exact_candidate_substring = (
        isinstance(claim_text, str)
        and isinstance(candidate_text, str)
        and claim_text in candidate_text
    )
    expected_type = known_error.get("expected_error_type")
    omitted_claim = known_error.get("source_supported_claim")
    mutated_claim = known_error.get("mutated_claim")

    if expected_type == "material_omission":
        localized = (
            finding.get("error_type") == "material_omission" and claim_text is None
        )
        rule = "material_omission_requires_null_claim_text"
        compared = {
            "predicted_claim_text": claim_text,
            "labeled_omitted_claim": omitted_claim,
        }
        exact_candidate_substring = claim_text is None
    else:
        localized = (
            isinstance(claim_text, str)
            and isinstance(mutated_claim, str)
            and (claim_text in mutated_claim or mutated_claim in claim_text)
        )
        rule = "bidirectional_string_containment"
        compared = {
            "predicted_claim_text": claim_text,
            "labeled_mutated_claim": mutated_claim,
        }

    return {
        "exact_candidate_substring": {
            "rule": "predicted_claim_text_is_exact_candidate_substring",
            "candidate_category_text": candidate_text,
            "predicted_claim_text": claim_text,
            "value": exact_candidate_substring,
        },
        "mutation_claim_localization": {
            "rule": rule,
            **compared,
            "value": localized,
        },
    }


def diagnose_evidence(
    known_error: dict[str, Any],
    finding: dict[str, Any],
    available_paragraphs: set[int] | dict[int, str],
) -> dict[str, Any]:
    """Separate paragraph availability from annotation agreement."""
    predicted = list(finding.get("evidence_paragraphs", []))
    expected = list(known_error.get("evidence_paragraphs", []))
    available = set(available_paragraphs)
    unavailable = [paragraph for paragraph in predicted if paragraph not in available]
    overlap = [paragraph for paragraph in predicted if paragraph in set(expected)]
    non_overlap = [paragraph for paragraph in predicted if paragraph not in set(expected)]
    return {
        "evidence_references_valid": {
            "rule": "every_predicted_paragraph_is_available",
            "predicted_evidence": predicted,
            "available_paragraphs": sorted(available),
            "unavailable_paragraphs": unavailable,
            "value": not unavailable,
        },
        "expected_evidence_agreement": {
            "rule": "at_least_one_predicted_paragraph_in_expected_evidence",
            "expected_evidence": expected,
            "predicted_evidence": predicted,
            "overlap": overlap,
            "non_overlap": non_overlap,
            "value": bool(overlap),
            "semantic_validity": "pending_human_adjudication",
        },
    }


FindingAdjudication = Literal["legitimate", "not_legitimate"]


def diagnose_final_precision(
    findings: list[dict[str, Any]],
    adjudications: list[FindingAdjudication] | None,
    matching: KnownErrorDiagnosticResult,
) -> dict[str, Any]:
    """Retain final semantic precision separately from provisional matching."""
    if adjudications is None or len(adjudications) != len(findings):
        final_value: float | str = NOT_APPLICABLE
        status = "pending_human_adjudication"
        legitimate_count = None
    else:
        legitimate_count = sum(value == "legitimate" for value in adjudications)
        final_value = (
            legitimate_count / len(findings) if findings else NOT_APPLICABLE
        )
        status = "measured" if findings else NOT_APPLICABLE
    assignments = matching.details["matching"]["assignments"]
    matched_predictions = {item["prediction_index"] for item in assignments}
    return {
        "provisional_known_error_precision": matching.details[
            "provisional_known_error_precision"
        ],
        "final_human_adjudicated_precision": {
            "status": status,
            "formula": "adjudicated_legitimate_findings / all_findings",
            "legitimate_findings": legitimate_count,
            "all_findings": len(findings),
            "value": final_value,
        },
        "finding_adjudications": [
            {
                "prediction_index": index,
                "known_error_match": index in matched_predictions,
                "adjudication": (
                    adjudications[index] if adjudications is not None and index < len(adjudications) else "pending"
                ),
                "intended_mutation_recall_credit": index in matched_predictions,
            }
            for index in range(len(findings))
        ],
    }


def _ratio_report(numerator: int, denominator: int, formula: str) -> dict[str, Any]:
    value, details = _ratio(numerator, denominator, formula)
    return details | {"value": value}


def _case_reporting(records: list[dict[str, Any]]) -> dict[str, Any]:
    """Pool auditable component counts without manufacturing a composite score."""
    evaluable = [
        record
        for record in records
        if record["component_values"]["schema_valid"] == 1.0
    ]
    matches = sum(
        len(record["detection_diagnostics"]["matching"]["assignments"])
        for record in evaluable
    )
    predictions = sum(
        len(record["parsed_response"]["errors"]) for record in evaluable
    )
    known_errors = sum(len(record.get("known_errors", [])) for record in evaluable)
    precision = _ratio_report(
        matches, predictions, "matched_predictions / all_predictions"
    )
    recall = _ratio_report(
        matches, known_errors, "matched_known_errors / all_known_errors"
    )
    if isinstance(precision["value"], float) and isinstance(recall["value"], float):
        denominator = precision["value"] + recall["value"]
        f1: float | str = (
            0.0
            if denominator == 0
            else 2 * precision["value"] * recall["value"] / denominator
        )
        f1_status = "measured"
    else:
        f1 = NOT_APPLICABLE
        f1_status = NOT_APPLICABLE
    mutation_diagnostics = [
        diagnostic
        for record in evaluable
        for diagnostic in (record.get("mutation_diagnostics") or [])
    ]
    return {
        "case_count": len(records),
        "schema_evaluable_case_count": len(evaluable),
        "provisional_known_error_precision": precision,
        "strict_error_recall": recall,
        "f1": {
            "status": f1_status,
            "formula": "2 * precision * recall / (precision + recall)",
            "precision": precision["value"],
            "recall": recall["value"],
            "value": f1,
        },
        "exact_error_set_match": _ratio_report(
            sum(
                record["component_values"]["exact_error_set_match"] is True
                for record in evaluable
            ),
            len(evaluable),
            "exact_set_match_cases / schema_evaluable_cases",
        ),
        "mutation_claim_localization": _ratio_report(
            sum(
                item["claim_localization"]["mutation_claim_localization"]["value"]
                is True
                for item in mutation_diagnostics
            ),
            len(mutation_diagnostics),
            "localized_matched_findings / matched_findings",
        ),
        "expected_evidence_hit": _ratio_report(
            sum(
                item["evidence"]["expected_evidence_agreement"]["value"] is True
                for item in mutation_diagnostics
            ),
            len(mutation_diagnostics),
            "matched_findings_with_expected_evidence / matched_findings",
        ),
    }


def aggregate_benchmark_reporting(records: list[dict[str, Any]]) -> dict[str, Any]:
    """Separate clean behavior, mutation detection, and per-class reporting."""
    clean = [record for record in records if record["case_kind"] == "source_supported"]
    mutations = [record for record in records if record["case_kind"] == "single_mutation"]
    clean_evaluable = [
        record for record in clean if record["component_values"]["schema_valid"] == 1.0
    ]
    clean_report = {
        "case_count": len(clean),
        "schema_evaluable_case_count": len(clean_evaluable),
        "clean_acceptance": _ratio_report(
            sum(record["component_values"]["clean_acceptance"] == 1.0 for record in clean_evaluable),
            len(clean_evaluable),
            "accepted_clean_cases / schema_evaluable_clean_cases",
        ),
        "exact_empty_set_match": _ratio_report(
            sum(record["component_values"]["exact_error_set_match"] is True for record in clean_evaluable),
            len(clean_evaluable),
            "exact_empty_set_cases / schema_evaluable_clean_cases",
        ),
    }
    per_error_class = {
        error_type: _case_reporting(
            [
                record
                for record in mutations
                if record["known_errors"][0]["expected_error_type"] == error_type
            ]
        )
        for error_type in ERROR_TAXONOMY
    }
    return {
        "clean_behavior": clean_report,
        "mutation_detection": _case_reporting(mutations),
        "per_error_class": per_error_class,
    }


def _benchmark_sample(case: dict[str, Any], protocol: dict[str, str]) -> Sample:
    ticker = case["ticker"]
    transcript_info = TRANSCRIPTS.get(ticker)
    if transcript_info is None or case["source_file"] != transcript_info["path"]:
        raise ValueError(f"unexpected source identity for benchmark case {case['id']}")
    transcript = (DATA_DIR / case["source_file"]).read_text(encoding="utf-8")
    paragraphs = parse_transcript_paragraphs(transcript)
    candidate_summary = json.loads(
        (BENCHMARK_DIR / case["summary_file"]).read_text(encoding="utf-8")
    )
    metadata: dict[str, Any] = {
        "benchmark_id": BENCHMARK_ID,
        "benchmark_version": BENCHMARK_VERSION,
        "evaluator_protocol": protocol,
        "case_id": case["id"],
        "case_kind": case["kind"],
        "ticker": ticker,
        "source_file": case["source_file"],
        "fiscal_period": case["fiscal_period"],
        "report_date": case["report_date"],
        "candidate_summary": candidate_summary,
        "complete_transcript": transcript,
        "available_paragraph_numbers": list(paragraphs),
        "prompt_builder": f"{_prompt.__module__}.{_prompt.__name__}",
        "evaluator_instructions": EVALUATOR_INSTRUCTIONS,
        "error_taxonomy": list(ERROR_TAXONOMY),
        "scorer_path": f"{__name__}.holistic_single_mutation_scorer",
    }
    if case["kind"] == "single_mutation":
        metadata["source_supported_partner"] = case["source_supported_partner"]
        metadata["hidden_label"] = case["hidden_label"]
    return Sample(
        id=case["id"],
        input=_prompt(candidate_summary, transcript),
        target="",
        metadata=metadata,
    )


@scorer(metrics={})
def holistic_single_mutation_scorer():
    """Score clean and mutation cases through one auditable scorer path."""

    async def score(state: TaskState, target: Target) -> Score:
        del target
        metadata = state.metadata
        paragraphs = parse_transcript_paragraphs(metadata["complete_transcript"])
        base = evaluate_evaluator_response(
            state.output.completion,
            metadata["candidate_summary"],
            paragraphs,
        )
        known_errors = (
            [metadata["hidden_label"]]
            if metadata["case_kind"] == "single_mutation"
            else []
        )
        if base.finding_signature is None:
            detection_values: dict[str, float | str | bool] = {
                "matched_error_count": NOT_APPLICABLE,
                "provisional_known_error_precision": NOT_APPLICABLE,
                "strict_error_recall": NOT_APPLICABLE,
                "f1": NOT_APPLICABLE,
                "exact_error_set_match": NOT_APPLICABLE,
            }
            detection_details: dict[str, Any] = {"status": "not_evaluable"}
            mutation_diagnostics = None
            pending_adjudication = None
        else:
            findings = base.parsed_response["errors"]
            matching = match_known_errors(known_errors, findings)
            detection_values = matching.values
            detection_details = matching.details
            mutation_diagnostics = [
                {
                    "known_error_index": assignment["known_error_index"],
                    "prediction_index": assignment["prediction_index"],
                    "claim_localization": diagnose_claim_localization(
                        known_errors[assignment["known_error_index"]],
                        findings[assignment["prediction_index"]],
                        metadata["candidate_summary"],
                    ),
                    "evidence": diagnose_evidence(
                        known_errors[assignment["known_error_index"]],
                        findings[assignment["prediction_index"]],
                        paragraphs,
                    ),
                }
                for assignment in matching.details["matching"]["assignments"]
            ]
            pending_adjudication = findings
        component_values = base.values | detection_values
        return Score(
            value=component_values,
            answer=state.output.completion,
            metadata={
                "complete_prompt": state.input,
                "raw_response": base.raw_response,
                "parsed_response": base.parsed_response,
                "benchmark": {
                    "id": metadata["benchmark_id"],
                    "version": metadata["benchmark_version"],
                    "case_id": metadata["case_id"],
                    "protocol": metadata["evaluator_protocol"],
                },
                "case_kind": metadata["case_kind"],
                "source": {
                    "ticker": metadata["ticker"],
                    "source_file": metadata["source_file"],
                    "fiscal_period": metadata["fiscal_period"],
                    "report_date": metadata["report_date"],
                    "available_paragraph_numbers": metadata["available_paragraph_numbers"],
                },
                "candidate_summary": metadata["candidate_summary"],
                "known_errors": known_errors,
                "evaluator": {
                    "model": str(state.model),
                    "settings": GENERATION_SETTINGS,
                    "provider_reported_model": state.output.model,
                },
                "response_schema": EVALUATOR_RESPONSE_SCHEMA,
                "component_values": component_values,
                "clean_diagnostics": base.details,
                "detection_diagnostics": detection_details,
                "mutation_diagnostics": mutation_diagnostics,
                "finding_signature": base.finding_signature,
                "pending_adjudication": pending_adjudication,
            },
        )

    return score


@task
def holistic_single_mutation_evaluation() -> Task:
    """Evaluate three clean and nine single-mutation cases through one protocol."""
    manifest = _load_manifest()
    protocol = manifest["evaluator_protocol"]
    return Task(
        dataset=[_benchmark_sample(case, protocol) for case in manifest["cases"]],
        solver=generate(),
        scorer=holistic_single_mutation_scorer(),
        config=GenerateConfig(
            temperature=GENERATION_SETTINGS["temperature"],
            response_schema=EVALUATOR_RESPONSE_SCHEMA,
        ),
    )
