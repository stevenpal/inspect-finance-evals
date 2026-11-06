# Design

## Context

Milestone 4C.1 already supplies the paired-context execution pattern, strict answer schema, pure response diagnostics, scorer audit record, and stratified reporting needed by 4C.3. Its benchmark loader and validation rules are intentionally specific to a 24-item source-derived bank, while its manifest and artifacts are frozen. Milestone 4C.3 must use the same canonical transcript and summary bytes without changing those 4C.1 artifacts.

The three structured summaries each contain four category entries but differ in factual density. Exact two-per-category selection would be artificial, while exhaustive clause decomposition would turn this calibration stage into a much larger claim-inventory exercise.

## Goals / Non-Goals

**Goals:**

- Preserve identical answering semantics and paired-trial behavior between 4C.1 and 4C.3.
- Keep 4C.3 benchmark identity, validation, and documentation independent from the frozen 4C.1 bank.
- Make the eight-positive/four-control composition and each control subtype mechanically visible and structurally validatable.
- Retain enough human annotation to audit every source and summary gold label.

**Non-Goals:**

- Exhaustively decompose every clause in each structured summary.
- Generate propositions, perform semantic matching, or score 4C.4 generation coverage.
- Produce an alignment score for arbitrary candidate summaries.
- Re-adjudicate or revise the frozen 4C.1 banks.

## Decisions

### Use a separate alignment benchmark manifest and banks

Create a versioned 4C.3 alignment benchmark directory with its own manifest, three 12-item banks, byte-identical copies of the three locked summaries, adjudication guide, and run documentation. Its manifest references the existing canonical transcripts and the benchmark-local locked-summary copies by path, ticker, fiscal period, and SHA-256 digest.

This keeps 4C.1 immutable, makes the derived 4C.3 benchmark data self-contained, and gives 4C.3 independent versioning. Adding 4C.3 records to the 4C.1 manifest was rejected because it would change the identity of an already published frozen benchmark. The summaries are deliberately copied byte-for-byte so a 4C.3 release remains reproducible even if another benchmark's directory layout changes; their digests prevent unnoticed divergence from the adjudicated bytes.

### Represent item purpose with one closed proposition-kind enum

Each item will use a `proposition_kind` enum with values equivalent to positive claim, contradiction control, source-omission control, and unanswerable control. Validation will require exactly eight positives, two contradictions, one source omission, and one unanswerable control per ticker.

A single enum makes mutually exclusive classification and later positive-inventory filtering explicit. Separate `is_control` and nullable subtype fields were rejected because they permit inconsistent combinations.

### Select representative positives with category coverage, not equal quotas

Human authors will choose exactly eight positive propositions per ticker. Every category must appear, but allocation can follow the factual density and diagnostic value of the locked summary. Items remain atomic and preserve company, period, units, comparisons, and forward-looking status where applicable.

This keeps the benchmark proportionate to the short summaries while providing a compact human inventory for later 4C.4 review. Exhaustive clause coverage and exact category balance were rejected because neither is necessary to calibrate answer behavior.

### Fix a diagnostic control composition

Each ticker bank will contain two altered summarized facts with `no/no` source-summary gold, one source-supported omitted fact with `yes/idk`, and one plausible unsupported fact with `idk/idk`. Together with eight positive summary claims, this fixes the summary distribution at 8 `yes`, 2 `no`, and 2 `idk`, while exercising every source label.

This distribution exposes all-`yes` behavior and the distinction between contradiction and omission without allowing controls to dominate. Controls remain explicitly excluded from the positive inventory supplied to future 4C.4 comparison.

### Share answer mechanics while keeping benchmark policy local

Extract or otherwise centralize the context-agnostic 4C.1 answer prompt, strict response schema, parsing/diagnostics, paired execution, and context-specific evaluation helpers so 4C.3 does not silently drift in semantics. Keep manifest loading, bank validation, benchmark IDs, aggregation dimensions, task registration, and documentation milestone-specific.

Copying the entire 4C.1 module was rejected because future corrections could diverge. Importing a new milestone directly from the 4C.1 task module was also rejected as avoidable milestone-to-milestone coupling; a small shared answering component provides a clearer boundary while preserving 4C.1 behavior through regression tests.

### Preserve one sample with two direct model calls

The 4C.3 task will contain 36 stably ordered samples. Its solver will make two fresh direct calls per sample, source first and summary second, using temperature zero and the strict answer schema. A complete epoch therefore makes 72 calls. Runtime failure in one trial is retained without erasing its paired trial.

The scorer will compare each valid answer only with its matching hidden gold label and retain prompts, raw and parsed responses, provider model identity, errors, diagnostics, context digests, annotations, and aggregation fields. Reporting adds `proposition_kind` to the ticker, category, materiality, and expected-answer views.

## Risks / Trade-offs

- **[Small positive inventory misses a useful summary claim]** -> Document that 4C.3 is representative calibration, retain human selection notes, and defer exhaustive-generation concerns to 4C.4.
- **[Shared-helper extraction regresses 4C.1]** -> Preserve its public task contract and run its existing contract, dataset, solver, scorer, and reporting tests alongside new 4C.3 tests.
- **[Control labels are debatable]** -> Require independent byte-local adjudication, source paragraph evidence, a non-empty annotation note, and exclusion of unresolved items before freezing.
- **[A separate manifest drifts from canonical contexts]** -> Reference canonical paths and digests and fail closed on any byte or ticker-period mismatch.
- **[Fixed 8/2/2 summary labels are not representative of real summaries]** -> Treat the bank as an answerer stress test and report per-label behavior; do not interpret its aggregate accuracy as an end-to-end alignment metric.

## Migration Plan

Add the shared answering component without changing 4C.1 externally observable behavior, then add and validate the separate 4C.3 benchmark and task. Run both milestones' focused test suites and offline benchmark validation before documenting the runnable entry point and execution commands in `README.md`. Rollback consists of removing the new 4C.3 task and benchmark while restoring any shared-helper extraction; no persisted user data or external API migration is involved.
