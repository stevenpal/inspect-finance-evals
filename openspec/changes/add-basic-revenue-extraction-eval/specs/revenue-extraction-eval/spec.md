# Spec Delta

## Purpose

Provides a reproducible baseline for comparing local language models on deterministic extraction of total revenue from frozen quarterly income statements.

## ADDED Requirements

### Requirement: Explicit fixture acquisition
The system SHALL provide an explicit acquisition operation that retrieves quarterly income statements for exactly AAPL, MSFT, and GOOG from Defeat Beta and saves one complete, readable text fixture per ticker.

#### Scenario: Successful acquisition
- **WHEN** the user runs the acquisition operation with network access and Defeat Beta data is available for all three tickers
- **THEN** the system saves one quarterly income statement fixture each for AAPL, MSFT, and GOOG

#### Scenario: Acquisition failure
- **WHEN** a requested statement cannot be retrieved or does not contain a usable reporting period and total revenue value
- **THEN** the operation reports the affected ticker and exits unsuccessfully rather than presenting the acquisition as complete

### Requirement: Frozen eval inputs
The system SHALL execute the revenue extraction eval exclusively from saved local fixtures and SHALL NOT contact Defeat Beta or refresh financial data during an eval run.

#### Scenario: Eval runs from local data
- **WHEN** the user runs the eval after fixtures and labels have been created
- **THEN** all sample documents and targets are loaded from the repository without requesting financial data from Defeat Beta

#### Scenario: Existing fixtures remain stable
- **WHEN** the acquisition operation is invoked while target fixture files already exist and replacement was not explicitly requested
- **THEN** the operation refuses to overwrite the existing fixtures

### Requirement: Auditable reference labels
The system SHALL associate each fixture with a manually verifiable target containing the `total_revenue` value for the most recent reporting period shown in that fixture, along with the ticker and reporting period needed to audit the label.

#### Scenario: Reviewer checks a target
- **WHEN** a reviewer opens a sample's fixture and reference label
- **THEN** the reviewer can identify the ticker and reporting period and confirm that the target exactly matches the displayed total revenue value

### Requirement: Consistent three-sample extraction task
The system SHALL expose an Inspect task containing one sample for each saved statement and SHALL ask every sample to return only the total revenue for the most recent reporting period exactly as it appears in the statement.

#### Scenario: Task dataset is loaded
- **WHEN** Inspect loads the revenue extraction task
- **THEN** the dataset contains exactly three uniquely identified samples for AAPL, MSFT, and GOOG using the same extraction instruction

#### Scenario: Model receives a sample
- **WHEN** a model is evaluated on a sample
- **THEN** its input contains the complete saved statement and the instruction to return only the latest period's total revenue value

### Requirement: Deterministic exact scoring
The system SHALL score each model response using deterministic exact text matching against the sample target after insignificant surrounding whitespace handling, without numeric or unit normalization.

#### Scenario: Exact value returned
- **WHEN** the model returns only the reference value with no additional content
- **THEN** the sample is scored correct

#### Scenario: Explanation accompanies correct value
- **WHEN** the model includes an explanation, label, unit, or other non-whitespace content in addition to the reference value
- **THEN** the sample is scored incorrect

#### Scenario: Numerically equivalent formatting returned
- **WHEN** the model returns a numerically equivalent value whose textual formatting differs from the reference value
- **THEN** the sample is scored incorrect

### Requirement: Repeatable local model comparison
The system SHALL document how to run the same Inspect task against the Ollama model tags `gemma4:e2b` and `qwen3.5:4b` and how to inspect the resulting per-sample outputs and aggregate score.

#### Scenario: User compares initial models
- **WHEN** Ollama is running and both documented model tags are available locally
- **THEN** the user can run the unchanged task separately against each model and review comparable Inspect results
