from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
BENCHMARK = ROOT / "data" / "qag_alignment_benchmark" / "v1"


def test_review_guide_separates_structural_and_manual_judgments() -> None:
    guide = (BENCHMARK / "4C4_REVIEW.md").read_text(encoding="utf-8").lower()
    template = (BENCHMARK / "4C4_REVIEW_TEMPLATE.md").read_text(encoding="utf-8").lower()
    for phrase in (
        "proposition_count", "question_count_valid", "all_categories_present",
        "summary support", "atomicity", "factual fidelity", "category correctness",
        "duplication", "ambiguous", "unmatched valid",
    ):
        assert phrase in guide or phrase in template
    for control in ("contradiction_control", "source_omission_control", "unanswerable_control"):
        assert control in guide
    assert "not semantic quality or alignment scores" in guide


def test_readme_documents_runnable_models_and_scope() -> None:
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    section = readme.split("## Milestone 4C.4: summary-derived question generation", 1)[1]
    for value in (
        "milestone_04c4_summary_question_generation.py@summary_question_generation",
        "ollama/gemma4:e2b", "ollama/gemma4:e4b", "logs/milestone_04c4/e2b",
        "logs/milestone_04c4/e4b", "proposition_count", "all_categories_present",
        "minItems", "maxItems",
    ):
        assert value in section
    assert "does not answer propositions" in section.lower()
    assert "alignment score" in section.lower()


def test_milestone_details_lock_summary_only_three_call_boundary() -> None:
    details = (ROOT / "docs" / "Milestone-04-Details.md").read_text(encoding="utf-8")
    section = details.split("### 4C.4:", 1)[1].split("### 4C.5:", 1)[0]
    for phrase in (
        "three summary-only calls", "4 through 12", "approximately eight",
        "actual proposition count", "one presence value per category",
        "ollama/gemma4:e2b", "ollama/gemma4:e4b",
    ):
        assert phrase in section
    assert "excludes citations, transcripts" in section
    assert "aggregate alignment score" in section
