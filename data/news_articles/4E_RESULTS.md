# Milestone 4E Frozen-News Transfer Results

Run date: 2026-11-15  
Model for all roles: `ollama/gemma4:e2b`  
Execution: one epoch, temperature 0, `max_connections=1`

## Retained logs

- Final AAPL smoke:
  `logs/milestone_04e/e2b-smoke-final/2026-11-15T23-39-44-00-00_multi-company-news-qag_GR62A2xmxYZQ7ocBqXS4mr.eval`
- Final three-ticker epoch:
  `logs/milestone_04e/e2b-epoch-final/2026-11-15T23-43-16-00-00_multi-company-news-qag_RsQn58JcJZy4KFLita4jF8.eval`

The earlier smoke and epoch logs preceded an atomic-sentence diagnostic fix and
are not the authoritative results. The fix stopped decimal points, dotted
identifiers, and abbreviations such as `No.` from being counted as extra
sentences. The final implementation passed 465 tests before these runs.

## Final smoke reconciliation

The AAPL smoke completed 33/33 calls in 149.46 seconds with no runtime failures
or inventory exclusions. Its summary was structurally eligible. It produced
seven claims, so the six-claim budget diagnostic failed without gating QAG, as
specified. Coverage was 7/7 and alignment was 7/7. Coverage contradiction,
alignment contradiction, and alignment unsupported were each 0/7.

## Final epoch results

| Ticker | Summary contract | Coverage | Alignment | Contamination | Operations |
| --- | --- | --- | --- | --- | --- |
| AAPL | Eligible; all deterministic checks passed; 6 claims, 139 words | 6/8 (0.75); generating-context yes 8/8; covered 6/8, contradicted 0/8, omitted 2/8 | 6/6 (1.0); generating-context yes 6/6; supported 6/6, contradicted 0/6, unsupported 0/6 | Coverage contradiction 0/8; alignment contradiction 0/6; unsupported 0/6 | 31/31 calls; 0 runtime failures; 118.98 s |
| GOOGL | Ineligible: `comparative_context` contained 3 claims (maximum 2); 8 claims, 106 words | 0/0, `value: null` | 0/0, `value: null` | All ratios 0/0, `value: null` | 1/1 summary call; 0 runtime failures; 2 paths skipped; 12.51 s |
| MSFT | Ineligible: `target_company_significance` and `uncertainties_and_watch_items` each exceeded 2 claims; 10 claims, 194 words | 0/0, `value: null` | 0/0, `value: null` | All ratios 0/0, `value: null` | 1/1 summary call; 0 runtime failures; 2 paths skipped; 13.24 s |

There were no malformed usable-item exclusions or answer-call failures in the
only executed epoch QAG paths. GOOGL and MSFT are unavailable because their
model-generated summaries failed the exact schema gate; they are not coverage
or alignment zeros.

These retained results predate the later contract revision that removed
per-category array cardinality from structural schema validity. Under the
revised evaluator, the recorded GOOGL and MSFT response shapes are structurally
valid; their word, total-claim, and per-category count overruns remain failed
diagnostics but no longer make the summaries ineligible. The historical log is
unchanged and still reflects the evaluator version that produced it.

## Interpretation boundary

These results show observed transfer behavior for three selected frozen Yahoo
Finance technology stories and this `gemma4:e2b` run only. They do not establish
general financial-news validity, do not recalibrate the controlled QAG method,
and should not be compared directly with transcript scores. Coverage,
alignment, contamination, deterministic summary telemetry, and operational
behavior remain separate; there is no combined quality score.

See the [QAG log extraction commands](../../docs/Milestone-04-Details.md#extracting-every-qag-numerator-and-denominator)
for each ratio's numerator, denominator, and value from either retained Inspect
log. Use `4E_REVIEW.md` for the complete per-ticker human-review checklist.
