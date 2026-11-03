# Proposal

## Why

The project needs a constrained, auditable summarization task before it can responsibly introduce semantic or model-based summary evaluation. Milestone 4A establishes that baseline by fixing the desired summary contract and extending deterministic scoring only to properties whose expected behavior can be locked in advance.

## What Changes

- Add an investor-oriented earnings-call summary task over the existing frozen AAPL, MSFT, and GOOG transcript fixtures.
- Define one fixed output contract shared by both baseline models: exactly four labeled bullets, no more than 180 words total, covering quarterly performance, a material product or segment result, management outlook, and a material risk or uncertainty.
- Require every bullet to end with one or more citations to existing transcript paragraph numbers.
- Add independent deterministic diagnostics for output parsing, structure and length, category labels, target-company identity, citation syntax and existence, per-bullet citation coverage, cited numeric/date fidelity, and empty or duplicate bullets.
- Preserve complete outputs and component diagnostics in Inspect logs and document repeatable runs against the two existing local baseline models.
- Explicitly defer semantic completeness, materiality, factual entailment, and model-based judging to later milestone 4 changes.

## Capabilities

### New Capabilities

- `transcript-summary-eval`: Constrained, evidence-linked earnings-call summarization and deterministic contract diagnostics over frozen transcript fixtures.

### Modified Capabilities

None.

## Impact

The change adds a milestone 4A Inspect task and focused deterministic scorer tests, updates run and review guidance, and reuses the three files under `data/earnings_call_transcripts/` without changing acquisition or fixture contents. It introduces no live-data dependency and no model-based evaluator; runtime model generation continues through the existing Inspect/Ollama setup.
