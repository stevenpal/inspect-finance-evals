import asyncio
import json

import pytest
from inspect_ai.model import ChatMessageAssistant, ChatMessageTool, ModelOutput
from inspect_ai.tool import ToolCall, ToolError
from inspect_ai.tool._tool_def import ToolDef

from inspect_finance_evals.evals import milestone_05b_tool_selection as m5b
from inspect_finance_evals.evals import milestone_05c_multiple_retrieval as m5c


class FakeState:
    def __init__(self):
        self.tools = []
        self.tool_choice = "auto"
        self.messages = []
        self.metadata = {}
        self.output = ModelOutput(completion="")


class ScriptedGenerate:
    def __init__(self, turns):
        self.turns = list(turns)
        self.calls = []

    async def __call__(self, state, tool_calls="loop", **kwargs):
        self.calls.append({"tool_calls": tool_calls, "kwargs": kwargs,
                           "tool_choice": state.tool_choice,
                           "tool_names": [ToolDef(item).name for item in state.tools]})
        messages = self.turns.pop(0)
        state.messages.extend(messages)
        assistant = next((message for message in reversed(messages)
                          if isinstance(message, ChatMessageAssistant)), None)
        if assistant:
            state.output = ModelOutput(completion=assistant.content if isinstance(assistant.content, str) else "")
        return state


def _call(call_id, function="get_financial_metric", arguments=None):
    arguments = arguments or {"ticker": "AAPL", "metric": "total_revenue", "fiscal_period": "TTM"}
    return ChatMessageAssistant(content="", tool_calls=[
        ToolCall(id=call_id, function=function, arguments=arguments)])


def _batch_calls():
    return ChatMessageAssistant(content="", tool_calls=[
        ToolCall(id="a", function="get_financial_metric",
                 arguments={"ticker": "AAPL", "metric": "total_revenue", "fiscal_period": "TTM"}),
        ToolCall(id="b", function="get_financial_metric",
                 arguments={"ticker": "MSFT", "metric": "total_revenue", "fiscal_period": "TTM"}),
    ])


def _result(call_id, value="466,823,000", function="get_financial_metric"):
    return ChatMessageTool(content=json.dumps({"status": "ok", "value": value}),
                           tool_call_id=call_id, function=function)


def test_reuses_exact_5b_fixture_and_public_tool_contracts() -> None:
    assert m5c.FIXTURE is m5b.FIXTURE
    assert m5c.METRIC_LOOKUP is m5b.METRIC_LOOKUP
    assert (m5c.get_financial_metric, m5c.get_company_profile, m5c.get_market_price) == (
        m5b.get_financial_metric, m5b.get_company_profile, m5b.get_market_price)
    assert [item["name"] for item in m5c.tool_contracts()] == list(m5c.TOOL_NAMES)


def test_solver_accepts_batched_calls_then_natural_unconstrained_final() -> None:
    state = FakeState()
    final = '{"results":[{"request_id":"aapl_ttm_revenue","value":"466,823,000"}]}'
    generate = ScriptedGenerate([
        [_batch_calls(), _result("a"), _result("b", "331,839,000")],
        [ChatMessageAssistant(content=final)],
    ])
    asyncio.run(m5c.run_multiple_retrieval()(state, generate))
    assert [item["tool_calls"] for item in generate.calls] == ["single", "single"]
    assert all(item["kwargs"] == {} for item in generate.calls)
    assert all(item["tool_names"] == list(m5c.TOOL_NAMES) for item in generate.calls)
    assert state.metadata["trajectory"]["stopping_reason"] == "natural_no_call"
    assert state.metadata["trajectory"]["forced_finalization"] is False


def test_solver_generation_exhaustion_uses_one_tool_free_unconstrained_final() -> None:
    state = FakeState()
    turns = [[_call(str(index)), _result(str(index))] for index in range(m5c.MAX_TOOL_GENERATIONS)]
    turns.append([ChatMessageAssistant(content='{"results":[]}')])
    generate = ScriptedGenerate(turns)
    asyncio.run(m5c.run_multiple_retrieval()(state, generate))
    assert len(generate.calls) == 7
    assert [item["tool_calls"] for item in generate.calls] == ["single"] * 6 + ["none"]
    assert generate.calls[-1]["tool_choice"] == "none"
    assert generate.calls[-1]["kwargs"] == {}
    assert state.metadata["trajectory"]["stopping_reason"] == "generation_budget_exhausted"
    assert state.metadata["trajectory"]["forced_finalization"] is True
    assert "No more tool calls" in state.messages[-2].content


def test_budgeted_tools_reject_seventh_execution_and_preserve_counter() -> None:
    counter = {"executed": 0}
    metric, _, _ = m5c._budgeted_tools(counter)
    for _ in range(6):
        asyncio.run(metric("AAPL", "total_revenue", "TTM"))
    with pytest.raises(ToolError, match="excess attempt was not executed"):
        asyncio.run(metric("AAPL", "total_revenue", "TTM"))
    assert counter["executed"] == 6


def test_trace_reconstructs_batched_calls_results_reasoning_and_trajectory() -> None:
    messages = [_batch_calls(), _result("a"), _result("b", "331,839,000"),
                ChatMessageAssistant(content='{"results":[]}')]
    trajectory = {"stopping_reason": "natural_no_call", "forced_finalization": False,
                  "tool_generations": 2, "executed_calls": 2, "runtime_errors": []}
    trace = m5c.extract_trace(messages, '{"results":[]}', trajectory)
    assert len(trace["generations"]) == 2 and len(trace["calls"]) == 2
    assert all(call["executed"] and call["result"] for call in trace["calls"])
    assert trace["final_completion"] == '{"results":[]}'
    assert trace["stopping_reason"] == "natural_no_call"
    assert trace["forced_finalization"] is False and trace["tool_generations"] == 2
