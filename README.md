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

## Milestone 3A: single-value unit normalization

Run the focused deterministic scorer tests, then confirm Inspect discovers the
unit-normalization task:

```console
uv run pytest tests/test_milestone_03a_unit_normalization.py
uv run inspect list tasks src/inspect_finance_evals/evals/milestone_03a_unit_normalization.py
```

Run the same milestone 3A task against each baseline model:

```console
uv run inspect eval src/inspect_finance_evals/evals/milestone_03a_unit_normalization.py@unit_normalization --model ollama/gemma4:e2b
uv run inspect eval src/inspect_finance_evals/evals/milestone_03a_unit_normalization.py@unit_normalization --model ollama/qwen3.5:4b
```

The prompt identifies the source values as thousands of dollars and asks for
TTM Total Revenue in billions. The scorer parses the complete trimmed response
as a decimal and compares it using exact decimal arithmetic. Insignificant
trailing zeros are accepted, but rounding, surrounding prose, units, currency
symbols, and other non-numeric output are rejected.

After a run, use `inspect log list` and `inspect view`. Review the aggregate
`accuracy` score and each AAPL, MSFT, and GOOG sample's raw output, target,
score, and metadata to audit the source value and conversion.

List the generated logs, then open Inspect's log viewer to review aggregate
scores and each sample's input, output, and score. For milestone 2, inspect the
`json_valid`, `schema_valid`, `total_revenue`, `operating_income`, `net_income`,
`diluted_eps`, and `field_accuracy` diagnostics:

```console
uv run inspect log list
uv run inspect view
```
