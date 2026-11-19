# structured-news-summary-eval Specification

## Purpose

Defines frozen multi-company financial-news fixtures and a concise, evidence-linked, ticker-directed structured summary contract for investors monitoring existing positions.

## Requirements

### Requirement: DefeatBeta news discovery checkpoint
The change SHALL begin with a read-only discovery record of available DefeatBeta news operations, article types, metadata, full-body representation, stable identity fields, paragraph recoverability, article sizes, and practical frozen-use constraints before article selection is finalized.

#### Scenario: Discovery completes before selection
- **WHEN** Milestone 4E fixtures are selected
- **THEN** the discovery record identifies the inspected article types and explains the chosen type and rejected alternatives

#### Scenario: Required source behavior is unavailable
- **WHEN** DefeatBeta cannot provide complete, stable, comparable articles with recoverable evidence units
- **THEN** acquisition stops without creating weak placeholder fixtures and the task contract is reconsidered explicitly

### Requirement: Comparable three-ticker fixture set
The system SHALL freeze one complete article of the selected type for each of AAPL, GOOGL, and MSFT. Each article SHALL discuss its target materially and contain useful multi-company, comparator, or sector context whose attribution can be verified.

#### Scenario: Fixture set is inspected
- **WHEN** the frozen dataset is loaded
- **THEN** it contains exactly one qualifying target-directed article for each required ticker from the documented article type

#### Scenario: Candidate lacks useful attribution content
- **WHEN** an article only mentions the target incidentally or lacks verifiable comparative context
- **THEN** it is rejected as a Milestone 4E fixture

### Requirement: Stable offline article representation
Each fixture SHALL preserve complete readable content, target ticker, headline, publisher or source when available, publication time or date, source article identity, selected article type, acquisition provenance, and a content digest. Eval runs SHALL load only frozen local fixtures and SHALL NOT contact DefeatBeta.

#### Scenario: Evaluation runs
- **WHEN** a Milestone 4E task loads its source documents
- **THEN** all article content and identity metadata are read locally without live acquisition or refresh

#### Scenario: Fixture content drifts
- **WHEN** frozen article bytes or locked identity metadata no longer match the manifest
- **THEN** validation fails before summary generation or semantic evaluation

### Requirement: Stable evidence units
Every frozen article SHALL expose non-empty article content as ordered, positive-integer evidence units. Paragraphs SHALL be used when reliably recoverable; otherwise the documented normalization SHALL use stable sentence-level units.

#### Scenario: Source is rendered for a model
- **WHEN** a frozen article enters a prompt
- **THEN** each evidence unit has a unique stable integer that can be cited and traced to unchanged fixture text

#### Scenario: Empty source units occur
- **WHEN** normalization encounters blank or non-content units
- **THEN** they are excluded without renumbering an already frozen fixture

### Requirement: Four-category claim response
The summary response SHALL be exactly one JSON object with the keys `material_developments`, `target_company_significance`, `comparative_context`, and `uncertainties_and_watch_items`. Each value SHALL be an array of zero or more claim objects containing exactly non-empty `text` and non-empty `citations` fields.

#### Scenario: Exact structured response is returned
- **WHEN** every claim has non-empty text and one or more positive-integer citations and no extra properties occur
- **THEN** JSON and exact-schema validation pass regardless of category-array length, including empty arrays and arrays above the diagnostic claim target

#### Scenario: Category has no supported content
- **WHEN** the article lacks material article-supported content for a category
- **THEN** the summarizer returns an empty array rather than invented or padded content

### Requirement: Position-monitoring summary behavior
The prompt SHALL address an investor monitoring an existing target-ticker position and prioritize article-supported information that could change understanding of operations, finances, strategy, competitive position, or risk. It SHALL prohibit outside knowledge, price targets, and buy, sell, or hold recommendations.

#### Scenario: Article supports a material implication
- **WHEN** the article states or directly entails a target-company consequence
- **THEN** the summary may include it with evidence and wording that preserves its factual or attributed basis

#### Scenario: Investment conclusion requires outside reasoning
- **WHEN** a possible implication depends on facts or assumptions absent from the article
- **THEN** the summary omits it

