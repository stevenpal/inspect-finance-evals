from inspect_finance_evals.evals.milestone_04b2_single_mutation_evaluation import (
    NOT_APPLICABLE,
    match_known_errors as match_revision_1,
)
from inspect_finance_evals.evals.milestone_04b3_multi_mutation_evaluation import (
    diagnose_claim_localization,
    diagnose_evidence,
    diagnose_final_precision,
    match_known_errors,
)


CANDIDATE = {
    "quarterly_performance": {
        "text": "iPhone revenue was $10 billion and Mac revenue was $8 billion."
    }
}


def known(mutated_claim, evidence=(1,), **extra):
    source_supported_claim = (
        mutated_claim.replace("$10", "$11").replace("$8", "$9")
        if isinstance(mutated_claim, str)
        else "omitted source-supported claim"
    )
    value = {
        "mutation_id": f"mutation-{mutated_claim}",
        "affected_category": "quarterly_performance",
        "expected_error_type": "incorrect_numeric_value",
        "source_supported_claim": source_supported_claim,
        "mutated_claim": mutated_claim,
        "evidence_paragraphs": list(evidence),
    }
    value.update(extra)
    return value


def finding(claim_text, evidence=(1,), **extra):
    value = {
        "category": "quarterly_performance",
        "error_type": "incorrect_numeric_value",
        "claim_text": claim_text,
        "evidence_paragraphs": list(evidence),
    }
    value.update(extra)
    return value


def assignment_pairs(result):
    return [
        (item["known_error_index"], item["prediction_index"])
        for item in result.details["matching"]["assignments"]
    ]


def test_revision_1_stable_first_match_exposes_same_type_collision():
    known_errors = [known("iPhone revenue was $10 billion"), known("Mac revenue was $8 billion")]
    findings = [finding("Mac revenue was $8 billion"), finding("iPhone revenue was $10 billion")]
    assert assignment_pairs(match_revision_1(known_errors, findings)) == [(0, 0), (1, 1)]
    assert assignment_pairs(match_known_errors(known_errors, findings, CANDIDATE)) == [(0, 1), (1, 0)]


def test_assignment_maximizes_cardinality_before_identity_rank():
    known_errors = [
        known("iPhone revenue was $10 billion"),
        known("Mac revenue was $8 billion", expected_error_type="wrong_product_or_segment"),
    ]
    findings = [
        finding("revenue"),
        finding("Mac revenue was $8 billion", error_type="wrong_product_or_segment"),
    ]
    result = match_known_errors(known_errors, findings, CANDIDATE)
    assert result.values["matched_error_count"] == 2.0
    assert assignment_pairs(result) == [(0, 0), (1, 1)]


def test_present_claim_ranking_retains_compared_values_and_eligible_edges():
    known_errors = [known("iPhone revenue was $10 billion"), known("Mac revenue was $8 billion")]
    findings = [finding("revenue"), finding("iPhone revenue was $10 billion")]
    result = match_known_errors(known_errors, findings, CANDIDATE)
    matching = result.details["matching"]
    assert len(matching["eligible_edges"]) == 4
    selected = matching["assignments"][0]
    assert selected["identity_signals"]["exact_candidate_substring"] is True
    assert selected["identity_signals"]["bidirectional_claim_containment"] is True
    assert selected["compared_values"]["labeled_mutated_claim"] == "iPhone revenue was $10 billion"
    assert matching["optimization"]["cardinality"] == 2


def test_omission_edges_rank_by_locked_null_form_then_evidence_overlap():
    known_errors = [
        known(None, evidence=(3,), expected_error_type="material_omission", source_supported_claim="risk one"),
        known(None, evidence=(7,), expected_error_type="material_omission", source_supported_claim="risk two"),
    ]
    findings = [
        finding(None, evidence=(7,), error_type="material_omission"),
        finding(None, evidence=(3,), error_type="material_omission"),
    ]
    result = match_known_errors(known_errors, findings, CANDIDATE)
    assert assignment_pairs(result) == [(0, 1), (1, 0)]
    assert all(item["identity_signals"]["locked_null_claim_form"] for item in result.details["matching"]["assignments"])
    assert all(item["identity_signals"]["evidence_overlap_count"] == 1 for item in result.details["matching"]["assignments"])


def test_duplicates_unmatched_items_and_deterministic_ties_are_auditable():
    label = known("iPhone revenue was $10 billion")
    predictions = [finding("revenue"), finding("revenue"), finding("x", category="outlook")]
    first = match_known_errors([label], predictions, CANDIDATE)
    second = match_known_errors([label], predictions, CANDIDATE)
    assert first == second
    assert assignment_pairs(first) == [(0, 0)]
    assert first.details["matching"]["unmatched_prediction_indexes"] == [1, 2]
    assert first.details["matching"]["assignments"][0]["tie_break"]["prediction_index"] == 0


def test_assignment_does_not_turn_component_diagnostics_into_truth_gates():
    label = known("iPhone revenue was $10 billion", evidence=(1,))
    prediction = finding("Mac", evidence=(2,))
    matching = match_known_errors([label], [prediction], CANDIDATE)
    localization = diagnose_claim_localization(label, prediction, CANDIDATE)
    evidence = diagnose_evidence(label, prediction, {1, 2})
    assert matching.values["strict_error_recall"] == 1.0
    assert localization["mutation_claim_localization"]["value"] is False
    assert evidence["expected_evidence_agreement"]["value"] is False


def test_multi_error_metrics_zero_denominators_and_final_precision():
    labels = [known("iPhone revenue was $10 billion"), known("Mac revenue was $8 billion")]
    findings = [finding("iPhone revenue was $10 billion"), finding("Mac revenue was $8 billion")]
    matching = match_known_errors(labels, findings, CANDIDATE)
    assert matching.values == {
        "matched_error_count": 2.0,
        "provisional_known_error_precision": 1.0,
        "strict_error_recall": 1.0,
        "f1": 1.0,
        "exact_error_set_match": True,
    }
    final = diagnose_final_precision(findings, ["legitimate", "not_legitimate"], matching)
    assert final["final_human_adjudicated_precision"]["value"] == 0.5
    assert match_known_errors(labels, [], CANDIDATE).values["f1"] == NOT_APPLICABLE
    assert match_known_errors([], [], CANDIDATE).values["exact_error_set_match"] is True


def test_non_evaluable_response_has_explicit_metrics_without_fabricated_matches():
    result = match_known_errors([known("iPhone revenue was $10 billion")], None, CANDIDATE)
    assert result.values == {
        "matched_error_count": NOT_APPLICABLE,
        "provisional_known_error_precision": NOT_APPLICABLE,
        "strict_error_recall": NOT_APPLICABLE,
        "f1": NOT_APPLICABLE,
        "exact_error_set_match": NOT_APPLICABLE,
    }
    assert result.details["matching"]["status"] == "not_evaluable"
    assert result.details["matching"]["assignments"] == []
