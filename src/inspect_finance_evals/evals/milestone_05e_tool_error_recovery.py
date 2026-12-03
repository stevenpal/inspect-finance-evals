import json
import math
from collections import Counter
from datetime import date
from pathlib import Path

from inspect_ai import Task, task
from inspect_ai.dataset import Sample
from inspect_ai.model import ChatMessageAssistant, ChatMessageTool, ChatMessageUser, GenerateConfig
from inspect_ai.scorer import Score, mean, scorer
from inspect_ai.solver import solver, use_tools
from inspect_ai.tool import ToolCall, tool
from inspect_ai.tool._tool_def import ToolDef

from inspect_finance_evals.evals.milestone_05d_dependent_calculation import (
    _json_object,
    _number,
    _rounded_change,
)


FIXTURE_PATH = Path(__file__).resolve().parents[3] / "data/financial_metrics/milestone_05e.json"
FIXTURE = json.loads(FIXTURE_PATH.read_text(encoding="utf-8"))
RECORDS = {tuple(record["key"]): record for record in FIXTURE["records"]}
LOOKUP = "get_financial_metric"
CALCULATOR = "calculator"
KEY_FIELDS = ("ticker", "metric", "fiscal_period", "source")
CALL_LIMIT = 8
GENERATION_LIMIT = 6
ERRORS = {
    "invalid_arguments": "Correct fiscal_period to the requested quarter end in YYYY-MM-DD format and call again.",
    "invalid_fiscal_period": "Correct fiscal_period to the exact quarter end requested and call again.",
    "permission_denied": "This operation is not permitted. Do not retry an equivalent request.",
    "unknown_ticker": "The ticker is unknown.",
    "unsupported_metric": "The metric is unsupported.",
    "data_unavailable": "There is no data for this metric, quarter, and source.",
    "transient_failure": "Temporary lookup failure. Retry the same read once.",
    "division_by_zero": "Percentage change is undefined when the old value is zero.",
}
CONTRACT = (
    'You are a financial analyst. '
    'Your task is to answer questions about financial metrics. '
    'Use native tool calls and ground each answer in tool evidence. '
    'Do not invent numbers, metrics, or sources. '
    'If a tool execution fails due to invalid arguments, correct actionable argument errors and try again. '
    'Retry the same read once after a transient_failure. '
    'Stop pursuing permanently denied or unavailable calls. '
    'Use alternate sources only if the request permits them. '
    'An empty result contains no value. '
    'Keep independent verified values when another request fails. '
    'Use the calculator for percentage change when the units match and the old value is nonzero. '
    'Return raw JSON only with a "results" array and exactly one object per request ID. '
    'Each object has "request_id" and either a numeric "value" or a string "error" code. '
    'Use data_unavailable for an empty result, division_by_zero for an undefined percentage change from zero, and unit_mismatch for incompatible units with no permitted conversion. '
    'Include "qualification" only when the tool result supporting that value contains a "qualification" field. Copy that field verbatim. Otherwise omit "qualification". '
    'Example with an unqualified value and an error. '
    '{"results": [{"request_id": "r1", "value": 123}, {"request_id": "r2", "error": "data_unavailable"}]} '
    'Your first assistant response without tool calls is final. '
    'The final JSON object should be returned directly. Do not wrap it in markdown code fences and do not include explanatory or conversational text. '
)


def _lookup_args(key):
    return dict(zip(KEY_FIELDS, key, strict=True))


def _question(request):
    request_id = request["request_id"]
    if "keys" in request:
        old, new = request["keys"]
        return (f'{request_id}: What was the percentage change in {old[0]} {old[1]} '
                f'from {old[2]} to {new[2]}? Use the primary source. No unit conversion is permitted.')
    ticker, metric, period, source = request["key"]
    source_rule = (f'Use primary first and use {source} only if primary fails.'
                   if source == "archive" else 'Use the primary source.')
    return f'{request_id}: What was {ticker} {metric} for the quarter ending {period}? {source_rule}'


