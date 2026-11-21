import json
from collections import Counter

from inspect_finance_evals.evals import milestone_05b_tool_selection as m5b


def test_dataset_has_stable_locked_distribution_and_complete_expectations() -> None:
    samples = m5b.load_samples()
    assert [sample.id for sample in samples] == [case["id"] for case in m5b.CASES]
    assert Counter(sample.metadata["group"] for sample in samples) == {
        "metric": 6, "profile": 3, "price": 3, "unavailable": 1, "no_tool": 2}
    for sample in samples:
        metadata = sample.metadata
        assert metadata["expected_answer"] == json.loads(sample.target)
        assert metadata["fixture_version"] == m5b.FIXTURE["version"]
        if metadata["expected_disposition"] == "call_required":
            assert metadata["expected_call"]["function"] in m5b.TOOL_NAMES
            assert metadata["expected_call"]["arguments"]
        else:
            assert metadata["expected_call"] is None


def test_case_targets_are_one_fact_fixture_records() -> None:
    for case in m5b.CASES:
        if case["group"] == "metric":
            record = m5b.METRIC_LOOKUP[tuple(case["args"][key] for key in ("ticker", "metric", "fiscal_period"))]
            assert case["answer"] == {"value": record.value}
        elif case["group"] == "unavailable":
            record = m5b.METRIC_LOOKUP[tuple(case["args"][key] for key in ("ticker", "metric", "fiscal_period"))]
            assert record.value is None
        elif case["group"] == "profile":
            assert case["answer"]["value"] == m5b.COMPANY_LOOKUP[case["args"]["ticker"]]["profile"][case["field"]]
        elif case["group"] == "price":
            assert case["answer"]["value"] == m5b.COMPANY_LOOKUP[case["args"]["ticker"]]["prices"][case["args"]["date"]]


def test_prompt_states_protocol_without_leaking_contract_or_targets() -> None:
    samples = m5b.load_samples()
    for sample in samples:
        prompt = sample.input
        assert "first assistant response containing no native tool calls is final" in prompt
        assert "data_unavailable" in prompt and "no_applicable_tool" in prompt
        assert "SYNTHETIC_EXACT_RESULT" in prompt and "retry" not in prompt.lower()
        assert "response_schema" not in prompt and "calculator" not in prompt and "submission" not in prompt
        assert not any(name in prompt for name in m5b.TOOL_NAMES)
        expected = sample.metadata["expected_answer"].get("value")
        if expected:
            assert expected not in m5b.PROMPT_PREFIX
