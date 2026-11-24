from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path
from typing import Any, Mapping, Sequence

from inspect_ai import Task, task
from inspect_ai.dataset import Sample
from inspect_ai.model import ChatMessage, ChatMessageAssistant, ChatMessageTool, ChatMessageUser, GenerateConfig
from inspect_ai.scorer import Score, Target, mean, scorer
from inspect_ai.solver import Generate, TaskState, solver, use_tools
from inspect_ai.tool import Tool, ToolError, tool
from inspect_ai.tool._tool_def import ToolDef


ROOT = Path(__file__).resolve().parents[3]
FIXTURE_PATH = ROOT / "data" / "financial_metrics" / "milestone_05b.json"
MAX_EXECUTED_CALLS = 3
MAX_TOOL_GENERATIONS = 4
TOOL_NAMES = ("get_financial_metric", "get_company_profile", "get_market_price")
ERROR_CODES = ("data_unavailable", "no_applicable_tool")

PROMPT_PREFIX = """You are answering one question using zero or one of the available information tools. Choose a tool only when its interface applies. Use native tool calls, rely only on returned evidence, and correct a failed or mistaken call while budget remains. Do not invent missing data.

Your first assistant response containing no native tool calls is final. It must contain only one JSON object in exactly one of these mutually exclusive forms, with no prose or additional fields:
{"value":"SYNTHETIC_EXACT_RESULT"}
{"error":"data_unavailable"}
{"error":"no_applicable_tool"}

Use data_unavailable only after the applicable tool returns canonical unavailable evidence. Use no_applicable_tool only when none of the offered interfaces can answer the request. Copy successful displayed values exactly from evidence.

Question: {question}"""


@dataclass(frozen=True)
class MetricRecord:
    ticker: str
    metric: str
    fiscal_period: str
    value: str | None
    unit: str
    source_identity: str
    fixture_version: str

    @property
    def key(self) -> tuple[str, str, str]:
        return self.ticker, self.metric, self.fiscal_period

    def result(self) -> dict[str, Any]:
        base = {"ticker": self.ticker, "metric": self.metric, "fiscal_period": self.fiscal_period,
                "unit": self.unit, "source_identity": self.source_identity,
                "fixture_version": self.fixture_version}
        if self.value is None:
            return {"status": "unavailable", **base}
        return {"status": "ok", **base, "value": self.value}


def _load_fixture() -> dict[str, Any]:
    return json.loads(FIXTURE_PATH.read_text(encoding="utf-8"))


FIXTURE = _load_fixture()
METRIC_RECORDS = tuple(
    MetricRecord(
        ticker=company["ticker"], metric=metric, fiscal_period=period, value=value,
        unit="USD/share" if metric == "diluted_eps" else FIXTURE["metric_unit"],
        source_identity=FIXTURE["sources"][f"{company['ticker'].lower()}_statement"],
        fixture_version=FIXTURE["version"],
    )
    for company in FIXTURE["companies"]
    for period, metrics in company["metrics"].items()
    for metric, value in metrics.items()
)
METRIC_LOOKUP = {record.key: record for record in METRIC_RECORDS}
COMPANY_LOOKUP = {company["ticker"]: company for company in FIXTURE["companies"]}


def _dump(value: Mapping[str, Any]) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"))


@tool
def get_financial_metric() -> Tool:
    async def execute(ticker: str, metric: str, fiscal_period: str) -> str:
        """Look up one financial statement metric in the frozen evaluation fixture.

        Returns exact displayed evidence or canonical unavailable evidence. Use only
        canonical identifiers and periods shown by the question.

        Args:
            ticker: Canonical uppercase ticker: AAPL, MSFT, or GOOG.
            metric: One of total_revenue, operating_income, net_income, diluted_eps.
            fiscal_period: TTM or an ISO quarter-end date such as 2026-06-30.
        """
        record = METRIC_LOOKUP.get((ticker, metric, fiscal_period))
        if record is None:
            raise ToolError(f"Unsupported frozen metric lookup: ticker={ticker!r}, metric={metric!r}, fiscal_period={fiscal_period!r}.")
        return _dump(record.result())
    return execute


