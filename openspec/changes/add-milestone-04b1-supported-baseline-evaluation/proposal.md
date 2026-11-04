# Proposal

## Why

Milestone 4A.1 supplies structured, evidence-linked summaries but intentionally cannot determine whether their prose is semantically correct. Before introducing controlled mutations, the project needs a frozen set of manually supported summaries and a measurable holistic evaluator baseline that reveals whether the evaluator invents errors on clean inputs.

## What Changes

- Add one manually reviewed and frozen supported structured summary for each existing AAPL, MSFT, and GOOG transcript.
- Add an independently runnable milestone 4B.1 Inspect task that evaluates those summaries against their complete frozen transcripts with a holistic model judge.
- Lock the judge to a provider-assisted structured response schema that emits zero or more localized error findings with fixed categories, error types, verification statuses, explanations, and transcript evidence.
- Retain complete evaluator prompts and raw responses, and report clean-summary acceptance, alleged-error counts, evidence diagnostics, and repeatability without treating unexpected findings as adjudicated false positives automatically.
- Document repeatable runs against the supported local evaluator models and the required human adjudication workflow.
- Defer single-mutation cases, multi-mutation cases, error recall, ranking reliability, and comparisons with question-based evaluation to later changes.

## Capabilities

### New Capabilities

- `holistic-summary-evaluator-benchmark`: Supported-summary benchmark cases, constrained holistic error findings, and auditable clean-baseline evaluator measurements that later controlled-mutation stages can extend.

### Modified Capabilities

None.

## Impact

The change adds frozen benchmark data, a milestone 4B.1 eval module and focused tests, and README run and review guidance. It reuses the existing transcript fixtures and structured-summary contract without changing milestone 4A.1 behavior or acquiring external data. Evaluation requires a configured model at run time, while tests and dataset construction remain offline.
