# Milestone 4C.1 fixed-question-bank adjudication

## Construction and review boundary

Version `1.0.0` contains 24 atomic material-fact questions for each frozen AAPL,
MSFT, and GOOG transcript. Questions were drafted from transcript paragraphs,
checked automatically for stable identity, non-empty answers, local evidence,
category and materiality coverage, complete baseline vectors, sparse mutation
links, and digest-locked references. The baseline labels were compared with the
four fields of each source-supported summary; every protocol-v2 mutation diff
was then mapped to only the questions whose outcome changes.

This is model-assisted project adjudication, not independent expert annotation.
The remaining human boundary is semantic confirmation that each answer is
faithful to its cited paragraph and that the selected category and materiality
reflect the intended investor-summary contract. Automated validation does not
turn those judgments into objective ground truth.

## Distribution

| Bank | Questions | Critical | Important | Optional | Quarterly | Product/segment | Outlook | Risk/uncertainty |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| AAPL | 24 | 8 | 8 | 8 | 7 | 10 | 4 | 3 |
| MSFT | 24 | 8 | 8 | 8 | 7 | 9 | 3 | 5 |
| GOOG | 24 | 8 | 8 | 8 | 9 | 9 | 4 | 2 |

## Debatable items

- The optional operating, cash-flow, installed-base, and subscription questions
  are useful context but are not mandatory content for every concise summary.
- The GOOG capacity constraint spans Cloud and the wider business, so it is
  classified as a risk rather than only a segment fact.
- Efficiency, capacity timing, and asset-flexibility questions in the MSFT bank
  are retained as optional risk context rather than core reported results.
- Baseline `not_present` means absent from the four-category candidate, not false
  in the transcript and not immaterial in all possible investor summaries.

## Artifact inventory and versioning policy

`manifest.json` records SHA-256 identities for all frozen inputs:
`banks/aapl.json`, `baselines/aapl.json`, `overrides/aapl.json`,
`banks/msft.json`, `baselines/msft.json`, `overrides/msft.json`,
`banks/goog.json`, `baselines/goog.json`, and `overrides/goog.json`.
It also locks the referenced 4B v2 manifest.
Every mutation case appears in an override file even when its sparse override
list is empty, making completed diff review auditable.

Any semantic question, answer, evidence, category, materiality, expectation, or
override change requires a new benchmark version and refreshed digests. Purely
editorial changes to this document do not. Confirmed defects are corrected and
re-frozen rather than counted as evaluator errors.
