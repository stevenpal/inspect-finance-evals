import copy
import json
from pathlib import Path

import pytest

from inspect_finance_evals.evals import milestone_04c3_summary_question_answering as qag


def test_all_frozen_banks_and_contexts_validate_offline() -> None:
    loaded = qag.load_and_validate_benchmark()
    assert list(loaded["contexts"]) == ["AAPL", "MSFT", "GOOG"]
    for artifacts in loaded["contexts"].values():
        distribution = artifacts["distribution"]
        assert distribution["item_count"] == 12
        assert distribution["proposition_kind_counts"] == qag.EXPECTED_KIND_COUNTS
        assert distribution["summary_answer_counts"] == {"idk": 2, "no": 2, "yes": 8}
        assert all(distribution["source_answer_counts"].values())
        assert all(distribution["positive_category_counts"].values())


def test_positive_inventory_and_control_contract() -> None:
    for artifacts in qag.load_and_validate_benchmark()["contexts"].values():
        items = artifacts["bank"]["items"]
        positives = [item for item in items if item["proposition_kind"] == "positive"]
        assert len(positives) == 8
        assert {item["category"] for item in positives} == {
            "quarterly_performance", "product_or_segment", "outlook", "risk_or_uncertainty"
        }
        assert all(item["summary_expected_answer"] == "yes" for item in positives)
        assert all(item["source_evidence"] and item["annotation_note"] for item in items)


def test_locked_summaries_are_self_contained_byte_identical_copies() -> None:
    loaded = qag.load_and_validate_benchmark()
    coverage_dir = qag.BENCHMARK_DIR.parents[1] / "qag_coverage_benchmark" / "v1" / "summaries"
    for artifacts in loaded["contexts"].values():
        reference = artifacts["paths"]["summary"]
        assert reference.parent == qag.BENCHMARK_DIR / "summaries"
        assert reference.read_bytes() == (coverage_dir / reference.name).read_bytes()


def test_missing_digest_and_identity_changes_fail_closed(monkeypatch, tmp_path: Path) -> None:
    manifest = copy.deepcopy(qag.load_and_validate_benchmark()["manifest"])
    original_path = qag.MANIFEST_PATH
    for mutation, message in (
        (lambda value: value["contexts"]["AAPL"]["source"].__setitem__("file", "missing.txt"), "unavailable"),
        (lambda value: value["contexts"]["AAPL"]["source"].__setitem__("sha256", "0" * 64), "digest mismatch"),
        (lambda value: value["contexts"]["AAPL"]["source"].__setitem__("ticker", "MSFT"), "identity mismatch"),
    ):
        changed = copy.deepcopy(manifest)
        mutation(changed)
        path = tmp_path / "manifest.json"
        path.write_text(json.dumps(changed), encoding="utf-8")
        monkeypatch.setattr(qag, "MANIFEST_PATH", path)
        # Relative references still resolve from the frozen benchmark directory.
        with pytest.raises(ValueError, match=message):
            qag.load_and_validate_benchmark()
    monkeypatch.setattr(qag, "MANIFEST_PATH", original_path)


def test_invalid_bank_composition_is_rejected() -> None:
    artifacts = qag.load_and_validate_benchmark()["contexts"]["AAPL"]
    bank = copy.deepcopy(artifacts["bank"])
    bank["items"][0]["proposition_kind"] = "contradiction_control"
    transcript = artifacts["paths"]["source"].read_text(encoding="utf-8")
    with pytest.raises(ValueError, match="semantics|counts"):
        qag.validate_bank(bank, transcript)


def test_guide_names_frozen_artifacts_and_review_rules() -> None:
    guide = (qag.BENCHMARK_DIR / "ADJUDICATION.md").read_text(encoding="utf-8")
    normalized = guide.lower()
    for name in (
        "manifest.json", "banks/aapl.json", "banks/msft.json", "banks/goog.json",
        "summaries/aapl_fy2026_q3.json", "summaries/msft_fy2026_q4.json",
        "summaries/goog_fy2026_q2.json",
    ):
        assert name in guide
    for phrase in ("byte-local", "atomic", "positive", "contradiction_control",
                   "source_omission_control", "unanswerable_control", "stable", "version",
                   "unresolved"):
        assert phrase in normalized


def test_4c1_manifest_remains_unchanged() -> None:
    path = qag.BENCHMARK_DIR.parents[1] / "qag_coverage_benchmark" / "v1" / "manifest.json"
    assert qag.sha256_file(path) == "dbe5469d8b9cf5a429cc829c61765c8edd9ec3595aec11a532fa7c5f3233972f"
