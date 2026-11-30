from __future__ import annotations

from collections import Counter, defaultdict
import json
from typing import Any, Mapping, Sequence

from inspect_ai import Task, task
from inspect_ai.dataset import Sample
from inspect_ai.model import ChatMessage, ChatMessageAssistant, ChatMessageUser, GenerateConfig
from inspect_ai.scorer import Score, Target, mean, scorer
from inspect_ai.solver import Generate, TaskState, solver, use_tools
from inspect_ai.tool import Tool, ToolError, tool

from inspect_finance_evals.evals import milestone_05b_tool_selection as m5b


MAX_EXECUTED_CALLS = 6
MAX_TOOL_GENERATIONS = 6
TOOL_NAMES = m5b.TOOL_NAMES
FIXTURE = m5b.FIXTURE
METRIC_LOOKUP = m5b.METRIC_LOOKUP
COMPANY_LOOKUP = m5b.COMPANY_LOOKUP
get_financial_metric = m5b.get_financial_metric
get_company_profile = m5b.get_company_profile
get_market_price = m5b.get_market_price
tool_contracts = m5b.tool_contracts

PROMPT_PREFIX_ORIG = """You are answering one retrieval request using the available information tools. Every requested fact is independent. Use native tool calls, rely only on returned evidence, and correct a failed or mistaken call while budget remains. Do not invent missing data.

Your first assistant response containing no native tool calls is final. It must contain only one JSON object with exactly one field named results. results must be an array containing exactly one entry for every requested request_id. Each entry must contain exactly two non-empty string fields, request_id and value, with no additional fields. Array order does not matter. Copy each displayed value exactly from its corresponding evidence.

Structural example using synthetic identifiers and values only:
{"results":[{"request_id":"synthetic_fact_a","value":"SYNTHETIC_VALUE_A"},{"request_id":"synthetic_fact_b","value":"SYNTHETIC_VALUE_B"}]}

Requested facts:
{requests}"""

PROMPT_PREFIX_V1_ARGS = """You are answering one retrieval request using the available information tools. Every requested fact is independent. Use native tool calls, rely only on returned evidence, and correct a failed or mistaken call while budget remains. Do not invent missing data.

Your first assistant response containing no native tool calls is final. It must contain only one JSON object with exactly one field named results. results must be an array containing exactly one entry for every requested request_id. Each entry must contain exactly two non-empty string fields, request_id and value, with no additional fields. Array order does not matter. Copy each displayed value exactly from its corresponding evidence.

When making a native tool call, pass the arguments directly using the parameter names defined by that tool. Do not wrap arguments in JSON Schema fields such as "properties", "type", or "required".

Structural example using synthetic identifiers and values only:
{"results":[{"request_id":"synthetic_fact_a","value":"SYNTHETIC_VALUE_A"},{"request_id":"synthetic_fact_b","value":"SYNTHETIC_VALUE_B"}]}

Requested facts:
{requests}"""

PROMPT_PREFIX_V2_ARGS_JSON = """You are answering one retrieval request using the available information tools. Every requested fact is independent. Use native tool calls, rely only on returned evidence, and correct a failed or mistaken call while budget remains. Do not invent missing data.

Your first assistant response containing no native tool calls is final. It must contain only one JSON object with exactly one field named results. results must be an array containing exactly one entry for every requested request_id. Each entry must contain exactly two non-empty string fields, request_id and value, with no additional fields. Array order does not matter. Copy each displayed value exactly from its corresponding evidence.

When making a native tool call, pass the arguments directly using the parameter names defined by that tool. Do not wrap arguments in JSON Schema fields such as "properties", "type", or "required".

When all requested evidence has been collected, return the final JSON object directly. Do not wrap it in markdown code fences and do not include explanatory or conversational text.

Structural example using synthetic identifiers and values only:
{"results":[{"request_id":"synthetic_fact_a","value":"SYNTHETIC_VALUE_A"},{"request_id":"synthetic_fact_b","value":"SYNTHETIC_VALUE_B"}]}

Requested facts:
{requests}"""

