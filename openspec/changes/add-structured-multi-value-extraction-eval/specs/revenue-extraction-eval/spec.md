# Spec Delta

## MODIFIED Requirements

### Requirement: Auditable reference labels
The system SHALL associate each fixture with a manually verifiable target containing the `total_revenue` value from the TTM column, along with the ticker and period designation needed to audit the label.

#### Scenario: Reviewer checks a target
- **WHEN** a reviewer opens a sample's fixture and reference label
- **THEN** the reviewer can identify the ticker and TTM column and confirm that the target exactly matches the displayed total revenue value

### Requirement: Consistent three-sample extraction task
The system SHALL expose an Inspect task containing one sample for each saved statement and SHALL ask every sample to return only the total revenue from the TTM column exactly as it appears in the statement.

#### Scenario: Task dataset is loaded
- **WHEN** Inspect loads the revenue extraction task
- **THEN** the dataset contains exactly three uniquely identified samples for AAPL, MSFT, and GOOG using the same extraction instruction

#### Scenario: Model receives a sample
- **WHEN** a model is evaluated on a sample
- **THEN** its input contains the complete saved statement and the instruction to return only the TTM total revenue value
