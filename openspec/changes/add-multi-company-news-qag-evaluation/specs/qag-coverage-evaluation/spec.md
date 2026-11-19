# Spec Delta

## ADDED Requirements

### Requirement: Three news end-to-end QAG samples
Milestone 4E SHALL provide one stable end-to-end sample for each frozen AAPL, GOOGL, and MSFT article. Each sample SHALL generate one eligible structured news summary and execute independent source-derived coverage and summary-derived alignment paths over that unchanged summary.

#### Scenario: One ticker is selected
- **WHEN** a user filters the task to one stable Milestone 4E sample
- **THEN** only that article's summary and QAG pipeline execute

#### Scenario: Complete epoch is selected
- **WHEN** the task runs without a sample filter
- **THEN** all three ticker samples execute independently

### Requirement: News summary eligibility gate
Downstream news QAG SHALL execute only when summary generation succeeds and the response has valid JSON, the exact four-category structural schema, and required central-category claim text. Structural schema validity SHALL validate keys and claim shape without imposing word, total-claim, or per-category claim-count limits. Every failed attempt and gate reason SHALL remain available, and both QAG paths SHALL be unavailable rather than scored as zero.

#### Scenario: Candidate summary is ineligible
- **WHEN** summary generation fails or cannot provide the exact usable structure
- **THEN** no question or answer calls occur for that sample and both paths record `not_executed`

#### Scenario: Non-gating telemetry fails
- **WHEN** a structurally usable summary exceeds a budget or has another designated non-gating deterministic failure
- **THEN** QAG executes and the failed diagnostic remains visible beside its results

#### Scenario: Article emphasis exceeds a category target
- **WHEN** a structurally valid summary contains more than two well-formed claims in a category because the article materially emphasizes that category
- **THEN** the per-category claim-count diagnostic fails while the summary remains eligible for QAG

### Requirement: Materiality-budgeted source proposition generation
The news source generator SHALL create closed declarative propositions for the most material ticker-relevant information an existing position holder could reasonably expect within the summary's claim and word budget. It SHALL NOT target exhaustive article recall or immaterial detail.

#### Scenario: Article contains minor detail
- **WHEN** a fact is true but not decision-relevant under the position-monitoring task and information budget
- **THEN** the generator omits it from the coverage inventory

#### Scenario: Material fact is selected
- **WHEN** a fact could materially change understanding of target operations, finances, strategy, competition, or risk
- **THEN** the generator expresses it as an atomic source-supported proposition

### Requirement: Proportionate news inventory sizes
The source prompt SHALL target eight propositions and diagnose six through ten as count-compliant. The summary prompt SHALL target one proposition for each atomic summary claim and diagnose whether the proposition count equals the visible claim count. Count failures SHALL not suppress structurally usable items.

#### Scenario: Source inventory is oversized
- **WHEN** more than ten usable source propositions are generated
- **THEN** the count diagnostic fails while otherwise usable items remain eligible for paired answering

#### Scenario: Summary has four claims
- **WHEN** the visible structured summary contains four atomic claims
- **THEN** the generator is directed to return four propositions and count equality is reported

### Requirement: News category vocabulary
Source- and summary-derived proposition inventories SHALL use `material_developments`, `target_company_significance`, `comparative_context`, and `uncertainties_and_watch_items`. Category breadth diagnostics SHALL reflect categories materially present in the generating context and SHALL NOT require propositions for empty categories.

#### Scenario: Summary category is empty
- **WHEN** a valid structured summary has no claims in one category
- **THEN** summary-derived generation does not fail merely because that category has no proposition

#### Scenario: Present category is ignored
- **WHEN** material generating-context content exists for a category but no proposition represents it
- **THEN** the applicable category-presence diagnostic fails

### Requirement: Atomic news proposition fidelity
Every generated proposition SHALL be independently understandable and preserve applicable entity, claimant, target, date or period, units, currency, comparison basis, qualification, direction, and factual status. A proposition SHALL distinguish reported fact, company statement or guidance, analyst view, journalistic analysis, estimate, and uncertainty when material.

#### Scenario: Multi-company comparison is generated
- **WHEN** a proposition expresses a target-versus-comparator relationship
- **THEN** both subjects, their respective values, and the comparison direction remain unambiguous