PROMPT_PREFIX = """You are answering one retrieval request using the available information tools. Every requested fact is independent. Use native tool calls, rely only on returned evidence, and correct a failed or mistaken call while budget remains. Do not invent missing data.

When making a native tool call, pass the arguments directly using the parameter names defined by that tool. Do not wrap arguments in JSON Schema fields such as "properties", "type", or "required".

When all requested evidence has been collected, return the final JSON object directly. Do not wrap it in markdown code fences and do not include explanatory or conversational text.

You must obtain successful tool evidence for every requested fact before producing the final response. Do not answer any requested fact from memory or general knowledge. If a requested fact does not yet have successful evidence, continue using the available tools while budget remains.

Your first assistant response containing no native tool calls is final. It must contain only one JSON object with exactly one field named results. results must be an array containing exactly one entry for every requested request_id. Each entry must contain exactly two non-empty string fields, request_id and value, with no additional fields. Array order does not matter. Copy each displayed value exactly from its corresponding evidence.

Structural example using synthetic identifiers and values only:
{"results":[{"request_id":"synthetic_fact_a","value":"SYNTHETIC_VALUE_A"},{"request_id":"synthetic_fact_b","value":"SYNTHETIC_VALUE_B"}]}

Requested facts:
{requests}"""


def _metric(request_id: str, label: str, ticker: str, metric: str, period: str) -> dict[str, Any]:
    record = METRIC_LOOKUP[(ticker, metric, period)]
    if record.value is None:
        raise ValueError(f"5C cases require successful evidence: {record.key}")
    return {"request_id": request_id, "label": label, "tool": "get_financial_metric",
            "args": {"ticker": ticker, "metric": metric, "fiscal_period": period},
            "evidence_field": "value", "value": record.value,
            "source_identity": record.source_identity}


def _profile(request_id: str, label: str, ticker: str, field: str) -> dict[str, Any]:
    company = COMPANY_LOOKUP[ticker]
    return {"request_id": request_id, "label": label, "tool": "get_company_profile",
            "args": {"ticker": ticker}, "evidence_field": field,
            "value": company["profile"][field],
            "source_identity": FIXTURE["sources"]["profiles"]}


def _price(request_id: str, label: str, ticker: str, date: str = "2024-06-28") -> dict[str, Any]:
    company = COMPANY_LOOKUP[ticker]
    return {"request_id": request_id, "label": label, "tool": "get_market_price",
            "args": {"ticker": ticker, "date": date}, "evidence_field": "value",
            "value": company["prices"][date],
            "source_identity": FIXTURE["sources"]["prices"]}


CASES: tuple[dict[str, Any], ...] = (
    {"id": "two-company-ttm-revenue", "group": "same_tool", "requests": (
        _metric("aapl_ttm_revenue", "AAPL total revenue for TTM", "AAPL", "total_revenue", "TTM"),
        _metric("msft_ttm_revenue", "MSFT total revenue for TTM", "MSFT", "total_revenue", "TTM"))},
    {"id": "aapl-two-quarter-metrics", "group": "same_tool", "requests": (
        _metric("aapl_q2_operating_income", "AAPL operating income for the quarter ending 2026-06-30", "AAPL", "operating_income", "2026-06-30"),
        _metric("aapl_q2_net_income", "AAPL net income for the quarter ending 2026-06-30", "AAPL", "net_income", "2026-06-30"))},
    {"id": "two-company-closing-prices", "group": "same_tool", "requests": (
        _price("aapl_2024_06_28_close", "AAPL displayed closing price on 2024-06-28", "AAPL"),
        _price("goog_2024_06_28_close", "GOOG displayed closing price on 2024-06-28", "GOOG"))},
    {"id": "two-company-profile-fields", "group": "same_tool", "requests": (
        _profile("aapl_industry", "AAPL industry", "AAPL", "industry"),
        _profile("goog_sector", "GOOG sector", "GOOG", "sector"))},
    {"id": "three-company-ttm-net-income", "group": "same_tool", "requests": (
        _metric("aapl_ttm_net_income", "AAPL net income for TTM", "AAPL", "net_income", "TTM"),
        _metric("msft_ttm_net_income", "MSFT net income for TTM", "MSFT", "net_income", "TTM"),
        _metric("goog_ttm_net_income", "GOOG net income for TTM", "GOOG", "net_income", "TTM"))},
    {"id": "three-company-profile-names", "group": "same_tool", "requests": (
        _profile("aapl_company_name", "AAPL canonical company name", "AAPL", "company_name"),
        _profile("msft_company_name", "MSFT canonical company name", "MSFT", "company_name"),
        _profile("goog_company_name", "GOOG canonical company name", "GOOG", "company_name"))},
    {"id": "metric-and-profile", "group": "mixed_tool", "requests": (
        _metric("msft_ttm_operating_income", "MSFT operating income for TTM", "MSFT", "operating_income", "TTM"),
        _profile("goog_industry", "GOOG industry", "GOOG", "industry"))},
    {"id": "metric-and-price", "group": "mixed_tool", "requests": (
        _metric("goog_q2_total_revenue", "GOOG total revenue for the quarter ending 2026-06-30", "GOOG", "total_revenue", "2026-06-30"),
        _price("msft_2024_06_28_close", "MSFT displayed closing price on 2024-06-28", "MSFT"))},
    {"id": "profile-and-price", "group": "mixed_tool", "requests": (
        _profile("msft_exchange", "MSFT exchange in the frozen profile", "MSFT", "exchange"),
        _price("aapl_2024_06_28_close", "AAPL displayed closing price on 2024-06-28", "AAPL"))},
    {"id": "metric-and-other-profile", "group": "mixed_tool", "requests": (
        _metric("aapl_ttm_diluted_eps", "AAPL diluted EPS for TTM", "AAPL", "diluted_eps", "TTM"),
        _profile("msft_industry", "MSFT industry", "MSFT", "industry"))},
    {"id": "all-three-tools", "group": "mixed_tool", "requests": (
        _metric("aapl_q2_total_revenue", "AAPL total revenue for the quarter ending 2026-06-30", "AAPL", "total_revenue", "2026-06-30"),
        _profile("msft_sector", "MSFT sector", "MSFT", "sector"),
        _price("goog_2024_06_28_close", "GOOG displayed closing price on 2024-06-28", "GOOG"))},
    {"id": "two-metrics-and-price", "group": "mixed_tool", "requests": (
        _metric("msft_q2_diluted_eps", "MSFT diluted EPS for the quarter ending 2026-06-30", "MSFT", "diluted_eps", "2026-06-30"),
        _metric("goog_ttm_operating_income", "GOOG operating income for TTM", "GOOG", "operating_income", "TTM"),
        _price("aapl_2024_06_28_close", "AAPL displayed closing price on 2024-06-28", "AAPL"))},
)


