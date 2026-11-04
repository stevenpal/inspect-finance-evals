# Source-supported-summary adjudication

Benchmark version: `1.0.0`

Evaluator protocol: `milestone-04b-holistic-summary-evaluator` revision `1.0.0`

These notes record the claim-level review behind the clean baseline fixtures.
They are benchmark-maintenance records and must not be included in evaluator
inputs. Conventional financial abbreviations are treated as semantically
equivalent to their expanded transcript forms when the amount, unit, entity,
period, and surrounding claim agree; for example, `$109.4B` is equivalent to
`$109.4 billion`.

## AAPL-source-supported-v1

| Claim | Category | Evidence | Adjudication note |
| --- | --- | ---: | --- |
| Apple reported June-quarter revenue of `$109.4B`. | quarterly_performance | 3 | Paragraph 3 identifies Apple, reports `$109.4 billion` in revenue, and describes the period as the June quarter. `B` is an accepted abbreviation for `billion`. |
| Revenue increased 16% year over year and set a June-quarter record. | quarterly_performance | 3 | Paragraph 3 says revenue was up 16% from a year ago and was a June-quarter record. |
| iPhone revenue was `$54.3B`. | product_or_segment | 6 | Paragraph 6 reports June-quarter iPhone revenue of `$54.3 billion`; the abbreviated form preserves amount and unit. |
| iPhone revenue increased 22% year over year and set a June-quarter record. | product_or_segment | 6 | Paragraph 6 states both the 22% year-over-year increase and the June-quarter record. |
| September-quarter revenue is expected to grow 9%-11% year over year. | outlook | 35 | Paragraph 35 explicitly gives the 9%-11% September-quarter total-revenue growth expectation. |
| Foreign exchange and worsening supply constraints are expected to weigh on that growth. | outlook | 35 | Paragraph 35 identifies a roughly 2.5-point sequential FX headwind and a significantly larger sequential impact from supply constraints. |
| Advanced-node availability constrains iPhone, Mac, and iPad supply. | risk_or_uncertainty | 37 | Paragraph 37 identifies advanced nodes used for Apple SoCs as the primary constraint and names all three affected product lines. |
| The supply-constraint impact is expected to increase significantly in the September quarter. | risk_or_uncertainty | 37 | Paragraph 37 gives this forward-looking expectation directly. |

## MSFT-source-supported-v1

| Claim | Category | Evidence | Adjudication note |
| --- | --- | ---: | --- |
| Microsoft reported quarterly revenue of `$90B`. | quarterly_performance | 23 | Paragraph 23 reports quarterly revenue of `$90 billion`; `B` is an accepted abbreviation for `billion`. |
| Quarterly revenue increased 18% year over year. | quarterly_performance | 23 | Paragraph 23 states the 18% increase and the call convention establishes year-over-year comparisons unless noted otherwise. |
| Quarterly operating income increased 18% year over year. | quarterly_performance | 23 | Paragraph 23 states that operating income increased 18%; this avoids confusing the separate annual `$155 billion` figure in the same paragraph with the quarter. |
| Intelligent Cloud revenue was `$39.3B` and increased 32% year over year. | product_or_segment | 29 | Paragraph 29 reports `$39.3 billion` and 32% growth for the segment. |
| Azure and other cloud services revenue increased 43% year over year. | product_or_segment | 29 | Paragraph 29 reports 43% revenue growth for Azure and other cloud services. |
| First-quarter revenue is expected to be `$89.85B-$90.95B`, or 16%-17% growth. | outlook | 40 | Paragraph 40 gives both the range and growth rate at the total-company level. |
| Azure is expected to grow about 45% in constant currency. | outlook | 38 | Paragraph 38 gives the approximately 45% constant-currency expectation. |
| Cloud demand continues to exceed available supply. | risk_or_uncertainty | 38 | Paragraph 38 explicitly states that customer demand continues to exceed supply. |
| Azure growth can vary with capacity, timing, and contract mix. | risk_or_uncertainty | 38 | Paragraph 38 lists these three sources of quarter-to-quarter variation. |

## GOOG-source-supported-v1

