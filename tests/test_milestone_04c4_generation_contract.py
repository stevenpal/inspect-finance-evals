import json

import pytest

from inspect_finance_evals.evals import milestone_04c4_summary_question_generation as qag


def _item(category: str) -> dict[str, str]:
    return {
        "proposition": f"Example Corp has one fact for {category}.",
        "category": category,
    }


def _response(count: int = qag.TARGET_QUESTIONS) -> dict[str, object]:
    categories = list(qag.CATEGORY_KEYS)
    return {"questions": [_item(categories[index % 4]) for index in range(count)]}


def test_schema_locks_shape_but_not_array_cardinality() -> None:
    schema = qag.QUESTION_GENERATION_JSON_SCHEMA
    questions = schema["properties"]["questions"]
    assert "minItems" not in questions and "maxItems" not in questions
    assert schema["additionalProperties"] is False
    item = questions["items"]
    assert item["additionalProperties"] is False
    assert set(item["required"]) == {"proposition", "category"}
    assert item["properties"]["category"]["enum"] == list(qag.CATEGORY_KEYS)


def test_prompt_requests_range_target_and_every_category() -> None:
    prompt = qag.build_generation_prompt(
        "XYZ",
        "FY2030 Q2",
        {category: f"Text for {category}." for category in qag.CATEGORY_KEYS},
    )
    assert "4 through 12" in prompt
    assert "approximately 8" in prompt
    assert "at least one proposition from each" in prompt
    assert "Category counts may be unequal" in prompt
    for key, definition in qag.CATEGORY_DEFINITIONS.items():
        assert key in prompt and definition in prompt


def test_examples_are_fictional_and_teach_atomicity() -> None:
    assert {item["category"] for item in qag.FICTIONAL_POSITIVE_EXAMPLES} == set(
        qag.CATEGORY_KEYS
    )
    assert all(set(item) == {"proposition", "category"} for item in qag.FICTIONAL_POSITIVE_EXAMPLES)
    assert "Example Corp" in json.dumps(qag.FICTIONAL_POSITIVE_EXAMPLES)
    assert "Bad:" in qag.build_generation_prompt(
        "XYZ", "FY2030 Q2", {category: "Fictional." for category in qag.CATEGORY_KEYS}
    )
    benchmark_facts = {
        item["proposition"]
        for context in qag.load_and_validate_benchmark()["contexts"].values()
        for item in context["bank"]["items"]
    }
    assert not benchmark_facts.intersection(
        item["proposition"] for item in qag.FICTIONAL_POSITIVE_EXAMPLES
    )


def test_valid_response_reports_count_and_all_diagnostics() -> None:
    response = _response()
    result = qag.diagnose_generation_response(json.dumps(response))
    assert result.proposition_count == 8
    assert result.parsed_response == response
    assert all(result.values.values())
    assert result.details["category_counts"] == {category: 2 for category in qag.CATEGORY_KEYS}


@pytest.mark.parametrize("count", [0, 3, 13])
def test_count_is_checked_after_generation(count: int) -> None:
    result = qag.diagnose_generation_response(json.dumps(_response(count)))
    assert result.proposition_count == count
    assert result.values["question_count_valid"] is False
    assert result.values["json_valid"] is True
    assert result.values["top_level_shape"] is True


def test_unequal_category_counts_are_valid_when_all_are_present() -> None:
    questions = [_item(category) for category in qag.CATEGORY_KEYS]
    questions.extend(_item("quarterly_performance") for _ in range(4))
    result = qag.diagnose_generation_response(json.dumps({"questions": questions}))
    assert result.values["question_count_valid"] is True
    assert result.values["all_categories_present"] is True
    assert result.details["category_counts"]["quarterly_performance"] == 5


def test_missing_category_has_independent_presence_failures() -> None:
    questions = [_item("quarterly_performance") for _ in range(8)]
    result = qag.diagnose_generation_response(json.dumps({"questions": questions}))
    assert result.values["item_shape"] is True
    assert result.values["category_enum"] is True
    assert result.values["question_count_valid"] is True
    assert result.values["category_present_quarterly_performance"] is True
    assert result.values["category_present_outlook"] is False
    assert result.values["all_categories_present"] is False


@pytest.mark.parametrize(
    ("raw", "failed"),
    [
        ('{"questions":', {"json_valid", "top_level_shape", "item_shape"}),
        (json.dumps({"questions": _response()["questions"], "extra": True}), {"top_level_shape"}),
        (
            json.dumps({"questions": [{**_item("outlook"), "category": "other"}] * 8}),
            {"category_enum"},
        ),
        (
            json.dumps({"questions": [{**_item("outlook"), "explanation": "extra"}] * 8}),
            {"item_shape"},
        ),
    ],
)
def test_failures_are_reported_without_repair(raw: str, failed: set[str]) -> None:
    result = qag.diagnose_generation_response(raw)
    assert result.raw_response == raw
    for name in failed:
        assert result.values[name] is False

