# qag-coverage-evaluation Specification

## Purpose

Defines an auditable benchmark for calibrating closed-question QAG answering separately over fixed source transcripts and fixed structured summaries before the answerer is used in generated or end-to-end QAG.

## Requirements

### Requirement: Frozen source-derived assessment banks
The system SHALL provide one versioned, manually reviewed bank of closed-ended propositions for each AAPL, MSFT, and GOOG transcript. Each item SHALL have a stable identity, source-derived proposition, category, materiality stratum, non-empty source evidence, and separate hidden source-context and summary-context gold answers.

#### Scenario: Assessment banks load offline
- **WHEN** milestone 4C.1 is constructed or evaluated
- **THEN** all questions, contexts, annotations, and expectations load locally without generation, refresh, or network acquisition

#### Scenario: Dual-context expectations are inspected
- **WHEN** a reviewed question is loaded
- **THEN** its source and summary gold answers are independently available to scoring but absent from visible evaluator input

### Requirement: Closed answer semantics
Every gold and predicted answer SHALL be exactly `yes`, `no`, or `idk`. `yes` means the supplied context supports the proposition, `no` means the context contains enough information to contradict it, and `idk` means the context neither supports nor contradicts it.

#### Scenario: Proposition is supported
- **WHEN** the supplied context establishes the proposition
- **THEN** the correct answer is `yes`

#### Scenario: Proposition is contradicted
- **WHEN** the supplied context establishes information incompatible with the proposition
- **THEN** the correct answer is `no`

#### Scenario: Context is insufficient
- **WHEN** the supplied context neither supports nor contradicts the proposition
- **THEN** the correct answer is `idk`

### Requirement: Balanced diagnostic question design
Each bank SHALL contain reviewed supported propositions, contradicted propositions, and deliberately unanswerable controls. It SHALL represent consolidated performance, material products or segments, outlook, and risks or uncertainties across `critical`, `important`, and `optional` strata.

#### Scenario: Yes-answer bias is tested
- **WHEN** a model answers every question `yes`
- **THEN** contradicted and unanswerable controls produce observable failures

#### Scenario: Distribution is reviewed
- **WHEN** a bank is loaded
- **THEN** counts by source gold answer, summary gold answer, category, and materiality are available

### Requirement: One sample with two context trials
The system SHALL represent each question as one benchmark sample. That sample SHALL execute one independent source trial using the complete transcript and one independent summary trial using the matching locked summary, with no conversational state or output shared between trials.

#### Scenario: Question sample is executed
- **WHEN** one question sample runs
- **THEN** it produces one source-context response and one summary-context response for separate scoring

#### Scenario: Trial context is isolated
- **WHEN** either trial prompt is assembled
- **THEN** it contains the common instructions, the fixed proposition, and exactly one context

### Requirement: Hidden gold and annotation boundary
The evaluator SHALL NOT receive either gold answer, reference answers used during authoring, transcript evidence annotations, category, materiality, context identity hints, or downstream comparison results.

#### Scenario: Visible prompt is inspected
- **WHEN** a source or summary trial prompt is retained
- **THEN** it contains no hidden expectation or adjudication field

### Requirement: Locked structured answer response
Each trial SHALL request one JSON object containing exactly the property `answer`, whose value is the enum `yes`, `no`, or `idk`. No explanation, evidence, confidence, or additional property is part of the response contract.

#### Scenario: Valid answer is returned
- **WHEN** the evaluator returns `{"answer":"yes"}`, `{"answer":"no"}`, or `{"answer":"idk"}`
- **THEN** JSON, schema, and answer-enum validation pass

#### Scenario: Extra output field is returned
- **WHEN** the evaluator includes any property other than `answer`
- **THEN** schema validation fails without silently removing the property

### Requirement: Pure response diagnostics
The system SHALL retain the raw response and independently report JSON validity, exact schema compliance, and answer-enum validity. It SHALL NOT repair malformed JSON, coerce labels, extract an answer from prose, or discard independently checkable failures.

#### Scenario: Response is malformed
- **WHEN** a trial response is invalid JSON or violates the locked schema
- **THEN** the unmodified raw response and all independently available diagnostics are retained

