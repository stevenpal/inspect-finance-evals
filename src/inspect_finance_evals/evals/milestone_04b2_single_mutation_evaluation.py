"""Pure matching and layered diagnostics for milestone 4B.2."""

from dataclasses import dataclass
from typing import Any, Literal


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
