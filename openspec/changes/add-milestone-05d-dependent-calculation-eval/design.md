# Design

## Context

See [proposal.md](proposal.md) for motivation. The 5C solver already exposes automatic tool choice, executes native calls under finite budgets, and preserves a natural final response. Its scorer and trace helpers provide a starting point for diagnostics. The prior fixture identifies Alphabet as GOOG and has limited explicit quarter coverage.

## Goals / Non-Goals

The harness provides tools, executes calls, enforces budgets, and grades the observed sequence. The model owns the order, arguments, and stopping decision. A prose plan, private reasoning, and forced tool choice are outside the grading contract.

## Decisions

1. Add a versioned 5D revenue fixture and reuse the existing metric lookup argument contract and result identity fields. Use explicitly sourced GOOGL records and preserve earlier fixtures. Lock one total revenue value at source precision per ticker and quarter. Prefer adjacent pairs where practical and use the unrounded percentage for bucket membership. Use distinct comparable values and prefer small changes that exercise the second decimal and preserve direction after rounding.
2. Expose only the metric lookup and a calculator with a single allowed operation. Keeping the 5B tool menu or adding more calculator operations would introduce extra selection variables. Use decimal arithmetic over canonical numeric values and round the result once to two decimals with half-up rounding. Accept numerically equivalent JSON spellings such as `5` and `5.00`. Use a synthetic smoke case such as old 125 and new 118, with expected result −5.6%.
3. Follow the 5C pattern of six executed calls and six tool-enabled generations for the chained task. Reuse trace and loop logic where its behavior fits, including batched calls and natural stopping. Give the smoke two executed calls and three tool-enabled generations so one retry and a natural final response are possible. All calls in a generation share the evidence available at its start. Match successful retrievals by canonical identity, normalize the reported values for numeric comparison, and link results to calls by ID. Keep expected answers in sample metadata and validate them against the frozen source values.
4. Report final numeric correctness independently of trajectory grounding. Require a successful dependency-correct calculator result visible before the final answer for task completion. Report a later valid call as recovery when an earlier call failed or was premature, and flag diagnostic finalization separately from natural completion. A clean chain has exactly two required lookups and one valid calculator call followed by a correct natural final response.

## Risks / Trade-offs

- Fixture selection may bias results. Record sources and quarter pairs so the nine locked cases can be audited. Report counts and component diagnostics because one case changes the aggregate by about 11 percentage points.
- Financial display values may carry separators or units. Normalize numeric values consistently for grading and document the common unit in the returned evidence.
- A provider may differ in native call batching or reasoning configuration. Document and verify the exact invocation for each model, record settings in logs, and report protocol failures separately using the smoke run.