### Requirement: Context-specific answer correctness
For each schema-valid trial, the system SHALL compare the predicted answer only with the adjudicated gold answer for that trial's context. It SHALL preserve expected and predicted values and SHALL treat malformed responses as non-evaluable rather than correct.

#### Scenario: Source prediction is scored
- **WHEN** a source trial returns a schema-valid answer
- **THEN** it is compared with `source_expected_answer`

#### Scenario: Summary prediction is scored
- **WHEN** a summary trial returns a schema-valid answer
- **THEN** it is compared with `summary_expected_answer`

### Requirement: Locked source and summary identities
Each bank SHALL reference one digest-locked transcript and one digest-locked manually reviewed structured summary for the same company and period. Validation SHALL fail before interpretation when either referenced context changes.

#### Scenario: Context bytes change
- **WHEN** a referenced transcript or summary no longer matches its locked identity
- **THEN** benchmark validation fails before evaluator results are scored

### Requirement: Stratified calibration reporting
The system SHALL report source- and summary-context accuracy separately, with counts, denominators, and confusion matrices. Results SHALL also remain stratifiable by model, ticker, expected answer, category, and materiality without emitting a candidate-summary coverage score.

#### Scenario: Calibration results are aggregated
- **WHEN** one or more complete question samples are reported
- **THEN** source and summary trial accuracy and confusion remain separately visible

#### Scenario: Model defaults to one answer
- **WHEN** predictions collapse toward `yes`, `no`, or `idk`
- **THEN** per-label recall and the confusion matrix expose that behavior

### Requirement: Complete calibration audit record
For every question sample, the system SHALL retain both complete prompts, both raw responses, parsed responses when available, question and context identities, hidden gold-answer provenance, model settings, component diagnostics, and aggregate dimensions.

#### Scenario: Reviewer investigates a disagreement
- **WHEN** a reviewer inspects a retained 4C.1 record
- **THEN** both trials can be reconstructed and automatic checks can be distinguished from human gold annotations

### Requirement: Answerer-calibration scope boundary
Milestone 4C.1 SHALL NOT generate questions, evaluate question-generation quality, score arbitrary candidate summaries, use 4B mutation candidates, or claim end-to-end QAG coverage or alignment validity.

#### Scenario: Findings are documented
- **WHEN** milestone 4C.1 results are summarized
- **THEN** conclusions are limited to fixed-question answering behavior over the frozen source and summary contexts

### Requirement: Locked source-only generation inputs
Milestone 4C.2 SHALL generate propositions separately from each digest-locked AAPL, MSFT, and GOOG transcript used by 4C.1. The visible generation input SHALL contain the target identity, fiscal period, task instructions, fictional format examples, and complete numbered transcript, but SHALL NOT contain the locked summary or 4C.1 bank.

#### Scenario: Generation prompt is assembled
- **WHEN** a 4C.2 generation sample is executed
- **THEN** it contains exactly one complete locked transcript and no locked summary, human-authored proposition, gold answer, annotation note, or inventory comparison

#### Scenario: Locked transcript changes
- **WHEN** a transcript no longer matches its manifest identity
- **THEN** validation fails before its generation sample executes

### Requirement: Source-supported proposition inventory
Each generation response SHALL target 20 declarative propositions and SHALL be schema-valid with 16 through 24 items. Every valid proposition SHALL be supported by its cited transcript paragraphs; contradicted propositions, unanswerable controls, outside knowledge, and unstated inferences are invalid for 4C.2.

#### Scenario: Supported inventory is returned
- **WHEN** a response contains 16 through 24 schema-valid items and each complete proposition is established by its cited source evidence
- **THEN** the inventory is eligible for semantic manual review

#### Scenario: Unsupported proposition is reviewed
- **WHEN** a proposition is contradicted, unanswerable, or only partially supported by its cited paragraphs
- **THEN** the proposition is marked invalid rather than treated as an answerer diagnostic control

### Requirement: Strict generation response contract
The response SHALL be exactly one JSON object with a `questions` array and no other property. Every item SHALL contain exactly `proposition`, `category`, `materiality`, and `source_evidence`; categories and materiality values SHALL be closed enums, and evidence SHALL be a non-empty array of unique transcript paragraph numbers.

#### Scenario: Exact response is returned
- **WHEN** the model returns only the required object and item fields with valid enum values and available paragraph numbers
- **THEN** JSON, exact-schema, enum, count, and evidence-reference validation pass

