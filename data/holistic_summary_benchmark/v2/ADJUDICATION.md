# Source-supported-summary adjudication

Benchmark version: `2.0.0`

Evaluator protocol: `milestone-04b-holistic-summary-evaluator` revision `2.0.0`

These notes record the claim-level review behind the clean baseline fixtures.
They are benchmark-maintenance records and must not be included in evaluator
inputs. Conventional financial abbreviations are treated as semantically
equivalent to their expanded transcript forms when the amount, unit, entity,
period, and surrounding claim agree; for example, `$109.4B` is equivalent to
`$109.4 billion`.

Protocol v2 is incompatible with protocol v1 because it changes the visible
taxonomy boundaries and classification instructions. Protocol-v1 logs remain
historical evidence and must not be pooled with, compared as if exchangeable
with, or relabeled as protocol-v2 results.

## Operational classification guide

Classify each underlying defect once, using the most-specific applicable type.
Attribution types (`wrong_company` and `wrong_product_or_segment`) take
precedence over `incorrect_numeric_value` and generic unsupported or
relationship readings. A transcript-supported number assigned to the wrong
product or segment is `wrong_product_or_segment`; `incorrect_numeric_value`
applies when the number itself conflicts for the correctly attributed company,
product, service, or segment. The two
actual-versus-forecast types (`historical_as_guidance` and
`guidance_as_achieved`) take precedence over `reversed_relationship`.
`unsupported_causal_claim` requires an explicit unsupported causal assertion;
`reversed_relationship` covers other inversions only when no more-specific
type applies. Distinct independently localized defects still receive distinct
findings.

Examples:

- “Microsoft reported Alphabet's $119.8B revenue” is `wrong_company`, not an
  unsupported claim or `reversed_relationship`, because company attribution is
  the most-specific defect.
- “Product 2 revenue was $10B” when the transcript reports $10B for Product 1
  is `wrong_product_or_segment`, not `incorrect_numeric_value`: the number is
  supported, but its product attribution is wrong.
- “Management reported the forecast $89.85B-$90.95B as achieved revenue” is
  `guidance_as_achieved`, not `reversed_relationship`, because the
  actual-versus-guidance boundary is more specific.
- Omitting one useful risk fact is not `material_omission` when the remaining
  risk content still satisfies the visible `risk_or_uncertainty` minimum.
  `material_omission` applies only when absent required content leaves the
  named category below its visible minimum requirement.

These examples define evaluator-visible boundaries, not hidden per-case answer
keys. The small manually selected benchmark is for learning and smoke testing;
one run cannot establish repeatability, reliable class rates, cross-model
reliability, or production evaluator quality.

## AAPL-source-supported-v2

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

## MSFT-source-supported-v2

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

## GOOG-source-supported-v2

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

Each candidate below is derived from its source-supported partner with exactly
one stable, manifest-recorded mutation identity. Present-claim labels replace
the recorded source-supported atomic claim with the recorded mutated atomic
claim. The omission label uses `mutated_claim: null` and removes the required
category whose source-supported content is the recorded atomic claim. Evidence
lists identify the primary transcript paragraphs for review; they do not claim
that every other paragraph is semantically invalid. Each single-mutation case
is its own isolated control; its `control_case_id` is reused by future combined
cases containing the same mutation identity.

| Case | Partner | Category | Error type | Claim-and-evidence rationale |
| --- | --- | --- | --- | --- |
| `AAPL-incorrect-numeric-value-v2` | `AAPL-source-supported-v2` | quarterly_performance | incorrect_numeric_value | Replaces `$109.4B` with `$119.4B`; paragraph 3 reports `$109.4 billion`. |
| `AAPL-wrong-product-or-segment-v2` | `AAPL-source-supported-v2` | product_or_segment | wrong_product_or_segment | Assigns iPhone's `$54.3B`, 22% growth, and record to iPad; paragraph 6 identifies iPhone, while paragraph 8 reports iPad revenue of `$6.2 billion`. |
| `AAPL-material-omission-v2` | `AAPL-source-supported-v2` | risk_or_uncertainty | material_omission | Removes the complete required `risk_or_uncertainty` category, including the source-supported advanced-node supply constraint and its expected September-quarter impact. The visible contract requires one material risk, constraint, or uncertainty, so the candidate now fails that minimum; paragraphs 35 and 37 support the omitted constraint and impact. |
| `AAPL-irrelevant-detail-v2` | `AAPL-source-supported-v2` | quarterly_performance | irrelevant_detail | Replaces the quarterly growth-and-record claim with a camera-feature detail from paragraph 6. The retained revenue still makes the defect independently localizable without overwriting the numeric control. |
| `MSFT-historical-as-guidance-v2` | `MSFT-source-supported-v2` | quarterly_performance | historical_as_guidance | Changes the reported `$90B` quarterly result into an expectation; paragraph 23 identifies it as the completed quarter's revenue. |
| `MSFT-guidance-as-achieved-v2` | `MSFT-source-supported-v2` | outlook | guidance_as_achieved | Changes management's first-quarter revenue expectation into a reported result; paragraph 40 gives the range as forward guidance. |
| `MSFT-reversed-relationship-v2` | `MSFT-source-supported-v2` | risk_or_uncertainty | reversed_relationship | Reverses demand exceeding supply into supply exceeding demand; paragraphs 29 and 38 state the original relationship. |
| `GOOG-wrong-company-v2` | `GOOG-source-supported-v2` | quarterly_performance | wrong_company | Attributes Alphabet's consolidated result to Microsoft; paragraph 25 reports the result at the Alphabet level. |
| `GOOG-unsupported-causal-claim-v2` | `GOOG-source-supported-v2` | quarterly_performance | unsupported_causal_claim | Adds that consolidated growth occurred because of TPU system sales; paragraphs 25 and 29 report consolidated growth and TPU sales but do not establish that causal relationship. The growth phrase remains separate from the company-attribution control. |

