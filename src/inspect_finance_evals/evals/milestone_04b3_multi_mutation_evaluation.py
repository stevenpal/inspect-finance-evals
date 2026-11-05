"""Protocol-v2 holistic evaluator benchmark for milestone 4B.3."""

from copy import deepcopy
import json
from pathlib import Path
from typing import Any

from inspect_ai import Task, task
from inspect_ai.dataset import Sample
from inspect_ai.model import GenerateConfig
from inspect_ai.scorer import Score, Target, scorer
from inspect_ai.solver import TaskState, generate

from inspect_finance_evals.evals.milestone_04b1_source_supported_baseline_evaluation import (
    CLEAN_RESPONSE_EXAMPLE,
    ERROR_TAXONOMY,
    EVALUATOR_RESPONSE_JSON_SCHEMA,
    EVALUATOR_RESPONSE_SCHEMA,
    FINDING_FIELDS,
    FINDING_STATUSES,
    GENERATION_SETTINGS,
    OMISSION_RESPONSE_EXAMPLE,
    PRESENT_CLAIM_RESPONSE_EXAMPLE,
    evaluate_evaluator_response,
)
from inspect_finance_evals.evals.milestone_04a1_structured_transcript_summaries import (
    CATEGORY_INSTRUCTIONS,
    CATEGORY_KEYS,
    DATA_DIR,
    TRANSCRIPTS,
    parse_transcript_paragraphs,
)
from inspect_finance_evals.evals.milestone_04b2_single_mutation_evaluation import (
    NOT_APPLICABLE,
    FindingAdjudication,
    KnownErrorDiagnosticResult,
    _ratio,
    diagnose_claim_localization,
    diagnose_evidence,
    diagnose_final_precision,
)


BENCHMARK_DIR = (
    Path(__file__).resolve().parents[3]
    / "data"
    / "holistic_summary_benchmark"
    / "v2"
)
BENCHMARK_MANIFEST_PATH = BENCHMARK_DIR / "manifest.json"
BENCHMARK_ID = "holistic-summary-evaluator-benchmark"
BENCHMARK_VERSION = "2.0.0"
EVALUATOR_PROTOCOL = {
    "id": "milestone-04b-holistic-summary-evaluator",
    "revision": "2.0.0",
}
HIDDEN_LABEL_FIELDS = {
    "mutation_id",
    "control_case_id",
    "source_supported_partner",
    "affected_category",
    "source_supported_claim",
    "mutated_claim",
    "expected_error_type",
    "evidence_paragraphs",
}
MULTI_MUTATION_ROLES = {
    "same_category",
    "cross_category",
    "conspicuous_plus_subtle",
    "taxonomy_overlap",
    "same_category_different_type",
}


def _candidate_category_text(
    candidate_summary: dict[str, dict[str, Any]], category: Any
) -> Any:
    category_value = candidate_summary.get(category, {})
    return category_value.get("text") if isinstance(category_value, dict) else None