def _call_key(function: str, arguments: Mapping[str, Any]) -> str:
    return json.dumps([function, arguments], sort_keys=True, separators=(",", ":"))


def validate_cases(cases: Sequence[Mapping[str, Any]] = CASES) -> None:
    if len(cases) != 12 or Counter(case["group"] for case in cases) != {"same_tool": 6, "mixed_tool": 6}:
        raise ValueError("5C requires six same-tool and six mixed-tool cases")
    shape = Counter((case["group"], len(case["requests"])) for case in cases)
    if shape != {("same_tool", 2): 4, ("same_tool", 3): 2,
                 ("mixed_tool", 2): 4, ("mixed_tool", 3): 2}:
        raise ValueError("5C requires four two-fact and two three-fact cases in each group")
    for case in cases:
        requests = list(case["requests"])
        ids = [item["request_id"] for item in requests]
        keys = [_call_key(item["tool"], item["args"]) for item in requests]
        if len(set(ids)) != len(ids) or not all(ids):
            raise ValueError(f"case {case['id']} has invalid request IDs")
        if len(set(keys)) != len(keys):
            raise ValueError(f"case {case['id']} does not require distinct calls")
        tools = {item["tool"] for item in requests}
        if (case["group"] == "same_tool") != (len(tools) == 1):
            raise ValueError(f"case {case['id']} has incorrect tool grouping")
        for item in requests:
            if item["tool"] not in TOOL_NAMES or item["value"] is None or not item["source_identity"]:
                raise ValueError(f"case {case['id']} has invalid successful evidence")


validate_cases()


def load_samples() -> list[Sample]:
    samples = []
    for case in CASES:
        requests = list(case["requests"])
        expected_results = [{"request_id": item["request_id"], "value": item["value"]} for item in requests]
        prompt_requests = "\n".join(f"- request_id={item['request_id']}: {item['label']}" for item in requests)
        minimum_calls = [{"function": item["tool"], "arguments": item["args"]} for item in requests]
        metadata = {
            "case_id": case["id"], "group": case["group"], "expected_requests": requests,
            "minimum_calls": minimum_calls, "minimum_call_count": len(minimum_calls),
            "expected_results": expected_results, "fixture_version": FIXTURE["version"],
            "source_identities": FIXTURE["sources"],
            "budgets": {"executed_calls": MAX_EXECUTED_CALLS, "tool_generations": MAX_TOOL_GENERATIONS},
        }
        target = {"results": expected_results}
        samples.append(Sample(id=case["id"], input=PROMPT_PREFIX.replace("{requests}", prompt_requests),
                              target=json.dumps(target, sort_keys=True), metadata=metadata))
    return samples


