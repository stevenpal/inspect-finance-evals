# Proposal

## Why

Milestone 4B.1 establishes how the holistic evaluator behaves on source-supported summaries, but it cannot measure whether the evaluator detects controlled errors. Milestone 4B.2 needs a small, auditable single-mutation benchmark that exercises every fixed error class while preserving an apples-to-apples comparison with the clean baselines and remaining practical to run on local models.

## What Changes

- Extend the versioned holistic-summary benchmark with nine manually authored variants, exactly one for each fixed evaluator error class and exactly one mutation per candidate.
- Evaluate the three source-supported baselines and nine mutated candidates through the same task, prompt builder, response schema, model settings, and scorer path, without exposing hidden mutation labels to the evaluator.
- Add hidden mutation labels for the affected category and claim, expected error type, source-supported partner, and adjudicated transcript evidence.
- Add auditable mutation measurements for category-and-type error matching, precision, recall, F1, claim localization, evidence-reference validity and overlap, unexpected findings, exact error-set match, and source-supported-baseline behavior.
- Keep automatic string and paragraph comparisons explicitly separate from semantic adjudication so reviewers can distinguish evaluator failures from deterministic matching limitations.
- Document a minimum one-epoch Gemma smoke run over all twelve cases; defer broader repeatability claims and expensive Qwen runs until the cases and automatic checks have been reviewed.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `holistic-summary-evaluator-benchmark`: Extend the clean-baseline benchmark with controlled single-mutation cases, hidden labels, scalable error matching and measurements, paired clean-versus-mutated evaluation, and auditable scoring details.

## Impact

- Extends `data/holistic_summary_benchmark/v1/` with mutation fixtures and manifest metadata while preserving the three frozen source-supported summaries.
- Extends the milestone 4B evaluator task and scorer so clean and mutated samples share one evaluation path.
- Adds focused fixture, prompt-isolation, matching, scoring, and task tests.
- Adds milestone 4B.2 run and adjudication guidance to the project documentation.
- Does not add external dependencies or change the evaluator-facing response contract.
