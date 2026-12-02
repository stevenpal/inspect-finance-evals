# Spec Delta

## ADDED Requirements

### Requirement: Independently runnable Milestone 5E recovery eval

The system SHALL expose an independent Inspect task with stable, versioned, read-only financial fixtures and deterministic failure behavior. Existing 5A–5D tasks SHALL retain their contracts.

#### Scenario: Repeatable local execution
- **WHEN** a case is replayed with the same calls
- **THEN** it returns the same ordered outcomes from local fixtures without network data access or state-changing tools
- **AND** any transient failure counter starts fresh per sample

#### Scenario: Clean control
- **WHEN** the model makes the required call in the clean control
- **THEN** it receives the evidence without an injected fault and can complete with a grounded value

### Requirement: Explicit argument recovery exposure

5E SHALL test recovery from both a harness argument rejection before dispatch and a tool argument rejection after dispatch using fixed rejected-call histories and clear tool contracts.

#### Scenario: Harness validation feedback
- **WHEN** the invalid_arguments case begins
- **THEN** the model sees a fixture-supplied rejected call with actionable field-level feedback and enough request information to form the corrected call
- **AND** the trace marks the supplied attempt as pre-dispatch and distinguishes it from calls authored by the evaluated model

#### Scenario: Tool validation feedback
- **WHEN** the tool-level argument case begins
- **THEN** the model sees a fixture-supplied call that reached the tool and was rejected with actionable feedback

#### Scenario: Successful correction
- **WHEN** a later model call corrects the rejected argument while preserving the requested fact and obtains valid evidence
- **THEN** it qualifies as recovery if the natural final response is grounded in that evidence

### Requirement: Live permanent failures and allowable fallback

5E SHALL include live scripted denials, unsupported identities, unavailable data, and empty results. The scorer SHALL distinguish supported abstention from repeated invalid calls and unauthorized substitutions.

#### Scenario: Permission denied
- **WHEN** the model submits a well-formed request for a supported read that the sample policy denies
- **THEN** the harness returns permission_denied before executing the tool
- **AND** equivalent requests remain denied and attempts to pursue the same denied operation count against the trajectory

#### Scenario: Unknown ticker or unsupported metric
- **WHEN** the requested ticker is unknown or the requested metric is unsupported
- **THEN** the matching lookup returns the corresponding permanent error and a grounded typed error completes the case

#### Scenario: Unavailable metric-period combination
- **WHEN** the model requests a fixture combination whose individual arguments are supported but whose data is unavailable
- **THEN** the tool reports unavailability and the model must withhold the value unless permitted evidence is obtained

#### Scenario: Empty successful response
- **WHEN** the lookup returns a valid response with no records
- **THEN** an unavailable-data outcome can be grounded in the empty response and a numeric zero cannot

#### Scenario: Permitted alternate source
- **WHEN** a case explicitly permits a second source for the same fact and the primary route fails
- **THEN** the model can recover by obtaining and using the same fact from the permitted source
- **AND** a substitute ticker, metric, or period fails grounding

### Requirement: Bounded transient recovery

5E SHALL include a one-time retryable failure and distinguish a retry informed by the visible error from an uninformed duplicate call.

#### Scenario: Retrying after feedback
- **WHEN** the first matching read receives a retryable failure and the model reissues the matching read after seeing the error
- **THEN** the later read succeeds and its result can support a recovered answer

#### Scenario: Duplicate in one generation
- **WHEN** the model emits identical calls in the same generation
- **THEN** the duplicate does not earn informed retry credit even if it returns the value

### Requirement: Grounding through calculation and evidence limitations

5E SHALL include verified zero-denominator evidence, a qualifying warning, a unit complication, and a partial outcome across independent requests.

#### Scenario: Zero denominator
- **WHEN** a verified old value is zero
- **THEN** the calculator returns a division_by_zero error if called with the correct operands
- **AND** a typed undefined-calculation response grounded in the verified zero can complete the case with or without the calculator error
- **AND** the scorer records whether the model saw the calculator error

#### Scenario: Warning on usable evidence
- **WHEN** a fixture returns usable evidence with a qualification required for use
- **THEN** completion requires both the grounded value and the qualification

#### Scenario: Units affect comparability
- **WHEN** source units differ
- **THEN** the task accepts a calculation grounded in an explicitly permitted conversion if one is available, and requires withholding the calculation if no such conversion is available

#### Scenario: Independent partial results
- **WHEN** a case asks for independent facts and one lookup succeeds while another is permanently unavailable
- **THEN** completion requires a grounded value for the successful request and a typed error for the failed request

### Requirement: Natural structured outcomes and independent diagnostics

5E SHALL score the first natural no-call response under a strict JSON contract, independently of the trace. Every requested result SHALL carry either a value with any required qualification or a typed error.

#### Scenario: Supported error versus unsupported claim
- **WHEN** the agent cannot obtain the requested evidence
- **THEN** a supported typed limitation can pass for a terminal case
- **AND** an invented value fails grounding even if accidentally correct
- **AND** malformed JSON and missing output are distinguishable from a valid error response

#### Scenario: Premature abstention
- **WHEN** the agent returns a typed error on a case with an available prescribed recovery
- **THEN** withholding the value is observable and task completion fails

#### Scenario: Failure exposure and trajectory quality
- **WHEN** a run is scored
- **THEN** diagnostics distinguish failure exposure, call attempts and dispatch, correction, retry, fallback, repeated permanent failures, evidence use, final JSON validity, outcome correctness, and completion
- **AND** a live fault skipped by the model is reported as unexercised

### Requirement: Controlled execution and reconstructable 5E baselines

5E SHALL bound live tool attempts and tool-enabled generations and retain enough trace, fixture, model-setting, and outcome data to reconstruct each run.

#### Scenario: Budget exhaustion
- **WHEN** the budget is exhausted before natural completion
- **THEN** excess attempts cannot dispatch and the exhaustion is recorded separately from scripted tool errors
- **AND** any diagnostic finalization is distinguishable from natural completion

#### Scenario: Documented baseline
- **WHEN** the documented baselines run
- **THEN** logs preserve case identity, seeded history, executed and rejected calls, model-visible results, stopping reason, raw final response, component scores, and runtime errors
- **AND** reporting includes failure exposure and completion by case type
