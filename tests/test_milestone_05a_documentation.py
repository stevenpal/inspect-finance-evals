from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def test_readme_documents_milestone_05a_contract_and_commands() -> None:
    text = (ROOT / "README.md").read_text(encoding="utf-8")
    required = (
        "milestone_05a_single_tool.py@single_tool_financial_metric",
        "aapl-single-tool-total-revenue",
        "msft-single-tool-total-revenue",
        "goog-single-tool-total-revenue",
        "get_financial_metric",
        'tool_choice="any"',
        "one JSON object",
        '"value"',
        "tool_call_present",
        "all_arguments_correct",
        "exactly_one_call",
        "value_grounded",
        "task_complete",
        "compatibility failure",
        "text-formatted function-call fallback",
        "ollama/gemma4:e2b",
        "ollama/gemma4:e4b",
        "--sample-id aapl-single-tool-total-revenue",
        "--temperature 0",
        "--max-samples 1",
        "--max-connections 1",
        "logs/milestone_05a/e2b-smoke",
        "logs/milestone_05a/e2b-epoch",
        "message_limit=6",
        "turn_limit=2",
        "token_limit=4096",
        "data/financial_metrics/5A_RESULTS.md",
    )
    assert all(item in text for item in required)


def test_results_record_compatibility_and_quality_separately() -> None:
    text = (ROOT / "data/financial_metrics/5A_RESULTS.md").read_text(encoding="utf-8")
    required = (
        "ollama/gemma4:e2b",
        "UgmXwWzTdHKLDLZdvLJo6f.eval",
        "4CUiaZtMbPY2TtsK95ruDu.eval",
        "tool_choice: any",
        "tool_choice` to `none",
        "1,069 tokens",
        "2,891 tokens",
        "AAPL",
        "GOOG",
        "MSFT",
        "Every trajectory",
        "single epoch",
        "not\nevidence",
        "gemma4:e4b",
    )
    assert all(item in text for item in required)
