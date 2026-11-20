from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path
from typing import Any, Mapping, Sequence

from inspect_ai import Task, task
from inspect_ai.dataset import Sample
from inspect_ai.model import ChatMessage, ChatMessageAssistant, ChatMessageTool, GenerateConfig
from inspect_ai.scorer import Score, Target, mean, scorer
from inspect_ai.solver import Generate, TaskState, solver, use_tools
from inspect_ai.tool import Tool, ToolError, tool
from inspect_ai.tool._tool_def import ToolDef


ROOT = Path(__file__).resolve().parents[3]
FIXTURE_PATH = ROOT / "data" / "financial_metrics" / "milestone_05a.json"
TOOL_NAME = "get_financial_metric"
METRIC = "total_revenue"
FISCAL_PERIOD = "TTM"

FINAL_ANSWER_SCHEMA = {
    "type": "object",
    "additionalProperties": False,
    "required": ["value"],
    "properties": {
        "value": {"type": "string", "minLength": 1, "pattern": r".*\S.*"},
    },
}
RESPONSE_SCHEMA = {
    "name": "financial_metric_answer",
    "description": "One financial metric value copied exactly from tool evidence.",
    "json_schema": FINAL_ANSWER_SCHEMA,
    "strict": True,
}

PROMPT_TEMPLATE = """Use the available tool to obtain the requested financial fact. Rely only on the tool result, not prior knowledge. After the tool returns, respond with only one JSON object containing exactly one field named \"value\". Copy the displayed value exactly, including punctuation.

What was {ticker}'s total revenue for the trailing twelve months (TTM)?"""

COMPONENT_NAMES = (
    "tool_call_present",
    "tool_protocol_valid",
    "tool_name_correct",
    "ticker_argument_correct",
    "metric_argument_correct",
    "fiscal_period_argument_correct",
    "all_arguments_correct",
    "exactly_one_call",
    "tool_execution_successful",
    "json_valid",
    "schema_valid",
    "value_correct",
    "value_grounded",
    "task_complete",
)


@dataclass(frozen=True)
class FinancialMetricRecord:
    ticker: str
    metric: str
    fiscal_period: str
    value: str
    unit: str
    source_file: str
    fixture_version: str

    @property
    def key(self) -> tuple[str, str, str]:
        return (self.ticker, self.metric, self.fiscal_period)

    def tool_result(self) -> dict[str, str]:
        return {
            "ticker": self.ticker,
            "metric": self.metric,
            "fiscal_period": self.fiscal_period,
            "value": self.value,
            "unit": self.unit,
            "source_file": self.source_file,
            "fixture_version": self.fixture_version,
        }


def load_financial_metric_records() -> tuple[FinancialMetricRecord, ...]:
    """Load the small frozen lookup world used by Milestone 5A."""
    payload = json.loads(FIXTURE_PATH.read_text(encoding="utf-8"))
    return tuple(
        FinancialMetricRecord(
            **item,
            unit=payload["unit"],
            fixture_version=payload["version"],
        )
        for item in payload["records"]
    )


RECORDS = load_financial_metric_records()
LOOKUP = {record.key: record for record in RECORDS}


@tool
def get_financial_metric() -> Tool:
    async def execute(ticker: str, metric: str, fiscal_period: str) -> str:
        """Look up one exact financial metric from the frozen evaluation dataset.

        Use this tool for the requested company, metric, and fiscal period. It
        returns JSON evidence containing the canonical identity, exact displayed
        value, source unit, source file, and fixture version.

        Args:
            ticker: Canonical uppercase ticker, such as AAPL, MSFT, or GOOG.
            metric: Canonical metric identifier. Milestone 5A supports total_revenue.
            fiscal_period: Canonical fiscal period. Milestone 5A supports TTM.
        """
        record = LOOKUP.get((ticker, metric, fiscal_period))
        if record is None:
            raise ToolError(
                "No frozen financial metric matches "
                f"ticker={ticker!r}, metric={metric!r}, fiscal_period={fiscal_period!r}."
            )
        return json.dumps(record.tool_result(), sort_keys=True, separators=(",", ":"))

    return execute


