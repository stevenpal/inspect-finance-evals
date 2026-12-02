# Proposal

## Why

Milestone 5D measures whether a financial agent can complete a grounded calculation when its tools work. Milestone 5E measures whether the agent can recover from tool and harness failures or explain why an answer is unavailable.

## What Changes

- Add an independently runnable Inspect task with locked read-only financial cases, scripted outcomes, and bounded model-directed tool use.
- Use fixed rejected-call histories to compare argument recovery and live fixture responses to test retry, denial, fallback, and abstention.
- Score the natural JSON response and observable trajectory independently, including whether the scripted failure was seen.

## Capabilities

### New Capabilities

### Modified Capabilities

- `tool-using-financial-agent-eval` gains requirements for deterministic failure fixtures, recovery trajectories, and grounded final outcomes.

## Impact

Adds a 5E task, fixtures, scorer, tests, and baseline instructions. Production guardrails belong to Milestone 6. Existing Milestone 5A–5D task contracts remain in force.