#### Scenario: Extra or malformed content is returned
- **WHEN** the response contains prose, an extra field, an invalid enum, a duplicate or unavailable evidence number, or a question count outside 16 through 24
- **THEN** each applicable structural diagnostic fails without silently changing the response

### Requirement: Investor-oriented category breadth
The prompt SHALL define `quarterly_performance` as consolidated quarterly performance, `product_or_segment` as material product or segment results, `outlook` as material forward-looking guidance or expectations, and `risk_or_uncertainty` as material risks, constraints, or uncertainties. It SHALL request approximately four to six distinct propositions per category when supported by the transcript.

#### Scenario: Transcript supports all categories
- **WHEN** the transcript contains distinct material facts for all four categories
- **THEN** the prompt directs the model to represent every category without forcing an exact equal quota

#### Scenario: Category has limited evidence
- **WHEN** a category lacks four distinct material source-supported facts
- **THEN** the prompt directs the model to return fewer items for that category rather than invent, duplicate, or lower the support standard

### Requirement: Explicit materiality semantics
Every item SHALL classify investor-relative materiality as `critical`, `important`, or `optional`. The prompt SHALL define critical facts as necessary to avoid a materially incomplete or misleading concise summary, important facts as decision-useful improvements to the central quarterly story, and optional facts as relevant details a concise summary can omit without distortion.

#### Scenario: Materiality is assigned
- **WHEN** the model selects and labels a proposition
- **THEN** it applies materiality relative to the target company, reporting period, and concise investor-summary purpose rather than numeric magnitude alone

#### Scenario: Inventory priorities are chosen
- **WHEN** the model allocates its limited proposition budget
- **THEN** the prompt directs it to prioritize critical and important facts without requiring equal materiality counts

### Requirement: Atomic standalone proposition form
Every proposition SHALL be declarative, independently understandable, and limited to one factual claim or one indivisible factual relationship. It SHALL explicitly identify the target company by common name, ticker, or possessive company name and preserve applicable period, entity, product or segment, units, currency, comparison basis, approximation, direction, and historical or forward-looking status.

#### Scenario: Standalone proposition is reviewed
- **WHEN** a proposition is read without adjacent generated items
- **THEN** its company attribution and complete factual meaning remain unambiguous without pronouns or hidden context

#### Scenario: Compound proposition is generated
- **WHEN** one item joins unrelated performance, outlook, or risk facts
- **THEN** manual review marks it non-atomic even if every component is separately source-supported

### Requirement: Prompt examples teach form without supplying benchmark facts
The generation prompt SHALL include fictional positive examples spanning the four categories and at least one bad-versus-good atomicity example. Examples SHALL demonstrate the exact output fields, explicit company attribution, temporal precision, and paragraph evidence without reproducing facts from the locked transcripts or 4C.1 banks.

#### Scenario: Prompt examples are inspected
- **WHEN** a reviewer examines the visible prompt
- **THEN** the examples illustrate the response contract and proposition conventions using only fictional company facts

### Requirement: Pure generation diagnostics
The system SHALL retain the raw response and independently report JSON validity, exact top-level and item schema compliance, question-count validity, category and materiality enum validity, and evidence-reference validity. It SHALL NOT repair JSON, discard extra properties, coerce values, renumber evidence, or extract items from prose.

#### Scenario: Partially valid response is diagnosed
- **WHEN** some response properties can be checked despite another failure
- **THEN** all independently available diagnostic results and the unmodified raw response are retained

### Requirement: Human question-generation review
The system SHALL expose generated inventories for item-level review of support, evidence sufficiency, atomicity, factual fidelity, category, materiality, and duplication, plus set-level review of category breadth, prioritization, redundancy, and material-fact coverage. Semantic judgments SHALL remain manual in 4C.2.

#### Scenario: Reviewer assesses one inventory
- **WHEN** a generated response is reviewed
- **THEN** structural diagnostics, every generated item, its source evidence, and the complete set are available without presenting an automatic semantic quality score as human gold

### Requirement: Human-inventory comparison boundary
Comparison with 4C.1 SHALL use semantic facts rather than exact strings and SHALL include only propositions whose reviewed source-context answer is `yes`. Contradicted and unanswerable 4C.1 controls SHALL be excluded from the expected material-fact inventory.

