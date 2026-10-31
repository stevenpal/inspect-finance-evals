# extraction-robustness-evals Specification

## Purpose

Provides reproducible, independently runnable evaluations of financial extraction robustness across unit conversion, period selection, missing data, competing labels, and transcript representations.

## Requirements

### Requirement: Isolated milestone 3 tasks
The system SHALL expose each milestone 3 complication as a separately discoverable and runnable Inspect task using one sample each for AAPL, MSFT, and GOOG, so a user can implement and study the solver and scorer for one complication without running later tasks.

#### Scenario: User discovers a single robustness task
- **WHEN** the user lists tasks for a milestone 3 eval module
- **THEN** Inspect identifies the task independently of the other milestone 3 tasks

#### Scenario: User runs tasks incrementally
- **WHEN** only an earlier milestone 3 task has been implemented
- **THEN** that task can run without any later milestone 3 task being present

### Requirement: Frozen income-statement inputs
The first five robustness tasks SHALL use the existing saved AAPL, MSFT, and GOOG quarterly income statements and SHALL NOT contact DefeatBeta or refresh financial data during an eval run.

#### Scenario: Statement-based robustness task executes
- **WHEN** a model is evaluated on any sample from the first five tasks
- **THEN** the complete statement is loaded from the repository without a network request

### Requirement: Single-value unit normalization
The system SHALL ask each sample to extract TTM Total Revenue, treat displayed statement amounts as thousands of dollars, convert the value to billions of dollars, and return only a decimal number without a unit, currency symbol, or explanation.

#### Scenario: AAPL revenue is normalized
- **WHEN** the displayed TTM Total Revenue is `466,823,000` in thousands of dollars
- **THEN** the expected numeric answer is `466.823`

#### Scenario: Response contains surrounding prose
- **WHEN** the response contains the correct number plus a label, unit, or explanation
- **THEN** the response is scored incorrect

### Requirement: Exact decimal normalization scoring
The system SHALL compare normalized outputs as exact decimal values without rounding or binary floating-point approximation. Numerically equivalent decimal representations SHALL be accepted, but a rounded value SHALL be rejected.

#### Scenario: Equivalent decimal representations
- **WHEN** the expected value is `128.930` and the model returns only `128.93`
- **THEN** the response is scored correct

#### Scenario: Rounded decimal response
- **WHEN** the expected value is `128.930` and the model returns only `128.9`
- **THEN** the response is scored incorrect

#### Scenario: Non-numeric response
- **WHEN** the complete trimmed response cannot be interpreted as one decimal number
- **THEN** the response is scored incorrect

### Requirement: Structured multi-value unit normalization
The system SHALL ask each sample to return a bare JSON object containing exactly `total_revenue`, `operating_income`, and `net_income`, with JSON-number values representing the corresponding TTM amounts in billions of dollars.

#### Scenario: Required source rows are selected
- **WHEN** the model processes a statement
- **THEN** the three targets come from Total Revenue, Operating Income, and Net Income Common Stockholders in the TTM column

#### Scenario: String value is returned
- **WHEN** a required normalized value is encoded as a JSON string instead of a JSON number
- **THEN** schema compliance is scored incorrect

#### Scenario: Extra field is returned
- **WHEN** the response includes the three required fields and an additional field
- **THEN** schema compliance is scored incorrect

### Requirement: Structured normalization diagnostics
The system SHALL report JSON validity, schema compliance, exact decimal correctness for each normalized field, and aggregate field accuracy as independent deterministic diagnostics.

#### Scenario: Schema-invalid object contains correct values
- **WHEN** a parseable JSON object violates the schema but contains one or more required fields with exact numeric values
- **THEN** those fields contribute to field accuracy independently of schema compliance

#### Scenario: Response is not parseable JSON
- **WHEN** a response cannot be parsed as JSON
- **THEN** JSON validity, schema compliance, every field result, and field accuracy are scored incorrect

### Requirement: Multiple-period extraction
The system SHALL ask each sample to return a bare JSON object mapping `2026-06-30`, `2026-03-31`, and `2025-12-31` to Total Revenue strings copied exactly from those columns, without unit normalization.

#### Scenario: Three periods are selected
- **WHEN** the model processes a statement containing TTM and multiple quarterly columns
- **THEN** the expected values come only from the three explicitly requested date columns

#### Scenario: TTM value is substituted
- **WHEN** a response uses the TTM Total Revenue value for any requested date
- **THEN** that date field is scored incorrect

