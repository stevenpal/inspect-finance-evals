# Proposal

## Why

Milestone 4C.3 calibrated answering over fixed summary-derived propositions, but it did not test whether a model can recover a useful atomic claim inventory from a short structured summary. Milestone 4C.4 adds that isolated generation experiment before summary-derived generation and answering are composed in end-to-end QAG.

## What Changes

- Add an Inspect task that asks candidate models to generate approximately eight summary-supported propositions from each of the three digest-locked 4C.3 summaries.
- Define a strict JSON shape containing only a `questions` array whose items contain exactly `proposition` and `category`; keep the requested 4-through-12 count out of the provider schema because Ollama does not reliably enforce array cardinality.
- Keep category breadth as prompt guidance and independent deterministic diagnostics rather than forcing a fixed per-category allocation in the response schema.
- Retain raw and parsed outputs plus the actual proposition count and independent JSON, exact-shape, 4-through-12 count compliance, category-enum, per-category-presence, and all-categories-present diagnostics without repairing malformed responses.
- Support lightweight manual review of support, atomicity, factual fidelity, category correctness, duplication, and semantic recovery of the positive 4C.3 inventory.
- Run one three-summary epoch for each of `ollama/gemma4:e2b` and `ollama/gemma4:e4b`, retaining logs and a manual review record.
- Keep transcripts, citations, 4C.3 controls, and downstream question answering out of the generation prompt and exclude automated semantic matching or aggregate alignment scoring from 4C.4.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `qag-coverage-evaluation`: Extend QAG calibration with summary-derived proposition generation, structural category-breadth diagnostics, and auditable manual review for milestone 4C.4.

## Impact

- Adds a milestone 4C.4 evaluation module and focused contract, prompt, validation, task, documentation, and audit-record tests.
- Reuses the locked AAPL, MSFT, and GOOG summaries and positive 4C.3 inventories without changing frozen benchmark contents.
- Adds no external dataset acquisition, runtime service, production API, or breaking change.
