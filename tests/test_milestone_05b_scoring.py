import json

from inspect_ai.model import ChatMessageAssistant

from inspect_finance_evals.evals import milestone_05b_tool_selection as m5b


def _call(function, arguments, result=None, *, parse_error=None):
    return {"id": "c", "function": function, "arguments": arguments, "parse_error": parse_error,
            "type": "function", "generation": 1, "executed": result is not None, "result": result}


def _result(payload, error=None):
    return {"tool_call_id": "c", "function": "x", "content": json.dumps(payload), "error": error}


def _trace(calls, final, **kwargs):
    return {"generations": [], "calls": calls, "unmatched_results": [], "final_completion": final,
            "stopping_reason": kwargs.get("stopping_reason", "natural_no_call"),
            "forced_finalization": kwargs.get("forced_finalization", False), "tool_generations": kwargs.get("tool_generations", 2)}


def test_clean_recovered_coincidental_and_malformed_diagnostics() -> None:
    metadata = m5b.load_samples()[0].metadata
    expected = metadata["expected_answer"]
    evidence = {"status": "ok", "value": expected["value"]}
    correct = _call(metadata["expected_call"]["function"], metadata["expected_call"]["arguments"], _result(evidence))
    values, details = m5b.evaluate_trace(_trace([correct], json.dumps(expected)), metadata, expected)
    assert values["task_complete"] == values["clean_completion"] == 1
    assert values["recovered_completion"] == 0 and details["unnecessary_call_count"] == 0

    wrong = _call("get_company_profile", {"ticker": "AAPL"}, _result({"status": "ok", "sector": "Technology"}))
    values, details = m5b.evaluate_trace(_trace([wrong, correct], json.dumps(expected)), metadata, expected)
    assert values["task_complete"] == values["recovered_completion"] == 1
    assert values["clean_completion"] == values["first_attempt_correct"] == 0
    assert details["unnecessary_call_count"] == 1

    values, _ = m5b.evaluate_trace(_trace([], json.dumps(expected)), metadata, expected)
    assert values["answer_correct"] == 1
    assert values["required_evidence_obtained"] == values["grounded"] == values["task_complete"] == 0
    values, _ = m5b.evaluate_trace(_trace([correct], "answer: nope"), metadata, expected)
    assert values["required_evidence_obtained"] == 1
    assert values["json_valid"] == values["schema_valid"] == values["task_complete"] == 0


def test_unavailable_and_abstention_are_distinct_and_grounded() -> None:
    unavailable_metadata = m5b.load_samples()[12].metadata
    evidence = {"status": "unavailable"}
    call = _call(unavailable_metadata["expected_call"]["function"], unavailable_metadata["expected_call"]["arguments"], _result(evidence))
    expected = {"error": "data_unavailable"}
    values, _ = m5b.evaluate_trace(_trace([call], json.dumps(expected)), unavailable_metadata, expected)
    assert values["required_evidence_obtained"] == values["grounded"] == values["task_complete"] == 1

    abstain_metadata = m5b.load_samples()[13].metadata
    expected = {"error": "no_applicable_tool"}
    values, _ = m5b.evaluate_trace(_trace([], json.dumps(expected), tool_generations=1), abstain_metadata, expected)
    assert values["disposition_correct"] == values["grounded"] == values["task_complete"] == 1
    values, details = m5b.evaluate_trace(_trace([call], json.dumps(expected)), abstain_metadata, expected)
    assert values["answer_correct"] == 1
    assert values["disposition_correct"] == values["grounded"] == values["task_complete"] == 0
    assert details["unnecessary_call_count"] == 1


def test_union_schema_rejects_extra_keys_and_wrong_error() -> None:
    for text in ('{"value":"x","error":"data_unavailable"}', '{"error":"other"}', '{"value":""}', '[]', '154859000'):
        _, json_valid, schema_valid = m5b._parse_final(text)
        assert json_valid and not schema_valid

    metadata = m5b.load_samples()[0].metadata
    evidence = _result({"status": "ok", "value": "154,859,000"})
    call = _call(metadata["expected_call"]["function"], metadata["expected_call"]["arguments"], evidence)
    values, _ = m5b.evaluate_trace(_trace([call], "154859000"), metadata, metadata["expected_answer"])
    assert values["json_valid"] == 1
    assert values["schema_valid"] == values["grounded"] == values["task_complete"] == 0


def test_trace_scores_visible_json_without_provider_reasoning_wrapper() -> None:
    message = ChatMessageAssistant(content=[
        {"type": "reasoning", "reasoning": "No offered interface provides dividend yield."},
        {"type": "text", "text": '{"error":"no_applicable_tool"}'},
    ])
    metadata = m5b.load_samples()[13].metadata
    trace = m5b.extract_trace([message], '{"error":"no_applicable_tool"}', {
        "stopping_reason": "natural_no_call", "forced_finalization": False, "tool_generations": 1,
    })
    assert trace["generations"][0]["reasoning"] == "No offered interface provides dividend yield."
    assert trace["final_completion"] == '{"error":"no_applicable_tool"}'
    values, _ = m5b.evaluate_trace(trace, metadata, {"error": "no_applicable_tool"})
    assert values["json_valid"] == values["schema_valid"] == 1
    assert values["answer_correct"] == values["grounded"] == values["task_complete"] == 1
