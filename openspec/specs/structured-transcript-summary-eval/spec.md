# structured-transcript-summary-eval Specification

## Purpose

Defines a machine-readable, evidence-linked transcript-summary baseline whose narrow deterministic diagnostics remain auditable without conflating prose quality with presentation formatting.

## Requirements

### Requirement: Frozen structured-summary dataset
The system SHALL provide exactly one structured-summary sample for each of AAPL, MSFT, and GOOG using the complete existing frozen transcript fixture and no acquisition or network operation during evaluation.

#### Scenario: Dataset loads offline
- **WHEN** the milestone 4A.1 task is constructed or evaluated
- **THEN** it reads the complete three saved transcript fixtures and performs no fixture refresh or external request

### Requirement: Structured investor-summary contract
The system SHALL request one JSON object with exactly the keys `quarterly_performance`, `product_or_segment`, `outlook`, and `risk_or_uncertainty`, where each value contains exactly a non-empty `text` string and a non-empty `citations` array of positive transcript paragraph integers.

#### Scenario: Contract-compliant response
- **WHEN** a response contains all four category objects with valid text and citation fields and no extra properties
- **THEN** its JSON-validity and schema-validity diagnostics pass

#### Scenario: Invalid structured response
- **WHEN** a response is malformed JSON or omits, adds, renames, or mistypes a required field
- **THEN** the corresponding JSON-validity or schema-validity diagnostic fails without fabricating missing summary content

### Requirement: Provider-assisted structured generation
The task SHALL show both baseline models a concise prompt-visible response template containing all four category keys, a `text` string and `citations` array for every category, and instructions that citation values are transcript paragraph integers. The task SHALL also supply the canonical structured summary JSON Schema to the generation interface while retaining explicit JSON and schema diagnostics in the score record.

#### Scenario: Baseline model is evaluated
- **WHEN** either documented Ollama model runs the milestone 4A.1 task
- **THEN** it receives the same prompt-visible response shape, citation semantics, provider-enforced response schema, and summary-content instructions

### Requirement: Structured content constraints
The system SHALL require the four summary texts to address their named categories, name the target company in `quarterly_performance`, avoid non-target dataset companies, and contain no more than 180 content words in total.

#### Scenario: Content contract is measurable
- **WHEN** a schema-valid response is scored
- **THEN** word limit, target identity, empty content, and normalized duplicate content are reported as separate diagnostics

### Requirement: Structured paragraph evidence
The system SHALL interpret each category's citation array only as paragraph numbers from that sample's frozen transcript and SHALL report coverage and existence independently.

#### Scenario: Citations resolve
- **WHEN** every category has at least one citation and every cited number exists in the frozen paragraph map
- **THEN** citation coverage and citation existence pass

#### Scenario: Citation does not resolve
- **WHEN** a category cites a paragraph number absent from its frozen transcript
- **THEN** citation existence fails and identifies the category and invalid number

### Requirement: Cited financial-token fidelity
The system SHALL recognize the locked monetary-value, percentage, and explicit calendar-date forms in each category's text and require each exact surface to occur, after whitespace normalization only, in at least one paragraph cited by that category.

#### Scenario: Recognized token matches cited evidence
- **WHEN** every recognized financial token occurs in a cited paragraph
- **THEN** cited financial-token fidelity passes and records the recognized tokens and matching citations

#### Scenario: Recognized token cites wrong evidence
- **WHEN** a recognized token occurs elsewhere in the transcript but not in the category's cited paragraphs
- **THEN** cited financial-token fidelity fails and records the unmatched token

### Requirement: Independent deterministic result profile
The system SHALL expose separate component values and details for JSON validity, schema validity, word limit, target identity, citation coverage, citation existence, cited financial-token fidelity, empty content, and duplicate content, with no aggregate summary-quality score.

#### Scenario: One component fails
- **WHEN** a schema-valid response exceeds only the content word limit
- **THEN** word limit fails without changing unrelated evaluable components

#### Scenario: Structured content is unavailable
- **WHEN** JSON or schema validation prevents a content-dependent check
- **THEN** that check receives numeric zero and a `not_evaluable` detail status

### Requirement: Deterministic semantic boundary
The deterministic diagnostics SHALL NOT claim to evaluate category correctness, semantic completeness, materiality, factual entailment, general relevance, or overall summary quality.

#### Scenario: Lexically valid but semantically wrong content
- **WHEN** a category contains a recognized value copied from its cited paragraph but uses an inappropriate annual result or otherwise mischaracterizes that evidence
- **THEN** deterministic checks may pass without representing the prose as semantically correct

### Requirement: Reusable downstream representation
The system SHALL retain the parsed structured summary, complete raw response, source identity, summary contract, component values, and diagnostic details so milestones 4B through 4F can consume the same category texts and paragraph references.

#### Scenario: Downstream evaluator reads a summary
- **WHEN** a later milestone loads a milestone 4A.1 record or benchmark case
- **THEN** it can recover every category text and citation array without parsing Markdown presentation

### Requirement: Repeatable baseline comparison without an unsafe output cap
The system SHALL document identical generation settings, sequential sampling, and retained logs for `ollama/gemma4:e2b` and `ollama/qwen3.5:4b` without the unvalidated 512-token output limit.

#### Scenario: User runs either baseline model
- **WHEN** the documented command is executed with the model available
- **THEN** hidden reasoning is not constrained by the failed 512-token setting and the complete structured response and diagnostics are retained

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
