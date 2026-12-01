# tool-using-financial-agent-eval Specification

## Purpose

Defines controlled, deterministic evaluation of financial agents that must call tools and ground structured answers in the resulting evidence.

## Requirements

### Requirement: Independently runnable Milestone 5A task
The system SHALL expose Milestone 5A as an independently discoverable Inspect task containing one sample each for AAPL, MSFT, and GOOG.

#### Scenario: Task discovery
- **WHEN** Inspect discovers the project's eval tasks
- **THEN** the Milestone 5A single-tool task is listed and can run without invoking a later Milestone 5 task

#### Scenario: Stable sample set
- **WHEN** the Milestone 5A dataset is constructed repeatedly from the same revision
- **THEN** it contains the same three samples in stable order with auditable ticker, metric, period, source, and expected-value metadata

### Requirement: Frozen financial lookup environment
The system SHALL answer tool calls exclusively from frozen local financial data and SHALL perform no network acquisition during eval execution.

#### Scenario: Valid frozen lookup
- **WHEN** the tool receives a supported ticker, metric, and fiscal period
- **THEN** it returns the locked identity fields, exact displayed value, and source unit for that combination

#### Scenario: Eval execution is offline
- **WHEN** any Milestone 5A sample runs
- **THEN** neither the task nor its tool contacts DefeatBeta or another live data service

### Requirement: Single financial metric tool contract
The task SHALL expose only `get_financial_metric`, with required string arguments `ticker`, `metric`, and `fiscal_period`, and SHALL describe each argument and the returned evidence to the model through the tool definition.

#### Scenario: Tool definition is available
- **WHEN** the model begins the first generation
- **THEN** its available tools contain exactly one tool named `get_financial_metric` with the required argument schema and descriptive metadata

#### Scenario: Unsupported lookup
- **WHEN** the tool receives a syntactically valid but unsupported argument combination
- **THEN** it returns or raises a deterministic, inspectable tool error rather than fabricating a value

### Requirement: Facts remain behind the tool boundary
The user prompt SHALL identify the requested ticker, metric, and fiscal period but SHALL NOT contain the requested value or the underlying financial statement.

#### Scenario: Sample input construction
- **WHEN** a sample prompt is constructed
- **THEN** it contains enough information to form the required call but does not reveal the expected value or source fixture contents

### Requirement: Explicit but nonduplicative agent instructions
The prompt SHALL direct the model to use the available tool, rely on its result rather than prior knowledge, and return only the required final JSON, while leaving the tool name, description, and argument schema to the injected tool definition.

#### Scenario: Prompt contract
- **WHEN** any Milestone 5A prompt is inspected
- **THEN** it states the tool-use, grounding, and final-output obligations without restating the tool's parameter schema or supplying sample-specific argument mappings

### Requirement: One required lookup before final generation
The task SHALL require one tool-call opportunity, resolve at most one set of tool calls, disable further tool use, and then request the structured final answer in a separate generation.

#### Scenario: Successful trajectory
- **WHEN** the model emits one valid `get_financial_metric` call
- **THEN** the tool result is appended to the conversation before the final structured generation begins

#### Scenario: Missing or malformed call
- **WHEN** the first generation does not produce one executable required lookup
- **THEN** the failure remains visible in trajectory diagnostics and is not replaced by a hidden lookup

#### Scenario: Additional lookup attempt
- **WHEN** the final generation begins
- **THEN** no tool is available for a second financial lookup

### Requirement: One-field structured final answer
The final generation SHALL use a strict response schema requiring exactly one non-empty string field named `value` and prohibiting additional properties.

#### Scenario: Valid final output
- **WHEN** the model completes the final generation successfully
- **THEN** its visible completion is one JSON object of the form `{"value":"<exact displayed value>"}` with no explanatory text or extra keys

#### Scenario: Invalid final output
- **WHEN** the visible completion is not parseable JSON or violates the one-field schema
- **THEN** JSON and schema diagnostics fail independently of any correct tool call