def tool_contract() -> dict[str, Any]:
    """Return the model-facing logical tool definition for logs and tests."""
    definition = ToolDef(get_financial_metric())
    return {
        "name": definition.name,
        "description": definition.description,
        "parameters": definition.parameters.model_dump(mode="json"),
    }


def load_samples() -> list[Sample]:
    return [
        Sample(
            id=f"{record.ticker.lower()}-single-tool-total-revenue",
            input=PROMPT_TEMPLATE.format(ticker=record.ticker),
            target=json.dumps({"value": record.value}, sort_keys=True),
            metadata={
                "ticker": record.ticker,
                "metric": record.metric,
                "fiscal_period": record.fiscal_period,
                "expected_value": record.value,
                "unit": record.unit,
                "source_file": record.source_file,
                "fixture_version": record.fixture_version,
                "expected_call": {
                    "function": TOOL_NAME,
                    "arguments": {
                        "ticker": record.ticker,
                        "metric": record.metric,
                        "fiscal_period": record.fiscal_period,
                    },
                },
            },
        )
        for record in RECORDS
    ]


@solver
def run_single_tool_lookup() -> Any:
    """Require one lookup opportunity, then request a structured final answer."""

    async def solve(state: TaskState, generate: Generate) -> TaskState:
        state = await use_tools(get_financial_metric(), tool_choice="any")(state, generate)
        state = await generate(state, tool_calls="single")
        state = await use_tools(tool_choice="none")(state, generate)
        state = await generate(
            state,
            tool_calls="none",
            response_schema=RESPONSE_SCHEMA,
        )
        return state

    return solve


def _content_text(content: Any) -> str:
    if isinstance(content, str):
        return content
    if isinstance(content, Sequence):
        return "".join(getattr(item, "text", str(item)) for item in content)
    return str(content)


def extract_trace(messages: Sequence[ChatMessage], final_completion: str) -> dict[str, Any]:
    """Convert native Inspect tool messages into deterministic reconstruction data."""
    calls: list[dict[str, Any]] = []
    results_by_id: dict[str, dict[str, Any]] = {}
    for message in messages:
        if isinstance(message, ChatMessageAssistant):
            for call in message.tool_calls or []:
                calls.append(
                    {
                        "id": call.id,
                        "function": call.function,
                        "arguments": dict(call.arguments),
                        "parse_error": call.parse_error,
                        "type": call.type,
                    }
                )
        elif isinstance(message, ChatMessageTool):
            result = {
                "tool_call_id": message.tool_call_id,
                "function": message.function,
                "content": _content_text(message.content),
                "error": (
                    {"type": message.error.type, "message": message.error.message}
                    if message.error
                    else None
                ),
            }
            if message.tool_call_id is not None:
                results_by_id[message.tool_call_id] = result

    for call in calls:
        call["result"] = results_by_id.get(call["id"])
    return {
        "calls": calls,
        "unmatched_results": [
            result for call_id, result in results_by_id.items()
            if call_id not in {call["id"] for call in calls}
        ],
        "final_completion": final_completion,
    }


def _parse_final(completion: str) -> tuple[Any, bool, bool]:
    try:
        parsed = json.loads(completion)
    except (json.JSONDecodeError, TypeError):
        return None, False, False
    json_valid = True
    schema_valid = (
        isinstance(parsed, dict)
        and set(parsed) == {"value"}
        and isinstance(parsed.get("value"), str)
        and bool(parsed["value"].strip())
    )
    return parsed, json_valid, schema_valid


