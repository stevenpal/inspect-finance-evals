# Spec Delta

## ADDED Requirements

### Requirement: Independently runnable Milestone 5C task
The system SHALL expose Milestone 5C as an independently discoverable Inspect task with 12 locked retrieval-only samples in stable order and SHALL leave Milestones 5A and 5B unchanged.

#### Scenario: Task discovery
- **WHEN** Inspect discovers the project's eval tasks
- **THEN** the Milestone 5C multiple-retrieval task is listed and can run without invoking another Milestone 5 task

#### Scenario: Stable case distribution
- **WHEN** the Milestone 5C dataset is constructed repeatedly from the same revision
- **THEN** it contains six same-tool cases and six mixed-tool cases, with both two-fact and three-fact requests represented in stable order

### Requirement: Retrieval-only independent evidence cases
Every sample SHALL require two or three facts whose calls can be formed from the prompt alone and whose values can be returned without comparison, ranking, thresholding, calculation, or other derived analysis.

#### Scenario: Independent calls
- **WHEN** a sample's required calls are inspected
- **THEN** no required call uses the output of another call as an argument or prerequisite

#### Scenario: No analysis obligation
- **WHEN** a sample prompt and expected answer are inspected
- **THEN** they request and return the individual facts without a comparative, ranked, filtered, calculated, or synthesized conclusion

### Requirement: Reused frozen three-tool environment
Milestone 5C SHALL offer the three Milestone 5B retrieval interfaces over the same versioned local financial world and SHALL perform no network acquisition during evaluation.

#### Scenario: Same-tool retrieval case
- **WHEN** a same-tool sample begins
- **THEN** all required facts are independently retrievable through repeated calls to one of `get_financial_metric`, `get_company_profile`, or `get_market_price`

#### Scenario: Mixed-tool retrieval case
- **WHEN** a mixed-tool sample begins
- **THEN** its required facts are independently retrievable through at least two of the three offered interfaces

#### Scenario: Eval execution is offline
- **WHEN** any Milestone 5C sample or tool runs
- **THEN** it does not contact DefeatBeta, a market-data service, or another live source

### Requirement: Prompt-defined request identities and natural output protocol
Every prompt SHALL assign one unique non-empty `request_id` to each requested fact and state the complete tool-use, grounding, stopping, and final JSON obligations before the first model generation.

#### Scenario: Complete initial contract
- **WHEN** a sample prompt is inspected
- **THEN** it identifies every requested fact and its `request_id`, states that the first assistant response without native calls is final, and requires exactly one result for every requested ID

#### Scenario: No target leakage
- **WHEN** a sample prompt is inspected
- **THEN** it reveals no locked target value, fixture contents, or worked sample-specific tool call

#### Scenario: No constrained decoding or repair
- **WHEN** the agent produces its natural no-call final response
- **THEN** the harness retains and scores that response without passing a provider response schema or requesting a repair generation

### Requirement: Structurally strict unordered results contract
The natural final response SHALL be one JSON object with only a `results` array, where every entry contains only non-empty string fields `request_id` and `value`; array order SHALL NOT affect correctness.

#### Scenario: Structurally valid results
- **WHEN** the final response parses to the required object and every result entry has exactly the two required non-empty string fields
- **THEN** JSON and structural-schema diagnostics pass regardless of result order or the semantic validity of the IDs and values

#### Scenario: Reordered complete answer
- **WHEN** two final responses contain the same uniquely associated request/value entries in different array orders
- **THEN** they receive identical semantic correctness and completion scores

#### Scenario: Structurally invalid response
- **WHEN** the final response contains prose, malformed JSON, another top-level field, a non-array `results` value, a malformed entry, or an additional entry field
- **THEN** the corresponding JSON or structural-schema diagnostic fails without repair

### Requirement: Expected result-set metadata
Each sample SHALL declare the expected request IDs, values, evidence identities, required calls, and acceptable minimum call set needed to score the unordered result collection and retrieval trajectory.

#### Scenario: Complete sample ground truth
- **WHEN** a sample is loaded
- **THEN** its metadata supports reconstruction of every required request/value association, required evidence item, expected tool call, and minimum successful call set

#### Scenario: Profile evidence serves one requested field
- **WHEN** one compact profile result contains multiple profile fields
- **THEN** only the field associated with the sample's requested ID counts as required returned evidence, while the single relevant profile call remains sufficient retrieval

### Requirement: Semantic scoring preserves all result entries
The scorer SHALL evaluate the results as an unordered collection without collapsing repeated IDs and SHALL diagnose missing, correct, swapped, unexpected, duplicate, conflicting, and unsupported entries separately from structural validity.

