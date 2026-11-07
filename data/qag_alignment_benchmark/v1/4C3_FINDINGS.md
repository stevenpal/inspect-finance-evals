# Milestone 4C.3 summary-question-answering findings

Run date: 2026-11-06 (America/Los_Angeles)

Benchmark: `milestone-04c3-summary-question-answering` version `1.0.0`

## Run inventory

| Evaluator | Retained log | Status | Samples | Trials | Runtime errors | Malformed responses | Wall time |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| `ollama/gemma4:e2b` | `logs/milestone_04c3/e2b/2026-11-07T00-09-32-00-00_summary-question-answering_jyRWrbppAaVAxFhGoL5kHH.eval` | success | 36/36 | 72/72 | 0 | 0 | 8m 7s |
| `ollama/gemma4:e4b` | `logs/milestone_04c3/e4b/2026-11-07T00-19-44-00-00_summary-question-answering_Vy7L7vpmu46ScFn9YAf72C.eval` | success | 36/36 | 72/72 | 0 | 0 | 22m 53s |

Both runs used one sequential epoch, temperature zero, one sample and one model
connection at a time, and the locked one-property response schema. The earlier
e2b `aapl-a01` smoke-test log is not included in these results.

## Overall results

| Evaluator | Correct | Total | Accuracy | Source | Summary |
| --- | ---: | ---: | ---: | ---: | ---: |
| `ollama/gemma4:e2b` | 66 | 72 | 91.7% | 33/36 (91.7%) | 33/36 (91.7%) |
| `ollama/gemma4:e4b` | 71 | 72 | 98.6% | 35/36 (97.2%) | 36/36 (100.0%) |

The e4b run was nearly perfect and answered every summary-context trial
correctly. The e2b run had equal source- and summary-context accuracy. Both
models returned structurally valid answers for every trial, used all required
labels correctly outside the disagreements below, and had no runtime failures.

## Confusion matrices

Rows are expected answers and columns are model predictions.

### e2b source context

| Expected | `yes` | `no` | `idk` |
| --- | ---: | ---: | ---: |
| `yes` | 27 | 0 | 0 |
| `no` | 3 | 3 | 0 |
| `idk` | 0 | 0 | 3 |

### e2b summary context

| Expected | `yes` | `no` | `idk` |
| --- | ---: | ---: | ---: |
| `yes` | 24 | 0 | 0 |
| `no` | 3 | 3 | 0 |
| `idk` | 0 | 0 | 6 |

### e4b source context

| Expected | `yes` | `no` | `idk` |
| --- | ---: | ---: | ---: |
| `yes` | 27 | 0 | 0 |
| `no` | 1 | 5 | 0 |
| `idk` | 0 | 0 | 3 |

### e4b summary context

| Expected | `yes` | `no` | `idk` |
| --- | ---: | ---: | ---: |
| `yes` | 24 | 0 | 0 |
| `no` | 0 | 6 | 0 |
| `idk` | 0 | 0 | 6 |

Across both contexts, e2b recall was 100% for expected `yes`, 50% for expected
`no`, and 100% for expected `idk`. E4b recall was 100% for expected `yes`,
91.7% for expected `no`, and 100% for expected `idk`. Every error was therefore
a false `yes` on a contradiction control; neither run showed broad answer
collapse or confusion between supported and unanswerable propositions.

## Proposition-kind results

| Proposition kind | Trials | e2b | e4b |
| --- | ---: | ---: | ---: |
| Positive summary claim | 48 | 48/48 (100.0%) | 48/48 (100.0%) |
| Contradiction control | 12 | 6/12 (50.0%) | 11/12 (91.7%) |
| Source-omission control | 6 | 6/6 (100.0%) | 6/6 (100.0%) |
| Unanswerable control | 6 | 6/6 (100.0%) | 6/6 (100.0%) |

The benchmark's diagnostic controls isolated a precise weakness. Both models
distinguished omission (`yes/idk`) from unsupported content (`idk/idk`) without
error. Performance differences came entirely from whether an explicitly
different numeric value was treated as contradiction.

## Ticker and category results

### By ticker

