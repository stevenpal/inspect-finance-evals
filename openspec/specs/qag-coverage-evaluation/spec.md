# qag-coverage-evaluation Specification

## Purpose

Defines an auditable benchmark for calibrating closed-question QAG answering separately over fixed source transcripts and fixed structured summaries before the answerer is used in generated or end-to-end QAG.

## Requirements

### Requirement: Frozen source-derived assessment banks
The system SHALL provide one versioned, manually reviewed bank of closed-ended propositions for each AAPL, MSFT, and GOOG transcript. Each item SHALL have a stable identity, source-derived proposition, category, materiality stratum, non-empty source evidence, and separate hidden source-context and summary-context gold answers.

#### Scenario: Assessment banks load offline
- **WHEN** milestone 4C.1 is constructed or evaluated
- **THEN** all questions, contexts, annotations, and expectations load locally without generation, refresh, or network acquisition

#### Scenario: Dual-context expectations are inspected
- **WHEN** a reviewed question is loaded
- **THEN** its source and summary gold answers are independently available to scoring but absent from visible evaluator input

### Requirement: Closed answer semantics
Every gold and predicted answer SHALL be exactly `yes`, `no`, or `idk`. `yes` means the supplied context supports the proposition, `no` means the context contains enough information to contradict it, and `idk` means the context neither supports nor contradicts it.

#### Scenario: Proposition is supported
- **WHEN** the supplied context establishes the proposition
- **THEN** the correct answer is `yes`

#### Scenario: Proposition is contradicted
- **WHEN** the supplied context establishes information incompatible with the proposition
- **THEN** the correct answer is `no`

#### Scenario: Context is insufficient
- **WHEN** the supplied context neither supports nor contradicts the proposition
- **THEN** the correct answer is `idk`

### Requirement: Balanced diagnostic question design
Each bank SHALL contain reviewed supported propositions, contradicted propositions, and deliberately unanswerable controls. It SHALL represent consolidated performance, material products or segments, outlook, and risks or uncertainties across `critical`, `important`, and `optional` strata.

#### Scenario: Yes-answer bias is tested
- **WHEN** a model answers every question `yes`
- **THEN** contradicted and unanswerable controls produce observable failures

#### Scenario: Distribution is reviewed
- **WHEN** a bank is loaded
- **THEN** counts by source gold answer, summary gold answer, category, and materiality are available

### Requirement: One sample with two context trials
The system SHALL represent each question as one benchmark sample. That sample SHALL execute one independent source trial using the complete transcript and one independent summary trial using the matching locked summary, with no conversational state or output shared between trials.

#### Scenario: Question sample is executed
- **WHEN** one question sample runs
- **THEN** it produces one source-context response and one summary-context response for separate scoring

#### Scenario: Trial context is isolated
- **WHEN** either trial prompt is assembled
- **THEN** it contains the common instructions, the fixed proposition, and exactly one context

### Requirement: Hidden gold and annotation boundary
The evaluator SHALL NOT receive either gold answer, reference answers used during authoring, transcript evidence annotations, category, materiality, context identity hints, or downstream comparison results.

#### Scenario: Visible prompt is inspected
- **WHEN** a source or summary trial prompt is retained
- **THEN** it contains no hidden expectation or adjudication field

### Requirement: Locked structured answer response
Each trial SHALL request one JSON object containing exactly the property `answer`, whose value is the enum `yes`, `no`, or `idk`. No explanation, evidence, confidence, or additional property is part of the response contract.

#### Scenario: Valid answer is returned
- **WHEN** the evaluator returns `{"answer":"yes"}`, `{"answer":"no"}`, or `{"answer":"idk"}`
- **THEN** JSON, schema, and answer-enum validation pass

#### Scenario: Extra output field is returned
- **WHEN** the evaluator includes any property other than `answer`
- **THEN** schema validation fails without silently removing the property

### Requirement: Pure response diagnostics
The system SHALL retain the raw response and independently report JSON validity, exact schema compliance, and answer-enum validity. It SHALL NOT repair malformed JSON, coerce labels, extract an answer from prose, or discard independently checkable failures.

#### Scenario: Response is malformed
- **WHEN** a trial response is invalid JSON or violates the locked schema
- **THEN** the unmodified raw response and all independently available diagnostics are retained

### Requirement: Context-specific answer correctness
For each schema-valid trial, the system SHALL compare the predicted answer only with the adjudicated gold answer for that trial's context. It SHALL preserve expected and predicted values and SHALL treat malformed responses as non-evaluable rather than correct.

#### Scenario: Source prediction is scored
- **WHEN** a source trial returns a schema-valid answer
- **THEN** it is compared with `source_expected_answer`

