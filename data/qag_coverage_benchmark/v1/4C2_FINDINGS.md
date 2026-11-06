# Milestone 4C.2 source-question generation findings

Run date: 2026-11-05 to 2026-11-06 (America/Los_Angeles)

Benchmark: `milestone-04c2-source-question-generation` version `2.0.1`

## Run inventory

The models were run one ticker at a time rather than as one three-sample CLI
invocation. Together, the retained per-ticker logs can represent an epoch only
where all three ticker runs are present with the same model and settings.

| Model | Ticker | Retained log | Items | Structural result |
| --- | --- | --- | ---: | --- |
| `ollama/gemma4:e2b` | AAPL | `logs/milestone_04c2/2026-11-06T06-40-57-00-00_source-question-generation_fDdwRTyEAyzmGkyfyViPn6.eval` | 30 | count failed; all other diagnostics passed |
| `ollama/gemma4:e2b` | MSFT | `logs/milestone_04c2/2026-11-06T07-09-35-00-00_source-question-generation_2wTfjtsfsBwixNKMQqxWoK.eval` | 31 | count failed; all other diagnostics passed |
| `ollama/gemma4:e2b` | GOOG | `logs/milestone_04c2/2026-11-06T07-24-32-00-00_source-question-generation_TSarAsz8ZkpD3PYtpC7W9x.eval` | 32 | count failed; all other diagnostics passed |
| `ollama/gemma4:e4b` | AAPL | `logs/milestone_04c2/2026-11-06T06-54-38-00-00_source-question-generation_niZMHqs6K3P3nMt7YfaRE4.eval` | 20 | all diagnostics passed |
| `ollama/gemma4:e4b` | GOOG | `logs/milestone_04c2/2026-11-06T07-43-31-00-00_source-question-generation_G3Arb8xiyYLRSL827wvaLB.eval` | 20 | all diagnostics passed |
| `ollama/gemma4:e4b` | MSFT | `logs/milestone_04c2/2026-11-06T18-07-54-00-00_source-question-generation_YGxbPNyiBRxA9ydaUfFeni.eval` | 20 | all diagnostics passed |

All retained runs used temperature zero, one sample and one model connection at
a time, and no task-level output-token limit. The earlier e4b GOOG attempts at
07:15 and 07:20 UTC ended with incomplete JSON under the former 4,096-token
task-level limit. The 07:43 UTC rerun, after removing that limit, completed and
passed every structural diagnostic. The earlier e2b AAPL malformed attempt at
06:39 UTC is likewise retained as development evidence but is not the reviewed
AAPL inventory.

## Structural findings

The output-token fix resolved the observed e4b truncation: both available e4b
final runs returned exact-schema, 20-item JSON inventories. It did not make the
e2b runs contract-valid. E2b returned parseable exact-schema JSON with valid
enums and evidence references, but exceeded the 24-item maximum on every
ticker. This is a selection/count-compliance failure, not a serialization
failure.

Neither model used `optional`. Across the reviewed final logs, e2b produced 19
`critical` and 74 `important` labels; e4b produced 32 `critical` and 28
`important` labels. Given information-dense transcripts and a prompt that
prioritizes roughly 20 critical and important investor facts, the absence of
optional items is understandable and is not itself a contract failure.

Category distributions were uneven. E2b heavily favored
`product_or_segment` (42 of 93 items) and produced only 15 outlook items. E4b
also favored performance and product facts. Across all three e4b inventories,
outlook had 12 items and risk had only five; MSFT contained no risk item at all.
Some imbalance reflects source content, but the thin risk representation also
produced reference-inventory misses.

## Item-level observations

Both models generally selected source-supported, investor-relevant facts and
supplied usable paragraph references. The strongest e4b behavior was on GOOG:
its first item surfaced Alphabet's $119.8 billion consolidated revenue, whereas
e2b led with the 24% growth rate and omitted the revenue value. That is a useful
example of e4b favoring the complete headline fact an investor would want
up-front.

E4b more consistently rewrote transcript facts as standalone propositions.
E2b more often preserved management wording or produced claims that depend on
surrounding context, such as GOOG's “sweet spot of performance and cost” and
“full parade of frontier.” Those items are source-linked but weaker as durable,
independently understandable propositions.

Both models sometimes combined a value and its growth rate. Examples include
e2b AAPL iPhone revenue of $54.3 billion plus 22% growth and e4b GOOG Cloud
revenue of $24.8 billion plus 82% growth. These are defensible as indivisible
value-and-comparison relationships, but an evaluator must verify two facts. If
the downstream answerer is intended to diagnose one fact at a time, the prompt
should clarify whether value-plus-growth pairs are preferred or should be split.

