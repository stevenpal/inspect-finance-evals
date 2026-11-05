from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
README = (ROOT / "README.md").read_text(encoding="utf-8")
ADJUDICATION = (
    ROOT / "data" / "holistic_summary_benchmark" / "v2" / "ADJUDICATION.md"
).read_text(encoding="utf-8")


def test_documentation_marks_protocol_revisions_incompatible() -> None:
    for document in (README, ADJUDICATION):
        normalized = document.lower()
        assert "protocol v1" in normalized
        assert "protocol v2" in normalized
        assert "not" in normalized and "comparable" in normalized


def test_examples_choose_the_most_specific_error_type() -> None:
    normalized = ADJUDICATION.lower()

    assert "wrong_company`, not" in normalized
    assert "guidance_as_achieved`, not `reversed_relationship`" in normalized
    assert "most-specific" in normalized


def test_product_or_segment_example_precedes_numeric_mismatch() -> None:
    for document in (README, ADJUDICATION):
        normalized = document.lower()
        assert "transcript-supported" in normalized
        assert "wrong_product_or_segment" in normalized
        assert "incorrect_numeric_value" in normalized
        assert "correctly attributed" in normalized


def test_examples_do_not_treat_optional_useful_facts_as_omissions() -> None:
    for document in (README, ADJUDICATION):
        normalized = document.lower()
        assert "useful" in normalized
        assert "not `material_omission`" in normalized
        assert "visible minimum requirement" in normalized


def test_documentation_states_learning_oriented_limits() -> None:
    for document in (README, ADJUDICATION):
        normalized = document.lower()
        assert "learning" in normalized
        assert "repeatability" in normalized
        assert (
            "reliable class rates" in normalized
            or "reliable per-class rates" in normalized
        )