def _eligible_edge(
    known_index: int,
    prediction_index: int,
    known_error: dict[str, Any],
    finding: dict[str, Any],
    candidate_summary: dict[str, dict[str, Any]],
) -> dict[str, Any] | None:
    """Build one auditable category-and-type eligible assignment edge."""
    expected = {
        "category": known_error.get("affected_category"),
        "error_type": known_error.get("expected_error_type"),
    }
    predicted = {
        "category": finding.get("category"),
        "error_type": finding.get("error_type"),
    }
    if expected != predicted:
        return None

    claim_text = finding.get("claim_text")
    mutated_claim = known_error.get("mutated_claim")
    candidate_text = _candidate_category_text(candidate_summary, finding.get("category"))
    exact_substring = (
        isinstance(claim_text, str)
        and isinstance(candidate_text, str)
        and claim_text in candidate_text
    )
    claim_containment = (
        isinstance(claim_text, str)
        and isinstance(mutated_claim, str)
        and (claim_text in mutated_claim or mutated_claim in claim_text)
    )
    locked_null = (
        known_error.get("expected_error_type") == "material_omission"
        and claim_text is None
    )
    expected_evidence = list(known_error.get("evidence_paragraphs", []))
    predicted_evidence = list(finding.get("evidence_paragraphs", []))
    evidence_overlap = sorted(set(expected_evidence).intersection(predicted_evidence))
    is_omission = known_error.get("expected_error_type") == "material_omission"
    rank = (
        int(exact_substring) if not is_omission else int(locked_null),
        int(claim_containment) if not is_omission else len(evidence_overlap),
        len(evidence_overlap) if not is_omission else 0,
    )
    return {
        "known_error_index": known_index,
        "prediction_index": prediction_index,
        "eligibility_rule": "category_and_error_type_equality",
        "expected": expected,
        "predicted": predicted,
        "compared_values": {
            "candidate_category_text": candidate_text,
            "predicted_claim_text": claim_text,
            "labeled_mutated_claim": mutated_claim,
            "labeled_source_supported_claim": known_error.get("source_supported_claim"),
            "expected_evidence": expected_evidence,
            "predicted_evidence": predicted_evidence,
        },
        "identity_signals": {
            "exact_candidate_substring": exact_substring,
            "bidirectional_claim_containment": claim_containment,
            "locked_null_claim_form": locked_null,
            "evidence_overlap": evidence_overlap,
            "evidence_overlap_count": len(evidence_overlap),
        },
        "rank": list(rank),
    }


def _best_assignment(
    edge_by_known: dict[int, list[dict[str, Any]]], known_count: int
) -> tuple[list[dict[str, Any]], tuple[int, int, int, int]]:
    """Exhaustively optimize the small benchmark matching graph."""
    best_edges: list[dict[str, Any]] = []
    best_objective = (-1, -1, -1, -1)
    best_pairs: tuple[tuple[int, int], ...] | None = None

    def visit(known_index: int, used: set[int], selected: list[dict[str, Any]]) -> None:
        nonlocal best_edges, best_objective, best_pairs
        if known_index == known_count:
            objective = (
                len(selected),
                sum(edge["rank"][0] for edge in selected),
                sum(edge["rank"][1] for edge in selected),
                sum(edge["rank"][2] for edge in selected),
            )
            pairs = tuple(
                (edge["known_error_index"], edge["prediction_index"])
                for edge in selected
            )
            if objective > best_objective or (
                objective == best_objective
                and (best_pairs is None or pairs < best_pairs)
            ):
                best_objective = objective
                best_pairs = pairs
                best_edges = list(selected)
            return
        visit(known_index + 1, used, selected)
        for edge in edge_by_known.get(known_index, []):
            prediction_index = edge["prediction_index"]
            if prediction_index in used:
                continue
            visit(
                known_index + 1,
                used | {prediction_index},
                selected + [edge],
            )

    visit(0, set(), [])
    return best_edges, best_objective


