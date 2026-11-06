# Milestone 4C.3 Adjudication and Freeze Guide

## Frozen artifacts

Version `1.0.0` freezes `manifest.json`, `banks/aapl.json`, `banks/msft.json`,
`banks/goog.json`, `summaries/aapl_fy2026_q3.json`,
`summaries/msft_fy2026_q4.json`, and `summaries/goog_fy2026_q2.json`. The summary
files are byte-identical frozen copies of the locked summaries used during
adjudication, so the complete derived benchmark data is versioned together. The
manifest references the canonical AAPL FY2026 Q3, MSFT FY2026 Q4, and GOOG
FY2026 Q2 transcripts and all local summary copies by path, ticker, fiscal
period, and SHA-256 digest. The canonical transcripts remain shared primary
source fixtures. The milestone 4C.1 manifest is outside this freeze and must
remain unchanged.

## Byte-local adjudication

Reviewers assign source and summary labels independently using only the exact
bytes in that context. `yes` requires support, `no` requires enough incompatible
information to contradict the proposition, and `idk` means the context neither
supports nor contradicts it. Knowledge outside the frozen bytes is irrelevant.
Every item records a valid transcript paragraph and a non-empty annotation note.

## Atomic positive inventory

Each bank has eight material facts drawn from the locked summary and supported
by the transcript. A proposition isolates one number, comparison, relationship,
or forward-looking statement wherever practical, preserves company, period,
units, and outlook status, and has `yes/yes` gold. All four categories must occur,
but category counts need not be equal. Later generation review filters on
`proposition_kind == "positive"`; controls are never expected generation targets.

## Control construction and semantics

- `contradiction_control` changes one established fact and receives `no/no`.
- `source_omission_control` states a transcript-supported fact omitted by the
  summary and receives `yes/idk`.
- `unanswerable_control` is financially plausible but neither established nor
  contradicted by either context and receives `idk/idk`.

Each bank contains exactly eight positives, two contradiction controls, one
source-omission control, and one unanswerable control. This yields summary gold
of eight `yes`, two `no`, and two `idk`, and represents every source answer.

## Stable identity, review, and versioning

Item IDs are positional and stable (`aapl-a01` through `aapl-a12`, and likewise
for MSFT and GOOG). Review checks atomicity, evidence, both byte-local labels,
category, materiality, control semantics, and the annotation note. Any unresolved
or debatable item is excluded before freeze rather than assigned a provisional
label. Content or label changes require a new benchmark version, updated digests,
fresh manual review, and release notes; frozen files are never silently edited.
