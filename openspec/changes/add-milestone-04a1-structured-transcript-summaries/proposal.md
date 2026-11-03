# Proposal

## Why

Milestone 4A showed that exact Markdown serialization makes otherwise useful deterministic summary diagnostics unavailable after superficial variations such as `*` bullets or comma-separated citations. Before semantic evaluator work begins in 4B, the project needs a machine-readable, evidence-linked summary baseline that separates structural validation from the open-ended prose being evaluated.

## What Changes

- Add milestone 4A.1 with a structured four-category investor-summary response whose fields contain summary text and paragraph-number arrays, and present that response shape explicitly in the prompt as well as through provider-assisted schema enforcement.
- Replace Markdown-specific parsing in the downstream baseline with JSON and schema diagnostics while retaining narrow deterministic checks for length, target identity, citation coverage and existence, cited financial-token fidelity, and empty or duplicate content.
- Keep semantic completeness, materiality, category correctness, and factual entailment explicitly outside deterministic scoring and defer them to 4B–4F.
- Remove the unvalidated 512-token generation cap from documented comparison commands; require identical settings across models without constraining hidden reasoning below a tested safe budget.
- Preserve milestone 4A as an observed negative result rather than silently rewriting its historical contract, while making 4A.1 the input contract inherited by later milestone 4 work.
- Update the milestone 4 plan to insert 4A.1 before the controlled-error benchmark and make 4B–4F consume the structured representation.

## Capabilities

### New Capabilities

- `structured-transcript-summary-eval`: Machine-readable, evidence-linked transcript summaries with independently auditable deterministic diagnostics suitable as the baseline for later semantic evaluator milestones.

### Modified Capabilities

None.

## Impact

The change will add an isolated milestone 4A.1 Inspect task and focused tests, reuse the existing frozen AAPL, MSFT, and GOOG transcript fixtures, and update milestone documentation and run guidance. It will not acquire data, introduce a model-based judge, alter the completed 4A task, or implement the 4B controlled-error benchmark.
