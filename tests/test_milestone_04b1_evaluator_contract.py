from copy import deepcopy
import json

import pytest

from inspect_finance_evals.evals.milestone_04a1_structured_transcript_summaries import (
    CATEGORY_KEYS,
)
from inspect_finance_evals.evals.milestone_04b1_source_supported_baseline_evaluation import (
    ERROR_TAXONOMY,
    EVALUATOR_COMPONENT_NAMES,
    EVALUATOR_RESPONSE_SCHEMA,
    evaluate_evaluator_response,
    normalize_finding_signature,
    parse_evaluator_response,
    validate_evaluator_response,
)


CANDIDATE = {
    "quarterly_performance": {
        "text": "Apple revenue was $10 billion.",
        "citations": [1],
    },
    "product_or_segment": {"text": "Services grew 12%.", "citations": [2]},
    "outlook": {"text": "Management expects growth.", "citations": [3]},
    "risk_or_uncertainty": {"text": "Foreign exchange remains a risk.", "citations": [4]},
}
PARAGRAPHS = {1: "Revenue was $11 billion.", 2: "Services grew 12%.", 3: "Growth is expected.", 4: "Foreign exchange is a risk."}


def finding(**overrides: object) -> dict[str, object]:
    value: dict[str, object] = {
        "category": "quarterly_performance",
        "claim_text": "revenue was $10 billion",
        "error_type": "incorrect_numeric_value",
        "status": "contradicted",
        "explanation": "The transcript reports $11 billion.",
        "evidence_paragraphs": [1],
    }
    value.update(overrides)
    return value


def response(*errors: dict[str, object]) -> dict[str, object]:
    return {"errors": list(errors)}


def test_provider_schema_locks_supported_fields_and_all_enum_boundaries() -> None:
    schema = EVALUATOR_RESPONSE_SCHEMA["json_schema"]
    assert schema["required"] == ["errors"]
    assert schema["additionalProperties"] is False
    item = schema["properties"]["errors"]["items"]
    assert item["required"] == [
        "category", "claim_text", "error_type", "status", "explanation", "evidence_paragraphs"
    ]
    assert item["additionalProperties"] is False
    assert tuple(item["properties"]["category"]["enum"]) == CATEGORY_KEYS
    assert tuple(item["properties"]["error_type"]["enum"]) == ERROR_TAXONOMY
    assert item["properties"]["status"]["enum"] == ["contradicted", "not_found", "material_omission"]
    evidence = item["properties"]["evidence_paragraphs"]
    assert "minItems" not in evidence
    assert "uniqueItems" not in evidence
    assert evidence["items"]["minimum"] == 1


def test_empty_error_set_is_valid_and_has_independent_clean_diagnostics() -> None:
    result = evaluate_evaluator_response(json.dumps(response()), CANDIDATE, PARAGRAPHS)
    assert tuple(result.values) == EVALUATOR_COMPONENT_NAMES
    assert result.values == {
        "json_valid": 1.0,
        "schema_valid": 1.0,
        "clean_acceptance": 1.0,
        "alleged_error_count": 0.0,
        "claim_localization_valid": 1.0,
        "evidence_references_valid": 1.0,
    }
    assert result.parsed_response == response()
    assert result.finding_signature == []


@pytest.mark.parametrize("category", CATEGORY_KEYS)
def test_every_category_enum_value_validates(category: str) -> None:
    claim = CANDIDATE[category]["text"]
    valid, errors = validate_evaluator_response(response(finding(category=category, claim_text=claim)))
    assert valid, errors


@pytest.mark.parametrize("error_type", ERROR_TAXONOMY)
def test_every_error_type_enum_value_validates_with_its_required_form(error_type: str) -> None:
    item = finding(error_type=error_type)
    if error_type == "material_omission":
        item.update(claim_text=None, status="material_omission")
    valid, errors = validate_evaluator_response(response(item))
    assert valid, errors


@pytest.mark.parametrize("status", ["contradicted", "not_found"])
def test_present_claim_status_boundaries_validate(status: str) -> None:
    valid, errors = validate_evaluator_response(response(finding(status=status)))
    assert valid, errors


@pytest.mark.parametrize(
    "mutation",
    [
        lambda value: value.update(extra=True),
        lambda value: value.pop("errors"),
        lambda value: value["errors"][0].update(extra=True),
        lambda value: value["errors"][0].pop("category"),
        lambda value: value["errors"][0].update(category="other"),
        lambda value: value["errors"][0].update(error_type="other"),
        lambda value: value["errors"][0].update(status="other"),
        lambda value: value["errors"][0].update(explanation="  "),
        lambda value: value["errors"][0].update(evidence_paragraphs=[]),
        lambda value: value["errors"][0].update(evidence_paragraphs=[1, 1]),
        lambda value: value["errors"][0].update(evidence_paragraphs=[0]),
        lambda value: value["errors"][0].update(evidence_paragraphs=[True]),
    ],
)
def test_validator_rejects_extra_missing_enum_and_evidence_shape(mutation) -> None:
    value = response(finding())
    mutation(value)
    valid, errors = validate_evaluator_response(value)
    assert not valid
    assert errors


@pytest.mark.parametrize(
    "item",
    [
        finding(claim_text=None),
        finding(status="material_omission"),
        finding(error_type="material_omission"),
        finding(error_type="material_omission", status="material_omission", claim_text="missing"),
    ],
)
def test_present_claim_and_omission_cross_field_rules_are_enforced(item) -> None:
    valid, errors = validate_evaluator_response(response(item))
    assert not valid
    assert errors


def test_material_omission_requires_the_locked_null_omission_form() -> None:
    item = finding(error_type="material_omission", status="material_omission", claim_text=None)
    assert validate_evaluator_response(response(item)) == (True, [])


def test_exact_claim_substring_and_unavailable_evidence_are_independent() -> None:
    item = finding(claim_text="Revenue was $10 billion", evidence_paragraphs=[999])
    result = evaluate_evaluator_response(json.dumps(response(item)), CANDIDATE, PARAGRAPHS)
    assert result.values["schema_valid"] == 1.0
    assert result.values["claim_localization_valid"] == 0.0
    assert result.values["evidence_references_valid"] == 0.0
    assert result.details["claim_localization_valid"]["invalid_findings"] == [0]
    assert result.details["evidence_references_valid"]["unavailable_references"] == [
        {"finding": 0, "paragraph": 999}
    ]


def test_malformed_json_preserves_raw_response_and_marks_dependents_not_evaluable() -> None:
    raw = "```json\n{\"errors\": []}\n```"
    result = evaluate_evaluator_response(raw, CANDIDATE, PARAGRAPHS)
    assert parse_evaluator_response(raw) is None
    assert result.raw_response == raw
    assert result.parsed_response is None
    assert result.values["json_valid"] == 0.0
    for name in EVALUATOR_COMPONENT_NAMES[1:]:
        assert result.details[name]["status"] == "not_evaluable"


def test_signature_ignores_explanation_and_normalizes_order_only() -> None:
    first = finding(evidence_paragraphs=[4, 1])
    second = finding(
        category="outlook",
        claim_text="Management expects growth.",
        error_type="unsupported_causal_claim",
        status="not_found",
        evidence_paragraphs=[3],
    )
    baseline = normalize_finding_signature([first, second])
    wording_changed = deepcopy(first)
    wording_changed["explanation"] = "Different free-form wording."
    assert normalize_finding_signature([second, wording_changed]) == baseline
    decision_changed = deepcopy(first)
    decision_changed["status"] = "not_found"
    assert normalize_finding_signature([decision_changed, second]) != baseline
