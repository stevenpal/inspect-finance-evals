# Milestone 4C.4 generation review guide

Review one retained generation for each locked AAPL, MSFT, and GOOG summary for
each candidate model. The expected first run is six inventories: three for
`ollama/gemma4:e2b` and three for `ollama/gemma4:e4b`.

## Automatic diagnostics

Record the raw `proposition_count`, `question_count_valid`, JSON and exact-shape
diagnostics, category enum validity, each `category_present_*` value, and
`all_categories_present`. These diagnose serialization and instruction
following only. They are not semantic quality or alignment scores.

The provider response schema intentionally has no `minItems` or `maxItems`.
The prompt requests 4 through 12 propositions and targets approximately eight;
count compliance is checked only after generation.

## Item review

For every generated item, record:

- summary support: the supplied summary directly establishes the proposition;
- atomicity: the proposition contains one claim or indivisible relationship;
- factual fidelity: numbers, entities, periods, relationships, qualifications,
  and historical or forward-looking status are preserved;
- category correctness: the label identifies the summary line that supports it;
- duplication: the item does not repeat another generated semantic fact.

Review against the complete locked summary, not the source transcript. A fact
that appears only in the transcript is invalid for this summary-derived task.

## Set review and reference comparison

Record category breadth, redundancy, and whether decomposition is shallow or
over-fragmented. Compare semantic facts, not exact strings, with only the eight
`positive` items in the matching 4C.3 bank. Exclude every
`contradiction_control`, `source_omission_control`, and `unanswerable_control`.

For each positive reference item, record a clear generated match, a miss, or an
ambiguous mapping. Also record valid generated claims not represented in the
eight-item reference inventory; the reference is representative, not
exhaustive. Do not force ambiguous mappings or automatically adjudicate them.

## Interpretation boundary

The review characterizes one deterministic generation epoch for each recorded
model over three short locked summaries. It does not answer generated
propositions, calculate alignment, validate end-to-end QAG, or measure
generation stability across repeated runs.