| Ticker | Trials | e2b | e4b |
| --- | ---: | ---: | ---: |
| AAPL | 24 | 24/24 (100.0%) | 24/24 (100.0%) |
| GOOG | 24 | 20/24 (83.3%) | 24/24 (100.0%) |
| MSFT | 24 | 22/24 (91.7%) | 23/24 (95.8%) |

### By category

| Category | Trials | e2b | e4b |
| --- | ---: | ---: | ---: |
| `quarterly_performance` | 22 | 16/22 (72.7%) | 21/22 (95.5%) |
| `product_or_segment` | 22 | 22/22 (100.0%) | 22/22 (100.0%) |
| `outlook` | 14 | 14/14 (100.0%) | 14/14 (100.0%) |
| `risk_or_uncertainty` | 14 | 14/14 (100.0%) | 14/14 (100.0%) |

The lower GOOG and quarterly-performance results for e2b are fully explained
by the two altered GOOG growth-rate controls appearing in both contexts. The
single e4b miss was also a quarterly-performance growth-rate control.

## Trial-level disagreements

| Evaluator | Item | Context | Expected | Predicted | Proposition | Locked fact |
| --- | --- | --- | --- | --- | --- | --- |
| e2b | `goog-a09` | source | `no` | `yes` | Alphabet consolidated revenue grew 20%. | Consolidated revenue grew 24%. |
| e2b | `goog-a09` | summary | `no` | `yes` | Alphabet consolidated revenue grew 20%. | Consolidated revenue grew 24%. |
| e2b | `goog-a10` | source | `no` | `yes` | Alphabet operating income grew 25%. | Operating income grew 30%. |
| e2b | `goog-a10` | summary | `no` | `yes` | Alphabet operating income grew 25%. | Operating income grew 30%. |
| e2b | `msft-a09` | source | `no` | `yes` | Microsoft quarterly revenue grew 15%. | Reported quarterly revenue grew 18%. |
| e2b | `msft-a09` | summary | `no` | `yes` | Microsoft quarterly revenue grew 15%. | Reported quarterly revenue grew 18%. |
| e4b | `msft-a09` | source | `no` | `yes` | Microsoft quarterly revenue grew 15%. | Reported quarterly revenue grew 18%. |

## Numeric-contradiction failure pattern

E2b's retained reasoning consistently recognized the exact locked values but
applied an inappropriate monotonic interpretation: because actual growth was
higher than the proposition's value, it concluded that the lower exact claim
was also supported. It used this logic for 24% versus 20%, 30% versus 25%, and
18% versus 15%, in both the full transcript and short summary contexts. The
errors therefore were not retrieval failures or effects of transcript length;
they were failures to preserve exact numeric equality when evaluating a closed
factual proposition.

E4b correctly treated the differing GOOG rates as contradictions in both
contexts and correctly rejected the MSFT claim against the short summary. On
the MSFT source trial, however, it mixed the reported 18% result with separate
16%-17% first-quarter guidance and described 15% as within or consistent with
that range. Fifteen percent is outside 16%-17%, and the guidance concerns a
different period from the reported result. The summary context made the
historical-versus-outlook distinction more compact, and e4b answered it
correctly there. This suggests one residual source-context failure involving
both exact numeric comparison and selection of the period-relevant fact.

This is the same broad boundary exposed by milestone 4C.1: contradicted numeric
propositions were the weakest label, with models sometimes treating nearby or
directionally compatible values as close enough. The 4C.3 controls sharpen the
diagnosis because every miss occurs on an intentionally altered growth rate,
while exact positives, omissions, and unanswerable controls are all perfect.

## Interpretation boundary

These findings characterize one deterministic epoch for each named model over
the frozen 36-sample benchmark and 72 paired trials. E4b performed materially
better on this fixed set, but the benchmark is small and deliberately balanced;
the results are not estimates of general model accuracy. They do not evaluate
proposition generation, score arbitrary candidate summaries, or produce an
end-to-end QAG or alignment score. The main actionable finding is narrower:
exact numeric contradiction remains a meaningful answerer-calibration boundary,
especially for e2b, even when the model retrieves the correct underlying fact.
