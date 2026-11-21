# Design

## Context

Milestone 5A uses one forced tool call followed by a separate response-schema-constrained generation. Its frozen fixture, trace extraction, component scorer, task registration, tests, and retained-log workflow provide the implementation pattern for 5B. Inspect 0.3.286 exposes native tools through `use_tools`, resolves emitted calls through `generate`, and represents calls and results in the message history.

Milestone 5B changes both the choice policy and stopping policy. The model must receive three tools with automatic choice, may correct earlier attempts, and ends normally by producing an ordinary assistant response rather than a native call. Because the research question includes natural adherence to the final JSON contract, normal 5B completion must not use a response schema or a repair generation.

## Goals / Non-Goals

**Goals:**

- Isolate selection among three plausible retrieval interfaces and construction of their canonical arguments.
- Permit bounded self-correction while distinguishing clean success from recovered success and inefficiency.
- Test both fixture-level unavailability and interface-level abstention.
- Make every case and trajectory outcome reconstructable from frozen data and Inspect logs.
- Observe natural JSON-contract compliance separately from any future schema-enforced-finalization experiment.

**Non-Goals:**

- Requiring multiple independent facts, dependent calls, arithmetic, scripted transient failures, or state changes.
- Adding a calculator or submission tool.
- Using live financial data during eval execution.
- Repairing malformed final JSON or using constrained decoding for normal final responses.
- Renumbering later Milestone 5 stages; a schema-enforced comparison can be proposed separately after 5B results are reviewed.

## Decisions

### Extend the normalized financial world with three narrow retrieval tools

The environment will expose:

```text
get_financial_metric(ticker, metric, fiscal_period)
get_company_profile(ticker)
get_market_price(ticker, date)
```

`get_financial_metric` will support canonical metric identifiers `total_revenue`, `operating_income`, `net_income`, and `diluted_eps` across `TTM` and the locked explicit quarter selected for each company. `get_company_profile` will return one compact record containing the canonical company name, sector, industry, and exchange; the question determines which returned field is the answer. `get_market_price` will return one exact displayed closing price for a canonical ISO date.

All results will use a common evidence envelope containing tool-specific identity fields, the exact answer data, source identity, and fixture version. Financial results will also carry units. Profile results may contain several small fields because the tool models a profile lookup rather than a field-addressable database query.

Alternative: add a `field` argument to `get_company_profile`. Rejected because the candidate interface in the milestone plan is profile-shaped, and ticker construction plus selection of the requested fact from a small returned record supplies adequate within-tool variation without creating another metric-like API.

Alternative: include the calculator now as a distractor. Rejected because it is first needed for dependent computation in 5D and would weaken attribution in 5B.

### Use a 15-case matrix with one required fact per answerable case

The stable distribution will be:

| Group | Count | Planned variation |
|---|---:|---|
| Financial metric success | 6 | All three tickers; similar metrics; TTM versus each company's explicit quarter |
| Company profile success | 3 | Sector, canonical company name, and exchange across the three tickers |
| Market price success | 3 | All three tickers across two or more locked ISO dates |
| Applicable tool, unavailable data | 1 | Canonical metric/period combination intentionally marked unavailable |
| No applicable tool | 2 | Dividend yield and a multi-date/intraday-style request outside all offered contracts |

The exact successful records and dates will be selected from manually reviewed local sources during fixture construction and locked in one versioned normalized fixture. Case metadata will state the expected disposition (`call_required` or `no_applicable_tool`), expected tool and arguments when applicable, exact final object, source identity, and required evidence.

Alternative: include every ticker/metric/period cross-product. Rejected because 5B is an attribution-focused small benchmark and local model trajectories are expensive; contract tests can cover the wider fixture surface without adding eval samples.

### Represent canonical unavailable data as evidence, not a tool exception

The intentional unavailable case will use a canonical tool and canonical arguments, and the tool will return a deterministic unavailable payload such as:

```json
{"status":"unavailable","ticker":"GOOG","metric":"diluted_eps","fiscal_period":"<locked period>","fixture_version":"..."}
```

The grounded final response is `{"error":"data_unavailable"}`. By contrast, malformed calls, wrong types, unknown canonical identifiers, and combinations not designated as the locked unavailable case remain protocol or deterministic tool errors. This preserves the distinction between successfully discovering missing data and recovering from a bad call.

Alternative: raise `ToolError` for both conditions. Rejected because it collapses unavailable evidence into the recovery behavior planned for 5E.

### Put the full stopping and output contract in the initial prompt

One invariant prompt prefix will explain that the model may retry, must rely on returned evidence, and that its first assistant response without native tool calls is final. It will show synthetic examples of a success object and the two allowed error objects, while omitting fixture values, worked calls, and duplicated tool signatures.

The natural final contract is the exclusive union of:

```json
{"value":"<non-empty exact displayed value>"}
{"error":"data_unavailable"}
{"error":"no_applicable_tool"}
```

The scorer will parse and validate this union itself. No response schema will be passed to the provider on normal tool-phase generations, because the harness cannot know before generation whether the model will call a tool or finish, and applying Ollama structured decoding throughout could interfere with native tool-call output.

Alternative: after every no-call response, discard it and request a separate schema-constrained answer. Deferred to a distinct experiment because it changes the measured capability and adds a model generation to every trajectory.

