# Milestone 2: Structured Multi-Value Extraction

Extract multiple financial values in a structured response from the same frozen statements used in milestone 1. Inspect evaluates the response structure and the returned values.

Use the [same frozen statements as milestone 1](Milestone-01-Details.md#data).

## Run the eval

Confirm Inspect discovers the milestone 2 structured extraction task:

```console
uv run inspect list tasks src/inspect_finance_evals/evals/milestone_02_structured_extraction.py
```

Run the unchanged milestone 2 task against each baseline model:

```console
uv run inspect eval src/inspect_finance_evals/evals/milestone_02_structured_extraction.py@structured_extraction --model ollama/gemma4:e2b --max-samples 1 --max-connections 1
uv run inspect eval src/inspect_finance_evals/evals/milestone_02_structured_extraction.py@structured_extraction --model ollama/qwen3.5:4b --max-samples 1 --max-connections 1
```

See [Running evals](Running-Evals.md) for setup links and repeated runs.
