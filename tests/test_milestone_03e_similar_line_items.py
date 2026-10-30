import pytest

from inspect_finance_evals.evals.milestone_03e_similar_line_items import (
    DATA_DIR,
    STATEMENTS,
)


def ttm_value_for_row(path: str, row_label: str) -> str:
    lines = (DATA_DIR / path).read_text().splitlines()
    header = next(line for line in lines if "Breakdown" in line)
    row = next(
        line
        for line in lines
        if line.strip("|").split("|")[0].strip() == row_label
    )
    columns = [cell.strip() for cell in header.strip("|").split("|")]
    values = [cell.strip() for cell in row.strip("|").split("|")]
    return dict(zip(columns, values, strict=True))["TTM"]


@pytest.mark.parametrize("ticker", ["AAPL", "MSFT", "GOOG"])
def test_expected_values_match_exact_frozen_statement_rows(ticker: str) -> None:
    item = STATEMENTS[ticker]
    assert item["target"] == ttm_value_for_row(item["path"], "EBITDA")
    assert item["normalized_ebitda"] == ttm_value_for_row(
        item["path"], "Normalized EBITDA"
    )


def test_aapl_is_the_identical_value_control() -> None:
    item = STATEMENTS["AAPL"]
    assert item["target"] == item["normalized_ebitda"] == "167,959,000"
    assert item["is_discriminating"] is False


@pytest.mark.parametrize(
    ("ticker", "ebitda", "normalized_ebitda"),
    [
        ("MSFT", "207,519,000", "201,794,000"),
        ("GOOG", "326,758,000", "177,967,000"),
    ],
)
def test_msft_and_goog_have_distinct_competing_values(
    ticker: str, ebitda: str, normalized_ebitda: str
) -> None:
    item = STATEMENTS[ticker]
    assert item["target"] == ebitda
    assert item["normalized_ebitda"] == normalized_ebitda
    assert item["target"] != item["normalized_ebitda"]
    assert item["is_discriminating"] is True