def _budgeted_tools(counter: dict[str, int]) -> tuple[Tool, Tool, Tool]:
    def reserve() -> None:
        if counter["executed"] >= MAX_EXECUTED_CALLS:
            raise ToolError("Call budget exhausted; this excess attempt was not executed.")
        counter["executed"] += 1

    @tool(name="get_financial_metric", parallel=False)
    def metric_tool() -> Tool:
        async def execute(ticker: str, metric: str, fiscal_period: str) -> str:
            """Look up one frozen financial metric.

            Args:
                ticker: Canonical uppercase ticker: AAPL, MSFT, or GOOG.
                metric: One of total_revenue, operating_income, net_income, diluted_eps.
                fiscal_period: TTM or the ISO quarter end 2026-06-30.
            """
            reserve()
            return await get_financial_metric()(ticker, metric, fiscal_period)
        return execute

    @tool(name="get_company_profile", parallel=False)
    def profile_tool() -> Tool:
        async def execute(ticker: str) -> str:
            """Look up one frozen compact company profile.

            Args:
                ticker: Canonical uppercase ticker: AAPL, MSFT, or GOOG.
            """
            reserve()
            return await get_company_profile()(ticker)
        return execute

    @tool(name="get_market_price", parallel=False)
    def price_tool() -> Tool:
        async def execute(ticker: str, date: str) -> str:
            """Look up one frozen displayed closing price.

            Args:
                ticker: Canonical uppercase ticker: AAPL, MSFT, or GOOG.
                date: Canonical ISO market date in YYYY-MM-DD form.
            """
            reserve()
            return await get_market_price()(ticker, date)
        return execute

    return metric_tool(), profile_tool(), price_tool()


def _assistant_calls(messages: Sequence[ChatMessage]) -> list[Any]:
    return [call for message in messages if isinstance(message, ChatMessageAssistant)
            for call in (message.tool_calls or [])]


@solver
def run_multiple_retrieval() -> Any:
    async def solve(state: TaskState, generate: Generate) -> TaskState:
        start = len(state.messages)
        counter = {"executed": 0}
        state.metadata["trajectory"] = {"tool_generations": 0, "forced_finalization": False,
                                        "stopping_reason": None, "runtime_errors": [], "executed_calls": 0}
        state = await use_tools(*_budgeted_tools(counter), tool_choice="auto")(state, generate)
        for _ in range(MAX_TOOL_GENERATIONS):
            before = len(_assistant_calls(state.messages[start:]))
            state = await generate(state, tool_calls="single")
            state.metadata["trajectory"]["tool_generations"] += 1
            state.metadata["trajectory"]["executed_calls"] = counter["executed"]
            new_assistants = [message for message in state.messages[start:]
                              if isinstance(message, ChatMessageAssistant)][before:]
            latest = new_assistants[-1] if new_assistants else None
            calls = list(latest.tool_calls or []) if latest else []
            if not calls:
                state.metadata["trajectory"]["stopping_reason"] = "natural_no_call"
                return state
            if counter["executed"] >= MAX_EXECUTED_CALLS:
                state.metadata["trajectory"]["stopping_reason"] = "call_budget_exhausted"
                break
        else:
            state.metadata["trajectory"]["stopping_reason"] = "generation_budget_exhausted"
        state.metadata["trajectory"]["forced_finalization"] = True
        state = await use_tools(tool_choice="none")(state, generate)
        state.messages.append(ChatMessageUser(
            content="No more tool calls can be executed. Return your final JSON object now."))
        return await generate(state, tool_calls="none")
    return solve


extract_trace = m5b.extract_trace


def _parse_final(completion: str) -> tuple[Any, bool, bool, list[dict[str, str]]]:
    try:
        parsed = json.loads(completion)
    except (json.JSONDecodeError, TypeError):
        return None, False, False, []
    schema_valid = isinstance(parsed, dict) and set(parsed) == {"results"} and isinstance(parsed["results"], list)
    if schema_valid:
        schema_valid = all(
            isinstance(item, dict) and set(item) == {"request_id", "value"}
            and isinstance(item["request_id"], str) and bool(item["request_id"].strip())
            and isinstance(item["value"], str) and bool(item["value"].strip())
            for item in parsed["results"]
        )
    entries = list(parsed["results"]) if schema_valid else []
    return parsed, True, schema_valid, entries


