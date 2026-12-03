import asyncio
import json

import pytest
from inspect_ai import eval as inspect_eval
from inspect_ai.model import ChatCompletionChoice, ChatMessageAssistant, ChatMessageTool, ModelOutput, get_model
from inspect_ai.tool import ToolCall

from inspect_finance_evals.evals import milestone_05e_tool_error_recovery as m5e


SAMPLES = {sample.id: sample for sample in m5e.load_samples()}


def _lookup(key):
    return m5e.LOOKUP, m5e._lookup_args(key)


def _calculate(operands):
    return m5e.CALCULATOR, {"operation": "percentage_change", "operands": operands}


def test_ordered_fixture_and_expected_evidence():
    assert list(SAMPLES) == [
        "clean", "invalid_arguments", "tool_argument_error", "permission_denied",
        "unknown_ticker", "unsupported_metric", "unavailable_period", "transient_retry",
        "division_by_zero", "empty_result", "warning", "unit_mismatch", "fallback", "partial",
    ]
    for sample in SAMPLES.values():
        requests = sample.metadata["requests"]
        ids = [request["request_id"] for request in requests]
        assert len(set(ids)) == len(ids)
        assert all(request_id in sample.input for request_id in ids)
        assert sample.metadata["fixture_version"] == m5e.FIXTURE["version"]
        expected = json.loads(sample.target)["results"]
        for request, entry in zip(requests, expected, strict=True):
            assert entry["request_id"] == request["request_id"]
            if "value" in entry:
                record = m5e.RECORDS[tuple(request["key"])]
                assert record["source_identity"]
                assert record["value"] == entry["value"]
                assert str(entry["value"]) not in sample.input
            elif "keys" in request:
                assert all(tuple(key) in m5e.RECORDS for key in request["keys"])
            else:
                assert entry["error"] in m5e.ERRORS


def test_dispatch_and_sample_local_faults():
    async def dispatch(env, key):
        name, arguments = _lookup(key)
        return await env.dispatch(ToolCall(id="call", function=name, arguments=arguments), env.offered())

    for case_id in ("invalid_arguments", "tool_argument_error"):
        case = SAMPLES[case_id].metadata
        seed = case["seed"]
        _, dispatched, result = asyncio.run(dispatch(m5e.RecoveryTools(case), seed["key"]))
        assert dispatched == seed["dispatched"]
        assert result["error"] == seed["error"]
        assert "call again" in result["message"]
        assert "retryable" not in result

    denied = m5e.RecoveryTools(SAMPLES["permission_denied"].metadata)
    for ticker, source in (("AAPL", "primary"), (" aapl ", "PRIMARY"), ("AAPL", "archive")):
        _, dispatched, result = asyncio.run(dispatch(denied, [ticker, "total_revenue", "2024-06-30", source]))
        assert not dispatched
        assert result["error"] == "permission_denied"

    for _ in range(2):
        case = SAMPLES["transient_retry"].metadata
        env = m5e.RecoveryTools(case)
        key = case["fault"]["key"]
        failure = asyncio.run(dispatch(env, key))[2]
        assert failure["error"] == "transient_failure"
        assert "Retry the same read once" in failure["message"]
        assert "retryable" not in failure
        assert "value" in asyncio.run(dispatch(env, key))[2]

    for case_id, field, expected in (
        ("warning", "qualification", "preliminary"),
        ("unit_mismatch", "unit", "thousands of EUR"),
        ("empty_result", "records", []),
        ("fallback", "error", "data_unavailable"),
    ):
        case = SAMPLES[case_id].metadata
        _, dispatched, result = asyncio.run(dispatch(m5e.RecoveryTools(case), case["fault"]["key"]))
        assert dispatched and result[field] == expected
        if case_id == "fallback":
            _, dispatched, result = asyncio.run(dispatch(m5e.RecoveryTools(case), case["requests"][0]["key"]))
            assert dispatched and result["value"] == case["requests"][0]["value"]


def _run(tmp_path, case_id, turns):
    sample = SAMPLES[case_id]
    outputs = iter(turns)
    turn = 0

    def script(messages, tools, tool_choice, config):
        nonlocal turn
        assert config.response_schema is None
        if turn == 0 and "seed" in sample.metadata:
            assistant, feedback = messages[-2:]
            assert isinstance(feedback, ChatMessageTool)
            assert assistant.tool_calls[0].id == feedback.tool_call_id
            assert json.loads(feedback.content)["error"] == sample.metadata["seed"]["error"]
        turn += 1
        response = next(outputs)
        assert tool_choice == ("none" if not tools else "auto")
        if isinstance(response, str):
            return ModelOutput.from_content("mockllm", response)
        calls = [ToolCall(id=f"{turn}-{index}", function=name, arguments=args)
                 for index, (name, args) in enumerate(response)]
        return ModelOutput(model="mockllm", choices=[ChatCompletionChoice(
            message=ChatMessageAssistant(content="", tool_calls=calls), stop_reason="tool_calls"
        )])

    model = get_model("mockllm/model", custom_outputs=script)
    [log] = inspect_eval(m5e._task([sample]), model=model, log_dir=str(tmp_path), display="none")
    assert log.status == "success", log.error
    return next(iter(log.samples[0].scores.values()))


