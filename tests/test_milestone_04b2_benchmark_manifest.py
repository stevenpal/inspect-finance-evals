from copy import deepcopy
import hashlib
import json
from pathlib import Path
import socket

import pytest

from inspect_finance_evals.evals.milestone_04b1_source_supported_baseline_evaluation import (
    ERROR_TAXONOMY,
)
from inspect_finance_evals.evals.milestone_04a1_structured_transcript_summaries import (
    CATEGORY_KEYS,
    DATA_DIR,
    parse_transcript_paragraphs,
)


BENCHMARK_DIR = (
    Path(__file__).resolve().parents[1]
    / "data"
    / "holistic_summary_benchmark"
    / "v1"
)
SOURCE_SUPPORTED_FIXTURE_DIGESTS = {
    "source_supported/aapl_fy2026_q3.json": (
        "2d934d441d70c4182b112f65fa9cc10512a79509a6642f3db95ee87d3996f557"
    ),
    "source_supported/goog_fy2026_q2.json": (
        "f9d3084521b0be3256d708c31a6142fb8388d4808e69e44f94e4961127554a1b"
    ),
    "source_supported/msft_fy2026_q4.json": (
        "5d3a1301865bd0fda2a6ef9b9ae5e4a6fc89a6ded0eceeee9b6bb3e93dbdbd3e"
    ),
}
HIDDEN_LABEL_FIELDS = {
    "affected_category",
    "source_supported_claim",
    "mutated_claim",
    "expected_error_type",
    "evidence_paragraphs",
}


def _manifest() -> dict[str, object]:
    return json.loads((BENCHMARK_DIR / "manifest.json").read_text(encoding="utf-8"))


def test_manifest_has_three_source_supported_and_nine_single_mutation_cases() -> None:
    manifest = _manifest()
    cases = manifest["cases"]
    source_supported = [
        case for case in cases if case.get("kind") == "source_supported"
    ]
    mutations = [case for case in cases if case.get("kind") == "single_mutation"]

    assert manifest["benchmark_id"] == "holistic-summary-evaluator-benchmark"
    assert manifest["benchmark_version"] == "1.0.0"
    assert manifest["evaluator_protocol"] == {
        "id": "milestone-04b-holistic-summary-evaluator",
        "revision": "1.0.0",
    }
    assert len(cases) == 12
    assert len(source_supported) == 3
    assert len(mutations) == 9
    assert len({case["id"] for case in cases}) == 12


def test_source_supported_fixture_content_remains_frozen() -> None:
    manifest = _manifest()
    source_supported_paths = {
        case["summary_file"]
        for case in manifest["cases"]
        if case.get("kind") == "source_supported"
    }

    assert source_supported_paths == set(SOURCE_SUPPORTED_FIXTURE_DIGESTS)
    for relative_path, expected_digest in SOURCE_SUPPORTED_FIXTURE_DIGESTS.items():
        fixture = BENCHMARK_DIR / relative_path
        assert hashlib.sha256(fixture.read_bytes()).hexdigest() == expected_digest


def test_mutations_cover_each_fixed_error_type_once() -> None:
    mutations = [
        case
        for case in _manifest()["cases"]
        if case.get("kind") == "single_mutation"
    ]

    assert len(mutations) == len(ERROR_TAXONOMY)
    assert sorted(
        case["hidden_label"]["expected_error_type"] for case in mutations
    ) == sorted(ERROR_TAXONOMY)


def test_each_mutation_has_one_label_and_a_valid_source_supported_partner() -> None:
    cases = _manifest()["cases"]
    source_supported_ids = {
        case["id"] for case in cases if case.get("kind") == "source_supported"
    }
    mutations = [case for case in cases if case.get("kind") == "single_mutation"]

    assert len(mutations) == 9
    for case in mutations:
        assert case["source_supported_partner"] in source_supported_ids
        assert isinstance(case.get("hidden_label"), dict)
        assert set(case["hidden_label"]) == HIDDEN_LABEL_FIELDS


def test_each_candidate_differs_only_by_its_one_labeled_mutation() -> None:
    cases = _manifest()["cases"]
    cases_by_id = {case["id"]: case for case in cases}

    for case in cases:
        if case.get("kind") != "single_mutation":
            continue
        partner = cases_by_id[case["source_supported_partner"]]
        source_supported = json.loads(
            (BENCHMARK_DIR / partner["summary_file"]).read_text(encoding="utf-8")
        )
        candidate = json.loads(
            (BENCHMARK_DIR / case["summary_file"]).read_text(encoding="utf-8")
        )
        label = case["hidden_label"]
        category = label["affected_category"]
        expected = deepcopy(source_supported)
        source_supported_text = expected[category]["text"]

        assert tuple(candidate) == CATEGORY_KEYS
        assert label["source_supported_claim"] in source_supported_text
        if label["mutated_claim"] is None:
            assert label["expected_error_type"] == "material_omission"
            expected[category]["text"] = source_supported_text.replace(
                f", and {label['source_supported_claim']}", ""
            )
            assert label["source_supported_claim"] not in candidate[category]["text"]
        else:
            expected[category]["text"] = source_supported_text.replace(
                label["source_supported_claim"], label["mutated_claim"]
            )
            assert label["mutated_claim"] in candidate[category]["text"]

        assert candidate == expected


def test_all_labeled_evidence_paragraphs_exist_in_the_local_transcript() -> None:
    for case in _manifest()["cases"]:
        if case.get("kind") != "single_mutation":
            continue
        transcript = (DATA_DIR / case["source_file"]).read_text(encoding="utf-8")
        available = parse_transcript_paragraphs(transcript)
        evidence = case["hidden_label"]["evidence_paragraphs"]

        assert evidence
        assert len(evidence) == len(set(evidence))
        assert all(paragraph in available for paragraph in evidence)


def test_all_benchmark_content_loads_with_network_access_disabled(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def reject_network(*args: object, **kwargs: object) -> None:
        del args, kwargs
        raise AssertionError("benchmark loading attempted network access")

    monkeypatch.setattr(socket, "create_connection", reject_network)
    manifest = _manifest()

    assert len(manifest["cases"]) == 12
    for case in manifest["cases"]:
        summary_path = BENCHMARK_DIR / case["summary_file"]
        assert summary_path.is_file()
        assert isinstance(json.loads(summary_path.read_text(encoding="utf-8")), dict)
