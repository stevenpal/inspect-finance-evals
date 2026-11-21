from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def test_milestone_details_lock_5b_decisions_without_renumbering() -> None:
    text = (ROOT / "docs/Milestone-05-Details.md").read_text()
    section = text.split("## 5B:", 1)[1].split("## 5C:", 1)[0]
    for phrase in ("get_financial_metric", "get_company_profile", "get_market_price",
                   "15 stable cases", "six metric", "three profile", "three dated-price",
                   "data_unavailable", "no_applicable_tool", "three executed information calls",
                   "four tool-enabled generations", "does not pass a response schema",
                   "schema-enforced comparison"):
        assert phrase in section
    assert "## 5C:" in text and "## 5F:" in text


def test_readme_documents_reproducible_sequential_5b_run() -> None:
    text = (ROOT / "README.md").read_text()
    section = text.split("## Milestone 5B:", 1)[1]
    for phrase in ("milestone_05b_tool_selection.py@tool_selection_financial_agent",
                   "ollama/gemma4:e2b", "--sample-id aapl-ttm-operating-income",
                   "--temperature 0", "--max-connections 1", "logs/milestone_05b/e2b-smoke",
                   "logs/milestone_05b/e2b-full", "message_limit=16", "turn_limit=5",
                   "token_limit=8192", "three executed information calls",
                   "four tool-enabled generations", "Compatibility"):
        assert phrase in section