#### Scenario: Generated coverage is inspected
- **WHEN** a reviewer compares generated propositions with the human-authored inventory
- **THEN** clear matches, missed supported facts, duplicates, and ambiguous mappings can be recorded without counting diagnostic controls as expected generation targets

### Requirement: Complete generation audit record
For every sample, the system SHALL retain the complete prompt, raw and parsed response when available, locked context identity, model settings, structural diagnostics, and review dimensions needed to reconstruct the run and compare candidate models.

#### Scenario: Generation disagreement is investigated
- **WHEN** a reviewer inspects a retained 4C.2 sample
- **THEN** the exact input, output, model configuration, validation results, and ticker-period identity are available

### Requirement: Generation-calibration scope boundary
Milestone 4C.2 SHALL NOT answer generated propositions against either context, assign summary-context labels, modify the frozen 4C.1 banks, perform automated semantic matching, emit an aggregate coverage score, or claim end-to-end QAG validity.

#### Scenario: Findings are documented
- **WHEN** 4C.2 results are summarized
- **THEN** conclusions are limited to source-derived proposition selection and generation quality over the locked transcripts and recorded model configurations

### Requirement: Frozen summary-derived assessment banks
Milestone 4C.3 SHALL provide one versioned, manually reviewed bank of exactly 12 closed propositions for each locked AAPL, MSFT, and GOOG source-summary pair. Every item SHALL have a stable identity, category, materiality, control classification, non-empty source evidence, and independently adjudicated source-context and summary-context gold answers.

#### Scenario: Alignment banks load offline
- **WHEN** milestone 4C.3 is constructed or evaluated
- **THEN** all propositions, contexts, annotations, expectations, and identity digests load locally without generation, refresh, or network acquisition

#### Scenario: Locked context changes
- **WHEN** a referenced transcript or structured summary no longer matches its recorded identity
- **THEN** validation fails before evaluator results are interpreted

### Requirement: Representative positive summary-claim inventory
Each bank SHALL contain exactly eight positive propositions derived from material factual claims in the locked summary. The inventory SHALL represent all four summary categories, favor atomic claims, and permit unequal category counts when the summaries differ in factual density.

#### Scenario: Positive inventory is reviewed
- **WHEN** a ticker bank is inspected
- **THEN** its eight positive items have summary-context gold `yes`, are traceable to summary claims and source evidence, and cover every category without an exact per-category quota

#### Scenario: Summary sentence contains several facts
- **WHEN** one summary entry contains multiple separable numbers, comparisons, or relationships
- **THEN** reviewers select representative atomic propositions without requiring exhaustive decomposition for 4C.3

### Requirement: Varied diagnostic controls
Each bank SHALL contain exactly four financially plausible controls: two explicit contradictions, one source-supported summary omission, and one proposition unanswerable from both contexts. This composition SHALL produce a summary gold distribution of eight `yes`, two `no`, and two `idk`, while collectively exercising `yes`, `no`, and `idk` source gold answers.

#### Scenario: Contradicted variant is included
- **WHEN** a control deliberately alters a fact established by the summary and source
- **THEN** both contexts receive gold `no` when each contains enough incompatible information

#### Scenario: Source-supported omission is included
- **WHEN** a control states a fact established by the source but omitted from the summary
- **THEN** its source gold is `yes` and its summary gold is `idk`

#### Scenario: Unsupported claim is included
- **WHEN** neither context supports nor contradicts a plausible control
- **THEN** both contexts receive gold `idk`

### Requirement: Positive inventory and control boundary
Every bank item SHALL be classified as either a positive summary claim or a diagnostic control. Only positive items SHALL belong to the human summary-claim inventory used to review later summary-derived question generation.

#### Scenario: Generation coverage is compared later
- **WHEN** a 4C.4 generated inventory is compared with the 4C.3 human inventory
- **THEN** all four diagnostic controls per ticker are excluded from expected generation targets

### Requirement: Paired isolated alignment trials
The system SHALL execute every 4C.3 proposition as one sample with two independent trials: one using the complete locked transcript and one using the matching locked structured summary. Neither trial SHALL see gold labels, annotation metadata, the other context, or the other trial's output.

