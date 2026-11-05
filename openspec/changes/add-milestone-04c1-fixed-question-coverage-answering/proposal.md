# Proposal

## Why

Milestone 4B tested a holistic summary judge, but end-to-end QAG cannot be trusted until its closed-question answerer is measured independently. Milestone 4C.1 therefore holds the source, summary, and source-derived questions fixed and tests whether candidate evaluator models return the correct `yes`, `no`, or `idk` answer from long source context and concise summary context.

## What Changes

- Add one frozen, manually reviewed bank of closed-ended, source-derived assessment questions for each AAPL, MSFT, and GOOG transcript.
- Freeze one manually reviewed structured summary per transcript and annotate every question with separate hidden gold answers for source context and summary context.
- Include supported propositions, contradicted propositions, and deliberately unanswerable controls so `yes`, `no`, and `idk` behavior can all be measured.
- Add a fixed-question answering evaluator that treats each question as one benchmark sample and performs two independent trials: one against the complete source and one against the locked summary.
- Require exactly one structured JSON property whose value is the enum `yes`, `no`, or `idk`; do not expose gold answers, reference answers, evidence, category, or materiality to the model.
- Report source-context and summary-context answering accuracy, confusion matrices, and stratified diagnostics separately without claiming a candidate-summary coverage score or end-to-end QAG validity.
- Retain complete prompts, raw and parsed outputs, identities, hidden expectations, settings, and diagnostics for adjudication.

## Capabilities

### New Capabilities

- `qag-coverage-evaluation`: Frozen source-derived assessment questions and auditable calibration of QAG answering over fixed source and summary contexts.

### Modified Capabilities

None.

## Impact

- Revises the in-progress milestone 4C.1 benchmark contract, fixtures, evaluator, Inspect task, scorer, tests, and documentation.
- Uses the three frozen earnings-call transcripts and one locked source-supported structured summary per transcript; 4B mutation candidates are not part of this calibration experiment.
- Replaces the earlier reference-conditioned open-question design with hidden dual-context gold labels and closed `yes`/`no`/`idk` propositions.
- Introduces no live-data acquisition, production API, or new runtime dependency.
