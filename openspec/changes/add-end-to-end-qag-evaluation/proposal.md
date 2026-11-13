# Proposal

## Why

Milestones 4C.1 through 4C.4 calibrated source- and summary-derived question generation and answering in isolation, but the project cannot yet run or inspect the composed QAG evaluator. Milestone 4C.5 needs to combine those locked components over fixed source-summary pairs while preserving enough diagnostics to distinguish summary quality from generator, answerer, and runtime contamination.

## What Changes

- Add one end-to-end QAG sample per locked AAPL, MSFT, and GOOG source-summary pair, runnable individually or as a complete epoch.
- Generate source-derived and summary-derived propositions using the established 4C.2 and 4C.4 prompts and structural contracts.
- Answer every usable generated proposition independently against both locked contexts using the established paired-context answer contract.
- Report coverage and alignment from paired eligible answers, alongside omission, contradiction, unsupported-claim, generating-context reliability, malformed, and non-evaluable diagnostics.
- Make generator and answerer models independently configurable while defaulting both roles to the task model.
- Preserve complete prompts, responses, identities, model settings, per-call outcomes, and operational timing telemetry without importing prior benchmark scores into the run.
- Allow one failed generation path to remain observable without preventing the other path from completing.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `qag-coverage-evaluation`: Extend the calibrated QAG capability with fixed-context end-to-end coverage and alignment execution, scoring, configurability, audit records, and per-ticker operation.

## Impact

- Adds a Milestone 4C.5 Inspect task and shared orchestration/reporting code under `src/inspect_finance_evals/evals/`.
- Reuses the digest-locked transcripts, structured summaries, schemas, prompts, and answer semantics established by 4C.1 through 4C.4.
- Adds contract, orchestration, aggregation, model-configuration, documentation, and regression tests.
- Increases local evaluation cost to approximately 42 through 74 model calls per ticker, with about 58 calls at target proposition counts.
