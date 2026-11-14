# Spec Delta

## ADDED Requirements

### Requirement: Model-generated-summary QAG samples
Milestone 4D SHALL provide one stable sample for each frozen AAPL, MSFT, and GOOG transcript. Each sample SHALL generate one candidate structured summary and, when eligible, execute the established end-to-end coverage and alignment paths against that candidate.

#### Scenario: One ticker is selected
- **WHEN** a user selects one Milestone 4D sample by its stable identifier
- **THEN** only that ticker's summary-generation and eligible QAG pipeline executes

#### Scenario: Complete epoch is selected
- **WHEN** a user runs Milestone 4D without a sample filter
- **THEN** all three ticker samples execute independently

### Requirement: Unchanged generated-summary handoff
An eligible candidate SHALL be passed to QAG as the complete parsed structured summary produced by the summarizer, without paraphrasing, category rewriting, citation removal, or other semantic transformation.

#### Scenario: Coverage path consumes the candidate
- **WHEN** a source-derived proposition is answered against an eligible candidate summary
- **THEN** its summary context is built from the generated category content under the same formatting boundary used by 4C.5

#### Scenario: Alignment path consumes the candidate
- **WHEN** the alignment inventory is generated and answered
- **THEN** the question generator and answerer receive the generated summary under the same summary-context boundaries used by 4C.5

### Requirement: Three independently configurable model roles
The summarizer, question generator, and answerer model roles SHALL be independently configurable. Every omitted role SHALL resolve to the task model, permitting one, two, or three distinct resolved models without changing the evaluation contract.

#### Scenario: No role override is provided
- **WHEN** Milestone 4D runs with only the task model configured
- **THEN** the task model performs summary generation, question generation, and answering

#### Scenario: Some roles are overridden
- **WHEN** one or more explicit summarizer, generator, or answerer model overrides are supplied
- **THEN** every call uses its assigned resolved role and the task can contain two or three distinct models

#### Scenario: Roles share an override
- **WHEN** two explicit roles are assigned the same model identifier
- **THEN** they use that model independently while their role identities and call records remain distinct

### Requirement: Generated-summary QAG parity
For an eligible candidate, Milestone 4D SHALL preserve the 4C.5 question-generation contracts, independent paired answer trials, proposition-usability rules, coverage and alignment calculations, contamination diagnostics, strata, and interpretation boundaries.

#### Scenario: Eligible summary completes QAG
- **WHEN** both paths execute without generation or answer-call failures
- **THEN** the sample exposes the same QAG metrics, counts, outcomes, and traceability available for a 4C.5 fixed summary

#### Scenario: QAG path fails after eligibility
- **WHEN** one QAG generation path or individual answer call fails
- **THEN** the established 4C.5 path and trial failure-isolation behavior remains in effect

#### Scenario: Summary models are compared
- **WHEN** candidate results are reported
- **THEN** coverage, alignment, deterministic summary diagnostics, contamination, and operational telemetry remain separate rather than being collapsed into one summary-quality score

### Requirement: Ineligible-summary short circuit
When candidate-summary generation fails or the response does not pass the structural eligibility gate, Milestone 4D SHALL retain the summary attempt, skip both QAG paths, and report their headline metrics as unavailable.

#### Scenario: Summary call raises an error
- **WHEN** the summarizer call fails before producing a response
- **THEN** the call error and timing are retained and no QAG calls are attempted

#### Scenario: Summary response is structurally invalid
- **WHEN** the retained response fails JSON or exact structured-summary schema validation
- **THEN** both QAG paths are marked not executed because of summary ineligibility rather than recorded as low coverage or alignment

### Requirement: Generated-summary audit and reporting
Each sample SHALL retain summary-generation evidence alongside the complete 4C.5 audit hierarchy, and results SHALL remain stratifiable by ticker, QAG path, summarizer model, generator model, and answerer model.

#### Scenario: Candidate metric is investigated
- **WHEN** a reviewer inspects coverage or alignment for a generated summary
- **THEN** the exact summary prompt and output, gate decision, deterministic diagnostics, role identities and settings, QAG traces, aggregate calculations, errors, call counts, and timings can be reconstructed

#### Scenario: Summary is ineligible
- **WHEN** no QAG calls are made
- **THEN** attempted, completed, failed, and skipped call counts distinguish the summary attempt from the unexecuted downstream pipeline
