import asyncio
import json
from types import SimpleNamespace

from inspect_ai.model import ChatMessageAssistant, ChatMessageTool, ModelName, ModelOutput, ModelUsage
from inspect_ai.scorer import Target
from inspect_ai.tool import ToolCall, ToolCallError

from inspect_finance_evals.evals import milestone_05a_single_tool as m5a


EXPECTED_CALL = {
    "function": m5a.TOOL_NAME,
    "arguments": {"ticker": "AAPL", "metric": "total_revenue", "fiscal_period": "TTM"},
}


def _trace(*, arguments=None, value="466,823,000", final_value="466,823,000", error=None, extra_call=False):
    arguments = arguments or EXPECTED_CALL["arguments"]
    calls = [{
        "id": "call-1", "function": m5a.TOOL_NAME, "arguments": arguments,
        "parse_error": None, "type": "function",
        "result": {
            "tool_call_id": "call-1", "function": m5a.TOOL_NAME,
            "content": json.dumps({"value": value}), "error": error,
        },
    }]
    if extra_call:
        calls.append({**calls[0], "id": "call-2", "result": None})
    return {"calls": calls, "unmatched_results": [], "final_completion": json.dumps({"value": final_value})}


def test_component_scoring_distinguishes_call_answer_and_grounding_failures() -> None:
    values, _ = m5a.evaluate_trace(_trace(), EXPECTED_CALL, "466,823,000")
    assert all(values[name] == 1 for name in m5a.COMPONENT_NAMES)

    values, _ = m5a.evaluate_trace(
        _trace(final_value="wrong"), EXPECTED_CALL, "466,823,000"
    )
    assert values["all_arguments_correct"] == 1
    assert values["tool_execution_successful"] == 1
    assert values["value_correct"] == values["value_grounded"] == values["task_complete"] == 0

    wrong_arguments = {**EXPECTED_CALL["arguments"], "ticker": "MSFT"}
    values, _ = m5a.evaluate_trace(
        _trace(arguments=wrong_arguments), EXPECTED_CALL, "466,823,000"
    )
    assert values["value_correct"] == values["value_grounded"] == 1
    assert values["ticker_argument_correct"] == values["all_arguments_correct"] == 0
    assert values["task_complete"] == 0


def test_multiple_calls_errors_and_malformed_final_are_independent() -> None:
    values, _ = m5a.evaluate_trace(_trace(extra_call=True), EXPECTED_CALL, "466,823,000")
    assert values["exactly_one_call"] == values["task_complete"] == 0
    trace = _trace(error={"type": "unknown", "message": "failed"})
    trace["final_completion"] = "not json"
    values, _ = m5a.evaluate_trace(trace, EXPECTED_CALL, "466,823,000")
    assert values["tool_execution_successful"] == 0
    assert values["json_valid"] == values["schema_valid"] == 0
    assert values["value_correct"] == values["value_grounded"] == 0


def test_scorer_retains_complete_reconstruction_metadata() -> None:
    sample = m5a.load_samples()[0]
    call = ToolCall(id="call-1", function=m5a.TOOL_NAME, arguments=EXPECTED_CALL["arguments"])
    evidence = json.dumps(m5a.RECORDS[0].tool_result(), sort_keys=True, separators=(",", ":"))
    completion = json.dumps({"value": m5a.RECORDS[0].value})
    state = SimpleNamespace(
        metadata=sample.metadata,
        input_text=sample.input,
        messages=[
            ChatMessageAssistant(content="", tool_calls=[call]),
            ChatMessageTool(content=evidence, tool_call_id="call-1", function=m5a.TOOL_NAME),
            ChatMessageAssistant(content=completion),
        ],
        output=ModelOutput(
            model="mock/model", completion=completion,
            usage=ModelUsage(input_tokens=10, output_tokens=5, total_tokens=15), time=1.25,
        ),
        model=ModelName("mock/model"),
    )
    score = asyncio.run(m5a.single_tool_lookup_scorer()(state, Target(sample.target)))
    assert score.value["task_complete"] == 1
    assert score.metadata["complete_prompt"] == sample.input
    assert score.metadata["tool_contract"]["name"] == m5a.TOOL_NAME
    assert score.metadata["observed_trace"]["calls"][0]["result"]["content"] == evidence
    assert score.metadata["source"]["source_file"].endswith("aapl_quarterly_income_statement.txt")
    assert score.metadata["generation"]["output_usage"]["total_tokens"] == 15
    assert score.metadata["generation"]["output_time"] == 1.25
    assert score.metadata["component_values"] == score.value
