# Tasks

## 1. Candidate Summary Dataset and Contract

- [ ] 1.1 Add the Milestone 4D task module with one stable sample per frozen AAPL, MSFT, and GOOG transcript; verify dataset tests assert sample IDs, complete source inputs, ticker-period metadata, transcript identity validation, and independent `--sample-id` operation.
- [ ] 1.2 Reuse the canonical 4A.1 summary prompt, response schema, parser, and deterministic diagnostics without cloning them; verify parity tests fail if the 4D-visible prompt, schema, category contract, or diagnostic profile drifts from 4A.1.
- [ ] 1.3 Implement the structural eligibility decision as JSON validity plus exact schema validity only; verify contract tests cover valid summaries, malformed JSON, missing or extra categories and fields, empty text, empty citations, and non-positive or mistyped citation values.
- [ ] 1.4 Preserve word limit, target identity, citation coverage and existence, financial-token fidelity, empty-content, and duplicate-content results as non-gating telemetry; verify tests demonstrate that each applicable failure remains reported while a schema-valid summary stays eligible.

## 2. Model Roles and End-to-End Orchestration

- [ ] 2.1 Add independently configurable summarizer, generator, and answerer roles with task-model fallbacks; verify tests cover no overrides, every individual override, representative two-model assignments, three distinct models, and retained requested, resolved, provider-reported, and settings records.
- [ ] 2.2 Implement one timed summary-generation call per sample and short-circuit both QAG paths after a runtime error or failed structural gate; verify mocked tests assert no downstream calls, unavailable QAG metrics, explicit not-executed reasons, and complete summary-attempt telemetry.
- [ ] 2.3 Hand an eligible generated summary into shared 4C.5 orchestration without paraphrasing or restructuring its category content; verify tests assert one summary is shared by both paths and that coverage answering, alignment generation, and alignment answering use the same context boundaries as 4C.5.
- [ ] 2.4 Preserve 4C.5 path and answer-trial failure isolation after summary eligibility; verify mocked tests cover coverage-generation failure, alignment-generation failure, individual answer-call errors, and continued execution of unaffected work.

## 3. Scoring, Audit Records, and Reporting

- [ ] 3.1 Extend the hierarchical audit record with the summary prompt, raw and parsed output, deterministic diagnostics, gate result and reasons, model records, runtime error, and timing; verify scorer tests reconstruct eligible and ineligible decisions entirely from retained data.
- [ ] 3.2 Reuse the 4C.5 coverage, alignment, paired-outcome, contamination, usability, and evaluability calculations unchanged for eligible summaries; verify parity fixtures produce identical QAG aggregates when 4C.5 and 4D receive equivalent structured summary content.
- [ ] 3.3 Add summarizer-model strata and whole-pipeline call/timing aggregation while retaining generator, answerer, ticker, path, category, materiality, and answer-outcome strata; verify aggregation tests cover a one-call ineligible sample and eligible 43-through-75-call samples with exact attempted, completed, failed, and skipped counts.
- [ ] 3.4 Keep deterministic summary components, coverage, alignment, contamination diagnostics, and operational telemetry separate with no combined quality score; verify score-shape tests assert unavailable QAG values use explicit evaluability indicators rather than silently becoming semantic zeroes.

## 4. Task Exposure and Usage Documentation

- [ ] 4.1 Expose the Milestone 4D Inspect task with sequential-safe defaults and verify `uv run inspect list tasks` discovers the new entry point without changing 4A.1 or 4C.5 discovery.
- [ ] 4.2 Document runnable one-, two-, and three-model commands, stable sample IDs, full-epoch execution, expected eligible and ineligible call volumes, retained logs, summary gate behavior, all output components, and interpretation cautions; verify documentation tests assert the commands and boundaries are present.
- [ ] 4.3 Add a per-ticker smoke-run checklist recording all resolved roles, summary diagnostics and eligibility, proposition counts, QAG metrics, call counts, elapsed times, failures, and log location; verify the checklist can be completed from one retained Inspect log.

## 5. Integration Verification

- [ ] 5.1 Run the focused Milestone 4D dataset, contract, gating, orchestration, scoring, task, and documentation test suite and verify all tests pass without modifying frozen transcript or benchmark artifacts.
- [ ] 5.2 Run the existing 4A.1 and 4C.5 regression suites and verify summary contracts, deterministic diagnostics, QAG prompts, schemas, metrics, task behavior, and retained record shapes remain compatible.
- [ ] 5.3 Run one sequential single-ticker Ollama smoke evaluation with the same model in all three roles; verify summary generation and gating are recorded, eligible QAG metrics reconcile with proposition records or an ineligible short circuit is actionable, complete call/timing telemetry is present, and the Inspect log is retained.
