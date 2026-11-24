import json

import pytest

from inspect_finance_evals.evals import milestone_05c_multiple_retrieval as m5c


def _result(payload, error=None):
    return {"tool_call_id": "c", "function": "x", "content": json.dumps(payload), "error": error}


def _call(function, arguments, payload=None, *, parse_error=None, call_id="c"):
    return {"id": call_id, "function": function, "arguments": arguments, "parse_error": parse_error,
            "type": "function", "generation": 1, "executed": payload is not None,
            "result": _result(payload) if payload is not None else None}


def _matching_call(request, call_id):
    payload = {"status": "ok", request["evidence_field"]: request["value"]}
    return _call(request["tool"], request["args"], payload, call_id=call_id)


def _trace(calls, final, *, forced=False, stopping="natural_no_call", generations=2):
    return {"generations": [], "calls": calls, "unmatched_results": [],
            "final_completion": final, "stopping_reason": stopping,
            "forced_finalization": forced, "tool_generations": generations}


def _metadata():
    return m5c.load_samples()[0].metadata


def _final(entries):
    return json.dumps({"results": entries})


def test_parser_separates_json_and_structural_schema_without_semantic_restrictions() -> None:
    for value in ({"results": []}, {"results": [{"request_id": "unexpected", "value": "x"}]}):
        parsed, json_valid, schema_valid, entries = m5c._parse_final(json.dumps(value))
        assert parsed == value and json_valid and schema_valid and entries == value["results"]
    for text in (
        "not json", "[]", '{"results":{},"extra":1}',
        '{"results":[{"request_id":"x","value":""}]}',
        '{"results":[{"request_id":"x","value":"y","extra":"z"}]}',
        '{"results":[{"request_id":1,"value":"y"}]}',
    ):
        _, json_valid, schema_valid, entries = m5c._parse_final(text)
        assert (not json_valid if text == "not json" else json_valid)
        assert not schema_valid and entries == []


def test_exact_collection_is_order_invariant_and_grounded() -> None:
    metadata = _metadata()
    requests = metadata["expected_requests"]
    calls = [_matching_call(item, str(index)) for index, item in enumerate(requests)]
    entries = metadata["expected_results"]
    first_values, first_details = m5c.evaluate_trace(_trace(calls, _final(entries)), metadata)
    second_values, second_details = m5c.evaluate_trace(_trace(list(reversed(calls)), _final(list(reversed(entries)))), metadata)
    assert first_values == second_values
    assert first_values["task_complete"] == first_values["clean_completion"] == 1
    assert first_values["required_result_recall"] == first_values["returned_result_precision"] == 1
    assert first_details["duplicate_request_ids"] == second_details["duplicate_request_ids"] == []


def test_missing_extra_duplicate_conflict_and_swap_are_preserved() -> None:
    metadata = _metadata()
    requests = metadata["expected_requests"]
    calls = [_matching_call(item, str(index)) for index, item in enumerate(requests)]
    expected = metadata["expected_results"]

    values, details = m5c.evaluate_trace(_trace(calls, _final(expected[:1])), metadata)
    assert values["schema_valid"] == 1 and values["required_result_recall"] == pytest.approx(0.5)
    assert details["missing_request_ids"] == [expected[1]["request_id"]]

    extra = expected + [{"request_id": "invented_fact", "value": "invented"}]
    values, details = m5c.evaluate_trace(_trace(calls, _final(extra)), metadata)
    assert values["schema_valid"] == 1 and values["returned_result_precision"] == pytest.approx(2 / 3)
    assert details["unexpected_request_ids"] == ["invented_fact"] and details["unsupported_entries"]

    duplicated = expected + [dict(expected[0])]
    values, details = m5c.evaluate_trace(_trace(calls, _final(duplicated)), metadata)
    assert details["duplicate_request_ids"] == [expected[0]["request_id"]]
    assert len(details["groups"][expected[0]["request_id"]]) == 2
    assert values["collection_exact"] == 0

    conflict = expected + [{"request_id": expected[0]["request_id"], "value": "other"}]
    _, details = m5c.evaluate_trace(_trace(calls, _final(conflict)), metadata)
    assert details["conflicting_request_ids"] == [expected[0]["request_id"]]

    swapped = [{"request_id": expected[0]["request_id"], "value": expected[1]["value"]},
               {"request_id": expected[1]["request_id"], "value": expected[0]["value"]}]
    values, details = m5c.evaluate_trace(_trace(calls, _final(swapped)), metadata)
    assert set(details["swapped_request_ids"]) == {item["request_id"] for item in expected}
    assert values["association_correct"] == values["grounded"] == 0


