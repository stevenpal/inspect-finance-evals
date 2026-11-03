# Design

## Context

Milestone 3F already selects the three frozen transcript files, records auditable fixture metadata, and loads each complete transcript into an independently runnable Inspect task. The fixtures retain ordered `[n] Speaker` paragraph markers, so 4A can add summary-specific behavior without changing acquisition or inventing a second source representation. Existing structured evals also establish the pattern of returning an Inspect `Score` with a dictionary of independent deterministic diagnostics.

The transcript text is untrusted task input: its contents must remain below the prompt instructions, and paragraph-like text in a model response must never be treated as source evidence. See the proposal for motivation and `specs/transcript-summary-eval/spec.md` for the behavior contract.

## Goals / Non-Goals

**Goals:**

- Make output parsing and every deterministic diagnostic reproducible in focused unit tests.
- Keep source paragraph lookup, response parsing, and diagnostic calculation separable enough to test malformed outputs without invoking a model.
- Preserve detailed failure data while exposing stable numeric component metrics for comparison in Inspect.

**Non-Goals:**

- Assign an aggregate summary-quality score or pass/fail policy.
- Infer whether cited prose entails a claim or whether the selected facts are material, complete, concise, or relevant.
- Refresh, segment, truncate, retrieve from, or annotate the transcript fixtures.
- Share summary reference answers or evaluator machinery with later 4B–4F work before those stages are designed.

## Decisions

### Use a strict four-line Markdown contract

The prompt will require exactly these line prefixes and order:

```text
- Quarterly performance: ... [P<n>]
- Product or segment: ... [P<n>]
- Outlook: ... [P<n>]
- Risk or uncertainty: ... [P<n>]
```

Each line may end with multiple adjacent citations, such as `[P26][P27]`. The parser accepts insignificant outer whitespace but rejects headings, blank content, continuation lines, extra prose, extra bullets, alternate labels, and citations embedded before the end of a bullet. A strict line grammar makes parseability and structure observable and avoids heuristics that silently reinterpret malformed output.

Alternative considered: JSON would make parsing simpler, but labeled prose bullets are easier for a person to review and match the milestone's intended summary format. Free-form Markdown was rejected because category and citation boundaries would become ambiguous.

### Count words independently of Markdown and citations

The documented counter will remove the four fixed labels, bullet markers, and trailing citation groups, then count Unicode word tokens in the four bullet bodies. Hyphenated or apostrophized terms count as one word; formatted numbers count as one word. This makes the 180-word budget about summary content rather than contract syntax. The raw count is retained in score metadata/details.

Alternative considered: whitespace splitting is shorter but produces surprising results around punctuation and formatting.

### Build paragraph evidence from the frozen source only

Before scoring, the task will parse the fixture's leading `[n] Speaker` markers into a paragraph-number map and record the available number set in sample metadata. Response citations resolve only against this map. Duplicate or malformed source paragraph markers are fixture-integrity errors detected by tests rather than model failures.

Alternative considered: hard-code paragraph ranges per fixture. Parsing the saved representation avoids duplicated labels while remaining entirely deterministic and offline.

### Treat citations and copied financial tokens as lexical checks

Citation checks answer only whether each bullet ends in valid references. For financial-token fidelity, deterministic recognizers identify currency amounts, percentages, and explicit month/day or ISO-style calendar dates in each bullet body. Each recognized token must occur verbatim, with case-sensitive text and normalized whitespace only, in the union of that bullet's cited source paragraphs. The diagnostic records every recognized token and any unmatched token per category.

The recognizers and their supported forms will be explicit constants covered by positive and negative tests. Other numbers—such as product generations, subscriber counts without currency, or basis points—remain visible in the raw output but are outside this initial locked check rather than being partially normalized.

Alternative considered: normalize numeric equivalence (`$90B` versus `$90 billion`) or validate against the whole transcript. Exact cited-surface matching better supports auditability and catches wrong citations without implying semantic equivalence.

### Make identity checking an explicit lexical contract

Per-sample aliases define the target and the two non-target companies. A case-insensitive, token-boundary match requires one target alias in the quarterly-performance body and prohibits non-target aliases across the response. This deliberately narrow rule catches cross-sample mix-ups; it does not attempt entity linking or reject names of companies outside the three-fixture dataset.

Alternative considered: classify which company is the semantic subject. That would no longer be deterministic and belongs outside 4A.

### Return component metrics plus diagnostic details

The pure scoring function will return a structured result containing stable numeric component values and details such as parsed categories, word count, citations, invalid references, recognized financial tokens, unmatched tokens, and duplicate category pairs. The Inspect scorer maps the component values to named mean metrics and stores the complete model response as the answer. No overall quality average will be emitted.

Where parsing prevents a check, its numeric metric will be `0` and details will mark it `not_evaluable`; this avoids accidentally rewarding malformed output while distinguishing that condition during review. Checks that do not depend on parsing, such as the total response word limit where possible, remain independently evaluated.

Alternative considered: one contract-compliance score. Separate metrics are required to distinguish prompt-following failures from evidence-link failures and to support later analysis.

### Add a new isolated milestone module and focused tests

The implementation will follow the existing layout with a milestone 4A eval module and a matching test module. Dataset metadata will carry the ticker, company aliases, fiscal period, report date, source file, available paragraph numbers, and a serializable summary-contract description. README commands will use fixed explicit temperature/output limits and retain sample logs for both baseline models.

## Risks / Trade-offs

- [A model may produce a useful summary that misses the rigid syntax] → Preserve the raw response and independent failures; contract following is intentionally what 4A measures.
- [Lexical occurrence does not prove a cited paragraph supports the surrounding claim] → Name the metric `cited_financial_token_fidelity`, document its boundary, and defer entailment to later milestones.
- [The financial-token recognizers may miss an unexpected surface form] → Lock supported forms in tests and treat expansion as an explicit contract change rather than silently broadening behavior.
- [A non-target company may be legitimately mentioned] → The prompt prohibits such comparisons for 4A so the identity check remains deterministic; later open-ended tasks may relax it.
- [Four categories can overlap, especially outlook and risk] → Keep category presence structural only; do not claim that deterministic scoring validates category semantics.

## Migration Plan

Add the new task, tests, and documentation without altering existing tasks or fixtures. Verify the new module independently, then run repository tests to detect regressions. Rollback consists of removing the new module, its tests, and its README section; no stored data or existing capability needs migration.
