# Tasks

## 1. Frozen lookup and native tool contract

- [x] 1.1 Add a normalized frozen lookup fixture for the three locked TTM total-revenue facts, including ticker, metric, period, exact displayed value, source unit, and source-file identity; verify tests match the existing manually reviewed Milestone 1 targets and perform no network access.
- [x] 1.2 Implement the typed `get_financial_metric` Inspect tool with model-facing docstring guidance and deterministic unsupported-combination errors; verify tool-contract tests cover its registered name, required parameter schema, descriptions, valid results, and invalid lookups.

## 2. Prompt, dataset, and two-stage solver

- [x] 2.1 Add the invariant minimal-guidance prompt and three stable samples; verify tests show each prompt names its requested ticker, metric, and TTM period while excluding target values, source statements, duplicated parameter schemas, and worked calls.
- [x] 2.2 Implement the two-stage solver that injects the single tool with forced choice, resolves at most one call set, disables tools, and performs a strict one-field structured final generation; verify mocked solver tests cover the successful message sequence, tool result availability, final response schema, missing calls, malformed calls, multiple attempted calls, and absence of repair or extra lookup behavior.
- [x] 2.3 Add explicit finite resource limits and stable generation configuration for the planned two-generation trajectory; verify task-contract tests cover temperature zero, the response schema, and message, turn, or token limits without an open-ended tool loop.

## 3. Component scoring and reconstruction

- [x] 3.1 Implement trace extraction over Inspect messages and tool content; verify unit tests reconstruct every attempted call, arguments, tool result, tool error, and final completion from synthetic successful and failed trajectories.
- [x] 3.2 Implement deterministic component scoring for call presence, protocol validity, tool name, each argument, complete arguments, call count, execution success, JSON validity, schema validity, exact value, grounding, and overall completion; verify tests cover independent failure combinations including a correct call with a wrong answer and a wrong call with a coincidentally correct answer.
- [x] 3.3 Attach complete prompt, tool-contract, expected-call, observed-trace, source, model-setting, component, token, timing, and runtime-error reconstruction metadata where Inspect exposes it; verify a scorer test can diagnose each planned failure class without rerunning a sample.

## 4. Inspect task and compatibility documentation

- [x] 4.1 Register the independently runnable three-sample Milestone 5A task with the frozen tool, two-stage solver, scorer, and stable sample order; verify Inspect task discovery succeeds and the focused task, dataset, solver, and scoring tests pass.
- [x] 4.2 Document the task contract, actual Inspect tool-definition injection path, final JSON contract, component metrics, compatibility-versus-accuracy distinction, and one-sample then three-sample sequential commands in the README; verify documentation tests cover the task name, both supported Gemma model names, temperature zero, one connection, retained log directories, sample selection, and finite limits.
- [x] 4.3 Run the deterministic test suite and one retained-log local smoke sample, inspect how Ollama received the tool definition and whether the model called, resolved, and continued after it, and record the observed compatibility result without adding a text-call fallback; verify the recorded result cites the saved log and separates provider/model compatibility from financial-answer scoring.
- [x] 4.4 If the smoke sample completes the native protocol, run the remaining locked samples with the same configuration and record per-sample component results and operational telemetry; otherwise record the blocking compatibility evidence and leave the broader run explicitly unclaimed.