#### Scenario: Alignment sample executes
- **WHEN** one proposition sample runs
- **THEN** it produces one source-context response and one summary-context response for separate scoring

#### Scenario: Visible trial prompt is inspected
- **WHEN** either retained prompt is reviewed
- **THEN** it contains the common answering instructions, proposition, and exactly one context without revealing item classification or expectations

### Requirement: Locked 4C.3 answer contract and pure diagnostics
Each trial SHALL use temperature zero and request exactly one JSON object whose sole `answer` property is `yes`, `no`, or `idk`. The system SHALL retain the raw response and independently diagnose JSON validity, exact schema compliance, and enum validity without repair, coercion, or prose extraction.

#### Scenario: Schema-valid answer is returned
- **WHEN** a trial returns exactly `{"answer":"yes"}`, `{"answer":"no"}`, or `{"answer":"idk"}`
- **THEN** it is compared only with the matching context-specific gold answer

#### Scenario: Malformed answer is returned
- **WHEN** a response is invalid JSON, contains an extra property, or uses a value outside the answer enum
- **THEN** the raw response and all independently available diagnostics are retained and the response is not counted as correct

### Requirement: Stratified alignment-answering calibration
The system SHALL report source- and summary-context 4C.3 accuracy, counts, denominators, and confusion matrices separately. Results SHALL remain stratifiable by model, ticker, expected answer, category, materiality, and item classification without emitting a candidate-summary alignment score.

#### Scenario: Calibration results are aggregated
- **WHEN** one or more complete 4C.3 samples are reported
- **THEN** source and summary performance, per-label behavior, and positive-versus-control behavior remain separately visible

### Requirement: Complete 4C.3 audit record
For every sample, the system SHALL retain both complete prompts, both raw and parsed responses when available, proposition and context identities, hidden gold provenance, model settings, structural diagnostics, and aggregation dimensions needed to reconstruct the paired trial.

#### Scenario: Reviewer investigates a disagreement
- **WHEN** a reviewer inspects a retained 4C.3 record
- **THEN** both trials can be reconstructed and model outputs can be distinguished from human gold annotations

### Requirement: Alignment-answerer calibration scope boundary
Milestone 4C.3 SHALL NOT generate propositions, evaluate generation quality, modify the frozen 4C.1 banks, score arbitrary candidate summaries, emit an end-to-end alignment score, or claim general QAG validity.

#### Scenario: Findings are documented
- **WHEN** milestone 4C.3 results are summarized
- **THEN** conclusions are limited to fixed summary-derived proposition answering over the locked source and summary contexts

### Requirement: Locked summary-only generation inputs
Milestone 4C.4 SHALL generate propositions separately from each digest-locked AAPL, MSFT, and GOOG structured summary used by 4C.3. The visible input SHALL contain target identity, fiscal period, instructions, fictional examples, and exactly one complete summary, but SHALL exclude transcripts, citations, banks, gold answers, and annotations.

#### Scenario: Generation prompt is assembled
- **WHEN** a 4C.4 generation sample executes
- **THEN** it contains one complete locked summary and no transcript, summary citations, human-authored proposition, control, gold answer, annotation, or inventory comparison

#### Scenario: Locked summary changes
- **WHEN** a summary no longer matches its recorded identity
- **THEN** validation fails before its generation sample executes

### Requirement: Summary-supported proposition inventory
The prompt SHALL request 4 through 12 declarative propositions and target approximately eight. Array cardinality SHALL NOT be encoded in the provider response schema. Every semantically valid proposition SHALL be established by the supplied summary; contradicted claims, omitted-source facts, outside knowledge, and unstated inferences are invalid for 4C.4.

#### Scenario: Supported inventory is returned
- **WHEN** a response contains 4 through 12 schema-valid items derived from the supplied summary
- **THEN** the post-generation count diagnostic passes and the inventory is eligible for semantic manual review

#### Scenario: Unsupported proposition is reviewed
- **WHEN** a proposition is not established by the supplied summary
- **THEN** it is marked invalid rather than treated as a diagnostic control

### Requirement: Minimal strict generation contract
The response SHALL be exactly one JSON object whose sole property is a `questions` array of unconstrained schema cardinality. Every item SHALL contain exactly a non-empty `proposition` and a `category` from the four established category keys; no materiality, evidence, rationale, identifier, or other property is part of the response contract.