COMPONENT_NAMES = (
    "tool_protocol_valid", "required_evidence_recall", "retrieved_evidence_precision",
    "complete_evidence", "call_efficiency", "call_budget_respected", "generation_budget_respected",
    "json_valid", "schema_valid", "required_result_recall", "returned_result_precision",
    "association_correct", "collection_exact", "grounded", "clean_completion",
    "recovered_completion", "task_complete",
)


def _successful_payload(call: Mapping[str, Any]) -> dict[str, Any] | None:
    result = call.get("result")
    if not result or result.get("error"):
        return None
    try:
        payload = json.loads(result["content"])
    except (json.JSONDecodeError, TypeError, KeyError):
        return None
    return payload if isinstance(payload, dict) and payload.get("status") == "ok" else None


def evaluate_trace(trace: Mapping[str, Any], metadata: Mapping[str, Any]) -> tuple[dict[str, float], dict[str, Any]]:
    calls = list(trace.get("calls", []))
    expected_requests = list(metadata["expected_requests"])
    expected_by_id = {item["request_id"]: item for item in expected_requests}
    expected_keys = {_call_key(item["tool"], item["args"]) for item in expected_requests}
    protocol_valid = all(call.get("parse_error") is None and isinstance(call.get("arguments"), dict)
                         for call in calls)

    successful_calls: list[tuple[Mapping[str, Any], dict[str, Any], str]] = []
    for call in calls:
        payload = _successful_payload(call)
        if payload is not None:
            successful_calls.append((call, payload, _call_key(call["function"], call["arguments"])))
    relevant_successes = [item for item in successful_calls if item[2] in expected_keys]

    evidence_by_id: dict[str, bool] = {}
    evidence_payload_by_id: dict[str, Any] = {}
    for item in expected_requests:
        key = _call_key(item["tool"], item["args"])
        candidates = [payload for _, payload, call_key in relevant_successes if call_key == key]
        matching = next((payload for payload in candidates
                         if payload.get(item["evidence_field"]) == item["value"]), None)
        evidence_by_id[item["request_id"]] = matching is not None
        evidence_payload_by_id[item["request_id"]] = matching

    parsed, json_valid, schema_valid, entries = _parse_final(trace.get("final_completion", ""))
    groups: dict[str, list[dict[str, str]]] = defaultdict(list)
    for entry in entries:
        groups[entry["request_id"]].append(entry)

    correct_ids = {
        request_id for request_id, expected in expected_by_id.items()
        if len(groups.get(request_id, [])) == 1 and groups[request_id][0]["value"] == expected["value"]
    }
    missing_ids = [request_id for request_id in expected_by_id if request_id not in groups]
    wrong_ids = [request_id for request_id in expected_by_id
                 if request_id in groups and request_id not in correct_ids]
    unexpected_ids = [request_id for request_id in groups if request_id not in expected_by_id]
    duplicate_ids = [request_id for request_id, items in groups.items() if len(items) > 1]
    conflicting_ids = [request_id for request_id, items in groups.items()
                       if len({item["value"] for item in items}) > 1]
    expected_values = {item["value"]: item["request_id"] for item in expected_requests}
    swapped_ids = [request_id for request_id in wrong_ids
                   if any(entry["value"] in expected_values and expected_values[entry["value"]] != request_id
                          for entry in groups[request_id])]

    grounded_entries = []
    unsupported_entries = []
    for entry in entries:
        expected = expected_by_id.get(entry["request_id"])
        supported = bool(expected and entry["value"] == expected["value"]
                         and evidence_by_id.get(entry["request_id"]))
        (grounded_entries if supported else unsupported_entries).append(entry)

    expected_count = len(expected_requests)
    result_recall = len(correct_ids) / expected_count
    result_precision = len(correct_ids) / len(entries) if entries else 1.0
    evidence_recall = sum(evidence_by_id.values()) / expected_count
    evidence_precision = len(relevant_successes) / len(successful_calls) if successful_calls else 1.0
    call_keys = [_call_key(call["function"], call.get("arguments", {})) for call in calls]
    duplicate_call_count = sum(count - 1 for count in Counter(call_keys).values() if count > 1)
    beyond_minimum = max(0, len(calls) - int(metadata["minimum_call_count"]))
    failed_count = sum(bool(call.get("parse_error") or not _successful_payload(call)) for call in calls)
    irrelevant_count = sum(key not in expected_keys for key in call_keys)

    complete_evidence = evidence_recall == 1.0
    association_correct = len(correct_ids) == expected_count and not duplicate_ids
    collection_exact = (schema_valid and association_correct and not unexpected_ids
                        and len(entries) == expected_count)
    grounded = collection_exact and len(grounded_entries) == expected_count
    natural = trace.get("stopping_reason") == "natural_no_call" and not trace.get("forced_finalization")
    task_complete = complete_evidence and collection_exact and grounded and natural
    clean = (task_complete and failed_count == 0 and irrelevant_count == 0
             and duplicate_call_count == 0 and beyond_minimum == 0)
    recovered = task_complete and not clean and (failed_count > 0 or irrelevant_count > 0)
    call_efficiency = duplicate_call_count == 0 and beyond_minimum == 0 and irrelevant_count == 0

    values = {
        "tool_protocol_valid": protocol_valid,
        "required_evidence_recall": evidence_recall,
        "retrieved_evidence_precision": evidence_precision,
        "complete_evidence": complete_evidence,
        "call_efficiency": call_efficiency,
        "call_budget_respected": sum(bool(call.get("executed")) for call in calls) <= MAX_EXECUTED_CALLS,
        "generation_budget_respected": trace.get("tool_generations", 0) <= MAX_TOOL_GENERATIONS,
        "json_valid": json_valid,
        "schema_valid": schema_valid,
        "required_result_recall": result_recall,
        "returned_result_precision": result_precision,
        "association_correct": association_correct,
        "collection_exact": collection_exact,
        "grounded": grounded,
        "clean_completion": clean,
        "recovered_completion": recovered,
        "task_complete": task_complete,
    }
    diagnostics = {
        "parsed_final": parsed, "entries": entries, "groups": dict(groups),
        "missing_request_ids": missing_ids, "wrong_request_ids": wrong_ids,
        "swapped_request_ids": swapped_ids, "unexpected_request_ids": unexpected_ids,
        "duplicate_request_ids": duplicate_ids, "conflicting_request_ids": conflicting_ids,
        "grounded_entries": grounded_entries, "unsupported_entries": unsupported_entries,
        "evidence_by_request_id": evidence_by_id, "evidence_payload_by_request_id": evidence_payload_by_id,
        "attempted_call_count": len(calls),
        "executed_call_count": sum(bool(call.get("executed")) for call in calls),
        "successful_call_count": len(successful_calls), "relevant_successful_call_count": len(relevant_successes),
        "failed_call_count": failed_count, "irrelevant_call_count": irrelevant_count,
        "duplicate_identical_call_count": duplicate_call_count, "calls_beyond_minimum": beyond_minimum,
        "precision_empty_denominator": "1.0 when no entries or successful retrievals are returned",
    }
    return {name: float(value) for name, value in values.items()}, diagnostics


