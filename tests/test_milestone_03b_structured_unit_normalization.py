import pytest

from inspect_finance_evals.evals.milestone_03b_structured_unit_normalization import (
    score_response,
)


EXPECTED = {
    "total_revenue": "466.823",
    "operating_income": "154.859",
    "net_income": "128.930",
}


def assert_diagnostics(
    response: str,
    *,
    json_valid: float,
    schema_valid: float,
    fields: tuple[float, float, float],
) -> None:
    result = score_response(response, EXPECTED)
    assert result["json_valid"] == json_valid
    assert result["schema_valid"] == schema_valid
    assert tuple(result[field] for field in EXPECTED) == fields
    assert result["field_accuracy"] == pytest.approx(sum(fields) / len(fields))


def test_valid_json_numbers_accept_insignificant_trailing_zeros() -> None:
    assert_diagnostics(
        '{"total_revenue": 466.8230, "operating_income": 154.859, "net_income": 128.93}',
        json_valid=1.0,
        schema_valid=1.0,
        fields=(1.0, 1.0, 1.0),
    )


def test_rounded_value_is_rejected_with_partial_field_credit() -> None:
    assert_diagnostics(
        '{"total_revenue": 466.823, "operating_income": 154.9, "net_income": 128.930}',
        json_valid=1.0,
        schema_valid=1.0,
        fields=(1.0, 0.0, 1.0),
    )


@pytest.mark.parametrize(
    "response",
    [
        '{"total_revenue": "466.823", "operating_income": 154.859, "net_income": 128.930}',
        '{"total_revenue": true, "operating_income": 154.859, "net_income": 128.930}',
    ],
)
def test_strings_and_booleans_are_not_json_numbers(response: str) -> None:
    assert_diagnostics(
        response,
        json_valid=1.0,
        schema_valid=0.0,
        fields=(0.0, 1.0, 1.0),
    )


@pytest.mark.parametrize("response", ["not json", "```json\n{}\n```"])
def test_invalid_json_fails_every_diagnostic(response: str) -> None:
    assert_diagnostics(
        response,
        json_valid=0.0,
        schema_valid=0.0,
        fields=(0.0, 0.0, 0.0),
    )


def test_missing_key_keeps_matching_field_credit() -> None:
    assert_diagnostics(
        '{"total_revenue": 466.823, "net_income": 128.930}',
        json_valid=1.0,
        schema_valid=0.0,
        fields=(1.0, 0.0, 1.0),
    )


def test_extra_key_keeps_matching_field_credit() -> None:
    assert_diagnostics(
        '{"total_revenue": 466.823, "operating_income": 154.859, "net_income": 128.930, "currency": "USD"}',
        json_valid=1.0,
        schema_valid=0.0,
        fields=(1.0, 1.0, 1.0),
    )
