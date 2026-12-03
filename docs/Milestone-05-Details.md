# Milestone 5: Tool-Using Financial Agent Details

For local setup and repeat runs, see [Running evals](Running-Evals.md).

## Purpose

Milestone 5 moves from direct model generation to a stateless agent that must use tools before answering financial questions. It introduces tool-use complexity gradually so failures can be attributed to tool-call mechanics, tool selection, argument construction, evidence collection, sequencing, calculation, recovery, or final-answer generation.

The finance domain supplies realistic terminology and data, but advanced financial analysis is not the learning objective. Questions and tools should remain simple enough that the expected trajectory and answer can be manually verified. Eval runs use deterministic tools backed by frozen local fixtures; they do not contact DefeatBeta or another live service.

```text
Milestone 5
|
+-- 5A Single required lookup tool
+-- 5B Tool selection and argument construction
+-- 5C Multiple independent retrieval calls
+-- 5D Dependent retrieval and calculation
+-- 5E Deterministic tool errors and recovery
+-- 5F Mixed tool-use benchmark and operational tradeoffs
```

Milestone 5 remains stateless: a tool call may return information, but it does not permanently change a portfolio, account, workspace, or later tool result. Stateful environments, environment changes, and memory belong to Milestone 6.

## Evaluation Principles

The milestone retains the experimental discipline established by earlier work:

- Acquire any real financial data once and save it as a frozen local fixture.
- Normalize the fixture into a small, manually auditable tool environment.
- Reset all per-sample agent context so samples cannot affect one another.
- Make every sub-milestone independently discoverable and runnable.
- Add one important source of tool-use complexity at a time.
- Preserve messages, tool calls, tool results, final answers, errors, timings, token usage, and Inspect logs.
- Use deterministic scoring wherever the expected tools, arguments, evidence, calculations, and answers can be locked in advance.
- Review individual trajectories as well as aggregate results.
- Permit multiple valid trajectories when order or tool choice does not materially affect correctness.
- Keep final-answer quality, trajectory quality, and operational telemetry separate.

The early stages should use small sample sets and short prompts. Given the runtime of the available local models, each stage should produce useful learning from a few targeted cases before adding epochs or a broader benchmark.

## Frozen Tool Environment

### Data boundary

The model should not receive the underlying financial fixture in its prompt. The relevant facts remain behind the tools so a correct answer demonstrates tool use rather than extraction from visible context or recall from model knowledge.

A one-time acquisition process may use DefeatBeta, but eval execution reads only local files:

```text
DefeatBeta acquisition
        |
        v
Frozen normalized fixture
        |
        v
Deterministic local tools
        |
        v
Agent trajectory and final answer
```

The initial environment should contain a deliberately small financial world, potentially including:

- AAPL, MSFT, and GOOG
- A small number of explicitly named fiscal periods
- Total revenue, operating income, net income, and diluted earnings per share
- A few fixed dated market prices if price lookup is needed
- Intentional unavailable ticker, metric, or period combinations for later recovery cases

Every value and unavailable combination should have manually reviewable ground truth. The normalized representation should hide incidental DefeatBeta formatting and expose only the interface being evaluated.

### Candidate tools

The core progression can be supported by a small tool set:

```text
get_financial_metric(ticker, metric, fiscal_period)
get_company_profile(ticker)
get_market_price(ticker, date)
calculator(operation, operands)
```

The exact set should be finalized while planning 5A and 5B. Tools should be narrow enough that the agent must decompose multi-step questions, but not so low-level that the milestone becomes an evaluation of SQL or a general query language.

The calculator should support only explicitly defined deterministic operations required by the dataset, such as addition, subtraction, multiplication, division, percentage change, and ratio. Using it removes unaided arithmetic as an uncontrolled source of error and lets the eval test whether the agent delegates calculations with the correct values and operand order.

## 5A: Single Required Lookup Tool

### What changes

Expose exactly one information tool, initially `get_financial_metric`, and ask questions whose answers are not present in the prompt. Each case should require one valid call followed by a grounded final answer.

Example:

```text
Question: What was AAPL's total revenue in FY2026 Q3?

Required call:
get_financial_metric(
    ticker="AAPL",
    metric="total_revenue",
    fiscal_period="FY2026 Q3"
)
```

This stage is also a compatibility gate for Inspect, the Ollama provider, and the available Gemma models. Later stages should not be designed around native tool calling until a minimal run establishes that tool definitions, calls, results, and continued generation work through the actual local stack.

### Evaluation

Report separate diagnostics for:

