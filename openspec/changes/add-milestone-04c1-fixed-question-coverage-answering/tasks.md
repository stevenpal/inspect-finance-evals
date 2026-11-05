# Tasks

## 1. Benchmark contract and frozen question banks

- [ ] 1.1 Define the versioned question-bank, baseline-expectation, sparse-override, and 4B-reference data contracts; add pure validators and tests for stable IDs, 24-to-36-item bank sizes, enum values, category and stratum counts, evidence references, reference integrity, and digest failures.
- [ ] 1.2 Author and manually review the AAPL material-question bank with reference answers, categories, strata, transcript evidence, and baseline-summary expected statuses; verify every item against the frozen transcript and run the bank validator tests.
- [ ] 1.3 Author and manually review the MSFT material-question bank with reference answers, categories, strata, transcript evidence, and baseline-summary expected statuses; verify every item against the frozen transcript and run the bank validator tests.
- [ ] 1.4 Author and manually review the GOOG material-question bank with reference answers, categories, strata, transcript evidence, and baseline-summary expected statuses; verify every item against the frozen transcript and run the bank validator tests.
- [ ] 1.5 Review every 4B v2 single- and multi-mutation diff against its transcript bank, add only the necessary question-status overrides with mutation links, and verify tests cover inherited expectations, changed outcomes, multi-mutation composition, and invalid or missing links.
- [ ] 1.6 Add an adjudication document recording the bank-construction method, human-review boundary, category and materiality distributions, debatable items, and versioning policy; verify every frozen bank and expectation artifact is represented.

## 2. Fixed-question evaluator contract

- [ ] 2.1 Define the focused coverage-answer instructions, representative support/contradiction/absence examples, provider response schema, and fixed generation settings; verify contract tests enforce exactly the three response fields and locked status-dependent forms.
- [ ] 2.2 Implement pure raw-response parsing and independent JSON, schema, absence-form, answer, and exact summary-evidence localization diagnostics; verify unit tests cover valid responses and every independently reportable failure without repair or data loss.
- [ ] 2.3 Implement expected-status comparison and audit metadata while keeping hidden category, materiality, evidence, expectations, and mutation data out of prompts; verify correctness, disagreement, non-evaluable, and leakage tests.

## 3. Inspect task and scorer

- [ ] 3.1 Construct one Inspect sample per candidate-question pair by resolving digest-locked 4B v2 candidates and the matching transcript bank; verify exact case-kind counts, expected total pair count, deterministic ordering, and rejection of changed candidate identities.
- [ ] 3.2 Implement the milestone 4C.1 task, single-question prompt, structured generation path, and component scorer; verify task-discovery and scorer tests preserve full visible inputs, raw and parsed outputs, identities, settings, expected-status provenance, and diagnostics.
- [ ] 3.3 Add stratified aggregation for answering accuracy, status confusion, adjudicated and predicted supported-question coverage, materiality, category, case kind, expected status, mutation overrides, and isolated-control links; verify tests retain counts and denominators and expose no composite summary-quality score.

## 4. Verification and initial experiment

- [ ] 4.1 Run the complete automated test suite and strict OpenSpec validation; verify both commands pass and the new task remains offline and reproducible.
- [ ] 4.2 Run one complete sequential epoch over all fixed candidate-question pairs with the designated local evaluator and frozen settings; verify every expected pair receives a retained result or an explicit runtime-error record.
- [ ] 4.3 Adjudicate every malformed response and expected-status disagreement, correct and re-freeze any confirmed benchmark defects, and document question-level plus stratified automatic and adjudicated findings without making end-to-end QAG or research-validity claims.
- [ ] 4.4 Update milestone documentation and runnable command examples with the final bank version, evaluator configuration, pair count, artifact locations, and interpretation of answering accuracy versus candidate coverage; verify the documented command and reported settings match the retained run.

## Workflow follow-up

- Archive the change after implementation, review, and the initial experiment are complete.
- Use the validated fixed-question answerer as the held-constant component when proposing milestone 4C.2 coverage-question generation.
