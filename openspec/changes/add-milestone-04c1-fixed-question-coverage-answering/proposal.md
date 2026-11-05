# Proposal

## Why

Milestone 4B established an adjudicated benchmark for holistic summary judging, but it cannot isolate whether narrower question answering is a more reliable way to measure contract-relative material-fact coverage. Milestone 4C.1 should lock question selection and reference answers so the first QAG experiment measures only whether an evaluator can determine what a candidate summary says about known material facts.

## What Changes

- Add a frozen, manually reviewed bank of approximately 30 material questions for each AAPL, MSFT, and GOOG transcript, stratified as `critical`, `important`, or `optional` and linked to auditable transcript evidence.
- Add a fixed-question coverage-answering evaluator that receives one question, its reference answer, and one complete candidate summary, but not the transcript or mutation labels.
- Require a structured `supported`, `contradicted`, or `not_present` result with localized summary evidence when applicable.
- Evaluate the unchanged 4B protocol-v2 clean, single-mutation, and multi-mutation candidates without introducing generated questions.
- Report per-question diagnostics and separate critical, important, optional, category, case-kind, and controlled-error results without collapsing them into one summary-quality score.
- Retain the full prompts, raw and parsed responses, question identities, expected outcomes, and component diagnostics needed for adjudication.

## Capabilities

### New Capabilities

- `qag-coverage-evaluation`: Frozen material-question banks and auditable fixed-question coverage answering for structured financial summaries.

### Modified Capabilities

None.

## Impact

- Adds a milestone 4C.1 Inspect task, structured evaluator protocol, and component scorer under `src/inspect_finance_evals/evals/`.
- Adds a versioned local QAG coverage benchmark derived from the three existing frozen transcripts and the 18 protocol-v2 milestone 4B candidates.
- Adds offline validation, evaluator-contract, task, scorer, aggregation, and documentation tests.
- Updates milestone documentation with the bounded, stratified, contract-relative interpretation of coverage.
- Introduces no live-data acquisition, production API, or new runtime dependency.
