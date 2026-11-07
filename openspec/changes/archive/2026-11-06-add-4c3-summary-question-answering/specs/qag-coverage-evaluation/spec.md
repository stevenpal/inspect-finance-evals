# Spec Delta

## ADDED Requirements

### Requirement: Frozen summary-derived assessment banks
Milestone 4C.3 SHALL provide one versioned, manually reviewed bank of exactly 12 closed propositions for each locked AAPL, MSFT, and GOOG source-summary pair. Every item SHALL have a stable identity, category, materiality, control classification, non-empty source evidence, and independently adjudicated source-context and summary-context gold answers.

#### Scenario: Alignment banks load offline
- **WHEN** milestone 4C.3 is constructed or evaluated
- **THEN** all propositions, contexts, annotations, expectations, and identity digests load locally without generation, refresh, or network acquisition

#### Scenario: Locked context changes
- **WHEN** a referenced transcript or structured summary no longer matches its recorded identity
- **THEN** validation fails before evaluator results are interpreted

### Requirement: Representative positive summary-claim inventory
Each bank SHALL contain exactly eight positive propositions derived from material factual claims in the locked summary. The inventory SHALL represent all four summary categories, favor atomic claims, and permit unequal category counts when the summaries differ in factual density.

#### Scenario: Positive inventory is reviewed
- **WHEN** a ticker bank is inspected
- **THEN** its eight positive items have summary-context gold `yes`, are traceable to summary claims and source evidence, and cover every category without an exact per-category quota

#### Scenario: Summary sentence contains several facts
- **WHEN** one summary entry contains multiple separable numbers, comparisons, or relationships
- **THEN** reviewers select representative atomic propositions without requiring exhaustive decomposition for 4C.3

### Requirement: Varied diagnostic controls
Each bank SHALL contain exactly four financially plausible controls: two explicit contradictions, one source-supported summary omission, and one proposition unanswerable from both contexts. This composition SHALL produce a summary gold distribution of eight `yes`, two `no`, and two `idk`, while collectively exercising `yes`, `no`, and `idk` source gold answers.

#### Scenario: Contradicted variant is included
- **WHEN** a control deliberately alters a fact established by the summary and source
- **THEN** both contexts receive gold `no` when each contains enough incompatible information

#### Scenario: Source-supported omission is included
- **WHEN** a control states a fact established by the source but omitted from the summary
- **THEN** its source gold is `yes` and its summary gold is `idk`

#### Scenario: Unsupported claim is included
- **WHEN** neither context supports nor contradicts a plausible control
- **THEN** both contexts receive gold `idk`

### Requirement: Positive inventory and control boundary
Every bank item SHALL be classified as either a positive summary claim or a diagnostic control. Only positive items SHALL belong to the human summary-claim inventory used to review later summary-derived question generation.

#### Scenario: Generation coverage is compared later
- **WHEN** a 4C.4 generated inventory is compared with the 4C.3 human inventory
- **THEN** all four diagnostic controls per ticker are excluded from expected generation targets

### Requirement: Paired isolated alignment trials
The system SHALL execute every 4C.3 proposition as one sample with two independent trials: one using the complete locked transcript and one using the matching locked structured summary. Neither trial SHALL see gold labels, annotation metadata, the other context, or the other trial's output.

#### Scenario: Alignment sample executes
- **WHEN** one proposition sample runs
- **THEN** it produces one source-context response and one summary-context response for separate scoring

#### Scenario: Visible trial prompt is inspected
- **WHEN** either retained prompt is reviewed
- **THEN** it contains the common answering instructions, proposition, and exactly one context without revealing item classification or expectations

### Requirement: Locked 4C.3 answer contract and pure diagnostics
Each trial SHALL use temperature zero and request exactly one JSON object whose sole `answer` property is `yes`, `no`, or `idk`. The system SHALL retain the raw response and independently diagnose JSON validity, exact schema compliance, and enum validity without repair, coercion, or prose extraction.

#### Scenario: Schema-valid answer is returned
- **WHEN** a trial returns exactly `{"answer":"yes"}`, `{"answer":"no"}`, or `{"answer":"idk"}`
- **THEN** it is compared only with the matching context-specific gold answer

#### Scenario: Malformed answer is returned
- **WHEN** a response is invalid JSON, contains an extra property, or uses a value outside the answer enum
- **THEN** the raw response and all independently available diagnostics are retained and the response is not counted as correct

### Requirement: Stratified alignment-answering calibration
The system SHALL report source- and summary-context 4C.3 accuracy, counts, denominators, and confusion matrices separately. Results SHALL remain stratifiable by model, ticker, expected answer, category, materiality, and item classification without emitting a candidate-summary alignment score.

#### Scenario: Calibration results are aggregated
- **WHEN** one or more complete 4C.3 samples are reported
- **THEN** source and summary performance, per-label behavior, and positive-versus-control behavior remain separately visible

### Requirement: Complete 4C.3 audit record
For every sample, the system SHALL retain both complete prompts, both raw and parsed responses when available, proposition and context identities, hidden gold provenance, model settings, structural diagnostics, and aggregation dimensions needed to reconstruct the paired trial.

#### Scenario: Reviewer investigates a disagreement
- **WHEN** a reviewer inspects a retained 4C.3 record
- **THEN** both trials can be reconstructed and model outputs can be distinguished from human gold annotations

### Requirement: Alignment-answerer calibration scope boundary
Milestone 4C.3 SHALL NOT generate propositions, evaluate generation quality, modify the frozen 4C.1 banks, score arbitrary candidate summaries, emit an end-to-end alignment score, or claim general QAG validity.

#### Scenario: Findings are documented
- **WHEN** milestone 4C.3 results are summarized
- **THEN** conclusions are limited to fixed summary-derived proposition answering over the locked source and summary contexts
