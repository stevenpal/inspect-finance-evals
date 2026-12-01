from collections import Counter
from decimal import Decimal, InvalidOperation
from fractions import Fraction
import json
from pathlib import Path

from inspect_ai import Task, task
from inspect_ai.dataset import Sample
from inspect_ai.model import ChatMessageAssistant, ChatMessageTool, ChatMessageUser, GenerateConfig
from inspect_ai.scorer import Score, mean, scorer
from inspect_ai.solver import solver, use_tools
from inspect_ai.tool import Tool, ToolError, tool
from inspect_ai.tool._tool_def import ToolDef

from inspect_finance_evals.evals.milestone_05b_tool_selection import MetricRecord, extract_trace


FIXTURE_PATH = Path(__file__).resolve().parents[3] / "data/financial_metrics/milestone_05d.json"
METRIC = "total_revenue"
METRIC_TOOL = "get_financial_metric"
OPERATION = "percentage_change"
FINAL_CONTRACT_V1 = (
    'Use native tool calls and use the calculator result for your answer. '
    'Correct failed or mistaken calls while budget remains. '
    'Your first assistant response without native tool calls is final. '
    'Return only one JSON object with a numeric "percentage_change" field in percent units '
    '(5 means a 5% increase). Use raw JSON with no Markdown code fences or prose.'
)
FINAL_CONTRACT = (
    'Use native tool calls and use the calculator result for your answer. '
    'Do not calculate any values yourself. Trust the calculator tool completely. '
    'Correct failed or mistaken calls while budget remains. '
    'Your first assistant response without native tool calls is final. '
    'Return the final JSON object directly. Do not wrap it in markdown code fences and do not include explanatory or conversational text. '
    'Return only one JSON object with a numeric "percentage_change" field in percent units (5 means a 5% increase). '
    'Structural example using synthetic identifiers and values only: {"percentage_change": value}'
)


def _number(value):
    if type(value) not in (int, float, Decimal):
        return None
    number = Decimal(str(value))
    return number if number.is_finite() else None


def _rounded_change(old, new):
    # Round the exact rational number of hundredths, including halfway cases.
    cents = 10000 * (Fraction(new) - Fraction(old)) / Fraction(old)
    whole, remainder = divmod(abs(cents.numerator), cents.denominator)
    rounded = whole + (2 * remainder >= cents.denominator)
    sign = "-" if cents < 0 and rounded else ""
    return f"{sign}{rounded // 100}.{rounded % 100:02d}"


def _load_fixture():
    fixture = json.loads(FIXTURE_PATH.read_text(encoding="utf-8"))
    records = {}
    for company in fixture["companies"]:
        for period, row in company["quarters"].items():
            record = MetricRecord(company["ticker"], METRIC, period, f"{row['value']:,}",
                                  fixture["unit"], row["source"], fixture["version"])
            records[record.key] = record
    return fixture, records


FIXTURE, RECORDS = _load_fixture()


def _sample(case_id, question, operands, expected, requirements=(), group="smoke"):
    return Sample(
        id=case_id, input=f"{FINAL_CONTRACT}\n\n{question}",
        target=f'{{"percentage_change":{expected}}}',
        metadata={
            "case_id": case_id, "group": group, "requirements": list(requirements),
            "expected_operands": list(operands), "expected_percentage": expected,
            "budgets": {"executed_calls": 2 if group == "smoke" else 6,
                        "tool_generations": 3 if group == "smoke" else 6},
        },
    )


def load_samples():
    samples = []
    for company in FIXTURE["companies"]:
        ticker = company["ticker"]
        for case in company["cases"]:
            old, new = case["old"], case["new"]
            operands = [company["quarters"][date]["value"] for date in (old, new)]
            records = [RECORDS[ticker, METRIC, date].result() for date in (old, new)]
            question = (
                f"What was the percentage change in {ticker} total revenue from the fiscal "
                f"quarter ending {old} to the fiscal quarter ending {new}? "
                "Look up both revenues before asking the calculator to compare them."
            )
            samples.append(_sample(f"{ticker.lower()}-{case['group']}", question, operands,
                                   case["expected"], records, case["group"]))
    return samples


def smoke_sample():
    return _sample("calculator-percentage-change", "Revenue changed from 125 to 118. "
                   "What was the percentage change? Use the calculator tool to find the answer.", [125, 118], "-5.60")


