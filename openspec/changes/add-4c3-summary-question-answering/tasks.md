# Tasks

## 1. Shared Answering Contract

- [x] 1.1 Extract the context-agnostic prompt, strict response schema, parsing, and answer-diagnostic primitives into a shared QAG answering component while preserving the 4C.1 public task contract; verify the existing 4C.1 answerer-contract and Inspect-task tests pass unchanged.
- [x] 1.2 Share the paired isolated-trial and context-specific scoring mechanics without sharing milestone-specific benchmark policy; verify tests demonstrate fresh source and summary calls, hidden-gold isolation, retained one-sided runtime failures, and unchanged 4C.1 audit metadata.

## 2. Frozen 4C.3 Benchmark

- [x] 2.1 Create the versioned alignment-benchmark manifest and directory structure referencing the canonical AAPL, MSFT, and GOOG transcripts and locked summaries by ticker, fiscal period, path, and SHA-256 digest; verify offline loading fails on any missing file, digest change, or identity mismatch and leaves the 4C.1 manifest unchanged.
- [x] 2.2 Author and manually review eight atomic, summary-supported positive propositions for each ticker, covering all four categories with independently adjudicated source and summary labels; verify each bank contains exactly eight positive items with summary gold `yes`, non-empty valid source evidence, all categories, and documented annotation notes.
- [x] 2.3 Author and manually review two contradiction controls, one source-supported summary-omission control, and one both-context-unanswerable control per ticker; verify each 12-item bank has proposition-kind counts `8/2/1/1`, summary answer counts `8 yes/2 no/2 idk`, and all three source answers represented.
- [x] 2.4 Add the 4C.3 adjudication and freeze guide documenting byte-local labels, atomicity, control construction, positive-inventory filtering, stable IDs, versioning, and unresolved-item exclusion; verify it names all frozen artifacts and control semantics and the offline bank-validation tests pass.

## 3. Milestone 4C.3 Evaluation

- [ ] 3.1 Implement the milestone 4C.3 dataset loader with 36 stably ordered samples and two digest-locked contexts per sample; verify tests cover exact sample counts, IDs, metadata, canonical context reuse, proposition-kind classification, and prompt isolation.
- [ ] 3.2 Implement the registered 4C.3 Inspect task, paired solver, and scorer using temperature zero and the strict answer schema; verify task tests cover 72 calls per complete epoch, context-specific comparison, malformed-response diagnostics, runtime errors, and complete reconstruction metadata.
- [ ] 3.3 Implement separate source- and summary-context calibration reporting with counts, denominators, accuracy, confusion matrices, per-label recall, and strata for ticker, expected answer, category, materiality, and proposition kind; verify answer-collapse tests expose zero recall for unpredicted labels and no alignment or candidate-summary score is emitted.

## 4. Documentation and Integration Verification

- [ ] 4.1 Add a milestone 4C.3 section to `README.md` with task-discovery, one-sample smoke-test, and complete-run commands plus the 36-sample/72-call epoch, bank composition, execution guidance, reporting dimensions, and interpretation boundary; verify documentation tests find the registered task, runnable statements, and all stated contract values.
- [ ] 4.2 Add a 4C.3 smoke-run guide covering one-sample execution, sequential full runs, retained logs, and model/provider recording; verify every documented command resolves the task and uses the intended sample IDs and connection limits.
- [ ] 4.3 Run the focused 4C.1 and 4C.3 test suites plus strict OpenSpec validation, and verify the complete result demonstrates 4C.1 compatibility, frozen-context integrity, exact bank distributions, paired-trial isolation, and implementation readiness.