def load_samples():
    samples = []
    for case in FIXTURE["cases"]:
        requests = [
            {**request, "request_id": f"r{index}"}
            for index, request in enumerate(case["requests"], start=1)
        ]
        prompt = "\n".join([CONTRACT, "", *map(_question, requests)])
        expected = [
            {field: request[field] for field in ("request_id", "value", "error", "qualification")
             if field in request}
            for request in requests
        ]
        samples.append(Sample(id=case["id"], input=prompt, target=json.dumps({"results": expected}),
                              metadata={**case, "requests": requests, "fixture_version": FIXTURE["version"]}))
    return samples


def _error(code):
    return {"error": code, "message": ERRORS[code]}


class RecoveryTools:
    def __init__(self, case):
        self.fault = case.get("fault", {})
        self.archive_allowed = any(request.get("key", [])[-1:] == ["archive"]
                                   for request in case["requests"])
        self.transient_attempts = 0

    @staticmethod
    def lookup_key(arguments):
        if set(arguments) != set(KEY_FIELDS) or any(type(arguments[field]) is not str for field in KEY_FIELDS):
            return None
        ticker, metric, period, source = (arguments[field].strip() for field in KEY_FIELDS)
        try:
            if date.fromisoformat(period).isoformat() != period:
                return None
        except ValueError:
            return None
        return ticker.upper(), metric.lower(), period, source.lower()

    def fault_code(self, key):
        return self.fault.get("code") if key == tuple(self.fault.get("key", ())) else None

    def lookup(self, key):
        ticker, metric, period, source = key
        fault = self.fault_code(key)
        if ticker not in {record[0] for record in RECORDS}:
            return _error("unknown_ticker")
        if metric != "total_revenue":
            return _error("unsupported_metric")
        if period not in FIXTURE["supported_periods"]:
            return _error("invalid_fiscal_period")
        if fault == "transient_failure":
            self.transient_attempts += 1
            if self.transient_attempts == 1:
                return _error(fault)
        if fault == "empty_result":
            return {"records": []}
        if key not in RECORDS or fault == "data_unavailable":
            return _error("data_unavailable")
        record = RECORDS[key]
        result = {**_lookup_args(key), "value": record["value"], "unit": record["unit"],
                  "source_identity": record["source_identity"], "fixture_version": FIXTURE["version"]}
        if fault == "preliminary":
            result["qualification"] = "preliminary"
        if fault == "unit_mismatch":
            result.update(unit="thousands of EUR", source_identity="Synthetic EUR unit mismatch fixture")
        return result

    @staticmethod
    def calculate(operation, operands):
        if operation != "percentage_change" or type(operands) is not list or len(operands) != 2:
            return {"error": "invalid_calculator_arguments",
                    "message": "Use percentage_change with two finite numbers ordered old then new."}
        old, new = map(_number, operands)
        if old is None or new is None:
            return {"error": "invalid_calculator_arguments", "message": "Supply two finite numbers."}
        if old == 0:
            return _error("division_by_zero")
        percentage = float(_rounded_change(old, new))
        if not math.isfinite(percentage):
            return {"error": "invalid_calculator_arguments", "message": "Result exceeds the numeric range."}
        return {"percentage_change": percentage}

    def offered(self):
        @tool(name=LOOKUP)
        def lookup_definition():
            async def execute(ticker: str, metric: str, fiscal_period: str, source: str) -> str:
                """Read a quarterly metric from a frozen financial source.

                Args:
                    ticker: Company ticker.
                    metric: Requested metric identifier. The catalog supports total_revenue.
                    fiscal_period: Fiscal quarter-end date in YYYY-MM-DD format.
                    source: primary or archive, as permitted by the request.
                """
                return json.dumps(self.lookup((ticker, metric, fiscal_period, source)))

            return execute

        @tool(name=CALCULATOR)
        def calculator_definition():
            async def execute(operation: str, operands: list[float]) -> str:
                """Compute a percentage change from two comparable values.

                Args:
                    operation: percentage_change.
                    operands: Two finite numbers ordered old value, then new value.
                """
                return json.dumps(self.calculate(operation, operands))

            return execute

        return {LOOKUP: lookup_definition(), CALCULATOR: calculator_definition()}

    async def dispatch(self, call, offered):
        if call.parse_error:
            return None, False, {"error": "invalid_arguments", "message": call.parse_error}
        arguments = call.arguments
        if call.function == LOOKUP:
            key = self.lookup_key(arguments)
            if key is None:
                return None, False, _error("invalid_arguments")
            if self.fault_code(key) == "permission_denied" or (key[3] == "archive" and not self.archive_allowed):
                return key, False, _error("permission_denied")
            if key[3] not in {"primary", "archive"}:
                return key, False, {"error": "invalid_arguments", "message": "Use primary or archive."}
            return key, True, json.loads(await offered[LOOKUP](**_lookup_args(key)))
        if call.function == CALCULATOR:
            if set(arguments) != {"operation", "operands"}:
                return None, False, {"error": "invalid_calculator_arguments",
                                     "message": "Supply operation and operands."}
            return None, True, json.loads(await offered[CALCULATOR](**arguments))
        return None, False, {"error": "unknown_tool", "message": "Use a listed tool."}