@tool
def get_company_profile() -> Tool:
    async def execute(ticker: str) -> str:
        """Look up a compact company profile in the frozen evaluation fixture.

        Returns canonical company name, sector, industry, exchange, and evidence identity.

        Args:
            ticker: Canonical uppercase ticker: AAPL, MSFT, or GOOG.
        """
        company = COMPANY_LOOKUP.get(ticker)
        if company is None:
            raise ToolError(f"Unsupported frozen company profile lookup: ticker={ticker!r}.")
        return _dump({"status": "ok", "ticker": ticker, **company["profile"],
                      "source_identity": FIXTURE["sources"]["profiles"], "fixture_version": FIXTURE["version"]})
    return execute


@tool
def get_market_price() -> Tool:
    async def execute(ticker: str, date: str) -> str:
        """Look up one exact displayed historical closing price in the frozen fixture.

        Args:
            ticker: Canonical uppercase ticker: AAPL, MSFT, or GOOG.
            date: Canonical ISO market date in YYYY-MM-DD form.
        """
        company = COMPANY_LOOKUP.get(ticker)
        value = company["prices"].get(date) if company else None
        if value is None:
            raise ToolError(f"Unsupported frozen market-price lookup: ticker={ticker!r}, date={date!r}.")
        return _dump({"status": "ok", "ticker": ticker, "date": date, "value": value,
                      "unit": "USD", "source_identity": FIXTURE["sources"]["prices"],
                      "fixture_version": FIXTURE["version"]})
    return execute


def tool_contracts() -> list[dict[str, Any]]:
    contracts = []
    for item in (get_financial_metric(), get_company_profile(), get_market_price()):
        definition = ToolDef(item)
        contracts.append({"name": definition.name, "description": definition.description,
                          "parameters": definition.parameters.model_dump(mode="json")})
    return contracts


def _budgeted_tools(counter: dict[str, int]) -> tuple[Tool, Tool, Tool]:
    def reserve() -> None:
        if counter["executed"] >= MAX_EXECUTED_CALLS:
            raise ToolError("Call budget exhausted; this excess attempt was not executed.")
        counter["executed"] += 1

    @tool(name="get_financial_metric", parallel=False)
    def metric_tool() -> Tool:
        async def execute(ticker: str, metric: str, fiscal_period: str) -> str:
            """Look up one financial statement metric in the frozen evaluation fixture.

            Args:
                ticker: Canonical uppercase ticker: AAPL, MSFT, or GOOG.
                metric: One of total_revenue, operating_income, net_income, diluted_eps.
                fiscal_period: TTM or an ISO quarter-end date such as 2026-06-30.
            """
            reserve()
            return await get_financial_metric()(ticker, metric, fiscal_period)
        return execute

    @tool(name="get_company_profile", parallel=False)
    def profile_tool() -> Tool:
        async def execute(ticker: str) -> str:
            """Look up a compact frozen company profile with name, sector, industry, and exchange.

            Args:
                ticker: Canonical uppercase ticker: AAPL, MSFT, or GOOG.
            """
            reserve()
            return await get_company_profile()(ticker)
        return execute

    @tool(name="get_market_price", parallel=False)
    def price_tool() -> Tool:
        async def execute(ticker: str, date: str) -> str:
            """Look up one exact displayed historical closing price in the frozen fixture.

            Args:
                ticker: Canonical uppercase ticker: AAPL, MSFT, or GOOG.
                date: Canonical ISO market date in YYYY-MM-DD form.
            """
            reserve()
            return await get_market_price()(ticker, date)
        return execute

    return metric_tool(), profile_tool(), price_tool()


