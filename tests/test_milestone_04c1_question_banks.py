import copy
import json
from pathlib import Path

import pytest

from inspect_finance_evals.evals import milestone_04c1_fixed_question_coverage as qag


def test_all_frozen_banks_and_cross_references_validate_offline() -> None:
    loaded = qag.load_and_validate_benchmark()
    assert set(loaded["transcripts"]) == {"AAPL", "MSFT", "GOOG"}
    for artifacts in loaded["transcripts"].values():
        assert 24 <= artifacts["distribution"]["question_count"] <= 36
        assert all(artifacts["distribution"]["category_counts"].values())
        assert all(artifacts["distribution"]["materiality_counts"].values())


def test_stable_ids_size_enums_and_evidence_references() -> None:
    loaded = qag.load_and_validate_benchmark()
    bank = loaded["transcripts"]["AAPL"]["bank"]
    transcript = (qag.DATA_DIR / bank["source_file"]).read_text()
    for mutation, message in (
        (lambda value: value["questions"][0].__setitem__("id", "renumbered"), "unstable"),
        (lambda value: value["questions"].__delitem__(slice(0, 2)), "question count"),
        (lambda value: value["questions"][0].__setitem__("category", "other"), "invalid category"),
        (lambda value: value["questions"][0].__setitem__("materiality", "highest"), "invalid materiality"),
        (lambda value: value["questions"][0].__setitem__("transcript_evidence", [9999]), "unavailable"),
    ):
        changed = copy.deepcopy(bank)
        mutation(changed)
        with pytest.raises(ValueError, match=message):
            qag.validate_bank(changed, transcript)


def test_baselines_cover_exact_bank_and_use_locked_statuses() -> None:
    loaded = qag.load_and_validate_benchmark()["transcripts"]["MSFT"]
    ids = {item["id"] for item in loaded["bank"]["questions"]}
    baseline = copy.deepcopy(loaded["baseline"])
    baseline["statuses"].pop(next(iter(ids)))
    with pytest.raises(ValueError, match="exactly match"):
        qag.validate_baseline(baseline, ids, "MSFT-source-supported-v2")
    baseline = copy.deepcopy(loaded["baseline"])
    baseline["statuses"][next(iter(ids))] = "unknown"
    with pytest.raises(ValueError, match="invalid expected status"):
        qag.validate_baseline(baseline, ids, "MSFT-source-supported-v2")


def test_sparse_overrides_inherit_and_multi_mutations_compose() -> None:
    loaded = qag.load_and_validate_benchmark()["transcripts"]
    aapl = loaded["AAPL"]
    cases = {case["case_id"]: case for case in aapl["overrides"]["cases"]}
    multi = cases["AAPL-numeric-and-attribution-v2"]
    assert {item["question_id"] for item in multi["overrides"]} == {"aapl-q01", "aapl-q03"}
    inherited = dict(aapl["baseline"]["statuses"])
    inherited.update({item["question_id"]: item["status"] for item in multi["overrides"]})
    assert inherited["aapl-q01"] == "contradicted"
    assert inherited["aapl-q04"] == aapl["baseline"]["statuses"]["aapl-q04"]


def test_invalid_and_missing_mutation_links_fail() -> None:
    loaded = qag.load_and_validate_benchmark()
    artifacts = loaded["transcripts"]["GOOG"]
    four_b = json.loads((qag.QAG_DIR.parents[1] / loaded["manifest"]["four_b"]["manifest_file"]).read_text())
    cases = {case["id"]: case for case in four_b["cases"] if case["ticker"] == "GOOG"}
    ids = {item["id"] for item in artifacts["bank"]["questions"]}
    changed = copy.deepcopy(artifacts["overrides"])
    changed["cases"][0]["overrides"][0]["mutation_ids"] = []
    with pytest.raises(ValueError, match="missing mutation link"):
        qag.validate_overrides(changed, ids, cases)


def test_changed_digest_fails_before_content_is_used(monkeypatch, tmp_path: Path) -> None:
    manifest = copy.deepcopy(qag.load_and_validate_benchmark()["manifest"])
    manifest["transcripts"]["AAPL"]["bank"]["sha256"] = "0" * 64
    path = tmp_path / "manifest.json"
    path.write_text(json.dumps(manifest))
    monkeypatch.setattr(qag, "MANIFEST_PATH", path)
    with pytest.raises(ValueError, match="digest mismatch"):
        qag.load_and_validate_benchmark()


def test_adjudication_represents_every_frozen_artifact() -> None:
    manifest = qag.load_and_validate_benchmark()["manifest"]
    adjudication = (qag.QAG_DIR / "ADJUDICATION.md").read_text()
    for ticker, entry in manifest["transcripts"].items():
        assert ticker in adjudication
        for kind in ("bank", "baseline", "overrides"):
            assert entry[kind]["file"] in adjudication
