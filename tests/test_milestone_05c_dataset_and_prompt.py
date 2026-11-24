import json
from collections import Counter

import pytest

from inspect_finance_evals.evals import milestone_05c_multiple_retrieval as m5c


def test_dataset_has_locked_balanced_distribution_and_ground_truth() -> None:
    samples = m5c.load_samples()
    assert [sample.id for sample in samples] == [case["id"] for case in m5c.CASES]
    assert Counter(sample.metadata["group"] for sample in samples) == {"same_tool": 6, "mixed_tool": 6}
    assert Counter((sample.metadata["group"], len(sample.metadata["expected_requests"])) for sample in samples) == {
        ("same_tool", 2): 4, ("same_tool", 3): 2, ("mixed_tool", 2): 4, ("mixed_tool", 3): 2}
    for sample in samples:
        metadata = sample.metadata
        requests = metadata["expected_requests"]
        assert len({item["request_id"] for item in requests}) == len(requests)
        assert metadata["minimum_call_count"] == len(requests)
        assert metadata["expected_results"] == json.loads(sample.target)["results"]
        assert metadata["fixture_version"] == m5c.FIXTURE["version"]
        assert all(item["value"] and item["source_identity"] for item in requests)


def test_prompt_states_natural_unordered_contract_without_leaking_values_or_calls() -> None:
    for sample in m5c.load_samples():
        prompt = sample.input
        assert "first assistant response containing no native tool calls is final" in prompt
        assert "Array order does not matter" in prompt
        assert "SYNTHETIC_VALUE_A" in prompt
        assert "response_schema" not in prompt
        assert not any(name in prompt for name in m5c.TOOL_NAMES)
        for item in sample.metadata["expected_requests"]:
            assert item["request_id"] in prompt
            assert item["value"] not in prompt


def test_case_validation_rejects_collapsed_unavailable_and_misgrouped_cases() -> None:
    duplicate = list(m5c.CASES)
    repeated_call = {**duplicate[0]["requests"][0], "request_id": "another_id"}
    duplicate[0] = {**duplicate[0], "requests": (duplicate[0]["requests"][0], repeated_call)}
    with pytest.raises(ValueError, match="distinct calls"):
        m5c.validate_cases(duplicate)

    unavailable = list(m5c.CASES)
    broken_request = {**unavailable[0]["requests"][0], "value": None}
    unavailable[0] = {**unavailable[0], "requests": (broken_request, unavailable[0]["requests"][1])}
    with pytest.raises(ValueError, match="successful evidence"):
        m5c.validate_cases(unavailable)

    misgrouped = list(m5c.CASES)
    mixed_request = m5c.CASES[6]["requests"][1]
    misgrouped[0] = {**misgrouped[0], "requests": (misgrouped[0]["requests"][0], mixed_request)}
    with pytest.raises(ValueError, match="tool grouping"):
        m5c.validate_cases(misgrouped)
