# Inspect Finance Evals

Acquire and save the three quarterly income statements:

```console
uv run python scripts/acquire_statements.py
```

Confirm Inspect discovers the milestone 1 revenue extraction task:

```console
uv run inspect list tasks src/inspect_finance_evals/evals/milestone_01_revenue_extraction.py
```

Run the milestone 1 revenue extraction task against each baseline model (with
Ollama running and both model tags installed):

```console
uv run inspect eval src/inspect_finance_evals/evals/milestone_01_revenue_extraction.py@revenue_extraction --model ollama/gemma4:e2b
uv run inspect eval src/inspect_finance_evals/evals/milestone_01_revenue_extraction.py@revenue_extraction --model ollama/qwen3.5:4b
```

Confirm Inspect discovers the milestone 2 structured extraction task:

```console
uv run inspect list tasks src/inspect_finance_evals/evals/milestone_02_structured_extraction.py
```

Run the unchanged milestone 2 task against each baseline model:

```console
uv run inspect eval src/inspect_finance_evals/evals/milestone_02_structured_extraction.py@structured_extraction --model ollama/gemma4:e2b
uv run inspect eval src/inspect_finance_evals/evals/milestone_02_structured_extraction.py@structured_extraction --model ollama/qwen3.5:4b
```

List the generated logs, then open Inspect's log viewer to review aggregate
scores and each sample's input, output, and score. For milestone 2, inspect the
`json_valid`, `schema_valid`, `total_revenue`, `operating_income`, `net_income`,
`diluted_eps`, and `field_accuracy` diagnostics:

```console
uv run inspect log list
uv run inspect view
```
