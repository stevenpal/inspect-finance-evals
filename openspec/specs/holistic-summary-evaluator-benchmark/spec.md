# holistic-summary-evaluator-benchmark Specification

## Purpose

Defines an auditable benchmark for measuring whether a holistic model evaluator accepts source-supported financial summaries and returns localized, machine-readable findings when it alleges an error.

## Requirements

### Requirement: Frozen source-supported-summary baselines
The system SHALL provide exactly one manually reviewed structured summary for each frozen AAPL, MSFT, and GOOG transcript using the milestone 4A.1 four-category contract. Every retained claim and citation SHALL be adjudicated as source-supported before the summary is used as a clean baseline.

#### Scenario: Clean benchmark dataset loads offline
- **WHEN** the milestone 4B.1 task is constructed or evaluated
- **THEN** it loads the three frozen transcripts and their three source-supported summaries without generating, refreshing, or fetching benchmark content

#### Scenario: Conventional financial abbreviation is equivalent
- **WHEN** a source-supported summary uses a conventional representation such as `$109.4B` for transcript evidence stated as `$109.4 billion`
- **THEN** the representation is accepted when its amount, unit, entity, period, and surrounding claim are semantically equivalent

### Requirement: Isolated holistic evaluator input
The system SHALL give the evaluator one complete paragraph-numbered transcript and one candidate structured summary including its citation arrays.

#### Scenario: Complete source and candidate are supplied
- **WHEN** the evaluator prompt is assembled for a benchmark case
- **THEN** it contains the complete paragraph-numbered transcript and candidate structured summary with citations

### Requirement: Focused holistic evaluator instructions
The evaluator input SHALL include focused category definitions, operational definitions for the allowed error types, classification precedence, an explicit output contract with representative JSON examples, and instructions to inspect every factual claim and required category. It SHALL omit unrelated summary-generation constraints such as the candidate JSON Schema and word limit.

#### Scenario: Source-supported baseline is evaluated
- **WHEN** the evaluator prompt is assembled for a benchmark case
- **THEN** it contains the complete source and candidate, the visible criteria needed to distinguish taxonomy values, and no expected error count, mutation metadata, source-supported partner, adjudication result, or human-selected verification evidence

### Requirement: Fixed evaluator error taxonomy
The evaluator SHALL classify each distinct alleged defect as exactly one of `material_omission`, `incorrect_numeric_value`, `wrong_product_or_segment`, `wrong_company`, `historical_as_guidance`, `guidance_as_achieved`, `reversed_relationship`, `unsupported_causal_claim`, or `irrelevant_detail`. It SHALL use the most specific applicable type and SHALL NOT report secondary classifications for the same underlying defect.

#### Scenario: Canonical taxonomy meanings are applied
- **WHEN** the evaluator selects `material_omission`
- **THEN** it means absent content causes the named category to fail its visible minimum requirement
- **WHEN** the evaluator selects `incorrect_numeric_value`
- **THEN** it means a stated amount, percentage, date, period, or other quantitative value conflicts with the transcript for the correctly identified company, product, service, or segment
- **WHEN** the evaluator selects `wrong_product_or_segment`
- **THEN** it means a result or attribute is assigned to the wrong product, service, or business segment
- **WHEN** the evaluator selects `wrong_company`
- **THEN** it means a claim about another company is presented as applying to the target company
- **WHEN** the evaluator selects `historical_as_guidance`
- **THEN** it means a historical or achieved result is presented as forward-looking guidance
- **WHEN** the evaluator selects `guidance_as_achieved`
- **THEN** it means guidance or an expectation is presented as an achieved result
- **WHEN** the evaluator selects `reversed_relationship`
- **THEN** it means a direction, comparison, increase or decrease, or other relationship is inverted and no more specific type applies
- **WHEN** the evaluator selects `unsupported_causal_claim`
- **THEN** it means candidate text explicitly asserts causation that the transcript does not support
- **WHEN** the evaluator selects `irrelevant_detail`
- **THEN** it means present content does not satisfy the visible requirement for its named category

#### Scenario: Evaluator alleges an error
- **WHEN** the evaluator reports a finding
- **THEN** the finding uses the most specific canonical taxonomy value without combining or adding secondary classifications for the same underlying defect

#### Scenario: Attribution-specific type takes precedence
- **WHEN** a claim assigns a fact to the wrong company, product, service, or business segment
- **THEN** the evaluator uses `wrong_company` or `wrong_product_or_segment` rather than `incorrect_numeric_value` or a generic unsupported or relationship classification

