# Milestone 4C.5 per-ticker smoke run

Run one stable ticker sample sequentially before attempting a complete epoch:

```console
uv run inspect eval src/inspect_finance_evals/evals/milestone_04c5_end_to_end_qag.py@end_to_end_qag --model ollama/gemma4:e2b --sample-id aapl-end-to-end-qag --epochs 1 --temperature 0 --max-samples 1 --max-connections 1 --log-dir logs/milestone_04c5/e2b
```

Do not use `--no-log-samples`. Do not import or rerun 4C.1 through 4C.4 scores
as part of this task; use those benchmark findings only when interpreting 4C.5.

## Run record

- Date and time:
- Ticker and fiscal period:
- Generator model:
- Answerer model:
- Generator settings:
- Answerer settings:
- Source-derived proposition count (generated / usable / eligible):
- Summary-derived proposition count (generated / usable / eligible):
- Attempted calls:
- Completed calls:
- Runtime failures:
- Elapsed time (total):
- Coverage-path elapsed time:
- Alignment-path elapsed time:
- Inspect log:

## Metric reconciliation

- Coverage numerator / denominator / value:
- Covered / omitted / contradicted counts:
- Source generating-context yes rate:
- Alignment numerator / denominator / value:
- Supported / unsupported / contradicted counts:
- Summary generating-context yes rate:
- Malformed or non-evaluable trials:

Confirm each aggregate count from the retained generated items and paired
trials. Record a partial path failure without discarding the completed path.
