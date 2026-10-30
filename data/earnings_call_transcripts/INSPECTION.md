# Earnings-call transcript inspection

Inspected on 2026-10-30 after acquisition with
`scripts/acquire_earnings_call_transcripts.py`. The three selections cover the
quarter ending in June 2026, although their fiscal labels differ.

| Ticker | Selected period | Call date | Size | Consolidated quarterly revenue | Source paragraph | First Q&A paragraph |
| --- | --- | --- | ---: | --- | ---: | ---: |
| AAPL | FY2026 Q3 | 2026-07-30 | 50,589 characters; 8,492 words; 108 paragraphs | `$109.4 billion` | 3 (Tim Cook) | 33 |
| MSFT | FY2026 Q4 | 2026-07-29 | 59,810 characters; 9,746 words; 95 paragraphs | `$90 billion` | 23 (Amy Hood) | 43 |
| GOOG | FY2026 Q2 | 2026-07-22 | 54,938 characters; 8,979 words; 90 paragraphs | `$119.8 billion` | 25 (Anat Ashkenazi) | 34 |

The exact source wording is:

- AAPL paragraph 3: “Today, Apple is pleased to report $109.4 billion in
  revenue, up 16% from a year ago and a June quarter record.”
- MSFT paragraph 23: “This quarter, revenue was $90 billion, up 18% and 17% in
  constant currency.”
- GOOG paragraph 25: “Consolidated revenues were $119.8 billion, up 24%, or 23%
  in constant currency.”

Each fixture contains prepared remarks followed by analyst Q&A. Each also
contains plausible distractors: annual revenue, segment and product revenue,
growth percentages, prior-period comparisons, and forward guidance. The saved
representation preserves DefeatBeta's ordered paragraph numbers and speaker
labels as readable text. It does not add prepared-remarks or Q&A section
headings, and it retains spoken-transcript artifacts such as operator
instructions (“press star one”), conversational phrasing, and repeated figures.

The installed Ollama configurations report context lengths of 131,072 tokens
for `gemma4:e2b` and 262,144 tokens for `qwen3.5:4b`. All three complete
fixtures are well below those limits by both character and word count, leaving
room for the task prompt and generated answer. No truncation or retrieval step
is needed.

## Checkpoint result

The fixtures are comparable, contain explicit consolidated quarterly revenue,
include meaningful competing revenue figures, and fit the intended local-model
contexts. The milestone 3F contract can proceed unchanged; no OpenSpec artifact
revision is required.
