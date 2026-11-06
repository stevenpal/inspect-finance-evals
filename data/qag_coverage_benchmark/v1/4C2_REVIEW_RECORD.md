# Milestone 4C.2 manual review record

Review date: 2026-11-06 (America/Los_Angeles)

Reviewer: Codex, incorporating the project owner's qualitative review

Benchmark version: `2.0.1`

All runs used Ollama, temperature zero, one sample and one connection at a
time, and no task-level output-token override. Exact retained log paths and
run-level structural results are listed in `4C2_FINDINGS.md`.

## Structural diagnostics

| Model | Sample | JSON | Top level | Item shape | Count | Category | Materiality | Evidence |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| e2b | AAPL | pass | pass | pass | fail (30) | pass | pass | pass |
| e2b | MSFT | pass | pass | pass | fail (31) | pass | pass | pass |
| e2b | GOOG | pass | pass | pass | fail (32) | pass | pass | pass |
| e4b | AAPL | pass | pass | pass | pass (20) | pass | pass | pass |
| e4b | GOOG | pass | pass | pass | pass (20) | pass | pass | pass |
| e4b | MSFT | pass | pass | pass | pass (20) | pass | pass | pass |

No retained response was repaired. Earlier malformed/truncated development
runs are excluded from semantic review and described in the findings document.

## Item-level exceptions and ambiguities

Items not listed below were reviewed as source-supported with sufficient cited
evidence and no clear fidelity failure. “Pass” here does not imply a reference-
inventory match or endorsement of the model's prioritization.

| Model/sample | Item(s) | Dimension | Disposition | Notes |
| --- | --- | --- | --- | --- |
| e2b/AAPL | 4, 9, 12 | duplication | fail | Three overlapping Mac growth/lineup facts consume multiple slots. |
| e2b/AAPL | 2, 11 | duplication | ambiguous | Both concern iPhone growth, but one is quarterly value/growth and one describes the cycle year to date. |
| e2b/AAPL | 23 | fidelity | fail | The 47%–48% figure is a gross-margin range, not the size of a sequential change. |
| e2b/AAPL | 25, 26, 28, 30 | category | fail | Investment, manufacturing, and compute-model facts are not best classified as risks or uncertainties. |
| e2b/AAPL | 29 | materiality | fail | Generic long-term AI opportunity is weak relative to omitted reported financial facts. |
| e2b/MSFT | 8–12 | fidelity | ambiguous | Several paragraph-27/28 disclosures appear to be quarter-specific but are phrased as full-fiscal-year results. |
| e2b/MSFT | 21, 22, 25 | category | fail | Compliance volume, a security product launch, and CapEx outlook are not best represented as current risks. |
| e2b/MSFT | 23 | category | fail | A healthcare automation expectation is a product fact/outlook but is low priority versus omitted company guidance. |
| e2b/GOOG | 5 | category | fail | Cloud backlog is a product/segment metric, not consolidated quarterly performance. |
| e2b/GOOG | 8, 9, 18, 28 | standalone form | fail | These closely echo promotional transcript wording or lack a concrete investor-relevant factual relationship. |
| e2b/GOOG | 22, 28, 30, 31 | category | fail | TAM, model positioning, compute allocation, and demand confidence are not all risks or uncertainties. |
| e2b/GOOG | 25 | category/fidelity | fail | A future backlog-recognition expectation is labeled quarterly performance. |
| e4b/AAPL | 1–4, 8 | atomicity | ambiguous | Each combines a reported value with a growth/comparison fact; defensible as one relationship but requires two checks. |
| e4b/AAPL | 11–13, 19, 20 | materiality | ambiguous | Valid facts, but questionable inventory priority relative to omitted financial and guidance facts. |
| e4b/AAPL | 13 | category | fail | A planned program launch is better classified as outlook. |
| e4b/GOOG | 2, 4, 5 | atomicity | ambiguous | Each combines value and growth; this is useful context but creates two evaluator checks. |
| e4b/GOOG | 10 | attribution/fidelity | ambiguous | “Google Cloud security” paraphrases a statement that 90% of the Fortune 100 are Cloud security users. |
| e4b/MSFT | 1–4, 6–7, 9 | atomicity | ambiguous | Each combines a value with growth or another comparison and therefore requires multiple checks. |
| e4b/MSFT | 2 | fidelity | ambiguous | The generated 27% Microsoft Cloud growth does not clearly match the 26% reference fact and may reflect a different basis. |
| e4b/MSFT | 5–12, 20 | standalone form | ambiguous | Several historical propositions omit an explicit quarter or fiscal period. |
| e4b/MSFT | 20 | fidelity | ambiguous | The trailing prior-year-growth clause is contextual rather than a clean standalone comparison basis. |

