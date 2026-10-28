# Tasks

## 1. Establish the Eval Environment

- [ ] 1.1 Add compatible, pinned Inspect AI, Defeat Beta API, and test dependencies to the project and verify the environment installs and imports them successfully with `uv sync` and import checks.
- [ ] 1.2 Add the initial data, eval, and test directory structure and verify the package and test runner discover the empty scaffolding without errors.

## 2. Acquire and Label the Static Dataset

- [ ] 2.1 Implement deterministic rendering and validation for a Defeat Beta quarterly income statement, including reporting-period ordering and presence of `total_revenue`, and verify focused unit tests with fake statement data pass.
- [ ] 2.2 Implement the explicit AAPL/MSFT/GOOG acquisition command with staged publication, acquisition metadata, clear per-ticker failures, and opt-in replacement of existing files; verify unit tests cover all three tickers, partial failure, and overwrite protection without network access.
- [ ] 2.3 Document the one-time acquisition workflow next to the command, run it to create the three committed text fixtures, and verify each fixture is readable, complete, and records its acquisition time and latest reporting period.
- [ ] 2.4 Manually inspect each fixture's latest period, create the three-record JSONL manifest with stable IDs and exact `total_revenue` target strings, and verify every target is a verbatim value visible in its referenced fixture.

## 3. Build the Inspect Task

- [ ] 3.1 Implement manifest validation and local sample loading, then verify tests reject missing, duplicate, malformed, or mismatched records and load exactly the AAPL, MSFT, and GOOG samples without invoking Defeat Beta.
- [ ] 3.2 Implement the shared prompt template and Inspect task using the standard generation solver and exact-position non-numeric matching, then verify tests cover an exact answer, surrounding whitespace, added explanation, and numerically equivalent alternate formatting.
- [ ] 3.3 Add task-level tests using controlled local fixtures or a mock model and verify Inspect records stable sample IDs, raw responses, per-sample verdicts, and aggregate accuracy.

## 4. Run and Explain the Baseline

- [ ] 4.1 Document the dataset layout, question, target-labeling process, exact-scoring semantics, generation settings, and Inspect log review workflow; verify every documented local command resolves the intended task and paths.
- [ ] 4.2 Document and run equivalent Inspect commands for `ollama/gemma4:e2b` and `ollama/qwen3.5:4b` with temperature zero and the same token limit, then verify both runs produce logs containing all three scored samples and record the installed model details used for comparison.
- [ ] 4.3 Run the complete offline test suite and project checks, and verify acquisition tests require neither network access nor Ollama while eval execution does not access Defeat Beta.
