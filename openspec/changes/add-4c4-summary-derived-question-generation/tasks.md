# Tasks

## 1. Generation Contract and Diagnostics

- [x] 1.1 Add the 4C.4 two-field response schema without array-cardinality keywords, four-category definitions, fictional examples, atomic-decomposition guidance, and summary-only prompt builder in a new evaluation module; verify focused contract tests assert the prompt's 4-12 range and eight-item target, exact schema fields, category enum, at-least-one-per-category instruction, and absence of benchmark facts.
- [x] 1.2 Implement pure response parsing and independent JSON, top-level shape, item shape, actual-count, count-range, category-enum, category-count, four per-category-presence, and all-categories-present diagnostics with no repair or coercion; verify parameterized tests cover malformed JSON, extra fields, out-of-range counts, invalid and missing categories, partial diagnostics, unequal valid category counts, and fully valid responses.

## 2. Locked Dataset and Inspect Task

- [x] 2.1 Build one stable sample per AAPL, MSFT, and GOOG by reusing the validated 4C.3 manifest, summary identities, and positive-only hidden reference inventory; verify dataset tests cover stable order, fail-closed identity checks, complete category text, control exclusion, and prompt non-leakage of transcripts, citations, banks, gold labels, annotations, and hidden references.
- [x] 2.2 Implement the single-call generation solver, component-diagnostic scorer, and discoverable Inspect task with temperature zero, no task-level output-token cap, and the strict response schema; verify task tests retain prompt, raw and parsed outputs, runtime errors, model settings, ticker-period identity, summary identity, hidden positive inventory, diagnostics, and no semantic or alignment score.

## 3. Manual Review and Run Documentation

- [x] 3.1 Add a 4C.4 review guide and review-record template beside the alignment benchmark documentation, covering item support, atomicity, fidelity, category correctness, duplication, set breadth, redundancy, positive-inventory matches, misses, unmatched valid claims, and ambiguous mappings; verify documentation tests require exclusion of all 4C.3 controls and distinguish structural diagnostics from manual judgments.
- [x] 3.2 Update the milestone details and README with the runnable 4C.4 task, three-call epoch shape, 4-12 minimal contract, category-presence diagnostics, sequential commands for `ollama/gemma4:e2b` and `ollama/gemma4:e4b`, retained-log locations, and interpretation boundary; verify documentation tests assert summary-only generation and the absence of answering or aggregate alignment scoring.

## 4. Integrated Validation and Learning Run

- [x] 4.1 Run the focused 4C.4 tests, relevant 4C.2 and 4C.3 regression suites, strict OpenSpec validation, and the project test suite; verify all pass and the frozen 4C.3 manifest, summaries, banks, and digests remain unchanged.
- [x] 4.2 Run one e2b smoke sample and one sequential three-summary epoch for each of `ollama/gemma4:e2b` and `ollama/gemma4:e4b`; retain the Inspect logs, complete the six-inventory manual review record, and document structural compliance, category breadth, item- and set-level observations, positive-inventory recovery, model differences, and the limitation that one deterministic epoch does not measure stability.