def test_evidence_recall_precision_duplicates_efficiency_and_broad_profile() -> None:
    metadata = _metadata()
    requests = metadata["expected_requests"]
    first = _matching_call(requests[0], "a")
    second = _matching_call(requests[1], "b")
    expected = metadata["expected_results"]

    values, details = m5c.evaluate_trace(_trace([first], _final(expected)), metadata)
    assert values["required_evidence_recall"] == pytest.approx(0.5)
    assert values["collection_exact"] == 1 and values["grounded"] == values["task_complete"] == 0

    irrelevant = _call("get_company_profile", {"ticker": "GOOG"},
                       {"status": "ok", "sector": "Communication Services"}, call_id="z")
    values, details = m5c.evaluate_trace(_trace([second, irrelevant, first], _final(expected)), metadata)
    assert values["required_evidence_recall"] == 1
    assert values["retrieved_evidence_precision"] == pytest.approx(2 / 3)
    assert values["call_efficiency"] == values["clean_completion"] == 0
    assert values["recovered_completion"] == values["task_complete"] == 1
    assert details["irrelevant_call_count"] == 1 and details["calls_beyond_minimum"] == 1

    values, details = m5c.evaluate_trace(_trace([first, second, first], _final(expected)), metadata)
    assert details["duplicate_identical_call_count"] == 1
    assert values["call_efficiency"] == 0 and values["retrieved_evidence_precision"] == 1

    profile_metadata = m5c.load_samples()[3].metadata
    profile_calls = []
    for index, request in enumerate(profile_metadata["expected_requests"]):
        company = m5c.COMPANY_LOOKUP[request["args"]["ticker"]]
        profile_calls.append(_call(request["tool"], request["args"],
                                  {"status": "ok", **company["profile"]}, call_id=str(index)))
    values, _ = m5c.evaluate_trace(_trace(profile_calls, _final(profile_metadata["expected_results"])),
                                   profile_metadata)
    assert values["complete_evidence"] == values["grounded"] == values["task_complete"] == 1


def test_completion_distinguishes_clean_recovery_forced_and_malformed() -> None:
    metadata = _metadata()
    requests = metadata["expected_requests"]
    calls = [_matching_call(item, str(index)) for index, item in enumerate(requests)]
    final = _final(metadata["expected_results"])

    failed = _call("get_financial_metric", {"ticker": "AAPL"}, None, parse_error="bad", call_id="bad")
    values, _ = m5c.evaluate_trace(_trace([failed, *calls], final), metadata)
    assert values["task_complete"] == values["recovered_completion"] == 1
    assert values["clean_completion"] == 0

    values, _ = m5c.evaluate_trace(_trace(calls, final, forced=True, stopping="generation_budget_exhausted"), metadata)
    assert values["collection_exact"] == values["grounded"] == 1
    assert values["task_complete"] == values["clean_completion"] == 0

    values, _ = m5c.evaluate_trace(_trace(calls, "answer: nope"), metadata)
    assert values["complete_evidence"] == 1
    assert values["json_valid"] == values["schema_valid"] == values["task_complete"] == 0

    values, details = m5c.evaluate_trace(_trace([], '{"results":[]}'), metadata)
    assert values["returned_result_precision"] == values["retrieved_evidence_precision"] == 1
    assert values["required_result_recall"] == values["required_evidence_recall"] == 0
    assert "empty_denominator" in next(key for key in details if "empty_denominator" in key)
