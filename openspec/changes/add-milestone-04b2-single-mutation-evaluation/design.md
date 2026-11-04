# Design

## Context

Milestone 4B.1 already owns the canonical evaluator instructions, taxonomy, prompt construction, response schema, pure response validation, source-supported fixtures, and clean-case scorer diagnostics. Its dataset contains three source-supported summaries and intentionally has no mutation labels or recall measurements. See `proposal.md` for why the benchmark is being extended.

The new benchmark must remain small enough for local execution: Gemma processes the three clean cases quickly, while one Qwen sample can take more than ten minutes. The first 4B.2 run therefore prioritizes complete taxonomy coverage and diagnostic quality over repeated or cross-model execution.

## Goals / Non-Goals

**Goals:**

- Reuse one evaluator-facing protocol for clean and mutated candidates.
- Represent nine manually reviewable mutations without weakening the frozen source-supported fixtures.
- Produce precision/recall measurements that extend to multi-mutation cases.
- Make every automatic match, string comparison, and evidence comparison explainable from retained values.
- Keep semantic adjudication distinct from deterministic scaffolding.

**Non-Goals:**

- Generating mutations with a model or at evaluation time.
- Establishing reliability from one example per class or one epoch.
- Running Qwen or three epochs as an implementation acceptance requirement.
- Changing the evaluator response fields, taxonomy, prompt rubric, or provider schema.
- Implementing multi-mutation cases or choosing final matching heuristics for every future collision.
- Collapsing all evaluator behavior into one aggregate summary-quality score.

## Decisions

### Extend the existing versioned benchmark with explicit case kinds

Keep the source-supported summaries unchanged and add nine JSON candidate fixtures under a dedicated single-mutation area. Extend the manifest so each entry has an explicit `source_supported` or `single_mutation` kind. A mutation entry references its source-supported case and fixture and carries a hidden label with the expected category, error type, source-supported atomic claim, mutated atomic claim (null for an omission), and primary adjudicated evidence paragraphs.

The initial set contains exactly one example for every existing taxonomy value. Cases should be distributed across the three transcripts where natural examples permit, but equal per-company allocation is not a correctness requirement; natural, minimally different mutations take priority.

Alternatives considered:

- Put labels inside candidate JSON: rejected because it risks exposing answers to the evaluator and changes the candidate contract.
- Use one manifest per stage: rejected because one manifest makes source-supported/mutated pairing and version identity easier to audit.
- Generate mutations dynamically: rejected because content would not be frozen, reproducible, or manually adjudicated.

### Share evaluator construction and distinguish only case metadata

Build a 4B.2 dataset of twelve samples through the existing canonical prompt builder and response schema. Both case kinds pass through the same solver and scorer entry point. The prompt changes naturally with the candidate content, but its invariant instructions, examples, taxonomy, transcript format, and schema remain the 4B.1 protocol.

Mutation labels stay in sample metadata for scoring and are never interpolated into prompt text. Tests inspect every prompt and serialized evaluator-visible input for forbidden label content. If future work changes any evaluator-facing invariant, assign a new protocol or benchmark revision and rerun both clean and mutated cases with it.

Alternatives considered:

- Reuse old 4B.1 logs as the clean side: rejected because a single execution path gives stronger assurance that protocol and scorer behavior are comparable.
- Create separate clean and mutation tasks: rejected because their configurations could drift.

### Use one-to-one category-and-type matching for the initial detection metric

Represent hidden known errors and predicted findings as two sets. Match them one-to-one when category and error type agree. A finding can satisfy only one known error, so duplicated predictions remain unmatched. In a wrong-category example, the prediction is unmatched and the known error is also unmatched, affecting both provisional precision and recall.

For 4B.2 each mutated case has one known error, but use a general one-to-one matcher and retain assignment details so 4B.3 can extend it. A deterministic ordering is sufficient initially because no 4B.2 case has competing same-category/same-type labels. Multi-mutation work must revisit tie resolution when claim identity is needed to distinguish otherwise identical labels.

Compute provisional known-error precision from strict matches divided by predictions, strict recall from strict matches divided by known errors, and F1 when both operands are defined. Compute exact set match only when neither side has an unmatched item. Preserve undefined denominators as an explicit not-applicable state in diagnostic details rather than coercing them to zero or one.

Final semantic error precision is separate: after all findings are reviewed, it is the number of adjudicated legitimate findings divided by all findings. A legitimate unexpected finding does not receive recall credit for the intentional mutation. If it exposes an incomplete label, mutation side effect, or baseline defect, correct and re-freeze the benchmark before drawing final conclusions.

