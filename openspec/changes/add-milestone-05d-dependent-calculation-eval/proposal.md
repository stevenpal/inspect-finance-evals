# Proposal

## Why

Milestone 5C measures independent evidence gathering. Milestone 5D measures whether an agent can use retrieved evidence to choose and execute a dependent calculation and ground its final answer in the result.

## What Changes

- Add an independently runnable 5D eval with nine locked revenue comparisons between fiscal quarters across AAPL, MSFT, and GOOGL.
- Give the agent a financial metric lookup and a calculator whose sole operation is `percentage_change`. Score the model's dependency order, operand mapping, and final answer from the observed trace.
- Add a separately runnable calculator-only smoke case with synthetic operands to diagnose tool protocol and argument failures.
- Document baseline runs with reasoning off for Qwen3.5 and on for Gemma.

## Capabilities

### New Capabilities

### Modified Capabilities

- `tool-using-financial-agent-eval` gains a dependent retrieval and calculation task and a calculator smoke task.

## Impact

Adds Inspect tasks, a frozen revenue fixture, deterministic scoring, tests, and baseline instructions. The existing 5A through 5C tasks retain their current fixtures and contracts. Other calculator operations and scripted recovery scenarios are outside this milestone.
