# Tasks

## 1. Single-Mutation Benchmark Data

- [x] 1.1 Add manifest validation tests that require three unchanged source-supported cases, nine single-mutation cases, one case per fixed taxonomy value, valid source-supported-partner references, exactly one hidden label per mutation, and no network access; verify the focused tests fail before fixture implementation and pass afterward.
- [x] 1.2 Manually author and adjudicate nine natural, minimally different candidate fixtures under the versioned holistic benchmark, recording the affected category, source-supported claim, mutated claim or explicit omission, expected error type, and primary transcript evidence; verify each candidate differs from its source-supported partner only as required for its single labeled mutation.
- [x] 1.3 Extend the benchmark manifest and maintenance notes with explicit case kinds, source-supported-partner links, hidden labels, benchmark/protocol identity, and claim-and-evidence rationale; verify all paths resolve, all labeled paragraphs exist, all present mutated claims occur in their candidate category, and omission labels use the explicit absent form.

## 2. Matching and Layered Diagnostics

- [ ] 2.1 Add focused tests for deterministic one-to-one category-and-type matching, including correct matches, wrong categories, wrong types, duplicate predictions, unmatched known errors, unmatched predictions, deterministic assignments, and a multi-label shape that demonstrates the matcher can scale beyond one mutation; verify the tests fail before implementation and pass afterward.
- [ ] 2.2 Implement pure known-error matching plus provisional precision, strict recall, F1, and exact-set diagnostics with explicit not-applicable denominator states; verify focused tests assert both component values and retained formulas, assignments, expected values, predicted values, and unmatched items.
- [ ] 2.3 Add and implement focused claim-localization diagnostics for exact candidate-substring validity, bidirectional containment against present mutated claims, failed containment that does not erase a strict match, and null-claim omission handling; verify every result retains the compared strings and named rule.
- [ ] 2.4 Add and implement focused evidence diagnostics for available references, expected-evidence hits, overlap and non-overlap, and available but non-annotated paragraphs; verify structural validity remains independent from annotation agreement and no automatic diagnostic labels non-overlap as semantic invalidity.
- [ ] 2.5 Preserve final human-adjudicated precision as distinct from provisional known-error precision, including legitimate unexpected findings that receive no intended-mutation recall credit; verify tests and result metadata never silently classify unmatched findings as false positives.

## 3. Shared Twelve-Case Inspect Evaluation

- [ ] 3.1 Add task tests requiring exactly twelve samples in stable order—three source-supported and nine mutated—with one canonical prompt builder, evaluator instructions, taxonomy, examples, response schema, solver, generation settings, and scorer path; verify tests fail before extending the task and pass afterward.
- [ ] 3.2 Extend the milestone 4B task to load both case kinds through the shared evaluator path while keeping hidden labels scorer-only; verify every prompt contains its complete transcript and candidate and serialized evaluator-visible inputs contain no source-supported partner, expected count or type, affected-claim label, mutation metadata, or adjudicated evidence.
- [ ] 3.3 Extend scorer tests and implementation so clean cases retain 4B.1 diagnostics and empty-set behavior while mutation cases add matching, localization, evidence, and pending-adjudication details; verify malformed and schema-invalid responses remain independently diagnosable without fabricated matches.
- [ ] 3.4 Add aggregate and per-class reporting that keeps clean behavior separate from mutation detection and exposes provisional known-error precision, strict recall, F1, exact set match, localization, and evidence components without inventing one summary-quality score; verify zero-denominator cases remain explicitly not applicable.

## 4. Runbook and Integration Verification

- [ ] 4.1 Document focused offline tests, task discovery, the fixed sequential one-epoch Gemma command over all twelve cases, expected runtime-sensitive scope, retained-log review, and the adjudication procedure; verify the documented offline test and discovery commands run as written.
- [ ] 4.2 Document that prompt or protocol changes require rerunning clean and mutated cases under a new shared revision, and that three-epoch repeatability and Qwen runs are follow-up experiments rather than implementation gates; verify the guidance does not claim reliability from the initial smoke run.
- [ ] 4.3 Run the complete automated test suite and strict OpenSpec validation, then inspect the constructed dataset and score metadata to confirm exactly twelve cases, nine hidden single-mutation labels, unchanged evaluator-facing response contract, shared protocol identity, and complete audit details.