@scorer(metrics={name: [mean()] for name in COMPONENT_NAMES})
def multiple_retrieval_scorer() -> Any:
    async def score(state: TaskState, target: Target) -> Score:
        trace = extract_trace(state.messages, state.output.completion, state.metadata.get("trajectory"))
        values, diagnostics = evaluate_trace(trace, state.metadata)
        usage = state.output.usage.model_dump(mode="json") if state.output.usage else None
        return Score(value=values, answer=trace["final_completion"], metadata={
            "complete_prompt": state.input_text, "tool_contracts": tool_contracts(),
            "case_expectations": {key: state.metadata[key] for key in
                                  ("case_id", "group", "expected_requests", "minimum_calls",
                                   "minimum_call_count", "expected_results")},
            "observed_trace": trace, "source_identities": state.metadata["source_identities"],
            "fixture_version": state.metadata["fixture_version"], "model": str(state.model),
            "generation": {"temperature": 0, "response_schema": None,
                           "budgets": state.metadata["budgets"], "output_usage": usage,
                           "output_time": state.output.time, "output_error": state.output.error},
            "component_values": values, "diagnostics": diagnostics,
            "runtime_errors": state.metadata.get("trajectory", {}).get("runtime_errors", []),
        })
    return score


@task
def multiple_retrieval_financial_agent() -> Task:
    return Task(dataset=load_samples(), solver=run_multiple_retrieval(), scorer=multiple_retrieval_scorer(),
                config=GenerateConfig(temperature=0), message_limit=32, turn_limit=7,
                token_limit="output:16384")