### Requirement: Multiple-period diagnostics
The system SHALL report JSON validity, exact schema compliance, correctness for each requested date, and aggregate period accuracy independently.

#### Scenario: Two dates are correct
- **WHEN** exactly two of the three requested date values match their reference strings
- **THEN** period accuracy is `2/3`

### Requirement: Explicit missing-value extraction
The system SHALL ask each sample for Total Revenue at `2023-03-31`, `2022-12-31`, and `2022-09-30`, require a copied string for a displayed numeric value, and require JSON `null` for a cell displayed as `*`.

#### Scenario: Missing cell is represented correctly
- **WHEN** a requested Total Revenue cell displays `*`
- **THEN** the expected field value is JSON `null`

#### Scenario: Literal null string is returned
- **WHEN** a missing field is returned as the JSON string `"null"`
- **THEN** that date field and schema compliance are scored incorrect

#### Scenario: Mixed availability is preserved
- **WHEN** a sample contains both numeric and missing requested cells
- **THEN** each numeric cell is compared as an exact string and each missing cell is compared with JSON `null`

### Requirement: Graduated missingness dataset
The missing-value task SHALL use the same three dates for every ticker, yielding three missing targets for AAPL, two for MSFT, and one for GOOG.

#### Scenario: Missing-value dataset is loaded
- **WHEN** Inspect loads the missing-value task
- **THEN** its targets preserve the fixture-specific three-two-one missingness pattern

### Requirement: Similar line-item extraction
The system SHALL ask for the TTM value from the row labeled exactly `EBITDA` and SHALL score the copied string against that row rather than the similarly named `Normalized EBITDA` row.

#### Scenario: Distinct competing values exist
- **WHEN** EBITDA and Normalized EBITDA have different TTM values in a statement
- **THEN** only the value from EBITDA is scored correct

#### Scenario: Competing values happen to match
- **WHEN** the two TTM values are identical in a fixture
- **THEN** the sample remains in the dataset as a control and is not treated as evidence that the model distinguished the rows

### Requirement: Explicit transcript acquisition
The system SHALL provide a one-time acquisition operation for AAPL, MSFT, and GOOG earnings-call transcripts that records the selected reporting period, saves one readable static text fixture per ticker, and allows the user to inspect fixture availability, content, and size before labels are finalized.

#### Scenario: Transcript acquisition succeeds
- **WHEN** DefeatBeta provides an earnings-call transcript for each selected ticker and period
- **THEN** the operation saves three readable fixtures with auditable ticker and period metadata

#### Scenario: Transcript is unavailable
- **WHEN** DefeatBeta does not provide a usable transcript for a selected ticker or period
- **THEN** the acquisition operation reports the unavailable input rather than creating an empty or fabricated fixture

### Requirement: Frozen transcript extraction task
After the fixtures have been inspected and verified to contain a comparable explicitly reported quarterly revenue value, the system SHALL provide a transcript task that asks each sample to extract that value exactly as stated and SHALL execute exclusively from the saved fixtures.

#### Scenario: Transcript task executes offline
- **WHEN** a model is evaluated on a transcript sample
- **THEN** the full saved transcript and manually verified target are loaded without contacting DefeatBeta

#### Scenario: Comparable revenue is absent
- **WHEN** inspection shows that one or more acquired fixtures do not explicitly state a comparable quarterly revenue value
- **THEN** implementation pauses before creating the transcript eval so the task contract and planning artifacts can be revised from evidence

### Requirement: Auditable reference labels
The system SHALL associate every robustness sample with ticker, requested row or metric, requested period or periods, source units when applicable, and manually verifiable expected values.

#### Scenario: Reviewer audits a target
- **WHEN** a reviewer compares sample metadata and target with its fixture
- **THEN** the reviewer can identify the exact source location and reproduce any unit conversion

### Requirement: Repeatable model comparison
The system SHALL document how to run each unchanged task against `ollama/gemma4:e2b` and `ollama/qwen3.5:4b`, inspect its per-sample diagnostics, and use repeated runs or epochs to observe nondeterminism.

#### Scenario: User compares baseline models
- **WHEN** Ollama is running and both documented model tags are installed
- **THEN** the user can run either model against the same task inputs, targets, prompts, and scorer contract

#### Scenario: User examines nondeterminism
- **WHEN** the user follows the documented repeated-run guidance
- **THEN** the resulting logs preserve individual outputs and scores for comparison