def _budgeted_tools(require_lookup, budget, trajectory):
    def reserve():
        if trajectory["executed_calls"] >= budget:
            trajectory["denied_calls"] += 1
            raise ToolError("Call budget exhausted; this excess attempt was not executed.")
        trajectory["executed_calls"] += 1

    @tool(name=METRIC_TOOL, parallel=False)
    def metric_tool() -> Tool:
        async def execute(ticker: str, metric: str, fiscal_period: str) -> str:
            """Look up one frozen quarterly revenue figure.

            Args:
                ticker: Uppercase ticker AAPL, MSFT, or GOOGL.
                metric: The canonical metric total_revenue.
                fiscal_period: Fiscal quarter end in YYYY-MM-DD form.
            """
            reserve()
            record = RECORDS.get((ticker, metric, fiscal_period))
            if record is None:
                raise ToolError("Unsupported ticker, metric, or fiscal quarter.")
            return json.dumps(record.result())

        return execute

    @tool(name="calculator", parallel=False)
    def calculator_tool() -> Tool:
        async def execute(operation: str, operands: list[float]) -> str:
            """Calculate a percentage change rounded to two decimal places.

            Args:
                operation: The only supported operation is percentage_change.
                operands: Exactly two numbers in this order: old value, then new value.
            """
            reserve()
            if operation != OPERATION:
                raise ToolError("Unsupported operation. Use percentage_change.")
            if not isinstance(operands, list) or len(operands) != 2:
                raise ToolError("Supply exactly two finite numbers: old value, then new value.")
            old, new = map(_number, operands)
            if old is None or new is None or old == 0:
                raise ToolError("Supply finite numeric operands with a nonzero old value.")
            result = _rounded_change(old, new)
            return f'{{"status":"ok","percentage_change":{result}}}'

        return execute

    return (metric_tool(), calculator_tool()) if require_lookup else (calculator_tool(),)


@solver
def run_dependent_calculation():
    async def solve(state, generate):
        budgets = state.metadata["budgets"]
        trajectory = {"executed_calls": 0, "tool_generations": 0, "forced_finalization": False}
        trajectory["denied_calls"] = 0
        state.metadata["trajectory"] = trajectory
        tools = _budgeted_tools(bool(state.metadata["requirements"]), budgets["executed_calls"], trajectory)
        state.metadata["tool_contracts"] = [
            {"name": definition.name, "description": definition.description,
             "parameters": definition.parameters.model_dump(mode="json")}
            for definition in map(ToolDef, tools)
        ]
        state = await use_tools(*tools, tool_choice="auto")(state, generate)
        for _ in range(budgets["tool_generations"]):
            start = len(state.messages)
            state = await generate(state, tool_calls="single")
            trajectory["tool_generations"] += 1
            assistant = next(message for message in state.messages[start:]
                             if isinstance(message, ChatMessageAssistant))
            if not assistant.tool_calls:
                trajectory["stopping_reason"] = "natural_no_call"
                return state
            # Allow the smoke model to answer naturally after its one permitted retry.
            if trajectory["denied_calls"] or (
                state.metadata["requirements"]
                and trajectory["executed_calls"] >= budgets["executed_calls"]
            ):
                trajectory["stopping_reason"] = "call_budget_exhausted"
                break
        else:
            trajectory["stopping_reason"] = "generation_budget_exhausted"
        trajectory["forced_finalization"] = True
        state = await use_tools(tool_choice="none")(state, generate)
        state.messages.append(ChatMessageUser(content="Return the final JSON now. Tool calls are finished."))
        return await generate(state, tool_calls="none")

    return solve


