import asyncio
from types import SimpleNamespace

from inspect_ai.model import ChatMessageAssistant, ChatMessageTool, ModelOutput
from inspect_ai.tool import ToolCall
from inspect_ai.tool._tool_def import ToolDef

from inspect_finance_evals.evals import milestone_05b_tool_selection as m5b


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
                           "tool_choice": state.tool_choice, "tool_names": [ToolDef(t).name for t in state.tools]})
        messages = self.turns.pop(0)
        state.messages.extend(messages)
        assistant = next((m for m in reversed(messages) if isinstance(m, ChatMessageAssistant)), None)
        if assistant:
            state.output = ModelOutput(completion=assistant.content if isinstance(assistant.content, str) else "")
        return state


def _call(call_id="c", function="get_financial_metric", arguments=None):
    arguments = arguments or {"ticker":"AAPL","metric":"operating_income","fiscal_period":"TTM"}
    return ChatMessageAssistant(content="thinking", tool_calls=[ToolCall(id=call_id, function=function, arguments=arguments)])


def _result(call_id="c"):
    return ChatMessageTool(content='{"status":"ok","value":"154,859,000"}', tool_call_id=call_id, function="get_financial_metric")


def test_solver_accepts_immediate_abstention_without_fallback() -> None:
    state = FakeState()
    generate = ScriptedGenerate([[ChatMessageAssistant(content='{"error":"no_applicable_tool"}')]])
    asyncio.run(m5b.run_tool_selection()(state, generate))
    assert len(generate.calls) == 1 and generate.calls[0]["tool_calls"] == "single"
    assert generate.calls[0]["tool_choice"] == "auto"
    assert generate.calls[0]["tool_names"] == list(m5b.TOOL_NAMES)
    assert state.metadata["trajectory"] == {"tool_generations": 1, "forced_finalization": False,
        "stopping_reason": "natural_no_call", "runtime_errors": [], "executed_calls": 0}


def test_solver_continues_after_call_and_stops_on_first_no_call() -> None:
    state = FakeState()
    generate = ScriptedGenerate([[_call(), _result()], [ChatMessageAssistant(content='{"value":"154,859,000"}')]])
    asyncio.run(m5b.run_tool_selection()(state, generate))
    assert [call["tool_calls"] for call in generate.calls] == ["single", "single"]
    assert all(call["kwargs"] == {} for call in generate.calls)
    assert state.metadata["trajectory"]["stopping_reason"] == "natural_no_call"


def test_generation_exhaustion_gets_one_tool_free_unconstrained_fallback() -> None:
    state = FakeState()
    turns = [[_call(str(index)), _result(str(index))] for index in range(4)]
    turns.append([ChatMessageAssistant(content='{"error":"data_unavailable"}')])
    generate = ScriptedGenerate(turns)
    # The fake generator bypasses actual wrapper execution, so calls remain below
    # the closure counter and exercise the independent generation ceiling.
    asyncio.run(m5b.run_tool_selection()(state, generate))
    assert len(generate.calls) == 5
    assert [call["tool_calls"] for call in generate.calls] == ["single"] * 4 + ["none"]
    assert generate.calls[-1]["tool_choice"] == "none"
    assert generate.calls[-1]["kwargs"] == {}
    assert state.metadata["trajectory"]["forced_finalization"] is True
    assert state.metadata["trajectory"]["stopping_reason"] == "generation_budget_exhausted"
    assert "No more tool calls" in state.messages[-2].content


def test_budgeted_tools_retain_excess_attempt_as_unexecuted_error() -> None:
    counter = {"executed": 0}
    metric, _, _ = m5b._budgeted_tools(counter)
    for _ in range(3):
        asyncio.run(metric("AAPL", "operating_income", "TTM"))
    try:
        asyncio.run(metric("AAPL", "operating_income", "TTM"))
    except Exception as error:
        assert "excess attempt was not executed" in str(error)
    else:
        raise AssertionError("fourth call should be rejected")
    assert counter["executed"] == 3