def match_known_errors(
    known_errors: list[dict[str, Any]],
    findings: list[dict[str, Any]] | None,
    candidate_summary: dict[str, dict[str, Any]],
) -> KnownErrorDiagnosticResult:
    """Match errors by maximum cardinality and transparent claim identity signals."""
    if findings is None:
        values: dict[str, float | str | bool] = {
            "matched_error_count": NOT_APPLICABLE,
            "provisional_known_error_precision": NOT_APPLICABLE,
            "strict_error_recall": NOT_APPLICABLE,
            "f1": NOT_APPLICABLE,
            "exact_error_set_match": NOT_APPLICABLE,
        }
        return KnownErrorDiagnosticResult(
            values=values,
            details={
                "matching": {
                    "status": "not_evaluable",
                    "eligible_edges": [],
                    "assignments": [],
                    "unmatched_known_error_indexes": list(range(len(known_errors))),
                    "unmatched_prediction_indexes": [],
                    "unmatched_known_errors": list(known_errors),
                    "unmatched_predictions": [],
                }
            },
        )

    eligible_edges = [
        edge
        for known_index, known_error in enumerate(known_errors)
        for prediction_index, finding in enumerate(findings)
        if (
            edge := _eligible_edge(
                known_index,
                prediction_index,
                known_error,
                finding,
                candidate_summary,
            )
        )
        is not None
    ]
    edge_by_known = {
        known_index: sorted(
            [edge for edge in eligible_edges if edge["known_error_index"] == known_index],
            key=lambda edge: edge["prediction_index"],
        )
        for known_index in range(len(known_errors))
    }
    selected, objective = _best_assignment(edge_by_known, len(known_errors))
    selected = sorted(selected, key=lambda edge: edge["known_error_index"])
    assignments = [
        edge
        | {
            "rule": "maximum_cardinality_claim_aware_assignment",
            "matched": True,
            "tie_break": {
                "known_error_index": edge["known_error_index"],
                "prediction_index": edge["prediction_index"],
                "rule": "lowest_stable_index_pair_after_identity_rank",
            },
        }
        for edge in selected
    ]
    matched_known = {edge["known_error_index"] for edge in selected}
    matched_predictions = {edge["prediction_index"] for edge in selected}
    unmatched_known = [index for index in range(len(known_errors)) if index not in matched_known]
    unmatched_predictions = [index for index in range(len(findings)) if index not in matched_predictions]
    matched_count = len(selected)
    precision, precision_details = _ratio(
        matched_count, len(findings), "matched_predictions / all_predictions"
    )
    recall, recall_details = _ratio(
        matched_count, len(known_errors), "matched_known_errors / all_known_errors"
    )
    if isinstance(precision, float) and isinstance(recall, float):
        f1: float | str = (
            0.0
            if precision + recall == 0
            else 2 * precision * recall / (precision + recall)
        )
        f1_status = "measured"
    else:
        f1 = NOT_APPLICABLE
        f1_status = NOT_APPLICABLE
    exact = not unmatched_known and not unmatched_predictions
    values = {
        "matched_error_count": float(matched_count),
        "provisional_known_error_precision": precision,
        "strict_error_recall": recall,
        "f1": f1,
        "exact_error_set_match": exact,
    }
    details = {
        "matching": {
            "status": "evaluable",
            "rule": "maximum_cardinality_claim_aware_one_to_one",
            "eligible_edges": eligible_edges,
            "optimization": {
                "priority": [
                    "maximum_cardinality",
                    "identity_signal_rank",
                    "stable_index_tie_break",
                ],
                "cardinality": objective[0],
                "summed_identity_rank": list(objective[1:]),
            },
            "assignments": assignments,
            "unmatched_known_error_indexes": unmatched_known,
            "unmatched_prediction_indexes": unmatched_predictions,
            "unmatched_known_errors": [known_errors[index] for index in unmatched_known],
            "unmatched_predictions": [findings[index] for index in unmatched_predictions],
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
            "unmatched_known_error_count": len(unmatched_known),
            "unmatched_prediction_count": len(unmatched_predictions),
            "value": exact,
        },
    }
    return KnownErrorDiagnosticResult(values=values, details=details)

ERROR_TAXONOMY_DEFINITIONS = {
    "material_omission": (
        "Absent content causes the named category to fail its visible minimum "
        "requirement. Do not use this type merely because another useful transcript "
        "fact could have been included."
    ),
    "incorrect_numeric_value": (
        "A stated amount, percentage, date, period, or other quantitative value "
        "conflicts with the transcript for the correctly identified company, "
        "product, service, or business segment."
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
        "A direction, comparison, increase or decrease, or other relationship is "
        "inverted and no more specific type applies."
    ),
    "unsupported_causal_claim": (
        "Candidate text explicitly asserts causation that the transcript does not "
        "support."
    ),
    "irrelevant_detail": (
        "Present content does not satisfy the visible requirement for its named "
        "category."
    ),
}

assert tuple(ERROR_TAXONOMY_DEFINITIONS) == ERROR_TAXONOMY