#### Scenario: Correct unordered collection
- **WHEN** every expected request ID appears exactly once with its expected grounded value and no unexpected entry appears
- **THEN** result completeness, association correctness, returned-result precision, grounding, and final-answer correctness pass

#### Scenario: Missing expected ID
- **WHEN** an expected request ID has no returned entry
- **THEN** required-result recall and final-answer correctness fail for that omission

#### Scenario: Swapped values
- **WHEN** expected values appear under incorrect expected request IDs
- **THEN** value-presence diagnostics may recognize the values while association correctness, grounding for those entries, and final-answer correctness fail

#### Scenario: Unexpected result
- **WHEN** a structurally valid entry uses an unrequested request ID
- **THEN** structural-schema validity may pass while unexpected-entry count, returned-result precision, and final-answer correctness fail

#### Scenario: Duplicate or conflicting ID
- **WHEN** a request ID appears more than once
- **THEN** every occurrence remains visible and duplicate diagnostics fail, with conflicting-value diagnostics also failing when the values differ

### Requirement: Multi-evidence trajectory scoring
The scorer SHALL independently report required-evidence recall, retrieved-evidence precision, duplicate identical calls, calls beyond the known minimum, per-request grounding, and complete evidence acquisition.

#### Scenario: Complete efficient retrieval
- **WHEN** every required fact is obtained through the minimum relevant successful calls with no duplicate or unrelated call
- **THEN** evidence recall, evidence precision, call-efficiency, and complete-evidence diagnostics pass

#### Scenario: Incomplete retrieval
- **WHEN** at least one required evidence item is not successfully obtained
- **THEN** required-evidence recall and complete-evidence diagnostics reflect the omission even if the final JSON includes the expected value from unsupported knowledge

#### Scenario: Irrelevant or duplicate retrieval
- **WHEN** the trajectory contains an unrelated successful retrieval or repeats an identical call beyond the minimum required set
- **THEN** retrieved-evidence precision or the applicable duplicate and excess-call diagnostics fail without imposing an order on otherwise independent calls

### Requirement: Bounded multi-retrieval loop
Each sample SHALL permit at most six executed information calls and six tool-enabled model generations, stop normally at the first no-call response, and retain every attempted call for diagnosis.

#### Scenario: Efficient early stop
- **WHEN** the model retrieves all required evidence and then emits a no-call response before reaching either ceiling
- **THEN** that response becomes final without consuming the remaining budget

#### Scenario: Several calls in one generation
- **WHEN** one assistant generation emits multiple native calls
- **THEN** each attempted and executed call is retained, counted separately, and scored without requiring a particular call order

#### Scenario: Budget exhaustion
- **WHEN** the call or tool-generation ceiling is reached before a natural final response
- **THEN** exhaustion is recorded, tools are removed, and one unconstrained diagnostic finalization generation is allowed under the original JSON contract

### Requirement: Clean, recovered, and complete outcomes remain distinct
Task completion SHALL require the complete grounded expected result collection, while clean completion and recovered completion SHALL separately characterize the trajectory used to obtain it.

#### Scenario: Clean completion
- **WHEN** all required evidence and results are obtained without failed, duplicate, unrelated, or excess calls and the natural final collection is exact
- **THEN** task completion and clean completion pass while recovered completion does not

#### Scenario: Recovered completion
- **WHEN** an incorrect or unsuccessful attempt precedes complete efficient-enough evidence acquisition and an exact grounded final collection
- **THEN** task completion and recovered completion pass while clean completion does not

#### Scenario: Correct values without grounding
- **WHEN** the expected result collection is emitted without obtaining all required evidence
- **THEN** value and association diagnostics may pass while grounding and task completion fail

### Requirement: Complete 5C reconstruction and compatibility evidence
Scores and Inspect logs SHALL preserve enough information to reconstruct the prompt, request identities, expected facts, tool contracts, generations, calls, results, final entries, budgets, diagnostics, frozen sources, settings, usage, timing, and runtime errors.

#### Scenario: Failure review
- **WHEN** a reviewer opens a completed or failed 5C sample log
- **THEN** the reviewer can distinguish decomposition, selection, argument, evidence, duplication, excess retrieval, association, grounding, formatting, and completion outcomes without rerunning it

#### Scenario: Controlled baseline run
- **WHEN** the documented 5C baseline is executed
- **THEN** it uses deterministic generation where supported, one model connection, retained logs, finite trajectory budgets, and a one-sample smoke run before the full locked set
