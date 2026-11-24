# Tasks

## 1. Locked Cases and Prompt Contract

- [ ] 1.1 Define the 12 stable 5C cases with six same-tool and six mixed-tool requests, balanced two-/three-fact coverage, unique request IDs, successful independent calls, exact values, evidence fields, source identities, and minimum call sets; verify dataset tests assert the complete distribution and stable order.
- [ ] 1.2 Build the initial retrieval-only prompt with all request IDs, natural stopping, grounding, exact unordered `results` shape, and no comparison or analysis instruction; verify prompt tests reject target leakage, worked calls, missing IDs, and provider response-schema configuration.
- [ ] 1.3 Validate that each case requires two or three distinct successful fixture calls and no call depends on another result; verify contract tests fail for collapsed profile-field requests, unavailable records, or dependent arguments.

## 2. Reused Tools and Bounded Solver

- [ ] 2.1 Reuse or extract the frozen 5B fixture and three retrieval tool contracts without changing 5B behavior; verify 5C tool-contract tests and the existing 5A/5B fixture/tool suites pass.
- [ ] 2.2 Implement the 5C automatic-choice loop with six executed-call and six tool-generation ceilings, natural first-no-call stopping, multi-call-message accounting, and one unconstrained tool-free exhaustion finalization; verify scripted solver tests cover sequential calls, batched calls, early stop, both ceilings, excess attempts, and absence of a response schema.
- [ ] 2.3 Preserve every generation, attempted and executed call, result, budget counter, stopping reason, forced-finalization flag, usage, timing, and runtime error in the trace; verify reconstruction tests can recover these fields from representative clean, recovered, batched, and exhausted trajectories.

## 3. Unordered Result and Evidence Scoring

- [ ] 3.1 Implement natural final-response parsing for the strict structural `results` contract without restricting request IDs or array length; verify parser tests cover valid reordering, empty and unexpected collections, malformed JSON, prose, extra fields, wrong types, and empty strings.
- [ ] 3.2 Implement sequence-preserving grouping and per-entry classification for missing, correct, wrong, swapped, unexpected, duplicate, conflicting, and unsupported results; verify scorer tests prove reordering invariance and prove duplicate IDs are never overwritten.
- [ ] 3.3 Implement required-result recall, returned-result precision, association correctness, per-request grounding, exact collection correctness, and deterministic empty-denominator details; verify unit tests cover omissions, extras, duplicates, swaps, coincidentally correct ungrounded values, and exact grounded collections.
- [ ] 3.4 Implement required-evidence recall, retrieved-evidence precision, complete evidence, identical-call duplication, beyond-minimum calls, per-call classification, and call efficiency without order dependence; verify unit tests cover relevant calls in different orders, unrelated successes, failed attempts, repeated calls, and broad profile payloads.
- [ ] 3.5 Implement task-complete, clean-completion, and recovered-completion composition; verify component tests distinguish clean success, successful recovery, inefficient completion, forced finalization, malformed final output, and incomplete evidence.

## 4. Inspect Task Integration and Documentation

- [ ] 4.1 Register an independently discoverable 5C Inspect task with deterministic generation settings where supported, one-connection guidance, finite task limits, component scores, and reconstruction metadata; verify task discovery and end-to-end fake-model tests pass without invoking 5A or 5B.
- [ ] 4.2 Update Milestone 5 documentation to state the retrieval-only scope, 12-case distribution, unordered result semantics, natural JSON policy, budgets, scorer definitions, and explicit exclusion of comparison/ranking; verify documentation contract tests locate every required command and policy statement.
- [ ] 4.3 Document a retained one-sample local smoke command followed by the full 12-case baseline command, including compatibility-versus-accuracy interpretation and log review; verify both commands parse with the installed Inspect CLI and the smoke command selects exactly one 5C sample.

## 5. Integrated Verification

- [ ] 5.1 Run the focused 5C deterministic test suite and the complete existing 5A/5B regression suites; verify all tests pass and no established task name, sample set, fixture contract, score, or stopping behavior changes.
- [ ] 5.2 Run the documented retained one-sample local-model smoke evaluation and inspect its trajectory for native multi-call compatibility, natural stopping, request/value association, and complete metadata; verify the retained log is recorded for review before attempting the full baseline.
