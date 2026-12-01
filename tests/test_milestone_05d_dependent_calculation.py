import asyncio
from datetime import date
from fractions import Fraction
import json
from itertools import count

import pytest
from inspect_ai import eval as inspect_eval
from inspect_ai.model import ChatCompletionChoice, ChatMessageAssistant, ModelOutput, get_model
from inspect_ai.tool import ToolCall, ToolError

from inspect_finance_evals.evals import milestone_05d_dependent_calculation as m5d


def test_locked_cases_and_lookup():
    samples = m5d.load_samples()
    assert [sample.id for sample in samples] == [
        f"{ticker}-{group}" for ticker in ("aapl", "msft", "googl")
        for group in ("increase", "decrease", "small")
    ]
    lookup, _ = m5d._budgeted_tools(True, 30, {"executed_calls": 0})
    for sample in samples:
        old, new = sample.metadata["expected_operands"]
        pct = Fraction(100 * (new - old), old)
        expected = Fraction(sample.metadata["expected_percentage"])
        group = sample.metadata["group"]
        assert {"increase": pct > 1, "decrease": pct < -1, "small": 0 < abs(pct) < 1}[group]
        assert expected * pct > 0
        assert sample.metadata["expected_percentage"] == m5d._rounded_change(old, new)
        older, newer = sample.metadata["requirements"]
        assert date.fromisoformat(older["fiscal_period"]) < date.fromisoformat(newer["fiscal_period"])
        assert older["unit"] == newer["unit"] == "thousands of USD"
        assert str(old) not in sample.input and str(new) not in sample.input
        assert sample.target not in sample.input
        for item in (older, newer):
            assert item["source_identity"]
            keys = ("ticker", "metric", "fiscal_period")
            assert json.loads(asyncio.run(lookup(*(item[key] for key in keys)))) == item
    with pytest.raises(ToolError, match="Unsupported"):
        asyncio.run(lookup("GOOG", "total_revenue", "2024-03-31"))


def test_calculator_rounding_order_and_errors():
    (calc,) = m5d._budgeted_tools(False, 20, {"executed_calls": 0})
    for operands, result in [([125, 118], "-5.60"), ([118, 125], "5.93"),
                             ([20000, 20001], "0.01"), ([20000, 19999], "-0.01")]:
        assert asyncio.run(calc("percentage_change", operands)) == (
            f'{{"status":"ok","percentage_change":{result}}}'
        )
    for operation, operands in [
        ("add", [10, 12]), ("percentage_change", [0, 1]), ("percentage_change", [1]),
        ("percentage_change", ["1", 2]), ("percentage_change", [True, 2]),
        ("percentage_change", [1, float("inf")]), ("percentage_change", [float("nan"), 1]),
    ]:
        with pytest.raises(ToolError):
            asyncio.run(calc(operation, operands))


def _run(tmp_path, sample, turns, *, tools):
    task = m5d._task([sample])
    outputs = iter(turns)
    indices = count()

    def script(messages, offered_tools, tool_choice, config):
        index = next(indices)
        turn = next(outputs)
        assert config.response_schema is None
        if tool_choice == "none":
            assert not offered_tools
        else:
            assert tool_choice == "auto"
            assert [item.name for item in offered_tools] == tools
        if isinstance(turn, str):
            return ModelOutput.from_content("mockllm", turn)
        calls = [ToolCall(id=f"{index}-{i}", function=function, arguments=args)
                 for i, (function, args) in enumerate(turn)]
        return ModelOutput(model="mockllm", choices=[ChatCompletionChoice(
            message=ChatMessageAssistant(content="", tool_calls=calls), stop_reason="tool_calls"
        )])

    model = get_model("mockllm/model", custom_outputs=script)
    [log] = inspect_eval(task, model=model, log_dir=str(tmp_path), display="none")
    assert log.status == "success", log.error
    return next(iter(log.samples[0].scores.values()))


def _lookup(record):
    return ("get_financial_metric", {key: record[key] for key in ("ticker", "metric", "fiscal_period")})


def _calc(operands):
    return ("calculator", {"operation": "percentage_change", "operands": operands})


@pytest.mark.parametrize("path,complete,premature", [
    ("batch", 1, 0), ("reverse", 1, 0), ("same_turn", 0, 1),
    ("retry", 1, 1), ("wrong_lookup", 0, 1), ("swapped_operands", 0, 0),
])
def test_chained_inspect_trace(tmp_path, path, complete, premature):
    sample = m5d.load_samples()[0]
    older, newer = map(_lookup, sample.metadata["requirements"])
    operands = sample.metadata["expected_operands"]
    calc = _calc(operands)
    wrong = _lookup(m5d.load_samples()[1].metadata["requirements"][0])
    turns = {
        "batch": [[older, newer], [calc]],
        "reverse": [[newer], [older], [calc]],
        "same_turn": [[older, newer, calc]],
        "retry": [[older, newer, calc], [calc]],
        "wrong_lookup": [[older, wrong], [calc]],
        "swapped_operands": [[older, newer], [_calc(operands[::-1])]],
    }[path]
    score = _run(tmp_path, sample, [*turns, sample.target], tools=["get_financial_metric", "calculator"])
    assert score.value["answer_correct"] == 1
    assert score.value["grounded"] == complete
    assert score.value["task_complete"] == complete
    assert score.value["recovered_completion"] == (path == "retry")
    assert score.value["clean_completion"] == (path in ("batch", "reverse"))
    assert score.metadata["diagnostics"]["premature_calculation_count"] == premature
    assert score.metadata["observed_trace"]["generations"]


@pytest.mark.parametrize("operands,complete", [([125, 118], 1), ([118, 125], 0), (None, 0)])
def test_smoke_inspect_trace(tmp_path, operands, complete):
    sample = m5d.smoke_sample()
    turns = [[_calc(operands)]] if operands is not None else []
    score = _run(tmp_path, sample, [*turns, sample.target], tools=["calculator"])
    assert score.value["answer_correct"] == 1
    assert score.value["task_complete"] == complete


def test_smoke_can_recover_and_stop_naturally_after_second_call(tmp_path):
    sample = m5d.smoke_sample()
    score = _run(tmp_path, sample, [[_calc([118, 125])], [_calc([125, 118])], sample.target],
                 tools=["calculator"])
    assert score.value["task_complete"] == 1
    assert score.value["recovered_completion"] == 1
    assert not score.metadata["trajectory"]["forced_finalization"]


@pytest.mark.parametrize("reason", ["call_budget_exhausted", "generation_budget_exhausted"])
def test_bounded_diagnostic_finalization(tmp_path, reason):
    sample = m5d.smoke_sample()
    calc = _calc([125, 118])
    turns = [[calc, calc, calc]] if reason == "call_budget_exhausted" else [
        [("unavailable_tool", {})] for _ in range(3)
    ]
    score = _run(tmp_path, sample, [*turns, sample.target], tools=["calculator"])
    assert score.metadata["trajectory"]["stopping_reason"] == reason
    assert score.metadata["trajectory"]["forced_finalization"]
    assert score.metadata["trajectory"]["executed_calls"] == (2 if reason == "call_budget_exhausted" else 0)
    assert score.value["task_complete"] == 0
    assert score.value["answer_correct"] == 1
