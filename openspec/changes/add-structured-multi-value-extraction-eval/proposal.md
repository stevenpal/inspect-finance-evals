# Proposal

## Why

Milestone 2 should extend the existing deterministic extraction baseline to measure multi-field extraction and structured-output compliance without changing the frozen source documents. The repository layout and milestone 1 specification should also be aligned with the TTM behavior that was actually evaluated before adding another eval.

## What Changes

- Add a structured extraction Inspect task that requests TTM total revenue, operating income, net income attributable to common stockholders, and diluted EPS as a defined JSON object.
- Add deterministic diagnostics for JSON validity, schema compliance, each requested field, and aggregate field accuracy.
- Clarify that milestone 1 extracts total revenue from the TTM column rather than the latest quarterly column.
- Organize one-time acquisition scripts under `scripts/` and milestone eval modules under `src/inspect_finance_evals/evals/`.
- Move the existing frozen statements to the broader `data/income_statements/` directory and update all affected paths and documentation.
- Continue using the same three static AAPL, MSFT, and GOOG fixtures without adding unit-test infrastructure or fetching data during eval runs.

## Capabilities

### New Capabilities

- `structured-financial-extraction-eval`: Deterministic evaluation of a model's ability to return four exact TTM income-statement values in a defined JSON structure, with independent format and field-level diagnostics.

### Modified Capabilities

- `revenue-extraction-eval`: Correct the period-selection contract to require the TTM total revenue value and preserve the runnable milestone 1 baseline after repository reorganization.

## Impact

The change affects the acquisition script, the milestone 1 eval module, a new milestone 2 eval module, fixture paths, package structure, and README commands. It adds no new external service, live-data dependency, or automated-test framework.
