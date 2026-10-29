# structured-financial-extraction-eval Specification

## Purpose

Provides a reproducible evaluation of exact multi-value extraction and structured JSON compliance from frozen quarterly income statements.

## Requirements

### Requirement: Frozen three-statement dataset
The system SHALL evaluate structured extraction using the saved AAPL, MSFT, and GOOG quarterly income statement fixtures and SHALL NOT fetch or refresh financial data during an eval run.

#### Scenario: Structured eval loads its dataset
- **WHEN** Inspect loads the structured extraction task
- **THEN** the dataset contains exactly one sample for each saved AAPL, MSFT, and GOOG income statement

#### Scenario: Structured eval executes
- **WHEN** a model is evaluated on any sample
- **THEN** the complete statement is read from the repository without contacting Defeat Beta

### Requirement: Explicit TTM field extraction
The system SHALL ask every sample to extract the `TTM` column values for `Total Revenue`, `Operating Income`, `Net Income Common Stockholders`, and `Diluted EPS`.

#### Scenario: Model receives an extraction request
- **WHEN** a model is evaluated on a sample
- **THEN** the prompt identifies the TTM column and all four source rows explicitly

#### Scenario: Net income is selected
- **WHEN** a statement contains multiple net-income-related rows
- **THEN** the reference `net_income` value comes specifically from `Net Income Common Stockholders`

### Requirement: Defined JSON response contract
The system SHALL require a bare JSON object containing exactly the string fields `total_revenue`, `operating_income`, `net_income`, and `diluted_eps`, with values preserved exactly as displayed in the statement.

#### Scenario: Fully compliant response
- **WHEN** the model returns the four required keys as strings with no additional keys or surrounding content
- **THEN** the response satisfies the output schema

#### Scenario: Numeric JSON value returned
- **WHEN** the model returns a requested value as a JSON number rather than a string
- **THEN** the response fails schema compliance

#### Scenario: Additional key returned
- **WHEN** the model returns all requested fields plus an additional key
- **THEN** the response fails schema compliance

### Requirement: Independent format diagnostics
The system SHALL deterministically report JSON validity separately from schema compliance.

#### Scenario: Response is not parseable JSON
- **WHEN** the model response cannot be parsed as a bare JSON object
- **THEN** JSON validity and schema compliance are both scored incorrect

#### Scenario: Parseable object violates schema
- **WHEN** the response is a parseable JSON object but has missing, additional, or non-string fields
- **THEN** JSON validity is scored correct and schema compliance is scored incorrect

### Requirement: Field-level exact scoring
The system SHALL deterministically compare each available required field with its reference string using exact text equality, without numeric or unit normalization.

#### Scenario: Some fields are correct
- **WHEN** a parseable JSON object contains a mixture of correct and incorrect required field values
- **THEN** each required field receives its own correctness result

#### Scenario: Equivalent formatting differs
- **WHEN** a field is numerically equivalent to its reference but differs in textual formatting
- **THEN** that field is scored incorrect

#### Scenario: Response cannot be parsed
- **WHEN** the model response is not parseable as a JSON object
- **THEN** no requested field receives correctness credit

### Requirement: Aggregate partial-success score
The system SHALL report field accuracy as the fraction of the four required fields whose values exactly match their references.

#### Scenario: Three fields match
- **WHEN** exactly three of the four required field values match their references
- **THEN** field accuracy is `0.75`

#### Scenario: Schema-invalid object has correct fields
- **WHEN** a parseable object violates the schema but contains one or more correctly valued required fields
- **THEN** those fields contribute to field accuracy independently of the schema result

### Requirement: Auditable structured reference labels
The system SHALL associate each fixture with the ticker, TTM reference values for all four fields, and enough source-row information to audit each label against the displayed statement.

#### Scenario: Reviewer checks structured targets
- **WHEN** a reviewer compares a sample's labels with its fixture
- **THEN** each target can be traced to the named row in the TTM column

### Requirement: Repeatable local model comparison
The system SHALL document how to run the unchanged structured extraction task against `ollama/gemma4:e2b` and `ollama/qwen3.5:4b` and inspect all format and field-level results.

#### Scenario: User compares baseline models
- **WHEN** Ollama is running and both documented model tags are installed
- **THEN** the user can evaluate both models on the same three samples and review comparable diagnostics