Notable e2b quality issues included duplicated or overlapping AAPL Mac-growth
items, weak category assignments for corporate investment or product claims
labeled as risks, and an AAPL gross-margin outlook item that described a
47%–48% range as a “sequential change.” The MSFT set frequently described
quarterly disclosures as fiscal-year figures and selected many product
announcements while omitting several headline quarterly financial facts. E2b's
larger inventories therefore did not translate directly into better material-
fact recovery.

The available e4b inventories were more concise and prioritized, but were not
error-free. AAPL devoted slots to child-safety features, a hardware leasing
program, and U.S. component sourcing while missing iPad, wearables, net income,
cash flow, the installed-base total, and tax-rate guidance from the reference
inventory. GOOG captured headline revenue, operating income, Services, Cloud,
Search growth, YouTube growth, CapEx guidance, and third-party capacity, but
missed operating margin, Search/YouTube revenue values, subscriptions revenue,
Other Bets revenue, and both free-cash-flow reference facts.

E4b MSFT was consistent with this pattern. It led with annual revenue and then
captured quarterly revenue, Intelligent Cloud revenue, Azure growth, first-
quarter revenue guidance, Microsoft 365 Commercial growth, and Copilot seats.
It omitted quarterly operating income and margin, quarterly CapEx, Azure growth
guidance, and every reference fact about demand exceeding capacity. Its zero
`risk_or_uncertainty` items make the last omission a set-breadth weakness rather
than merely a one-item selection difference.

## Reference-inventory recovery

Comparison used only frozen 4C.1 items whose source expected answer is `yes`.
Source-`no` and source-`idk` controls were excluded. Matches were semantic and
were not converted into an aggregate coverage score.

- E2b AAPL clearly recovered most headline revenue and segment facts, gross
  margin, September revenue guidance, and the supply-constraint theme. It
  missed diluted EPS, tax-rate guidance, net income, operating cash flow, and
  the quantified installed base.
- E2b MSFT recovered annual revenue/growth, Azure growth guidance, Microsoft
  365 growth, and paid Copilot seats. It missed or de-prioritized quarterly
  revenue, quarterly operating income and margin, Intelligent Cloud revenue,
  quarterly CapEx, the explicit demand-versus-capacity facts, and first-quarter
  total revenue guidance.
- E2b GOOG recovered Cloud growth/margin, CapEx guidance, third-party capacity,
  and the capacity-pressure theme, but omitted many reported dollar values,
  including consolidated revenue, operating income, Services, Search, YouTube,
  subscriptions, Other Bets, and free cash flow.
- E4b AAPL clearly recovered headline revenue, iPhone, Mac, Services, gross
  margin, EPS, September revenue guidance, foreign exchange, and advanced-node
  supply constraints. Its value-plus-growth items multiply matched paired
  reference facts rather than forming one-to-one mappings.
- E4b GOOG clearly recovered consolidated revenue, operating income, Cloud
  revenue/growth/income, Services revenue, CapEx guidance, and third-party
  capacity. Its Search and YouTube growth items were only partial matches to
  reference items framed as revenue values.
- E4b MSFT clearly recovered quarterly and annual revenue, Intelligent Cloud,
  Azure growth, first-quarter total revenue guidance, Microsoft 365 Commercial
  growth, and Copilot seats. It missed operating income/margin, CapEx, Azure
  growth guidance, and the supply-demand and capacity-sensitive facts.

The item-level disposition and per-reference mappings are recorded in
`4C2_REVIEW_RECORD.md`. Ambiguous and partial mappings remain visible rather
than being automatically adjudicated.

## Interpretation boundary and remaining acceptance gap

On these runs, e4b was the stronger generator: it complied with the
inventory-size contract, rewrote facts more independently, and better
prioritized headline financial values. E2b produced many valid facts, but its
count failures, transcript-like wording, compound facts, and weaker prioritizing
make it less suitable without tighter count enforcement or a selection pass.

These findings describe source-derived proposition generation only. They do
not evaluate question answering, candidate-summary coverage, or end-to-end QAG.
One deterministic run per model/ticker does not measure stability. The e2b
count failures remain part of the result rather than being repaired or silently
accepted as valid inventories. The six retained per-ticker runs, completed
manual review, and documented failures satisfy the 4.2 learning-run objective;
they do not establish that either model will behave stably on another epoch.
