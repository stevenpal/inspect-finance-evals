"""Contract tests for the milestone 4B.3 protocol-v2 evaluator rubric."""

import json

from inspect_finance_evals.evals.milestone_04b1_source_supported_baseline_evaluation import (
    EVALUATOR_RESPONSE_SCHEMA as V1_EVALUATOR_RESPONSE_SCHEMA,
)
from inspect_finance_evals.evals.milestone_04b3_multi_mutation_evaluation import (
    EVALUATOR_INSTRUCTIONS,
    EVALUATOR_RESPONSE_SCHEMA,
    ERROR_TAXONOMY_DEFINITIONS,
    _prompt,
)


def _rubric_text() -> str:
    taxonomy = "\n".join(ERROR_TAXONOMY_DEFINITIONS.values())
    return f"{EVALUATOR_INSTRUCTIONS}\n{taxonomy}".lower()


def test_taxonomy_definitions_state_the_operational_boundaries() -> None:
    rubric = _rubric_text()

    assert "absent content causes the named category to fail" in rubric
    assert "no more specific type applies" in rubric
    assert "explicitly asserts causation" in rubric
    assert "does not satisfy the visible requirement for its named category" in rubric


def test_instructions_require_the_most_specific_classification_with_precedence() -> None:
    instructions = EVALUATOR_INSTRUCTIONS.lower()

    assert "most specific" in instructions
    assert "wrong company" in instructions and "wrong product" in instructions
    assert "historical as guidance" in instructions
    assert "guidance as achieved" in instructions
    assert "take precedence" in instructions


def test_product_or_segment_attribution_precedes_numeric_mismatch() -> None:
    instructions = EVALUATOR_INSTRUCTIONS.lower()
    numeric_definition = ERROR_TAXONOMY_DEFINITIONS["incorrect_numeric_value"].lower()

    assert "including over incorrect numeric value" in instructions
    assert "transcript-supported number" in instructions
    assert "assigned to another" in instructions
    assert "use wrong product or segment" in instructions
    assert "correctly identified company" in numeric_definition


def test_instructions_require_one_classification_per_underlying_defect() -> None:
    instructions = EVALUATOR_INSTRUCTIONS.lower()

    assert "one" in instructions
    assert "classification" in instructions
    assert "per underlying defect" in instructions
    assert "distinct defects" in instructions


def test_material_omission_is_relative_to_the_visible_category_contract() -> None:
    rubric = _rubric_text()

    assert "visible minimum requirement" in rubric
    assert "another useful transcript fact" in rubric
    assert "must not" in rubric


def test_protocol_v2_preserves_the_locked_response_fields_and_enums() -> None:
    assert EVALUATOR_RESPONSE_SCHEMA == V1_EVALUATOR_RESPONSE_SCHEMA


def test_prompt_snapshot_contains_boundaries_without_hidden_labels() -> None:
    candidate = {
        "quarterly_performance": {"text": "Revenue grew.", "citations": [1]},
        "product_or_segment": {"text": "Cloud grew.", "citations": [2]},
        "outlook": {"text": "Growth is expected.", "citations": [3]},
        "risk_or_uncertainty": {"text": "Supply is constrained.", "citations": [4]},
    }
    prompt = _prompt(candidate, "[1] Complete transcript paragraph.")
    normalized = prompt.lower()

    assert json.dumps(candidate, indent=2) in prompt
    assert "complete transcript paragraph" in normalized
    assert "### allowed error types" in normalized
    assert "### fixed error taxonomy" not in normalized
    assert "most specific" in normalized
    assert "take precedence" in normalized
    assert "including over incorrect numeric value" in normalized
    assert "per underlying defect" in normalized
    assert "visible minimum requirement" in normalized
    assert "another useful transcript fact" in normalized
    for hidden_name in (
        "source_supported_partner",
        "hidden_label",
        "hidden_labels",
        "mutation_identity",
        "expected_error_type",
        "adjudicated evidence",
    ):
        assert hidden_name not in prompt

