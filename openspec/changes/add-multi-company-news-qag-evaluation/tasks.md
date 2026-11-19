# Tasks

## 1. DefeatBeta News Discovery and Selection

- [x] 1.1 Inspect the installed DefeatBeta package and representative read-only AAPL, GOOGL, and MSFT news calls for available operations, article fields, genres, identities, timestamps, publisher metadata, full-body completeness, segmentation, size, and practical frozen-use constraints; record reproducible commands and findings in a news fixture inspection document and verify it identifies the chosen article type and rejected alternatives.
- [x] 1.2 Define explicit qualification criteria for material target discussion, useful multi-company or sector attribution, complete content, comparable genre, stable identity, and context size; verify the inspection document applies every criterion to candidate articles for all three tickers.
- [x] 1.3 Select one qualifying article of the chosen type per ticker and record its source-native identity before acquisition; verify exactly AAPL, GOOGL, and MSFT are selected and stop the change for task-contract review if a complete comparable set is unavailable.

## 2. Frozen News Fixtures

- [x] 2.1 Add a one-time explicit acquisition path that fetches only the three selected identities, fails on empty or incomplete data, and renders source metadata plus ordered paragraph evidence units or the documented deterministic sentence fallback; verify acquisition tests use representative local responses and never accept placeholders.
- [x] 2.2 Acquire and freeze the three complete article fixtures and a manifest containing ticker, headline, publisher or source when available, publication timestamp, article identity and type, provenance, normalization method, and content digest; verify local validation confirms exact ticker coverage, required metadata, unique positive evidence units, readable content, and matching digests.
- [x] 2.3 Manually inspect the rendered fixtures for complete content, correct target materiality, useful comparator attribution, stable segmentation, and model-context fit; record per-article findings and verify eval dataset loading performs no DefeatBeta or network calls.

## 3. Structured News Summary Contract

- [x] 3.1 Revise the exact four-category JSON schema to accept arrays of zero or more atomic `{text, citations}` claims with positive-integer citation arrays while keeping required non-empty `material_developments` and `target_company_significance` as a separate eligibility rule; verify schema tests cover exact valid shapes, empty optional arrays, missing and extra fields, empty text or citations, invalid integers, and structurally valid per-category overflow.
- [x] 3.2 Add the ticker-directed position-monitoring prompt with fictional examples, category semantics, article-only grounding, attribution and status preservation, empty-array behavior, and prohibitions on outside knowledge, price targets, and trading recommendations; verify prompt tests assert every behavioral boundary without containing fixture facts.
- [x] 3.3 Preserve independent diagnostics for JSON, exact structural schema, category presence, required-category content, total and per-category claim targets, 160 content words, atomic-sentence form, citation coverage and existence, duplicate claims, and cited numeric/date surface fidelity; verify per-category overflow remains observable without becoming a schema failure and malformed or partially valid responses retain every independently observable result without repair.
- [x] 3.4 Revise summary eligibility to gate only on runtime success, JSON validity, exact structural schema validity, and required central-category content while retaining word, total-claim, per-category claim-count, citation, duplication, atomicity, and surface-fidelity diagnostics as non-gating telemetry; verify eligible over-budget and comparator-heavy summaries proceed to both QAG paths.

## 4. News Proposition Generation and Answering

- [x] 4.1 Add the source-derived news prompt and schema targeting eight material propositions with six-through-ten count compliance, the four news categories, atomic attribution fidelity, and valid source evidence; verify tests cover material versus minor selection instructions, category diagnostics, evidence validation, count failures, malformed items, and fictional-only examples.
- [x] 4.2 Add deterministic visible-summary rendering and the summary-derived prompt targeting one proposition per atomic claim without exposing citations; verify tests cover empty optional categories, proposition-to-claim count equality, category preservation, malformed inventories, and the absence of source or fixture leakage.
- [x] 4.3 Add the news-specific answer prompt with the unchanged exact `yes`/`no`/`idk` schema and fictional boundaries for analyst versus company, comparator versus target, sector versus company, actual versus forecast, contradiction, and missing information; verify contract tests assert exact responses and that no evidence or hidden metadata enters a trial prompt.
- [x] 4.4 Reuse or extract generic QAG parsing, timed-call, paired-trial, and aggregation helpers without changing completed milestone behavior; verify 4C.5 and 4D parity tests cover prompts, schemas, usable-item selection, outcomes, metrics, failure isolation, and retained records.

## 5. Milestone 4E End-to-End Task

- [x] 5.1 Add one stable offline sample per frozen article with digest validation, exact target metadata, and independent sample filtering; verify dataset tests cover all three IDs, source drift, missing fixtures, complete local inputs, and zero live acquisition.
- [x] 5.2 Add independently configurable summarizer, generator, and answerer roles with task-model fallbacks and one unchanged summary shared across both QAG paths; verify mocked orchestration covers one-, two-, and three-model assignments and exact context handoffs.
- [x] 5.3 Short-circuit both paths for an ineligible summary and preserve independent path and trial recovery after eligibility; verify mocked tests cover summary call errors, every gate reason, source- and summary-generation failures, individual answer errors, and continued unaffected execution.
- [x] 5.4 Calculate established paired coverage, alignment, contamination, and outcome metrics over usable news propositions while preserving counts and unavailable states; verify aggregate tests reconcile every numerator and denominator with proposition records and never turn failure into semantic zero.
- [x] 5.5 Retain article identity and type, all prompts and raw and parsed outputs, summary diagnostics, evidence, role identities and settings, timings, failures, inclusion decisions, paths, trials, and calculations; verify scorer tests reconstruct complete and partial runs and expose ticker, article, path, category, outcome, and model strata.

## 6. Task Exposure, Documentation, and Integration

- [x] 6.1 Expose the Milestone 4E Inspect task with sequential-safe defaults and verify `uv run inspect list tasks` discovers it without changing Milestones 4C.5 or 4D discovery.
- [x] 6.2 Document the discovery and acquisition process, frozen fixture identities, structured contract, size budget, prompt roles, runnable single-ticker and full-epoch commands, model overrides, outputs, log locations, and transfer-only interpretation boundary; verify documentation tests assert commands and scientific cautions are present.
- [x] 6.3 Add a per-ticker review checklist for summary claims and citations, entity and claimant attribution, proposition inventories, generating-context controls, QAG outcomes, contract failures, call counts, elapsed time, and retained logs; verify every field can be completed from one saved Inspect record.
- [x] 6.4 Run the focused fixture, summary-contract, prompt, QAG, orchestration, scoring, task, and documentation tests plus the existing 4C.5 and 4D regression suites; verify all pass without changing frozen transcript or benchmark artifacts.
- [x] 6.5 Run one sequential single-ticker Ollama smoke evaluation, review and reconcile its complete record, then run the three-ticker epoch when actionable contract failures are resolved; verify retained results support only fixture-specific transfer findings and report coverage, alignment, contamination, deterministic telemetry, and operations separately.
