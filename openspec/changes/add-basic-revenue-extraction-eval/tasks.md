# Tasks

## 1. Set Up the Eval

- [x] 1.1 Add Inspect AI and Defeat Beta API as project dependencies and verify both import successfully.

## 2. Save the Three Statements

- [x] 2.1 Create an approximately 20-line script with a hardcoded `AAPL`, `MSFT`, and `GOOG` constant that calls Defeat Beta and writes each quarterly income statement to a text file; run it once and inspect the three output files.

## 3. Build the Inspect Task

- [x] 3.1 Manually identify the latest `total_revenue` value in each saved statement, record the three targets directly in the eval module, and verify each target appears verbatim in its statement.
- [x] 3.2 Implement the three-sample Inspect task with one shared extraction prompt, the standard generation solver, and exact text matching; run Inspect's task-discovery command and verify the task loads with three samples.

## 4. Run the Baseline

- [ ] 4.1 Document the minimal commands for acquiring the statements, running the eval, and viewing Inspect logs; verify the commands match the implemented paths and task name.
- [ ] 4.2 Run the unchanged task against `ollama/gemma4:e2b` and `ollama/qwen3.5:4b`, then verify both logs contain results for all three samples.
