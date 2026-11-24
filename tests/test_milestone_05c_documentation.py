from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def test_readme_documents_contract_budgets_scoring_and_commands() -> None:
    text = (ROOT / "README.md").read_text(encoding="utf-8")
    section = text.split("## Milestone 5C:", 1)[1]
    for phrase in (
        "milestone_05c_multiple_retrieval.py@multiple_retrieval_financial_agent",
        "12-case", "six same-tool", "six mixed-tool", "retrieval-only",
        "unordered", "request_id", "value", "six executed", "six tool-enabled",
        "No provider response schema", "comparison", "ranking",
        "required-evidence recall", "retrieved-evidence precision",
        "missing, unexpected, duplicate, conflicting, and swapped",
        "--sample-id two-company-ttm-revenue", "--temperature 0", "--max-connections 1",
        "logs/milestone_05c/e2b-smoke", "logs/milestone_05c/e2b-full",
        "compatibility", "message_limit=32", "turn_limit=7", "token_limit=16384",
    ):
        assert phrase in section


def test_milestone_detail_defines_retrieval_only_scope_and_unordered_output() -> None:
    text = (ROOT / "docs/Milestone-05-Details.md").read_text(encoding="utf-8")
    section = text.split("## 5C: Multiple Independent Retrieval Calls", 1)[1].split("## 5D:", 1)[0]
    for phrase in ("retrieval-only", "12 locked samples", "unordered", "request_id", "value",
                   "six executed information calls", "six tool-enabled generations",
                   "comparison, ranking", "Required-result recall", "Unexpected result entries"):
        assert phrase in section