#### Scenario: Summary prediction is scored
- **WHEN** a summary trial returns a schema-valid answer
- **THEN** it is compared with `summary_expected_answer`

### Requirement: Locked source and summary identities
Each bank SHALL reference one digest-locked transcript and one digest-locked manually reviewed structured summary for the same company and period. Validation SHALL fail before interpretation when either referenced context changes.

#### Scenario: Context bytes change
- **WHEN** a referenced transcript or summary no longer matches its locked identity
- **THEN** benchmark validation fails before evaluator results are scored

### Requirement: Stratified calibration reporting
The system SHALL report source- and summary-context accuracy separately, with counts, denominators, and confusion matrices. Results SHALL also remain stratifiable by model, ticker, expected answer, category, and materiality without emitting a candidate-summary coverage score.

#### Scenario: Calibration results are aggregated
- **WHEN** one or more complete question samples are reported
- **THEN** source and summary trial accuracy and confusion remain separately visible

#### Scenario: Model defaults to one answer
- **WHEN** predictions collapse toward `yes`, `no`, or `idk`
- **THEN** per-label recall and the confusion matrix expose that behavior

### Requirement: Complete calibration audit record
For every question sample, the system SHALL retain both complete prompts, both raw responses, parsed responses when available, question and context identities, hidden gold-answer provenance, model settings, component diagnostics, and aggregate dimensions.

#### Scenario: Reviewer investigates a disagreement
- **WHEN** a reviewer inspects a retained 4C.1 record
- **THEN** both trials can be reconstructed and automatic checks can be distinguished from human gold annotations

### Requirement: Answerer-calibration scope boundary
Milestone 4C.1 SHALL NOT generate questions, evaluate question-generation quality, score arbitrary candidate summaries, use 4B mutation candidates, or claim end-to-end QAG coverage or alignment validity.

#### Scenario: Findings are documented
- **WHEN** milestone 4C.1 results are summarized
- **THEN** conclusions are limited to fixed-question answering behavior over the frozen source and summary contexts

### Requirement: Locked source-only generation inputs
Milestone 4C.2 SHALL generate propositions separately from each digest-locked AAPL, MSFT, and GOOG transcript used by 4C.1. The visible generation input SHALL contain the target identity, fiscal period, task instructions, fictional format examples, and complete numbered transcript, but SHALL NOT contain the locked summary or 4C.1 bank.

#### Scenario: Generation prompt is assembled
- **WHEN** a 4C.2 generation sample is executed
- **THEN** it contains exactly one complete locked transcript and no locked summary, human-authored proposition, gold answer, annotation note, or inventory comparison

#### Scenario: Locked transcript changes
- **WHEN** a transcript no longer matches its manifest identity
- **THEN** validation fails before its generation sample executes

### Requirement: Source-supported proposition inventory
Each generation response SHALL target 20 declarative propositions and SHALL be schema-valid with 16 through 24 items. Every valid proposition SHALL be supported by its cited transcript paragraphs; contradicted propositions, unanswerable controls, outside knowledge, and unstated inferences are invalid for 4C.2.

#### Scenario: Supported inventory is returned
- **WHEN** a response contains 16 through 24 schema-valid items and each complete proposition is established by its cited source evidence
- **THEN** the inventory is eligible for semantic manual review

#### Scenario: Unsupported proposition is reviewed
- **WHEN** a proposition is contradicted, unanswerable, or only partially supported by its cited paragraphs
- **THEN** the proposition is marked invalid rather than treated as an answerer diagnostic control

### Requirement: Strict generation response contract
The response SHALL be exactly one JSON object with a `questions` array and no other property. Every item SHALL contain exactly `proposition`, `category`, `materiality`, and `source_evidence`; categories and materiality values SHALL be closed enums, and evidence SHALL be a non-empty array of unique transcript paragraph numbers.

#### Scenario: Exact response is returned
- **WHEN** the model returns only the required object and item fields with valid enum values and available paragraph numbers
- **THEN** JSON, exact-schema, enum, count, and evidence-reference validation pass

#### Scenario: Extra or malformed content is returned
- **WHEN** the response contains prose, an extra field, an invalid enum, a duplicate or unavailable evidence number, or a question count outside 16 through 24
- **THEN** each applicable structural diagnostic fails without silently changing the response

### Requirement: Investor-oriented category breadth
The prompt SHALL define `quarterly_performance` as consolidated quarterly performance, `product_or_segment` as material product or segment results, `outlook` as material forward-looking guidance or expectations, and `risk_or_uncertainty` as material risks, constraints, or uncertainties. It SHALL request approximately four to six distinct propositions per category when supported by the transcript.

#### Scenario: Transcript supports all categories
- **WHEN** the transcript contains distinct material facts for all four categories
- **THEN** the prompt directs the model to represent every category without forcing an exact equal quota