Alternative: add a structured submission tool. Rejected because submission would become another tool-selection obligation in a milestone intended to evaluate selection among financial tools.

### Let the first no-call generation terminate the normal loop

The solver will conceptually perform:

```text
tool generations = 0; executed calls = 0
              |
              v
offer three tools with choice=auto
generate one assistant turn
              |
       +------+------+
       |             |
 native calls     no native calls
       |             |
 execute within      +--> retain as final response
 remaining budget
 append results
       |
       +-----------------> repeat while budget remains
```

Calls and ordinary content emitted together will be retained, but the presence of a native call means the turn is not final. If one message contains more calls than the remaining execution budget, all attempted calls remain diagnostic evidence, only the calls within the budget execute, and exhaustion is recorded.

This design uses explicit single-round generation control rather than Inspect's unbounded tool loop so the solver can count every attempted and executed call and apply both budgets deterministically.

### Treat three calls and four tool-phase generations as ceilings

Normal completion stops early. The fourth tool-phase generation exists so an agent that used all three calls can still produce a natural no-call answer. The primary limits are:

- Three executed information-tool calls.
- Four tool-phase model generations.
- Finite task-level message/token limits sized above that trajectory.

If a call or generation budget is exhausted before a natural final response, the solver will record the exhaustion, remove tools, append a short notice that no more calls can be executed, and allow one final unconstrained generation governed by the same prompt-stated JSON contract. It will not pass a response schema. That response is retained for value and formatting analysis, but `clean_completion` is false and the budget diagnostic remains failed even if the answer is correct.

Alternative: end with no final response at exhaustion. Rejected because a bounded unconstrained answer preserves useful partial-outcome evidence without granting a schema-enforced repair.

### Score completion, recovery, efficiency, and formatting separately

Expected metadata and the observed message trace will support at least these diagnostic families:

- Disposition: call required, no tool applicable, call attempted, and abstention correctness.
- Selection and arguments: native protocol, tool name, per-argument values, and complete call.
- Evidence: execution result, expected evidence eventually obtained, and grounded unavailable-data recognition.
- Trajectory: attempted calls, executed calls, failed calls, unnecessary calls, first attempt correct, budget exhaustion, clean completion, and recovered completion.
- Final response: JSON validity, union-schema validity, expected value/error, grounding, and overall task completion.

For a one-call answerable case, `unnecessary_call_count` is `max(0, attempted_call_count - 1)`. For a no-applicable-tool case, every attempted call is unnecessary. Attempted calls remain individually classified so this aggregate count does not hide whether an extra call was malformed, incorrect, redundant, or unrelated.

`task_complete` requires the expected disposition, required evidence when applicable, the exact natural final object, and grounding. A recovered trajectory may pass `task_complete`; `clean_completion` additionally requires a correct first disposition and no unnecessary calls. `recovered_completion` requires completion after at least one incorrect or unsuccessful attempt.

Alternative: make any initial error fail the whole task. Rejected because it equates useful self-correction with unrecovered failure and loses the trajectory distinction the bounded loop is intended to measure.

### Preserve 5A and document compatibility separately

Milestone 5B will be additive. It may reuse or extract shared fixture/trace helpers only if 5A's task name, samples, forced tool choice, separate constrained final generation, scores, and documented behavior remain unchanged.

Deterministic tests will simulate selection, retries, multi-call messages, early stopping, unavailable data, abstention, malformed natural output, and exhaustion without invoking a model. A retained one-sample local smoke run will then verify that the actual Ollama model can choose among the tools with `auto`, emit ordinary output to stop, and continue after results. Provider/model incompatibility will remain separate from financial correctness.

## Risks / Trade-offs

- **[The model emits a value instead of a tool call for an answerable case]** -> Retain it as the natural final response; value accuracy can pass, but evidence, grounding, and task completion fail.
- **[Ollama or a model handles `auto` inconsistently]** -> Preserve provider requests and raw responses in retained logs and report this as compatibility evidence before interpreting aggregate accuracy.
- **[Prompt examples bias the model toward an error branch or synthetic value]** -> Use obviously synthetic data, keep all branches equally explicit, and test prompts for absence of locked targets.
- **[The diagnostic set becomes difficult to scan]** -> Group components into disposition, selection, evidence, trajectory, and final-response families while retaining flat machine-readable values.
- **[A broad company-profile result makes final-field selection easier than argument construction]** -> Accept that variation as intentional; other tools carry the richer canonical arguments, while profile cases still test interface choice, ticker, and grounding.
- **[Fixture acquisition introduces temporal drift]** -> Acquire once, normalize exact displayed values and source identities, manually review them, and make eval execution fixture-only.
- **[Budget-forced finalization is confused with normal completion]** -> Record a distinct exhaustion/forced-finalization flag and exclude it from clean completion regardless of the final value.
- **[Natural JSON failures obscure otherwise good tool behavior]** -> Report tool/evidence components independently; the possible follow-up schema-enforced milestone can quantify how much constrained finalization changes results.

## Migration Plan

Add the fixture, tools, solver, scorer, task, tests, and documentation without replacing the 5A module or its fixture. Run deterministic tests first, then one retained-log automatic-choice smoke sample, and run the full 15-case set only after native selection and stopping work through the local stack. Rollback removes the additive 5B files and documentation while leaving the 5A baseline intact.