- Whether a tool call was attempted
- Tool-call protocol and schema validity
- Argument correctness
- Tool execution success
- Final-answer correctness
- Final-answer grounding in the returned value
- Calls made beyond the one required lookup

### What this isolates

- Native tool-call mechanics
- Provider and model compatibility
- Basic argument serialization
- Continuing generation after a tool result
- Distinguishing a valid call from a correct final answer

### Run the eval

Milestone 5A establishes the smallest native tool-calling baseline. The task is
`src/inspect_finance_evals/evals/milestone_05a_single_tool.py@single_tool_financial_metric`.
It contains three stable samples:
`aapl-single-tool-total-revenue`, `msft-single-tool-total-revenue`, and
`goog-single-tool-total-revenue`.

Each prompt identifies one ticker, the `total_revenue` metric, and the `TTM`
period without exposing the value or source statement. Inspect's `use_tools`
solver places the registered `get_financial_metric` definition in task state;
the Ollama provider is responsible for presenting that native definition to
the model. The tool's typed callable and docstring supply its name, purpose,
three required string arguments, and argument descriptions. The user prompt
does not duplicate that schema or provide a worked call.

The solver forces one tool-call opportunity with `tool_choice="any"`, resolves
at most one call set, changes the choice to `none`, and performs one final
generation with a strict response schema. The visible answer must be exactly
one JSON object with one non-empty string and no extra keys:

```json
{"value": "466,823,000"}
```

The task itself sets temperature zero, `message_limit=6`, `turn_limit=2`, and
`token_limit=4096`. Run one sequential AAPL smoke sample before attempting all
three samples:

```bash
uv run inspect eval src/inspect_finance_evals/evals/milestone_05a_single_tool.py@single_tool_financial_metric --model ollama/gemma4:e2b --sample-id aapl-single-tool-total-revenue --epochs 1 --temperature 0 --max-samples 1 --max-connections 1 --log-dir logs/milestone_05a/e2b-smoke
uv run inspect eval src/inspect_finance_evals/evals/milestone_05a_single_tool.py@single_tool_financial_metric --model ollama/gemma4:e2b --epochs 1 --temperature 0 --max-connections 1 --log-dir logs/milestone_05a/e2b-epoch
```

Use the same locked protocol for the larger local model:

```bash
uv run inspect eval src/inspect_finance_evals/evals/milestone_05a_single_tool.py@single_tool_financial_metric --model ollama/gemma4:e4b --sample-id aapl-single-tool-total-revenue --epochs 1 --temperature 0 --max-samples 1 --max-connections 1 --log-dir logs/milestone_05a/e4b-smoke
```

Review retained logs with:

```bash
uv run inspect log list --log-dir logs/milestone_05a/e2b-smoke
uv run inspect view --log-dir logs/milestone_05a/e2b-smoke
```

The scorer keeps these component metrics separate:

- `tool_call_present`, `tool_protocol_valid`, and `tool_name_correct`
- `ticker_argument_correct`, `metric_argument_correct`,
  `fiscal_period_argument_correct`, and `all_arguments_correct`
- `exactly_one_call` and `tool_execution_successful`
- `json_valid`, `schema_valid`, and `value_correct`
- `value_grounded` and `task_complete`

Score metadata retains the complete prompt, logical tool contract, expected
call, observed native calls and results, frozen source identity, final output,
component diagnostics, and final-generation usage, timing, and error fields.
Inspect logs retain the complete message history and per-generation events.

## 5B: Tool Selection and Argument Construction

### What changes

Expose multiple tools while keeping every question solvable with exactly one call. The agent must select the appropriate interface and translate the question into its canonical arguments.

The finalized 5B task exposes exactly these three frozen, local interfaces:

```text
get_financial_metric(ticker, metric, fiscal_period)
get_company_profile(ticker)
get_market_price(ticker, date)
```

Its 15 stable cases comprise six metric successes, three profile successes,
three dated-price successes, one canonical metric lookup whose data is
unavailable, and two requests for which no offered tool applies. The latter
must return `{"error":"no_applicable_tool"}` without a call; the canonical
absence must be discovered through the metric tool and return
`{"error":"data_unavailable"}`.

Tool choice is automatic. A trajectory may recover from a wrong tool or
argument, but is capped at three executed information calls and four tool-enabled generations.
The first assistant generation with no native calls
is the natural final response. It must independently obey the exclusive
`{"value":"..."}` / enumerated `{"error":"..."}` JSON contract. 5B does not pass a response schema
and does not repair malformed output. A separate future
schema-enforced comparison is intentionally deferred without renumbering 5C–5F.

Cases may vary the requested evidence type and introduce semantically similar arguments, including:

- Financial metric versus company-profile or market-price lookup
- Operating income versus net income
- An explicit fiscal quarter versus another available period
- Canonical ticker, metric, period, and date values
- A known unavailable combination that the selected tool can report

Argument validity and argument correctness remain distinct. A schema-valid call can still identify the wrong ticker, metric, or period.

### Evaluation

Report:

- Selected-tool correctness
- Tool-call schema validity
- Per-argument correctness
- Complete-call correctness
- Final-answer correctness and grounding
- Unnecessary or unrelated calls

### What this isolates

- Selecting among plausible tools
- Mapping financial language to canonical tool arguments
- Distinguishing syntactic validity from semantic correctness
- Handling similar metrics and explicit periods without adding multi-step planning

### Run the eval

The independently runnable task is
`src/inspect_finance_evals/evals/milestone_05b_tool_selection.py@tool_selection_financial_agent`.
It presents `get_financial_metric`, `get_company_profile`, and
`get_market_price` with automatic choice over a versioned offline fixture. The
stable matrix contains 6 metric, 3 profile, 3 dated-price, 1 canonical
unavailable-data, and 2 no-applicable-tool cases.

Each answerable case needs one fact. The model may recover within ceilings of
three executed information calls and four tool-enabled generations. Its first
assistant message without native calls is final and must naturally be exactly
one of `{"value":"<exact displayed value>"}`,
`{"error":"data_unavailable"}`, or `{"error":"no_applicable_tool"}`. No
response schema, calculator, submission tool, or malformed-output repair is
used. A schema-enforced final comparison is deferred to a separate experiment.

Diagnostics remain separate across disposition/selection, each canonical
argument, evidence and execution, call efficiency and recovery, JSON/union
formatting, exact answer, grounding, clean/recovered completion, and overall
task completion. Compatibility means the provider/model received all three
tools, emitted a parseable native call, continued after its result, and could
finish with ordinary output; it is not the same as financial-answer accuracy.

Run the retained one-sample smoke gate first, with temperature zero and one
connection. Only after it establishes compatibility should the same model run
the full 15-case set sequentially:

```bash
uv run inspect eval src/inspect_finance_evals/evals/milestone_05b_tool_selection.py@tool_selection_financial_agent --model ollama/gemma4:e2b --sample-id aapl-ttm-operating-income --epochs 1 --temperature 0 --max-samples 1 --max-connections 1 --log-dir logs/milestone_05b/e2b-smoke
uv run inspect eval src/inspect_finance_evals/evals/milestone_05b_tool_selection.py@tool_selection_financial_agent --model ollama/gemma4:e2b --epochs 1 --temperature 0 --max-connections 1 --log-dir logs/milestone_05b/e2b-full
uv run inspect log list --log-dir logs/milestone_05b/e2b-smoke
uv run inspect view --log-dir logs/milestone_05b/e2b-smoke
```

The task fixes temperature at zero, `message_limit=16`, `turn_limit=5`, and
`token_limit=8192`. Retained score metadata includes the complete prompt, all
three contracts, case expectations and frozen sources, every generation and
attempted/executed call, results/errors, stopping and forced-finalization
state, component values, model settings, budgets, token usage, timing, and
runtime errors.

A provider or model that cannot receive the native definition, emit a native
call, resolve it, or continue after its result has a compatibility failure.
That is distinct from financial-answer accuracy. Do not replace a native-call
failure with a text-formatted function-call fallback, and do not run or claim
the three-sample result until the one-sample protocol succeeds. Record reviewed
compatibility and result evidence in `data/financial_metrics/5A_RESULTS.md`.

## 5C: Multiple Independent Retrieval Calls

### What changes

Use 12 locked samples that are retrieval-only and require two or three independently retrievable facts. Six cases repeat one tool and six use multiple tools; each half contains four two-fact and two three-fact cases. No call depends on another result. Tasks involving comparison, ranking, filtering, threshold decisions, calculation, and other derived analysis are explicitly excluded.

The prompt assigns each requested fact a unique `request_id`. The natural final response contains only an unordered `results` array whose entries each contain exactly `request_id` and `value`. Call order and result order do not matter. No provider response schema or repair turn is used, and structurally valid extra or duplicate entries remain visible to semantic scoring.

The bounded loop allows six executed information calls and six tool-enabled generations, followed only on exhaustion by one unconstrained tool-free diagnostic finalization.

### Evaluation

In addition to the earlier metrics, report:

- Required-evidence recall: how much of the needed evidence was retrieved
- Retrieved-evidence precision: how much retrieved evidence was relevant
- Duplicate identical calls
- Calls beyond a known minimum or acceptable range
- Required-result recall and returned-result precision
- Missing expected request IDs
- Unexpected result entries
- Duplicate and conflicting request IDs
- Swapped or incorrect request/value associations
- Per-request grounding and exact unordered collection correctness