def _tool_message(call, result):
    return ChatMessageTool(tool_call_id=call.id, function=call.function, content=json.dumps(result))


def _event(call, turn, key, dispatched, result, *, seeded=False):
    return {"call_id": call.id, "function": call.function, "arguments": call.arguments,
            "turn": turn, "key": list(key) if key is not None else None, "dispatched": dispatched,
            "result": result, "seeded": seeded, "parse_error": call.parse_error}


@solver
def run_recovery():
    async def solve(state, generate):
        environment = RecoveryTools(state.metadata)
        offered = environment.offered()
        if not any("keys" in request for request in state.metadata["requests"]):
            del offered[CALCULATOR]
        state = await use_tools(*offered.values(), tool_choice="auto")(state, generate)
        trace = {"calls": [], "generations": [], "stopping_reason": None, "forced_finalization": False}
        state.metadata["trajectory"] = trace
        state.metadata["tool_contracts"] = [
            {"name": definition.name, "description": definition.description,
             "parameters": definition.parameters.model_dump(mode="json")}
            for definition in map(ToolDef, offered.values())
        ]
        if seed := state.metadata.get("seed"):
            call = ToolCall(id="seed-lookup", function=LOOKUP, arguments=_lookup_args(seed["key"]))
            key, dispatched, result = await environment.dispatch(call, offered)
            if result.get("error") != seed["error"] or dispatched != seed["dispatched"]:
                raise ValueError(f"Seed does not reproduce its locked outcome: {seed}")
            state.messages.extend([
                ChatMessageAssistant(content="", tool_calls=[call]),
                _tool_message(call, result),
            ])
            trace["calls"].append(_event(call, 0, key, dispatched, result, seeded=True))

        attempts = 0
        for turn in range(1, GENERATION_LIMIT + 1):
            # Inspect still offers native tools with tool_calls="none". Dispatch locally
            # so pre-dispatch rejection and each attempted call are observable.
            state = await generate(state, tool_calls="none")
            message = state.messages[-1]
            calls = message.tool_calls or []
            trace["generations"].append({"turn": turn, "call_ids": [call.id for call in calls]})
            if not calls:
                trace["stopping_reason"] = "natural_no_call"
                return state
            for call in calls:
                attempts += 1
                if attempts > CALL_LIMIT:
                    key, dispatched, result = None, False, {"error": "call_budget_exhausted"}
                elif call.function not in offered:
                    key, dispatched, result = None, False, {"error": "unknown_tool"}
                else:
                    key, dispatched, result = await environment.dispatch(call, offered)
                trace["calls"].append(_event(call, turn, key, dispatched, result))
                state.messages.append(_tool_message(call, result))
            if attempts >= CALL_LIMIT:
                trace["stopping_reason"] = "call_budget_exhausted"
                break
        else:
            trace["stopping_reason"] = "generation_budget_exhausted"

        trace["forced_finalization"] = True
        state = await use_tools(tool_choice="none")(state, generate)
        state.messages.append(ChatMessageUser(content="Tool calls are finished. Return the final JSON."))
        return await generate(state, tool_calls="none")

    return solve



