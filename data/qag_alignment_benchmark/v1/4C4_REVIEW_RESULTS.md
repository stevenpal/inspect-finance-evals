# Milestone 4C.4 completed review record

Run date: 2026-11-12 (America/Los_Angeles)

Models: `ollama/gemma4:e2b`, `ollama/gemma4:e4b`

Retained full-run logs:

- e2b: `logs/milestone_04c4/e2b/2026-11-12T23-48-44-00-00_summary-question-generation_HdRdkLivZfaxbfjMAnMBaD.eval`
- e4b: `logs/milestone_04c4/e4b/2026-11-12T23-49-20-00-00_summary-question-generation_YcJGQDBxagyFm7GeNVeETC.eval`

The earlier e2b AAPL smoke log is excluded from the comparison.

## Structural inventory review

| Model | Ticker | Count | Count valid | JSON and exact shape | Category enum | Category counts (quarterly/product/outlook/risk) | All categories |
| --- | --- | ---: | --- | --- | --- | --- | --- |
| e2b | AAPL | 8 | pass | pass | pass | 2/2/2/2 | pass |
| e2b | MSFT | 8 | pass | pass | pass | 2/2/2/2 | pass |
| e2b | GOOG | 8 | pass | pass | pass | 2/3/2/1 | pass |
| e4b | AAPL | 8 | pass | pass | pass | 2/2/2/2 | pass |
| e4b | MSFT | 8 | pass | pass | pass | 2/3/2/1 | pass |
| e4b | GOOG | 8 | pass | pass | pass | 2/2/2/2 | pass |

All six inventories therefore followed the requested count range and category
breadth without schema-level cardinality enforcement.

## Item-level review

All 48 generated items were checked against their locked summary. Every item
was summary-supported, assigned to the correct category, and non-duplicative.
Every item was atomic or expressed one indivisible factual relationship.

The following fidelity or standalone-attribution qualifications were found;
all unlisted items passed support, atomicity, fidelity, category, and duplicate
review without qualification.

| Model | Ticker | Generated item | Review result |
| --- | --- | --- | --- |
| e2b | AAPL | Foreign exchange and worsening supply constraints are weighing on Apple's growth. | Supported, but weakens the summary's forward-looking September-quarter framing into a present-tense statement. |
| e2b | AAPL | Advanced-node availability is constraining iPhone, Mac, and iPad supply. | Supported and atomic, but omits explicit Apple attribution requested for standalone propositions. |
| e2b | MSFT | Cloud demand continues to exceed available supply. | Supported and atomic, but omits explicit Microsoft attribution. |
| e2b | MSFT | Azure growth can vary with capacity, timing, and contract mix. | Supported; Azure identifies the product but does not explicitly name Microsoft. |
| e4b | AAPL | iPhone revenue was up 22% year over year. | Supported and faithful, but omits explicit Apple attribution. |
| e4b | AAPL | Advanced-node availability is constraining iPhone, Mac, and iPad supply. | Supported and atomic, but omits explicit Apple attribution. |
| e4b | MSFT | Cloud demand continues to exceed available supply. | Supported and atomic, but omits explicit Microsoft attribution. |

No invented numeric value, contradiction, unsupported source-only fact, or
duplicate proposition was observed.

## Positive-inventory recovery

Only the eight `positive` 4C.3 items per ticker were compared. All contradiction,
source-omission, and unanswerable controls were excluded.

| Model | Ticker | Clear semantic matches | Missed positive references | Unmatched valid generated claims | Ambiguous mappings |
| --- | --- | ---: | --- | --- | ---: |
| e2b | AAPL | 8/8 | none | none | 0 |
| e2b | MSFT | 7/8 | `msft-a02`: quarterly revenue grew 18% year over year | quarterly operating income increased 18% | 0 |
| e2b | GOOG | 8/8 | none | Cloud operating income reached $8.8B | 0 |
| e4b | AAPL | 8/8 | none | none | 0 |
| e4b | MSFT | 6/8 | `msft-a02`: quarterly revenue grew 18%; `msft-a08`: Azure growth varies with capacity, timing, and contract mix | quarterly operating income increased 18%; Intelligent Cloud revenue grew 32% | 0 |
| e4b | GOOG | 7/8 | `goog-a04`: Google Cloud operating margin was 35.6% | Google Cloud operating income reached $8.8B | 0 |

For e2b GOOG, one generated causal risk proposition recovered both `goog-a07`
and `goog-a08`; this is an indivisible relationship rather than an unrelated
compound claim. E4b split those two risk facts into separate propositions.

## Set-level and cross-model observations

- Both models consistently chose eight items and covered every category.
- E2b used an unequal 2/3/2/1 distribution for GOOG; e4b used the same shape for
  MSFT. These were reasonable decompositions of denser product lines and do not
  indicate category noncompliance.
- Both models replaced the MSFT reference fact about revenue growth with the
  neighboring operating-income growth fact. The generated fact is valid, but
  this caused one shared inventory-recovery miss.
- E4b selected valid alternative details more often, resulting in three total
  reference misses versus one for e2b. This does not by itself establish lower
  generation quality because the eight-item reference inventory is
  representative rather than exhaustive.
- Explicit target-company attribution was imperfect in seven otherwise valid
  items, especially for distinctive products such as iPhone, Azure, and cloud.

## Interpretation boundary

This is a complete human review of 48 propositions from one deterministic epoch
per model. It characterizes summary-derived proposition selection over three
locked summaries only. It does not answer the generated propositions, calculate
an alignment score, validate end-to-end QAG, or measure repeated-run stability.

