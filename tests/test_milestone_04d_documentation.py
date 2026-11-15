from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def test_readme_documents_roles_gating_calls_and_commands() -> None:
    text = (ROOT / "README.md").read_text(encoding="utf-8")
    required = (
        "milestone_04d_model_generated_summary_qag.py@model_generated_summary_qag",
        "aapl-model-generated-summary-qag",
        "msft-model-generated-summary-qag",
        "goog-model-generated-summary-qag",
        "summarizer_model=ollama/qwen3.5:4b",
        "generator_model=ollama/gemma4:e4b",
        "answerer_model=ollama/gemma4:e2b",
        "43 through 75",
        "one summary call",
        "valid JSON",
        "four-category schema",
        "Do not combine summary",
        "logs/milestone_04d",
        "4D_SMOKE_RUN.md",
        "metadata.aggregate.paths.coverage",
        "metadata.aggregate.paths.alignment",
        "contradiction: $c.outcomes.contradicted",
        "omission: $c.outcomes.omitted",
        "unsupported: $a.outcomes.unsupported",
        "The alignment denominator",
    )
    assert all(item in text for item in required)


def test_smoke_checklist_is_complete_from_one_log() -> None:
    text = (ROOT / "data/qag_alignment_benchmark/v1/4D_SMOKE_RUN.md").read_text(encoding="utf-8")
    required = (
        "Summarizer model", "Generator model", "Answerer model",
        "Summary eligible", "Eligibility reasons", "propositions",
        "Coverage numerator", "Alignment numerator", "Attempted / completed",
        "elapsed time", "Inspect log", "not_executed",
    )
    assert all(item in text for item in required)