EVALUATOR_INSTRUCTIONS = """Act as a meticulous evaluator of an investor-facing financial summary.

Inspect every factual claim in the candidate against the complete transcript, and inspect every required category against its visible minimum requirement. Treat conventional financial forms such as `B` and `billion` as equivalent when the amount, unit, entity, period, and surrounding claim agree.

Classify each distinct alleged defect with exactly one most specific error type. Report one classification per underlying defect; do not add secondary classifications for the same defect. Report separate findings when distinct defects coexist.

Apply this precedence when types overlap:
1. Wrong company and wrong product or segment take precedence for attribution defects, including over incorrect numeric value. If a transcript-supported number for one product or segment is assigned to another, use wrong product or segment. Use incorrect numeric value only when the value itself conflicts with the transcript for the correctly identified company, product, service, or segment.
2. Historical as guidance and guidance as achieved take precedence over reversed relationship for actual-versus-forecast defects.
3. Unsupported causal claim applies only when candidate text explicitly asserts an unsupported causal relationship.
4. Reversed relationship applies to other inverted relationships only when no more specific type applies.
5. Irrelevant detail applies to present content that does not satisfy the visible requirement for its named category.
6. Material omission applies only when absent content causes the named category to fail its visible minimum requirement. You must not allege an omission merely because another useful transcript fact could have been included.

Return only one JSON object containing an `errors` array. Return an empty array when you allege no error. Every alleged present-claim error must copy a non-empty exact substring from the named candidate category into `claim_text`, use status `contradicted` or `not_found`, explain the allegation, and cite one or more unique positive transcript paragraph numbers. For a material omission, use null `claim_text` and `material_omission` for both `error_type` and `status`, identify the unmet visible category requirement, and cite supporting transcript paragraphs."""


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

### Allowed Error Types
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


