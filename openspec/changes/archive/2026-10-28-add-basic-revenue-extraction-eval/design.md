# Design

## Context

The repository is a minimal Python package with no eval framework or saved financial statements. This is a learning project with three inputs, not a production data pipeline. See `proposal.md` for motivation and `specs/revenue-extraction-eval/spec.md` for the behavior contract.

## Goals / Non-Goals

**Goals:**

- Save quarterly income statements for AAPL, MSFT, and GOOG as readable text files.
- Run a small Inspect eval repeatedly from those saved files.
- Keep the implementation short and easy to understand.

**Non-Goals:**

- Build a reusable or production-grade acquisition system.
- Protect existing files, stage atomic snapshots, or recover partial downloads.
- Validate or normalize Defeat Beta's response format.
- Unit test the acquisition script or mock the Defeat Beta API.
- Refresh fixtures automatically or track future quarters.
- Add structured output, LLM judging, tools, agents, or Harbor integration.

## Decisions

### Use a tiny hardcoded acquisition script

Create a standalone Python script of roughly 20 lines with a constant containing `AAPL`, `MSFT`, and `GOOG`. For each ticker, call Defeat Beta's quarterly income statement API and write the string representation to a text file in the eval's data directory.

The script may overwrite those files when rerun. It needs no command-line options, staging directory, metadata, replacement confirmation, custom rendering abstraction, validation layer, or automated tests. If a call fails, the Python exception is sufficient for this learning workflow.

### Keep evaluation local and explicit

The Inspect task reads the three saved statement files and never calls Defeat Beta. Define the three samples and their manually checked target values directly in the eval module; a separate manifest is unnecessary at this scale.

Each sample uses the same instruction: return only the latest reporting period's `total_revenue` value exactly as displayed. Use Inspect's standard generation solver and built-in exact text matching so surrounding whitespace can be ignored without numeric normalization.

### Select models through Inspect

Keep model selection out of the task. Run the same task separately with `ollama/gemma4:e2b` and `ollama/qwen3.5:4b` using Inspect's CLI, then inspect the generated logs.

## Risks / Trade-offs

- **Rerunning the script replaces saved statements** -> Acceptable because the script is run manually and the files are easy to regenerate.
- **A failure can leave only some files updated** -> Acceptable for three files; rerun the script or inspect the outputs manually.
- **Defeat Beta's printed representation may change** -> The saved files freeze the inputs used by the eval.
- **Three samples cannot support broad model-quality claims** -> Treat results as a harness-learning exercise, not a benchmark.

## Migration Plan

Add the dependencies and acquisition script, run it once to save the three statements, manually record the three targets in the eval module, and run the task against both Ollama models.
