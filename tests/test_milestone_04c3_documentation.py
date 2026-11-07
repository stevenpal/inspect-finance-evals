from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
README = ROOT / "README.md"
SMOKE_RUN = ROOT / "data" / "qag_alignment_benchmark" / "v1" / "SMOKE_RUN.md"
TASK_PATH = "src/inspect_finance_evals/evals/milestone_04c3_summary_question_answering.py"
TASK_REF = f"{TASK_PATH}@summary_question_answering"


def test_readme_documents_runnable_4c3_contract_and_boundary() -> None:
    section = README.read_text(encoding="utf-8").split(
        "## Milestone 4C.3: summary-derived question answering", maxsplit=1
    )[1].split("\n## ", maxsplit=1)[0]
    normalized_section = " ".join(section.split())
    for required in (
        TASK_PATH,
        TASK_REF,
        "36 reviewed samples",
        "72 model calls",
        "eight positive summary claims",
        "two contradiction controls",
        "one source-supported summary-omission control",
        "one both-context-unanswerable control",
        "8/2/1/1",
        "--sample-id aapl-a01",
        "--max-samples 1 --max-connections 1",
        "ollama/gemma4:e2b",
        "ollama/gemma4:e4b",
        "ticker, expected answer, category, materiality, and proposition kind",
    ):
        assert required in normalized_section
    normalized = " ".join(section.lower().split())
    assert "do not evaluate proposition generation" in normalized
    assert "score an arbitrary candidate summary" in normalized
    assert "do not use `--no-log-samples`" in normalized


def test_smoke_guide_uses_stable_ids_sequential_limits_and_separate_logs() -> None:
    guide = SMOKE_RUN.read_text(encoding="utf-8")
    normalized_guide = " ".join(guide.split())
    assert TASK_REF in guide
    assert "--sample-id aapl-a01" in guide
    assert guide.count("--max-samples 1 --max-connections 1") == 3
    assert "logs/milestone_04c3/e2b" in guide
    assert "logs/milestone_04c3/e4b" in guide
    assert "36 samples" in guide and "72 calls" in guide
    for required in (
        "requested model", "provider-reported model", "runtime errors",
        "malformed responses", "one model at a time", "Do not use",
    ):
        assert required in normalized_guide
