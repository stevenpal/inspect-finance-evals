# Proposal

## Why

The project needs a small, reproducible baseline for learning how Inspect AI evaluates local models before adding structured outputs, subjective grading, or agent behavior. A deterministic single-value extraction task isolates the core eval loop and makes differences between Ollama models easy to inspect.

## What Changes

- Add a one-time data acquisition command that retrieves quarterly income statements for AAPL, MSFT, and GOOG through Defeat Beta and saves stable local text fixtures.
- Add manually verified targets for the `total_revenue` value in the most recent reporting period represented by each saved fixture.
- Add an Inspect AI task with three samples that asks models to return each statement's latest total revenue exactly as shown.
- Score responses deterministically using exact matching without unit or numeric normalization.
- Document how to acquire the fixtures once, review the labels, and run the same eval against `gemma4:e2b` and `qwen3.5:4b` through Ollama.

## Capabilities

### New Capabilities

- `revenue-extraction-eval`: Provides a frozen quarterly-income-statement dataset and a deterministic Inspect eval for comparing local models on single-value total-revenue extraction.

### Modified Capabilities

None.

## Impact

- Adds Inspect AI and Defeat Beta API as project dependencies.
- Adds a one-time acquisition entry point, committed financial-statement fixtures and labels, an Inspect eval task, and focused tests.
- Requires network access only when explicitly acquiring fixtures and a running local Ollama service only when executing the eval.
- Does not change or refresh fixtures during normal eval runs.
