# Proposal

## Why

Milestone 4C.3 needs a controlled calibration of whether candidate evaluator models can answer summary-derived alignment propositions correctly before summary-claim generation is introduced in 4C.4 or composed into end-to-end QAG in 4C.5. The locked summaries are much shorter than the transcripts, so a smaller, deliberately balanced human-authored bank can exercise supported, contradicted, and unanswerable behavior without reproducing the 72-item 4C.1 inventory.

## What Changes

- Add one frozen, manually reviewed summary-derived assessment bank for each locked AAPL, MSFT, and GOOG source-summary pair.
- Fix each bank at 12 propositions: approximately eight representative positive summary claims and four diagnostic controls, while allowing positive category counts to follow the summaries' factual density rather than enforcing equal quotas.
- Include varied controls that exercise explicit contradiction, source-supported summary omission, and claims unanswerable from both contexts; keep controls separate from the positive summary-claim inventory used by later generation review.
- Run every proposition as two isolated trials, one against the complete locked transcript and one against the locked structured summary, using independently adjudicated `yes`, `no`, or `idk` gold answers.
- Reuse the strict 4C.1 answer contract and pure diagnostics while reporting 4C.3 source- and summary-context calibration separately across relevant dimensions.
- Add offline validation, tests, adjudication guidance, benchmark run documentation, and README runnable-command documentation for the new benchmark.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `qag-coverage-evaluation`: Extend the QAG calibration contract with fixed summary-derived proposition banks and paired-context alignment-question answering for milestone 4C.3.

## Impact

The change affects the QAG benchmark data and manifest, adds a milestone 4C.3 Inspect evaluation module, extends test coverage for bank validation and answering behavior, and updates milestone and benchmark documentation. It reuses the existing locked transcripts and structured summaries and introduces no external service, dependency, or public API change.
