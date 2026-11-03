# Tasks

## 1. Summary Contract and Source Parsing

- [x] 1.1 Add the milestone 4A eval module with the fixed four-line investor-summary prompt, AAPL/MSFT/GOOG fixture metadata, company aliases, and offline complete-transcript sample construction; verify Inspect discovers exactly one task with exactly the three expected sample IDs.
- [ ] 1.2 Implement frozen-transcript paragraph-map parsing and fixture-integrity validation; verify focused tests recover every numbered paragraph, reject duplicate or malformed markers, and confirm no selected fixture is missing or empty.
- [ ] 1.3 Implement strict response parsing, category-order validation, trailing `[P<n>]` extraction, and the documented content-word counter; verify focused tests cover compliant output plus headings, continuation lines, missing/extra/reordered/empty bullets, alternate citations, multiple citations, and the 180/181-word boundary.

## 2. Deterministic Diagnostics

- [ ] 2.1 Implement citation syntax, per-bullet coverage, and source-paragraph existence diagnostics with detailed invalid-reference records; verify focused tests distinguish missing, malformed, nonexistent, and valid multiple citations.
- [ ] 2.2 Implement case-insensitive token-boundary target/non-target company alias checks; verify focused tests cover each ticker, common-name aliases, missing target identity, non-target identity, case variants, and aliases embedded inside longer words.
- [ ] 2.3 Implement explicit monetary-value, percentage, and calendar-date recognizers plus exact cited-paragraph surface matching; verify focused tests cover every supported token form, uncited and wrongly cited tokens, whitespace normalization, bullets without recognized tokens, and intentionally unsupported numeric forms.
- [ ] 2.4 Implement empty-content and normalized duplicate-content diagnostics and assemble all independent component values and detailed records without an aggregate quality score; verify focused tests show one component can fail without changing unrelated evaluable components and mark parse-dependent checks `not_evaluable` for malformed output.

## 3. Inspect Scorer and Audit Records

- [ ] 3.1 Connect the pure diagnostic result to an Inspect scorer with named component mean metrics, complete response retention, and diagnostic details; verify a scorer-level test observes the expected metric keys and no aggregate summary-quality metric.
- [ ] 3.2 Populate serializable sample metadata with ticker, company aliases, fiscal period, report date, source file, available paragraph numbers, and the complete summary contract; verify tests audit all three samples against their frozen fixtures and confirm the task performs no acquisition or network operation.

## 4. Run Guidance and Integration Verification

- [ ] 4.1 Document milestone 4A test, discovery, and unchanged run commands for `ollama/gemma4:e2b` and `ollama/qwen3.5:4b`, including identical explicit generation settings, sequential sampling, retained logs, component-level review, and the deterministic scope boundary; verify the documented test and Inspect discovery commands run as written.
- [ ] 4.2 Run the milestone 4A focused test module and the complete repository test suite, resolving regressions and recording that both commands pass before implementation is considered complete.
