from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
BENCHMARK_DIR = ROOT / "data" / "qag_coverage_benchmark" / "v1"
REVIEW_GUIDE = BENCHMARK_DIR / "4C2_REVIEW.md"
REVIEW_TEMPLATE = BENCHMARK_DIR / "4C2_REVIEW_RECORD_TEMPLATE.md"
MILESTONE = ROOT / "docs" / "Milestone-04-Details.md"


def test_review_materials_cover_item_and_set_level_judgments() -> None:
    guide = REVIEW_GUIDE.read_text(encoding="utf-8").lower()
    template = REVIEW_TEMPLATE.read_text(encoding="utf-8").lower()
    for term in (
        "source support",
        "evidence sufficiency",
        "atomicity",
        "factual fidelity",
        "category",
        "materiality",
        "duplication",
        "category breadth",
        "prioritization",
        "redundancy",
        "material-fact recovery",
    ):
        assert term in guide
    for term in (
        "support",
        "evidence sufficiency",
        "atomicity",
        "fidelity",
        "category",
        "materiality",
        "duplicate",
        "set-level review",
    ):
        assert term in template


def test_review_comparison_uses_only_source_yes_and_keeps_ambiguity_manual() -> None:
    for document in (REVIEW_GUIDE, REVIEW_TEMPLATE):
        normalized = document.read_text(encoding="utf-8").lower()
        assert "source_expected_answer" in normalized
        assert "`yes`" in normalized
        assert "source-`no`" in normalized
        assert "source-`idk`" in normalized
        assert "ambiguous" in normalized
        assert "automatic" in normalized
        assert "aggregate coverage score" in normalized


def test_milestone_documents_runnable_source_only_generation_boundary() -> None:
    milestone = MILESTONE.read_text(encoding="utf-8")
    section = milestone.split(
        "### 4C.2: Fixed-source, fixed-summary, source-derived question generation",
        maxsplit=1,
    )[1].split("### 4C.3:", maxsplit=1)[0]
    for required in (
        "source_question_generation.py@source_question_generation",
        "three source-only calls",
        "`questions`",
        "`proposition`",
        "`category`",
        "`materiality`",
        "`source_evidence`",
        "--max-samples 1 --max-connections 1",
        "4C2_REVIEW.md",
    ):
        assert required in section
    normalized = " ".join(section.lower().split())
    assert "does not run question answering" in normalized
    assert "does not emit an aggregate coverage score" in normalized
    assert "locked summary is not included" in normalized