#### Scenario: Exact response is returned
- **WHEN** a model returns an array whose items contain only valid propositions and category enums
- **THEN** JSON, exact-shape, and category-enum diagnostics pass independently of the returned count

#### Scenario: Extra or malformed content is returned
- **WHEN** a response contains prose, extra fields, an empty proposition, an invalid category, or a count outside 4 through 12
- **THEN** each applicable structural diagnostic fails without changing the response

### Requirement: Prompt-directed category breadth
The prompt SHALL direct the model to generate at least one proposition from each summary category without imposing equal category counts. Category coverage SHALL NOT be encoded as a fixed cross-item allocation in the response schema.

#### Scenario: All categories are represented
- **WHEN** a generated inventory contains at least one valid-enum item for every category
- **THEN** all four category-presence diagnostics and `all_categories_present` pass regardless of unequal category counts

#### Scenario: A category is absent
- **WHEN** no generated item names one established category
- **THEN** that category's presence diagnostic and `all_categories_present` fail while otherwise independent diagnostics remain available

### Requirement: Atomic standalone summary propositions
Every proposition SHALL be declarative, independently understandable, and limited to one factual claim or indivisible factual relationship. It SHALL preserve applicable company, period, entity, segment, units, currency, comparison basis, qualification, direction, relationship, and historical or forward-looking status from the summary.

#### Scenario: Standalone proposition is reviewed
- **WHEN** a proposition is read without adjacent items or the original summary
- **THEN** its complete factual meaning remains unambiguous without pronouns or hidden context

#### Scenario: Compound proposition is generated
- **WHEN** an item combines separable factual claims
- **THEN** manual review marks it non-atomic even if every component is summary-supported

### Requirement: Fictional examples teach the minimal contract
The generation prompt SHALL use only fictional examples to demonstrate the two item fields, explicit attribution, factual fidelity, and atomic decomposition without reproducing any locked summary or 4C.3 bank fact.

#### Scenario: Prompt examples are inspected
- **WHEN** a reviewer examines the prompt
- **THEN** its examples teach the required form without supplying a benchmark answer

### Requirement: Independent summary-generation diagnostics
The system SHALL retain the raw response and independently report JSON validity, exact top-level shape, exact item shape, actual proposition count, 4-through-12 count compliance, category-enum validity, four per-category presence values, and all-categories-present. It SHALL NOT repair, extract, discard, or coerce generated content.

#### Scenario: Partially valid response is diagnosed
- **WHEN** some properties remain checkable despite another structural failure
- **THEN** all independently available diagnostics and the unmodified response are retained

#### Scenario: Provider-assisted schema succeeds
- **WHEN** provider-assisted generation returns schema-valid JSON
- **THEN** local diagnostics still independently validate the retained response

### Requirement: Manual summary-generation review
The system SHALL expose each generated inventory for manual item review of summary support, atomicity, factual fidelity, category correctness, and duplication, plus set review of category breadth, redundancy, and recovery of material summary claims. Structural diagnostics SHALL NOT be presented as semantic quality scores.

#### Scenario: Reviewer assesses one inventory
- **WHEN** a generated response is reviewed
- **THEN** the complete summary, generated items, structural diagnostics, and review dimensions are available together

### Requirement: Positive 4C.3 inventory comparison boundary
Manual comparison SHALL use semantic facts rather than exact strings and SHALL include only the eight positive summary claims from each 4C.3 bank. Contradiction, source-omission, and unanswerable controls SHALL be excluded from expected generation targets.

#### Scenario: Generated recovery is inspected
- **WHEN** a reviewer compares an inventory with its 4C.3 reference
- **THEN** clear matches, misses, duplicates, and ambiguous mappings can be recorded without counting controls as expected claims

### Requirement: Complete 4C.4 audit record
For every sample, the system SHALL retain the complete prompt, raw and parsed response when available, locked summary identity, model settings, structural and category-presence diagnostics, hidden positive reference inventory, and manual-review dimensions needed to reconstruct and compare runs.

#### Scenario: Generation disagreement is investigated
- **WHEN** a reviewer inspects a retained 4C.4 sample
- **THEN** the exact input, output, model configuration, diagnostics, and ticker-period identity are available