def evaluate_trace(
    trace: Mapping[str, Any], expected_call: Mapping[str, Any], expected_value: str
) -> tuple[dict[str, float], dict[str, Any]]:
    calls = list(trace["calls"])
    first = calls[0] if calls else None
    expected_arguments = expected_call["arguments"]
    arguments = first["arguments"] if first else {}
    protocol_valid = bool(calls) and all(
        call["parse_error"] is None and isinstance(call["arguments"], dict)
        for call in calls
    )
    tool_name_correct = bool(first and first["function"] == expected_call["function"])
    argument_values = {
        "ticker_argument_correct": arguments.get("ticker") == expected_arguments["ticker"],
        "metric_argument_correct": arguments.get("metric") == expected_arguments["metric"],
        "fiscal_period_argument_correct": (
            arguments.get("fiscal_period") == expected_arguments["fiscal_period"]
        ),
    }
    all_arguments_correct = all(argument_values.values()) and set(arguments) == set(expected_arguments)

    successful_result: dict[str, Any] | None = None
    if first and first.get("result") and first["result"]["error"] is None:
        try:
            candidate = json.loads(first["result"]["content"])
        except (json.JSONDecodeError, TypeError):
            candidate = None
        if isinstance(candidate, dict):
            successful_result = candidate

    parsed_final, json_valid, schema_valid = _parse_final(trace["final_completion"])
    final_value = parsed_final.get("value") if schema_valid else None
    value_correct = final_value == expected_value
    value_grounded = bool(
        schema_valid
        and successful_result is not None
        and final_value == successful_result.get("value")
    )
    tool_execution_successful = successful_result is not None
    exactly_one_call = len(calls) == 1
    task_complete = all(
        (
            protocol_valid,
            tool_name_correct,
            all_arguments_correct,
            exactly_one_call,
            tool_execution_successful,
            schema_valid,
            value_correct,
            value_grounded,
        )
    )
    values = {
        "tool_call_present": float(bool(calls)),
        "tool_protocol_valid": float(protocol_valid),
        "tool_name_correct": float(tool_name_correct),
        **{name: float(value) for name, value in argument_values.items()},
        "all_arguments_correct": float(all_arguments_correct),
        "exactly_one_call": float(exactly_one_call),
        "tool_execution_successful": float(tool_execution_successful),
        "json_valid": float(json_valid),
        "schema_valid": float(schema_valid),
        "value_correct": float(value_correct),
        "value_grounded": float(value_grounded),
        "task_complete": float(task_complete),
    }
    details = {
        "call_count": len(calls),
        "first_call": first,
        "parsed_final": parsed_final,
        "successful_tool_evidence": successful_result,
    }
    return values, details


@scorer(metrics={name: [mean()] for name in COMPONENT_NAMES})
def single_tool_lookup_scorer() -> Any:
    async def score(state: TaskState, target: Target) -> Score:
        expected_call = state.metadata["expected_call"]
        expected_value = json.loads(target.text)["value"]
        trace = extract_trace(state.messages, state.output.completion)
        values, details = evaluate_trace(trace, expected_call, expected_value)
        output_usage = state.output.usage.model_dump(mode="json") if state.output.usage else None
        return Score(
            value=values,
            answer=state.output.completion,
            metadata={
                "complete_prompt": state.input_text,
                "tool_contract": tool_contract(),
                "expected_call": expected_call,
                "expected_value": expected_value,
                "observed_trace": trace,
                "source": {
                    key: state.metadata[key]
                    for key in ("ticker", "metric", "fiscal_period", "unit", "source_file", "fixture_version")
                },
                "model": str(state.model),
                "generation": {
                    "temperature": 0,
                    "response_schema": RESPONSE_SCHEMA,
                    "output_usage": output_usage,
                    "output_time": state.output.time,
                    "output_error": state.output.error,
                },
                "component_values": values,
                "diagnostics": details,
            },
        )

    return score


@task
def single_tool_financial_metric() -> Task:
    """Use one frozen lookup tool and return one structured financial value."""
    return Task(
        dataset=load_samples(),
        solver=run_single_tool_lookup(),
        scorer=single_tool_lookup_scorer(),
        config=GenerateConfig(temperature=0),
        message_limit=6,
        turn_limit=2,
        token_limit="output:4096",
    )
