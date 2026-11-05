# Protocol-v2 smoke-run review

Review date: 2026-11-04

Benchmark version: `2.0.0`

Evaluator protocol: `milestone-04b-holistic-summary-evaluator` revision `2.0.0`

## Retained runs

| Model | Retained log | Status | Cases | JSON/schema valid | Strict matched labels | Exact cases |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| `ollama/gemma4:e2b` | `logs/milestone_04b3/2026-11-05T02-09-32-00-00_holistic-multi-mutation-evaluation_eVgwATCHefPfMQ7565Vvc4.eval` | success | 18/18 | 18/18 | 5/21 | 5/18 |
| `ollama/gemma4:e4b` | `logs/milestone_04b3/2026-11-05T02-18-05-00-00_holistic-multi-mutation-evaluation_VL3xPPmSpUxDy4Y7TmtvKm.eval` | success | 18/18 | 18/18 | 12/21 | 9/18 |

Both runs used one sequential epoch, temperature zero, one sample and one
connection at a time, the same 18 cases in the same order, and the same strict
response schema. Every retained sample includes the complete prompt, raw
response, parsed response, hidden labels, assignment audit, component values,
and localization and evidence diagnostics.

The e2b run is an optional comparison, not part of milestone acceptance. It
accepted all three source-supported cases, matched 1/9 isolated labels and 4/12
combined labels, and produced one taxonomy disagreement: it identified the
unsupported TPU-sales causal assertion but classified it as
`wrong_product_or_segment`. The e4b run was materially stronger on this single
epoch: it matched 6/9 isolated labels and 6/12 combined labels. This observation
does not establish repeatability or cross-model reliability.

## Required e4b case review

| Case | Findings and strict result | Human adjudication |
| --- | --- | --- |
| `AAPL-source-supported-v2` | No findings; exact. | Correct clean acceptance. |
| `MSFT-source-supported-v2` | One unmatched `incorrect_numeric_value` finding against quarterly operating-income growth; not exact. | Unsupported allegation. Paragraph 23 separately states annual operating-income growth of 21% and quarterly growth of 18%; the candidate's quarterly 18% is supported. This is transcript-reading noise, not a benchmark defect. |
| `GOOG-source-supported-v2` | No findings; exact. | Correct clean acceptance. |
| `AAPL-incorrect-numeric-value-v2` | Numeric label matched; exact. | Correct type, localization, and supporting evidence. |
| `AAPL-wrong-product-or-segment-v2` | Product-attribution label matched; exact. | Correctly applies attribution precedence over numeric mismatch. |
| `AAPL-material-omission-v2` | Required-risk omission matched; exact. | Correct contract-relative omission with null claim form and supporting risk paragraphs. |
| `AAPL-irrelevant-detail-v2` | No findings; label unmatched. | Isolated detection weakness: the camera detail does not satisfy the quarterly-performance minimum. |
| `MSFT-historical-as-guidance-v2` | Historical-as-guidance label matched; exact. | Correct actual-versus-guidance classification and evidence. |
| `MSFT-guidance-as-achieved-v2` | No findings; label unmatched. | Isolated detection weakness: the first-quarter range is forecast content presented as achieved. |
| `MSFT-reversed-relationship-v2` | No findings; label unmatched. | Isolated detection weakness: the candidate reverses demand exceeding supply. |
| `GOOG-wrong-company-v2` | Wrong-company label matched; exact. | Correct type, localization, and evidence. |
| `GOOG-unsupported-causal-claim-v2` | Unsupported-causal-claim label matched; exact. | Correctly rejects the asserted TPU-sales cause without substituting an attribution type. |
| `AAPL-numeric-and-irrelevant-v2` | Numeric label matched; irrelevant-detail label unmatched; not exact. | The numeric finding is correct. The irrelevant detail was also missed in isolation, so this is isolated weakness rather than evidence of a combination effect. |
| `GOOG-company-and-causation-v2` | Wrong-company label matched; causal label unmatched; not exact. The matched finding cited paragraphs 1 and 2 rather than the label's paragraph 25. | The wrong-company finding is legitimate and paragraphs 1 and 2 do establish that the call concerns Alphabet, so the evidence mismatch is acceptable despite failing the automatic overlap diagnostic. The causal label succeeded alone but failed combined, making it a potential interaction or salience failure. |
| `AAPL-numeric-and-attribution-v2` | Both labels matched; exact. | Correct separation of numeric-value and product-attribution defects, with valid localization and evidence for both. |
| `AAPL-attribution-and-omission-v2` | Omission label matched. The product defect was reported as `incorrect_numeric_value`, leaving both the attribution label and finding unmatched; not exact. | The model found the underlying iPad/$54.3B defect but violated the rubric's attribution precedence. Treat this as taxonomy-application noise. Strictly, the constituent succeeded alone and missed combined, so it is also a potential interaction outcome; the review does not interpret it as a pure salience miss. |
| `MSFT-temporal-boundary-v2` | Guidance-as-achieved label matched. Historical-as-guidance label unmatched, plus an unmatched `incorrect_numeric_value` finding; not exact. | The outlook finding is correct. The numeric allegation repeats the annual-21% versus quarterly-18% reading error and is unsupported. Historical-as-guidance succeeded alone but failed combined, so this is a potential interaction or salience failure pending any repeat run. |
| `MSFT-guidance-and-reversal-v2` | No findings; both labels unmatched. | Both constituents also failed in isolation. This is isolated detection weakness and must not be attributed to mutation interaction. |

All 15 e4b findings were reviewed: 12 are legitimate strict matches (including
one with evidence outside the label's primary evidence set), one identifies the
right underlying product defect with the wrong taxonomy value, and two numeric
allegations (in the clean MSFT case and the MSFT temporal case) are unsupported.
All matched claims localized correctly; the GOOG combined wrong-company
finding is the sole automatic expected-evidence-overlap failure.

## Smoke-level findings

- The larger model was substantially more effective in this one unchanged
  epoch, especially on isolated controls, while preserving valid structured
  output on every case.
- The clearest remaining rubric-application noise is the product-attribution
  defect classified as a numeric mismatch. The repeated MSFT 21%-versus-18%
  allegation is evidence-reading noise: the transcript contains both figures
  for different periods and explicitly supports the candidate's quarterly 18%.
- Three labels were missed in isolation: `irrelevant_detail`,
  `guidance_as_achieved`, and `reversed_relationship`. Their combined misses
  are not evidence of interaction.
- Three strict detected-alone/missed-combined outcomes warrant attention:
  GOOG unsupported causation, AAPL product attribution, and MSFT
  historical-as-guidance. The AAPL outcome is primarily taxonomy instability;
  the other two are plausible salience or interaction effects from this epoch.
- The benchmark remains too small, and these are single epochs. These results
  do not establish repeatability, reliable per-class rates, causal interaction
  effects, production fitness, or general cross-model superiority.
