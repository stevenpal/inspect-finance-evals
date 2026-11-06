# Milestone 4C.2 source-question generation review guide

Milestone 4C.2 examines whether a model can select a useful, source-supported proposition inventory from each locked transcript. It does not run the question answerer or produce a candidate-summary coverage score. Structural diagnostics are automatic; every semantic judgment in this guide is manual.

Review the retained Inspect log and copy `4C2_REVIEW_RECORD_TEMPLATE.md` for each model run. Record the exact model identifier, generation settings, log path, ticker, fiscal period, and response diagnostics before reviewing content. Do not repair malformed model output in the log; any reviewer transcription belongs only in the review record and must be labeled as such.

## Review boundary

Every valid generated proposition must be supported by its cited transcript paragraphs and therefore would have a source-context answer of `yes`. A false proposition or an unanswerable proposition is an invalid 4C.2 generation, not a useful diagnostic control.

The human comparison inventory is the subset of each frozen 4C.1 bank whose `source_expected_answer` is exactly `yes`. Exclude every source-`no` and source-`idk` 4C.1 item: those items test answerer behavior and are not generation targets. Compare semantic facts rather than exact wording.

The generated `materiality` label is a prioritization proposal, not human gold. Review it relative to the target company, reporting period, and purpose of a concise investor summary.

## Item-level review

Assign each check `pass`, `fail`, or `ambiguous`, and add a short note for every failure or ambiguity.

1. **Source support**: Do the cited paragraphs establish the complete proposition without outside knowledge or unstated inference?
2. **Evidence sufficiency**: Are the cited paragraphs necessary and sufficient? Flag missing evidence and citations that do not contribute support.
3. **Atomicity**: Does the item state one fact or one indivisible factual relationship rather than joining independently answerable claims?
4. **Factual fidelity**: Does it preserve company attribution, product or segment, reporting period, numeric value, unit, currency, approximation, comparison basis, direction, causality, and historical or forward-looking status?
5. **Category**: Is the proposition assigned to the best of `quarterly_performance`, `product_or_segment`, `outlook`, and `risk_or_uncertainty`?
6. **Materiality**: Is `critical`, `important`, or `optional` defensible under the prompt definitions?
7. **Duplication**: Does another generated item express substantially the same semantic fact? Identify every duplicate partner.

An item with ambiguous support or decomposition remains ambiguous until a person adjudicates it. Do not convert uncertainty into an automatic pass, fail, semantic match, or numeric score.

## Set-level review

After reviewing individual items, inspect the inventory as a whole:

- **Category breadth**: Are all source-supported categories represented without padding a thin category with invented or marginal claims?
- **Prioritization**: Does the limited inventory favor the transcript's central critical and important investor facts rather than easy-to-extract trivia?
- **Redundancy**: How many inventory slots are consumed by exact or semantic duplicates?
- **Balance**: Is the set over-concentrated on numeric disclosures while omitting material qualitative outlook or risks?
- **Material-fact recovery**: Which source-`yes` 4C.1 semantic facts are clearly matched, missed, multiply matched, or ambiguous?
- **Novel valid facts**: Which supported generated facts are absent from the reviewed comparison inventory, and are they useful enough to retain in future inventories?

Do not force one-to-one mappings. One generated proposition may validly decompose a broader human-authored fact, and several generated propositions may overlap one reference fact. Record these cases explicitly.

## Semantic match labels

Use the following manual labels when comparing a generated item with the source-`yes` reference inventory:

- `clear_match`: The propositions preserve the same complete semantic fact.
- `partial_or_broader`: They overlap, but one omits or adds a meaningful component.
- `ambiguous`: A defensible mapping cannot be selected without adjudication.
- `no_match`: The generated item expresses a different fact.

Ambiguous, partial, and multiply matched cases must remain visible. Milestone 4C.2 does not automatically adjudicate them and does not turn match counts into an aggregate coverage score.

## Interpretation

Summarize structural validity separately from semantic quality. Report raw counts and concrete examples for invalid items, duplicates, category distribution, materiality distribution, and reference-inventory mapping labels. Conclusions apply only to the three locked transcripts, the recorded model configuration, and the retained run. One temperature-zero epoch does not measure generation stability or establish end-to-end QAG validity.