def _unique_object(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("Duplicate JSON member")
    return result


def _reject_constant(value):
    raise ValueError(f"Invalid JSON number: {value}")


def _json_object(content):
    try:
        return json.loads(content, parse_float=Decimal, parse_constant=_reject_constant,
                          object_pairs_hook=_unique_object)
    except (ValueError, InvalidOperation):
        return None


def _payload(call):
    result = call["result"]
    payload = _json_object(result["content"]) if result and not result["error"] else None
    return payload if isinstance(payload, dict) and payload.get("status") == "ok" else {}


def _visible_generations(messages):
    generation = 0
    visibility = {}
    for message in messages:
        if isinstance(message, ChatMessageAssistant):
            generation += 1
        elif isinstance(message, ChatMessageTool):
            visibility.setdefault(message.tool_call_id, generation)
    return visibility


def evaluate_trace(trace, metadata, visibility):
    calls = trace["calls"]
    requirements = metadata["requirements"]
    expected = Decimal(metadata["expected_percentage"])
    obtained = {}
    calculations = []
    classified = set()
    for call in calls:
        payload = _payload(call)
        arguments = call["arguments"]
        call_id = call["id"]
        if call["function"] == METRIC_TOOL and not call["parse_error"]:
            for index, record in enumerate(requirements):
                identity = {key: record[key] for key in ("ticker", "metric", "fiscal_period")}
                if arguments == identity and payload == record and call_id in visibility:
                    visible_at = visibility[call_id]
                    obtained[index] = min(obtained.get(index, visible_at), visible_at)
                    classified.add(call_id)
        if call["function"] != "calculator":
            continue
        ready = all(obtained.get(index, call["generation"]) < call["generation"]
                    for index in range(len(requirements)))
        operation = arguments.get("operation") == OPERATION
        operands = arguments.get("operands")
        ordered = isinstance(operands, list) and list(map(_number, operands)) == metadata["expected_operands"]
        result = _number(payload.get(OPERATION))
        valid = (ready and operation and ordered and not call["parse_error"] and result == expected
                 and call_id in visibility)
        if valid:
            classified.add(call_id)
        calculations.append({
            "id": call_id, "dependency_order": ready, "operation_correct": operation,
            "operands_correct": ordered, "execution_success": bool(payload), "valid": valid,
        })

    final = _json_object(trace["final_completion"])
    numeric = _number(final[OPERATION]) if isinstance(final, dict) and set(final) == {OPERATION} else None
    answer = numeric == expected
    final_generation = next((item["index"] for item in trace["generations"] if not item["call_ids"]), 0)
    grounded = answer and any(item["valid"] and visibility[item["id"]] < final_generation
                              for item in calculations)
    complete = grounded and trace["stopping_reason"] == "natural_no_call"
    keys = Counter(json.dumps([call["function"], call["arguments"]], sort_keys=True) for call in calls)
    duplicates = sum(count - 1 for count in keys.values())
    excess = max(0, len(calls) - len(requirements) - 1)
    incorrect = any(call["id"] not in classified for call in calls)
    values = {
        "tool_protocol_valid": all(not call["parse_error"] for call in calls),
        "retrieval_complete": len(obtained) == len(requirements),
        "dependency_order": any(item["dependency_order"] for item in calculations),
        "operation_correct": any(item["operation_correct"] for item in calculations),
        "operands_correct": any(item["operands_correct"] for item in calculations),
        "calculator_success": any(item["execution_success"] for item in calculations),
        "schema_valid": numeric is not None,
        "answer_correct": answer,
        "grounded": grounded,
        "task_complete": complete,
        "clean_completion": complete and not incorrect and not excess,
        "recovered_completion": complete and incorrect,
    }
    diagnostics = {
        "retrieval_evidence_generations": {str(index): turn for index, turn in obtained.items()},
        "calculator_calls": calculations,
        "premature_calculation_count": sum(not item["dependency_order"] for item in calculations),
        "duplicate_identical_call_count": duplicates,
        "calls_beyond_minimum": excess,
    }
    return {key: float(value) for key, value in values.items()}, diagnostics


COMPONENTS = (
    "tool_protocol_valid", "retrieval_complete", "dependency_order", "operation_correct",
    "operands_correct", "calculator_success", "schema_valid", "answer_correct", "grounded",
    "task_complete", "clean_completion", "recovered_completion",
)


@scorer(metrics={name: [mean()] for name in COMPONENTS})
def dependent_calculation_scorer():
    async def score(state, target):
        trace = extract_trace(state.messages, state.output.completion, state.metadata["trajectory"])
        values, diagnostics = evaluate_trace(trace, state.metadata, _visible_generations(state.messages))
        return Score(
            value=values, answer=trace["final_completion"],
            metadata={"observed_trace": trace, "diagnostics": diagnostics, **state.metadata,
                      "model": str(state.model), "output_time": state.output.time},
        )

    return score


def _task(samples):
    return Task(dataset=samples, solver=run_dependent_calculation(), scorer=dependent_calculation_scorer(),
                config=GenerateConfig(temperature=0), message_limit=32, turn_limit=7,
                token_limit="output:16384")


@task
def dependent_calculation_financial_agent():
    return _task(load_samples())


@task
def calculator_smoke():
    return _task([smoke_sample()])
