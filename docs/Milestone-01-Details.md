# Milestone 1: Single-Value Extraction

Extract trailing-twelve-month total revenue from a quarterly income statement. Inspect scores the returned value against the expected text for each of the three companies.

## Data

The three frozen income statements are checked into
[`data/income_statements`](../data/income_statements). For a separate data
acquisition experiment, the following script fetches current statements and
overwrites the local fixtures. Use the checked-in statements when reproducing
the baseline because the expected answers are tied to that snapshot.

```console
uv run python scripts/acquire_statements.py
```

## Run the eval

Confirm Inspect discovers the milestone 1 revenue extraction task:

```console
uv run inspect list tasks src/inspect_finance_evals/evals/milestone_01_revenue_extraction.py
```

Run the milestone 1 revenue extraction task against each baseline model (with
Ollama running and both model tags installed):

```console
uv run inspect eval src/inspect_finance_evals/evals/milestone_01_revenue_extraction.py@revenue_extraction --model ollama/gemma4:e2b --max-samples 1 --max-connections 1
uv run inspect eval src/inspect_finance_evals/evals/milestone_01_revenue_extraction.py@revenue_extraction --model ollama/qwen3.5:4b --max-samples 1 --max-connections 1
```

See [Running evals](Running-Evals.md) for setup links and repeated runs.
