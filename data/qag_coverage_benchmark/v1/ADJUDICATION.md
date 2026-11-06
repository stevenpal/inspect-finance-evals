# Milestone 4C.1 adjudication guide

This directory is the frozen, offline input to the fixed-question answering calibration. Version `2.0.1` incorporates gold-label corrections from post-run adjudication; version `2.0.0` replaced the earlier open-question, reference-answer, baseline-vector, mutation-override, and 4B-candidate design. Gold fields are annotation data and must never be included in evaluator prompts.

## Answer semantics

- `yes`: the supplied context supports the complete proposition. Paraphrases, rounded values, and equivalent units count only when they preserve the proposition's meaning.
- `no`: the supplied context establishes information incompatible with the proposition. Mere omission never justifies `no`.
- `idk`: the supplied context neither supports nor contradicts the proposition, including when it establishes only part of a compound proposition.

Annotators must decide each label from the bytes of the context being labeled. Do not use general knowledge or transfer information between contexts. In particular, a source-supported proposition can be `idk` for the summary when compression omits it. A deliberately wrong amount is `no` only when that context supplies the incompatible amount; otherwise it is `idk`.

## Paired-context annotation

For every item, first read the complete locked transcript and assign `source_expected_answer`, then independently read only the locked structured summary and assign `summary_expected_answer`. Record transcript paragraph numbers in `source_evidence`. Use `annotation_note` for boundary reasoning, especially different paired labels. Reviewers must check that the proposition is atomic, the company and period are explicit where needed, and pronouns or temporal phrases do not rely on hidden context.

## Controls and human-review boundary

Banks may include supported propositions, contradicted controls with one deliberate incompatibility, and unanswerable controls. Controls should remain financially plausible and must state their diagnostic purpose in `annotation_note`. Do not turn missing evidence into a negative label, derive a summary label mechanically from its source label, or add trivia whose `idk` status is debatable.

The validator can check fields, stable IDs, enum membership, evidence references, category/materiality representation, distributions, ticker-period links, and file digests. It cannot establish semantic correctness, atomicity, materiality, or whether evidence truly supports a label. Those decisions require two-context human review. Debatable items stay out of the frozen bank until resolved; if retained after resolution, document the interpretation in `annotation_note`.

## Distribution review

Review `source_answer_counts` and `summary_answer_counts` separately, alongside category and materiality counts. All three labels must be exercised by the final reviewed benchmark, but no equal-label quota is required. An all-`yes` bank is not acceptable because it cannot detect answer collapse. Distribution changes require renewed semantic review rather than a validator-only sign-off.

## Versioning and freeze procedure

Question IDs are stable and positional (`aapl-q01`, `msft-q01`, `goog-q01`). Never silently reuse an ID for a materially different proposition. Wording or gold-label changes require a benchmark version change, updated annotation notes, regenerated digests, and complete revalidation. Context byte changes require new source/summary digests and renewed review of every affected label. Keep prior published versions immutable.

The freeze is complete only after a reviewer verifies the six contexts, all banks, both labels for every item, the reported distributions, and any debatable-item notes, then runs the offline validator successfully.

## Frozen artifact inventory

| Ticker | Period | Bank | Transcript | Structured summary |
| --- | --- | --- | --- | --- |
| AAPL | FY2026 Q3 | `banks/aapl.json` | `aapl_fy2026_q3.txt` | `summaries/aapl_fy2026_q3.json` |
| MSFT | FY2026 Q4 | `banks/msft.json` | `msft_fy2026_q4.txt` | `summaries/msft_fy2026_q4.json` |
| GOOG | FY2026 Q2 | `banks/goog.json` | `goog_fy2026_q2.txt` | `summaries/goog_fy2026_q2.json` |

`manifest.json` records the ticker, period, path, and SHA-256 digest for every bank, transcript, and structured summary. The summaries are locked copies of the manually reviewed protocol-v2 source-supported summaries; no 4B mutation candidate is part of this benchmark.
