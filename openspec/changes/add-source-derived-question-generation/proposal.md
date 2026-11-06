# Proposal

## Why

Milestone 4C.1 calibrated answering over fixed source-derived propositions, but it did not test whether a model can select a useful proposition inventory from a transcript. Milestone 4C.2 adds that isolated generation experiment so generated coverage questions can be reviewed before question generation and answering are composed end to end.

## What Changes

- Add an Inspect task that asks candidate models to generate approximately 20 source-supported, evidence-linked propositions from each of the three digest-locked 4C transcripts.
- Define a strict JSON response containing only a `questions` array whose items have `proposition`, `category`, `materiality`, and `source_evidence` fields.
- Define prompt guidance for category selection, investor-relative materiality, atomic standalone proposition form, explicit company attribution, temporal and numeric fidelity, category breadth, and duplicate avoidance.
- Retain raw and parsed generation outputs plus independent JSON, schema, count, enum, and evidence-reference diagnostics without repairing malformed responses.
- Support small-scale manual review of item validity and set-level selection quality, including comparison with the source-supported portion of the human-authored 4C.1 material-fact inventory.
- Keep the locked summaries out of the generation prompt and exclude downstream question answering, automated semantic matching, and aggregate coverage scoring from 4C.2.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `qag-coverage-evaluation`: Extend QAG coverage calibration with source-derived proposition generation and auditable manual-review outputs for milestone 4C.2.

## Impact

- Adds a milestone 4C.2 evaluation module and focused contract, prompt, validation, task, and audit-record tests.
- Reuses the three locked AAPL, MSFT, and GOOG transcripts and the reviewed 4C.1 banks without changing their frozen contents.
- Adds no runtime service, external dataset acquisition, or production API and introduces no breaking change.