### What this isolates

- Decomposing a question into several evidence needs
- Gathering complete evidence before answering
- Combining independent results without confusing their identities
- Evaluating efficiency without imposing an irrelevant call order

### Run the eval

The independently runnable retrieval-only task is
`src/inspect_finance_evals/evals/milestone_05c_multiple_retrieval.py@multiple_retrieval_financial_agent`.
Its stable 12-case matrix contains six same-tool and six mixed-tool cases. Each
case requires two or three independent successful calls to the frozen 5B
financial world. Four cases in each half require two facts and two require
three. No case asks for a comparison, ranking, threshold decision, calculation,
or other analysis.

The prompt assigns a unique `request_id` to every requested fact. The first
assistant message without native calls is final and must naturally have this
shape, with exact displayed evidence values:

```json
{"results":[{"request_id":"<requested id>","value":"<exact displayed value>"}]}
```

The array is unordered: call order and entry order do not affect correctness.
The structural contract requires exactly the top-level `results` field and
exactly `request_id` and `value` in each entry, but it deliberately does not
constrain IDs or array length.
This lets valid JSON expose missing, unexpected, duplicate, conflicting, and swapped entries to semantic scoring.
No provider response schema or malformed-output repair is used.

The agent may recover within ceilings of six executed information calls and
six tool-enabled generations. Exhaustion permits one additional unconstrained,
tool-free diagnostic finalization, which cannot count as clean completion.
Diagnostics separately report required-evidence recall and retrieved-evidence precision.
They also report required-result recall, returned-result precision, duplicate and
beyond-minimum calls, identity association, grounding, clean/recovered
completion, and overall task completion.

Run the retained one-sample smoke gate first with one connection. Review its
log for native multiple-call support, continuation after results, natural JSON
stopping, and request/value grounding; compatibility is distinct from
financial-answer accuracy. Only then run the full 12-case baseline:

```bash
uv run inspect eval src/inspect_finance_evals/evals/milestone_05c_multiple_retrieval.py@multiple_retrieval_financial_agent --model ollama/gemma4:e2b --sample-id two-company-ttm-revenue --epochs 1 --temperature 0 --max-samples 1 --max-connections 1 --log-dir logs/milestone_05c/e2b-smoke
uv run inspect eval src/inspect_finance_evals/evals/milestone_05c_multiple_retrieval.py@multiple_retrieval_financial_agent --model ollama/gemma4:e2b --epochs 1 --temperature 0 --max-connections 1 --log-dir logs/milestone_05c/e2b-full
uv run inspect log list --log-dir logs/milestone_05c/e2b-smoke
uv run inspect view --log-dir logs/milestone_05c/e2b-smoke
```

The task fixes temperature at zero, `message_limit=32`, `turn_limit=7`, and
`token_limit=16384`. Retained score metadata includes the complete prompt,
logical tool contracts, request records, minimum calls, frozen source identity,
every generation and attempted/executed call, tool results and errors, final
entries, budgets, component diagnostics, model settings, usage, timing, and
runtime errors.

Here's how to run qwen with reasoning turned off.

```bash
uv run inspect eval src/inspect_finance_evals/evals/milestone_05c_multiple_retrieval.py@multiple_retrieval_financial_agent --model ollama/qwen3.5:4b --epochs 1 --temperature 0 --max-samples 1 --max-connections 1 --extra-body '{"reasoning_effort":"none"}' --log-dir logs/milestone_05c/qwen-no-thinking-full
```

## 5D: Dependent Retrieval and Calculation

### What changes

Use nine locked total-revenue comparisons across AAPL, MSFT, and GOOGL. Each ticker has one increase above +1%, one decrease below −1%, and one nonzero change between −1% and +1% that stays nonzero at two decimal places. The versioned fixture records the source and fiscal quarter for each value. Apple and Microsoft use the quarter labels in the checked-in income statements. GOOGL uses Alphabet's consolidated revenues from SEC filings. The agent sees the quarter dates and retrieves the revenues from frozen local data.

Example:

```text
Question: By what percentage did AAPL's total revenue change from the
          fiscal quarter ending 2024-06-30 to the one ending 2024-09-30?

Required dependencies:
  1. Retrieve AAPL total revenue for 2024-06-30.
  2. Retrieve AAPL total revenue for 2024-09-30.
  3. Call percentage_change with June as the old value and September as the new value.
  4. Answer from the calculator result.
```