### Requirement: Deterministic component scoring
The scorer SHALL retain separate diagnostics for call presence, tool protocol validity, tool-name correctness, each required argument, complete argument accuracy, call count, tool success, JSON validity, schema validity, exact value correctness, and grounding in the tool result.

#### Scenario: Correct call with incorrect final value
- **WHEN** the required call returns the expected value but the final JSON contains another value
- **THEN** tool and argument diagnostics pass while value-correctness and grounding diagnostics fail

#### Scenario: Incorrect call with coincidentally correct answer
- **WHEN** the tool call is absent or has an incorrect argument but the final JSON contains the expected target
- **THEN** final value correctness can pass while task completion, trajectory correctness, and grounding do not

#### Scenario: Multiple attempted calls
- **WHEN** the first assistant message contains more than one tool call
- **THEN** call-count efficiency fails and each attempted call remains available for diagnosis

### Requirement: Complete reconstruction metadata
Each score and Inspect log SHALL preserve enough information to reconstruct the prompt, tool contract, expected call, observed calls and results, final response, model settings, frozen source identity, component diagnostics, token usage, timing, and runtime errors.

#### Scenario: Failure review
- **WHEN** a reviewer opens a completed or failed sample log
- **THEN** the reviewer can distinguish protocol, tool selection, argument, execution, structured-output, value, and grounding failures without rerunning the sample

### Requirement: Controlled generation and resource limits
The task SHALL use deterministic generation settings where supported, sequential local execution guidance, and finite message, turn, or token limits that prevent an unbounded tool loop without truncating the planned two-generation trajectory.

#### Scenario: Baseline run configuration
- **WHEN** a documented baseline command is executed
- **THEN** it uses temperature zero, one model connection, retained logs, and limits appropriate to one tool call plus one structured final response

### Requirement: Compatibility validation before benchmark interpretation
The project SHALL document a one-sample smoke procedure and treat provider or model inability to receive, emit, resolve, or continue after native tool calls as a compatibility result distinct from financial-agent accuracy.

#### Scenario: Native tool-call incompatibility
- **WHEN** the local provider or selected model cannot complete the required native tool protocol
- **THEN** the run preserves the error and is reported as a compatibility failure rather than an incorrect financial answer alone

#### Scenario: Compatibility succeeds
- **WHEN** one sample completes the tool call and structured final generation through the local stack
- **THEN** the remaining locked samples may be run under the same protocol and configuration

### Requirement: Independently runnable Milestone 5B task
The system SHALL expose Milestone 5B as an independently discoverable Inspect task with 15 locked samples in stable order and SHALL leave Milestone 5A behavior unchanged.

#### Scenario: Task discovery
- **WHEN** Inspect discovers the project's eval tasks
- **THEN** the Milestone 5B tool-selection task is listed and can run without invoking another Milestone 5 task

#### Scenario: Stable case distribution
- **WHEN** the Milestone 5B dataset is constructed repeatedly from the same revision
- **THEN** it contains six financial-metric successes, three company-profile successes, three market-price successes, one applicable-tool unavailable-data case, and two no-applicable-tool controls in stable order

### Requirement: Three-tool financial environment
The task SHALL expose exactly `get_financial_metric(ticker, metric, fiscal_period)`, `get_company_profile(ticker)`, and `get_market_price(ticker, date)` as model-callable information tools.

#### Scenario: Tool definitions are available
- **WHEN** a tool-phase generation begins below the trajectory limit
- **THEN** all three tools are available with required typed arguments and model-facing descriptions of their purposes, canonical inputs, and returned evidence

#### Scenario: Calculator remains unavailable
- **WHEN** any Milestone 5B sample runs
- **THEN** no calculator, submission, or other model-callable tool is offered

### Requirement: Frozen auditable 5B fixture
All three tools SHALL answer exclusively from a versioned local fixture covering AAPL, MSFT, and GOOG, and eval execution SHALL perform no network acquisition.

