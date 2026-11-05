import copy
import json
from pathlib import Path

import pytest

from inspect_finance_evals.evals import milestone_04c1_fixed_question_coverage as qag


def test_all_frozen_banks_and_contexts_validate_offline() -> None:
    loaded = qag.load_and_validate_benchmark()
    assert set(loaded["contexts"]) == {"AAPL", "MSFT", "GOOG"}
    assert loaded["manifest"]["version"] == qag.BENCHMARK_VERSION
    for artifacts in loaded["contexts"].values():
        assert artifacts["source_path"].is_file()
        assert artifacts["summary_path"].is_file()
        assert 24 <= artifacts["distribution"]["question_count"] <= 36
        assert all(artifacts["distribution"]["category_counts"].values())
        assert all(artifacts["distribution"]["materiality_counts"].values())
        assert sum(artifacts["distribution"]["source_answer_counts"].values()) == artifacts["distribution"]["question_count"]
        assert sum(artifacts["distribution"]["summary_answer_counts"].values()) == artifacts["distribution"]["question_count"]
        assert all(artifacts["distribution"]["source_answer_counts"].values())
        assert all(artifacts["distribution"]["summary_answer_counts"].values())


def test_closed_contract_has_dual_gold_and_no_superseded_fields() -> None:
    loaded = qag.load_and_validate_benchmark()
    forbidden = {"question", "reference_answer", "statuses", "source_supported_case_id", "overrides"}
    for artifacts in loaded["contexts"].values():
        for item in artifacts["bank"]["questions"]:
            assert item["proposition"]
            assert "?" not in item["proposition"]
            assert not item["proposition"].startswith("The answer to")
            assert item["source_expected_answer"] in qag.ANSWER_ENUM
            assert item["summary_expected_answer"] in qag.ANSWER_ENUM
            assert not forbidden.intersection(item)
    assert "four_b" not in loaded["manifest"]


def test_stable_ids_enums_distributions_and_evidence_references() -> None:
    loaded = qag.load_and_validate_benchmark()["contexts"]["AAPL"]
    bank = loaded["bank"]
    transcript = loaded["source_path"].read_text(encoding="utf-8")
    for mutation, message in (
        (lambda value: value["questions"][0].__setitem__("id", "renumbered"), "unstable"),
        (lambda value: value["questions"].__delitem__(slice(0, 2)), "question count"),
        (lambda value: value["questions"][0].__setitem__("category", "other"), "invalid category"),
        (lambda value: value["questions"][0].__setitem__("materiality", "highest"), "invalid materiality"),
        (lambda value: value["questions"][0].__setitem__("source_expected_answer", "supported"), "invalid source expected answer"),
        (lambda value: value["questions"][0].__setitem__("summary_expected_answer", "unknown"), "invalid summary expected answer"),
        (lambda value: value["questions"][0].__setitem__("source_evidence", [9999]), "unavailable"),
    ):
        changed = copy.deepcopy(bank)
        mutation(changed)
        with pytest.raises(ValueError, match=message):
            qag.validate_bank(changed, transcript)


def test_all_yes_bank_is_rejected() -> None:
    loaded = qag.load_and_validate_benchmark()["contexts"]["AAPL"]
    bank = copy.deepcopy(loaded["bank"])
    for question in bank["questions"]:
        question["source_expected_answer"] = "yes"
        question["summary_expected_answer"] = "yes"
    transcript = loaded["source_path"].read_text(encoding="utf-8")
    with pytest.raises(ValueError, match="every expected answer"):
        qag.validate_bank(bank, transcript)


def test_distributions_report_each_context_independently() -> None:
    contexts = qag.load_and_validate_benchmark()["contexts"]
    for artifacts in contexts.values():
        distribution = artifacts["distribution"]
        assert set(distribution["source_answer_counts"]) == qag.ANSWER_ENUM
        assert set(distribution["summary_answer_counts"]) == qag.ANSWER_ENUM
        assert distribution["source_answer_counts"] != distribution["summary_answer_counts"]


def test_all_six_context_digests_and_ticker_period_links_are_locked() -> None:
    manifest = qag.load_and_validate_benchmark()["manifest"]
    for ticker, entry in manifest["contexts"].items():
        for kind in ("source", "summary"):
            reference = entry[kind]
            assert reference["ticker"] == ticker
            assert reference["fiscal_period"] == entry["fiscal_period"]
            assert len(reference["sha256"]) == 64


def test_invalid_context_link_fails() -> None:
    reference = copy.deepcopy(qag.load_and_validate_benchmark()["manifest"]["contexts"]["MSFT"]["summary"])
    reference["fiscal_period"] = "FY2026 Q3"
    with pytest.raises(ValueError, match="ticker-period link mismatch"):
        qag.validate_context_reference(reference, "MSFT", "FY2026 Q4")


def test_changed_source_or_summary_digest_fails_before_content_is_used(monkeypatch, tmp_path: Path) -> None:
    manifest = copy.deepcopy(qag.load_and_validate_benchmark()["manifest"])
    for kind in ("source", "summary"):
        changed = copy.deepcopy(manifest)
        changed["contexts"]["AAPL"][kind]["sha256"] = "0" * 64
        path = tmp_path / f"{kind}.json"
        path.write_text(json.dumps(changed), encoding="utf-8")
        monkeypatch.setattr(qag, "MANIFEST_PATH", path)
        with pytest.raises(ValueError, match=f"AAPL {kind} digest mismatch"):
            qag.load_and_validate_benchmark()


def test_adjudication_represents_every_frozen_artifact() -> None:
    manifest = qag.load_and_validate_benchmark()["manifest"]
    adjudication = (qag.QAG_DIR / "ADJUDICATION.md").read_text(encoding="utf-8")
    for ticker, entry in manifest["contexts"].items():
        assert ticker in adjudication
        assert entry["fiscal_period"] in adjudication
        for kind in ("bank", "source", "summary"):
            assert entry[kind]["file"] in adjudication
    for required in ("`yes`", "`no`", "`idk`", "paired-context", "human review", "Debatable", "Versioning"):
        assert required.lower() in adjudication.lower()
