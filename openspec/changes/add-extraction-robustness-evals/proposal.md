# Proposal

## Why

The existing evals establish single-value and structured extraction baselines, but they do not reveal whether a model can remain reliable when financial documents introduce units, competing periods, absent values, similar labels, or a different document representation. Milestone 3 should introduce those complications individually so each implementation remains understandable and each failure can be attributed to a specific robustness dimension.

## What Changes

- Add six independently runnable Inspect tasks, implemented in sequence:
  - single-value TTM Total Revenue normalization from statement values in thousands of dollars to an exact decimal number of billions;
  - structured TTM normalization of Total Revenue, Operating Income, and Net Income Common Stockholders to JSON numbers in billions;
  - structured Total Revenue extraction for three specified reporting periods;
  - structured Total Revenue extraction across periods with mixed present and missing values, using JSON `null` for displayed missing cells;
  - exact TTM EBITDA extraction in the presence of a similarly named Normalized EBITDA row; and
  - quarterly revenue extraction from frozen earnings-call transcript fixtures after their available content and size have been inspected.
- Add deterministic custom scoring appropriate to each task, including exact decimal comparison without rounding, schema and field diagnostics, exact period selection, and explicit null handling.
- Add a one-time DefeatBeta acquisition path for AAPL, MSFT, and GOOG earnings-call transcripts while keeping every eval run offline and fixture-based.
- Document discovery, execution, repeated-run comparison, and per-sample diagnostic review for each task.

## Capabilities

### New Capabilities

- `extraction-robustness-evals`: Provides isolated, reproducible evals for unit normalization, period selection, missing values, similar financial line items, and earnings-call transcript extraction.

### Modified Capabilities

None.

## Impact

- Adds milestone 3 eval modules under `src/inspect_finance_evals/evals/` while retaining the existing milestone 1 and 2 baselines unchanged.
- Reuses the three frozen income-statement fixtures for the first five tasks.
- Extends data acquisition and adds frozen transcript fixtures under `data/earnings_call_transcripts/` for AAPL, MSFT, and GOOG.
- Expands README guidance and may add focused scorer tests if a test structure is introduced.
- Does not add model tools or live network access during eval execution.
