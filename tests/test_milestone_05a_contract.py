import asyncio

import pytest
from inspect_ai.model import ChatMessageAssistant, ChatMessageTool, ModelOutput
from inspect_ai.tool import ToolCall, ToolCallError
from inspect_ai.tool._tool_def import ToolDef

from inspect_finance_evals.evals import milestone_05a_single_tool as m5a


class FakeState:
    def __init__(self) -> None:
        self.tools = []
        self.tool_choice = "auto"
        self.messages = []


class FakeGenerate:
    def __init__(self, first_messages=None) -> None:
        self.calls = []
        self.first_messages = first_messages

    async def __call__(self, state, tool_calls="loop", **kwargs):
        self.calls.append(
            {
                "tool_calls": tool_calls,
                "kwargs": kwargs,
                "tool_choice": state.tool_choice,
                "tools": list(state.tools),
            }
        )
        if len(self.calls) == 1:
            state.messages.extend(
                self.first_messages
                if self.first_messages is not None
                else [
                    ChatMessageAssistant(
                        content="",
                        tool_calls=[ToolCall(
                            id="call-1",
                            function=m5a.TOOL_NAME,
                            arguments={"ticker": "AAPL", "metric": "total_revenue", "fiscal_period": "TTM"},
                        )],
                    ),
                    ChatMessageTool(
                        content='{"ticker":"AAPL","metric":"total_revenue","fiscal_period":"TTM","value":"466,823,000"}',
                        tool_call_id="call-1",
                        function=m5a.TOOL_NAME,
                    ),
                ]
            )
        else:
            state.messages.append(ChatMessageAssistant(content='{"value":"466,823,000"}'))
            state.output = ModelOutput(completion='{"value":"466,823,000"}')
        return state


def test_solver_forces_one_call_set_then_disables_tools_for_structured_final() -> None:
    state = FakeState()
    generate = FakeGenerate()
    result = asyncio.run(m5a.run_single_tool_lookup()(state, generate))
    assert result is state
    assert len(generate.calls) == 2
    assert generate.calls[0]["tool_calls"] == "single"
    assert generate.calls[0]["tool_choice"] == "any"
    assert len(generate.calls[0]["tools"]) == 1
    assert ToolDef(generate.calls[0]["tools"][0]).name == m5a.TOOL_NAME
    assert generate.calls[1] == {
        "tool_calls": "none",
        "kwargs": {"response_schema": m5a.RESPONSE_SCHEMA},
        "tool_choice": "none",
        "tools": generate.calls[0]["tools"],
    }


@pytest.mark.parametrize(
    "first_messages",
    [
        [ChatMessageAssistant(content="I did not call the tool.")],
        [ChatMessageAssistant(
            content="",
            tool_calls=[ToolCall(
                id="bad", function=m5a.TOOL_NAME, arguments={}, parse_error="invalid arguments"
            )],
        )],
        [ChatMessageAssistant(
            content="",
            tool_calls=[
                ToolCall(id="one", function=m5a.TOOL_NAME, arguments={}),
                ToolCall(id="two", function=m5a.TOOL_NAME, arguments={}),
            ],
        )],
    ],
)
def test_solver_does_not_repair_or_add_lookup_turns_after_first_turn_failures(first_messages) -> None:
    state = FakeState()
    generate = FakeGenerate(first_messages)
    asyncio.run(m5a.run_single_tool_lookup()(state, generate))
    assert len(generate.calls) == 2
    assert [call["tool_calls"] for call in generate.calls] == ["single", "none"]
    assert generate.calls[1]["tool_choice"] == "none"


def test_prompt_and_samples_keep_values_and_signature_behind_tool_boundary() -> None:
    samples = m5a.load_samples()
    assert [sample.id for sample in samples] == [
        "aapl-single-tool-total-revenue",
        "msft-single-tool-total-revenue",
        "goog-single-tool-total-revenue",
    ]
    for sample, record in zip(samples, m5a.RECORDS, strict=True):
        assert record.ticker in sample.input and "TTM" in sample.input
        assert "available tool" in sample.input and "prior knowledge" in sample.input
        assert record.value not in sample.input
        assert record.source_file not in sample.input
        assert "get_financial_metric" not in sample.input
        assert "fiscal_period" not in sample.input
        assert sample.metadata["expected_call"]["arguments"]["ticker"] == record.ticker


def test_trace_extraction_keeps_calls_results_errors_and_final_completion() -> None:
    messages = [
        ChatMessageAssistant(content="", tool_calls=[
            ToolCall(id="ok", function=m5a.TOOL_NAME, arguments={"ticker": "AAPL"}),
            ToolCall(id="bad", function=m5a.TOOL_NAME, arguments={}, parse_error="bad json"),
        ]),
        ChatMessageTool(content='{"value":"1"}', tool_call_id="ok", function=m5a.TOOL_NAME),
        ChatMessageTool(
            content="failed", tool_call_id="bad", function=m5a.TOOL_NAME,
            error=ToolCallError(type="parsing", message="bad json"),
        ),
    ]
    trace = m5a.extract_trace(messages, '{"value":"1"}')
    assert [call["id"] for call in trace["calls"]] == ["ok", "bad"]
    assert trace["calls"][0]["result"]["content"] == '{"value":"1"}'
    assert trace["calls"][1]["parse_error"] == "bad json"
    assert trace["calls"][1]["result"]["error"]["type"] == "parsing"
    assert trace["final_completion"] == '{"value":"1"}'
