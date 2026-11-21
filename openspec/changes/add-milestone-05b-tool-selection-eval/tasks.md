# Tasks

## 1. Frozen 5B environment and tool contracts

- [ ] 1.1 Acquire or derive the required metric, profile, and dated-price facts once; normalize them into a versioned local 5B fixture with exact values, units, source identities, three-company coverage, canonical unavailable data, and no runtime network path; verify fixture tests and a manual audit record cover every locked record and intentional absence.
- [ ] 1.2 Implement `get_financial_metric`, `get_company_profile`, and `get_market_price` with the designed typed arguments, descriptions, common evidence fields, canonical unavailable payload, and deterministic invalid-call errors; verify contract tests inspect all three registered definitions and exercise supported, unavailable, and invalid lookups offline.
- [ ] 1.3 Preserve the 5A fixture and tool behavior while sharing helpers only where contracts remain identical; verify the existing Milestone 5A fixture, tool, task, solver, scorer, and documentation tests still pass unchanged.

## 2. Locked cases and prompt protocol

- [ ] 2.1 Add the stable 15-case dataset with the 6 metric, 3 profile, 3 price, 1 unavailable-data, and 2 no-applicable-tool distribution and complete expected-disposition, call, answer, evidence, and source metadata; verify dataset tests assert stable order, exact group counts, one-fact solvability, and manually audited targets.
- [ ] 2.2 Add the invariant initial prompt with retry, evidence, natural-stopping, and exclusive value/error instructions plus synthetic examples; verify prompt tests exclude locked values, worked sample calls, duplicated signatures, response-schema injection, and any submission or calculator tool.
- [ ] 2.3 Update the Milestone 5 detail documentation with the finalized three tools, case distribution, error meanings, natural-output experiment, and deferred schema-enforced comparison; verify a documentation contract test covers those decisions without renumbering later stages.

## 3. Dynamic bounded solver

- [ ] 3.1 Implement explicit automatic-choice tool rounds that execute calls, append results, retry while budget remains, and accept the first no-call assistant message as the natural final response; verify mocked solver tests cover immediate abstention, one-call success, wrong-tool and wrong-argument recovery, mixed content plus calls, and early stopping.
- [ ] 3.2 Enforce three executed information calls and four tool-phase generations, count multiple calls in one message separately, retain unexecuted excess attempts, and provide only the designed tool-free unconstrained fallback after exhaustion; verify boundary tests cover call, generation, and multi-call exhaustion without a response schema or unbounded loop.
- [ ] 3.3 Configure finite task-level message/token limits and deterministic generation settings compatible with the maximum trajectory; verify task tests demonstrate the longest planned path fits while later calls or generations cannot execute.

## 4. Trace reconstruction and diagnostic scoring

- [ ] 4.1 Extend trace reconstruction to retain every generation, attempted and executed call, parse failure, tool result/error, stopping reason, forced-finalization flag, and natural final completion; verify synthetic trace tests cover clean, recovered, abstaining, malformed, multi-call, and exhausted trajectories.
- [ ] 4.2 Implement disposition, selection, per-argument, evidence, call-count, failure, unnecessary-call, first-attempt, budget, JSON, union-schema, exact-answer, grounding, clean-completion, recovered-completion, and task-completion diagnostics; verify table-driven tests isolate each component and cover coincidentally correct answers, grounded unavailable data, incorrect abstention, and recovery after mistakes.
- [ ] 4.3 Attach prompt, tool contracts, case expectations, complete trace, source identities, model settings, budgets, components, token usage, timing, and runtime errors to score/log reconstruction metadata; verify one scorer test can diagnose each planned failure family without manual trace inference or rerunning the sample.

## 5. Inspect task, operator documentation, and compatibility run

- [ ] 5.1 Register the independently runnable Milestone 5B task with stable sample order, three-tool solver, and deterministic scorer; verify Inspect task discovery and focused dataset, tool, solver, scorer, and task tests pass alongside the full existing test suite.
- [ ] 5.2 Document the 5B task contract, case matrix, natural-final behavior, diagnostic groups, compatibility-versus-accuracy distinction, and one-sample then full-set sequential commands in the README; verify documentation tests cover task/model identifiers, temperature zero, one connection, retained log paths, sample selection, and finite budgets.
- [ ] 5.3 Run one retained-log local smoke sample and inspect whether the selected Ollama model receives all three tools, honors automatic choice, emits a parseable native call, continues after its result, and ends with ordinary output; record the observed compatibility and component result with the saved log identity and without adding schema enforcement or text-call fallback.
- [ ] 5.4 If the smoke trajectory establishes compatibility, run the full 15-case set under the same configuration and record per-case completion, recovery, efficiency, formatting, grounding, and operational telemetry; otherwise document the blocking compatibility evidence and leave the broader run explicitly unclaimed.
