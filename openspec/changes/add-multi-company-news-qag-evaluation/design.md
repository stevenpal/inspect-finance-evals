# Design

## Context

See `proposal.md` for motivation and the delta specs for behavioral requirements. The project already has a one-time DefeatBeta acquisition pattern, digest-locked offline fixtures, a strict structured-summary evaluator, and reusable end-to-end QAG orchestration. However, the installed DefeatBeta news surface and returned article representation have not been inspected, and the transcript-specific category, evidence, and prompt contracts cannot simply be renamed without changing the task.

The implementation must therefore resolve data availability first, freeze comparable sources second, and only then lock prompts and run the evaluation. Local model calls remain sequential and potentially expensive, while acquisition is a separate one-time operation and never part of an Inspect run.

## Goals / Non-Goals

**Goals:**

- Make article-type and fixture selection an explicit, reviewable discovery result.
- Preserve complete source provenance while presenting stable evidence units to models.
- Force concise material selection through a small claim and word budget.
- Reuse QAG mechanics and formulas without inheriting transcript-specific prompts or categories.
- Make entity, claimant, factual status, and comparison fidelity first-class in generation and answering.
- Preserve partial results and distinguish contract, summarizer, generator, and answerer failures.

**Non-Goals:**

- Benchmark or recalibrate QAG on controlled news mutations.
- Acquire news during an eval, refresh fixtures automatically, or build a general news ingestion service.
- Compare multiple article genres in the final task.
- Ask the summarizer for trading advice, price targets, or outside research.
- Treat three selected articles as evidence of general financial-news evaluator validity.

## Decisions

### Use a discovery-first acquisition gate

Implementation begins with a small read-only probe of the installed DefeatBeta package and representative ticker calls. The retained inspection document records available methods, returned columns or fields, article genres, body completeness, identifiers, timestamps, publisher information, segmentation, sizes, and any practical usage constraints discoverable from the package and returned data.

Only after inspection will one article type be selected and one qualifying article per ticker be encoded as explicit acquisition selections. Selection favors the same genre and similar editorial structure across all three tickers, material target discussion, at least one useful comparator or sector claim, complete readable bodies, and comfortable local-model context sizes.

Alternative: write a generic downloader before inspecting the API. This risks encoding false assumptions about article bodies and identifiers and makes the fixture choice accidental rather than experimental.

### Freeze normalized text plus source-native metadata

Each fixture uses a readable text representation with a metadata header followed by numbered evidence units. A companion manifest retains source-native identity fields, a digest of the exact fixture bytes, acquisition provenance, selected type, and normalization method. Paragraph boundaries are preferred. If the API only supplies flat text, the discovery result must justify a deterministic sentence segmentation rule before fixtures are frozen.

Normalization-created evidence numbers are explicitly local audit identifiers, not DefeatBeta paragraph identifiers. Once frozen, unit numbering never changes silently. Tests validate required metadata, non-empty unique units, exact ticker set, and digests before model execution.

Alternative: cite verbatim evidence strings. This inflates responses, complicates exact validation, and makes small punctuation differences look like missing evidence.

Alternative: omit citations because articles lack native paragraph numbers. That would discard the audit and deterministic evidence checks already shown useful in Milestone 4.

### Represent each category as an array of atomic cited claims

The schema requires exactly four category keys. Each category contains zero or more objects with exactly `text` and `citations`; text is non-empty and citations contain unique positive integers. Arrays allow honest absence, claim-level evidence, and article-driven emphasis without blank-string conventions. The target of at most two claims per category is a diagnostic budget, not a schema cardinality limit.

`material_developments` and `target_company_significance` must each contain at least one claim for the summary to enter QAG. The remaining categories may be empty. Runtime success, JSON validity, structural schema validity, and those two required-category checks form the downstream eligibility gate. Word, total-claim, per-category claim-count, sentence-atomicity, citation-existence, duplication, and surface-fidelity checks remain non-gating telemetry, consistent with 4D's principle that independently useful content should not be discarded for budget, semantic, or lexical diagnostics.

Alternative: use one text block and citation list per category. That makes it unclear which evidence supports which sentence and forces downstream proposition generation to recover claim boundaries.

Alternative: require all categories to be non-empty. This rewards invention when an article legitimately lacks uncertainty or useful comparative detail.

### Enforce a shared materiality budget

