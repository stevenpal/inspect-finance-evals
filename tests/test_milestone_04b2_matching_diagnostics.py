from inspect_finance_evals.evals.milestone_04b2_single_mutation_evaluation import (
    NOT_APPLICABLE,
    diagnose_claim_localization,
    diagnose_evidence,
    diagnose_final_precision,
    match_known_errors,
)


def known(category="quarterly_performance", error_type="incorrect_numeric_value", **extra):
    value = {
        "affected_category": category,
        "expected_error_type": error_type,
        "source_supported_claim": "revenue was $11 billion",
        "mutated_claim": "revenue was $10 billion",
        "evidence_paragraphs": [1],
    }
    value.update(extra)
    return value


def finding(category="quarterly_performance", error_type="incorrect_numeric_value", **extra):
    value = {
        "category": category,
        "error_type": error_type,
        "claim_text": "revenue was $10 billion",
        "evidence_paragraphs": [1],
    }
    value.update(extra)
    return value


def test_correct_match_retains_assignment_values_formulas_and_components():
    result = match_known_errors([known()], [finding()])
    assert result.values == {
        "matched_error_count": 1.0,
        "provisional_known_error_precision": 1.0,
        "strict_error_recall": 1.0,
        "f1": 1.0,
        "exact_error_set_match": True,
    }
    assignment = result.details["matching"]["assignments"][0]
    assert assignment["expected"] == assignment["predicted"] == {
        "category": "quarterly_performance",
        "error_type": "incorrect_numeric_value",
    }
    assert assignment["rule"] == "category_and_error_type_equality"
    assert result.details["provisional_known_error_precision"]["formula"] == "matched_predictions / all_predictions"
    assert result.details["strict_error_recall"]["formula"] == "matched_known_errors / all_known_errors"
    assert result.details["f1"]["formula"].startswith("2 * precision")


def test_wrong_category_and_wrong_type_leave_both_sides_unmatched():
    for prediction in [finding(category="outlook"), finding(error_type="wrong_company")]:
        result = match_known_errors([known()], [prediction])
        assert result.values["provisional_known_error_precision"] == 0.0
        assert result.values["strict_error_recall"] == 0.0
        assert result.values["exact_error_set_match"] is False
        assert result.details["matching"]["unmatched_known_errors"] == [known()]
        assert result.details["matching"]["unmatched_predictions"] == [prediction]


def test_duplicate_predictions_match_once_and_remain_visible():
    duplicate = finding(claim_text="revenue")
    result = match_known_errors([known()], [finding(), duplicate])
    assert result.values["matched_error_count"] == 1.0
    assert result.values["provisional_known_error_precision"] == 0.5
    assert result.values["strict_error_recall"] == 1.0
    assert result.details["matching"]["unmatched_prediction_indexes"] == [1]
    assert result.details["matching"]["unmatched_predictions"] == [duplicate]


def test_unmatched_known_errors_predictions_and_empty_denominators_are_explicit():
    no_predictions = match_known_errors([known()], [])
    assert no_predictions.values["provisional_known_error_precision"] == NOT_APPLICABLE
    assert no_predictions.values["strict_error_recall"] == 0.0
    assert no_predictions.values["f1"] == NOT_APPLICABLE
    no_known = match_known_errors([], [finding()])
    assert no_known.values["provisional_known_error_precision"] == 0.0
    assert no_known.values["strict_error_recall"] == NOT_APPLICABLE
    assert no_known.values["f1"] == NOT_APPLICABLE
    empty = match_known_errors([], [])
    assert empty.values["exact_error_set_match"] is True
    assert empty.details["exact_error_set_match"]["unmatched_prediction_count"] == 0


def test_multi_label_assignments_are_deterministic_and_one_to_one():
    known_errors = [known(), known("outlook", "guidance_as_achieved")]
    predictions = [
        finding("outlook", "guidance_as_achieved"),
        finding(),
        finding(),
    ]
    first = match_known_errors(known_errors, predictions)
    second = match_known_errors(known_errors, predictions)
    assert first == second
    assert [(a["known_error_index"], a["prediction_index"]) for a in first.details["matching"]["assignments"]] == [(0, 1), (1, 0)]
    assert first.details["matching"]["unmatched_prediction_indexes"] == [2]


