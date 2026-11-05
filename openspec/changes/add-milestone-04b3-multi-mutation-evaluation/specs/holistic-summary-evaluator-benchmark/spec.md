# Spec Delta

## MODIFIED Requirements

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

## ADDED Requirements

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