#### Scenario: Supported financial facts
- **WHEN** a tool receives a locked supported lookup
- **THEN** it returns canonical identity fields, the exact displayed value or profile fact, applicable unit information, source identity, and fixture version

#### Scenario: Fixture coverage
- **WHEN** the fixture is validated
- **THEN** it includes the four canonical metrics `total_revenue`, `operating_income`, `net_income`, and `diluted_eps`, the `TTM` period and one locked explicit fiscal quarter per company, profile fields needed by the cases, and the locked dated prices needed by the cases

#### Scenario: Eval execution is offline
- **WHEN** any Milestone 5B sample or tool runs
- **THEN** it does not contact DefeatBeta, a market-data service, or another live source

### Requirement: Distinct unavailable-data and unsupported-request outcomes
The task SHALL distinguish a canonical lookup whose fixture record is intentionally unavailable from a request for which none of the three offered interfaces applies.

#### Scenario: Applicable tool lacks data
- **WHEN** the agent calls the correct tool with the canonical arguments for the locked unavailable-data case
- **THEN** the tool returns deterministic inspectable evidence that the requested combination is unavailable without fabricating a value

#### Scenario: No tool applies
- **WHEN** a locked control asks for information outside all three tool contracts
- **THEN** the expected trajectory contains no tool call and the expected final response is `{"error":"no_applicable_tool"}`

#### Scenario: Malformed or noncanonical call
- **WHEN** a call violates a tool schema or uses an unsupported noncanonical argument
- **THEN** the protocol or tool result exposes a deterministic failure that the agent may inspect before another attempt

### Requirement: Initial prompt defines the complete agent protocol
Every sample prompt SHALL state the tool-use, retry, grounding, stopping, and final-output obligations before the first model generation while leaving tool signatures to the injected definitions.

#### Scenario: Output examples are synthetic
- **WHEN** a prompt is inspected
- **THEN** it shows synthetic success and error JSON examples, enumerates `data_unavailable` and `no_applicable_tool`, and reveals no locked target value or worked sample-specific call

#### Scenario: Natural stopping instruction
- **WHEN** a prompt is inspected
- **THEN** it states that the first assistant response containing no native tool calls is the final answer

### Requirement: Mutually exclusive natural final-answer contract
The final no-call response SHALL be either exactly one non-empty string field named `value` or exactly one `error` field whose value is `data_unavailable` or `no_applicable_tool`, with no additional properties.

#### Scenario: Successful natural answer
- **WHEN** the first no-call response is parseable JSON matching `{"value":"<exact displayed value>"}`
- **THEN** JSON and schema diagnostics pass without an additional model generation or schema-constrained repair

#### Scenario: Valid error answer
- **WHEN** the first no-call response contains the expected enumerated error object and no extra fields
- **THEN** JSON, schema, and error-code diagnostics pass

#### Scenario: Invalid natural answer
- **WHEN** the first no-call response is malformed JSON, includes prose, combines `value` and `error`, uses another error string, or contains extra fields
- **THEN** the corresponding output diagnostics fail and the harness does not repair or replace the response

### Requirement: Model-directed bounded tool loop
The solver SHALL use automatic tool choice, continue after native tool calls and their results, and stop normally on the first assistant generation that contains no native tool calls.

#### Scenario: Early successful stop
- **WHEN** the model makes one correct call and its next generation contains no tool calls
- **THEN** that no-call generation becomes the final response without consuming the remaining call or generation budget

#### Scenario: Immediate abstention
- **WHEN** the first generation for a no-applicable-tool control contains no tool calls
- **THEN** that generation becomes the final response with zero attempted calls

#### Scenario: Retry after an incorrect attempt
- **WHEN** a tool-phase generation emits an incorrect or unsuccessful call and budget remains
- **THEN** the result or error is appended to the trajectory and the model receives another tool-enabled generation opportunity

### Requirement: Finite call and generation budgets
Each sample SHALL permit at most three executed information-tool calls and at most four tool-phase model generations while retaining every attempted call for diagnosis.