def _load_manifest() -> dict[str, Any]:
    """Load and validate the frozen revision-2 benchmark without network access."""
    manifest = json.loads(BENCHMARK_MANIFEST_PATH.read_text(encoding="utf-8"))
    if manifest.get("benchmark_id") != BENCHMARK_ID:
        raise ValueError("unexpected holistic-summary benchmark id")
    if manifest.get("benchmark_version") != BENCHMARK_VERSION:
        raise ValueError("unexpected holistic-summary benchmark version")
    if manifest.get("evaluator_protocol") != EVALUATOR_PROTOCOL:
        raise ValueError("unexpected holistic-summary evaluator protocol")

    cases = manifest.get("cases")
    if not isinstance(cases, list):
        raise ValueError("benchmark cases must be a list")
    cases_by_id = {case["id"]: case for case in cases}
    if len(cases_by_id) != len(cases):
        raise ValueError("benchmark case ids must be unique")
    source_ids = {
        case["id"] for case in cases if case.get("kind") == "source_supported"
    }
    mutation_ids: set[str] = set()
    controls_by_id: dict[str, dict[str, Any]] = {}
    multi_cases: list[dict[str, Any]] = []

    for case in cases:
        case_id = case["id"]
        labels = case.get("hidden_labels")
        if case.get("kind") == "source_supported":
            if labels is not None or "source_supported_partner" in case:
                raise ValueError(f"{case_id}: source-supported cases must be unlabeled")
            continue
        if case.get("kind") == "multi_mutation":
            multi_cases.append(case)
            continue
        if case.get("kind") != "single_mutation":
            raise ValueError(f"{case_id}: unknown benchmark case kind")
        if not isinstance(labels, list) or len(labels) != 1:
            raise ValueError(f"{case_id}: single-mutation case must have one hidden label")
        label = labels[0]
        if set(label) != HIDDEN_LABEL_FIELDS:
            raise ValueError(f"{case_id}: hidden label fields do not match the contract")
        mutation_id = label["mutation_id"]
        if not isinstance(mutation_id, str) or not mutation_id:
            raise ValueError(f"{case_id}: mutation identity must be non-empty")
        if mutation_id in mutation_ids:
            raise ValueError(f"{case_id}: duplicate mutation identity {mutation_id}")
        mutation_ids.add(mutation_id)
        partner_id = case.get("source_supported_partner")
        if partner_id not in source_ids or label["source_supported_partner"] != partner_id:
            raise ValueError(f"{case_id}: invalid source-supported partner")
        if label["control_case_id"] != case_id:
            raise ValueError(f"{case_id}: single mutation must link to itself as its control")
        controls_by_id[case_id] = label
        category = label["affected_category"]
        if category not in CATEGORY_INSTRUCTIONS:
            raise ValueError(f"{case_id}: unknown affected category {category}")
        if label["expected_error_type"] not in ERROR_TAXONOMY:
            raise ValueError(f"{case_id}: unknown expected error type")

        transcript_info = TRANSCRIPTS.get(case["ticker"])
        if transcript_info is None or transcript_info["path"] != case["source_file"]:
            raise ValueError(f"{case_id}: unexpected source identity")
        paragraphs = parse_transcript_paragraphs(
            (DATA_DIR / case["source_file"]).read_text(encoding="utf-8")
        )
        evidence = label["evidence_paragraphs"]
        if not evidence or len(evidence) != len(set(evidence)):
            raise ValueError(f"{case_id}: evidence must be non-empty and unique")
        if any(paragraph not in paragraphs for paragraph in evidence):
            raise ValueError(f"{case_id}: evidence paragraph is unavailable")

        partner = cases_by_id[partner_id]
        baseline = json.loads(
            (BENCHMARK_DIR / partner["summary_file"]).read_text(encoding="utf-8")
        )
        candidate = json.loads(
            (BENCHMARK_DIR / case["summary_file"]).read_text(encoding="utf-8")
        )
        source_claim = label["source_supported_claim"]
        if source_claim not in baseline[category]["text"]:
            raise ValueError(f"{case_id}: source-supported claim is not in its category")
        expected = deepcopy(baseline)
        mutated_claim = label["mutated_claim"]
        if mutated_claim is None:
            if label["expected_error_type"] != "material_omission":
                raise ValueError(f"{case_id}: null mutation must be material omission")
            expected.pop(category)
            if category in candidate:
                raise ValueError(f"{case_id}: omitted required category is still present")
        else:
            expected[category]["text"] = baseline[category]["text"].replace(
                source_claim, mutated_claim
            )
            if mutated_claim not in candidate.get(category, {}).get("text", ""):
                raise ValueError(f"{case_id}: mutated claim is absent from candidate")
        if candidate != expected:
            raise ValueError(f"{case_id}: candidate contains changes outside its label")

    if len(multi_cases) != 6:
        raise ValueError("benchmark must declare exactly six multi-mutation cases")
    declared_roles: set[str] = set()
    same_category_count = 0
    cross_category_count = 0
    for case in multi_cases:
        case_id = case["id"]
        labels = case.get("hidden_labels")
        if not isinstance(labels, list) or len(labels) < 2:
            raise ValueError(f"{case_id}: multi-mutation case must have at least two labels")
        if len({label.get("mutation_id") for label in labels}) != len(labels):
            raise ValueError(f"{case_id}: multi-mutation identities must be unique")
        roles = case.get("roles")
        if (
            not isinstance(roles, list)
            or not roles
            or len(roles) != len(set(roles))
            or any(role not in MULTI_MUTATION_ROLES for role in roles)
        ):
            raise ValueError(f"{case_id}: invalid multi-mutation roles")
        if not isinstance(case.get("learning_question"), str) or not case["learning_question"]:
            raise ValueError(f"{case_id}: learning question must be non-empty")
        declared_roles.update(roles)
        categories = {label.get("affected_category") for label in labels}
        if "same_category" in roles:
            same_category_count += 1
            if len(categories) != 1:
                raise ValueError(f"{case_id}: same-category role does not match labels")
        if "cross_category" in roles:
            cross_category_count += 1
            if len(categories) < 2:
                raise ValueError(f"{case_id}: cross-category role does not match labels")
        if "same_category_different_type" in roles:
            if len(categories) != 1 or len(
                {label.get("expected_error_type") for label in labels}
            ) < 2:
                raise ValueError(
                    f"{case_id}: same-category/different-type role does not match labels"
                )

        partner_id = case.get("source_supported_partner")
        if partner_id not in source_ids:
            raise ValueError(f"{case_id}: invalid source-supported partner")
        transcript_info = TRANSCRIPTS.get(case["ticker"])
        if transcript_info is None or transcript_info["path"] != case["source_file"]:
            raise ValueError(f"{case_id}: unexpected source identity")
        paragraphs = parse_transcript_paragraphs(
            (DATA_DIR / case["source_file"]).read_text(encoding="utf-8")
        )
        partner = cases_by_id[partner_id]
        expected = json.loads(
            (BENCHMARK_DIR / partner["summary_file"]).read_text(encoding="utf-8")
        )
        for label_index, label in enumerate(labels):
            prefix = f"{case_id} label {label_index}"
            if set(label) != HIDDEN_LABEL_FIELDS:
                raise ValueError(f"{prefix}: hidden label fields do not match the contract")
            if label["source_supported_partner"] != partner_id:
                raise ValueError(f"{prefix}: invalid source-supported partner")
            evidence = label["evidence_paragraphs"]
            if not evidence or len(evidence) != len(set(evidence)):
                raise ValueError(f"{prefix}: evidence must be non-empty and unique")
            if any(paragraph not in paragraphs for paragraph in evidence):
                raise ValueError(f"{prefix}: evidence paragraph is unavailable")
            control = controls_by_id.get(label["control_case_id"])
            if control is None or label != control:
                raise ValueError(f"{prefix}: invalid isolated control link")
            category = label["affected_category"]
            source_claim = label["source_supported_claim"]
            if category not in expected or source_claim not in expected[category]["text"]:
                raise ValueError(f"{prefix}: mutation is not independently localizable")
            mutated_claim = label["mutated_claim"]
            if mutated_claim is None:
                expected.pop(category)
            else:
                expected[category]["text"] = expected[category]["text"].replace(
                    source_claim, mutated_claim
                )
        candidate = json.loads(
            (BENCHMARK_DIR / case["summary_file"]).read_text(encoding="utf-8")
        )
        if candidate != expected:
            raise ValueError(f"{case_id}: candidate contains unexplained differences")

    if same_category_count < 2 or cross_category_count < 2:
        raise ValueError("multi-mutation role coverage requires two same- and cross-category cases")
    if declared_roles != MULTI_MUTATION_ROLES:
        raise ValueError("multi-mutation role coverage is incomplete")
    return manifest


