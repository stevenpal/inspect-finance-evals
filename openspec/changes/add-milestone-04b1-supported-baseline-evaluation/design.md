# Design

## Context

Milestone 4A.1 already owns the four-category structured-summary contract, frozen paragraph-numbered transcripts, provider-assisted JSON generation pattern, and deterministic parsing helpers. Its retained model outputs are useful source material, but they are not adjudicated benchmark labels and its exact-surface financial-token diagnostic is intentionally not semantic validation.

Milestone 4B.1 changes the role of the generated model output: the task input is a frozen transcript and supported candidate summary, and the selected Inspect model is the evaluator. The resulting findings must be machine-readable without implying that an unexpected allegation is automatically a false positive.

## Goals / Non-Goals

**Goals:**

- Keep benchmark labels independent of evaluator output and reproducible offline.
- Make evaluator responses structurally constrained and cross-field violations observable.
- Preserve raw material for human adjudication while computing only defensible automatic diagnostics.
- Establish data and response contracts that 4B.2 and 4B.3 can extend without replacing the evaluator.

**Non-Goals:**

- Automating semantic adjudication of unexpected evaluator findings.
- Generating or scoring controlled mutations.
- Producing a single opaque overall evaluator-quality score.
- Changing 4A.1 or treating its exact financial-token surface check as a semantic rule.

## Decisions

### 1. Store three canonical supported summaries as benchmark fixtures

Add one versioned JSON fixture per ticker beside a small benchmark manifest. Each fixture uses the existing four-category `{text, citations}` shape; the manifest records the benchmark version, source file, fiscal period, report date, and clean expected state. The summaries will be curated from the transcript and may use conventional equivalent financial abbreviations.

The implementation will reuse the 4A.1 summary schema and transcript parser rather than create a second summary contract. Tests will verify fixture shape, source identity, citation existence, category coverage, word limit, and absence of non-target companies. Semantic support remains a reviewable benchmark assertion, not something the old exact-surface diagnostic can certify.

Alternatives considered:

- Preserve selected model outputs unchanged: rejected because model provenance is irrelevant to the clean benchmark and unreviewed outputs cannot be assumed correct.
- Put summaries directly in Python: rejected because separate data fixtures are easier to review, version, and mutate in later stages.

### 2. Use a dedicated Inspect task with the selected task model acting as judge

Create an independently discoverable milestone 4B.1 task with three samples. Each sample input contains the evaluator instructions, every fixed taxonomy code with its canonical semantic definition, focused category definitions, explicit clean, present-claim, and material-omission response examples, candidate summary, and complete transcript. It omits the full 4A.1 summary metadata and candidate JSON Schema because word limits and structural summary generation are not part of semantic review. The same canonical taxonomy definitions will be reused by later mutation construction and adjudication so the evaluator and benchmark authors apply one contract. The ordinary `generate()` solver calls the model selected with `--model`, so the same task can benchmark either supported local model without a nested or hidden judge configuration.

The task will use provider-assisted structured generation through `GenerateConfig(response_schema=...)`, matching the established 4A.1 pattern. Commands will fix temperature, connection count, sample order, and at least three epochs while retaining sample logs.

Alternatives considered:

- Use a generic built-in model-grader scorer: rejected because 4B needs a project-owned finding schema, raw response, taxonomy, localization checks, and later matching to hidden mutation labels.
- Invoke a separate model from inside the scorer: rejected because it obscures which model is under evaluation and complicates repeatability and audit records.

### 3. Separate provider-supported shape from validator-enforced relationships

The provider response schema will require exactly one `errors` array and exact finding fields. It will lock the category, taxonomy, and status enums; nullable `claim_text`; non-empty string fields; and positive integer evidence items. Inspect 0.3.286's `JSONSchema` model does not preserve the standard `minItems` or `uniqueItems` keywords when constructing `GenerateConfig(response_schema=...)`, so the evaluator prompt and pure response validator will enforce non-empty and unique evidence arrays. The pure validator will repeat all provider-supported checks as well, so provider compliance is measured rather than assumed and the locked external contract remains unchanged.

Rules that depend on candidate content or relationships between fields remain explicit scorer checks:

- A non-omission `claim_text` must be a non-empty exact substring of the named category text.
- A material omission must use null `claim_text` and both omission enum values.
- Other findings must use `contradicted` or `not_found`.
- Every cited paragraph must exist in the case transcript.

This division avoids depending on unsupported or conditional JSON Schema features across Inspect providers while preserving one locked externally visible contract.

### 4. Emit independent automatic diagnostics and retain a stable signature

The scorer will expose numeric components for `json_valid`, `schema_valid`, `clean_acceptance`, `alleged_error_count`, `claim_localization_valid`, and `evidence_references_valid`. Invalid JSON or schema makes dependent checks explicitly not evaluable in details rather than fabricating an empty finding list.

For repeatability, each schema-valid response gets a normalized finding signature composed of category, exact claim text or null, error type, status, and sorted evidence paragraph numbers, with findings sorted deterministically. Free-form explanation is retained but excluded from the signature so wording variation does not masquerade as a changed decision.

No automatic component will be named `false_positive` or `specificity`. A non-empty finding list fails provisional clean acceptance, but the finding remains pending adjudication until review confirms either evaluator error or a baseline defect.

### 5. Treat adjudication as a benchmark-maintenance checkpoint

Inspect logs retain the full prompt, raw and parsed response, diagnostics, normalized signature, source and benchmark versions, and candidate summary. README guidance will require review of every non-empty finding. A legitimate finding triggers correction and re-freezing of the relevant supported fixture followed by rerunning all evaluators; only unsupported allegations may be counted as false positives in reported results.

This stage does not add an in-task mutable adjudication database. Keeping review outside the eval run prevents evaluator results from changing the benchmark they are measuring and leaves a simple immutable starting point for controlled mutations.

## Risks / Trade-offs

- **[A supposedly clean fixture may contain a subtle defect]** -> Require claim-and-citation review, preserve all evaluator allegations, and correct and rerun the benchmark when a finding is confirmed.
- **[Provider schema support differs between local models]** -> Keep a pure validator and report JSON/schema failures independently; enforce cross-field rules outside provider schema.
- **[Exact claim-substring localization may be difficult for a judge]** -> State the rule and candidate category text in the prompt, while measuring localization failure separately from whether an allegation exists.
- **[Three epochs provide only an initial stability signal]** -> Make the task compatible with additional epochs and report per-case signatures rather than claiming broad statistical reliability.
- **[Importing 4A.1 constants couples milestone modules]** -> Reuse only the canonical contract and parsing surface; extract a shared module later only if 4B.2 makes the dependency cumbersome.

## Migration Plan

This is additive. Add and validate the supported fixtures first, then add the task, pure response diagnostics, scorer, and documentation. Existing tasks and logs remain unchanged. Rollback removes only the new milestone 4B.1 fixtures, module, tests, and guidance.
