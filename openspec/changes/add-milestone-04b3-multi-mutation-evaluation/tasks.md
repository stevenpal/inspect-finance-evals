# Tasks

## 1. Protocol-v2 rubric and version boundary

- [x] 1.1 Add focused evaluator-contract tests for the operational taxonomy, product/segment attribution precedence over numeric mismatch, other most-specific classification precedence, one classification per underlying defect, and contract-relative omission instructions; verify the tests fail against protocol v1 before implementing the new prompt.
- [x] 1.2 Introduce benchmark revision 2 and evaluator protocol revision 2 while preserving the three source-supported fixture files byte-for-byte and retaining revision-1 benchmark code and logs; verify version and digest tests distinguish the two revisions.
- [x] 1.3 Implement the repaired evaluator-facing rubric without changing the locked response fields or enum values; verify prompt snapshots use the allowed-error-types heading, contain the product/segment-versus-numeric boundary plus all other precedence and omission boundaries, and expose no hidden labels.
- [x] 1.4 Update evaluator and adjudication documentation to explain the operational boundaries, protocol incompatibility, and learning-oriented limitations; verify documented examples select the most-specific type and do not treat optional useful facts as omissions.

## 2. Re-adjudicated single-mutation controls

- [x] 2.1 Normalize revision-2 mutation metadata to ordered `hidden_labels` with stable mutation identities and control links while leaving source-supported cases unlabeled; verify loader and manifest tests enforce one label for every single-mutation case.
- [x] 2.2 Review all nine existing single mutations against the visible category contract and protocol-v2 rubric, revise any ambiguous fixture or label including the omission case, and record each adjudication rationale; verify every type still has exactly one natural isolated control and every fixture differs from its baseline only by the labeled mutation.
- [x] 2.3 Extend offline validation for mutation identities, source-supported partners, category requirements, claim presence or absence, evidence availability, and evaluator-input secrecy; verify all nine revision-2 controls load with network access disabled and no hidden field appears in prompts or targets.

## 3. Purposeful multi-mutation fixtures

- [x] 3.1 Define six multi-mutation combinations using only revision-2 isolated controls, covering two same-category cases, two cross-category cases, a conspicuous-plus-subtle case, a taxonomy-overlap case, and a same-category/different-type pairing; verify the manifest records all roles and exactly six cases.
- [x] 3.2 Author and adjudicate the six frozen candidate fixtures with at least two independent labels each, preferring two mutations per case; verify each candidate can be reconstructed from its baseline and labeled constituent mutations without overwrites or unexplained differences.
- [x] 3.3 Add fixture tests for valid control links, unique stable identities, available transcript evidence, independently localizable labels, role coverage, and offline loading; verify failures identify the specific case and label that violates the contract.
- [x] 3.4 Extend benchmark maintenance documentation with each combined case's learning question and constituent rationale; verify every multi label maps to a documented single control under the same protocol revision.

## 4. Claim-aware multi-error matching

- [ ] 4.1 Add matcher tests for maximum-cardinality one-to-one assignment, same-category/same-type collisions, present-claim containment ranking, omission evidence ranking, duplicate predictions, unmatched items, and deterministic ties; verify these tests expose revision 1's stable-first-match limitation.
- [ ] 4.2 Implement transparent claim-aware assignment using category-and-type eligibility, localization and evidence identity signals, and stable index tie-breaks; verify every result retains eligible edges, compared values, selected assignments, tie-break details, and unmatched errors and findings.
- [ ] 4.3 Preserve claim localization and evidence agreement as independent diagnostics rather than semantic truth gates; verify a strict assignment can coexist with a failed component diagnostic and remains fully auditable.
- [ ] 4.4 Extend precision, recall, F1, exact-set, final adjudicated precision, and malformed-response tests to multiple known errors; verify zero denominators and non-evaluable responses remain explicit and no match is fabricated.

## 5. Shared 18-case task and interaction reporting

- [ ] 5.1 Add the milestone 4B.3 task over exactly three clean, nine single-mutation, and six multi-mutation cases through one protocol-v2 prompt, schema, solver, scorer, and fixed generation configuration; verify dataset order, case counts, shared protocol identity, and hidden-label isolation.
- [ ] 5.2 Extend aggregate reporting to separate clean, single, and multi behavior while retaining per-type detection, localization, evidence, exact-set, and adjudication outputs; verify no composite summary-quality score is introduced.
- [ ] 5.3 Add constituent-control comparisons for all four detected-alone/detected-combined outcomes and label only detected-alone/missed-combined as a potential interaction pending adjudication; verify missed-alone/missed-combined is not attributed to interaction.
- [ ] 5.4 Document the sequential `gemma4:e4b`, temperature-zero, one-epoch command and the optional targeted sanity-run procedure; verify the full command discovers exactly eighteen cases and the documentation makes e2b, repeated epochs, and an intermediate full rerun optional.

## 6. Integrated verification and smoke execution

- [ ] 6.1 Run the complete automated test suite and strict OpenSpec validation, then inspect constructed samples and scorer metadata to verify revision-1 preservation, exactly eighteen revision-2 cases, shared evaluator invariants, and complete audit details.
- [ ] 6.2 Execute one complete sequential epoch over all eighteen unchanged revision-2 cases with `gemma4:e4b`, retain the evaluation log, and verify every case completed with its prompt, raw response, parsed response when valid, hidden labels, assignments, and component diagnostics.
- [ ] 6.3 Adjudicate every finding, unmatched label, taxonomy disagreement, localization mismatch, and evidence mismatch; publish a case-level smoke summary that separates rubric noise, isolated detection weakness, and potential multi-mutation interaction without claiming repeatability or reliable class rates.