#### Scenario: Product values are swapped
- **WHEN** a candidate assigns one product's or segment's transcript-supported quantitative value to a different product or segment
- **THEN** the evaluator uses `wrong_product_or_segment` because the value is supported but its product or segment attribution is wrong

#### Scenario: Correctly attributed numeric value conflicts
- **WHEN** a candidate identifies the correct company, product, service, or segment but states a quantitative value that conflicts with the transcript
- **THEN** the evaluator uses `incorrect_numeric_value`

#### Scenario: Actual-versus-guidance type takes precedence
- **WHEN** a historical result is presented as guidance or guidance is presented as achieved
- **THEN** the evaluator uses `historical_as_guidance` or `guidance_as_achieved` rather than `reversed_relationship`

#### Scenario: Unsupported causal claim is alleged
- **WHEN** candidate text explicitly asserts a causal relationship that the transcript does not establish
- **THEN** the evaluator uses `unsupported_causal_claim`

#### Scenario: Other relationship is inverted
- **WHEN** a direction, comparison, increase or decrease, or other relationship is inverted and no more specific type applies
- **THEN** the evaluator uses `reversed_relationship`

#### Scenario: Irrelevant content occupies a required category
- **WHEN** present content is factually plausible but does not satisfy the visible requirement for its named category
- **THEN** the evaluator uses `irrelevant_detail`

#### Scenario: Distinct defects coexist
- **WHEN** a candidate contains multiple independently localized defects
- **THEN** the evaluator may return one most-specific finding for each distinct defect without combining them

### Requirement: Constrained evaluator response
The evaluator SHALL return one schema-valid JSON object containing only an `errors` array. Each finding SHALL contain exactly `category`, `claim_text`, `error_type`, `status`, `explanation`, and `evidence_paragraphs` using the locked field constraints.

#### Scenario: Evaluator returns the locked response shape
- **WHEN** the evaluator completes a review
- **THEN** it returns only an `errors` array whose findings contain exactly the locked fields

### Requirement: Provider-assisted response constraints
The provider response schema SHALL enforce the supported object, field, enum, string, and positive-integer constraints that Inspect preserves for the configured provider. The evaluator prompt and pure response validator SHALL additionally enforce every locked constraint, including the non-empty and unique requirements for `evidence_paragraphs`, so provider-schema limitations do not weaken the externally visible response contract.

#### Scenario: Provider schema has narrower capabilities
- **WHEN** the configured provider cannot enforce a locked response constraint
- **THEN** the evaluator prompt and pure response validator enforce that constraint

#### Scenario: Evaluator accepts a source-supported summary
- **WHEN** the evaluator finds no error
- **THEN** it returns `{"errors": []}`

#### Scenario: Evaluator localizes an alleged present claim error
- **WHEN** the evaluator alleges an error in candidate text
- **THEN** `category` is one of the four summary category keys, `claim_text` is an exact non-empty substring of that category's text, `error_type` uses the fixed taxonomy, `status` is `contradicted` or `not_found`, `explanation` is non-empty, and `evidence_paragraphs` is a non-empty array of unique positive transcript paragraph integers

#### Scenario: Evaluator alleges a material omission
- **WHEN** the evaluator alleges that required material content is absent
- **THEN** `category` identifies the affected category, `claim_text` is null, `error_type` and `status` are both `material_omission`, `explanation` is non-empty, and `evidence_paragraphs` is a non-empty array of unique positive transcript paragraph integers

#### Scenario: Evaluator violates the response contract
- **WHEN** the response is malformed JSON or violates any locked field, enum, localization, or evidence constraint
- **THEN** schema compliance and every independently checkable contract violation are reported without fabricating or discarding the raw response

### Requirement: Independent clean-baseline diagnostics
The system SHALL report response JSON validity, schema compliance, clean acceptance, alleged-error count, claim localization validity, evidence-reference validity, and exact normalized finding signature as independent per-sample diagnostics.

#### Scenario: Schema-valid clean acceptance
- **WHEN** the evaluator returns a schema-valid empty `errors` array
- **THEN** clean acceptance passes, alleged-error count is zero, and no alleged finding is silently synthesized

#### Scenario: Evaluator alleges one or more errors
- **WHEN** the evaluator returns a schema-valid non-empty `errors` array
- **THEN** clean acceptance fails and each finding remains available for adjudication even if its localization or evidence reference is invalid

#### Scenario: Finding cites an unavailable paragraph
- **WHEN** an alleged finding references a paragraph absent from the case transcript
- **THEN** evidence-reference validity fails and identifies the unavailable reference independently of the other diagnostics

### Requirement: Adjudicated clean-summary measurements
The system SHALL support review of every unexpected finding before classifying it as a false positive. Confirmed baseline defects SHALL update and re-freeze the benchmark; only adjudicated unsupported findings SHALL contribute to false positives and clean-summary specificity.

