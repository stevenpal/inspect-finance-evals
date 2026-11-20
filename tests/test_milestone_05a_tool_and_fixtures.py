import asyncio
import json

import pytest
from inspect_ai.tool import ToolError
from inspect_ai.tool._tool_def import ToolDef

from inspect_finance_evals.evals import milestone_01_revenue_extraction as m1
from inspect_finance_evals.evals import milestone_05a_single_tool as m5a


def test_frozen_records_match_manually_reviewed_milestone_1_targets() -> None:
    assert [record.ticker for record in m5a.RECORDS] == ["AAPL", "MSFT", "GOOG"]
    assert all(record.metric == "total_revenue" for record in m5a.RECORDS)
    assert all(record.fiscal_period == "TTM" for record in m5a.RECORDS)
    assert all(record.unit == "thousands of USD" for record in m5a.RECORDS)
    assert {
        record.ticker: record.value for record in m5a.RECORDS
    } == {
        ticker: item["target"] for ticker, item in m1.STATEMENTS.items()
    }
    assert all(record.source_file.startswith("data/income_statements/") for record in m5a.RECORDS)


def test_tool_definition_contains_native_name_types_and_descriptions() -> None:
    definition = ToolDef(m5a.get_financial_metric())
    assert definition.name == "get_financial_metric"
    assert "frozen evaluation dataset" in definition.description
    assert set(definition.parameters.properties) == {"ticker", "metric", "fiscal_period"}
    assert definition.parameters.required == ["ticker", "metric", "fiscal_period"]
    assert all(param.type == "string" for param in definition.parameters.properties.values())
    assert all(param.description for param in definition.parameters.properties.values())


def test_tool_returns_locked_json_evidence_and_rejects_unknown_lookup() -> None:
    lookup = m5a.get_financial_metric()
    raw = asyncio.run(lookup("AAPL", "total_revenue", "TTM"))
    assert json.loads(raw) == m5a.RECORDS[0].tool_result()
    with pytest.raises(ToolError, match="No frozen financial metric matches"):
        asyncio.run(lookup("AAPL", "net_income", "TTM"))
