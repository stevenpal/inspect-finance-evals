# Design

## Context

See `proposal.md` for motivation. The project already has four calibrated building blocks: paired answering over fixed questions, source-derived generation, summary-derived paired answering, and summary-derived generation. They share locked AAPL, MSFT, and GOOG source-summary pairs, exact structured response contracts, and reusable QAG answering utilities. The end-to-end task must compose them without weakening their prompt or audit boundaries, while remaining practical for slow sequential Ollama execution.

## Goals / Non-Goals

**Goals:**

- Compose both QAG paths within one independently runnable ticker sample.
- Reuse existing prompts, schemas, validators, and paired answer semantics rather than cloning them.
- Separate generator and answerer roles while retaining same-model defaults.
- Produce mathematically bounded paired metrics and explicit contamination diagnostics.
- Continue independent work after localized generation or answer-call failures.
- Measure real per-document runtime and call volume.

**Non-Goals:**

- Re-score or embed results from 4C.1 through 4C.4.
- Automatically judge semantic support, atomicity, materiality, or duplication beyond the existing model calls and structural diagnostics.
- Evaluate generated summaries or establish the cross-model experiment matrix planned for 4F.
- Produce a combined summary-quality score.

## Decisions

### Use one Inspect sample per ticker

Each dataset sample owns one locked source-summary pair and both QAG paths. Stable sample IDs support `--sample-id` for early runtime experiments, while an unfiltered epoch covers all three tickers.

Alternative: represent every generated proposition as a dataset sample. Inspect datasets are fixed before solver execution, so dynamically generated propositions would require an intermediate persisted run and would no longer be one end-to-end sample.

### Compose calls inside an orchestration solver

The solver performs source generation, its paired answer calls, summary generation, and its paired answer calls. Existing 4C.2 and 4C.4 prompt builders and response diagnostics remain the source of truth; the shared 4C answer prompt and parser handle all answer trials.

Each model call uses a fresh prompt/message list. The generated proposition is passed to answering, but generation evidence, category, materiality, diagnostics, and the other context remain hidden from the answer prompt.

Alternative: invoke the four existing Inspect tasks as subprocesses and join their logs. That introduces fragile cross-run artifact discovery and makes per-sample failure isolation and aggregation harder.

### Resolve two configurable model roles

The task accepts optional generator and answerer model identifiers. An omitted role uses the task model. All generation calls use the resolved generator; all context-answer calls use the resolved answerer. Records distinguish requested and provider-reported identities and retain settings per role.

This two-role boundary is intentional: source and summary generation share one generator role, while all answer contexts share one answerer role. More granular role splitting can be added later only if an experiment requires it.

Alternative: always use `get_model()` for every call. That is simpler but would force 4F-style cross-role experiments to redesign the task and audit format.

### Treat structural usability separately from inventory quality

A path may answer parsed, non-empty items that satisfy its item shape and enum requirements even if the inventory count or category-presence diagnostics fail. This preserves useful end-to-end evidence without hiding the inventory-level defect. Malformed JSON is never repaired, and malformed items are not coerced into answer trials.

For source-derived items, evidence references and materiality/category enums remain required item-level contract fields. For summary-derived items, proposition and category remain required. An inventory can therefore be partially executable only at explicit item boundaries; excluded items and reasons remain recorded.

Alternative: gate the entire path on every inventory diagnostic. That would discard usable propositions because of a single missing category or off-by-one count and reduce visibility into downstream behavior.

### Calculate quality metrics from paired intersections

For source-derived proposition `i`, let `S_i` be an evaluable source answer of `yes` and `M_i` an evaluable summary answer of `yes`:

```text
coverage = count(S_i and M_i) / count(S_i)
```

For summary-derived proposition `j`, let `M_j` be an evaluable summary answer of `yes` and `S_j` an evaluable source answer of `yes`:

```text
alignment = count(M_j and S_j) / count(M_j)
```

The intersection prevents a proposition that fails against its generating context but passes against the other context from inflating the score. A zero eligible denominator produces `null`/unavailable with explicit counts.

The same eligible denominators support mutually exclusive diagnostics:

- Coverage: covered (`yes/yes`), contradicted (`yes/no`), omitted (`yes/idk`).
- Alignment: supported (`yes/yes`), contradicted (`yes/no`), unsupported (`yes/idk`).

Generating-context yes rates use all structurally usable propositions as their denominator. Malformed and runtime-failed trials remain separate rather than being mapped to an answer label.

### Keep both paths independently recoverable

The orchestrator catches and records errors at generation-call and answer-call boundaries. A failed generation stops only that path. A failed answer call marks only that context trial non-evaluable. Remaining trials and the other path continue.

Alternative: fail the entire sample on the first exception. That is simpler operationally but wastes long local runs and obscures which partial results were valid.

### Retain hierarchical audit and timing records

The score metadata has sample, role, path, inventory, proposition, and trial levels. Monotonic elapsed durations are recorded around each call and aggregated without being used as scorer values. Aggregate reports derive only from the retained proposition-level paired records so every count is reproducible.

Approximate expected calls per ticker are:

```text
2 generation calls + 2 * source proposition count + 2 * summary proposition count
```

This is 58 calls at target counts and 42 through 74 calls at permitted count bounds.

## Risks / Trade-offs

- **Same-model correlated errors can make paired metrics look cleaner than the underlying truth** -> Preserve model roles, generating-context reliability, and contamination outcomes; interpret results alongside the separate calibration benchmarks.
- **Proceeding with structurally usable items from a defective inventory can blur pipeline validity** -> Keep inventory diagnostics prominent and never present a path metric without its generated, usable, eligible, and non-evaluable counts.
- **Long local runs may be interrupted** -> Support stable per-ticker samples, sequential execution, localized exception capture, and complete partial records.
- **Timing measurements vary with local load and model warm-up** -> Treat them as operational observations, retain call counts, and do not use them as semantic scores.
- **Reusing public prompt builders may expose accidental drift between milestone tasks** -> Add parity tests that compare 4C.5 prompts and schemas with the canonical 4C.1 through 4C.4 components.

## Migration Plan

This is additive. Introduce the new task, tests, and documentation without modifying frozen benchmark data or changing existing task behavior. Run contract tests and one ticker smoke test before attempting a three-ticker epoch. Rollback consists of removing the additive task and documentation; existing 4C.1 through 4C.4 runs remain unaffected.
