import pytest

from inspect_finance_evals.evals.milestone_03c_multiple_reporting_periods import (
    DATA_DIR,
    PERIODS,
    STATEMENTS,
    score_response,
)


EXPECTED = {
    "2026-06-30": "109,417,000",
    "2026-03-31": "111,184,000",
    "2025-12-31": "143,756,000",
}


def assert_diagnostics(
    response: str,
    *,
    json_valid: float,
    schema_valid: float,
    periods: tuple[float, float, float],
) -> None:
    result = score_response(response, EXPECTED)
    assert result["json_valid"] == json_valid
    assert result["schema_valid"] == schema_valid
    assert tuple(result[period] for period in EXPECTED) == periods
    assert result["period_accuracy"] == pytest.approx(sum(periods) / len(periods))


def test_complete_schema_and_exact_strings_pass() -> None:
    assert_diagnostics(
        '{"2026-06-30": "109,417,000", "2026-03-31": "111,184,000", "2025-12-31": "143,756,000"}',
        json_valid=1.0,
        schema_valid=1.0,
        periods=(1.0, 1.0, 1.0),
    )


@pytest.mark.parametrize("response", ["not json", "```json\n{}\n```"])
def test_invalid_json_fails_every_diagnostic(response: str) -> None:
    assert_diagnostics(
        response,
        json_valid=0.0,
        schema_valid=0.0,
        periods=(0.0, 0.0, 0.0),
    )


def test_missing_date_keeps_matching_period_credit() -> None:
    assert_diagnostics(
        '{"2026-06-30": "109,417,000", "2025-12-31": "143,756,000"}',
        json_valid=1.0,
        schema_valid=0.0,
        periods=(1.0, 0.0, 1.0),
    )


def test_extra_date_keeps_matching_period_credit() -> None:
    assert_diagnostics(
        '{"2026-06-30": "109,417,000", "2026-03-31": "111,184,000", "2025-12-31": "143,756,000", "2025-09-30": "102,466,000"}',
        json_valid=1.0,
        schema_valid=0.0,
        periods=(1.0, 1.0, 1.0),
    )


def test_transposed_values_receive_partial_period_accuracy() -> None:
    assert_diagnostics(
        '{"2026-06-30": "111,184,000", "2026-03-31": "109,417,000", "2025-12-31": "143,756,000"}',
        json_valid=1.0,
        schema_valid=1.0,
        periods=(0.0, 0.0, 1.0),
    )


def test_ttm_substitution_fails_only_the_affected_period() -> None:
    assert_diagnostics(
        '{"2026-06-30": "466,823,000", "2026-03-31": "111,184,000", "2025-12-31": "143,756,000"}',
        json_valid=1.0,
        schema_valid=1.0,
        periods=(0.0, 1.0, 1.0),
    )


def test_non_string_value_violates_schema_and_period_match() -> None:
    assert_diagnostics(
        '{"2026-06-30": 109417000, "2026-03-31": "111,184,000", "2025-12-31": "143,756,000"}',
        json_valid=1.0,
        schema_valid=0.0,
        periods=(0.0, 1.0, 1.0),
    )


@pytest.mark.parametrize("ticker", STATEMENTS)
def test_reference_objects_match_frozen_total_revenue_rows(ticker: str) -> None:
    item = STATEMENTS[ticker]
    lines = (DATA_DIR / item["path"]).read_text().splitlines()
    header = next(line for line in lines if "Breakdown" in line)
    revenue = next(line for line in lines if "+Total Revenue" in line)
    columns = [cell.strip() for cell in header.strip("|").split("|")]
    values = [cell.strip() for cell in revenue.strip("|").split("|")]
    displayed = dict(zip(columns, values, strict=True))

    assert item["target"] == {period: displayed[period] for period in PERIODS}
