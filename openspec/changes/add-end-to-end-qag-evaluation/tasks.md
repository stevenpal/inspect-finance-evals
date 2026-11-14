# Tasks

## 1. End-to-End Dataset and Contracts

- [x] 1.1 Add the Milestone 4C.5 module and construct one stable sample per locked AAPL, MSFT, and GOOG source-summary pair; verify dataset tests assert IDs, complete locked inputs, digest validation, and `--sample-id`-compatible independence.
- [x] 1.2 Reuse the canonical 4C.2 and 4C.4 generation prompts, schemas, and diagnostics plus the shared 4C answer contract; verify parity tests fail if 4C.5-visible prompts or response contracts drift from their source milestones.
- [x] 1.3 Define proposition usability and exclusion records for both inventory shapes; verify contract tests cover valid items, count/category-breadth failures that remain executable, invalid enums/evidence, malformed items, and unparseable responses without repair.

## 2. Model Roles and Pipeline Orchestration

- [x] 2.1 Add independently configurable generator and answerer roles with task-model fallbacks; verify tests cover same-model defaults, each individual override, both overrides, and retained requested/resolved model identities and settings.
- [x] 2.2 Implement the source-derived coverage path with one generation call and two fresh isolated answer calls per usable proposition; verify mocked orchestration tests assert call order, context isolation, hidden metadata boundaries, and continued execution after individual call failures.
- [x] 2.3 Implement the summary-derived alignment path with one generation call and two fresh isolated answer calls per usable proposition; verify mocked orchestration tests assert call order, context isolation, hidden metadata boundaries, and continued execution after individual call failures.
- [x] 2.4 Isolate coverage and alignment path failures so either path can complete without the other; verify tests cover source-generation failure, summary-generation failure, answer runtime errors, and partially completed audit records.

## 3. Scoring, Diagnostics, and Audit Records

- [x] 3.1 Implement paired coverage aggregation as `source=yes AND summary=yes` over `source=yes`; verify unit tests cover covered, omitted, contradicted, generating-context-ineligible, malformed, runtime-failed, and zero-denominator cases with exact counts.
- [x] 3.2 Implement paired alignment aggregation as `summary=yes AND source=yes` over `summary=yes`; verify unit tests cover supported, unsupported, contradicted, generating-context-ineligible, malformed, runtime-failed, and zero-denominator cases with exact counts.
- [x] 3.3 Add generating-context yes rates, paired outcome counts/rates, non-evaluable counts, and ticker/path/category/model strata plus source materiality strata; verify aggregation tests reconstruct every reported value from proposition-level records.
- [x] 3.4 Retain hierarchical sample, path, inventory, proposition, and trial audit metadata with complete prompts, raw and parsed responses, identities, diagnostics, settings, exclusions, and errors; verify scorer tests demonstrate that every aggregate inclusion and exclusion is traceable.
- [x] 3.5 Add monotonic total, per-path, generation, and answer-call timings plus attempted/completed/failed call counts; verify deterministic clock tests validate aggregation and confirm operational telemetry is not included in semantic score calculations.

## 4. Task Exposure and Usage Documentation

- [x] 4.1 Expose the 4C.5 Inspect task with sequential-safe defaults and confirm task discovery; verify `uv run inspect list tasks` includes the new entry point and task construction tests pass.
- [x] 4.2 Document same-model and split-role commands, one-ticker sample IDs, full-epoch execution, expected 42-through-74 calls per ticker, retained logs, metrics, contamination diagnostics, and interpretation boundaries; verify documentation tests assert the runnable commands and required cautions.
- [x] 4.3 Add a per-ticker smoke-run checklist that records actual model roles, proposition counts, call counts, elapsed times, failures, and log locations; verify the checklist can be completed without importing or rerunning 4C.1 through 4C.4 benchmark scores.

## 5. Integration Verification

- [x] 5.1 Run the focused 4C.5 contract, orchestration, scoring, task, and documentation test suite and verify all tests pass without changing frozen benchmark artifacts.
- [x] 5.2 Run the existing 4C.1 through 4C.4 regression suites and verify prompt, schema, scoring, and task behavior remain unchanged.
- [x] 5.3 Run one sequential single-ticker Ollama smoke evaluation with the same model in both roles; verify both paths complete or retain actionable partial failures, metrics reconcile with proposition records, timing/call telemetry is present, and the Inspect log is retained.