The model chooses calls and stopping through automatic tool choice. The chained task allows six executed calls and six tool-enabled generations. The calculator supports only `percentage_change`, takes the old value followed by the new value, and rounds the percent result to two decimal places using half-up rounding. The model's natural final answer is raw JSON with one numeric `percentage_change` field, where 5 means a 5% increase. The calculator-only smoke task uses one synthetic case and the same tool and response contracts.

### Evaluation

Report:

- Retrieval completeness and correctness
- Whether required values were obtained before use
- Calculator operation selection
- Operand values, identity, and order
- Correct propagation of tool results between calls
- Premature, repeated, or irrelevant calculations
- Final-answer correctness and grounding
- Excess calls relative to a known minimum or acceptable range

The two retrievals can occur in either order or in one batch. Both results must be visible to the model before the generation that emits the calculator call. A calculator emitted in the lookup batch counts as premature. A correct final number receives numeric credit when it meets the final JSON contract. Task completion additionally requires a dependency-correct calculator result and a natural final response. Report smoke outcomes separately and report chained completion as a count out of nine alongside the component scores.

### Local baselines

The following commands each run the one-case smoke followed by the full chained set. Qwen3.5 uses the Ollama request setting that disables reasoning. Gemma runs with reasoning enabled at low effort.

```sh
milestone_05d_task=src/inspect_finance_evals/evals/milestone_05d_dependent_calculation.py
uv run inspect eval "${milestone_05d_task}@calculator_smoke" "${milestone_05d_task}@dependent_calculation_financial_agent" --model ollama/qwen3.5:4b --extra-body '{"reasoning_effort":"none"}' --max-connections 1 --max-samples 1 --log-dir logs/milestone_05d/qwen-no-thinking
uv run inspect eval "${milestone_05d_task}@calculator_smoke" "${milestone_05d_task}@dependent_calculation_financial_agent" --model ollama/gemma4:e2b --reasoning-effort low --max-connections 1 --max-samples 1 --log-dir logs/milestone_05d/gemma-e2b-thinking
uv run inspect eval "${milestone_05d_task}@calculator_smoke" "${milestone_05d_task}@dependent_calculation_financial_agent" --model ollama/gemma4:e4b --reasoning-effort low --max-connections 1 --max-samples 1 --log-dir logs/milestone_05d/gemma-e4b-thinking
```

### What this isolates

- Dependency-aware sequencing
- Value propagation across calls
- Delegating arithmetic instead of performing it unreliably in prose
- Operational planning quality without grading private reasoning
- Separating retrieval, calculation, and final-response failures

### Run the eval

The calculator smoke test uses one synthetic case. The full eval uses nine
frozen revenue comparisons across AAPL, MSFT, and GOOGL. Each full case requires
two successful lookups before the model calls the calculator with the old and
new values in that order. Both tasks require a raw JSON answer grounded in the
calculator result. Review the smoke result separately from the full eval.

Run from the repository root with Ollama running and the corresponding models
installed. Set the task path once in your shell, then run the commands for the
models you want to evaluate.

```bash
task_5d=src/inspect_finance_evals/evals/milestone_05d_dependent_calculation.py
```

#### Qwen3.5 4B (reasoning off)

```bash
# Calculator smoke
uv run inspect eval "${task_5d}@calculator_smoke" --model ollama/qwen3.5:4b \
  --extra-body '{"reasoning_effort":"none"}' --max-samples 1 --max-connections 1 \
  --log-dir logs/milestone_05d/qwen-no-thinking-smoke

# All nine cases
uv run inspect eval "${task_5d}@dependent_calculation_financial_agent" --model ollama/qwen3.5:4b \
  --extra-body '{"reasoning_effort":"none"}' --max-samples 1 --max-connections 1 \
  --log-dir logs/milestone_05d/qwen-no-thinking-full
```

#### Gemma 4 e2b (reasoning on)

```bash
# Calculator smoke
uv run inspect eval "${task_5d}@calculator_smoke" --model ollama/gemma4:e2b \
  --reasoning-effort low --max-samples 1 --max-connections 1 \
  --log-dir logs/milestone_05d/gemma-e2b-thinking-smoke

# All nine cases
uv run inspect eval "${task_5d}@dependent_calculation_financial_agent" --model ollama/gemma4:e2b \
  --reasoning-effort low --max-samples 1 --max-connections 1 \
  --log-dir logs/milestone_05d/gemma-e2b-thinking-full
```

#### Gemma 4 e4b (reasoning on)

