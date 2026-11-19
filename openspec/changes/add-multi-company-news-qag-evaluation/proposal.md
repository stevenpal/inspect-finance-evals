# Proposal

## Why

Milestone 4D established end-to-end QAG over model-generated earnings-call summaries, but the project has not shown that the same approach can be applied to a shorter, attribution-heavy financial-news task. Milestone 4E needs three comparable, frozen DefeatBeta news sources and a ticker-directed structured summary contract that tests materiality, concision, entity attribution, and article-grounded significance without re-benchmarking QAG.

## What Changes

- Add an initial read-only DefeatBeta discovery spike that inventories available financial-news article types, metadata, body representation, stable identifiers, paragraph recoverability, context size, and frozen-use constraints before fixing the task contract.
- Select one comparable article type and freeze one complete multi-company article for each target ticker: AAPL, GOOGL, and MSFT.
- Normalize each fixture with stable evidence paragraph identifiers and digest-locked source metadata; eval runs remain fully offline.
- Add a ticker-directed structured response containing `material_developments`, `target_company_significance`, `comparative_context`, and `uncertainties_and_watch_items` arrays of atomic evidence-linked claims.
- Target at most 160 content words, six total claims, and two claims per category while permitting empty arrays and article-driven category emphasis; diagnose budget overruns without making them structural or QAG-eligibility failures.
- Add deterministic diagnostics for the news contract without treating them as a semantic quality score.
- Apply end-to-end QAG using news-specific source-generation, summary-generation, and closed-answer prompts that prioritize material position-monitoring facts and preserve entity, provenance, status, time, units, comparison basis, and uncertainty.
- Preserve coverage, alignment, contamination, contract diagnostics, model-role identities, timing, and complete proposition-level audit records separately; do not benchmark QAG again or collapse results into one score.

## Capabilities

### New Capabilities

- `structured-news-summary-eval`: Frozen financial-news acquisition, ticker-directed structured summary generation, deterministic contract diagnostics, and offline fixture behavior.

### Modified Capabilities

- `qag-coverage-evaluation`: Extend end-to-end coverage and alignment evaluation to the news-specific category vocabulary, materiality budget, attribution rules, and three frozen article-summary samples.

## Impact

- Adds one-time DefeatBeta news discovery and acquisition tooling plus three frozen fixtures under `data/`.
- Adds a Milestone 4E Inspect task, news summary contract, diagnostics, QAG prompts, orchestration, reporting, tests, and documentation under the existing project layout.
- Reuses the established `yes`/`no`/`idk` answer semantics and paired coverage/alignment formulas while introducing news-specific prompts and schemas.
- Does not modify the frozen transcript fixtures, controlled QAG benchmarks, or Milestone 4D task behavior.