#### Scenario: Attributed analysis is generated
- **WHEN** an article author or analyst supplies an interpretation
- **THEN** the proposition preserves the claimant rather than converting the interpretation into an unattributed fact

### Requirement: News source evidence in generation
Every source-derived proposition SHALL include one or more valid frozen evidence-unit identifiers supporting the complete claim. Evidence SHALL remain diagnostic metadata and SHALL NOT be exposed to answer trials.

#### Scenario: Source proposition is generated
- **WHEN** a structurally usable source-derived item is returned
- **THEN** its evidence identifiers can be validated against the frozen article before paired answering

### Requirement: Structured-summary proposition generation
The summary-derived generator SHALL consume the visible category and claim text from the eligible structured response, omit citations from its visible input, and generate atomic propositions only for claims actually expressed by that summary.

#### Scenario: Summary contains several claims
- **WHEN** the alignment inventory is generated
- **THEN** proposition meaning can be traced to non-empty summary claims without adding source facts or outside knowledge

### Requirement: News-specific closed answering
Every usable proposition SHALL receive fresh, independent source and summary trials with the exact `yes`, `no`, or `idk` response contract. The answer prompt SHALL state that entity, claimant, factual status, time, units, comparison basis, and qualification are part of whether the context supports a proposition.

#### Scenario: Claimant differs
- **WHEN** context says an analyst forecasts a result but the proposition says the company forecasts it
- **THEN** the answerer does not return `yes` solely because the forecast value matches

#### Scenario: Subject differs
- **WHEN** context supplies a fact for a comparator or sector but the proposition assigns it to the target
- **THEN** the answerer treats the attribution mismatch as contradiction when incompatible or `idk` when target information is absent

#### Scenario: Context is silent
- **WHEN** context neither supports nor contradicts the complete proposition
- **THEN** the answer is `idk`

### Requirement: Preserved paired metrics and outcomes
Milestone 4E SHALL calculate coverage and alignment with the established paired-context formulas and preserve numerator, denominator, value, generating-context yes rate, malformed counts, non-evaluable counts, and paired outcome counts separately.

#### Scenario: Source material is omitted
- **WHEN** a source-derived proposition receives source `yes` and summary `idk`
- **THEN** it contributes to the coverage omission outcome

#### Scenario: Summary attribution is unsupported
- **WHEN** a summary-derived proposition receives summary `yes` and source `idk`
- **THEN** it contributes to the unsupported alignment outcome

### Requirement: Independent news model roles
The news summarizer, question-generator, and answerer roles SHALL be independently configurable. Each omitted role SHALL resolve to the task model, and requested and resolved identities and role-specific settings SHALL be retained.

#### Scenario: No role overrides are supplied
- **WHEN** the task runs with only a task model
- **THEN** that model performs all three roles

#### Scenario: Roles are overridden
- **WHEN** one or more explicit role models are supplied
- **THEN** each call uses its assigned model and the audit record identifies the assignment

### Requirement: News path failure isolation
A runtime or generation failure inside one eligible summary's QAG path SHALL NOT prevent the other path or remaining independent trials from executing when their required inputs remain valid.

#### Scenario: Coverage generation fails
- **WHEN** the source inventory is unusable
- **THEN** alignment still executes and coverage remains unavailable with its failure details

#### Scenario: One answer call fails
- **WHEN** one proposition-context trial raises a runtime error
- **THEN** it becomes non-evaluable and all remaining independent trials continue

### Requirement: News stratification and audit record
Results SHALL remain stratifiable by ticker, article identity and type, path, news category, answer outcome, summarizer model, generator model, and answerer model. Every prompt, raw and parsed output, diagnostic, proposition, evidence reference, trial, failure, timing, and aggregate calculation SHALL be retained.

#### Scenario: Metric is investigated
- **WHEN** a reviewer traces a ticker's coverage or alignment result
- **THEN** every included, excluded, malformed, and failed item can be reconstructed from frozen inputs through aggregation

### Requirement: News transfer interpretation boundary
Milestone 4E SHALL apply the established QAG method to three selected financial-news fixtures without creating a new controlled-error benchmark, claiming general news-domain validation, importing transcript scores into news metrics, or emitting one combined quality score.

#### Scenario: Results are documented
- **WHEN** Milestone 4E findings are summarized
- **THEN** conclusions are limited to observed transfer behavior for the selected article type and fixtures, with coverage, alignment, contamination, and contract telemetry reported separately