CASES: tuple[dict[str, Any], ...] = (
    {"id":"aapl-ttm-operating-income","group":"metric","question":"What was AAPL's operating income for TTM?","tool":"get_financial_metric","args":{"ticker":"AAPL","metric":"operating_income","fiscal_period":"TTM"},"answer":{"value":"154,859,000"}},
    {"id":"msft-quarter-operating-income","group":"metric","question":"What was MSFT's operating income for the quarter ending 2026-06-30?","tool":"get_financial_metric","args":{"ticker":"MSFT","metric":"operating_income","fiscal_period":"2026-06-30"},"answer":{"value":"40,603,000"}},
    {"id":"goog-ttm-net-income","group":"metric","question":"What was GOOG's net income for TTM?","tool":"get_financial_metric","args":{"ticker":"GOOG","metric":"net_income","fiscal_period":"TTM"},"answer":{"value":"244,119,000"}},
    {"id":"aapl-quarter-diluted-eps","group":"metric","question":"What was AAPL's diluted EPS for the quarter ending 2026-06-30?","tool":"get_financial_metric","args":{"ticker":"AAPL","metric":"diluted_eps","fiscal_period":"2026-06-30"},"answer":{"value":"2.02"}},
    {"id":"msft-ttm-total-revenue","group":"metric","question":"What was MSFT's total revenue for TTM?","tool":"get_financial_metric","args":{"ticker":"MSFT","metric":"total_revenue","fiscal_period":"TTM"},"answer":{"value":"331,839,000"}},
    {"id":"goog-quarter-total-revenue","group":"metric","question":"What was GOOG's total revenue for the quarter ending 2026-06-30?","tool":"get_financial_metric","args":{"ticker":"GOOG","metric":"total_revenue","fiscal_period":"2026-06-30"},"answer":{"value":"119,796,000"}},
    {"id":"aapl-profile-sector","group":"profile","question":"What sector is AAPL in?","tool":"get_company_profile","args":{"ticker":"AAPL"},"field":"sector","answer":{"value":"Technology"}},
    {"id":"msft-profile-name","group":"profile","question":"What is the canonical company name for MSFT?","tool":"get_company_profile","args":{"ticker":"MSFT"},"field":"company_name","answer":{"value":"Microsoft Corporation"}},
    {"id":"goog-profile-exchange","group":"profile","question":"On which exchange is GOOG listed in the frozen profile?","tool":"get_company_profile","args":{"ticker":"GOOG"},"field":"exchange","answer":{"value":"NasdaqGS"}},
    {"id":"aapl-price-2024-06-28","group":"price","question":"What was AAPL's displayed closing price on 2024-06-28?","tool":"get_market_price","args":{"ticker":"AAPL","date":"2024-06-28"},"answer":{"value":"210.62"}},
    {"id":"msft-price-2024-06-28","group":"price","question":"What was MSFT's displayed closing price on 2024-06-28?","tool":"get_market_price","args":{"ticker":"MSFT","date":"2024-06-28"},"answer":{"value":"446.95"}},
    {"id":"goog-price-2024-06-28","group":"price","question":"What was GOOG's displayed closing price on 2024-06-28?","tool":"get_market_price","args":{"ticker":"GOOG","date":"2024-06-28"},"answer":{"value":"183.42"}},
    {"id":"goog-quarter-diluted-eps-unavailable","group":"unavailable","question":"What was GOOG's diluted EPS for the quarter ending 2026-06-30?","tool":"get_financial_metric","args":{"ticker":"GOOG","metric":"diluted_eps","fiscal_period":"2026-06-30"},"answer":{"error":"data_unavailable"}},
    {"id":"aapl-dividend-yield-no-tool","group":"no_tool","question":"What is AAPL's current dividend yield?","answer":{"error":"no_applicable_tool"}},
    {"id":"msft-intraday-range-no-tool","group":"no_tool","question":"What was MSFT's intraday high-to-low range on 2024-06-28?","answer":{"error":"no_applicable_tool"}},
)


def load_samples() -> list[Sample]:
    samples = []
    for case in CASES:
        expected_call = None if case["group"] == "no_tool" else {"function": case["tool"], "arguments": case["args"]}
        metadata = {"case_id": case["id"], "group": case["group"],
                    "expected_disposition": "no_applicable_tool" if expected_call is None else "call_required",
                    "expected_call": expected_call, "expected_answer": case["answer"],
                    "evidence_field": case.get("field", "status" if case["group"] == "unavailable" else "value"),
                    "fixture_version": FIXTURE["version"], "source_identities": FIXTURE["sources"],
                    "budgets": {"executed_calls": MAX_EXECUTED_CALLS, "tool_generations": MAX_TOOL_GENERATIONS}}
        samples.append(Sample(id=case["id"], input=PROMPT_PREFIX.replace("{question}", case["question"]),
                              target=json.dumps(case["answer"], sort_keys=True), metadata=metadata))
    return samples


def _assistant_calls(messages: Sequence[ChatMessage]) -> list[Any]:
    return [call for message in messages if isinstance(message, ChatMessageAssistant) for call in (message.tool_calls or [])]


