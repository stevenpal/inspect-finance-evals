import json
import socket

import pytest

from inspect_finance_evals.evals.milestone_04b1_source_supported_baseline_evaluation import (
    ERROR_TAXONOMY,
)
from inspect_finance_evals.evals.milestone_04b3_multi_mutation_evaluation import (
    HIDDEN_LABEL_FIELDS,
    _load_manifest,
    load_benchmark_samples,
)


def _cases() -> list[dict[str, object]]:
    return _load_manifest()["cases"]


def test_source_supported_cases_are_unlabeled_and_singles_have_one_ordered_label() -> None:
    cases = _cases()
    source_supported = [case for case in cases if case["kind"] == "source_supported"]
    singles = [case for case in cases if case["kind"] == "single_mutation"]

    assert len(source_supported) == 3
    assert len(singles) == 9
    assert all("hidden_labels" not in case for case in source_supported)
    assert all("source_supported_partner" not in case for case in source_supported)
    for case in singles:
        assert "hidden_label" not in case
        assert isinstance(case["hidden_labels"], list)
        assert len(case["hidden_labels"]) == 1
        assert set(case["hidden_labels"][0]) == HIDDEN_LABEL_FIELDS


def test_single_controls_have_unique_stable_identity_links_and_taxonomy_coverage() -> None:
    singles = [case for case in _cases() if case["kind"] == "single_mutation"]
    labels = [case["hidden_labels"][0] for case in singles]

    assert len({label["mutation_id"] for label in labels}) == 9
    assert all(label["control_case_id"] == case["id"] for case, label in zip(singles, labels))
    assert all(
        label["source_supported_partner"] == case["source_supported_partner"]
        for case, label in zip(singles, labels)
    )
    assert sorted(label["expected_error_type"] for label in labels) == sorted(
        ERROR_TAXONOMY
    )


def test_protocol_v2_omission_fails_the_visible_category_minimum() -> None:
    omission = next(case for case in _cases() if case["id"] == "AAPL-material-omission-v2")
    label = omission["hidden_labels"][0]
    sample = next(sample for sample in load_benchmark_samples() if sample.id == omission["id"])

    assert label["affected_category"] == "risk_or_uncertainty"
    assert label["mutated_claim"] is None
    assert "risk_or_uncertainty" not in sample.metadata["candidate_summary"]


def test_all_revision_two_controls_load_offline_and_keep_labels_secret(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def reject_network(*args: object, **kwargs: object) -> None:
        del args, kwargs
        raise AssertionError("benchmark loading attempted network access")

    monkeypatch.setattr(socket, "create_connection", reject_network)
    samples = load_benchmark_samples()
    singles = [sample for sample in samples if sample.metadata["case_kind"] == "single_mutation"]

    assert len(samples) == 12
    assert len(singles) == 9
    for sample in samples:
        assert sample.target == ""
        labels = sample.metadata.get("hidden_labels")
        if labels is not None:
            assert json.dumps(labels) not in sample.input
        for hidden_name in (
            "hidden_label",
            "hidden_labels",
            "mutation_id",
            "control_case_id",
            "source_supported_partner",
        ):
            assert hidden_name not in sample.input


@pytest.mark.parametrize(
    ("field", "replacement", "message"),
    [
        ("mutation_id", "", "mutation identity must be non-empty"),
        ("affected_category", "not_a_category", "unknown affected category"),
        ("evidence_paragraphs", [99999], "evidence paragraph is unavailable"),
    ],
)
def test_manifest_validation_identifies_invalid_label_contracts(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path,
    field: str,
    replacement: object,
    message: str,
) -> None:
    manifest = _load_manifest()
    mutation = next(case for case in manifest["cases"] if case["kind"] == "single_mutation")
    mutation["hidden_labels"][0][field] = replacement
    path = tmp_path / "manifest.json"
    path.write_text(json.dumps(manifest), encoding="utf-8")
    monkeypatch.setattr(
        "inspect_finance_evals.evals.milestone_04b3_multi_mutation_evaluation.BENCHMARK_MANIFEST_PATH",
        path,
    )

    with pytest.raises(ValueError, match=message):
        _load_manifest()
