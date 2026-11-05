import json

import pytest

from inspect_finance_evals.evals import milestone_04c1_fixed_question_coverage as qag


def _question() -> dict[str, object]:
    return {
        "id": "aapl-q01",
        "proposition": "Revenue was $10 billion.",
        "category": "quarterly_performance",
        "materiality": "critical",
        "source_evidence": [1],
        "source_expected_answer": "yes",
        "summary_expected_answer": "idk",
        "annotation_note": "Reviewed independently.",
    }


def test_fixed_contract_locks_instructions_examples_schema_and_generation_settings() -> None:
    assert all(answer in qag.ANSWERING_INSTRUCTIONS for answer in ("yes", "no", "idk"))
    assert [example["answer"] for example in qag.ANSWER_BOUNDARY_EXAMPLES] == ["yes", "no", "idk"]
    schema = qag.ANSWER_RESPONSE_JSON_SCHEMA
    assert schema == {
        "type": "object",
        "properties": {"answer": {"type": "string", "enum": ["yes", "no", "idk"]}},
        "required": ["answer"],
        "additionalProperties": False,
    }
    assert qag.GENERATION_SETTINGS == {"temperature": 0, "response_schema": qag.ANSWER_RESPONSE_SCHEMA["name"]}


@pytest.mark.parametrize("answer", ["yes", "no", "idk"])
def test_each_concrete_enum_answer_is_valid(answer: str) -> None:
    result = qag.diagnose_answer_response(json.dumps({"answer": answer}))
    assert result.values == {"json_valid": True, "exact_schema": True, "enum_valid": True}
    assert result.predicted_answer == answer


@pytest.mark.parametrize(
    ("raw", "values"),
    [
        ('{"answer":', {"json_valid": False, "exact_schema": False, "enum_valid": False}),
        ('["yes"]', {"json_valid": True, "exact_schema": False, "enum_valid": False}),
        ('{}', {"json_valid": True, "exact_schema": False, "enum_valid": False}),
        ('{"answer":"yes","confidence":1}', {"json_valid": True, "exact_schema": False, "enum_valid": True}),
        ('{"answer":"YES"}', {"json_valid": True, "exact_schema": True, "enum_valid": False}),
        ('{"answer":true}', {"json_valid": True, "exact_schema": True, "enum_valid": False}),
        ('{"answer":"yes"} trailing', {"json_valid": False, "exact_schema": False, "enum_valid": False}),
    ],
)
def test_raw_response_diagnostics_are_independent_and_never_repair_or_coerce(raw: str, values: dict[str, bool]) -> None:
    result = qag.diagnose_answer_response(raw)
    assert result.raw_response == raw
    assert result.values == values
    assert result.predicted_answer is None


def test_context_specific_comparison_preserves_audit_metadata() -> None:
    question = _question()
    source = qag.evaluate_context_answer('{"answer":"yes"}', question, "source")
    summary = qag.evaluate_context_answer('{"answer":"yes"}', question, "summary")
    malformed = qag.evaluate_context_answer("yes", question, "source")
    assert source["expected_answer"] == "yes" and source["correct"] is True
    assert summary["expected_answer"] == "idk" and summary["correct"] is False
    assert malformed["evaluable"] is False and malformed["correct"] is None
    assert source["gold_provenance"] == "human_reviewed_context_specific_annotation"
    assert source["hidden_annotation"] == {
        "source_expected_answer": "yes",
        "summary_expected_answer": "idk",
        "source_evidence": [1],
        "category": "quarterly_performance",
        "materiality": "critical",
    }
    assert source["aggregate_dimensions"] == {
        "ticker": "AAPL",
        "category": "quarterly_performance",
        "materiality": "critical",
    }


def test_prompt_contains_only_visible_contract_inputs_and_no_hidden_metadata() -> None:
    question = _question()
    context = "VISIBLE-CONTEXT"
    prompt = qag.build_answer_prompt(question["proposition"], context)
    assert context in prompt and question["proposition"] in prompt
    for hidden in (
        question["source_expected_answer"],
        question["summary_expected_answer"],
        str(question["source_evidence"]),
        question["category"],
        question["materiality"],
        question["id"],
        question["annotation_note"],
        "source context",
        "summary context",
    ):
        # The labels yes/idk occur in the fixed instructions and examples, so only
        # benchmark-specific hidden strings are suitable for direct leakage checks.
        if hidden not in qag.ANSWER_ENUM:
            assert hidden not in prompt


def test_invalid_context_kind_is_rejected() -> None:
    with pytest.raises(ValueError, match="source or summary"):
        qag.evaluate_context_answer('{"answer":"yes"}', _question(), "candidate")