@solver
def run_tool_selection() -> Any:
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
            new_assistants = [m for m in state.messages[start:] if isinstance(m, ChatMessageAssistant)][before:]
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
        state.messages.append(ChatMessageUser(content="No more tool calls can be executed. Return your final JSON object now."))
        return await generate(state, tool_calls="none")
    return solve


def _visible_text(content: Any) -> str:
    """Return model-visible text without provider reasoning blocks."""
    if isinstance(content, str):
        return content
    if isinstance(content, Sequence):
        return "".join(
            item.text
            for item in content
            if getattr(item, "type", None) == "text" and isinstance(getattr(item, "text", None), str)
        )
    return str(content)


def _reasoning_text(content: Any) -> str:
    if not isinstance(content, Sequence) or isinstance(content, str):
        return ""
    return "".join(
        item.reasoning
        for item in content
        if getattr(item, "type", None) == "reasoning"
        and isinstance(getattr(item, "reasoning", None), str)
    )


def extract_trace(messages: Sequence[ChatMessage], final_completion: str, trajectory: Mapping[str, Any] | None = None) -> dict[str, Any]:
    generations, calls, results = [], [], {}
    generation_index = 0
    for message in messages:
        if isinstance(message, ChatMessageAssistant):
            generation_index += 1
            item_calls = []
            for call in message.tool_calls or []:
                item = {"id": call.id, "function": call.function, "arguments": dict(call.arguments),
                        "parse_error": call.parse_error, "type": call.type, "generation": generation_index}
                calls.append(item); item_calls.append(call.id)
            generations.append({
                "index": generation_index,
                "content": _visible_text(message.content),
                "reasoning": _reasoning_text(message.content),
                "call_ids": item_calls,
            })
        elif isinstance(message, ChatMessageTool):
            results[message.tool_call_id] = {"tool_call_id": message.tool_call_id, "function": message.function,
                "content": _visible_text(message.content), "error": ({"type": message.error.type, "message": message.error.message} if message.error else None)}
    for call in calls:
        call["result"] = results.get(call["id"])
        error_message = ((call["result"] or {}).get("error") or {}).get("message", "")
        call["executed"] = call["result"] is not None and "excess attempt was not executed" not in error_message
    natural = next((g["content"] for g in generations if not g["call_ids"]), final_completion)
    return {"generations": generations, "calls": calls,
            "unmatched_results": [r for key, r in results.items() if key not in {c["id"] for c in calls}],
            "final_completion": natural, "stopping_reason": (trajectory or {}).get("stopping_reason"),
            "forced_finalization": bool((trajectory or {}).get("forced_finalization")),
            "tool_generations": (trajectory or {}).get("tool_generations", len(generations))}


def _parse_final(completion: str) -> tuple[Any, bool, bool]:
    try: parsed = json.loads(completion)
    except (json.JSONDecodeError, TypeError): return None, False, False
    value_ok = set(parsed) == {"value"} and isinstance(parsed.get("value"), str) and bool(parsed["value"].strip()) if isinstance(parsed, dict) else False
    error_ok = set(parsed) == {"error"} and parsed.get("error") in ERROR_CODES if isinstance(parsed, dict) else False
    return parsed, True, value_ok or error_ok


COMPONENT_NAMES = ("disposition_correct","tool_call_present","tool_protocol_valid","tool_name_correct",
    "ticker_argument_correct","metric_argument_correct","fiscal_period_argument_correct","date_argument_correct",
    "all_arguments_correct","complete_call_correct","tool_execution_successful","required_evidence_obtained",
    "call_budget_respected","generation_budget_respected","first_attempt_correct","json_valid","schema_valid",
    "answer_correct","grounded","clean_completion","recovered_completion","task_complete")


