# Proposal

## Why

Milestone 5A established that the local Inspect/Ollama stack can complete one forced financial lookup and a separately constrained answer. Milestone 5B now needs to measure autonomous selection among several plausible tools, canonical argument construction, self-correction within a bounded trajectory, and natural compliance with a prompt-specified final JSON contract before later milestones add multi-fact reasoning.

## What Changes

- Add an independently runnable Milestone 5B Inspect task exposing `get_financial_metric`, `get_company_profile`, and `get_market_price` over one frozen, manually auditable financial world.
- Add 15 locked cases spanning financial metrics, company profiles, dated prices, an applicable lookup with unavailable data, and requests for which no offered tool applies.
- Let the model choose tools with automatic tool choice, retry incorrect calls, and decide it is finished by emitting the first assistant response containing no native tool calls.
- Limit each trajectory to three executed information-tool calls and four tool-phase model generations without requiring every trajectory to consume the full budget.
- State the mutually exclusive `{"value":"..."}` and enumerated `{"error":"..."}` contracts, with synthetic examples, in the initial prompt; validate the natural no-call response without a separate schema-constrained repair generation.
- Distinguish clean, recovered, incomplete, unnecessary-call, abstention, unavailable-data, formatting, grounding, and budget-exhaustion outcomes through deterministic component diagnostics and retained traces.
- Keep a possible follow-up experiment that adds a schema-constrained final generation out of Milestone 5B so natural and harness-enforced structured output can be compared separately.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `tool-using-financial-agent-eval`: Extend the controlled financial-agent evaluation from one forced lookup to bounded autonomous tool selection, argument construction, retry behavior, abstention, and unconstrained structured final output.

## Impact

- Adds a Milestone 5B eval module, expanded frozen tool fixtures, deterministic scorers, and focused tests while preserving Milestone 5A behavior.
- Extends README documentation with the case matrix, trajectory contract, diagnostic interpretation, and local smoke/full-run commands.
- Uses the existing Inspect AI and Ollama integration with no live data access or new runtime dependency.