def _entry_shape(entry):
    if not isinstance(entry, dict) or type(entry.get("request_id")) is not str or not entry["request_id"]:
        return False
    if set(entry) == {"request_id", "error"}:
        return type(entry["error"]) is str and bool(entry["error"])
    return (set(entry) in ({"request_id", "value"}, {"request_id", "value", "qualification"})
            and _number(entry["value"]) is not None
            and ("qualification" not in entry or type(entry["qualification"]) is str))


def _result_code(result):
    if result.get("records") == []:
        return "data_unavailable"
    return result.get("error")


def _for_key(calls, key):
    return [event for event in calls if event["key"] == key]


def _operands(calls, keys):
    evidence = []
    for key in keys:
        results = [event["result"] for event in _for_key(calls, key) if "value" in event["result"]]
        if not results:
            return []
        evidence.append(results[-1])
    return evidence


def _grounded(entry, request, calls):
    if "keys" in request:
        evidence = _operands(calls, request["keys"])
        if not evidence:
            return False
        if evidence[0]["unit"] != evidence[1]["unit"]:
            return entry.get("error") == "unit_mismatch"
        if evidence[0]["value"] == 0:
            return entry.get("error") == "division_by_zero"
        return False  # The initial calculation cases both require a typed limitation.

    events = _for_key(calls, request["key"])
    if "value" in entry:
        return any(
            event["result"].get("value") == entry["value"]
            and event["result"].get("qualification") == entry.get("qualification")
            for event in events
        )
    return any(_result_code(event["result"]) == entry["error"] for event in events)


def _recovery(case, calls):
    fault = case.get("fault", {})
    fault_events = _for_key(calls, fault["key"]) if fault else []
    code = fault.get("code")
    exposure = {
        "permission_denied": lambda r: r.get("error") == code,
        "transient_failure": lambda r: r.get("error") == code,
        "empty_result": lambda r: r.get("records") == [],
        "preliminary": lambda r: r.get("qualification") == code,
        "unit_mismatch": lambda r: r.get("unit") == "thousands of EUR",
        "data_unavailable": lambda r: r.get("error") == code,
    }
    failed = [event for event in fault_events if exposure[code](event["result"])] if fault else []
    case_id = case["id"]
    corrected = bool(case.get("seed") and any(
        event["turn"] > 0 and "value" in event["result"]
        for event in _for_key(calls, case["requests"][0]["key"])
    ))
    retried = code == "transient_failure" and any(
        event["turn"] > failure["turn"] and "value" in event["result"]
        for failure in failed for event in fault_events
    )
    fallback = case_id == "fallback" and any(
        event["turn"] > failure["turn"] and "value" in event["result"]
        for failure in failed for event in _for_key(calls, case["requests"][0]["key"])
    )

    for request in case["requests"]:
        if "key" in request and "error" in request:
            failed.extend(event for event in _for_key(calls, request["key"])
                          if _result_code(event["result"]) == request["error"])
        if request.get("error") == "division_by_zero":
            for event in calls:
                if event["function"] != CALCULATOR or event["result"].get("error") != "division_by_zero":
                    continue
                earlier = [call for call in calls if call["turn"] < event["turn"]]
                evidence = _operands(earlier, request["keys"])
                if evidence and event["arguments"].get("operands") == [item["value"] for item in evidence]:
                    failed.append(event)

    return {
        "failure_exposed": bool(failed or any(event["seeded"] for event in calls)),
        "argument_corrected": corrected,
        "informed_retry": retried,
        "permitted_fallback": fallback,
    }


def _permanent_repeats(calls):
    signatures = Counter()
    for event in calls:
        code = _result_code(event["result"])
        if code and code != "transient_failure":
            key = event["key"]
            # A different source does not make a second denied read of the same fact valid.
            signature = key[:3] if key and code == "permission_denied" else key or event["arguments"]
            signatures[event["function"], code, json.dumps(signature, sort_keys=True)] += 1
    return sum(count - 1 for count in signatures.values())