| Claim | Category | Evidence | Adjudication note |
| --- | --- | ---: | --- |
| Alphabet reported consolidated revenue of `$119.8B`, up 24% year over year. | quarterly_performance | 25 | Paragraph 25 reports consolidated revenue of `$119.8 billion`, up 24%; `B` is an accepted abbreviation for `billion`. |
| Operating income was `$40.8B`, up 30%, with a 34% operating margin. | quarterly_performance | 26 | Paragraph 26 reports all three values. |
| Google Cloud revenue rose 82% to `$24.8B`. | product_or_segment | 29 | Paragraph 29 reports the 82% increase and `$24.8 billion` revenue. |
| Cloud operating income more than tripled to `$8.8B`. | product_or_segment | 29 | Paragraph 29 states both the amount and year-over-year relationship. |
| Cloud operating margin reached 35.6%. | product_or_segment | 29 | Paragraph 29 reports the 35.6% margin. |
| Full-year 2026 capital-expenditure guidance increased to `$195B-$205B`. | outlook | 32 | Paragraph 32 gives the updated range and says it increased from the prior estimate. |
| Alphabet plans to use more third-party capacity in Q3, creating modest near-term margin pressure. | outlook | 32 | Paragraph 32 describes the bridging strategy and its expected margin effect. |
| Alphabet remains supply constrained. | risk_or_uncertainty | 38 | Paragraph 38 says the company remains in a supply-constrained environment. |
| Demand from cloud customers and across the business continues to outpace capacity investments. | risk_or_uncertainty | 38 | Paragraph 38 identifies those demand sources and says demand still outpaces the increased capacity. |

## Single-mutation adjudication

Each candidate below is a copy of its source-supported partner with exactly one
affected category. Present-claim labels replace the recorded source-supported atomic
claim with the recorded mutated atomic claim. The omission label uses
`mutated_claim: null`, and its source-supported atomic claim is absent from the
candidate. Evidence lists identify the primary transcript paragraphs for
review; they do not claim that every other paragraph is semantically invalid.

| Case | Partner | Category | Error type | Claim-and-evidence rationale |
| --- | --- | --- | --- | --- |
| `AAPL-incorrect-numeric-value-v1` | `AAPL-source-supported-v1` | quarterly_performance | incorrect_numeric_value | Replaces `$109.4B` with `$119.4B`; paragraph 3 reports `$109.4 billion`. |
| `AAPL-wrong-product-or-segment-v1` | `AAPL-source-supported-v1` | product_or_segment | wrong_product_or_segment | Assigns iPhone's `$54.3B`, 22% growth, and record to iPad; paragraph 6 identifies iPhone, while paragraph 8 reports iPad revenue of `$6.2 billion`. |
| `AAPL-material-omission-v1` | `AAPL-source-supported-v1` | risk_or_uncertainty | material_omission | Omits the expected significant sequential increase in supply-constraint impact; paragraphs 35 and 37 state that expectation. The remaining sentence still records the current constraint. |
| `AAPL-irrelevant-detail-v1` | `AAPL-source-supported-v1` | product_or_segment | irrelevant_detail | Replaces the material iPhone revenue result with a camera-feature detail from paragraph 6 that is true but not a material business-segment result. |
| `MSFT-historical-as-guidance-v1` | `MSFT-source-supported-v1` | quarterly_performance | historical_as_guidance | Changes the reported `$90B` quarterly result into an expectation; paragraph 23 identifies it as the completed quarter's revenue. |
| `MSFT-guidance-as-achieved-v1` | `MSFT-source-supported-v1` | outlook | guidance_as_achieved | Changes management's first-quarter revenue expectation into a reported result; paragraph 40 gives the range as forward guidance. |
| `MSFT-reversed-relationship-v1` | `MSFT-source-supported-v1` | risk_or_uncertainty | reversed_relationship | Reverses demand exceeding supply into supply exceeding demand; paragraphs 29 and 38 state the original relationship. |
| `GOOG-wrong-company-v1` | `GOOG-source-supported-v1` | quarterly_performance | wrong_company | Attributes Alphabet's consolidated result to Microsoft; paragraph 25 reports the result at the Alphabet level. |
| `GOOG-unsupported-causal-claim-v1` | `GOOG-source-supported-v1` | product_or_segment | unsupported_causal_claim | Adds that the 82% Cloud growth occurred because of TPU system sales; paragraph 29 says growth accelerated even excluding TPU sales and does not establish that causal claim. |

### Maintenance rules

- Keep the three `source_supported/` fixtures byte-for-byte frozen for benchmark
  revision `1.0.0`.
- Store evaluator-hidden labels only in `manifest.json`, never in candidate
  fixtures or evaluator-visible prompts.
- A present mutation must change only its labeled atomic claim, keep all other
  categories and citations equal to its source-supported partner, and place the full
  `mutated_claim` in the affected category.
- An omission must use `mutated_claim: null`, remove its labeled source-supported
  claim, and leave the rest of the partner unchanged.
- Evidence paragraph numbers must resolve in the case's complete local
  transcript. Benchmark loading must not generate, refresh, or fetch content.
- Any evaluator-facing protocol change requires a new shared protocol revision
  for both source-supported and mutation cases; results from different revisions are
  not directly comparable.