Alternatives considered:

- Require claim-text equality in the core match: rejected because the response contract permits any exact candidate substring and equality would conflate detection with a brittle localization rule.
- Count the right type in the wrong category as a partial true positive: rejected because it does not correctly locate the affected summary component and makes set accounting ambiguous.
- Use semantic model grading for match assignment: rejected because it would introduce a second learned evaluator before the deterministic benchmark has been characterized.

### Measure claim localization as an independent transparent heuristic

Preserve the existing exact-candidate-substring contract check. For present-claim mutations, add a mutation-localization diagnostic that passes when the predicted `claim_text` is contained in the labeled mutated atomic claim or contains that complete claim. Retain both strings, the named containment rule, and its result. For omissions, validate the existing null-claim form and retain the labeled omitted claim for review.

This heuristic intentionally does not gate the initial category-and-type match. A narrow generic substring can pass containment, while a semantically reasonable differently bounded span can fail. Keeping it separate exposes those limitations and lets later benchmark revisions adopt anchors, token overlap, or manual accepted spans based on observed data.

Alternatives considered:

- Require an exact full atomic claim: rejected as overly sensitive to span selection.
- Introduce hand-authored anchors immediately: deferred until the nine cases show whether containment is insufficient.

### Compare evidence at structural and annotation-agreement layers

Continue to validate that every predicted paragraph exists and that evidence arrays satisfy the response contract. For a matched mutation finding, separately compute the intersection between predicted and adjudicated evidence and an `expected_evidence_hit` indicating whether the intersection is non-empty. Retain expected, predicted, overlap, and non-overlap values.

Do not automatically call an available non-annotated paragraph semantically wrong. The initial labels contain primary evidence, not a guarantee that no other transcript paragraph can support the finding. Review non-overlap before expanding accepted evidence sets or concluding the evaluator failed.

Alternatives considered:

- Require exact paragraph-set equality: rejected because valid evidence can be repeated or distributed across the transcript.
- Treat any available paragraph as sufficient: rejected because existence does not establish relevance.

### Keep clean-case and mutation metrics side by side

Source-supported cases retain JSON/schema validity, clean acceptance, alleged-error count, localization validity, evidence-reference validity, normalized signatures, and pending adjudication. Their known-error recall is not applicable. Empty clean responses receive exact empty-set match; non-empty responses remain unmatched and pending adjudication.

Mutation cases add the known-error assignments and layered diagnostics. Aggregate reports separate clean behavior from mutation detection and report per-error-class results rather than relying on one average. This prevents twelve-case aggregation from hiding false clean allegations or class-specific misses.

### Make one complete Gemma epoch the implementation smoke run

Document and verify a fixed, sequential, one-epoch Gemma command over all twelve cases. Retain full logs and adjudicate every finding and diagnostic mismatch. Tests and task discovery remain offline. Three epochs and Qwen runs are follow-up experiments after fixture and matcher quality are understood, not blockers for completing this change.

## Risks / Trade-offs

- **[Category-and-type matching can credit a coincidental allegation]** -> Retain claim localization, evidence overlap, raw findings, and human adjudication beside the strict match.
- **[Containment can accept an uninformative substring]** -> Report it as a heuristic rather than part of headline recall and inspect all nine initial cases before tightening it.
- **[Primary evidence annotations may be incomplete]** -> Separate paragraph existence from annotation overlap and review available non-overlapping evidence.
- **[One example per class cannot establish reliability]** -> Label the run as a smoke test and avoid generalizing per-class rates beyond these cases.
- **[Unexpected legitimate errors invalidate simple single-mutation assumptions]** -> Correct the baseline, label, or mutation and re-freeze before final reporting.
- **[Adding clean samples raises runtime]** -> Share each baseline once in the twelve-case dataset rather than duplicating it for every paired mutation.

## Migration Plan

1. Add and validate the nine mutation fixtures and hidden labels without changing the source-supported fixtures.
2. Extend the task and scorer while keeping the evaluator-facing protocol unchanged.
3. Run offline tests and confirm the dataset contains exactly twelve samples.
4. Run one sequential Gemma epoch, retain logs, and adjudicate every finding and deterministic mismatch.
5. If adjudication changes a fixture or label, increment or re-freeze the benchmark as appropriate and rerun the complete twelve-case epoch.

Rollback consists of using the archived 4B.1 task and unchanged source-supported fixtures; the new mutation fixtures and measurements do not alter the evaluator response contract.