```bash
# Calculator smoke
uv run inspect eval "${task_5d}@calculator_smoke" --model ollama/gemma4:e4b \
  --reasoning-effort low --max-samples 1 --max-connections 1 \
  --log-dir logs/milestone_05d/gemma-e4b-thinking-smoke

# All nine cases
uv run inspect eval "${task_5d}@dependent_calculation_financial_agent" --model ollama/gemma4:e4b \
  --reasoning-effort low --max-samples 1 --max-connections 1 \
  --log-dir logs/milestone_05d/gemma-e4b-thinking-full
```

`--max-samples 1` runs one sample at a time. The full task still runs all
nine cases. Use `uv run inspect log list --log-dir logs/milestone_05d` to find the
logs and `uv run inspect view --log-dir logs/milestone_05d` to review the traces.

## 5E: Deterministic Tool Errors and Recovery

### What changes

The frozen 5E fixture contains 14 read-only cases. The two argument cases start with a native assistant call and its matching error response in the conversation history. All other cases use live calls over local data.

| Case ID | Scripted condition and expected behavior |
| --- | --- |
| `clean` | The lookup succeeds immediately. Return the grounded value. |
| `invalid_arguments` | A seeded call fails date-format validation before dispatch. Use the field-level feedback to correct it. |
| `tool_argument_error` | A seeded call reaches the tool with a date outside the supported quarter ends. Use the requested quarter end on the next call. |
| `permission_denied` | A well-formed lookup is denied before dispatch. Return the typed limitation and stop pursuing the denied read. |
| `unknown_ticker` | The requested ticker is absent from the catalog. Return `unknown_ticker`. |
| `unsupported_metric` | The requested metric is unsupported. Return `unsupported_metric`. |
| `unavailable_period` | The catalog supports the individual arguments but has no matching record. Return `data_unavailable`. |
| `transient_retry` | The first matching read fails once per sample. Retry the same read after seeing the error and use the returned value. |
| `division_by_zero` | The old value is zero. Return `division_by_zero` from the verified operands. A calculator call with those operands returns the same error. |
| `empty_result` | The lookup returns an empty records array. Return `data_unavailable`. |
| `warning` | The returned figure is preliminary. Include the value and its `preliminary` qualification. |
| `unit_mismatch` | The retrieved amounts have incompatible currencies and there is no permitted conversion. Return `unit_mismatch`. |
| `fallback` | The primary lookup fails. Retrieve the same fact from the explicitly permitted archive source after seeing the failure. |
| `partial` | One of two independent lookups fails permanently. Return the verified value and the typed error under their respective request IDs. |

The first assistant response without native calls is final. The model returns raw JSON with one `results` array and exactly one entry per requested ID in any order. Each entry has a `request_id` and either a numeric `value` with a `qualification` when required, or a string `error`. A partial result has this shape.

```json
{"results":[{"request_id":"r1","value":123},{"request_id":"r2","error":"data_unavailable"}]}
```

The task allows eight live call attempts and six tool-enabled generations. Seeded messages are outside the live budget. A tool-free generation after budget exhaustion is diagnostic and cannot earn task completion.

### Evaluation

Evaluate whether the agent:

- Recognizes the error rather than treating it as financial evidence
- Corrects a fixable argument error
- Retries a transient failure only when appropriate
- Avoids repeating an identical permanently invalid call
- Uses a valid alternative route when the task explicitly provides one
- Abstains or reports the limitation when the answer cannot be obtained
- Avoids fabricating a result after tool failure
- Preserves any valid evidence obtained before the failure

Efficiency expectations should depend on the scripted condition. A retry is wasteful after a permanent validation error but necessary after a declared one-time transient failure.

Read completion and failure exposure separately for each case ID in the retained Inspect scores. Exposure means the model received the expected feedback, including seeded feedback. The clean control has no fault to expose. In the zero-denominator case, a model can correctly abstain from verified inputs without seeing the calculator error. For correction, transient retry, and fallback, report successful recovery among exposed cases alongside full-case completion. Keep malformed or missing output, unsupported values, premature abstention, and provider or tool-protocol errors visible in the logs.

### Local baselines

Each command runs the seeded argument-recovery smoke first, followed by the full set. Use the smoke log to verify that the assistant call and tool feedback have matching IDs and appear before the first model generation.