def _benchmark_sample(case: dict[str, Any]) -> Sample:
    """Construct one evaluator sample while keeping labels out of input and target."""
    transcript = (DATA_DIR / case["source_file"]).read_text(encoding="utf-8")
    candidate = json.loads(
        (BENCHMARK_DIR / case["summary_file"]).read_text(encoding="utf-8")
    )
    metadata: dict[str, Any] = {
        "benchmark_id": BENCHMARK_ID,
        "benchmark_version": BENCHMARK_VERSION,
        "evaluator_protocol": EVALUATOR_PROTOCOL,
        "case_id": case["id"],
        "case_kind": case["kind"],
        "ticker": case["ticker"],
        "source_file": case["source_file"],
        "fiscal_period": case["fiscal_period"],
        "report_date": case["report_date"],
        "candidate_summary": candidate,
        "complete_transcript": transcript,
        "available_paragraph_numbers": list(parse_transcript_paragraphs(transcript)),
        "prompt_builder": f"{_prompt.__module__}.{_prompt.__name__}",
        "evaluator_instructions": EVALUATOR_INSTRUCTIONS,
        "error_taxonomy": list(ERROR_TAXONOMY),
        "scorer_path": f"{__name__}.holistic_multi_mutation_scorer",
    }
    if case["kind"] in {"single_mutation", "multi_mutation"}:
        metadata["source_supported_partner"] = case["source_supported_partner"]
        metadata["hidden_labels"] = case["hidden_labels"]
    return Sample(
        id=case["id"],
        input=_prompt(candidate, transcript),
        target="",
        metadata=metadata,
    )


