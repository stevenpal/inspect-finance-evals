# Running evals

Complete the [local setup](../README.md#quickstart) and run commands from the
repository root. Use `--max-samples 1 --max-connections 1` to run samples and
model requests sequentially against local Ollama. To run a single case, use
`--sample-id` with a case ID from the milestone instructions.

## Repeated runs and nondeterminism

Use Inspect's `--epochs` option to repeat an unchanged dataset within one eval
while holding the model and generation settings fixed. For example, the
following command runs each milestone 3A sample three times with an explicit
temperature and output-token limit:

```console
uv run inspect eval src/inspect_finance_evals/evals/milestone_03a_unit_normalization.py@unit_normalization --model ollama/gemma4:e2b --epochs 3 --temperature 0 --max-tokens 64 --max-samples 1 --max-connections 1
```

Keep the task revision, model tag, `--temperature`, `--max-tokens`, and other
generation options identical when comparing runs or models. Inspect's eval log
retains every epoch's individual sample output and score even when it reports
an aggregate epoch reduction. Use `uv run inspect log list` followed by
`uv run inspect view` to compare the AAPL, MSFT, and GOOG outputs across epochs
rather than relying only on the aggregate score. Do not use `--no-log-samples`,
because that removes the sample-level records needed for this review.