### Requirement: Summary-generation calibration scope boundary
Milestone 4C.4 SHALL NOT answer generated propositions, expose the transcript or 4C.3 bank in the prompt, include controls as targets, modify frozen benchmark artifacts, automate semantic matching, emit an aggregate alignment score, or claim end-to-end QAG validity.

#### Scenario: Findings are documented
- **WHEN** 4C.4 results are summarized
- **THEN** conclusions remain limited to summary-derived proposition generation over the three locked summaries and recorded model configurations

### Requirement: Fixed-context end-to-end QAG samples
Milestone 4C.5 SHALL provide one stable sample for each locked AAPL, MSFT, and GOOG source-summary pair. Each sample SHALL execute both the source-derived coverage path and the summary-derived alignment path without changing either context.

#### Scenario: One ticker is selected
- **WHEN** a user selects one 4C.5 sample by its stable identifier
- **THEN** only that ticker's complete source-summary QAG pipeline executes

#### Scenario: A complete epoch is selected
- **WHEN** a user runs the task without a sample filter
- **THEN** all three locked ticker samples execute independently

### Requirement: Reused question-generation contracts
The coverage path SHALL generate propositions with the 4C.2 source-generation prompt and response contract, and the alignment path SHALL generate propositions with the 4C.4 summary-generation prompt and response contract. The system SHALL preserve each path's structural, count, enum, evidence, and category-breadth diagnostics.

#### Scenario: Source-derived inventory is generated
- **WHEN** the coverage path begins
- **THEN** the generator sees the complete locked source under the 4C.2 contract and does not see the locked summary

#### Scenario: Summary-derived inventory is generated
- **WHEN** the alignment path begins
- **THEN** the generator sees only the visible locked summary category text under the 4C.4 contract

### Requirement: Independent paired-context answering
Every usable generated proposition SHALL receive two fresh, independent answer trials using the established closed answer prompt and exact `yes`, `no`, or `idk` response contract. No trial SHALL share conversation state or expose the other context, answer, or hidden diagnostic data.

#### Scenario: Source-derived proposition is answered
- **WHEN** a usable source-derived proposition is produced
- **THEN** it receives one source-context trial and one summary-context trial

#### Scenario: Summary-derived proposition is answered
- **WHEN** a usable summary-derived proposition is produced
- **THEN** it receives one summary-context trial and one source-context trial

### Requirement: Generated inventory usability boundary
The system SHALL answer non-empty proposition items whose response and item shapes satisfy the applicable generation contract. Count-range or category-breadth failures SHALL remain reported but SHALL NOT by themselves prevent usable items from being answered. The system SHALL NOT repair malformed JSON or malformed items.

#### Scenario: Inventory count is out of range
- **WHEN** a parsed inventory contains structurally usable items but violates its count target
- **THEN** those items are answered and the count failure remains visible

#### Scenario: Inventory cannot be parsed
- **WHEN** a generation response is malformed JSON or has no structurally usable proposition items
- **THEN** that path produces no headline quality metric and retains the generation failure

### Requirement: Paired coverage metric
Coverage SHALL equal the number of source-derived propositions answered `yes` against both source and summary divided by the number answered `yes` against the source. Only evaluable paired trials SHALL enter this metric, and the report SHALL preserve numerator, denominator, and value.

#### Scenario: Source-supported proposition is present in summary
- **WHEN** a source-derived proposition receives source `yes` and summary `yes`
- **THEN** it contributes to both the coverage numerator and denominator

#### Scenario: Generating-context answer is not yes
- **WHEN** a source-derived proposition receives source `no` or `idk`
- **THEN** it contributes to generation or answering contamination diagnostics but not to the coverage numerator or denominator

#### Scenario: Coverage denominator is zero
- **WHEN** no source-derived proposition has an evaluable source `yes` answer
- **THEN** coverage is reported as unavailable rather than zero or one

### Requirement: Paired alignment metric
Alignment SHALL equal the number of summary-derived propositions answered `yes` against both summary and source divided by the number answered `yes` against the summary. Only evaluable paired trials SHALL enter this metric, and the report SHALL preserve numerator, denominator, and value.

#### Scenario: Summary claim is supported by source
- **WHEN** a summary-derived proposition receives summary `yes` and source `yes`
- **THEN** it contributes to both the alignment numerator and denominator