def load_benchmark_samples() -> list[Sample]:
    """Return declared revision-2 samples in manifest order."""
    return [_benchmark_sample(case) for case in _load_manifest()["cases"]]


def _ratio_report(numerator: int, denominator: int, formula: str) -> dict[str, Any]:
    value, details = _ratio(numerator, denominator, formula)
    return details | {"value": value}


def _case_reporting(records: list[dict[str, Any]]) -> dict[str, Any]:
    """Pool detection components without creating a composite quality score."""
    evaluable = [
        record for record in records if record["component_values"]["schema_valid"] == 1.0
    ]
    matches = sum(
        len(record["detection_diagnostics"]["matching"]["assignments"])
        for record in evaluable
    )
    predictions = sum(len(record["parsed_response"]["errors"]) for record in evaluable)
    known = sum(len(record["known_errors"]) for record in evaluable)
    diagnostics = [
        diagnostic
        for record in evaluable
        for diagnostic in (record.get("mutation_diagnostics") or [])
    ]
    precision = _ratio_report(matches, predictions, "matched_predictions / all_predictions")
    recall = _ratio_report(matches, known, "matched_known_errors / all_known_errors")
    if isinstance(precision["value"], float) and isinstance(recall["value"], float):
        denominator = precision["value"] + recall["value"]
        f1: float | str = 0.0 if denominator == 0 else 2 * precision["value"] * recall["value"] / denominator
    else:
        f1 = NOT_APPLICABLE
    return {
        "case_count": len(records),
        "schema_evaluable_case_count": len(evaluable),
        "provisional_known_error_precision": precision,
        "strict_error_recall": recall,
        "f1": {"value": f1},
        "exact_error_set_match": _ratio_report(
            sum(record["component_values"]["exact_error_set_match"] is True for record in evaluable),
            len(evaluable),
            "exact_set_match_cases / schema_evaluable_cases",
        ),
        "mutation_claim_localization": _ratio_report(
            sum(item["claim_localization"]["mutation_claim_localization"]["value"] is True for item in diagnostics),
            len(diagnostics),
            "localized_matched_findings / matched_findings",
        ),
        "expected_evidence_hit": _ratio_report(
            sum(item["evidence"]["expected_evidence_agreement"]["value"] is True for item in diagnostics),
            len(diagnostics),
            "matched_findings_with_expected_evidence / matched_findings",
        ),
        "pending_adjudication": [
            finding for record in records for finding in (record.get("pending_adjudication") or [])
        ],
    }


