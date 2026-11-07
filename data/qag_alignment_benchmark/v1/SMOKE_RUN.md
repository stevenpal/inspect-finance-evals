# Milestone 4C.3 smoke and full-run guide

Benchmark: `milestone-04c3-summary-question-answering` version `1.0.0`

The registered task is
`src/inspect_finance_evals/evals/milestone_04c3_summary_question_answering.py@summary_question_answering`.
It contains 36 samples in stable AAPL, MSFT, GOOG order and makes two isolated
calls per sample, source first and summary second. A complete epoch therefore
makes 72 calls.

## Preflight and one-sample smoke test

Confirm task discovery and run stable sample `aapl-a01` against e2b:

```console
uv run inspect list tasks src/inspect_finance_evals/evals/milestone_04c3_summary_question_answering.py
uv run inspect eval src/inspect_finance_evals/evals/milestone_04c3_summary_question_answering.py@summary_question_answering --model ollama/gemma4:e2b --sample-id aapl-a01 --epochs 1 --temperature 0 --max-samples 1 --max-connections 1 --log-dir logs/milestone_04c3/e2b
```

The retained sample must show two complete prompts, two raw responses or a
retained per-trial runtime error, the strict one-property answer schema, and the
provider-reported model. Verify that each prompt contains exactly one context
and no gold labels or annotations before starting a full run.

## Sequential complete runs

Run one model at a time with one sample and one connection active. Do not use
`--limit`, `--sample-id`, or `--no-log-samples` for a complete epoch.

```console
uv run inspect eval src/inspect_finance_evals/evals/milestone_04c3_summary_question_answering.py@summary_question_answering --model ollama/gemma4:e2b --epochs 1 --temperature 0 --max-samples 1 --max-connections 1 --log-dir logs/milestone_04c3/e2b
uv run inspect eval src/inspect_finance_evals/evals/milestone_04c3_summary_question_answering.py@summary_question_answering --model ollama/gemma4:e4b --epochs 1 --temperature 0 --max-samples 1 --max-connections 1 --log-dir logs/milestone_04c3/e4b
```

The e4b run is an optional comparison, not a requirement to interpret the e2b
run. Separate log directories make evaluator identity explicit and prevent one
model's records from being mistaken for the other's. Record the requested model,
provider-reported model, benchmark version, run timestamp, epoch count,
temperature, sample count, completed call count, runtime errors, and malformed
responses with any findings.

## Retained-log review

```console
uv run inspect log list --log-dir logs/milestone_04c3/e2b
uv run inspect view --log-dir logs/milestone_04c3/e2b
uv run inspect log list --log-dir logs/milestone_04c3/e4b
uv run inspect view --log-dir logs/milestone_04c3/e4b
```

Confirm all 36 samples and 72 paired trials are retained for each complete run.
Review source and summary results separately, including confusion matrices,
per-label recall, ticker, expected answer, category, materiality, and proposition
kind. Report positive claims separately from contradiction, source-omission, and
unanswerable controls. These are fixed-benchmark answerer calibration results,
not a candidate-summary alignment score or end-to-end QAG result.
