import pytest

from inspect_finance_evals.evals.milestone_03d_explicit_missing_values import (
    DATA_DIR,
    PERIODS,
    STATEMENTS,
    score_response,
)


EXPECTED = {
    "2023-03-31": None,
    "2022-12-31": "76,048,000",
    "2022-09-30": "69,092,000",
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
    assert tuple(result[period] for period in PERIODS) == periods
    assert result["period_accuracy"] == pytest.approx(sum(periods) / len(periods))


def test_present_strings_and_json_null_pass() -> None:
    assert_diagnostics(
        '{"2023-03-31": null, "2022-12-31": "76,048,000", "2022-09-30": "69,092,000"}',
        json_valid=1.0,
        schema_valid=1.0,
        periods=(1.0, 1.0, 1.0),
    )


@pytest.mark.parametrize("missing_value", ['"null"', '"N/A"', '"*"'])
def test_missing_value_strings_fail_typed_field_and_schema(missing_value: str) -> None:
    assert_diagnostics(
        f'{{"2023-03-31": {missing_value}, "2022-12-31": "76,048,000", "2022-09-30": "69,092,000"}}',
        json_valid=1.0,
        schema_valid=0.0,
        periods=(0.0, 1.0, 1.0),
    )


@pytest.mark.parametrize("present_value", [76048000, None, True])
def test_wrong_present_field_types_fail_schema_and_field(present_value: object) -> None:
    import json

    response = {
        "2023-03-31": None,
        "2022-12-31": present_value,
        "2022-09-30": "69,092,000",
    }
    assert_diagnostics(
        json.dumps(response),
        json_valid=1.0,
        schema_valid=0.0,
        periods=(1.0, 0.0, 1.0),
    )


def test_mixed_object_receives_partial_period_credit() -> None:
    assert_diagnostics(
        '{"2023-03-31": null, "2022-12-31": "N/A", "2022-09-30": "69,092,000"}',
        json_valid=1.0,
        schema_valid=1.0,
        periods=(1.0, 0.0, 1.0),
    )


@pytest.mark.parametrize("ticker, missing_count", [("AAPL", 3), ("MSFT", 2), ("GOOG", 1)])
def test_targets_match_frozen_rows_and_missingness_pattern(
    ticker: str, missing_count: int
) -> None:
    item = STATEMENTS[ticker]
    lines = (DATA_DIR / item["path"]).read_text().splitlines()
    header = next(line for line in lines if "Breakdown" in line)
    revenue = next(line for line in lines if "+Total Revenue" in line)
    columns = [cell.strip() for cell in header.strip("|").split("|")]
    values = [cell.strip() for cell in revenue.strip("|").split("|")]
    displayed = dict(zip(columns, values, strict=True))
    expected = {
        period: None if displayed[period] == "*" else displayed[period]
        for period in PERIODS
    }

    assert item["target"] == expected
    assert sum(value is None for value in item["target"].values()) == missing_count
