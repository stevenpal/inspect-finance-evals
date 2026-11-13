# Spec Delta

## ADDED Requirements

### Requirement: Fixed-context end-to-end QAG samples
Milestone 4C.5 SHALL provide one stable sample for each locked AAPL, MSFT, and GOOG source-summary pair. Each sample SHALL execute both the source-derived coverage path and the summary-derived alignment path without changing either context.

#### Scenario: One ticker is selected
- **WHEN** a user selects one 4C.5 sample by its stable identifier
- **THEN** only that ticker's complete source-summary QAG pipeline executes

#### Scenario: A complete epoch is selected
- **WHEN** a user runs the task without a sample filter
- **THEN** all three locked ticker samples execute independently

### Requirement: Reused question-generation contracts
The coverage path SHALL generate propositions with the 4C.2 source-generation prompt and response contract, and the alignment path SHALL generate propositions with the 4C.4 summary-generation prompt and response contract. The system SHALL preserve each path's structural, count, enum, evidence, and category-breadth diagnostics.

#### Scenario: Source-derived inventory is generated
- **WHEN** the coverage path begins
- **THEN** the generator sees the complete locked source under the 4C.2 contract and does not see the locked summary

#### Scenario: Summary-derived inventory is generated
- **WHEN** the alignment path begins
- **THEN** the generator sees only the visible locked summary category text under the 4C.4 contract

### Requirement: Independent paired-context answering
Every usable generated proposition SHALL receive two fresh, independent answer trials using the established closed answer prompt and exact `yes`, `no`, or `idk` response contract. No trial SHALL share conversation state or expose the other context, answer, or hidden diagnostic data.

#### Scenario: Source-derived proposition is answered
- **WHEN** a usable source-derived proposition is produced
- **THEN** it receives one source-context trial and one summary-context trial

#### Scenario: Summary-derived proposition is answered
- **WHEN** a usable summary-derived proposition is produced
- **THEN** it receives one summary-context trial and one source-context trial

### Requirement: Generated inventory usability boundary
The system SHALL answer non-empty proposition items whose response and item shapes satisfy the applicable generation contract. Count-range or category-breadth failures SHALL remain reported but SHALL NOT by themselves prevent usable items from being answered. The system SHALL NOT repair malformed JSON or malformed items.

#### Scenario: Inventory count is out of range
- **WHEN** a parsed inventory contains structurally usable items but violates its count target
- **THEN** those items are answered and the count failure remains visible

#### Scenario: Inventory cannot be parsed
- **WHEN** a generation response is malformed JSON or has no structurally usable proposition items
- **THEN** that path produces no headline quality metric and retains the generation failure

### Requirement: Paired coverage metric
Coverage SHALL equal the number of source-derived propositions answered `yes` against both source and summary divided by the number answered `yes` against the source. Only evaluable paired trials SHALL enter this metric, and the report SHALL preserve numerator, denominator, and value.

#### Scenario: Source-supported proposition is present in summary
- **WHEN** a source-derived proposition receives source `yes` and summary `yes`
- **THEN** it contributes to both the coverage numerator and denominator

#### Scenario: Generating-context answer is not yes
- **WHEN** a source-derived proposition receives source `no` or `idk`
- **THEN** it contributes to generation or answering contamination diagnostics but not to the coverage numerator or denominator

#### Scenario: Coverage denominator is zero
- **WHEN** no source-derived proposition has an evaluable source `yes` answer
- **THEN** coverage is reported as unavailable rather than zero or one

### Requirement: Paired alignment metric
Alignment SHALL equal the number of summary-derived propositions answered `yes` against both summary and source divided by the number answered `yes` against the summary. Only evaluable paired trials SHALL enter this metric, and the report SHALL preserve numerator, denominator, and value.

#### Scenario: Summary claim is supported by source
- **WHEN** a summary-derived proposition receives summary `yes` and source `yes`
- **THEN** it contributes to both the alignment numerator and denominator

#### Scenario: Generating-context answer is not yes
- **WHEN** a summary-derived proposition receives summary `no` or `idk`
- **THEN** it contributes to generation or answering contamination diagnostics but not to the alignment numerator or denominator