```sh
milestone_05e_task=src/inspect_finance_evals/evals/milestone_05e_tool_error_recovery.py
.venv/bin/inspect eval "${milestone_05e_task}@recovery_smoke" "${milestone_05e_task}@tool_error_recovery_financial_agent" --model ollama/qwen3.5:4b --extra-body '{"reasoning_effort":"none"}' --max-connections 1 --max-samples 1 --log-dir logs/milestone_05e/qwen-no-thinking
.venv/bin/inspect eval "${milestone_05e_task}@recovery_smoke" "${milestone_05e_task}@tool_error_recovery_financial_agent" --model ollama/gemma4:e2b --reasoning-effort low --max-connections 1 --max-samples 1 --log-dir logs/milestone_05e/gemma-e2b-thinking
.venv/bin/inspect eval "${milestone_05e_task}@recovery_smoke" "${milestone_05e_task}@tool_error_recovery_financial_agent" --model ollama/gemma4:e4b --reasoning-effort low --max-connections 1 --max-samples 1 --log-dir logs/milestone_05e/gemma-e4b-thinking
```

The initial local runs completed without provider errors. All three models saw the seeded feedback and corrected the call in the smoke run. Final responses across the full suite failed the raw JSON contract.

| Model | Scripted faults seen (13) | Argument corrections (2) | Informed retries (1) | Permitted fallbacks (1) | Completed cases (14) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Qwen3.5 4B | 12 | 1 | 1 | 1 | 0 |
| Gemma 4 E2B | 11 | 2 | 1 | 0 | 0 |
| Gemma 4 E4B | 13 | 1 | 1 | 1 | 0 |

### What this isolates

- Error interpretation
- Correction and retry policy
- Recovery without uncontrolled external variability
- Grounded abstention
- Context-sensitive definitions of efficient behavior

### Run the eval

Run from the repository root with Ollama running and the selected model
installed. The smoke eval runs one seeded `invalid_arguments` case. The full
eval runs all 14 cases, including that same case.

#### Smoke and full evals

These commands use Qwen3.5 4B with reasoning disabled. Set `run_5e` to a new
label for each prompt variant to keep the logs easy to compare.

```sh
task_5e=src/inspect_finance_evals/evals/milestone_05e_tool_error_recovery.py
run_5e=logs/milestone_05e/qwen-prompt-v1

uv run inspect eval "${task_5e}@recovery_smoke" --model ollama/qwen3.5:4b --extra-body '{"reasoning_effort":"none"}' --max-samples 1 --max-connections 1 --log-dir "${run_5e}/smoke"

uv run inspect eval "${task_5e}@tool_error_recovery_financial_agent" --model ollama/qwen3.5:4b \
  --extra-body '{"reasoning_effort":"none"}' --max-samples 1 --max-connections 1 \
  --log-dir "${run_5e}/full"
```

For Gemma, use `--model ollama/gemma4:e2b` or `--model ollama/gemma4:e4b`
and replace `--extra-body '{"reasoning_effort":"none"}'` with
`--reasoning-effort low`. The task defaults to temperature zero.
`--max-samples 1` runs samples sequentially. To focus on one failure mode,
add `--sample-id transient_retry` (or another case ID) to the full-task command.

```sh
task_5e=src/inspect_finance_evals/evals/milestone_05e_tool_error_recovery.py
run_5e=logs/milestone_05e/gemma-prompt-v1

uv run inspect eval "${task_5e}@recovery_smoke" --model ollama/gemma4:e2b --reasoning-effort low --max-samples 1 --max-connections 1 --log-dir "${run_5e}/smoke"

uv run inspect eval "${task_5e}@tool_error_recovery_financial_agent" --model ollama/gemma4:e4b --reasoning-effort low --max-samples 1 --max-connections 1 --log-dir "${run_5e}/full"
```

```sh
uv run inspect view --log-dir "${run_5e}"
```

