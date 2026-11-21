# Spec Delta

## ADDED Requirements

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
