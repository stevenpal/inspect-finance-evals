# Design

## Context

Milestone 4B protocol v2 provides three digest-locked source-supported summaries, nine single-mutation controls, six multi-mutation cases, stable mutation identities, and auditable hidden labels. Milestone 4C.1 must reuse those candidates while isolating coverage answering from coverage-question generation. See `proposal.md` for motivation and `specs/qag-coverage-evaluation/spec.md` for observable behavior.

The transcript is much longer than the candidate summary and could support hundreds of factual questions. Treating all extractable facts as the coverage denominator would measure intentional compression as failure. The question bank therefore represents the bounded, reviewed content plan for the existing four-category investor-summary contract.

## Goals / Non-Goals

**Goals:**

- Establish a small human-reviewed semantic reference for coverage answering.
- Make omission, contradiction, and support independently observable.
- Compare fixed-question behavior with holistic-judge behavior on identical candidates.
- Keep question-level failures reconstructable and aggregations stratified.
- Complete a defensible learning experiment without attempting research-grade validation of QAG in general.

**Non-Goals:**

- Enumerating every true statement in a transcript.
- Generating or ranking questions; those belong to 4C.2.
- Establishing universal materiality weights or a composite quality score.
- Using a second learned judge as uncalibrated ground truth.
- Rewriting or expanding the 4B candidate benchmark.

## Decisions

### Use a bounded human-reviewed content plan rather than exhaustive fact extraction

Create one bank of 24 to 36 questions per transcript, targeting approximately 30. Questions represent material semantic facts, not preferred strings, and are distributed across the four summary categories and three materiality strata. The exact count may differ by transcript because a quota is less important than reviewable, non-redundant content.

An exhaustive bank was rejected because almost every concise summary would receive a tiny, uninterpretable coverage fraction. A bank containing only facts already present in the clean summary was also rejected because it would canonize one summary's content choices and provide no reviewed `not_present` examples.

### Treat humans as the reference while permitting model-assisted authoring

A model may draft questions, answers, evidence, or candidate semantic matches, but every retained bank item and baseline expectation is confirmed by a person before freezing. Review checks answer correctness, evidence support, atomicity, category, materiality, and overlap with existing items. A later stronger-model judge may automate dimensions only after comparison with this reviewed set.

Requiring two independent expert annotators and formal inter-annotator statistics was rejected as disproportionate for this learning project. The benchmark remains honest about its single-project adjudication limits.

### Store baseline expectations once and mutation-specific overrides sparsely

For each transcript bank, annotate the expected `supported`, `contradicted`, or `not_present` status against its source-supported 4B summary. Every mutation inherits that vector. A mutation fixture then lists only question IDs whose expected outcomes change, with the linked mutation identity and an adjudication note.

This avoids manually duplicating roughly 540 labels while preserving explicit review of every controlled change. Automatically deriving overrides from mutation type alone was rejected because one edit can affect multiple paraphrased questions or leave a broader question answerable.

### Evaluate one question per model call

Represent the complete dataset as the Cartesian pairing of each candidate with the bank for its transcript, with one fixed question per Inspect sample. This keeps every classification independent, makes malformed responses local, and avoids position and batch-completion effects.

Batching all questions for one summary would reduce calls but would introduce list-completion, ordering, and output-budget behavior into the first answering experiment. The larger call count is accepted for this small local benchmark; execution remains sequential and one complete epoch is sufficient for the initial smoke result.

### Lock a minimal three-field response contract

Use exactly:

```json
{
  "answer": "... or null",
  "status": "supported | contradicted | not_present",
  "summary_evidence": "exact candidate substring or null"
}
```

For `supported` and `contradicted`, `answer` and `summary_evidence` are non-empty strings and evidence must be an exact substring of one candidate category's text. For `not_present`, both are null. Provider-assisted structure constrains the response where supported; pure validation enforces every locked rule and retains raw output.

Free-form explanations were rejected because they add output length without improving the primary classification test. Requiring transcript evidence was rejected because the evaluator never receives the transcript; the frozen reference answer and hidden adjudicated source evidence serve different roles.

### Separate evaluator accuracy from candidate coverage

Report two concepts without conflating them:

- **Answering accuracy:** agreement between predicted and adjudicated status, including a confusion matrix and mutation-sensitive subsets. This validates the evaluator.
- **Candidate coverage profile:** the proportion and count of bank items adjudicated or predicted as `supported`, separately for critical, important, and optional strata. Contradicted and not-present counts remain separate.

The adjudicated profile describes the frozen benchmark candidate; the predicted profile shows what the evaluator would measure. Agreement between them determines whether fixed-question QAG is useful. No weighted rollup is required.

### Reuse 4B candidates by validated reference

The 4C manifest references the 4B v2 case IDs and locked candidate identities rather than copying candidate JSON. Dataset construction resolves candidates through the existing loader and rejects missing or changed identities. Question-bank and expectation versions are recorded independently from the 4B benchmark version.

Copying candidate files was rejected because it would create an unnecessary second source of truth. Changing 4B candidates in place was rejected because it would invalidate the comparison with holistic judging.

### Preserve hidden metadata boundaries and full audit records

Visible model input contains the instructions, fixed question, reference answer, and complete structured summary. Materiality, category, source evidence, expected status, mutation identities, and override provenance remain scorer metadata. Records retain both visible and hidden values, raw output, parsed output, pure diagnostics, and aggregation dimensions.

This mirrors the 4B separation between evaluator input and hidden adjudication while making leakage tests straightforward.

## Risks / Trade-offs

- **[Materiality reflects project judgment rather than universal investor preference]** -> Record strata and evidence, preserve question-level results, and avoid claims of universal validity.
- **[The clean summaries influence baseline labels]** -> Include reviewed questions not present in the clean summary and distinguish the material-fact inventory from one author's summary choices.
- **[Sparse overrides can miss an indirect effect of a mutation]** -> Review every candidate diff against the relevant bank and validate override question IDs and mutation links.
- **[Single-question calls increase runtime]** -> Keep banks bounded, execute sequentially, and require only one initial complete epoch.
- **[Supplying the reference answer can bias the model toward `supported`]** -> Include adjudicated `not_present` and `contradicted` cases and inspect the confusion matrix rather than raw support rate alone.
- **[Exact evidence localization can reject semantically valid paraphrase spans]** -> Evidence is copied from the candidate, so exact substring validation checks localization format rather than semantic equivalence; status correctness remains independent.
- **[One reviewed bank may contain omissions or debatable questions]** -> Version the bank, adjudicate discovered defects, and do not count a confirmed benchmark defect as evaluator failure.

## Migration Plan

1. Define the versioned question-bank and sparse-expectation manifest contracts with pure validators.
2. Draft and review the three transcript banks and their source evidence.
3. Adjudicate baseline-summary statuses, then review every 4B mutation diff and add sparse overrides.
4. Add the response schema, prompt, pure diagnostics, scorer, and leakage tests.
5. Construct the full question-candidate dataset through validated 4B references and add stratified reports.
6. Run unit tests and strict OpenSpec validation.
7. Execute one sequential complete epoch with the designated local evaluator, inspect every incorrect or malformed result, and document automatic versus adjudicated findings.

Rollback consists of removing the new 4C.1 task and QAG benchmark; the referenced 4B protocol-v2 fixtures and results remain unchanged.
