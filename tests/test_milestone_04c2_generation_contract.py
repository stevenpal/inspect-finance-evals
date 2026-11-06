import json

import pytest

from inspect_finance_evals.evals import milestone_04c2_source_question_generation as qag


def _item(paragraph: int = 1) -> dict[str, object]:
    return {
        "proposition": "Example Corp reported quarterly revenue of $12.4 billion.",
        "category": "quarterly_performance",
        "materiality": "critical",
        "source_evidence": [paragraph],
    }


def _response(count: int = qag.MIN_QUESTIONS) -> dict[str, object]:
    return {"questions": [_item() for _ in range(count)]}


def test_contract_locks_exact_fields_enums_and_count_range() -> None:
    schema = qag.QUESTION_GENERATION_JSON_SCHEMA
    assert schema["additionalProperties"] is False
    assert schema["required"] == ["questions"]
    questions = schema["properties"]["questions"]
    assert (questions["minItems"], questions["maxItems"]) == (16, 24)
    item = questions["items"]
    assert item["additionalProperties"] is False
    assert set(item["required"]) == {
        "proposition",
        "category",
        "materiality",
        "source_evidence",
    }
    assert item["properties"]["category"]["enum"] == list(qag.CATEGORY_KEYS)
    assert item["properties"]["materiality"]["enum"] == list(qag.MATERIALITY_STRATA)
    assert item["properties"]["source_evidence"]["uniqueItems"] is True


def test_prompt_defines_selection_and_standalone_proposition_rules() -> None:
    prompt = qag.build_generation_prompt("XYZ", "FY2030 Q2", "[1] Speaker\nSource text.")
    assert "Generate 20 declarative propositions" in prompt
    assert "Explicitly identify the target company" in prompt
    assert "one atomic factual claim" in prompt
    assert "approximately four to six" in prompt
    for key, definition in qag.CATEGORY_DEFINITIONS.items():
        assert key in prompt and definition in prompt
    for key, definition in qag.MATERIALITY_DEFINITIONS.items():
        assert key in prompt and definition in prompt
    assert "Target ticker: XYZ" in prompt
    assert "Fiscal period: FY2030 Q2" in prompt
    assert "[1] Speaker\nSource text." in prompt


def test_examples_are_fictional_span_categories_and_teach_atomicity() -> None:
    assert {item["category"] for item in qag.FICTIONAL_POSITIVE_EXAMPLES} == set(
        qag.CATEGORY_KEYS
    )
    serialized = json.dumps(qag.FICTIONAL_POSITIVE_EXAMPLES)
    assert "Example Corp" in serialized
    assert "Bad:" in qag.build_generation_prompt("XYZ", "FY2030 Q2", "SOURCE")
    assert len(qag.GOOD_ATOMICITY_EXAMPLES) == 2
    benchmark = qag.load_and_validate_benchmark()
    benchmark_propositions = {
        question["proposition"]
        for context in benchmark["contexts"].values()
        for question in context["bank"]["questions"]
    }
    assert not benchmark_propositions.intersection(
        item["proposition"] for item in qag.FICTIONAL_POSITIVE_EXAMPLES
    )


def test_generation_settings_use_strict_schema_and_sufficient_output_allowance() -> None:
    assert qag.GENERATION_SETTINGS == {
        "temperature": 0,
        "max_tokens": 4096,
        "response_schema": qag.QUESTION_GENERATION_RESPONSE_SCHEMA["name"],
    }
    assert qag.QUESTION_GENERATION_RESPONSE_SCHEMA["strict"] is True


def test_valid_response_passes_all_structural_diagnostics() -> None:
    result = qag.diagnose_generation_response(
        json.dumps(_response()), available_paragraph_numbers={1}
    )
    assert all(result.values.values())
    assert result.parsed_response == _response()
    assert result.questions == _response()["questions"]


@pytest.mark.parametrize(
    ("raw", "failed"),
    [
        ('{"questions":', {"json_valid", "top_level_shape", "item_shape"}),
        (json.dumps({"questions": _response()["questions"], "extra": True}), {"top_level_shape"}),
        (json.dumps({"questions": [_item()] * 15}), {"question_count"}),
        (
            json.dumps(
                {
                    "questions": [
                        {**_item(), "category": "other"}
                        for _ in range(qag.MIN_QUESTIONS)
                    ]
                }
            ),
            {"category_enum"},
        ),
        (
            json.dumps(
                {
                    "questions": [
                        {**_item(), "materiality": "highest"}
                        for _ in range(qag.MIN_QUESTIONS)
                    ]
                }
            ),
            {"materiality_enum"},
        ),
        (
            json.dumps(
                {
                    "questions": [
                        {**_item(), "source_evidence": [1, 1]}
                        for _ in range(qag.MIN_QUESTIONS)
                    ]
                }
            ),
            {"evidence_references"},
        ),
        (
            json.dumps(
                {
                    "questions": [
                        {**_item(), "source_evidence": [999]}
                        for _ in range(qag.MIN_QUESTIONS)
                    ]
                }
            ),
            {"evidence_references"},
        ),
        (
            json.dumps(
                {
                    "questions": [
                        {**_item(), "explanation": "extra"}
                        for _ in range(qag.MIN_QUESTIONS)
                    ]
                }
            ),
            {"item_shape"},
        ),
    ],
)
def test_diagnostics_report_failures_without_repair(raw: str, failed: set[str]) -> None:
    result = qag.diagnose_generation_response(raw, available_paragraph_numbers={1})
    assert result.raw_response == raw
    for name in failed:
        assert result.values[name] is False
    if result.values["json_valid"]:
        assert result.parsed_response == json.loads(raw)


def test_independent_diagnostics_survive_an_unrelated_failure() -> None:
    value = _response()
    value["extra"] = "not allowed"
    result = qag.diagnose_generation_response(
        json.dumps(value), available_paragraph_numbers={1}
    )
    assert result.values["top_level_shape"] is False
    assert result.values["item_shape"] is True
    assert result.values["question_count"] is True
    assert result.values["category_enum"] is True
    assert result.values["materiality_enum"] is True
    assert result.values["evidence_references"] is True
