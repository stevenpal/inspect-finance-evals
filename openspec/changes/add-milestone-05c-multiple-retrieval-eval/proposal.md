# Proposal

## Why

Milestone 5B established automatic selection and recovery for one requested fact. The next isolated capability is determining whether an agent can decompose a request into multiple independent evidence needs, retrieve the complete set efficiently, and preserve the association between each value and its requested identity without also testing comparison, ranking, or calculation.

## What Changes

- Add an independently runnable Milestone 5C evaluation with locked retrieval-only cases requiring two or three facts.
- Cover repeated calls to one retrieval tool and calls across different retrieval tools while ensuring no call depends on another result.
- Require a naturally generated JSON object containing an unordered `results` array whose entries each contain exactly `request_id` and `value`; do not use provider-enforced response schemas or repair malformed final output.
- Add bounded multi-call trajectory handling with recovery headroom and a tool-free diagnostic finalization only after budget exhaustion.
- Score required-evidence recall, retrieved-evidence precision, duplicate and excess calls, missing, duplicate, conflicting, and unexpected result entries, request/value association, grounding, natural JSON adherence, and clean versus recovered completion.
- Reuse the frozen Milestone 5B financial world and three retrieval interfaces without changing Milestone 5A or 5B behavior.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `tool-using-financial-agent-eval`: Add deterministic evaluation of multiple independent retrieval calls and unordered, identity-preserving structured results.

## Impact

- Adds a Milestone 5C fixture or case manifest, Inspect task/solver/scorer module, task registration, tests, and run documentation.
- Reuses the existing `get_financial_metric`, `get_company_profile`, and `get_market_price` contracts and frozen source data.
- Adds no live-data dependency, calculator, state mutation, ranking, comparison, threshold analysis, or provider-constrained final generation.
