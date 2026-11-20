# Milestone 5A Results

## Scope

These results establish initial native-tool compatibility and one locked
three-sample baseline for `ollama/gemma4:e2b`. They do not establish
nondeterministic reliability, tool selection among alternatives, recovery, or
multi-step planning.

Both runs used temperature zero, one connection, the `milestone-05a-v1`
fixture, `message_limit=6`, `turn_limit=2`, and an output-token limit of 4096.
No text-formatted tool-call fallback was present.

## Compatibility Smoke Run

- Model: `ollama/gemma4:e2b`
- Sample: `aapl-single-tool-total-revenue`
- Retained log:
  `logs/milestone_05a/e2b-smoke/2026-11-20T01-30-23-00-00_single-tool-financial-metric_UgmXwWzTdHKLDLZdvLJo6f.eval`
- Status: success
- Wall time: 12 seconds
- Total model usage: 1,069 tokens

The retained model event shows that Inspect passed Ollama one native function
named `get_financial_metric`. Its provider-facing definition contained the
tool description, an object schema with required string properties `ticker`,
`metric`, and `fiscal_period`, `additionalProperties: false`, and
`tool_choice: any`.

Gemma emitted one native call with:

```json
{
  "ticker": "AAPL",
  "metric": "total_revenue",
  "fiscal_period": "TTM"
}
```

Inspect resolved the call and appended the JSON evidence as a tool message.
The second provider request retained the prior user, assistant-call, and tool
messages, set `tool_choice` to `none`, and supplied the strict
`financial_metric_answer` response schema. The model continued successfully
with `{"value": "466,823,000"}`.

All fourteen component metrics were 1.0. This confirms compatibility for this
model and run across definition delivery, native call emission, argument
transport, result resolution, structured continuation, exact value, and
grounding. It is separate from the financial-answer result and does not prove
repeatability across epochs.

## Three-Sample Locked Run

- Model: `ollama/gemma4:e2b`
- Retained log:
  `logs/milestone_05a/e2b-epoch/2026-11-20T01-30-54-00-00_single-tool-financial-metric_4CUiaZtMbPY2TtsK95ruDu.eval`
- Status: success
- Wall-clock interval: 11 seconds
- Aggregate model usage: 2,891 tokens
  - Input tokens: 839
  - Cache-read input tokens: 967
  - Output tokens: 1,085

| Sample | Final value | Task complete | Sample time | Total tokens |
|---|---:|---:|---:|---:|
| AAPL | `466,823,000` | 1.0 | 3.849 s | 1,069 |
| GOOG | `445,866,000` | 1.0 | 3.802 s | 929 |
| MSFT | `331,839,000` | 1.0 | 3.314 s | 893 |

For every sample:

- Exactly one native `get_financial_metric` call was emitted.
- Ticker, metric, and fiscal-period arguments matched the hidden expected call.
- Tool execution returned the correct frozen evidence without an error.
- The final response was valid against the strict one-field JSON schema.
- The final value matched both the locked target and the observed tool result.
- Every trajectory, structured-output, value, grounding, and overall component
  scored 1.0.

The aggregate and per-sample token counts include both model generations;
cache-read accounting is reported separately by Inspect. Final-generation-only
usage and timing remain available in each score's metadata, while complete
per-generation events remain in the retained Inspect log.

## Interpretation

Milestone 5A's compatibility gate passed for `ollama/gemma4:e2b`, so the
three-sample run was appropriate. This single epoch is a runnable baseline, not
evidence that native calls are invariant across repeated runs or models. A
future `gemma4:e4b` run must use the same fixtures, prompt, tool definition,
solver, limits, and scorer before its results are compared.
