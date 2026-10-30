# Tasks

## 1. Single-Value Unit Normalization

- [x] 1.1 Add a focused test module for the plain decimal scorer, covering exact values, insignificant trailing zeros, rounded values, surrounding prose, units, and non-numeric output; verify the test command passes.
- [x] 1.2 Implement an independently discoverable milestone 3A task with three frozen-statement samples, a prompt that states source values are in thousands of dollars, exact billion-denominated targets, `generate()`, auditable metadata, and the tested decimal scorer; verify Inspect discovers the task and its dataset contains AAPL, MSFT, and GOOG.
- [x] 1.3 Document milestone 3A discovery, both baseline-model commands, decimal scoring behavior, and relevant log inspection in the README; verify every documented command resolves the intended task.

## 2. Structured Unit Normalization

- [x] 2.1 Add scorer tests for structured decimal output, covering valid JSON numbers, trailing-zero equivalence, rounding rejection, strings, booleans, invalid JSON, missing and extra keys, and partial field success; verify the test command passes.
- [x] 2.2 Implement an independently discoverable milestone 3B task for TTM Total Revenue, Operating Income, and Net Income Common Stockholders as JSON numbers in billions, with exact decimal targets and independent JSON, schema, per-field, and field-accuracy diagnostics; verify Inspect discovers the task and a scorer test demonstrates partial credit independently of schema validity.
- [x] 2.3 Document milestone 3B discovery, both baseline-model commands, the three normalized fields, and every reported diagnostic in the README; verify every documented command resolves the intended task.

## 3. Multiple Reporting Periods

- [x] 3.1 Add scorer tests for date-keyed exact-string extraction, covering the complete schema, invalid JSON, missing and extra dates, a transposed value, a substituted TTM value, and partial period accuracy; verify the test command passes.
- [x] 3.2 Implement an independently discoverable milestone 3C task that extracts Total Revenue for `2026-06-30`, `2026-03-31`, and `2025-12-31` without unit normalization and reports JSON, schema, per-date, and period-accuracy diagnostics; verify Inspect discovers the task and all three reference objects match the frozen statements.
- [x] 3.3 Document milestone 3C discovery, both baseline-model commands, the exact string contract, and period diagnostics in the README; verify every documented command resolves the intended task.

## 4. Explicit Missing Values

- [x] 4.1 Add scorer tests for typed missing values, covering present strings, JSON `null`, the string `"null"`, `"N/A"`, `"*"`, wrong field types, and partial correctness in a mixed object; verify the test command passes.
- [x] 4.2 Implement an independently discoverable milestone 3D task for `2023-03-31`, `2022-12-31`, and `2022-09-30`, requiring exact strings for present Total Revenue values and JSON `null` for `*`; verify its targets reproduce the three-missing AAPL, two-missing MSFT, and one-missing GOOG pattern.
- [x] 4.3 Document milestone 3D discovery, both baseline-model commands, true-null behavior, and per-date diagnostics in the README; verify every documented command resolves the intended task.

## 5. Similar Line Items

- [ ] 5.1 Add deterministic checks for the TTM EBITDA labels, including distinct EBITDA and Normalized EBITDA values for MSFT and GOOG and the identical AAPL control; verify the expected values match the frozen statement rows.
- [ ] 5.2 Implement an independently discoverable milestone 3E task that requests the row labeled exactly `EBITDA` without calling attention to Normalized EBITDA, uses `generate()`, and exact-scores the copied TTM string; verify Inspect discovers three samples and their metadata identifies AAPL as the non-discriminating control.
- [ ] 5.3 Document milestone 3E discovery, both baseline-model commands, and the need to interpret MSFT and GOOG per-sample results separately from the AAPL control; verify every documented command resolves the intended task.

## 6. Earnings-Call Transcript Acquisition and Validation

- [ ] 6.1 Inspect the installed DefeatBeta API for earnings-call transcript operations and select explicit, comparable ticker/period inputs for AAPL, MSFT, and GOOG; verify the chosen call and period-selection behavior with a small read-only invocation or API-level inspection before writing the acquisition path.
- [ ] 6.2 Implement the one-time transcript acquisition operation with hardcoded selected inputs, readable files under `data/earnings_call_transcripts/`, auditable ticker/period metadata, and explicit unavailable-data handling; run it once and verify exactly three non-empty fixtures are saved or that unavailable inputs are reported without placeholder files.
- [ ] 6.3 Inspect and record each acquired fixture's reporting period, quarterly-revenue wording and value, prepared-remarks/Q&A structure, character or token size, and representation artifacts; verify all three contain a comparable explicitly reported quarterly revenue value and reasonably fit the intended local-model context before proceeding.
- [ ] 6.4 If task 6.3 fails its comparability or context check, pause implementation and revise the OpenSpec proposal, spec, design, and remaining tasks with the observed evidence; verify the revised change validates before resuming. If it passes, record that no revision was required.

## 7. Earnings-Call Transcript Extraction

- [ ] 7.1 After the transcript checkpoint passes, add scorer and fixture checks for exact quarterly-revenue extraction, wrong units or formatting, surrounding prose, fixture presence, and auditable source locations; verify the test command passes against all three frozen transcripts.
- [ ] 7.2 Implement an independently discoverable milestone 3F task with one complete saved transcript per ticker, manually verified exact targets, `generate()`, and no runtime network access; verify Inspect discovers the task and loads all three samples solely from local fixtures.
- [ ] 7.3 Document transcript acquisition, fixture inspection results, milestone 3F discovery, both baseline-model commands, expected context considerations, and per-sample review in the README; verify every documented eval command resolves the intended task without contacting DefeatBeta.

## 8. Cross-Task Verification

- [ ] 8.1 Run the complete deterministic test suite and Inspect task discovery across milestones 1, 2, and all implemented milestone 3 modules; verify earlier tasks remain unchanged and every robustness task is independently listed.
- [ ] 8.2 Add README guidance for repeated runs or epochs with fixed model and generation settings, then verify the documented command is accepted by the installed Inspect CLI and preserves individual sample outputs in logs.
- [ ] 8.3 Run `openspec validate add-extraction-robustness-evals --strict` and resolve every reported issue; verify strict validation completes successfully.
