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
