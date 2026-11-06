# Tasks

## 1. Generation Contract and Diagnostics

- [x] 1.1 Add the 4C.2 response schema, category and materiality definitions, fictional positive examples, bad-versus-good atomicity example, and source-only prompt builder in a new evaluation module; verify focused contract tests assert exact fields, enums, 16–24 items, explicit attribution guidance, and absence of real benchmark facts from examples.
- [x] 1.2 Implement pure response parsing and independent JSON, top-level shape, item shape, count, enum, and evidence-reference diagnostics with no repair or coercion; verify parameterized tests cover malformed JSON, extra fields, invalid values, duplicate and unavailable paragraphs, partial diagnostics, and valid responses.

## 2. Locked Dataset and Inspect Task

- [x] 2.1 Build one stable sample per AAPL, MSFT, and GOOG context by reusing the validated 4C.1 manifest and filtering the hidden comparison inventory to source-`yes` propositions; verify dataset tests cover stable order, locked source identities, complete numbered transcripts, control exclusion, and prompt non-leakage of summaries, banks, gold labels, and annotations.
- [x] 2.2 Implement the single-call generation solver, diagnostic-only scorer, and discoverable Inspect task with temperature zero, no task-level output-token cap, and a strict response schema; verify task tests retain the complete prompt, raw and parsed responses, runtime errors, model settings, ticker-period identity, component diagnostics, and no semantic coverage score.

## 3. Manual Review Support

- [x] 3.1 Add a 4C.2 review guide and review-record template beside the QAG benchmark documentation covering item support, evidence sufficiency, atomicity, fidelity, category, materiality, duplication, set breadth, prioritization, redundancy, and semantic inventory matches; verify documentation tests require source-`yes` comparison only and explicit treatment of ambiguous mappings without automatic adjudication.
- [x] 3.2 Update the milestone details with the runnable 4C.2 task, three-call epoch shape, strict output contract, sequential-run guidance, and interpretation boundary; verify documentation tests confirm that generation remains source-only and separate from question answering and aggregate coverage scoring.

## 4. Integrated Validation and Learning Run

- [x] 4.1 Run the focused 4C.2 tests, the existing 4C.1 regression suite, and the project test suite; verify all pass and the frozen 4C.1 manifest, banks, summaries, and digests remain unchanged.
- [x] 4.2 Run one sequential three-sample 4C.2 epoch for each selected candidate model, retain the Inspect logs, complete the manual review record, and document model configuration, structural failures, item- and set-level observations, inventory misses, and the limitation that one deterministic run does not measure stability.
