# Milestone 5B Fixture Audit

Fixture `milestone-05b-v1` was normalized and manually reviewed on 2026-11-20.
Eval execution reads only `milestone_05b.json`; it has no acquisition or network path.

- AAPL, MSFT, and GOOG each have `TTM` and `2026-06-30` records for total
  revenue, operating income, net income, and diluted EPS.
- Statement values and their displayed punctuation were checked against the three
  local files named by `sources`; monetary metrics use thousands of USD and EPS
  uses USD/share.
- Each company has a locked profile and a 2024-06-28 displayed close, with the
  manual-review identities recorded in `sources`.
- GOOG diluted EPS for 2026-06-30 is intentionally `null`. This is the sole
  canonical unavailable record and must produce unavailable evidence, not a value.

The 15 case targets in the 5B eval are a reviewed subset of these records. Tests
cross-check every target against the fixture and verify the intentional absence.