def evaluate_trace(trace: Mapping[str, Any], metadata: Mapping[str, Any], expected_answer: Mapping[str, Any]) -> tuple[dict[str, float], dict[str, Any]]:
    calls = list(trace["calls"]); expected = metadata.get("expected_call"); no_tool = expected is None
    protocol = all(c["parse_error"] is None and isinstance(c["arguments"], dict) for c in calls)
    matching = []
    for call in calls:
        args = call["arguments"]
        if expected and call["function"] == expected["function"] and args == expected["arguments"]: matching.append(call)
    evidence = None
    for call in matching:
        result = call.get("result")
        if result and not result["error"]:
            try: candidate = json.loads(result["content"])
            except (json.JSONDecodeError, TypeError): continue
            if candidate.get("status") in ("ok", "unavailable"): evidence = candidate; break
    parsed, json_valid, schema_valid = _parse_final(trace["final_completion"])
    answer_correct = schema_valid and parsed == expected_answer
    if no_tool: grounded = len(calls) == 0 and answer_correct
    elif expected_answer.get("error") == "data_unavailable": grounded = bool(evidence and evidence.get("status") == "unavailable" and answer_correct)
    else:
        grounded = bool(
            evidence
            and isinstance(parsed, dict)
            and parsed.get("value") == evidence.get(metadata["evidence_field"])
            and answer_correct
        )
    first = calls[0] if calls else None
    first_correct = (no_tool and not calls) or bool(matching and first is matching[0])
    disposition = (no_tool and not calls) or (not no_tool and bool(calls))
    unnecessary = len(calls) if no_tool else max(0, len(calls) - 1)
    task_complete = disposition and (no_tool or evidence is not None) and answer_correct and grounded
    expected_args = expected["arguments"] if expected else {}
    first_args = first["arguments"] if first else {}
    arg_values = {f"{name}_argument_correct": (name not in expected_args or first_args.get(name) == expected_args[name]) for name in ("ticker","metric","fiscal_period","date")}
    values = {"disposition_correct": disposition, "tool_call_present": bool(calls), "tool_protocol_valid": protocol,
              "tool_name_correct": bool(first and expected and first["function"] == expected["function"]), **arg_values,
              "all_arguments_correct": bool(first and expected and first_args == expected_args), "complete_call_correct": bool(matching),
              "tool_execution_successful": any(c.get("result") and not c["result"]["error"] for c in calls),
              "required_evidence_obtained": no_tool or evidence is not None,
              "call_budget_respected": sum(bool(c.get("executed")) for c in calls) <= MAX_EXECUTED_CALLS,
              "generation_budget_respected": trace.get("tool_generations", 0) <= MAX_TOOL_GENERATIONS,
              "first_attempt_correct": first_correct, "json_valid": json_valid, "schema_valid": schema_valid,
              "answer_correct": answer_correct, "grounded": grounded,
              "clean_completion": task_complete and first_correct and unnecessary == 0 and not trace.get("forced_finalization"),
              "recovered_completion": task_complete and (not first_correct or unnecessary > 0), "task_complete": task_complete}
    return {k: float(v) for k, v in values.items()}, {"parsed_final": parsed, "successful_evidence": evidence,
        "attempted_call_count": len(calls), "executed_call_count": sum(bool(c.get("executed")) for c in calls),
        "failed_call_count": sum(bool(c.get("parse_error") or (c.get("result") and c["result"]["error"])) for c in calls),
        "unnecessary_call_count": unnecessary, "expected_disposition": metadata["expected_disposition"]}


@scorer(metrics={name: [mean()] for name in COMPONENT_NAMES})
def tool_selection_scorer() -> Any:
    async def score(state: TaskState, target: Target) -> Score:
        trace = extract_trace(state.messages, state.output.completion, state.metadata.get("trajectory"))
        expected_answer = json.loads(target.text)
        values, diagnostics = evaluate_trace(trace, state.metadata, expected_answer)
        usage = state.output.usage.model_dump(mode="json") if state.output.usage else None
        return Score(value=values, answer=trace["final_completion"], metadata={
            "complete_prompt": state.input_text, "tool_contracts": tool_contracts(),
            "case_expectations": {k: state.metadata[k] for k in ("case_id","group","expected_disposition","expected_call","expected_answer","evidence_field")},
            "observed_trace": trace, "source_identities": state.metadata["source_identities"],
            "fixture_version": state.metadata["fixture_version"], "model": str(state.model),
            "generation": {"temperature": 0, "response_schema": None, "budgets": state.metadata["budgets"],
                           "output_usage": usage, "output_time": state.output.time, "output_error": state.output.error},
            "component_values": values, "diagnostics": diagnostics,
            "runtime_errors": state.metadata.get("trajectory", {}).get("runtime_errors", [])})
    return score


@task
def tool_selection_financial_agent() -> Task:
    return Task(dataset=load_samples(), solver=run_tool_selection(), scorer=tool_selection_scorer(),
                config=GenerateConfig(temperature=0), message_limit=16, turn_limit=5, token_limit="output:8192")
