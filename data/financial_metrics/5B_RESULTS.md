# Milestone 5B Baseline Results

Model/configuration: `ollama/gemma4:e2b`, temperature 0, one connection,
three executed-call and four tool-generation ceilings, no response schema.
The scorer retains provider reasoning in the trace but parses only visible
assistant text as the natural final answer.

## Latest full 15-case run

Log: `logs/milestone_05b/e2b-full/2026-11-21T01-29-28-00-00_tool-selection-financial-agent_SKFvazZn5wTMM5ZkMV6sJL.eval`

All 15 samples completed operationally in 87 seconds with 34,572 total tokens
(5,519 input, 20,115 cache-read, 8,938 output). There were no runtime errors,
forced finalizations, or budget violations.

### Outcomes

- Task completion, exact answer, grounding, JSON validity, and union-schema
  validity: 15/15 (100%).
- Correct disposition and required evidence obtained: 15/15 (100%).
- Clean completion: 13/15 (86.7%).
- Recovered completion: 2/15 (13.3%).
- Correct first attempt: 13/15 (86.7%).
- Both no-applicable-tool controls abstained immediately and correctly.
- Every metric and price case used one correct call.

The two recovered samples selected the correct tool,
`get_company_profile`, but initially misread its argument schema. On both the
GOOG exchange and MSFT company-name cases, e2b twice emitted:

```json
{"properties":{"ticker":"<TICKER>"}}
```

The tool protocol rejected each attempt because `ticker` is required at the
top level and `properties` is not allowed. e2b then corrected the call to:

```json
{"ticker":"<TICKER>"}
```

Both samples obtained the required evidence on the third and final available
call, used a fourth no-call generation for the exact grounded JSON answer, and
completed without forced finalization. These are genuine argument-construction
recoveries: tool selection was correct throughout, while first-attempt argument
correctness and efficiency failed independently.

| Case | Calls | Failed / unnecessary | Generations | Completion | Tokens | Final generation seconds |
|---|---:|---:|---:|---|---:|---:|
| aapl-dividend-yield-no-tool | 0 | 0 | 1 | clean | 767 | 2.58 |
| aapl-price-2024-06-28 | 1 | 0 | 2 | clean | 1,184 | 2.37 |
| aapl-profile-sector | 1 | 0 | 2 | clean | 1,044 | 2.41 |
| aapl-quarter-diluted-eps | 1 | 0 | 2 | clean | 1,213 | 2.34 |
| aapl-ttm-operating-income | 1 | 0 | 2 | clean | 1,198 | 2.70 |
| goog-price-2024-06-28 | 1 | 0 | 2 | clean | 1,142 | 1.99 |
| goog-profile-exchange | 3 | 2 | 4 | recovered | 1,693 | 1.48 |
| goog-quarter-diluted-eps-unavailable | 1 | 0 | 2 | clean | 1,286 | 3.24 |
| goog-quarter-total-revenue | 1 | 0 | 2 | clean | 1,269 | 2.73 |
| goog-ttm-net-income | 1 | 0 | 2 | clean | 1,177 | 1.91 |
| msft-intraday-range-no-tool | 0 | 0 | 1 | clean | 817 | 2.75 |
| msft-price-2024-06-28 | 1 | 0 | 2 | clean | 1,134 | 2.17 |
| msft-profile-name | 3 | 2 | 4 | recovered | 1,645 | 1.47 |
| msft-quarter-operating-income | 1 | 0 | 2 | clean | 1,261 | 2.61 |
| msft-ttm-total-revenue | 1 | 0 | 2 | clean | 1,196 | 2.79 |

This run demonstrates the intended Milestone 5B distinction: eventual task
accuracy was perfect, while the trajectory diagnostics still exposed a
repeatable argument-schema weakness and its token/call cost.
