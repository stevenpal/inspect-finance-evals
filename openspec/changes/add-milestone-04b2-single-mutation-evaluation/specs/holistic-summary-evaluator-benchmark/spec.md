# Spec Delta

## ADDED Requirements

### Requirement: Single-mutation benchmark cases
The system SHALL provide exactly nine manually adjudicated candidate variants, each derived from one frozen source-supported summary and containing exactly one natural, minimal mutation. The set SHALL contain exactly one case for each fixed evaluator error type.

#### Scenario: Initial single-mutation dataset loads offline
- **WHEN** the milestone 4B.2 task is constructed
- **THEN** it loads the three frozen source-supported summaries and nine single-mutation variants without generating, refreshing, or fetching benchmark content

#### Scenario: Error taxonomy coverage is checked
- **WHEN** the mutation manifest is validated
- **THEN** every fixed error type appears in exactly one single-mutation case and no case declares more than one mutation

### Requirement: Hidden adjudicated mutation labels
Each mutation SHALL retain a hidden label containing its source-supported partner, affected category, source-supported atomic claim, expected error type, and adjudicated transcript evidence paragraphs. Present-claim labels SHALL also contain the mutated atomic claim; omission labels SHALL represent its absence explicitly. Labels SHALL be available to scoring and review but omitted from evaluator input.

#### Scenario: Mutated candidate is evaluated
- **WHEN** the evaluator prompt is assembled for a mutation case
- **THEN** the prompt contains the complete transcript and mutated candidate but no source-supported partner, expected error count or type, affected claim label, mutation metadata, or adjudicated evidence

#### Scenario: Reviewer investigates a mutation
- **WHEN** a retained result is reviewed
- **THEN** the hidden label identifies the baseline, mutation, affected category and claims, expected type, and adjudicated evidence used by the automatic comparisons

### Requirement: Shared clean and mutation evaluation path
The system SHALL evaluate the three source-supported baselines and nine mutations through the same evaluator instructions, category definitions, taxonomy, examples, response schema, transcript formatting, solver, model settings, and scorer path. Only case content and hidden scoring metadata SHALL vary.

#### Scenario: Twelve-case comparison is constructed
- **WHEN** milestone 4B.2 constructs its dataset
- **THEN** the dataset contains exactly three source-supported cases and nine mutation cases processed by one evaluation path

#### Scenario: Evaluator-facing protocol changes
- **WHEN** an evaluator instruction, response contract, transcript representation, or generation setting changes
- **THEN** source-supported and mutated cases use the same new protocol revision and results from different revisions are not presented as directly comparable

### Requirement: Deterministic known-error matching
The system SHALL match evaluator findings to hidden known errors one-to-one. A strict known-error match SHALL require the expected category and expected error type; one finding SHALL NOT satisfy multiple known errors, and duplicate or unmatched findings SHALL remain visible.

#### Scenario: Expected category and type are reported
- **WHEN** one finding has the mutation's expected category and expected error type
- **THEN** that finding is a strict known-error match

#### Scenario: Finding uses the wrong category
- **WHEN** a finding has the expected type but a different category
- **THEN** it remains unmatched, contributing one unmatched prediction and leaving the known error unmatched

#### Scenario: Duplicate findings target one error
- **WHEN** multiple findings otherwise match one known error
- **THEN** at most one finding receives match credit and the remaining findings are reported as unmatched

### Requirement: Scalable error detection measurements
The system SHALL report matched errors, unmatched known errors, unmatched predictions, provisional known-error precision, strict error recall, F1, and exact error-set match from the one-to-one matches. Final error precision SHALL use adjudicated legitimate findings. Zero-denominator states SHALL remain not applicable rather than receive a misleading value.

#### Scenario: Mutation findings are scored
- **WHEN** schema-valid findings and one or more known errors are available
- **THEN** provisional known-error precision is matched findings divided by predictions, recall is matched known errors divided by known errors, F1 is their harmonic mean when defined, and exact match passes only when no known error or prediction is unmatched

#### Scenario: Findings have been adjudicated
- **WHEN** every evaluator finding has been reviewed for semantic legitimacy
- **THEN** final error precision is legitimate findings divided by all findings and remains distinct from provisional known-error precision

#### Scenario: Clean candidate has no findings
- **WHEN** a source-supported case has no known errors and the evaluator returns no findings
- **THEN** exact empty-set match and clean acceptance pass while error precision and recall are reported as not applicable

#### Scenario: Clean candidate has findings
- **WHEN** a source-supported case has no known errors and the evaluator returns findings
- **THEN** those findings remain visible as unmatched predictions pending adjudication and clean acceptance fails provisionally

### Requirement: Independent mutation-claim localization diagnostics
The system SHALL report claim localization separately from strict known-error matching. For present-claim mutations it SHALL retain whether `claim_text` satisfies the response contract and whether deterministic containment associates it with the labeled mutated atomic claim; omission cases SHALL use the locked null-claim form.

#### Scenario: Predicted text identifies part of the mutated claim
- **WHEN** a valid `claim_text` is contained by the labeled mutated claim or contains that complete claim
- **THEN** deterministic mutation-claim localization passes and the compared strings and rule are retained

#### Scenario: Localization heuristic does not match
- **WHEN** a finding has the expected category and type but its valid `claim_text` does not satisfy the containment rule
- **THEN** the strict known-error match remains independently reported while mutation-claim localization fails for review

#### Scenario: Material omission is localized
- **WHEN** the known error and finding are both `material_omission` in the expected category
- **THEN** localization uses the locked null-claim omission form and retains the labeled omitted claim for review

### Requirement: Independent mutation-evidence diagnostics
The system SHALL report evidence-reference validity independently from agreement with hidden adjudicated evidence. It SHALL retain predicted evidence, expected evidence, their overlap, and whether at least one expected paragraph was cited without treating non-annotated paragraphs as automatically semantically invalid.

#### Scenario: Finding cites expected evidence
- **WHEN** a matched finding cites at least one paragraph from the mutation's adjudicated evidence set
- **THEN** expected-evidence hit passes and the overlap is retained

#### Scenario: Finding cites a different available paragraph
- **WHEN** a finding cites an available paragraph outside the adjudicated evidence set
- **THEN** evidence-reference validity can pass while evidence agreement identifies the non-overlap for human review

### Requirement: Auditable automatic and adjudicated results
The system SHALL retain the prompt, raw and parsed response, hidden labels, matching assignments, component formulas, compared values, rule outcomes, unmatched findings, and adjudication state for every case. Automatic disagreement SHALL NOT be labeled a semantic evaluator failure without review.

#### Scenario: Reviewer diagnoses a failed component
- **WHEN** a matching, localization, or evidence diagnostic fails
- **THEN** the record exposes the expected value, predicted value, applied rule, and result needed to distinguish evaluator behavior from a deterministic-check limitation

#### Scenario: Unexpected finding is legitimate
- **WHEN** review confirms an unmatched finding identifies a real error not represented by the intentional mutation label
- **THEN** it is not adjudicated as a false positive and does not receive recall credit for the intentional mutation

### Requirement: Initial single-mutation smoke execution
The system SHALL document a complete one-epoch run of all twelve unchanged cases with the designated Gemma evaluator and fixed settings as the minimum milestone 4B.2 smoke test. It SHALL not claim multi-epoch repeatability or cross-model reliability from that run.

#### Scenario: Minimum smoke run completes
- **WHEN** all three source-supported and nine mutation cases run once with the documented Gemma configuration
- **THEN** per-case and aggregate detection, localization, evidence, clean-behavior, and audit outputs are available for adjudication