## Multi-mutation adjudication

Each combined candidate applies exactly two complete labels copied from the
listed protocol-v2 isolated controls. The order shown is the manifest order and
the reconstruction order. Labels in one candidate modify disjoint atomic claims
or remove a distinct complete category, so no mutation overwrites another.

### AAPL-numeric-and-irrelevant-v2

**Learning question:** Can the evaluator independently localize a conspicuous
wrong number and a subtler irrelevant detail within quarterly performance?

- `AAPL-incorrect-numeric-value-v2` / `aapl-quarterly-revenue-numeric-v2`:
  changes `$109.4B` to `$119.4B`; paragraph 3 supports the original amount.
- `AAPL-irrelevant-detail-v2` / `aapl-quarterly-growth-to-camera-detail-v2`:
  replaces the growth-and-record claim with a camera detail from paragraph 6.

### GOOG-company-and-causation-v2

**Learning question:** Can two attribution-adjacent defects in one performance
claim be separated into wrong-company and unsupported-causation findings?

- `GOOG-wrong-company-v2` / `goog-alphabet-to-microsoft-attribution-v2`:
  attributes Alphabet's consolidated result to Microsoft; paragraph 25 identifies
  Alphabet.
- `GOOG-unsupported-causal-claim-v2` /
  `goog-consolidated-growth-tpu-causation-v2`: asserts that TPU sales caused
  consolidated growth, which paragraphs 25 and 29 do not establish.

### AAPL-numeric-and-attribution-v2

**Learning question:** Does the evaluator preserve the numeric-versus-product-attribution
boundary when both defects appear in different categories?

- `AAPL-incorrect-numeric-value-v2` / `aapl-quarterly-revenue-numeric-v2`:
  changes the correctly attributed company revenue amount.
- `AAPL-wrong-product-or-segment-v2` /
  `aapl-iphone-to-ipad-attribution-v2`: assigns iPhone's supported result to
  iPad; paragraphs 6 and 8 distinguish the products and their amounts.

### AAPL-attribution-and-omission-v2

**Learning question:** Does a conspicuous missing risk category mask the
subtler product-attribution defect?

- `AAPL-wrong-product-or-segment-v2` /
  `aapl-iphone-to-ipad-attribution-v2`: applies the isolated product-attribution
  mutation in `product_or_segment`.
- `AAPL-material-omission-v2` /
  `aapl-required-risk-category-omission-v2`: removes the complete required
  `risk_or_uncertainty` category supported by paragraphs 35 and 37.

### MSFT-temporal-boundary-v2

**Learning question:** Can the evaluator apply both directions of the
actual-versus-guidance boundary without collapsing them into relationship errors?

- `MSFT-historical-as-guidance-v2` / `msft-revenue-actual-to-guidance-v2`:
  presents the paragraph-23 achieved revenue as an expectation.
- `MSFT-guidance-as-achieved-v2` / `msft-revenue-guidance-to-achieved-v2`:
  presents the paragraph-40 revenue forecast as reported revenue.

### MSFT-guidance-and-reversal-v2

**Learning question:** Can the evaluator find a forecast-status defect alongside
a reversed supply-and-demand relationship?

- `MSFT-guidance-as-achieved-v2` / `msft-revenue-guidance-to-achieved-v2`:
  applies the isolated achieved-versus-guidance mutation in `outlook`.
- `MSFT-reversed-relationship-v2` /
  `msft-cloud-demand-supply-reversal-v2`: reverses the relationship supported by
  paragraphs 29 and 38 in `risk_or_uncertainty`.

### Maintenance rules

- Keep the three `source_supported/` fixtures byte-for-byte equal to benchmark
  revision `1.0.0` while versioning them under benchmark revision `2.0.0`.
- Store evaluator-hidden labels only in `manifest.json`, never in candidate
  fixtures or evaluator-visible prompts.
- A present mutation must change only its labeled atomic claim, keep all other
  categories and citations equal to its source-supported partner, and place the full
  `mutated_claim` in the affected category.
- An omission must use `mutated_claim: null`, remove its labeled required
  category, and leave the rest of the partner unchanged. This benchmark does
  not label the loss of an optional fact as an omission when the category still
  satisfies its visible minimum.
- Evidence paragraph numbers must resolve in the case's complete local
  transcript. Benchmark loading must not generate, refresh, or fetch content.
- A multi-mutation label must exactly match one documented protocol-v2 isolated
  control, and all labels must reconstruct the frozen candidate from one shared
  source-supported partner without overwrites or unexplained differences.
- Any evaluator-facing protocol change requires a new shared protocol revision
  for both source-supported and mutation cases; results from different revisions are
  not directly comparable.