#### Scenario: Category has limited evidence
- **WHEN** a category lacks four distinct material source-supported facts
- **THEN** the prompt directs the model to return fewer items for that category rather than invent, duplicate, or lower the support standard

### Requirement: Explicit materiality semantics
Every item SHALL classify investor-relative materiality as `critical`, `important`, or `optional`. The prompt SHALL define critical facts as necessary to avoid a materially incomplete or misleading concise summary, important facts as decision-useful improvements to the central quarterly story, and optional facts as relevant details a concise summary can omit without distortion.

#### Scenario: Materiality is assigned
- **WHEN** the model selects and labels a proposition
- **THEN** it applies materiality relative to the target company, reporting period, and concise investor-summary purpose rather than numeric magnitude alone

#### Scenario: Inventory priorities are chosen
- **WHEN** the model allocates its limited proposition budget
- **THEN** the prompt directs it to prioritize critical and important facts without requiring equal materiality counts

### Requirement: Atomic standalone proposition form
Every proposition SHALL be declarative, independently understandable, and limited to one factual claim or one indivisible factual relationship. It SHALL explicitly identify the target company by common name, ticker, or possessive company name and preserve applicable period, entity, product or segment, units, currency, comparison basis, approximation, direction, and historical or forward-looking status.

#### Scenario: Standalone proposition is reviewed
- **WHEN** a proposition is read without adjacent generated items
- **THEN** its company attribution and complete factual meaning remain unambiguous without pronouns or hidden context

#### Scenario: Compound proposition is generated
- **WHEN** one item joins unrelated performance, outlook, or risk facts
- **THEN** manual review marks it non-atomic even if every component is separately source-supported

### Requirement: Prompt examples teach form without supplying benchmark facts
The generation prompt SHALL include fictional positive examples spanning the four categories and at least one bad-versus-good atomicity example. Examples SHALL demonstrate the exact output fields, explicit company attribution, temporal precision, and paragraph evidence without reproducing facts from the locked transcripts or 4C.1 banks.

#### Scenario: Prompt examples are inspected
- **WHEN** a reviewer examines the visible prompt
- **THEN** the examples illustrate the response contract and proposition conventions using only fictional company facts

### Requirement: Pure generation diagnostics
The system SHALL retain the raw response and independently report JSON validity, exact top-level and item schema compliance, question-count validity, category and materiality enum validity, and evidence-reference validity. It SHALL NOT repair JSON, discard extra properties, coerce values, renumber evidence, or extract items from prose.

#### Scenario: Partially valid response is diagnosed
- **WHEN** some response properties can be checked despite another failure
- **THEN** all independently available diagnostic results and the unmodified raw response are retained

### Requirement: Human question-generation review
The system SHALL expose generated inventories for item-level review of support, evidence sufficiency, atomicity, factual fidelity, category, materiality, and duplication, plus set-level review of category breadth, prioritization, redundancy, and material-fact coverage. Semantic judgments SHALL remain manual in 4C.2.

#### Scenario: Reviewer assesses one inventory
- **WHEN** a generated response is reviewed
- **THEN** structural diagnostics, every generated item, its source evidence, and the complete set are available without presenting an automatic semantic quality score as human gold

### Requirement: Human-inventory comparison boundary
Comparison with 4C.1 SHALL use semantic facts rather than exact strings and SHALL include only propositions whose reviewed source-context answer is `yes`. Contradicted and unanswerable 4C.1 controls SHALL be excluded from the expected material-fact inventory.

#### Scenario: Generated coverage is inspected
- **WHEN** a reviewer compares generated propositions with the human-authored inventory
- **THEN** clear matches, missed supported facts, duplicates, and ambiguous mappings can be recorded without counting diagnostic controls as expected generation targets

### Requirement: Complete generation audit record
For every sample, the system SHALL retain the complete prompt, raw and parsed response when available, locked context identity, model settings, structural diagnostics, and review dimensions needed to reconstruct the run and compare candidate models.

#### Scenario: Generation disagreement is investigated
- **WHEN** a reviewer inspects a retained 4C.2 sample
- **THEN** the exact input, output, model configuration, validation results, and ticker-period identity are available

### Requirement: Generation-calibration scope boundary
Milestone 4C.2 SHALL NOT answer generated propositions against either context, assign summary-context labels, modify the frozen 4C.1 banks, perform automated semantic matching, emit an aggregate coverage score, or claim end-to-end QAG validity.

#### Scenario: Findings are documented
- **WHEN** 4C.2 results are summarized
- **THEN** conclusions are limited to source-derived proposition selection and generation quality over the locked transcripts and recorded model configurations
