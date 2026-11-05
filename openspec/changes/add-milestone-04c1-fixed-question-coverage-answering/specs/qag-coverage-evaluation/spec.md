# Spec Delta

## Purpose

Defines an auditable, contract-relative benchmark for testing whether a model can answer fixed material-fact questions from structured financial summaries without confounding the result with question generation.

## ADDED Requirements

### Requirement: Frozen material-question banks
The system SHALL provide one frozen, manually reviewed bank of 24 to 36 material questions for each AAPL, MSFT, and GOOG transcript, targeting approximately 30. Each item SHALL have a stable identity, atomic question, reference answer, summary category, materiality stratum, and non-empty adjudicated transcript evidence.

#### Scenario: Question banks load offline
- **WHEN** the milestone 4C.1 task is constructed or evaluated
- **THEN** all question content and annotations load locally without generation, refresh, or network acquisition

#### Scenario: Bank size is validated
- **WHEN** a transcript question bank is validated
- **THEN** its reviewed item count is reported and is between 24 and 36 inclusive

### Requirement: Contract-relative materiality strata
Every question SHALL be classified as `critical`, `important`, or `optional` relative to the four-category investor-summary contract. The bank SHALL represent consolidated performance, major product or segment results, outlook, and material risks or uncertainties without attempting exhaustive transcript-fact enumeration.

#### Scenario: Incidental transcript fact is available
- **WHEN** a fact is true but immaterial to the concise investor-summary contract
- **THEN** the benchmark is not required to include a question about that fact

#### Scenario: Materiality distribution is inspected
- **WHEN** a question bank is loaded
- **THEN** counts by materiality stratum and summary category are available for review

### Requirement: Adjudicated baseline expectations and mutation overrides
Each question SHALL have a reviewed expected status for its source-supported 4B summary. A mutation case SHALL inherit its partner's expectations and declare only adjudicated question-specific overrides caused by its labeled mutations.

#### Scenario: Unaffected question is evaluated on a mutation
- **WHEN** a mutation does not alter the candidate information relevant to a question
- **THEN** that question inherits the source-supported partner's expected status

#### Scenario: Controlled edit changes a question outcome
- **WHEN** a mutation removes or contradicts information needed for a bank question
- **THEN** the mutation metadata identifies that question and its adjudicated expected status

### Requirement: Fixed-question isolated evaluator input
For each evaluation sample, the evaluator SHALL receive one fixed question, its frozen source reference answer, and one complete structured candidate summary. It SHALL NOT receive the transcript, materiality label, expected status, mutation metadata, or adjudicated source evidence.

#### Scenario: Coverage prompt is assembled
- **WHEN** a question and candidate summary are paired
- **THEN** the prompt contains only the visible evaluation instructions, question, reference answer, and complete candidate summary

### Requirement: Structured coverage-answer response
The evaluator SHALL return one schema-valid object containing exactly an answer, a `supported`, `contradicted`, or `not_present` status, and localized summary evidence. The response contract SHALL preserve absence separately from explicit conflict.

#### Scenario: Summary supports the reference answer
- **WHEN** the candidate contains information consistent with the reference answer
- **THEN** the evaluator returns `supported` and evidence localized to candidate text

#### Scenario: Summary explicitly conflicts with the reference answer
- **WHEN** the candidate states a conflicting answer
- **THEN** the evaluator returns `contradicted` and evidence localized to candidate text

#### Scenario: Summary does not answer the question
- **WHEN** the candidate neither supplies nor contradicts the requested information
- **THEN** the evaluator returns `not_present` with the locked absent-answer and absent-evidence form

### Requirement: Pure response and localization diagnostics
The system SHALL report JSON validity, schema compliance, status validity, locked absence-form compliance, and exact candidate-evidence localization independently. A malformed component SHALL remain visible and SHALL NOT be silently repaired.

#### Scenario: Evidence is not candidate text
- **WHEN** returned evidence is not an exact substring of the candidate summary
- **THEN** localization fails independently of the evaluator's expected-status comparison

#### Scenario: Response is malformed
- **WHEN** the evaluator response is invalid JSON or violates the locked response contract
- **THEN** each independently checkable violation and the unmodified raw response are retained

### Requirement: Expected-status measurements
For evaluable responses, the system SHALL compare the predicted status with the adjudicated expected status and report exact status correctness. It SHALL preserve the expected and predicted values and SHALL NOT infer semantic correctness from lexical answer equality alone.

#### Scenario: Expected and predicted statuses agree
- **WHEN** a schema-valid response uses the adjudicated expected status
- **THEN** status correctness passes and the compared values remain available

#### Scenario: Expected and predicted statuses differ
- **WHEN** a schema-valid response uses another status
- **THEN** status correctness fails without discarding its answer, evidence, or diagnostics

### Requirement: Shared 4B protocol-v2 candidate set
The fixed-question task SHALL evaluate the three source-supported, nine single-mutation, and six multi-mutation candidates from the unchanged 4B protocol-v2 benchmark. Candidate content and hidden mutation identities SHALL remain traceable to that frozen benchmark.

#### Scenario: Coverage dataset is constructed
- **WHEN** milestone 4C.1 constructs its complete dataset
- **THEN** each candidate is paired only with the fixed question bank for its source transcript

#### Scenario: Benchmark candidate bytes change
- **WHEN** a referenced 4B candidate no longer matches its locked identity
- **THEN** validation fails before evaluator results are interpreted

### Requirement: Stratified and diagnostic reporting
The system SHALL report question-level results and aggregates by `critical`, `important`, and `optional` materiality; summary category; candidate kind; and expected status. It SHALL preserve counts and denominators and SHALL NOT emit one composite summary-quality score.

#### Scenario: Coverage results are aggregated
- **WHEN** one or more complete candidate evaluations are reported
- **THEN** critical, important, and optional status accuracy and observed supported-question rates remain separately visible

#### Scenario: Critical question fails
- **WHEN** a critical question is answered incorrectly
- **THEN** the failure remains visible and cannot be averaged away by optional-question successes

### Requirement: Mutation-sensitive coverage diagnostics
The system SHALL report outcomes for question overrides associated with controlled omissions and contradictions separately from inherited unchanged expectations. Multi-mutation cases SHALL retain links to the corresponding isolated controls where those links exist.

#### Scenario: Material omission removes an expected answer
- **WHEN** an omission override expects `not_present`
- **THEN** its result is reported separately from unchanged questions in the same candidate

#### Scenario: Contradictory mutation changes an expected answer
- **WHEN** a mutation override expects `contradicted`
- **THEN** its result is attributable to that controlled error and question identity

### Requirement: Complete coverage-evaluation audit record
The system SHALL retain the full prompt, raw response, parsed response when available, question and candidate identities, reference answer, expected status provenance, model settings, component diagnostics, and aggregate dimensions for every sample.

#### Scenario: Reviewer investigates a result
- **WHEN** a reviewer inspects a retained milestone 4C.1 record
- **THEN** the reviewer can reconstruct evaluator input, inspect unmodified output, resolve the question and candidate, and distinguish automatic checks from human adjudication

### Requirement: Fixed-question scope boundary
Milestone 4C.1 SHALL NOT generate questions, score generated-question selection, replace the human bank, or claim end-to-end QAG validity. It SHALL treat materiality and question selection as fixed benchmark inputs.

#### Scenario: Fixed-question results are summarized
- **WHEN** milestone 4C.1 findings are documented
- **THEN** conclusions are limited to coverage-answering behavior under the reviewed fixed bank and frozen candidate set
