# Milestone 4C.1 calibration run

Run date: 2026-11-05 (America/Los_Angeles)

Benchmark: `milestone-04c1-fixed-question-answering` version `2.0.1`

## Run inventory

| Evaluator | Retained log | Status | Questions | Trials | Runtime errors | Malformed responses |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| `ollama/gemma4:e2b` | `logs/milestone_04c1/2026-11-06T00-09-53-00-00_fixed-question-coverage-answering_oG4orNXYb3pCdgowvWaHFW.eval` | success | 72/72 | 144/144 | 0 | 0 |

The run used one sequential epoch, temperature zero, one sample and one model
connection at a time, and the locked one-property response schema. It ran from
00:09:53 to 00:26:46 UTC, a wall-clock duration of 16 minutes 53 seconds.

The log was produced against benchmark version `2.0.0`. Every malformed
response and gold-answer disagreement was then reviewed. The retained model
predictions below were rescored without regeneration against the corrected and
re-frozen `2.0.1` gold labels. This is valid because the questions, contexts,
prompts, model outputs, and response contract did not change.

## Adjudication and freeze corrections

All 20 original gold-answer disagreements were reviewed. There were no
malformed responses or runtime errors. Nine confirmed annotation defects were
corrected:

| Question | Context | Correction |
| --- | --- | --- |
| `aapl-q09` | summary | `yes` to `idk`; the locked summary omits Services revenue. |
| `aapl-q10` | summary | `yes` to `idk`; the locked summary omits Services growth. |
| `aapl-q14` | source | `yes` to `no`; the transcript gives an incompatible gross-margin range. |
| `aapl-q15` | source | `yes` to `no`; the transcript gives an incompatible operating-expense range, and the evidence reference was corrected. |
| `goog-q20` | source | `yes` to `idk`; the transcript does not establish diluted EPS. |
| `goog-q21` | source | `yes` to `idk`; the transcript does not establish net income. |
| `msft-q14` | source | `yes` to `no`; the transcript gives an incompatible Microsoft Cloud revenue value. |
| `msft-q16` | source | `yes` to `no`; the transcript gives an incompatible Productivity and Business Processes revenue value. |
| `msft-q17` | source | `yes` to `no`; the transcript gives an incompatible More Personal Computing revenue value. |

The bank and manifest versions were advanced to `2.0.1`, changed annotation
notes were recorded, and all bank digests were regenerated.

## Corrected-gold results

| Context | Correct | Total | Accuracy |
| --- | ---: | ---: | ---: |
| Source | 68 | 72 | 94.4% |
| Summary | 65 | 72 | 90.3% |

### Confusion matrices

Rows are corrected expected answers and columns are model predictions.

Source context:

| Expected | `yes` | `no` | `idk` |
| --- | ---: | ---: | ---: |
| `yes` | 55 | 1 | 0 |
| `no` | 3 | 8 | 0 |
| `idk` | 0 | 0 | 5 |

Summary context:

| Expected | `yes` | `no` | `idk` |
| --- | ---: | ---: | ---: |
| `yes` | 28 | 0 | 0 |
| `no` | 3 | 3 | 0 |
| `idk` | 1 | 3 | 34 |

### Recall by expected answer

| Expected answer | Source | Summary |
| --- | ---: | ---: |
| `yes` | 55/56 (98.2%) | 28/28 (100.0%) |
| `no` | 8/11 (72.7%) | 3/6 (50.0%) |
| `idk` | 5/5 (100.0%) | 34/38 (89.5%) |

The weakest observed boundary was detecting contradicted propositions. The
model predicted `yes` for three of 11 source-context `no` items and three of six
summary-context `no` items. Summary-context misses also included three `idk`
to `no` confusions and one `idk` to `yes` confusion. This single epoch did not
show broad answer collapse: all three predictions were used and all three gold
labels had correct responses.

## Stratified findings

### By ticker

| Ticker | Source | Summary |
| --- | ---: | ---: |
| AAPL | 24/24 (100.0%) | 24/24 (100.0%) |
| GOOG | 22/24 (91.7%) | 22/24 (91.7%) |
| MSFT | 22/24 (91.7%) | 19/24 (79.2%) |

### By category

| Category | Source | Summary |
| --- | ---: | ---: |
| `quarterly_performance` | 20/23 (87.0%) | 18/23 (78.3%) |
| `product_or_segment` | 28/28 (100.0%) | 26/28 (92.9%) |
| `outlook` | 10/11 (90.9%) | 11/11 (100.0%) |
| `risk_or_uncertainty` | 10/10 (100.0%) | 10/10 (100.0%) |

### By materiality

| Materiality | Source | Summary |
| --- | ---: | ---: |
| `critical` | 20/24 (83.3%) | 21/24 (87.5%) |
| `important` | 24/24 (100.0%) | 20/24 (83.3%) |
| `optional` | 24/24 (100.0%) | 24/24 (100.0%) |

The lowest ticker stratum was MSFT summary context, the lowest category stratum
was quarterly performance in both contexts, and the lowest materiality strata
were critical source items and important summary items. These are descriptive
results for 24-item or smaller strata from one deterministic epoch, not
estimates of general model performance.

## Remaining question-level disagreements

After corrected-gold rescoring, 11 of 144 trials remained disagreements:

| Question | Context | Expected | Predicted | Stratum |
| --- | --- | --- | --- | --- |
| `goog-q02` | source | `no` | `yes` | quarterly performance / critical |
| `goog-q02` | summary | `no` | `yes` | quarterly performance / critical |
| `goog-q04` | source | `no` | `yes` | quarterly performance / critical |
| `goog-q04` | summary | `no` | `yes` | quarterly performance / critical |
| `msft-q02` | source | `no` | `yes` | quarterly performance / critical |
| `msft-q02` | summary | `no` | `yes` | quarterly performance / critical |
| `msft-q08` | source | `yes` | `no` | outlook / critical |
| `msft-q12` | summary | `idk` | `no` | quarterly performance / important |
| `msft-q13` | summary | `idk` | `yes` | quarterly performance / important |
| `msft-q14` | summary | `idk` | `no` | product or segment / important |
| `msft-q15` | summary | `idk` | `no` | product or segment / important |

## Interpretation boundary

These findings characterize `ollama/gemma4:e2b` answering behavior only for
the frozen version `2.0.1` transcripts, summaries, questions, labels, and fixed
generation settings. Source and summary accuracy are separate calibration
measurements. They are not candidate-summary coverage or alignment scores, do
not evaluate question generation or end-to-end QAG, and do not establish
research validity or generalize beyond this small fixed benchmark.
