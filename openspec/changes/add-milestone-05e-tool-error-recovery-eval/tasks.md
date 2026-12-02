# Tasks

## 1. Fixtures and tool outcomes

- [ ] 1.1 Add the versioned, ordered 5E cases and expected dispositions. Test that every delta-spec case is represented, request IDs are unique, and each expected value, limitation, or fallback has auditable fixture evidence.
- [ ] 1.2 Implement the frozen lookup, calculator, and scripted outcomes. Test pre-dispatch denial, tool-level errors, equivalent denied requests, same-fact fallback, warning and unit payloads, and per-sample transient reset.

## 2. Inspect task and scoring

- [ ] 2.1 Add the discoverable 5E task with native automatic choice, seeded argument-error histories, and bounded live calls and generations. Verify with scripted Inspect runs that seeded messages have matching call IDs, denied calls do not dispatch, and batch attempts and budget exhaustion are correctly recorded.
- [ ] 2.2 Score natural JSON, per-request grounding, and case-specific recovery. Test clean completion, correction, informed retry versus a same-batch duplicate, fallback, supported abstention, zero-denominator abstention with and without calculator exposure, qualification, unit mismatch, partial results, and missed live exposure.
- [ ] 2.3 Test that unsupported correct-looking numbers, premature abstention, malformed or absent output, repeated permanent failures, and diagnostic finalization receive distinct diagnostics.

## 3. Baseline integration

- [ ] 3.1 Document the case matrix, output contract, exposure reporting, and local Inspect baseline commands in Milestone-05-Details.md. Verify a documented seeded-history run reaches the model through the local provider and preserves model-visible feedback. Record provider compatibility failures separately.
- [ ] 3.2 Run the 5E baseline on the available documented configurations and verify case-level completion and exposure can be reconstructed from retained logs. Run the existing milestone regression tests to verify prior task contracts.
