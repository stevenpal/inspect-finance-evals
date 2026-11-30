# Spec Delta

## ADDED Requirements

### Requirement: Locked Milestone 5D revenue comparisons
The system SHALL expose an independently runnable Inspect eval with nine ordered, frozen total revenue comparisons between fiscal quarters, three each for AAPL, MSFT, and GOOGL.

#### Scenario: Balanced distribution
- **WHEN** the dataset is loaded
- **THEN** each ticker has one change greater than +1%, one below −1%, and one nonzero change strictly between −1% and +1% that retains its sign at the reporting precision
- **AND** each pair uses distinct fiscal quarters in chronological order and comparable revenue units

#### Scenario: Auditable offline inputs
- **WHEN** an eval sample runs
- **THEN** lookup values come exclusively from versioned local records with auditable source, ticker, quarter, and unit metadata
- **AND** the prompt identifies the quarters without exposing their revenue values

### Requirement: Milestone 5D calculator contract
The calculator SHALL accept only the `percentage_change` operation with exactly two ordered numeric operands and SHALL compute the percentage change deterministically.

#### Scenario: Valid ordered operands
- **WHEN** a call supplies a nonzero old value followed by a new value
- **THEN** the calculator returns `100 × (new − old) / old` rounded to two decimal places with half-up rounding

#### Scenario: Invalid calculator call
- **WHEN** the operation is unsupported, the operands are malformed or nonfinite, or the old value is zero
- **THEN** the call yields an inspectable error

### Requirement: Model-directed 5D execution
The 5D task SHALL expose the financial metric lookup and calculator through a bounded loop with automatic tool choice. The agent SHALL choose and sequence the calls and produce its natural final JSON response.

#### Scenario: Ordinary completion
- **WHEN** the model sends a response without tool calls
- **THEN** that response is scored as final without schema-constrained decoding or repair
- **AND** a valid final response contains only a numeric `percentage_change` field in percent units, where 5 means a 5% change

#### Scenario: Budget exhaustion
- **WHEN** the call or generation budget is exhausted before a natural final response
- **THEN** the trace records exhaustion and allows one tool-free diagnostic finalization

### Requirement: Observable 5D dependency scoring
The scorer SHALL determine whether the required successful lookup responses were visible to the model before it emitted the calculator call and whether the call used the correct operation and ordered values.

#### Scenario: Legal retrieval order
- **WHEN** the model receives both required results in either order or together before emitting a matching calculator call
- **THEN** dependency order and operand correctness pass

#### Scenario: Calculator emitted in lookup batch
- **WHEN** the model emits a calculator call before seeing both results, including in the same batch as a required lookup
- **THEN** the call is recorded as premature even if the supplied values are correct

#### Scenario: Correct final value without a valid dependency
- **WHEN** the model reports the expected answer without a dependency-correct calculator result
- **THEN** final numeric correctness can pass while grounding and task completion fail

#### Scenario: Trace diagnosis
- **WHEN** a sample is scored
- **THEN** the log preserves generations, attempted calls, results, model settings, and timing
- **AND** diagnostics independently report retrieval completeness, dependency order, operation, operand mapping, final validity, final correctness, grounding, and premature, duplicate, or excess calls

### Requirement: Independent calculator smoke case
The system SHALL expose one independently runnable calculator-only smoke sample with two synthetic input values and the same calculator and final answer contract as 5D.

#### Scenario: Smoke run per model configuration
- **WHEN** the smoke task is run
- **THEN** only the calculator is available and the trace shows whether the model selected it, supplied the ordered operands, received a result, and reported it correctly
- **AND** the smoke result is reported separately from the nine 5D cases

#### Scenario: Documented baseline settings
- **WHEN** users follow the baseline instructions
- **THEN** they run the smoke and chained tasks with reasoning off for Qwen3.5 and on for Gemma using the same configuration within each model's pair of runs