No exact semantic duplicate was found in either available e4b set. The e2b
sets contain substantially more thematic overlap, especially in product facts.

## Set-level distribution

| Model | Ticker | Quarterly performance | Product/segment | Outlook | Risk/uncertainty | Critical | Important | Optional |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| e2b | AAPL | 9 | 9 | 4 | 8 | 9 | 21 | 0 |
| e2b | MSFT | 5 | 15 | 8 | 3 | 5 | 26 | 0 |
| e2b | GOOG | 4 | 18 | 4 | 6 | 5 | 27 | 0 |
| e4b | AAPL | 6 | 9 | 2 | 3 | 12 | 8 | 0 |
| e4b | GOOG | 8 | 7 | 3 | 2 | 11 | 9 | 0 |
| e4b | MSFT | 9 | 4 | 7 | 0 | 9 | 11 | 0 |

Category breadth is present in every available inventory, although e2b is
over-concentrated on product/segment facts and e4b has thin risk coverage,
including no risk items for MSFT. E4b prioritizes critical headline facts more strongly. E2b's larger
sets still omit important reference facts, indicating that its extra slots are
often spent on product detail rather than broader material-fact recovery.

## Source-supported 4C.1 inventory comparison

Only source-`yes` references are included. Ranges denote generated items in the
retained response order. A blank generated-item cell means `no_match`.

### E2b AAPL

| Reference | Generated item(s) | Label | Notes |
| --- | --- | --- | --- |
| q01, q03, q05–q11, q13, q17–q20 | 1–7, 10, 13–14, 18–23 | clear/partial matches | Strong headline and segment recovery; several value-plus-growth mappings are many-to-one. |
| q12, q16, q21–q23 | — | no_match | EPS, tax rate, net income, cash flow, and quantified installed base missed. |

### E2b MSFT

| Reference | Generated item(s) | Label | Notes |
| --- | --- | --- | --- |
| q09, q12–q13, q20–q21 | 1, 4, 10, 14, 29 | clear/partial matches | Annual results and selected cloud/Copilot facts recovered. |
| q01, q03–q08, q10–q11, q15, q18–q19, q22–q23 | — | no_match | Most quarterly headline, segment, margin, CapEx, supply, and total-guidance facts missed. |

### E2b GOOG

| Reference | Generated item(s) | Label | Notes |
| --- | --- | --- | --- |
| q07, q09–q14 | 4, 6, 23–24, 27, 30–31 | clear/partial matches | Stronger on growth, margin, CapEx, and capacity themes than dollar values. |
| q01, q03, q06, q08, q15–q19, q22–q23 | — | no_match | Headline and segment values plus free-cash-flow facts missed. |

### E4b AAPL

| Reference | Generated item(s) | Label | Notes |
| --- | --- | --- | --- |
| q01, q03, q05–q06, q09–q13, q17–q19 | 1–5, 8, 14–18 | clear/partial matches | Value-plus-growth propositions multiply match paired references. |
| q07–q08, q16, q20–q23 | — | no_match | iPad, wearables, tax rate, products revenue, net income, cash flow, and installed-base total missed. |

### E4b GOOG

| Reference | Generated item(s) | Label | Notes |
| --- | --- | --- | --- |
| q01, q03, q06–q08, q10–q11, q13–q15 | 1–6, 16, 18, 20 | clear_match | Headline, Cloud, Services, capacity, and CapEx facts recovered. |
| q16–q17 | 7–8 | partial_or_broader | Generated items give growth rates; references ask for revenue values. |
| q05, q09, q12, q18–q19, q22–q23 | — | no_match | Margins, third-party margin pressure, other segment values, and free cash flow missed. |

### E4b MSFT

| Reference | Generated item(s) | Label | Notes |
| --- | --- | --- | --- |
| q01, q04, q06–q08, q12–q13, q20–q21 | 1, 3–4, 8, 10, 13, 19–20 | clear/partial matches | Strong headline, segment, guidance, and Copilot recovery; annual revenue value and growth share one generated item. |
| q15 | 2 | ambiguous | The generated item reports $59.3 billion and 27% growth while the reference fact is 26% growth. |
| q03, q09–q11, q18–q19, q22–q23 | — | no_match | Operating income/margin, CapEx, Azure guidance, and all capacity/supply-demand facts missed. |

## Findings and interpretation boundary

There were no clear unsupported propositions in the two structurally valid e4b
inventories, though several labels and prioritization choices are debatable.
E2b's principal failures were count compliance, over-selection of product
details, transcript-like phrasing, and several category/fidelity issues. E4b
was more concise and investor-oriented, particularly for GOOG, but still
omitted material facts.

One deterministic run does not measure stability. This record contains no
aggregate coverage score and makes no claim about question answering, summary
alignment, end-to-end QAG, or general research validity.
