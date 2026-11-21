import asyncio
import json

import pytest
from inspect_ai.tool import ToolError
from inspect_ai.tool._tool_def import ToolDef

from inspect_finance_evals.evals import milestone_05b_tool_selection as m5b


def test_fixture_is_versioned_complete_and_intentionally_unavailable() -> None:
    assert m5b.FIXTURE["version"] == "milestone-05b-v1"
    assert set(m5b.COMPANY_LOOKUP) == {"AAPL", "MSFT", "GOOG"}
    assert len(m5b.METRIC_RECORDS) == 24
    for ticker, company in m5b.COMPANY_LOOKUP.items():
        assert set(company["metrics"]) == {"TTM", "2026-06-30"}
        assert all(set(metrics) == {"total_revenue", "operating_income", "net_income", "diluted_eps"}
                   for metrics in company["metrics"].values())
        assert company["prices"] and company["profile"]
    unavailable = [record for record in m5b.METRIC_RECORDS if record.value is None]
    assert [record.key for record in unavailable] == [("GOOG", "diluted_eps", "2026-06-30")]
    assert (m5b.ROOT / "data/financial_metrics/5B_AUDIT.md").is_file()


def test_exactly_three_typed_tool_contracts() -> None:
    definitions = [ToolDef(factory()) for factory in
                   (m5b.get_financial_metric, m5b.get_company_profile, m5b.get_market_price)]
    assert [item.name for item in definitions] == list(m5b.TOOL_NAMES)
    assert [set(item.parameters.properties) for item in definitions] == [
        {"ticker", "metric", "fiscal_period"}, {"ticker"}, {"ticker", "date"}]
    for definition in definitions:
        assert definition.description
        assert definition.parameters.required == list(definition.parameters.properties)
        assert all(prop.type == "string" and prop.description for prop in definition.parameters.properties.values())


def test_tools_return_evidence_unavailable_and_deterministic_errors() -> None:
    metric = json.loads(asyncio.run(m5b.get_financial_metric()("AAPL", "operating_income", "TTM")))
    assert metric["value"] == "154,859,000" and metric["unit"] == "thousands of USD"
    assert metric["source_identity"].endswith("aapl_quarterly_income_statement.txt")
    unavailable = json.loads(asyncio.run(m5b.get_financial_metric()("GOOG", "diluted_eps", "2026-06-30")))
    assert unavailable["status"] == "unavailable" and "value" not in unavailable
    profile = json.loads(asyncio.run(m5b.get_company_profile()("MSFT")))
    assert profile["company_name"] == "Microsoft Corporation"
    price = json.loads(asyncio.run(m5b.get_market_price()("GOOG", "2024-06-28")))
    assert price["value"] == "183.42" and price["unit"] == "USD"
    with pytest.raises(ToolError, match="Unsupported frozen metric lookup"):
        asyncio.run(m5b.get_financial_metric()("AAPL", "revenue", "TTM"))
    with pytest.raises(ToolError, match="Unsupported frozen company profile"):
        asyncio.run(m5b.get_company_profile()("IBM"))
    with pytest.raises(ToolError, match="Unsupported frozen market-price"):
        asyncio.run(m5b.get_market_price()("AAPL", "today"))