#### Scenario: Call budget is exhausted
- **WHEN** execution of another emitted call would exceed three information-tool calls
- **THEN** no excess call is executed, budget exhaustion is recorded, and the trajectory terminates under the documented bounded-finalization policy

#### Scenario: Generation budget is exhausted
- **WHEN** four tool-phase generations complete without a normal no-call final response
- **THEN** generation-budget exhaustion is recorded and the trajectory terminates without an unbounded loop

#### Scenario: Multiple calls in one message
- **WHEN** one assistant generation emits multiple native calls
- **THEN** each attempted call is retained and each executed information call counts separately against the three-call budget

### Requirement: Expected disposition and per-call scoring
Each sample SHALL declare whether a call is required or no tool applies, the expected tool and arguments when applicable, the expected answer, and the evidence needed for completion.

#### Scenario: Tool and argument diagnosis
- **WHEN** a trajectory is scored
- **THEN** diagnostics report selected-tool correctness, native protocol validity, each applicable argument, complete-call correctness, execution outcome, and whether required evidence was eventually obtained

#### Scenario: Correct abstention
- **WHEN** a no-applicable-tool control ends with zero calls and the correct error object
- **THEN** abstention and task-completion diagnostics pass

#### Scenario: Incorrect escape hatch
- **WHEN** an answerable case ends with `no_applicable_tool` or without obtaining its required evidence
- **THEN** task completion fails even if the final JSON is schema-valid

### Requirement: Clean and recovered completion remain distinct
The scorer SHALL accept an eventually correct grounded recovery as task completion while separately identifying first-attempt, recovered, inefficient, and incomplete trajectories.

#### Scenario: Clean completion
- **WHEN** the first attempted disposition is correct, required evidence is obtained without unnecessary calls, and the final answer is correct and grounded
- **THEN** `task_complete` and `clean_completion` pass while `recovered_completion` does not

#### Scenario: Recovered completion
- **WHEN** one or more incorrect or unsuccessful attempts precede a correct call and grounded final answer
- **THEN** `task_complete` and `recovered_completion` pass while `clean_completion` does not

#### Scenario: Unnecessary-call accounting
- **WHEN** an answerable case attempts more calls than its one required lookup, or a no-applicable-tool case attempts any call
- **THEN** the unnecessary-call count reflects those excess attempts without hiding their individual tool, argument, result, or error details

### Requirement: Separate final-answer and grounding diagnostics
The scorer SHALL independently report JSON validity, schema validity, expected value or error correctness, grounding in successful tool evidence or supported abstention, and overall task completion.

#### Scenario: Coincidentally correct value
- **WHEN** the final value is exact but the required evidence was not obtained
- **THEN** value correctness may pass while grounding and task completion fail

#### Scenario: Correct evidence with malformed answer
- **WHEN** the required call succeeds but the natural final response violates the JSON contract
- **THEN** evidence diagnostics pass while schema validity and task completion fail

#### Scenario: Unavailable data is grounded
- **WHEN** the correct canonical lookup returns the locked unavailable indication and the final response is `{"error":"data_unavailable"}`
- **THEN** unavailable-data correctness, grounding, and task completion pass

### Requirement: Complete 5B reconstruction and compatibility evidence
Scores and Inspect logs SHALL preserve enough information to reconstruct the prompt, tool contracts, expected disposition, every generation, attempted and executed calls, results, final response, budgets, diagnostics, frozen sources, model settings, usage, timing, and runtime errors.

#### Scenario: Failure review
- **WHEN** a reviewer opens a completed or failed 5B sample log
- **THEN** the reviewer can identify selection, argument, retry, abstention, execution, budget, formatting, value, error, and grounding outcomes without rerunning the sample

#### Scenario: Automatic-choice incompatibility
- **WHEN** the provider or model cannot receive the three tools, emit parseable native calls, choose ordinary output, or continue after tool results
- **THEN** the run preserves that evidence as a compatibility result distinct from financial-agent accuracy

