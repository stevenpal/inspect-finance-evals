# Design

## Context

Milestone 4C.2 provides the closest execution pattern: one structured generation call per locked context, pure structural diagnostics, hidden human reference metadata, and manual semantic review. Milestone 4C.4 operates on the much shorter four-category summaries frozen by 4C.3. The 4C.3 loader already validates summary identities and exposes exactly eight positive propositions plus four controls per ticker.

See `proposal.md` for motivation and the delta spec for the behavioral contract.

## Goals / Non-Goals

**Goals:**

- Reuse the frozen 4C.3 summaries and positive inventories without modifying benchmark artifacts.
- Make one auditable summary-only generation call per ticker.
- Separate schema and category-breadth compliance from semantic generation quality.
- Keep six model-summary inventories small enough for complete manual review.

**Non-Goals:**

- Automatically decide whether propositions are supported, atomic, faithful, duplicated, or semantically matched to 4C.3 items.
- Run the 4C.3 answerer over generated propositions.
- Produce an alignment percentage, rank models by one aggregate score, or generalize beyond the three locked summaries.
- Introduce end-to-end QAG before 4C.5.

## Decisions

### 1. Add a separate 4C.4 Inspect module with three summary-only samples

Create a milestone-specific generation module beside the 4C.2 and 4C.3 modules. Reuse the validated 4C.3 benchmark loader to construct one stable sample for AAPL, MSFT, and GOOG. Each sample carries the complete structured summary, ticker, fiscal period, locked summary identity, and a hidden reference inventory filtered to `proposition_kind == "positive"`.

The visible prompt receives the category text but not citations. It receives no transcript, bank item, control, gold label, annotation, or hidden comparison data. Citations are metadata about the locked summary's provenance, not part of the short claim-generation input.

Alternative considered: create a new manifest or copy summaries into a 4C.4 dataset. That would duplicate frozen identities and allow drift without improving experimental isolation.

### 2. Generate one flexible inventory with a minimal strict schema

Use one model call per ticker at temperature zero with provider-assisted structured output. Prompt for four through twelve propositions with approximately eight as the target. The top-level response contains only `questions`; every item contains exactly:

- `proposition`: non-empty declarative text
- `category`: one of the four established summary category keys

Do not request materiality, evidence, rationale, or generated IDs. Category identifies the exact one-line summary entry from which a proposition should derive, so an evidence excerpt would be redundant and would add copying and substring-validation failure modes.

Alternative considered: one call per category. Four calls would mechanically guarantee coverage but would prevent observing whether a model follows global breadth instructions and would increase the experiment from six to twenty-four calls.

The provider schema intentionally omits `minItems` and `maxItems`. Ollama's structured-output path does not reliably enforce array cardinality, so count is measured after generation instead of being represented as a provider guarantee.

### 3. Keep count and cross-item category breadth outside the response schema

The schema enforces the top-level and item shapes, non-empty proposition text, and valid category enums. The prompt requests 4 through 12 total propositions and at least one from every category without requiring equal category counts.

Local diagnostics report the actual `proposition_count`, a 0/1 `question_count_valid`, `category_present_<category>` for all four keys, and `all_categories_present`. These are separate Inspect score components: the raw count is numeric telemetry, while the 0/1 values are structural-compliance signals alongside JSON and schema diagnostics. A missing category or out-of-range count does not retroactively make valid JSON malformed, and no combined semantic score is emitted.

Alternative considered: encode four category-specific arrays or fixed tuple positions. That would make coverage schema-enforceable but would complicate the response, constrain natural decomposition, and obscure the distinction between serialization validity and instruction following.

### 4. Prompt for exhaustive-enough atomic decomposition without forcing quotas

Define the four categories using their existing names and supplied text. Instruct the model to recover the summary's distinct factual claims, preserve exact numbers, entities, relationships, qualifications, and temporal status, and avoid duplicates. Require standalone company attribution and fictional examples demonstrating atomic decomposition and the two-field shape.

The four-item minimum permits one proposition per category. The twelve-item maximum allows decomposition of denser summary lines while bounding manual review. Eight is a target rather than an exact quota because valid atomic decompositions can differ.

### 5. Diagnose structure without repairing output

Adapt the 4C.2 pure parser and diagnostics to the smaller contract. Independently report JSON validity, exact top-level shape, exact item shape, actual count, count-range compliance, category enum, category counts, four presence values, and all-categories-present whenever each is computable. Retain the raw response and runtime errors and do not extract JSON from prose, drop fields, coerce values, or add categories.

Provider schema enforcement does not replace local diagnostics because provider behavior can vary and retained component results are part of the experiment.

### 6. Compare manually with only positive 4C.3 items

Add a compact review guide and record with one row per generated item and a set-level section per inventory. Item review covers summary support, atomicity, fidelity, category correctness, and duplication. Set review covers category breadth, redundancy, and semantic recovery of the eight positive 4C.3 propositions. Ambiguous mappings remain explicitly unresolved until human adjudication.

The four controls in every 4C.3 bank are excluded because 4C.4 should generate only claims established by the summary. Structural diagnostics may be summarized automatically; semantic quality remains manual.

### 7. Run one deterministic epoch for e2b and e4b

Document a smoke run followed by one sequential three-sample epoch for each of `ollama/gemma4:e2b` and `ollama/gemma4:e4b`, with one sample and one connection at a time. Retain separate logs and one completed review record covering the expected six inventories and roughly 48 propositions.

Do not impose a task-level output-token cap. The outputs are short, but prior milestones showed that hidden reasoning can consume configured budgets before visible structured output completes.

## Risks / Trade-offs

- [The broad 4-12 range permits shallow four-item output] -> Report item count and semantic recovery manually; keep eight as the explicit prompt target.
- [Category labels can be present while propositions are assigned incorrectly] -> Treat presence as structural instruction following and review category correctness manually.
- [The 4C.3 eight-item inventory may omit a valid decomposition] -> Record unmatched valid claims separately and do not treat exact inventory recovery as exhaustive gold.
- [Fictional examples may shape decomposition style] -> Keep examples concise, vary their forms, and avoid benchmark facts.
- [One deterministic run does not measure stability] -> State that limitation and defer repeated-run variance to later evaluator experiments.
- [Reusing the 4C.3 loader couples construction to frozen transcripts and controls not shown to the model] -> Accept fail-closed benchmark validation while explicitly preventing those artifacts from entering the visible prompt.

## Migration Plan

This is an additive evaluation task with no production migration. Implement and test the contract, dataset, task, diagnostics, review documentation, and runnable commands; run a one-sample e2b smoke test; then run the two sequential three-sample epochs and retain findings. Rollback consists of removing the 4C.4 module, tests, and documentation; no frozen 4C.3 artifact requires modification.
