# Design

## Context

Milestone 4C.1 already provides digest validation, transcript paragraph parsing, the four category keys, three reviewed question banks, and Inspect patterns for strict structured generation and audit-rich scoring. Its dataset shape is one sample per fixed question with two calls; 4C.2 instead needs one source-only generation call per ticker that returns a complete inventory. See `proposal.md` for motivation and the delta spec for the behavioral contract.

## Goals / Non-Goals

**Goals:**

- Reuse the locked 4C.1 contexts and vocabulary without changing frozen benchmark artifacts.
- Make one auditable generation call per company and retain enough structure for fast manual review.
- Separate provider/serialization failures from semantic question-selection judgments.
- Keep the generated inventory close enough to the 4C.1 question shape for direct human comparison.

**Non-Goals:**

- Automatically adjudicate support, atomicity, materiality, duplication, or semantic inventory matches.
- Run the 4C.1 answerer over generated propositions.
- Produce a coverage percentage, rank candidate models, or generalize beyond the three locked transcripts.
- Introduce a reusable end-to-end QAG framework before 4C.5.

## Decisions

### 1. Add a separate 4C.2 Inspect module with three samples

Create `milestone_04c2_source_question_generation.py` beside the 4C.1 module. Load and validate the existing manifest, then construct one stable sample for each AAPL, MSFT, and GOOG context. Each sample carries the complete numbered source transcript, target identity, fiscal period, locked source identity, and a filtered human inventory containing only 4C.1 items with `source_expected_answer == "yes"`.

The filtered inventory remains hidden from the visible prompt and is retained only as review metadata. Reusing the existing benchmark loader also verifies that the experiment still refers to the frozen source, summary, and bank set, while the 4C.2 prompt receives only the source-facing fields.

Alternative considered: create a new manifest and copy transcript references. That would duplicate identity data and allow 4C.1 and 4C.2 inputs to drift without adding useful isolation.

### 2. Generate the complete inventory in one structured response

Use one model call per ticker with temperature zero and a strict provider-assisted JSON schema. The schema contains one `questions` array with 16 to 24 items. Each item has exactly:

- `proposition`: non-empty declarative text
- `category`: one of the four established category keys
- `materiality`: `critical`, `important`, or `optional`
- `source_evidence`: a non-empty unique integer array

No model-generated IDs are requested. Stable sample identity belongs to the run; generated item indices can be used for review without implying that generations are durable frozen bank entries. Do not configure a task-level output-token cap; let the selected model and provider determine their supported output limit so reasoning-heavy models can finish the strict response.

Alternative considered: one call per category. Four calls would make quota compliance easier but introduce cross-call duplication, prevent global prioritization, and confound question selection with multiple independent generations.

### 3. Put selection reasoning into definitions, not a free-text rationale field

The prompt defines the category and materiality choices and asks the model to prioritize critical and important facts. The response omits `selection_reason`; reviewers judge the selected proposition and label against the cited source. This keeps the response comparable to the 4C.1 bank and avoids treating generated rationales as evidence.

Alternative considered: require a rationale for every item. This would substantially increase tokens and review surface while providing explanations that are neither necessary nor independently trustworthy.

### 4. Enforce standalone proposition conventions in the prompt

Require every proposition to be declarative, atomic, and independently understandable. Require explicit target-company attribution even for named products or segments, and require preservation of relevant period, units, currency, comparison basis, qualification, and temporal status. Include fictional positive examples for all four categories and a fictional bad-versus-good compound example so no example leaks a desired benchmark fact.

Alternative considered: allow company attribution to be inferred from a distinctive product such as iPhone or Azure. Explicit attribution is slightly repetitive but removes hidden context from later standalone answering and makes entity mistakes easier to review.

### 5. Diagnose structure without repairing it

Implement pure parsing and diagnostic helpers analogous to 4C.1. Report JSON validity, exact top-level shape, exact item shape, count range, enum validity, and evidence validity independently wherever possible. Evidence validation checks integer type, non-empty uniqueness, and membership in the transcript's parsed paragraph numbers. Preserve the raw response even when parsing or validation fails.

The Inspect scorer returns component diagnostic values and an audit record; it does not emit a semantic quality or coverage score. Runtime errors remain visible and non-evaluable.

Alternative considered: rely only on provider schema enforcement. Local independent validation is still necessary because provider behavior can vary and retained diagnostics are part of the learning objective.

### 6. Document a lightweight manual review procedure

Add a 4C.2 review guide alongside the existing QAG benchmark documentation. It defines item-level checks for source support, evidence sufficiency, atomicity, fidelity, category, materiality, and duplication, followed by set-level checks for breadth, prioritization, redundancy, and semantic recovery of the filtered 4C.1 inventory. It explicitly excludes 4C.1 `no` and `idk` source controls from expected generation targets and records ambiguous matches for adjudication rather than forcing them.

The first run uses one generation per ticker per candidate model. Repeated-run stability and automated matching remain later experiments.

## Risks / Trade-offs

- [A single 16–24-item response may approach a model or provider output limit] -> Do not impose a task-level cap, retain truncation/runtime failures, and keep propositions concise.
- [Soft category targets may yield uneven inventories] -> Preserve the natural distribution, report category counts structurally, and review whether imbalance reflects the transcript or poor selection.
- [Materiality labels are subjective] -> Anchor them to the concise investor-summary purpose and treat agreement as a manual diagnostic rather than gold-scored correctness.
- [Examples may over-shape generated wording] -> Use fictional facts, vary sentence forms, and evaluate semantic selection rather than stylistic similarity.
- [Reusing the full 4C.1 loader couples 4C.2 to frozen summaries and banks] -> Accept the fail-closed coupling because the milestone intentionally fixes the same contexts and needs the reviewed inventory for comparison; never expose those artifacts to generation.
- [One deterministic run does not measure generation stability] -> State that limitation in run documentation and defer repeated-run analysis until the prompt contract is validated.

## Migration Plan

This is an additive evaluation task with no production migration. Implement and test the task, run a three-sample smoke evaluation sequentially, and retain logs plus a manual review record. Rollback consists of removing the new task and review documentation; no frozen 4C.1 artifact requires modification.
