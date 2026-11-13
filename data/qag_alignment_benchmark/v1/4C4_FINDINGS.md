# Milestone 4C.4 summary-question-generation findings

Both e2b and e4b completed all three summary-only samples without runtime or
serialization failures. Every inventory contained eight propositions, stayed
inside the prompted 4-through-12 range, used valid category enums, and covered
all four categories. This confirms that count and breadth are observable after
generation without relying on unsupported Ollama array-cardinality enforcement.

Human review found all 48 propositions supported, atomic, correctly categorized,
and non-duplicative. Seven otherwise valid items omitted explicit target-company
attribution, and one e2b AAPL item weakened a forward-looking statement into
present tense.

Against the representative positive 4C.3 inventories, e2b recovered 23 of 24
reference facts and e4b recovered 21 of 24. The misses reflected selection of
different summary-supported facts, not hallucinations: both models chose MSFT
operating-income growth instead of revenue growth, while e4b also selected a
GOOG operating-income fact instead of operating margin and omitted one MSFT
risk qualification. Because the positive inventory is not exhaustive, these
counts are manual diagnostics rather than model-quality scores.

See `4C4_REVIEW_RESULTS.md` for the six-inventory record and retained log paths.
The findings cover one deterministic epoch per model and do not measure
stability, answer generated propositions, or establish an alignment score.