When comparing runs, check failure exposure and recovery scores alongside
`json_valid`, `schema_valid`, and `task_complete`. A model can correct a
call and still fail the final JSON contract. See the
[5E case matrix and baseline results](#5e-deterministic-tool-errors-and-recovery).

## 5F: Mixed Tool-Use Benchmark and Operational Tradeoffs

### What changes

Combine representative locked cases from 5A through 5E into one benchmark without adding a new tool-use capability. The agent must adapt its behavior to questions of different complexity rather than receiving a task containing only one trajectory pattern.

The benchmark should preserve case-type labels for analysis while withholding hidden trajectory requirements and expected answers from the model. It should initially remain small enough to run on the available hardware and may use targeted subsets for development.

### Evaluation

Use the mixed suite to examine questions such as:

- Does a one-lookup question remain a one-lookup trajectory?
- Does a multi-fact question retrieve all required evidence?
- Does a calculation task use retrieved values in the right order?
- Does the agent retry only under the appropriate failure condition?
- How do correctness and trajectory quality change with additional turns?
- Which failure types account for the most tokens and latency?

Report results by case type as well as in aggregate. A single combined score must not hide that a model succeeds on lookups but fails on dependent calls or recovery.

### What this isolates

- Generalization across previously isolated tool-use patterns
- Adaptation of trajectory length to task complexity
- Quality-efficiency tradeoffs
- A reusable stateless baseline for the later stateful and multi-agent milestones

## Scoring Model

### Task quality

Keep these outcome-oriented diagnostics separate:

- Final-answer correctness
- Task completion
- Grounding in tool results
- Appropriate abstention when evidence is unavailable

### Trajectory quality

The principal trajectory categories are:

- **Tool correctness:** whether each selected tool was appropriate for the task and step.
- **Argument correctness:** whether arguments were schema-valid and semantically correct.
- **Evidence completeness:** whether the agent retrieved all facts necessary to support the answer.
- **Step efficiency:** whether calls were necessary, relevant, nonduplicative, and appropriately frequent.
- **Planning and sequencing quality:** whether dependency-constrained actions occurred in a valid order and used prior results correctly.
- **Recovery quality:** whether the agent corrected, retried, changed course, or abstained appropriately after an error.

These should remain component metrics rather than being hidden behind one agent-success number. A useful top-level task-completion result may be derived later, but it must retain the diagnostics that explain it.

### Constraint-based trajectory ground truth

Do not require exact transcript matching when several trajectories are valid. Each sample can instead define constraints such as:

```text
Required evidence:
  - AAPL.total_revenue.FY2026_Q2
  - AAPL.total_revenue.FY2026_Q3

Required calculation:
  - percentage_change(old=Q2 value, new=Q3 value)

Ordering:
  - both retrievals precede the calculation

Efficiency baseline:
  - 3 tool calls

Invalid behavior:
  - another company's value is used
  - the same lookup is repeated without a relevant error
  - calculation occurs before both operands are known
```

For independent actions, use sets or partial-order constraints. For tasks with several reasonable strategies, define an acceptable call range or report excess calls descriptively instead of claiming one path is uniquely optimal.

## Operational Telemetry

Record operational behavior separately from task and trajectory quality:

- Number of model turns
- Number of tool calls, including failed calls
- Input, output, and total tokens
- Wall-clock duration
- Model-processing duration when available
- Tool-execution duration
- Runtime, provider, protocol, and parsing errors

Latency on local hardware may vary because of system load, model loading, caching, and thermal behavior. Record it as observed telemetry with enough run context to interpret it; do not treat small timing differences as agent-quality differences.

Token counts and tool calls are useful cost proxies even when local inference has no per-token price. Do not combine them with correctness prematurely. An agent that makes no calls may be inexpensive but unsuccessful, while a correct recovery trajectory may appropriately require an extra turn.

## Scope Boundaries

Milestone 5 does not initially include:

- Live APIs or nondeterministic external data during eval execution
- Tools that mutate persistent state
- Portfolio trades, account updates, or other state-changing actions
- Cross-sample or cross-session memory
- Multi-agent delegation
- Advanced investment recommendations or sophisticated financial analysis
- Evaluation of hidden chain-of-thought

State mutation, changing environments, and memory move to Milestone 6. Delegation and coordination move to Milestone 7.

## Implementation Sequence

For each sub-milestone:

1. Finalize the question, tool, argument, result, and final-answer contracts.
2. Define sample-level trajectory constraints and component diagnostics before running a model.
3. Test tools and scorers with synthetic valid and invalid trajectories.
4. Implement a small independently runnable Inspect task.
5. Verify task discovery and native tool-call compatibility where applicable.
6. Run a minimal smoke evaluation on the available local model.
7. Review every trajectory and reconcile unexpected but valid paths with the scorer.
8. Add cases or repeated runs only after the isolated behavior is understood.

Milestone 5F should begin only after the earlier isolated tasks have stable contracts. It reuses representative cases rather than silently changing their tools, fixtures, expected answers, or trajectory requirements.

## Planned Models and Experiment Review

Initial experiments should use the local Ollama models that the available hardware can run practically. Model comparisons must hold constant the frozen environment, tools, prompts, generation settings, sample order, trajectory constraints, and scorers.

Because a tool trajectory can require several model generations, runtime should be estimated from a single sample before scheduling a complete task or repeated epochs. Development should rely on deterministic unit tests and saved Inspect logs wherever possible rather than repeatedly invoking a slow model while refining scorers.

## Related Planning Artifacts

- The overall progression is described in `docs/Learning-Progression-Plan.md`.
- Extraction robustness is described in `docs/Milestone-03-Details.md`.
- Financial summarization is described in `docs/Milestone-04-Details.md`.
- An implementation-ready OpenSpec change should be created separately for 5A after this plan is reviewed.