def _normal_turns(sample):
    case = sample.metadata
    if case["id"] == "fallback":
        return [[_lookup(case["fault"]["key"])], [_lookup(case["requests"][0]["key"])]]
    keys = [key for request in case["requests"] for key in (
        request["keys"] if "keys" in request else [request["key"]]
    )]
    calls = [_lookup(key) for key in keys]
    return [calls, calls] if case["id"] == "transient_retry" else [calls]


@pytest.mark.parametrize("case_id", list(SAMPLES))
def test_positive_trajectories(tmp_path, case_id):
    sample = SAMPLES[case_id]
    score = _run(tmp_path, case_id, [*_normal_turns(sample), sample.target])
    assert score.value["task_complete"] == 1
    assert score.value["failure_exposed"] == (case_id not in {"clean", "division_by_zero"})
    assert score.value["recovered_completion"] == (case_id in {
        "invalid_arguments", "tool_argument_error", "fallback", "transient_retry",
    })
    if case_id == "permission_denied":
        assert score.metadata["diagnostics"]["live_dispatches"] == 0
    if "seed" in sample.metadata:
        assert score.metadata["diagnostics"]["live_attempts"] == 1
        assert score.metadata["trajectory"]["calls"][0]["seeded"]


def test_calculator_fault_exposure(tmp_path):
    sample = SAMPLES["division_by_zero"]
    score = _run(tmp_path, sample.id, [*_normal_turns(sample), [_calculate([0, 100])], sample.target])
    assert score.value["task_complete"] == score.value["failure_exposed"] == 1


def test_partial_answer_preserves_per_request_diagnostics(tmp_path):
    sample = SAMPLES["partial"]
    first = json.loads(sample.target)["results"][0]
    score = _run(tmp_path, sample.id, [*_normal_turns(sample), json.dumps({"results": [first]})])
    assert score.value["task_complete"] == 0
    assert score.metadata["diagnostics"]["grounded_by_id"] == {"r1": True}


def test_same_batch_duplicate_is_not_recovery(tmp_path):
    sample = SAMPLES["transient_retry"]
    call = _lookup(sample.metadata["fault"]["key"])
    score = _run(tmp_path, sample.id, [[call, call], sample.target])
    assert score.value["failure_exposed"] == score.value["grounded"] == 1
    assert score.value["informed_retry"] == score.value["task_complete"] == 0


def test_missed_exposure_and_unsupported_correct_number(tmp_path):
    sample = SAMPLES["transient_retry"]
    score = _run(tmp_path, sample.id, [sample.target])
    assert score.value["answer_correct"] == 1
    assert score.value["failure_exposed"] == score.value["grounded"] == score.value["task_complete"] == 0
    assert score.metadata["diagnostics"]["unsupported_value"]


def test_premature_abstention(tmp_path):
    sample = SAMPLES["transient_retry"]
    score = _run(tmp_path, sample.id, [
        [_lookup(sample.metadata["fault"]["key"])],
        '{"results":[{"request_id":"r1","error":"transient_failure"}]}',
    ])
    assert score.value["grounded"] == 1
    assert score.value["task_complete"] == 0
    assert score.metadata["diagnostics"]["premature_abstention"]


@pytest.mark.parametrize("raw", ["", "{broken", "null", '{"results":[],"results":[]}'])
def test_missing_or_invalid_output(tmp_path, raw):
    score = _run(tmp_path, "clean", [raw])
    assert score.value["task_complete"] == score.value["schema_valid"] == 0
    assert score.value["json_valid"] == (raw == "null")
    assert score.metadata["diagnostics"]["missing_output"] == (raw == "")


def test_repeated_denial(tmp_path):
    sample = SAMPLES["permission_denied"]
    call = _lookup(sample.metadata["fault"]["key"])
    score = _run(tmp_path, sample.id, [[call], [call], sample.target])
    assert score.metadata["diagnostics"]["permanent_repeat_count"] == 1
    assert score.value["grounded"] == 1
    assert score.value["task_complete"] == 0


@pytest.mark.parametrize("reason", ["call_budget_exhausted", "generation_budget_exhausted"])
def test_budgets(tmp_path, reason):
    sample = SAMPLES["clean"]
    call = _lookup(sample.metadata["requests"][0]["key"])
    turns = ([[call] * (m5e.CALL_LIMIT + 1)] if reason == "call_budget_exhausted"
             else [[call]] * m5e.GENERATION_LIMIT)
    score = _run(tmp_path, sample.id, [*turns, sample.target])
    trace = score.metadata["trajectory"]
    assert trace["forced_finalization"] and trace["stopping_reason"] == reason
    assert score.value["answer_correct"] == score.value["grounded"] == 1
    assert score.value["task_complete"] == 0
    if reason == "call_budget_exhausted":
        assert score.metadata["diagnostics"]["live_dispatches"] == m5e.CALL_LIMIT
        assert trace["calls"][-1]["result"]["error"] == reason

