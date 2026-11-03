# transcript-summary-eval Specification

## Purpose

Defines reproducible, evidence-linked earnings-call summary evaluations whose output contract and auditable source references can be checked without semantic or model-based judging.

## Requirements

### Requirement: Frozen transcript summary dataset
The system SHALL provide one summary sample for each of AAPL, MSFT, and GOOG using the complete existing earnings-call transcript fixture, and SHALL perform no network request or fixture refresh during an evaluation run.

#### Scenario: Summary task executes offline
- **WHEN** a model is evaluated on any milestone 4A sample
- **THEN** the complete transcript is loaded from its saved repository fixture without contacting an external data source

#### Scenario: Comparable samples are selected
- **WHEN** the summary dataset is loaded
- **THEN** it contains exactly one sample for each of AAPL, MSFT, and GOOG using the same frozen fixtures established for transcript extraction

### Requirement: Fixed investor-summary contract
The system SHALL request a summary for an investor in exactly four non-empty labeled bullets and no more than 180 words, in this order: `Quarterly performance`, `Product or segment`, `Outlook`, and `Risk or uncertainty`.

#### Scenario: Contract-compliant structure
- **WHEN** a response contains the four required non-empty labeled bullets in the required order and is at most 180 words
- **THEN** its structure and length diagnostics pass

#### Scenario: Missing or reordered category
- **WHEN** a response omits a required category, adds a bullet, or changes the required order
- **THEN** its structure diagnostic fails

#### Scenario: Summary exceeds the word limit
- **WHEN** the complete response contains more than 180 words under the documented word-counting rule
- **THEN** its length diagnostic fails

### Requirement: Paragraph citations on every bullet
The system SHALL require each bullet to end with one or more citations in the exact form `[P<n>]`, where `<n>` is an existing paragraph number in that sample's transcript.

#### Scenario: Every bullet has valid citations
- **WHEN** every bullet ends with one or more well-formed citations whose paragraph numbers exist in the corresponding transcript
- **THEN** citation syntax, citation existence, and per-bullet citation coverage pass

#### Scenario: Citation is absent from one bullet
- **WHEN** any bullet does not end with a citation
- **THEN** per-bullet citation coverage fails and identifies that bullet

#### Scenario: Citation points outside the transcript
- **WHEN** a citation is syntactically valid but its paragraph number does not exist in the sample transcript
- **THEN** citation existence fails and reports the invalid reference

#### Scenario: Citation has the wrong syntax
- **WHEN** a response uses another citation form such as a bare number or source filename
- **THEN** citation syntax fails

### Requirement: Target-company identity
The system SHALL require the quarterly-performance bullet to name the target company's common name or ticker and SHALL prohibit the common names and tickers of the other two dataset companies anywhere in the response.

#### Scenario: Target identity is present
- **WHEN** an AAPL sample's quarterly-performance bullet identifies Apple or AAPL and the response does not contain Microsoft, MSFT, Alphabet, Google, or GOOG
- **THEN** target-company identity passes

#### Scenario: Another dataset company is named
- **WHEN** a response contains a common name or ticker belonging to either non-target dataset company
- **THEN** target-company identity fails

### Requirement: Cited financial-token fidelity
The system SHALL independently check each monetary value, percentage, and explicit calendar date in a bullet and require its exact surface text to occur in at least one paragraph cited by that bullet.

#### Scenario: Financial tokens occur in cited evidence
- **WHEN** every recognized monetary value, percentage, and explicit calendar date in a bullet appears verbatim in at least one of that bullet's cited paragraphs
- **THEN** cited financial-token fidelity passes for that bullet

#### Scenario: Correct transcript value cites the wrong paragraph
- **WHEN** a recognized financial token occurs elsewhere in the transcript but not in any paragraph cited by its bullet
- **THEN** cited financial-token fidelity fails for that token

#### Scenario: Bullet contains no recognized financial token
- **WHEN** a bullet contains no monetary value, percentage, or explicit calendar date
- **THEN** cited financial-token fidelity is not penalized for that bullet

### Requirement: Empty and duplicate content diagnostics
The system SHALL report whether any required bullet is empty and whether any two bullet bodies are exact duplicates after removing labels, trailing citations, and insignificant whitespace.

#### Scenario: Required bullet is empty
- **WHEN** a required label has no content before its trailing citation area
- **THEN** the empty-content diagnostic fails for that category

#### Scenario: Two bullets repeat the same content
- **WHEN** two normalized bullet bodies are identical
- **THEN** the duplicate-content diagnostic fails and identifies both categories

### Requirement: Independent deterministic diagnostics
The system SHALL preserve separate results for parseability, required structure, word limit, target identity, citation syntax, citation existence, per-bullet citation coverage, cited financial-token fidelity, empty content, and duplicate content.

#### Scenario: One property fails
- **WHEN** a parseable response satisfies all deterministic properties except its word limit
- **THEN** the word-limit diagnostic fails without forcing otherwise passing component diagnostics to fail

#### Scenario: Response cannot be parsed into the contract
- **WHEN** the response cannot be parsed into labeled bullets
- **THEN** parseability fails and every diagnostic that requires parsed bullets reports failure or not-applicable rather than fabricating parsed content

### Requirement: Deterministic scope boundary
The milestone 4A diagnostics SHALL NOT claim to score semantic completeness, materiality, factual entailment, relevance beyond the fixed category contract, or overall summary quality.

#### Scenario: Fluent unsupported statement has valid citation syntax
- **WHEN** a statement has a valid existing paragraph citation but the cited paragraph does not semantically support the statement and contains no mismatched recognized financial token
- **THEN** deterministic citation diagnostics may pass without representing the statement as factually supported

### Requirement: Auditable sample and score records
The system SHALL retain the target ticker, fiscal period, report date, source file, summary contract, complete model response, and all component diagnostic details in the Inspect sample or score records.

#### Scenario: Reviewer investigates a failed sample
- **WHEN** a reviewer opens the Inspect log for a milestone 4A run
- **THEN** the reviewer can recover the full response, source identity, contract, cited paragraph references, and each component result needed to reproduce the deterministic checks

### Requirement: Repeatable baseline-model comparison
The system SHALL document how to discover and test the task and run it unchanged against `ollama/gemma4:e2b` and `ollama/qwen3.5:4b` with fixed generation settings and preserved sample logs.

#### Scenario: User compares baseline models
- **WHEN** Ollama is running and both documented model tags are installed
- **THEN** the user can run each model against the same fixtures, prompt, contract, sample order, generation settings, and deterministic diagnostics
