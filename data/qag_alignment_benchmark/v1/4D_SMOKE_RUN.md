# Milestone 4D per-ticker smoke run

Run one stable ticker sample sequentially before attempting a complete epoch:

```console
uv run inspect eval src/inspect_finance_evals/evals/milestone_04d_model_generated_summary_qag.py@model_generated_summary_qag --model ollama/gemma4:e2b --sample-id aapl-model-generated-summary-qag --epochs 1 --temperature 0 --max-samples 1 --max-connections 1 --log-dir logs/milestone_04d/e2b
```

Do not use `--no-log-samples`. Use one summary generated during this sample for
both QAG paths; do not repair, paraphrase, or replace it between calls.

## Run record

- Date and time:
- Ticker and fiscal period:
- Summarizer model (requested / resolved / provider-reported):
- Generator model (requested / resolved / provider-reported):
- Answerer model (requested / resolved / provider-reported):
- Summary, generation, and answer settings:
- Inspect log:

## Summary generation and gate

- Summary call completed / failed:
- Raw and parsed response retained:
- JSON valid:
- Exact schema valid:
- Summary eligible:
- Eligibility reasons:
- Word count and word-limit result:
- Target identity:
- Citation coverage / existence:
- Cited financial-token fidelity:
- Empty / duplicate content:

If the summary is ineligible, confirm that coverage and alignment are
unavailable, both QAG paths are `not_executed`, exactly one call was attempted,
and no question-generation or answer prompts exist. Stop reconciliation there.

## QAG reconciliation for an eligible summary

- Source-derived propositions (generated / usable / excluded / eligible):
- Summary-derived propositions (generated / usable / excluded / eligible):
- Coverage numerator / denominator / value:
- Covered / omitted / contradicted counts:
- Source generating-context yes rate:
- Alignment numerator / denominator / value:
- Supported / unsupported / contradicted counts:
- Summary generating-context yes rate:
- Malformed or non-evaluable trials:
- Attempted / completed / failed / skipped calls:
- Total / summary / coverage / alignment elapsed time:

Confirm each aggregate count from the retained inventories, exclusions,
propositions, and paired trials. Record partial QAG failures without discarding
unaffected path or trial results. Keep all deterministic summary components,
coverage, alignment, contamination diagnostics, and timing separate.

A contract-compliant inventory produces 43 through 75 total calls. If either
generated inventory violates its count range, record that diagnostic and
reconcile the actual call count from all structurally usable propositions; the
4C.5 usability rule can legitimately produce a total above 75.