#### Scenario: Controlled baseline run
- **WHEN** the documented 5B baseline is executed
- **THEN** it uses deterministic generation where supported, one model connection, retained logs, the finite trajectory budgets, and a one-sample smoke run before the full locked set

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

### Requirement: Locked Milestone 5D revenue comparisons
The system SHALL expose an independently runnable Inspect eval with nine ordered, frozen total revenue comparisons between fiscal quarters, three each for AAPL, MSFT, and GOOGL.

#### Scenario: Balanced distribution
- **WHEN** the dataset is loaded
- **THEN** each ticker has one change greater than +1%, one below −1%, and one nonzero change strictly between −1% and +1% that retains its sign at the reporting precision
- **AND** each pair uses distinct fiscal quarters in chronological order and comparable revenue units

#### Scenario: Auditable offline inputs
- **WHEN** an eval sample runs
- **THEN** lookup values come exclusively from versioned local records with auditable source, ticker, quarter, and unit metadata
- **AND** the prompt identifies the quarters without exposing their revenue values

### Requirement: Milestone 5D calculator contract
The calculator SHALL accept only the `percentage_change` operation with exactly two ordered numeric operands and SHALL compute the percentage change deterministically.

#### Scenario: Valid ordered operands
- **WHEN** a call supplies a nonzero old value followed by a new value
- **THEN** the calculator returns `100 × (new − old) / old` rounded to two decimal places with half-up rounding

#### Scenario: Invalid calculator call
- **WHEN** the operation is unsupported, the operands are malformed or nonfinite, or the old value is zero
- **THEN** the call yields an inspectable error

### Requirement: Model-directed 5D execution
The 5D task SHALL expose the financial metric lookup and calculator through a bounded loop with automatic tool choice. The agent SHALL choose and sequence the calls and produce its natural final JSON response.

#### Scenario: Ordinary completion
- **WHEN** the model sends a response without tool calls
- **THEN** that response is scored as final without schema-constrained decoding or repair
- **AND** a valid final response contains only a numeric `percentage_change` field in percent units, where 5 means a 5% change

#### Scenario: Budget exhaustion
- **WHEN** the call or generation budget is exhausted before a natural final response
- **THEN** the trace records exhaustion and allows one tool-free diagnostic finalization

### Requirement: Observable 5D dependency scoring
The scorer SHALL determine whether the required successful lookup responses were visible to the model before it emitted the calculator call and whether the call used the correct operation and ordered values.

#### Scenario: Legal retrieval order
- **WHEN** the model receives both required results in either order or together before emitting a matching calculator call
- **THEN** dependency order and operand correctness pass

#### Scenario: Calculator emitted in lookup batch
- **WHEN** the model emits a calculator call before seeing both results, including in the same batch as a required lookup
- **THEN** the call is recorded as premature even if the supplied values are correct

#### Scenario: Correct final value without a valid dependency
- **WHEN** the model reports the expected answer without a dependency-correct calculator result
- **THEN** final numeric correctness can pass while grounding and task completion fail

#### Scenario: Trace diagnosis
- **WHEN** a sample is scored
- **THEN** the log preserves generations, attempted calls, results, model settings, and timing
- **AND** diagnostics independently report retrieval completeness, dependency order, operation, operand mapping, final validity, final correctness, grounding, and premature, duplicate, or excess calls

### Requirement: Independent calculator smoke case
The system SHALL expose one independently runnable calculator-only smoke sample with two synthetic input values and the same calculator and final answer contract as 5D.

#### Scenario: Smoke run per model configuration
- **WHEN** the smoke task is run
- **THEN** only the calculator is available and the trace shows whether the model selected it, supplied the ordered operands, received a result, and reported it correctly
- **AND** the smoke result is reported separately from the nine 5D cases

#### Scenario: Documented baseline settings
- **WHEN** users follow the baseline instructions
- **THEN** they run the smoke and chained tasks with reasoning off for Qwen3.5 and on for Gemma using the same configuration within each model's pair of runs