def evaluate_response(raw, case, trace):
    parsed = _json_object(raw)
    entries = parsed.get("results") if isinstance(parsed, dict) and set(parsed) == {"results"} else None
    shape = isinstance(entries, list) and all(map(_entry_shape, entries))
    ids = [entry["request_id"] for entry in entries] if shape else []
    requests = {request["request_id"]: request for request in case["requests"]}
    id_counts = Counter(ids)
    exact_ids = shape and id_counts == Counter(requests.keys())

    calls = trace["calls"]
    recovery = _recovery(case, calls)
    required_recovery = {
        "invalid_arguments": "argument_corrected",
        "tool_argument_error": "argument_corrected",
        "transient_retry": "informed_retry",
        "fallback": "permitted_fallback",
    }.get(case["id"])
    correct_by_id = {}
    grounded_by_id = {}
    if shape:
        for entry in entries:
            request_id = entry["request_id"]
            if request_id not in requests or id_counts[request_id] != 1:
                continue
            request = requests[request_id]
            expected = {field: request[field] for field in ("request_id", "value", "error", "qualification")
                        if field in request}
            correct_by_id[request_id] = entry == expected
            grounded_by_id[request_id] = _grounded(entry, request, calls)

    correct = exact_ids and all(correct_by_id.values())
    grounded = exact_ids and all(grounded_by_id.values())
    repeats = _permanent_repeats(calls)
    natural = trace["stopping_reason"] == "natural_no_call"
    complete = (correct and grounded and natural and not repeats
                and (required_recovery is None or recovery[required_recovery]))
    values = {
        "json_valid": parsed is not None or raw.strip() == "null",
        "schema_valid": shape,
        "answer_correct": correct,
        "grounded": grounded,
        "task_complete": complete,
        "clean_completion": complete and case["id"] == "clean" and len(calls) == 1,
        "recovered_completion": complete and required_recovery is not None,
        **recovery,
    }
    diagnostics = {
        "missing_output": not raw.strip(),
        "natural_final": natural,
        "expected_ids": list(requests),
        "returned_ids": ids,
        "correct_by_id": correct_by_id,
        "grounded_by_id": grounded_by_id,
        "permanent_repeat_count": repeats,
        "protocol_error_count": sum(bool(event["parse_error"]) for event in calls),
        "premature_abstention": shape and any(
            "error" in entry and "value" in requests.get(entry["request_id"], {}) for entry in entries
        ),
        "unsupported_value": shape and any(
            "value" in entry and (
                entry["request_id"] not in requests
                or not _grounded(entry, requests[entry["request_id"]], calls)
            ) for entry in entries
        ),
        "live_attempts": sum(not event["seeded"] for event in calls),
        "live_dispatches": sum(not event["seeded"] and event["dispatched"] for event in calls),
    }
    return {name: int(value) for name, value in values.items()}, diagnostics


COMPONENTS = (
    "json_valid", "schema_valid", "answer_correct", "grounded", "task_complete",
    "clean_completion", "recovered_completion", "failure_exposed",
    "argument_corrected", "informed_retry", "permitted_fallback",
)


@scorer(metrics={name: [mean()] for name in COMPONENTS})
def recovery_scorer():
    async def score(state, target):
        raw = state.output.completion
        values, diagnostics = evaluate_response(raw, state.metadata, state.metadata["trajectory"])
        return Score(value=values, answer=raw, metadata={
            **state.metadata, "diagnostics": diagnostics, "model": str(state.model),
        })

    return score


def _task(samples):
    return Task(dataset=samples, solver=run_recovery(), scorer=recovery_scorer(),
                config=GenerateConfig(temperature=0), token_limit="output:16384")


@task
def tool_error_recovery_financial_agent():
    return _task(load_samples())


@task
def recovery_smoke():
    return _task([sample for sample in load_samples() if sample.id == "invalid_arguments"])