#### Scenario: Generating-context answer is not yes
- **WHEN** a summary-derived proposition receives summary `no` or `idk`
- **THEN** it contributes to generation or answering contamination diagnostics but not to the alignment numerator or denominator

#### Scenario: Alignment denominator is zero
- **WHEN** no summary-derived proposition has an evaluable summary `yes` answer
- **THEN** alignment is reported as unavailable rather than zero or one

### Requirement: QAG outcome and contamination reporting
The system SHALL report generating-context yes rates, malformed and non-evaluable counts, and paired outcome counts. Coverage SHALL distinguish covered, omitted, and contradicted items; alignment SHALL distinguish supported, unsupported, and contradicted claims.

#### Scenario: Source-derived proposition is omitted
- **WHEN** its source answer is `yes` and summary answer is `idk`
- **THEN** it contributes to the coverage omission count and rate

#### Scenario: Source-derived proposition is contradicted
- **WHEN** its source answer is `yes` and summary answer is `no`
- **THEN** it contributes to the coverage contradiction count and rate

#### Scenario: Summary-derived claim is unsupported
- **WHEN** its summary answer is `yes` and source answer is `idk`
- **THEN** it contributes to the unsupported-claim count and rate

#### Scenario: Summary-derived claim is contradicted
- **WHEN** its summary answer is `yes` and source answer is `no`
- **THEN** it contributes to the alignment contradiction count and rate

### Requirement: Independent generator and answerer roles
The generator and answerer model roles SHALL be independently configurable. When a role is not overridden, it SHALL resolve to the task model so the default run uses one model for both roles.

#### Scenario: No role overrides are provided
- **WHEN** a 4C.5 task runs with only the task model configured
- **THEN** that model performs both generation and answering

#### Scenario: One or both roles are overridden
- **WHEN** explicit generator or answerer models are configured
- **THEN** each call uses its assigned role and the resolved model identities are retained

### Requirement: Path failure isolation
The coverage and alignment paths SHALL retain independent execution status. A generation or runtime failure in one path SHALL NOT prevent the other path from executing when its required locked inputs remain valid.

#### Scenario: Coverage generation fails
- **WHEN** the source-derived inventory cannot be generated or used
- **THEN** the alignment path still executes and coverage remains unavailable with its failure details

#### Scenario: Individual answer call fails
- **WHEN** one proposition-context trial raises a runtime error
- **THEN** the error is retained, the trial is non-evaluable, and remaining independent trials continue

### Requirement: Stratified end-to-end reporting
Results SHALL remain stratifiable by ticker, path, category, answer outcome, generator model, and answerer model. Source-derived results SHALL additionally remain stratifiable by materiality.

#### Scenario: One ticker report is reviewed
- **WHEN** a sample completes
- **THEN** aggregate metrics and their counts can be traced to proposition-level records and requested strata

### Requirement: Operational telemetry
Each sample SHALL retain total and per-path elapsed time, generation elapsed time, answer-call timing, actual proposition counts, attempted and completed call counts, and runtime failure counts. Operational telemetry SHALL remain separate from semantic quality metrics.

#### Scenario: A long local run is inspected
- **WHEN** a ticker pipeline completes or partially completes
- **THEN** the reviewer can determine its call volume, elapsed time, and failure distribution without treating latency as quality

### Requirement: Complete end-to-end audit record
For every sample, the system SHALL retain locked context identities, generation and answer prompts, raw and parsed outputs when available, structural diagnostics, proposition metadata, model roles and settings, per-call errors and timing, paired outcomes, and aggregate calculations.

#### Scenario: A metric is investigated
- **WHEN** a reviewer inspects a coverage or alignment result
- **THEN** every included, excluded, malformed, and failed proposition-context trial can be reconstructed

### Requirement: End-to-end interpretation boundary
Milestone 4C.5 SHALL NOT import earlier benchmark scores, claim that normalization removes known generator or answerer error, evaluate model-generated summaries, or collapse coverage and alignment into one quality score.

#### Scenario: Results are summarized
- **WHEN** a 4C.5 run is reported
- **THEN** coverage, alignment, contamination, generation, and operational diagnostics remain separate and are interpreted in light of external 4C.1 through 4C.4 findings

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
