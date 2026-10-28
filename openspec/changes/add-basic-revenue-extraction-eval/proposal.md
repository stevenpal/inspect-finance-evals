# Proposal

## Why

The project needs a small, reproducible baseline for learning how Inspect AI evaluates local models before adding structured outputs, subjective grading, or agent behavior. A deterministic single-value extraction task isolates the core eval loop and makes differences between Ollama models easy to inspect.

## What Changes

- Add a small script with a hardcoded list of AAPL, MSFT, and GOOG that retrieves each ticker's quarterly income statement from Defeat Beta and writes it to a local text file.
- Add manually verified targets for the `total_revenue` value in the most recent reporting period represented by each saved fixture.
- Add an Inspect AI task with three samples that asks models to return each statement's latest total revenue exactly as shown.
- Score responses deterministically using exact matching without unit or numeric normalization.
- Document how to run the acquisition script, review the labels, and run the same eval against `gemma4:e2b` and `qwen3.5:4b` through Ollama.

## Capabilities

### New Capabilities

- `revenue-extraction-eval`: Provides a frozen quarterly-income-statement dataset and a deterministic Inspect eval for comparing local models on single-value total-revenue extraction.

### Modified Capabilities

None.

## Impact

- Adds Inspect AI and Defeat Beta API as project dependencies.
- Adds a small acquisition script, saved financial-statement fixtures and labels, and an Inspect eval task.
- Requires network access when running the acquisition script and a running local Ollama service when executing the eval.
- Keeps fixture acquisition separate from normal eval runs.
