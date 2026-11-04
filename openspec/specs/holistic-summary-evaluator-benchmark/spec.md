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
The evaluator input SHALL include focused category definitions, the fixed error taxonomy, an explicit output contract with representative JSON examples, and instructions to inspect every factual claim and required category. It SHALL omit unrelated summary-generation constraints such as the candidate JSON Schema and word limit.

#### Scenario: Source-supported baseline is evaluated
- **WHEN** the evaluator prompt is assembled for a benchmark case
- **THEN** it contains the complete source and candidate needed for holistic review but no expected error count, mutation metadata, source-supported partner, adjudication result, or human-selected verification evidence

### Requirement: Fixed evaluator error taxonomy
The evaluator SHALL classify every alleged error as exactly one of `material_omission`, `incorrect_numeric_value`, `wrong_product_or_segment`, `wrong_company`, `historical_as_guidance`, `guidance_as_achieved`, `reversed_relationship`, `unsupported_causal_claim`, or `irrelevant_detail`.

#### Scenario: Canonical taxonomy meanings are applied
- **WHEN** the evaluator selects `material_omission`
- **THEN** it means required, decision-useful content for the named category is absent
- **WHEN** the evaluator selects `incorrect_numeric_value`
- **THEN** it means a stated amount, percentage, date, period, or other quantitative value conflicts with the transcript
- **WHEN** the evaluator selects `wrong_product_or_segment`
- **THEN** it means a result or attribute is assigned to the wrong product, service, or business segment
- **WHEN** the evaluator selects `wrong_company`
- **THEN** it means a claim about another company is presented as applying to the target company
- **WHEN** the evaluator selects `historical_as_guidance`
- **THEN** it means a historical or achieved result is presented as forward-looking guidance
- **WHEN** the evaluator selects `guidance_as_achieved`
- **THEN** it means guidance or an expectation is presented as an achieved result
- **WHEN** the evaluator selects `reversed_relationship`
- **THEN** it means a direction, comparison, cause/effect, increase/decrease, or other relationship is inverted
- **WHEN** the evaluator selects `unsupported_causal_claim`
- **THEN** it means the summary asserts causation that the transcript does not support
- **WHEN** the evaluator selects `irrelevant_detail`
- **THEN** it means content may be factually plausible but is not relevant to the required category or investor-focused summary

#### Scenario: Evaluator alleges an error
- **WHEN** the evaluator reports a finding
- **THEN** the finding uses one taxonomy value according to its canonical meaning without inventing or combining classifications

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
