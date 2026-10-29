# Tasks

## 1. Reorganize shared inputs and milestone 1

- [ ] 1.1 Move the three unchanged statement fixtures from `data/revenue_extraction/` to `data/income_statements/` and verify the destination contains exactly the AAPL, MSFT, and GOOG files with unchanged contents.
- [ ] 1.2 Move the acquisition entry point to `scripts/acquire_statements.py`, update its output directory, and verify Python can compile the script and its resolved output paths target `data/income_statements/`.
- [ ] 1.3 Create the eval subpackage and move the baseline task to `src/inspect_finance_evals/evals/milestone_01_revenue_extraction.py`, preserving its exact TTM labels and scoring behavior; verify Inspect discovers a three-sample task from the new path.
- [ ] 1.4 Update README acquisition and milestone 1 commands for the new paths and verify the documented task-discovery or eval command resolves successfully.

## 2. Add structured multi-value extraction

- [ ] 2.1 Add manually audited TTM targets for all four fields and all three tickers to `milestone_02_structured_extraction.py`; verify every target exactly matches its named fixture row and TTM column, including `Net Income Common Stockholders` for `net_income`.
- [ ] 2.2 Build the three-sample structured extraction task with the strict four-string-key bare-JSON prompt and verify Inspect discovers the task with the complete saved statement in each sample.
- [ ] 2.3 Implement deterministic JSON validity, exact schema, per-field, and aggregate field-accuracy diagnostics; verify representative fully valid, partially correct, schema-invalid, fenced, and non-JSON responses produce the specified results without adding a permanent unit-test suite.
- [ ] 2.4 Document commands for running milestone 2 against both baseline Ollama models and inspecting its diagnostics, then verify the commands reference the correct packaged eval path and task name.

## 3. Integration verification

- [ ] 3.1 Run repository-wide Python compilation and Inspect task discovery for both milestones, confirming each loads exactly the same three local fixtures without network access.
- [ ] 3.2 Run `openspec validate add-structured-multi-value-extraction-eval --strict` and resolve all validation errors before implementation handoff.
