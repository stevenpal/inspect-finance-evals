import json
import socket
from pathlib import Path

import pytest

from inspect_finance_evals.evals.milestone_04b3_multi_mutation_evaluation import (
    MULTI_MUTATION_ROLES,
    _load_manifest,
    load_benchmark_samples,
)


def _multi_cases() -> list[dict[str, object]]:
    return [
        case for case in _load_manifest()["cases"] if case["kind"] == "multi_mutation"
    ]


def test_exactly_six_multi_cases_cover_every_declared_role() -> None:
    cases = _multi_cases()
    declared_roles = {role for case in cases for role in case["roles"]}

    assert len(cases) == 6
    assert declared_roles == MULTI_MUTATION_ROLES
    assert sum("same_category" in case["roles"] for case in cases) == 2
    assert sum("cross_category" in case["roles"] for case in cases) >= 2
    assert all(len(case["hidden_labels"]) == 2 for case in cases)


def test_multi_labels_are_unique_localizable_isolated_controls() -> None:
    manifest = _load_manifest()
    cases_by_id = {case["id"]: case for case in manifest["cases"]}

    for case in _multi_cases():
        labels = case["hidden_labels"]
        assert len({label["mutation_id"] for label in labels}) == len(labels)
        for label in labels:
            control = cases_by_id[label["control_case_id"]]
            assert control["kind"] == "single_mutation"
            assert control["hidden_labels"] == [label]
            assert control["source_supported_partner"] == case["source_supported_partner"]


def test_every_multi_learning_question_and_constituent_is_documented() -> None:
    adjudication = (
        Path(__file__).resolve().parents[1]
        / "data"
        / "holistic_summary_benchmark"
        / "v2"
        / "ADJUDICATION.md"
    ).read_text(encoding="utf-8")

    for case in _multi_cases():
        assert f"### {case['id']}" in adjudication
        assert case["learning_question"] in adjudication.replace("\n", " ")
        for label in case["hidden_labels"]:
            assert label["control_case_id"] in adjudication
            assert label["mutation_id"] in adjudication


def test_all_multi_cases_load_offline_and_keep_labels_secret(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def reject_network(*args: object, **kwargs: object) -> None:
        del args, kwargs
        raise AssertionError("benchmark loading attempted network access")

    monkeypatch.setattr(socket, "create_connection", reject_network)
    samples = load_benchmark_samples()
    multi_samples = [
        sample for sample in samples if sample.metadata["case_kind"] == "multi_mutation"
    ]

    assert len(multi_samples) == 6
    for sample in multi_samples:
        assert sample.target == ""
        assert len(sample.metadata["hidden_labels"]) == 2
        assert json.dumps(sample.metadata["hidden_labels"]) not in sample.input
        for hidden_name in (
            "hidden_labels",
            "mutation_id",
            "control_case_id",
            "source_supported_partner",
            "learning_question",
        ):
            assert hidden_name not in sample.input


@pytest.mark.parametrize(
    ("mutator", "message"),
    [
        (
            lambda case: case["hidden_labels"][1].__setitem__(
                "control_case_id", "missing-control"
            ),
            "AAPL-numeric-and-irrelevant-v2 label 1: invalid isolated control link",
        ),
        (
            lambda case: case["hidden_labels"][1].__setitem__(
                "mutation_id", case["hidden_labels"][0]["mutation_id"]
            ),
            "AAPL-numeric-and-irrelevant-v2: multi-mutation identities must be unique",
        ),
        (
            lambda case: case["hidden_labels"][1].__setitem__(
                "evidence_paragraphs", [99999]
            ),
            "AAPL-numeric-and-irrelevant-v2 label 1: evidence paragraph is unavailable",
        ),
    ],
)
def test_multi_validation_identifies_the_specific_case_and_label(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path,
    mutator,
    message: str,
) -> None:
    manifest = _load_manifest()
    case = next(
        case
        for case in manifest["cases"]
        if case["id"] == "AAPL-numeric-and-irrelevant-v2"
    )
    mutator(case)
    path = tmp_path / "manifest.json"
    path.write_text(json.dumps(manifest), encoding="utf-8")
    monkeypatch.setattr(
        "inspect_finance_evals.evals.milestone_04b3_multi_mutation_evaluation.BENCHMARK_MANIFEST_PATH",
        path,
    )

    with pytest.raises(ValueError, match=message):
        _load_manifest()
