# Design

## Context

The project uses Inspect AI 0.3.286 and local Ollama models. Existing tasks use frozen AAPL, MSFT, and GOOG income statements and already lock TTM total-revenue targets. They evaluate one generation or custom multi-call solvers, but none exposes a native model tool.

Inspect's local API provides the needed primitives. A registered tool derives model-facing metadata from its name, typed execute signature, and docstring. `use_tools(...)` places those definitions and a tool-choice directive in `TaskState`; the active model provider serializes that state for the model. `generate(tool_calls="single")` resolves at most one set of calls, while a later generation can use `tool_choice="none"` and a strict `response_schema`.

The primary uncertainty is therefore provider/model compatibility rather than whether Inspect has tool support. The design makes that uncertainty the first smoke-test result and retains failures without silently switching to text-emulated calls.

## Goals / Non-Goals

**Goals:**

- Establish the smallest native-tool baseline over existing locked financial facts.
- Require a real tool interaction before a separately constrained structured answer.
- Discover exactly what tool metadata Inspect exposes through Ollama and preserve it for review.
- Score trajectory and final-answer properties independently.
- Leave a stable baseline that Milestone 5B can extend with multiple tools.

**Non-Goals:**

- Comparing tool selection among multiple tools.
- Multi-step planning, retries, recovery, arithmetic, or state changes.
- Live DefeatBeta access during eval execution.
- Treating text that merely resembles a function call as a native tool call.
- Prompt-ablation experiments or grading hidden reasoning.

## Decisions

### Reuse three locked TTM revenue facts behind a normalized lookup fixture

The dataset will ask for `total_revenue` in `TTM` for AAPL, MSFT, and GOOG and reuse the manually verified exact strings from Milestone 1. A small normalized fixture will map canonical `(ticker, metric, fiscal_period)` tuples to a result containing those identity fields, the exact displayed value, source unit, and source-file identity.

This keeps the new variable limited to tool interaction. Exposing complete source statements would allow direct extraction, while calling DefeatBeta would add network and data drift.

### Expose a narrow typed tool whose docstring is the source of model-facing guidance

`get_financial_metric` will require three string arguments: `ticker`, `metric`, and `fiscal_period`. Its docstring will explain the tool's purpose, canonical values supported by 5A, and returned object. The execute function will return a deterministic JSON string because Inspect tool results accept text and content values rather than arbitrary mappings; unsupported combinations produce an inspectable error.

The task prompt will not duplicate the function signature. Duplicate schemas can drift and would obscure whether Inspect correctly injected the registered definition. Tool contract tests will inspect the generated `ToolInfo`, and the first saved eval log will be reviewed to confirm how the Ollama adapter represented it.

Alternative: include the complete function signature in the user prompt. Rejected for the baseline because the framework-provided definition is part of the capability being tested.

### Use two explicit model generations instead of an open-ended agent loop

The solver sequence will conceptually be:

```text
inject get_financial_metric with tool_choice="any"
        |
        v
generate with tool_calls="single"
        |
        +--> resolve at most one set of emitted tool calls
        |
        v
set tool_choice="none"
        |
        v
generate final response with strict response_schema
```

Forcing a tool choice prevents the nominal happy path from bypassing the only tool. Stopping after one resolved set provides a clean call-count baseline. Disabling tools before the final generation prevents an accidental second lookup. The solver will not repair missing or malformed calls; it proceeds in a way that leaves the failure observable to scoring and logs.

Alternative: use `generate(tool_calls="loop")`. Rejected because it permits an unnecessary number of calls and entangles 5A with loop termination and recovery behavior.

Alternative: use `basic_agent`. Rejected because its submit tool, ReAct prompt, retry behavior, and longer loop introduce capabilities planned for later sub-milestones.

### Use minimal explicit prompt guidance

The invariant instructions will tell the model to obtain the requested fact with the available tool, rely only on the returned evidence, and then return the required JSON object. The sample supplies the requested ticker, metric, and fiscal period in natural language. It does not contain the expected value, source statement, canonical call literal, or repeated parameter documentation.

This is deliberately more guidance than an unqualified financial question because 5A is a protocol baseline, not a test of whether the model independently decides that tools are desirable. It is less guidance than a worked function-call example, which would reduce argument construction to copying.

Prompt variants are deferred. After the baseline works, prompt sensitivity could be studied separately without silently changing the 5A task contract.

### Require `{"value": "..."}` as the final answer

The final response schema will require one non-empty string property, `value`, with no additional properties. A string preserves exact commas and decimal display from the source and aligns with existing locked targets. The tool result carries ticker, metric, period, unit, and source identity for audit, so the final answer does not repeat those fields.

The scorer will still parse and validate the visible completion rather than assuming provider-assisted structured output succeeded. JSON validity, schema validity, exact expected value, and equality with the observed successful tool result remain separate diagnostics.

Alternative: repeat ticker, metric, period, and unit in the final object. Rejected because 5A asks for one data point and duplicated identity fields would add more formatting and copying opportunities without improving the core tool-use test.

### Score the observed trace as constraints, not only the final value

Expected metadata will define the one permitted tool name, three expected arguments, one-call baseline, and expected value. The scorer will inspect message content and tool-call records to enumerate every attempted call and resolved result.

Component values will include at least:

- tool call present
- native protocol valid
- tool name correct
- ticker, metric, and fiscal-period argument correctness
- all arguments correct
- exactly one attempted call
- tool execution successful
- JSON valid
- final schema valid
- final value exact
- final value grounded in the successful tool result
- overall task complete

Overall completion requires one successful correct call, a valid structured response, the exact expected value, and grounding. Component scores remain visible even when overall completion fails.

### Preserve compatibility and operational evidence without making it quality

Inspect logs and score metadata will retain the complete transcript and reconstruction metadata. Token counts and timing available from Inspect are operational telemetry, not inputs to 5A correctness. Provider exceptions, rejected schemas, absent native calls, and failures continuing after a tool result are compatibility findings and remain distinct in diagnostics.

The README will document a single-sample, single-connection smoke run before a three-sample epoch. No multi-epoch baseline is required until native tool behavior succeeds once and runtime is measured.

## Risks / Trade-offs

- **[Ollama or a Gemma model ignores forced tool choice]** -> Preserve the raw provider behavior, classify it as compatibility failure, and do not add a text-call fallback that would change the experiment.
- **[Provider cannot combine the planned final response schema with prior tool messages]** -> Cover the two-stage solver with mocked contract tests, run one compatibility smoke sample, and record the provider error; revise the design through OpenSpec if native structured continuation is unsupported.
- **[Tool metadata derived from the docstring is formatted differently by the provider]** -> Test Inspect's logical `ToolInfo` and inspect the saved provider-facing log rather than depending on one undocumented prompt serialization.
- **[A model knows public revenue figures without the tool]** -> Require a correct native trajectory for overall completion; report coincidental final-value accuracy separately.
- **[Forcing tool use makes 5A easier than natural agent behavior]** -> Accept this as the intended compatibility baseline; later milestones can evaluate autonomous selection and prompt sensitivity.
- **[Exact display strings couple results to fixture formatting]** -> Treat the normalized fixture and target version as part of the locked task contract, consistent with Milestone 1.

## Migration Plan

Add the fixture, tool, solver, scorer, tests, task registration, and documentation without modifying existing eval behavior. Run deterministic tests first, then one local compatibility sample, then the remaining samples only if the smoke trajectory succeeds. Rollback removes the additive 5A files and documentation while leaving prior milestones unchanged.
