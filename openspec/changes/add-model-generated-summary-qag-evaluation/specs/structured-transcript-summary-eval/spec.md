# Spec Delta

## ADDED Requirements

### Requirement: Candidate-summary generation parity
Milestone 4D SHALL generate each candidate summary with the canonical 4A.1 prompt, exact structured-summary response contract, provider-assisted schema, and local deterministic diagnostics.

#### Scenario: Candidate summary is requested
- **WHEN** a Milestone 4D sample begins
- **THEN** its summarizer receives the complete frozen transcript and the same visible instructions, response shape, category semantics, and citation semantics used by 4A.1

#### Scenario: Candidate response is retained
- **WHEN** summary generation completes or returns malformed content
- **THEN** the complete prompt, raw response, parsed response when available, response contract, and every independently evaluable deterministic diagnostic are retained

### Requirement: Structural QAG eligibility gate
A generated summary SHALL enter QAG only when it is one complete JSON object satisfying the exact 4A.1 schema: all four category objects, non-empty text in each category, and a non-empty array of positive citation integers in each category, with no extra properties.

#### Scenario: Summary satisfies the structural contract
- **WHEN** JSON validity and exact schema validity both pass
- **THEN** the parsed structured summary is eligible for the downstream QAG pipeline

#### Scenario: Summary violates the structural contract
- **WHEN** JSON validity or exact schema validity fails
- **THEN** the sample makes no question-generation or answering calls and reports coverage and alignment as unavailable with the failed gate and diagnostics retained

### Requirement: Non-gating deterministic summary telemetry
Word limit, target identity, citation coverage, citation existence, cited financial-token fidelity, empty content, and duplicate content SHALL remain separately reported but SHALL NOT independently prevent a schema-valid summary from entering QAG.

#### Scenario: Schema-valid summary exceeds the word limit
- **WHEN** a candidate contains more than 180 content words but passes the structural eligibility gate
- **THEN** its word-limit failure is retained and the QAG pipeline still executes

#### Scenario: Citation number does not exist
- **WHEN** a candidate passes the structural eligibility gate but cites an unavailable transcript paragraph
- **THEN** citation existence fails, the invalid reference remains visible, and the QAG pipeline still executes

#### Scenario: Narrow diagnostic fails
- **WHEN** target identity, cited financial-token fidelity, or exact duplicate-content detection fails for an otherwise eligible candidate
- **THEN** the failure remains telemetry and is not represented as a semantic summary-quality judgment or QAG gate