The summarizer receives targets of at most 160 content words, six claims overall, two claims per category, and one atomic sentence per claim. There is no minimum beyond the two required categories. Content-word counting applies only to claim text and uses the project's established deterministic tokenizer. Exceeding a word, total-claim, or per-category target fails its diagnostic without invalidating an otherwise structurally usable summary; this allows the claim distribution to follow an article's actual focus, including comparator-heavy coverage.

The source question generator receives the same audience and budget rationale. It targets eight propositions, with six through ten diagnosed as count-compliant, and selects facts based on what a concise position-monitoring brief should contain rather than exhaustive article recall. This prevents the coverage metric from punishing deliberate omission of minor details.

The summary generator sees a deterministic rendering of category labels and claim text without citations. Because summary claims are already atomic, it targets one proposition per visible claim and reports count equality. Structurally usable items continue to answering when inventory-count diagnostics fail.

Alternative: retain the transcript generator's much larger inventory. That would redefine coverage as article recall and conflict with the summary's explicit information budget.

### Use separate news prompt families over shared QAG mechanics

Milestone 4E owns new prompts and response schemas for summary generation, source proposition generation, summary proposition generation, and answering. It reuses generic timed calls, parsing patterns, paired independent trials, coverage and alignment formulas, aggregation shapes, role resolution, and failure isolation where those helpers can be shared without changing 4C or 4D behavior.

The answer response remains exactly `{\"answer\": \"yes|no|idk\"}`. News instructions add that support requires matching subject, claimant, factual status, time, units, comparison basis, and qualifications. Fictional examples teach analyst-versus-company attribution, comparator-versus-target attribution, and sector-versus-company scope without leaking fixture facts.

Alternative: reuse transcript prompts verbatim. Their category definitions and source-selection priorities do not express the news task and would obscure whether transfer actually occurred.

### Keep the generated summary unchanged across both paths

Each sample makes one summary call. If eligible, the exact parsed claim text supplies the summary context for all paired answer trials and the deterministic visible rendering for summary-derived generation. Coverage and alignment then execute independently; a path failure does not cancel the other path, and an individual answer failure does not cancel remaining trials.

The hierarchical record adds article and summary levels above path, proposition, and trial records. It retains source identity, all role assignments, prompts, raw and parsed responses, diagnostics, evidence, timings, errors, inclusion decisions, and aggregate numerator and denominator calculations.

Alternative: generate separate summaries for coverage and alignment. That would evaluate different candidates and invalidate paired interpretation.

### Treat 4E as a transfer application, not a fresh benchmark

Reports preserve coverage, alignment, generating-context yes rates, outcome counts, deterministic diagnostics, and operational telemetry independently. Findings describe the selected article type and three fixtures only. No controlled mutation bank, news-domain accuracy estimate, transcript-to-news score comparison, or combined quality score is added.

## Risks / Trade-offs

- **DefeatBeta may not expose complete article bodies or stable comparable genres** -> Stop after the discovery record and revisit the source or task contract rather than manufacturing weak fixtures.
- **Article-type labels may be implicit** -> Document a reproducible classification based on returned metadata and content characteristics, then lock the chosen rule with the fixture manifest.
- **Sentence fallback can split abbreviations or financial values poorly** -> Prefer source paragraphs; if fallback is necessary, inspect all three rendered fixtures manually and retain the exact segmentation algorithm.
- **A 160-word budget may be too loose or tight for the selected genre** -> Measure all candidate lengths during discovery; change the budget before freezing prompts only if evidence warrants it, and update all planning contracts coherently.
- **Materiality-aware generation remains model judgment** -> Retain every proposition and generating-context control, use explicit selection criteria, and limit conclusions to observed transfer behavior.
- **Non-gating citation or budget failures can complicate interpretation** -> Surface them prominently beside QAG rather than treating QAG as overriding contract failures.
- **Shared helper extraction can regress completed milestones** -> Add parity tests for 4C.5 and 4D prompts, schemas, aggregation, and records before the first 4E run.

## Migration Plan

This is additive. First complete and review the read-only discovery record. Then add explicit selections and acquire the three frozen fixtures once, validate and manually inspect them, implement the summary contract and diagnostics, add the news QAG prompt family and orchestration, and run focused and regression tests. Finally perform one single-ticker smoke run before a complete three-ticker epoch.

Rollback removes the additive 4E task, news fixtures, and acquisition tooling while retaining any shared helper refactor needed by existing tests. Existing transcript fixtures and Milestones 4C.5 and 4D remain behaviorally unchanged.