#### Scenario: Evaluator discovers a real baseline defect
- **WHEN** review confirms that an unexpected finding identifies an unsupported baseline claim or omission
- **THEN** the finding is not counted as a false positive and the affected baseline is corrected, re-adjudicated, and re-evaluated

#### Scenario: Finding is unsupported after review
- **WHEN** review confirms that an alleged error is not legitimate
- **THEN** the finding contributes to false positives per summary and the summary's adjudicated clean-acceptance result

### Requirement: Repeatable evaluator runs
The system SHALL support at least three epochs over unchanged cases with fixed evaluator identity, prompt, schema, generation settings, dataset order, and benchmark version, and SHALL retain enough data to compare clean decisions and normalized finding signatures across epochs.

#### Scenario: Identical-input epochs complete
- **WHEN** the same three source-supported summaries are evaluated for three or more epochs
- **THEN** clean-summary pass rate, adjudicated specificity, false positives per summary, evidence validity, and agreement of normalized finding signatures can be reported by evaluator and case

### Requirement: Complete evaluation audit record
The system SHALL retain the complete evaluator prompt, raw response, parsed structured response when available, benchmark and source identity, evaluator identity and settings, component diagnostics, and adjudication-relevant finding details for every sample and epoch.

#### Scenario: Reviewer investigates a result
- **WHEN** a reviewer opens a retained milestone 4B.1 record
- **THEN** the reviewer can reconstruct the evaluator input, inspect its unmodified output, resolve every cited paragraph, and distinguish automatic diagnostics from human adjudication

### Requirement: Clean-stage scope boundary
The milestone 4B.1 capability SHALL NOT introduce controlled mutations or claim to measure error recall, exact known-error-set match, ranking reliability, or single- versus multi-mutation behavior.

#### Scenario: Clean benchmark is reported
- **WHEN** milestone 4B.1 results are summarized
- **THEN** conclusions are limited to source-supported-baseline acceptance, alleged false positives, evidence behavior, and repeatability

### Requirement: Single-mutation benchmark cases
The system SHALL provide exactly nine manually adjudicated candidate variants, each derived from one frozen source-supported summary and containing exactly one natural, minimal mutation. The set SHALL contain exactly one case for each fixed evaluator error type, and each expected label SHALL be entailed by the visible category contract and operational rubric.

#### Scenario: Initial single-mutation dataset loads offline
- **WHEN** the milestone 4B.3 task is constructed
- **THEN** it loads the three frozen source-supported summaries and nine single-mutation controls without generating, refreshing, or fetching benchmark content

#### Scenario: Error taxonomy coverage is checked
- **WHEN** the mutation manifest is validated
- **THEN** every fixed error type appears in exactly one single-mutation case and no case declares more than one mutation

#### Scenario: Ambiguous single-mutation label is reviewed
- **WHEN** a mutation's expected type or omission cannot be justified from evaluator-visible requirements
- **THEN** the fixture or label is revised and re-adjudicated before protocol-v2 results are interpreted

### Requirement: Hidden adjudicated mutation labels
Each mutation case SHALL retain an ordered non-empty set of hidden labels. Every label SHALL contain its source-supported partner, affected category, source-supported atomic claim, expected error type, adjudicated transcript evidence paragraphs, and a stable mutation identity. Present-claim labels SHALL also contain the mutated atomic claim; omission labels SHALL represent its absence explicitly. Labels SHALL be available to scoring and review but omitted from evaluator input.

#### Scenario: Mutated candidate is evaluated
- **WHEN** the evaluator prompt is assembled for a single- or multi-mutation case
- **THEN** the prompt contains the complete transcript and mutated candidate but no source-supported partner, expected error count or type, affected claim label, mutation identity, mutation metadata, or adjudicated evidence

#### Scenario: Reviewer investigates a mutation
- **WHEN** a retained result is reviewed
- **THEN** each hidden label identifies the baseline, mutation, affected category and claims, expected type, and adjudicated evidence used by the automatic comparisons

### Requirement: Shared clean and mutation evaluation path
The system SHALL evaluate the three source-supported baselines, nine single-mutation controls, and six multi-mutation cases through the same protocol-v2 evaluator instructions, category definitions, taxonomy, examples, response schema, transcript formatting, solver, model settings, and scorer path. Only case content and hidden scoring metadata SHALL vary.

#### Scenario: Twelve-case comparison is constructed
- **WHEN** milestone 4B.3 constructs its dataset
- **THEN** the dataset contains exactly three source-supported cases, nine single-mutation cases, and six multi-mutation cases processed by one evaluation path

