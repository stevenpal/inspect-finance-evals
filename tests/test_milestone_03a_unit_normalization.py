import pytest

from inspect_finance_evals.evals.milestone_03a_unit_normalization import (
    decimal_response_matches,
)


@pytest.mark.parametrize(
    ("response", "expected"),
    [
        ("466.823", "466.823"),
        ("128.93", "128.930"),
        ("128.9300", "128.930"),
        ("  331.839\n", "331.839"),
    ],
)
def test_decimal_response_matches_exact_values(response: str, expected: str) -> None:
    assert decimal_response_matches(response, expected)


@pytest.mark.parametrize(
    ("response", "expected"),
    [
        ("128.9", "128.930"),
        ("The answer is 466.823", "466.823"),
        ("466.823 billion", "466.823"),
        ("$466.823", "466.823"),
        ("466,823", "466.823"),
        ("not available", "466.823"),
        ("NaN", "466.823"),
        ("Infinity", "466.823"),
        ("", "466.823"),
    ],
)
def test_decimal_response_rejects_non_exact_or_non_bare_output(
    response: str, expected: str
) -> None:
    assert not decimal_response_matches(response, expected)
