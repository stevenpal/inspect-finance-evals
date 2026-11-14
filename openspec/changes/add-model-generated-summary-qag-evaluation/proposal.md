# Proposal

## Why

Milestone 4C.5 can evaluate fixed summaries end to end, but it cannot yet compare how well candidate models summarize the frozen transcripts. Milestone 4D needs to add one model-generated structured summary ahead of the calibrated QAG pipeline while preserving enough contract, role, and failure evidence to avoid attributing invalid output or evaluator contamination to summary quality.

## What Changes

- Add one Milestone 4D sample per frozen AAPL, MSFT, and GOOG transcript, runnable individually or as a complete epoch.
- Generate one candidate summary with the canonical 4A.1 prompt, structured response contract, and deterministic diagnostics.
- Gate QAG execution on JSON and exact structured-summary schema validity, including all four non-empty category texts and non-empty positive-integer citation arrays; retain all failed summary output and diagnostics without making downstream QAG calls.
- Keep word limit, target identity, citation coverage and existence, cited financial-token fidelity, empty-content, and exact duplicate-content results as non-gating telemetry.
- Pass an eligible generated structured summary unchanged into the established 4C.5 coverage and alignment paths, preserving their metrics, diagnostics, audit records, and interpretation boundaries.
- Make summarizer, question-generator, and answerer roles independently configurable while defaulting all omitted roles to the task model, allowing runs with one, two, or three distinct models.
- Retain complete summary-generation prompts, responses, identities, settings, diagnostics, gating decisions, timing, and call outcomes alongside the existing QAG record.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `structured-transcript-summary-eval`: Reuse the canonical structured-summary generation contract and deterministic result profile as the candidate-summary stage and define which contract checks gate downstream evaluation.
- `qag-coverage-evaluation`: Extend end-to-end QAG from locked summaries to eligible model-generated summaries with a summarizer role, unchanged-summary handoff, failure gating, and three-role reporting.

## Impact

- Adds a Milestone 4D Inspect task and orchestration/reporting code under `src/inspect_finance_evals/evals/`.
- Reuses the three frozen transcript fixtures, 4A.1 summary prompt/schema/diagnostics, and 4C.5 QAG pipeline rather than changing frozen benchmark artifacts.
- Adds contract, gating, orchestration, role-configuration, aggregation, documentation, and regression tests.
- Adds one summary-generation call to each eligible ticker pipeline; a structurally invalid summary stops that sample before the QAG calls and leaves coverage and alignment unavailable.
