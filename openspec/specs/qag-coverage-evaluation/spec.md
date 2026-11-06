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
