# Milestone 4C.5 smoke-run result

## Configuration

- Date: 2026-11-12 America/Los_Angeles
- Sample: `aapl-end-to-end-qag`
- Generator model: `ollama/gemma4:e2b` (task-model fallback)
- Answerer model: `ollama/gemma4:e2b` (task-model fallback)
- Temperature: `0`
- Inspect log: `logs/milestone_04c5/e2b/2026-11-13T04-29-07-00-00_end-to-end-qag_K4pGd3piXkzB2wBRycyRwT.eval`

## Pipeline result

- Total elapsed time: 711.04 seconds (Inspect wall time 11m51s)
- Attempted / completed calls: 94 / 94
- Runtime failures: 0
- Source-derived propositions: 36 generated / 36 usable / 36 eligible
- Summary-derived propositions: 10 generated / 10 usable / 10 eligible

The source inventory exceeded the 4C.2 count contract of 16 through 24. Its
count diagnostic failed, but all 36 exact-shape items were retained and
answered as required by the 4C.5 usability boundary. The summary inventory was
within its 4-through-12 range.

## Metric reconciliation

- Coverage: 8 / 36 = 0.2222
- Coverage outcomes: 8 covered / 26 omitted / 2 contradicted
- Source generating-context yes rate: 36 / 36 = 1.0
- Alignment: 10 / 10 = 1.0
- Alignment outcomes: 10 supported / 0 unsupported / 0 contradicted
- Summary generating-context yes rate: 10 / 10 = 1.0
- Non-evaluable generating-context trials: 0 on both paths
- Non-evaluable comparison-context trials: 0 on both paths

The outcome counts sum to their eligible denominators, and the retained log
contains the generation records, all paired trials, per-call timing, model
roles, aggregate calculations, and the out-of-range source count diagnostic.
These results are a pipeline smoke observation, not a standalone conclusion
about model or summary quality.
