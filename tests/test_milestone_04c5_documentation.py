from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
README = ROOT / "README.md"
SMOKE_RUN = ROOT / "data" / "qag_alignment_benchmark" / "v1" / "4C5_SMOKE_RUN.md"


def test_readme_documents_commands_and_boundaries() -> None:
    guide = README.read_text(encoding="utf-8")
    for required in (
        "milestone_04c5_end_to_end_qag.py@end_to_end_qag", "aapl-end-to-end-qag",
        "generator_model=ollama/gemma4:e4b", "answerer_model=ollama/gemma4:e2b",
        "42 through 74", "coverage", "alignment", "generating-context",
        "logs/milestone_04c5",
    ):
        assert required in guide


def test_smoke_checklist_records_roles_volume_timing_failures_and_logs() -> None:
    checklist = SMOKE_RUN.read_text(encoding="utf-8")
    for required in (
        "Generator model", "Answerer model", "Source-derived proposition count",
        "Summary-derived proposition count", "Attempted calls", "Elapsed time",
        "Runtime failures", "Inspect log", "Do not import or rerun",
    ):
        assert required in checklist