CANDIDATE = {"quarterly_performance": {"text": "Apple revenue was $10 billion."}}


def test_present_claim_localization_retains_exact_substring_and_bidirectional_comparisons():
    narrow = diagnose_claim_localization(known(), finding(claim_text="revenue"), CANDIDATE)
    assert narrow["exact_candidate_substring"]["value"] is True
    assert narrow["mutation_claim_localization"]["value"] is True
    assert narrow["mutation_claim_localization"]["rule"] == "bidirectional_string_containment"
    broad = diagnose_claim_localization(known(), finding(claim_text="Apple revenue was $10 billion."), CANDIDATE)
    assert broad["mutation_claim_localization"]["value"] is True


def test_failed_localization_does_not_erase_strict_match():
    prediction = finding(claim_text="Apple")
    matching = match_known_errors([known()], [prediction])
    localization = diagnose_claim_localization(known(), prediction, CANDIDATE)
    assert matching.values["strict_error_recall"] == 1.0
    assert localization["exact_candidate_substring"]["value"] is True
    assert localization["mutation_claim_localization"]["value"] is False
    assert localization["mutation_claim_localization"]["predicted_claim_text"] == "Apple"


def test_omission_localization_uses_null_form_and_retains_omitted_claim():
    label = known("risk_or_uncertainty", "material_omission", mutated_claim=None)
    prediction = finding("risk_or_uncertainty", "material_omission", claim_text=None)
    result = diagnose_claim_localization(label, prediction, {"risk_or_uncertainty": {"text": "FX is a risk."}})
    assert result["exact_candidate_substring"]["value"] is True
    assert result["mutation_claim_localization"] == {
        "rule": "material_omission_requires_null_claim_text",
        "predicted_claim_text": None,
        "labeled_omitted_claim": "revenue was $11 billion",
        "value": True,
    }


def test_evidence_availability_and_annotation_agreement_are_independent():
    label = known(evidence_paragraphs=[1, 2])
    hit = diagnose_evidence(label, finding(evidence_paragraphs=[2, 3]), {1: "a", 2: "b", 3: "c"})
    assert hit["evidence_references_valid"]["value"] is True
    assert hit["expected_evidence_agreement"]["overlap"] == [2]
    assert hit["expected_evidence_agreement"]["non_overlap"] == [3]
    available_non_annotation = diagnose_evidence(label, finding(evidence_paragraphs=[3]), {1, 2, 3})
    assert available_non_annotation["evidence_references_valid"]["value"] is True
    assert available_non_annotation["expected_evidence_agreement"]["value"] is False
    assert available_non_annotation["expected_evidence_agreement"]["semantic_validity"] == "pending_human_adjudication"
    unavailable = diagnose_evidence(label, finding(evidence_paragraphs=[99]), {1, 2, 3})
    assert unavailable["evidence_references_valid"]["value"] is False
    assert unavailable["evidence_references_valid"]["unavailable_paragraphs"] == [99]


def test_final_precision_is_distinct_and_legitimate_unexpected_finding_gets_no_recall_credit():
    predictions = [finding(), finding(category="outlook", error_type="unsupported_causal_claim")]
    matching = match_known_errors([known()], predictions)
    pending = diagnose_final_precision(predictions, None, matching)
    assert pending["final_human_adjudicated_precision"]["status"] == "pending_human_adjudication"
    assert "false_positive" not in str(pending).lower()
    adjudicated = diagnose_final_precision(predictions, ["legitimate", "legitimate"], matching)
    assert adjudicated["provisional_known_error_precision"]["value"] == 0.5
    assert adjudicated["final_human_adjudicated_precision"]["value"] == 1.0
    unexpected = adjudicated["finding_adjudications"][1]
    assert unexpected["adjudication"] == "legitimate"
    assert unexpected["known_error_match"] is False
    assert unexpected["intended_mutation_recall_credit"] is False
    assert "false_positive" not in str(adjudicated).lower()