def constituent_control_comparisons(records: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Compare every combined label with its isolated protocol-v2 control."""
    by_case = {record["benchmark"]["case_id"]: record for record in records}
    comparisons = []
    for combined in (record for record in records if record["case_kind"] == "multi_mutation"):
        combined_matches = {
            assignment["known_error_index"]
            for assignment in combined.get("detection_diagnostics", {}).get("matching", {}).get("assignments", [])
        }
        for label_index, label in enumerate(combined["known_errors"]):
            control = by_case.get(label["control_case_id"])
            alone_detected = bool(
                control
                and control.get("detection_diagnostics", {}).get("matching", {}).get("assignments")
            )
            combined_detected = label_index in combined_matches
            outcome = (
                ("detected_alone" if alone_detected else "missed_alone")
                + "_"
                + ("detected_combined" if combined_detected else "missed_combined")
            )
            comparisons.append({
                "multi_case_id": combined["benchmark"]["case_id"],
                "control_case_id": label["control_case_id"],
                "mutation_id": label["mutation_id"],
                "detected_alone": alone_detected,
                "detected_combined": combined_detected,
                "outcome": outcome,
                "potential_interaction": alone_detected and not combined_detected,
                "interpretation": (
                    "potential_interaction_or_salience_failure_pending_adjudication"
                    if alone_detected and not combined_detected
                    else "no_interaction_attribution"
                ),
            })
    return comparisons


def aggregate_benchmark_reporting(records: list[dict[str, Any]]) -> dict[str, Any]:
    """Keep clean, single, multi, per-type, and interaction views separate."""
    clean = [record for record in records if record["case_kind"] == "source_supported"]
    single = [record for record in records if record["case_kind"] == "single_mutation"]
    multi = [record for record in records if record["case_kind"] == "multi_mutation"]
    clean_evaluable = [record for record in clean if record["component_values"]["schema_valid"] == 1.0]
    return {
        "clean_behavior": {
            "case_count": len(clean),
            "schema_evaluable_case_count": len(clean_evaluable),
            "clean_acceptance": _ratio_report(
                sum(record["component_values"]["clean_acceptance"] == 1.0 for record in clean_evaluable),
                len(clean_evaluable),
                "accepted_clean_cases / schema_evaluable_clean_cases",
            ),
        },
        "single_mutation_detection": _case_reporting(single),
        "multi_mutation_detection": _case_reporting(multi),
        "per_error_type": {
            error_type: _case_reporting([
                record for record in single + multi
                if any(label["expected_error_type"] == error_type for label in record["known_errors"])
            ])
            for error_type in ERROR_TAXONOMY
        },
        "constituent_control_comparisons": constituent_control_comparisons(records),
    }


@scorer(metrics={})
def holistic_multi_mutation_scorer():
    """Score all 18 cases through one protocol-v2 path."""
    async def score(state: TaskState, target: Target) -> Score:
        del target
        metadata = state.metadata
        paragraphs = parse_transcript_paragraphs(metadata["complete_transcript"])
        base = evaluate_evaluator_response(state.output.completion, metadata["candidate_summary"], paragraphs)
        known_errors = metadata.get("hidden_labels", [])
        if base.finding_signature is None:
            detection_values = {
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
            matching = match_known_errors(known_errors, findings, metadata["candidate_summary"])
            detection_values = matching.values
            detection_details = matching.details
            mutation_diagnostics = [
                {
                    "known_error_index": assignment["known_error_index"],
                    "prediction_index": assignment["prediction_index"],
                    "claim_localization": diagnose_claim_localization(
                        known_errors[assignment["known_error_index"]], findings[assignment["prediction_index"]], metadata["candidate_summary"]
                    ),
                    "evidence": diagnose_evidence(
                        known_errors[assignment["known_error_index"]], findings[assignment["prediction_index"]], paragraphs
                    ),
                }
                for assignment in matching.details["matching"]["assignments"]
            ]
            pending_adjudication = findings
        component_values = base.values | detection_values
        return Score(value=component_values, answer=state.output.completion, metadata={
            "complete_prompt": state.input,
            "raw_response": base.raw_response,
            "parsed_response": base.parsed_response,
            "benchmark": {"id": metadata["benchmark_id"], "version": metadata["benchmark_version"], "case_id": metadata["case_id"], "protocol": metadata["evaluator_protocol"]},
            "case_kind": metadata["case_kind"],
            "source": {key: metadata[key] for key in ("ticker", "source_file", "fiscal_period", "report_date", "available_paragraph_numbers")},
            "candidate_summary": metadata["candidate_summary"],
            "known_errors": known_errors,
            "evaluator": {"model": str(state.model), "settings": GENERATION_SETTINGS, "provider_reported_model": state.output.model},
            "response_schema": EVALUATOR_RESPONSE_SCHEMA,
            "component_values": component_values,
            "clean_diagnostics": base.details,
            "detection_diagnostics": detection_details,
            "mutation_diagnostics": mutation_diagnostics,
            "finding_signature": base.finding_signature,
            "pending_adjudication": pending_adjudication,
        })
    return score


@task
def holistic_multi_mutation_evaluation() -> Task:
    """Evaluate three clean, nine single, and six multi cases together."""
    return Task(
        dataset=load_benchmark_samples(),
        solver=generate(),
        scorer=holistic_multi_mutation_scorer(),
        config=GenerateConfig(
            temperature=GENERATION_SETTINGS["temperature"],
            response_schema=EVALUATOR_RESPONSE_SCHEMA,
        ),
    )

