# Tasks

## 1. Benchmark contract and fixed contexts

- [x] 1.1 Replace the superseded open-question, reference-answer, baseline-vector, mutation-override, and 4B-candidate contracts with versioned closed-proposition, dual-gold-answer, and source/summary-reference contracts; verify pure validators cover stable IDs, answer enums, distributions, reference integrity, and digest failures.
- [x] 1.2 Lock one transcript and one manually reviewed source-supported structured summary for each AAPL, MSFT, and GOOG period; verify all six context digests and ticker-period links resolve offline.
- [x] 1.3 Update the adjudication guide with exact `yes`, `no`, and `idk` semantics, paired-context annotation instructions, control-question policy, human-review boundary, distributions, debatable items, and versioning rules; verify every frozen artifact is represented.

## 2. Closed source-derived question banks

- [x] 2.1 Rewrite and manually review the AAPL bank as atomic closed propositions with category, materiality, source evidence, `source_expected_answer`, and `summary_expected_answer`; verify every label against both locked contexts and run bank validation tests.
- [x] 2.2 Rewrite and manually review the MSFT bank as atomic closed propositions with category, materiality, source evidence, `source_expected_answer`, and `summary_expected_answer`; verify every label against both locked contexts and run bank validation tests.
- [x] 2.3 Rewrite and manually review the GOOG bank as atomic closed propositions with category, materiality, source evidence, `source_expected_answer`, and `summary_expected_answer`; verify every label against both locked contexts and run bank validation tests.
- [x] 2.4 Add reviewed contradicted propositions and unanswerable controls so all three expected answers are exercised without conflating `no` with absent evidence; verify tests reject an all-`yes` bank and report per-context label distributions.

## 3. Answerer contract and diagnostics

- [x] 3.1 Define fixed answering instructions, representative `yes`/`no`/`idk` boundary examples, the exact single-property provider schema, and fixed generation settings; verify contract tests accept only `{"answer":"yes|no|idk"}` with one concrete enum value and reject extra fields.
- [x] 3.2 Implement pure raw-response parsing and independent JSON, exact-schema, and enum diagnostics without repair or coercion; verify tests retain raw responses and cover valid answers plus every independently reportable malformed form.
- [x] 3.3 Implement context-specific expected-answer comparison and audit metadata while keeping both gold labels, evidence, category, materiality, and context identity hints out of prompts; verify correctness, disagreement, non-evaluable, and leakage tests.

## 4. Inspect task and calibration reporting

- [x] 4.1 Construct one deterministic Inspect sample per question, with isolated source and summary answering trials inside each sample; verify exact question count, two trials per question, stable ordering, no shared conversational state, and rejection of changed context identities.
- [x] 4.2 Implement the milestone 4C.1 task, one-context prompt path, structured generation, paired-trial execution, and component scorer; verify task-discovery and scorer tests preserve both prompts, raw and parsed outputs, identities, settings, gold provenance, runtime errors, and diagnostics.
- [x] 4.3 Add separate source- and summary-context accuracy, counts, denominators, confusion matrices, per-label recall, and ticker/category/materiality strata; verify tests expose answer collapse and emit no candidate-summary coverage, alignment, or composite quality score.
- [x] 4.4 Update milestone documentation and runnable command examples with the bank version, model configuration, question and trial counts, artifact locations, and bounded interpretation; verify documented commands and settings match the task.

## 5. Verification and initial calibration experiment

- [x] 5.1 Run the complete automated test suite and strict OpenSpec validation; verify both pass and the task remains offline and reproducible.
- [x] 5.2 Run one complete sequential epoch with the designated `ollama/gemma4:e2b` local evaluator over every question and both trials; verify each expected trial has a retained result or explicit runtime-error record. Larger-model runs are optional comparisons and are not required for milestone acceptance.
- [x] 5.3 Adjudicate every malformed response and gold-answer disagreement, correct and re-freeze confirmed benchmark defects, and document question-level plus stratified source/summary findings without making coverage, alignment, end-to-end QAG, or research-validity claims.

## Workflow follow-up

- Archive the change after implementation, human review, and the initial calibration experiment are complete.
- Use the measured answerer profile when designing 4C.2 through 4C.5 rather than assuming identical reliability across source and summary contexts.