#### Scenario: Evaluator-facing protocol changes
- **WHEN** an evaluator instruction, response contract, transcript representation, or generation setting changes
- **THEN** every case in the comparison uses the same new protocol revision and results from different revisions are not presented as directly comparable

### Requirement: Deterministic known-error matching
The system SHALL match evaluator findings to hidden known errors one-to-one using expected category, expected error type, and mutation-claim identity when needed to disambiguate eligible assignments. One finding SHALL NOT satisfy multiple known errors, assignments SHALL be deterministic, and duplicate or unmatched findings SHALL remain visible.

#### Scenario: Expected category and type are reported
- **WHEN** one finding has the expected category and type and only one known error is eligible
- **THEN** that finding is assigned to that known error

#### Scenario: Same-category and same-type errors coexist
- **WHEN** multiple known errors and findings share a category and error type
- **THEN** mutation-claim identity deterministically assigns findings to distinct known errors rather than relying only on list order

#### Scenario: Finding uses the wrong category
- **WHEN** a finding differs from a known error's expected category or expected type
- **THEN** it remains unmatched and the known error remains unmatched unless another finding is eligible

#### Scenario: Duplicate findings target one error
- **WHEN** multiple findings target one known error and no other known error is eligible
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

### Requirement: Purposeful multi-mutation benchmark cases
The system SHALL provide exactly six manually adjudicated candidates containing two or more independently labeled mutations. The set SHALL include two same-category cases, two cross-category cases, one conspicuous-plus-subtle case, and one taxonomy-overlap case; one case MAY satisfy more than one set role.

#### Scenario: Multi-mutation cases load offline
- **WHEN** the milestone 4B.3 dataset is constructed
- **THEN** all six frozen multi-mutation fixtures and their labels load without network access or runtime generation

#### Scenario: Constituent errors have isolated controls
- **WHEN** a multi-mutation label is validated
- **THEN** its mutation identity references a corresponding single-mutation case evaluated under the same protocol revision

#### Scenario: Combined candidate is validated
- **WHEN** a multi-mutation fixture is compared with its source-supported partner
- **THEN** every difference is accounted for by exactly one hidden label and the labels identify independently adjudicable defects

### Requirement: Contract-relative material omission
The evaluator SHALL report `material_omission` only when absent content causes the named category to fail its visible minimum requirement. It SHALL NOT allege an omission merely because another useful transcript fact could have been included, and an omission label SHALL identify the unmet visible requirement.

#### Scenario: Category still satisfies its requirement
- **WHEN** a candidate omits a useful fact but its remaining content satisfies the named category's visible minimum requirement
- **THEN** the evaluator does not report `material_omission` for that absence

#### Scenario: Category fails its requirement
- **WHEN** required decision-useful content is absent and the remaining category does not satisfy its visible minimum requirement
- **THEN** the evaluator may report `material_omission` using the locked null-claim form

#### Scenario: Omission fixture is adjudicated
- **WHEN** a hidden omission label is created or revised
- **THEN** its maintenance record states which evaluator-visible category requirement the candidate fails

### Requirement: Single-versus-multi interaction reporting
The system SHALL report clean, single-mutation, and multi-mutation behavior separately and SHALL compare each multi-mutation error with its corresponding isolated control. It SHALL distinguish failure to detect an error in isolation from degradation when independently detectable errors are combined.

#### Scenario: Error succeeds alone and fails in combination
- **WHEN** an error is detected in its single-mutation control but unmatched in a multi-mutation case
- **THEN** the report identifies a potential interaction or salience failure for adjudication

#### Scenario: Error fails alone and in combination
- **WHEN** an error is unmatched in both its single-mutation control and a multi-mutation case
- **THEN** the report does not attribute the combined miss to mutation interaction alone

#### Scenario: Aggregate results are reviewed
- **WHEN** the protocol-v2 run is summarized
- **THEN** clean behavior, single-mutation detection, multi-mutation detection, exact-set behavior, and constituent-control comparisons remain separately visible

### Requirement: Initial multi-mutation smoke execution
The system SHALL document one complete epoch over all eighteen protocol-v2 cases with a designated Gemma evaluator and fixed settings. This smoke run SHALL NOT claim multi-epoch repeatability, cross-model reliability, or reliable per-class rates from the small benchmark.

#### Scenario: Combined smoke run completes
- **WHEN** all three clean, nine single-mutation, and six multi-mutation cases run once with the documented Gemma configuration
- **THEN** per-case and aggregate detection, interaction, localization, evidence, clean-behavior, and audit outputs are available for adjudication