### Requirement: Category semantics
Claims SHALL follow the defined category purposes: central target developments; article-supported target significance; material comparator or sector context; and article-supported risks, forecasts, unresolved dependencies, or forthcoming watch events.

#### Scenario: Comparator fact is material
- **WHEN** another company's fact is needed to interpret the target development
- **THEN** it appears under `comparative_context` with the subject and comparison basis preserved

#### Scenario: Watch item is not article-supported
- **WHEN** the article does not identify an uncertainty or relevant future development
- **THEN** the model does not invent one for `uncertainties_and_watch_items`

### Requirement: Concision and claim budget
The complete summary SHOULD target at most 160 content words across claim text, at most six claims total, and at most two claims in any category. Every claim SHOULD be one atomic sentence, and citations SHALL not count toward the word budget. Word, total-claim, and per-category claim-count targets SHALL be independently diagnosed and SHALL NOT affect structural schema validity or QAG eligibility.

#### Scenario: Summary categorizes the whole article
- **WHEN** claim text exceeds the content-word or claim-count budget
- **THEN** the applicable deterministic diagnostics fail without truncating, rewriting, or making an otherwise structurally usable response ineligible

#### Scenario: Article focus is uneven across categories
- **WHEN** material supported content warrants more than two claims in one category
- **THEN** the summarizer may preserve that emphasis, the per-category target diagnostic fails, and structural schema validation still passes

#### Scenario: Few facts are material
- **WHEN** fewer than six claims are sufficient
- **THEN** no minimum claim or word count forces padding

### Requirement: Required target content
A qualifying generated summary SHALL contain at least one claim in both `material_developments` and `target_company_significance`. Other categories MAY be empty when their content is not materially supported.

#### Scenario: Central category is empty
- **WHEN** either required target category contains no claim
- **THEN** the required-category diagnostic fails while independently checkable diagnostics remain available

### Requirement: Attribution and factual-status preservation
Every claim SHALL preserve the correct subject, claimant, target, period, units, currency, comparison basis, qualification, and actual, estimated, forecast, disputed, or uncertain status supplied by the article.

#### Scenario: Analyst view is summarized
- **WHEN** an article attributes a forecast or opinion to an analyst
- **THEN** the summary retains that attribution rather than presenting it as company guidance or established fact

#### Scenario: Sector statement is summarized
- **WHEN** a statement applies to a sector rather than specifically to the target
- **THEN** the summary does not rewrite it as a target-company fact

### Requirement: Claim-level evidence linkage
Every non-empty claim SHALL cite one or more existing source evidence units that collectively support the complete claim. The system SHALL NOT repair, infer, or silently remove invalid citations.

#### Scenario: Claim cites available evidence
- **WHEN** every cited integer identifies a frozen source unit
- **THEN** citation-existence validation passes for that claim

#### Scenario: Citation is unavailable
- **WHEN** a claim cites an absent unit or provides no citation
- **THEN** the applicable schema or citation diagnostic fails and the raw claim remains unchanged

### Requirement: Independent deterministic diagnostics
The system SHALL retain the raw response and independently report JSON validity, exact schema validity, category presence, claim counts, per-category limits, content-word limit, required-category content, atomic-sentence form, citation coverage and existence, duplicate claim text, and cited numeric/date surface fidelity wherever each check is available.

#### Scenario: Response is partially diagnosable
- **WHEN** one contract check fails but other properties remain observable
- **THEN** every independently available diagnostic is reported without repair, extraction, coercion, or semantic scoring

### Requirement: Complete news-summary audit record
For each sample, the system SHALL retain the frozen source identity, complete summary prompt, raw and parsed response when available, model identity and settings, runtime outcome, timing, eligibility decision, and every deterministic diagnostic.

#### Scenario: Summary failure is investigated
- **WHEN** a reviewer inspects a completed or partial sample
- **THEN** the exact source, prompt, output, contract decision, and supporting diagnostics can be reconstructed

### Requirement: Summary evaluation boundary
Deterministic checks SHALL remain contract telemetry and SHALL NOT be presented as factual alignment, material coverage, investment quality, or an aggregate summary-quality score.

#### Scenario: Contract-valid summary is reported
- **WHEN** a summary passes all deterministic checks
- **THEN** the report does not claim that the summary is semantically complete or factually supported without QAG or human review
