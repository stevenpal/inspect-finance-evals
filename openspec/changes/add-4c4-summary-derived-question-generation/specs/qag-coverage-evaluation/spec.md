# Spec Delta

## ADDED Requirements

### Requirement: Locked summary-only generation inputs
Milestone 4C.4 SHALL generate propositions separately from each digest-locked AAPL, MSFT, and GOOG structured summary used by 4C.3. The visible input SHALL contain target identity, fiscal period, instructions, fictional examples, and exactly one complete summary, but SHALL exclude transcripts, citations, banks, gold answers, and annotations.

#### Scenario: Generation prompt is assembled
- **WHEN** a 4C.4 generation sample executes
- **THEN** it contains one complete locked summary and no transcript, summary citations, human-authored proposition, control, gold answer, annotation, or inventory comparison

#### Scenario: Locked summary changes
- **WHEN** a summary no longer matches its recorded identity
- **THEN** validation fails before its generation sample executes

### Requirement: Summary-supported proposition inventory
The prompt SHALL request 4 through 12 declarative propositions and target approximately eight. Array cardinality SHALL NOT be encoded in the provider response schema. Every semantically valid proposition SHALL be established by the supplied summary; contradicted claims, omitted-source facts, outside knowledge, and unstated inferences are invalid for 4C.4.

#### Scenario: Supported inventory is returned
- **WHEN** a response contains 4 through 12 schema-valid items derived from the supplied summary
- **THEN** the post-generation count diagnostic passes and the inventory is eligible for semantic manual review

#### Scenario: Unsupported proposition is reviewed
- **WHEN** a proposition is not established by the supplied summary
- **THEN** it is marked invalid rather than treated as a diagnostic control

### Requirement: Minimal strict generation contract
The response SHALL be exactly one JSON object whose sole property is a `questions` array of unconstrained schema cardinality. Every item SHALL contain exactly a non-empty `proposition` and a `category` from the four established category keys; no materiality, evidence, rationale, identifier, or other property is part of the response contract.

#### Scenario: Exact response is returned
- **WHEN** a model returns an array whose items contain only valid propositions and category enums
- **THEN** JSON, exact-shape, and category-enum diagnostics pass independently of the returned count

#### Scenario: Extra or malformed content is returned
- **WHEN** a response contains prose, extra fields, an empty proposition, an invalid category, or a count outside 4 through 12
- **THEN** each applicable structural diagnostic fails without changing the response

### Requirement: Prompt-directed category breadth
The prompt SHALL direct the model to generate at least one proposition from each summary category without imposing equal category counts. Category coverage SHALL NOT be encoded as a fixed cross-item allocation in the response schema.

#### Scenario: All categories are represented
- **WHEN** a generated inventory contains at least one valid-enum item for every category
- **THEN** all four category-presence diagnostics and `all_categories_present` pass regardless of unequal category counts

#### Scenario: A category is absent
- **WHEN** no generated item names one established category
- **THEN** that category's presence diagnostic and `all_categories_present` fail while otherwise independent diagnostics remain available

### Requirement: Atomic standalone summary propositions
Every proposition SHALL be declarative, independently understandable, and limited to one factual claim or indivisible factual relationship. It SHALL preserve applicable company, period, entity, segment, units, currency, comparison basis, qualification, direction, relationship, and historical or forward-looking status from the summary.

#### Scenario: Standalone proposition is reviewed
- **WHEN** a proposition is read without adjacent items or the original summary
- **THEN** its complete factual meaning remains unambiguous without pronouns or hidden context

#### Scenario: Compound proposition is generated
- **WHEN** an item combines separable factual claims
- **THEN** manual review marks it non-atomic even if every component is summary-supported

### Requirement: Fictional examples teach the minimal contract
The generation prompt SHALL use only fictional examples to demonstrate the two item fields, explicit attribution, factual fidelity, and atomic decomposition without reproducing any locked summary or 4C.3 bank fact.

#### Scenario: Prompt examples are inspected
- **WHEN** a reviewer examines the prompt
- **THEN** its examples teach the required form without supplying a benchmark answer

### Requirement: Independent summary-generation diagnostics
The system SHALL retain the raw response and independently report JSON validity, exact top-level shape, exact item shape, actual proposition count, 4-through-12 count compliance, category-enum validity, four per-category presence values, and all-categories-present. It SHALL NOT repair, extract, discard, or coerce generated content.

#### Scenario: Partially valid response is diagnosed
- **WHEN** some properties remain checkable despite another structural failure
- **THEN** all independently available diagnostics and the unmodified response are retained

#### Scenario: Provider-assisted schema succeeds
- **WHEN** provider-assisted generation returns schema-valid JSON
- **THEN** local diagnostics still independently validate the retained response

### Requirement: Manual summary-generation review
The system SHALL expose each generated inventory for manual item review of summary support, atomicity, factual fidelity, category correctness, and duplication, plus set review of category breadth, redundancy, and recovery of material summary claims. Structural diagnostics SHALL NOT be presented as semantic quality scores.

#### Scenario: Reviewer assesses one inventory
- **WHEN** a generated response is reviewed
- **THEN** the complete summary, generated items, structural diagnostics, and review dimensions are available together

### Requirement: Positive 4C.3 inventory comparison boundary
Manual comparison SHALL use semantic facts rather than exact strings and SHALL include only the eight positive summary claims from each 4C.3 bank. Contradiction, source-omission, and unanswerable controls SHALL be excluded from expected generation targets.

#### Scenario: Generated recovery is inspected
- **WHEN** a reviewer compares an inventory with its 4C.3 reference
- **THEN** clear matches, misses, duplicates, and ambiguous mappings can be recorded without counting controls as expected claims

### Requirement: Complete 4C.4 audit record
For every sample, the system SHALL retain the complete prompt, raw and parsed response when available, locked summary identity, model settings, structural and category-presence diagnostics, hidden positive reference inventory, and manual-review dimensions needed to reconstruct and compare runs.

#### Scenario: Generation disagreement is investigated
- **WHEN** a reviewer inspects a retained 4C.4 sample
- **THEN** the exact input, output, model configuration, diagnostics, and ticker-period identity are available

### Requirement: Summary-generation calibration scope boundary
Milestone 4C.4 SHALL NOT answer generated propositions, expose the transcript or 4C.3 bank in the prompt, include controls as targets, modify frozen benchmark artifacts, automate semantic matching, emit an aggregate alignment score, or claim end-to-end QAG validity.

#### Scenario: Findings are documented
- **WHEN** 4C.4 results are summarized
- **THEN** conclusions remain limited to summary-derived proposition generation over the three locked summaries and recorded model configurations