#### Scenario: Alignment denominator is zero
- **WHEN** no summary-derived proposition has an evaluable summary `yes` answer
- **THEN** alignment is reported as unavailable rather than zero or one

### Requirement: QAG outcome and contamination reporting
The system SHALL report generating-context yes rates, malformed and non-evaluable counts, and paired outcome counts. Coverage SHALL distinguish covered, omitted, and contradicted items; alignment SHALL distinguish supported, unsupported, and contradicted claims.

#### Scenario: Source-derived proposition is omitted
- **WHEN** its source answer is `yes` and summary answer is `idk`
- **THEN** it contributes to the coverage omission count and rate

#### Scenario: Source-derived proposition is contradicted
- **WHEN** its source answer is `yes` and summary answer is `no`
- **THEN** it contributes to the coverage contradiction count and rate

#### Scenario: Summary-derived claim is unsupported
- **WHEN** its summary answer is `yes` and source answer is `idk`
- **THEN** it contributes to the unsupported-claim count and rate

#### Scenario: Summary-derived claim is contradicted
- **WHEN** its summary answer is `yes` and source answer is `no`
- **THEN** it contributes to the alignment contradiction count and rate

### Requirement: Independent generator and answerer roles
The generator and answerer model roles SHALL be independently configurable. When a role is not overridden, it SHALL resolve to the task model so the default run uses one model for both roles.

#### Scenario: No role overrides are provided
- **WHEN** a 4C.5 task runs with only the task model configured
- **THEN** that model performs both generation and answering

#### Scenario: One or both roles are overridden
- **WHEN** explicit generator or answerer models are configured
- **THEN** each call uses its assigned role and the resolved model identities are retained

### Requirement: Path failure isolation
The coverage and alignment paths SHALL retain independent execution status. A generation or runtime failure in one path SHALL NOT prevent the other path from executing when its required locked inputs remain valid.

#### Scenario: Coverage generation fails
- **WHEN** the source-derived inventory cannot be generated or used
- **THEN** the alignment path still executes and coverage remains unavailable with its failure details

#### Scenario: Individual answer call fails
- **WHEN** one proposition-context trial raises a runtime error
- **THEN** the error is retained, the trial is non-evaluable, and remaining independent trials continue

### Requirement: Stratified end-to-end reporting
Results SHALL remain stratifiable by ticker, path, category, answer outcome, generator model, and answerer model. Source-derived results SHALL additionally remain stratifiable by materiality.

#### Scenario: One ticker report is reviewed
- **WHEN** a sample completes
- **THEN** aggregate metrics and their counts can be traced to proposition-level records and requested strata

### Requirement: Operational telemetry
Each sample SHALL retain total and per-path elapsed time, generation elapsed time, answer-call timing, actual proposition counts, attempted and completed call counts, and runtime failure counts. Operational telemetry SHALL remain separate from semantic quality metrics.

#### Scenario: A long local run is inspected
- **WHEN** a ticker pipeline completes or partially completes
- **THEN** the reviewer can determine its call volume, elapsed time, and failure distribution without treating latency as quality

### Requirement: Complete end-to-end audit record
For every sample, the system SHALL retain locked context identities, generation and answer prompts, raw and parsed outputs when available, structural diagnostics, proposition metadata, model roles and settings, per-call errors and timing, paired outcomes, and aggregate calculations.

#### Scenario: A metric is investigated
- **WHEN** a reviewer inspects a coverage or alignment result
- **THEN** every included, excluded, malformed, and failed proposition-context trial can be reconstructed

### Requirement: End-to-end interpretation boundary
Milestone 4C.5 SHALL NOT import earlier benchmark scores, claim that normalization removes known generator or answerer error, evaluate model-generated summaries, or collapse coverage and alignment into one quality score.

#### Scenario: Results are summarized
- **WHEN** a 4C.5 run is reported
- **THEN** coverage, alignment, contamination, generation, and operational diagnostics remain separate and are interpreted in light of external 4C.1 through 4C.4 findings
