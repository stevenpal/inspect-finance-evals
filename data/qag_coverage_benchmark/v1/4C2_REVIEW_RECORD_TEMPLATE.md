# Milestone 4C.2 review record

## Run identity

- Review date:
- Reviewer:
- Model:
- Model/provider configuration:
- Retained Inspect log:
- Benchmark version:
- Sample ID:
- Ticker and fiscal period:
- Temperature and model/provider output-token limit (no task-level override):
- Runtime error, if any:

## Structural diagnostics

| Diagnostic | Pass/fail | Notes |
| --- | --- | --- |
| JSON validity |  |  |
| Exact top-level shape |  |  |
| Exact item shape |  |  |
| Question count (16–24) |  |  |
| Category enums |  |  |
| Materiality enums |  |  |
| Evidence references |  |  |

Do not repair the retained response. If review requires a transcription, record it below and label every change from the raw output.

## Item-level review

Use `pass`, `fail`, or `ambiguous` for each semantic check.

| Generated item | Proposition | Evidence | Support | Evidence sufficiency | Atomicity | Fidelity | Category | Materiality | Duplicate partners | Notes |
| ---: | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 |  |  |  |  |  |  |  |  |  |  |

## Set-level review

### Distribution

| Dimension | Value | Count |
| --- | --- | ---: |
| Category | `quarterly_performance` |  |
| Category | `product_or_segment` |  |
| Category | `outlook` |  |
| Category | `risk_or_uncertainty` |  |
| Materiality | `critical` |  |
| Materiality | `important` |  |
| Materiality | `optional` |  |

- Category breadth:
- Prioritization of critical and important facts:
- Redundancy:
- Numeric-versus-qualitative balance:
- Novel valid facts absent from the reference inventory:

## Source-supported 4C.1 inventory comparison

Include only reference items whose `source_expected_answer` is `yes`. Exclude all source-`no` and source-`idk` diagnostic controls. Compare semantic facts, not exact strings.

| Reference item | Reference proposition | Generated item(s) | Match label | Notes |
| --- | --- | --- | --- | --- |
|  |  |  | `clear_match` / `partial_or_broader` / `ambiguous` / `no_match` |  |

Record one-to-many, many-to-one, and multiply matched relationships rather than forcing one-to-one mappings. Ambiguous cases remain unresolved pending manual adjudication; do not assign an automatic match or score.

## Findings and interpretation boundary

- Structural failures:
- Unsupported or unanswerable generated propositions:
- Atomicity or fidelity failures:
- Important inventory misses:
- Duplicate or overrepresented themes:
- Overall item- and set-level observations:
- Limitations, including that one deterministic epoch does not measure stability:

Do not report an aggregate coverage score or claim question-answering, summary alignment, end-to-end QAG, or general research validity from this record.
