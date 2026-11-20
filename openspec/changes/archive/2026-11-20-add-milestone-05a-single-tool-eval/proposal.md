# Proposal

## Why

The project has evaluated direct generation but has not yet established a controlled baseline for native tool use. Milestone 5A needs a minimal, deterministic task that verifies the local Inspect/Ollama stack can require one financial lookup, preserve its trajectory, and produce a structured grounded answer before later milestones add tool selection or planning.

## What Changes

- Add an independently runnable Milestone 5A Inspect task with one `get_financial_metric` tool backed by frozen local data.
- Ask one locked question each for AAPL, MSFT, and GOOG, with the requested facts hidden behind the tool rather than included in the prompt.
- Require exactly one financial lookup before a separate final generation returns a one-field JSON object.
- Add deterministic component scoring for tool protocol, tool identity, argument correctness, call count, structured final output, value correctness, and grounding.
- Preserve complete messages, tool calls, tool results, final output, errors, token usage, and timing in Inspect logs.
- Document the prompt contract, Inspect tool-definition mechanism, local smoke-run procedure, and compatibility findings for the supported Gemma models.

## Capabilities

### New Capabilities

- `tool-using-financial-agent-eval`: Controlled evaluation of a financial agent's tool calls, arguments, trajectory, structured final answer, and grounding.

### Modified Capabilities

None.

## Impact

- Adds a Milestone 5A eval module, deterministic frozen lookup data, and tests.
- Adds Inspect tool and multi-generation solver usage not present in the current eval suite.
- Extends README run and result-review documentation.
- Uses the existing Inspect AI dependency and local Ollama models; no live service or new runtime dependency is introduced.
