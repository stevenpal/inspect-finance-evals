# Design

## Context

The completed 4A task asks for four exact Markdown lines. Actual Gemma output was readable and category-complete but used `*` markers and conventional citation punctuation; the strict parser consequently made nearly every diagnostic unavailable. A separate run showed that `--max-tokens 512` was consumed entirely by hidden reasoning and produced empty visible completions. See the proposal for why 4A.1 is inserted before semantic evaluator work.

Milestones 4B–4F need stable access to category prose and evidence references, but they must still evaluate open-ended natural language rather than turn summarization back into closed-form extraction.

## Goals / Non-Goals

**Goals:**

- Make the response container reliably machine-readable while leaving each summary field open-ended.
- Preserve narrow deterministic diagnostics as independently interpretable telemetry.
- Provide one canonical category-and-citation representation for controlled mutations, QAG, model comparison, and later document types.
- Preserve the completed Markdown task and its logs as evidence about brittle presentation contracts.

**Non-Goals:**

- Repair or broaden the milestone 4A Markdown parser.
- Treat schema compliance or deterministic diagnostics as evidence of summary quality.
- Add controlled-error cases, question banks, model judges, semantic entailment, or aggregate scoring.
- Guarantee that every Ollama/model combination implements structured generation identically beyond the two tested baseline tags.

## Decisions

### Use four named objects with text and integer citations

The canonical response has exactly four top-level keys. Each value has a `text` string and a `citations` array of positive integers. The category names are encoded in keys rather than repeated inside prose, and citations are data rather than punctuation.

This preserves free-form summarization where semantic evaluation matters while eliminating Markdown marker, fence, label, and citation-format ambiguity. An array also makes multiple evidence references natural and prevents `[P3], [P18].` from becoming a parsing failure.

Alternative considered: accept multiple Markdown variants with a lenient parser. That improves observability but retains unnecessary presentation heuristics and gives later milestones no canonical representation.

### Teach the response shape, request provider-assisted structured output, and still score validation

The prompt will show a concise JSON response template with all four category keys, each category's `text` string and `citations` integer array, and the paragraph-number meaning of those citations. The task will also pass the canonical JSON Schema through Inspect's response-schema generation setting for both baseline models. The scorer will independently parse and validate the returned completion, retaining `json_valid` and `schema_valid` components because provider and adapter behavior is itself observable and failures must remain auditable.

These layers have separate responsibilities. The prompt teaches the model what information belongs in each field, provider-assisted constrained decoding enforces the permitted structure, and scorer validation records what was actually returned. This is especially important for small local models: constrained decoding can force a structurally valid token sequence without supplying the semantic context needed to choose the intended fields and values.

The prompt will use a human-readable response template rather than duplicate the complete machine JSON Schema. Constraints such as `additionalProperties`, `minItems`, regex patterns, and numeric minima remain in the provider schema and scorer, while the prompt communicates the keys, value shapes, and citation semantics the model needs to perform the task.

Provider enforcement is scaffolding, not the behavior under study. Milestone 2 already examined JSON compliance; 4A.1 uses structure to isolate the new semantic-evaluation variables.

Alternative considered: prompt for JSON without a response schema. That would reintroduce serialization variance already studied in earlier milestones and would not address the reason for inserting 4A.1.

Alternative considered: rely on the provider schema without showing the response shape in the prompt. That makes the model succeed through constrained decoding without clearly instructing it that each category separates prose into `text` and paragraph-number evidence into `citations`, so it tests the wrong boundary for a reusable summarization baseline.

### Rebuild diagnostics over parsed fields

Word counting will concatenate only the four `text` fields. Identity checking will require a target alias in `quarterly_performance.text` and reject non-target dataset aliases across all text fields. Citation coverage and existence will use integer arrays directly. Financial-token fidelity will apply the existing locked recognizers to each text and search only its cited source paragraphs. Empty and duplicate checks will normalize text whitespace only.

JSON-invalid or schema-invalid responses receive zero plus `not_evaluable` for content-dependent components. No presentation-syntax component survives into 4A.1, and no overall average is added.

Alternative considered: reuse the 4A result profile unchanged. Metrics such as Markdown parseability and citation syntax describe the discarded representation and would mislead downstream analysis.

### Make the structured record the downstream milestone boundary

4B benchmark baselines and mutations will use the same object shape. 4C will consume category texts and evidence arrays without reparsing presentation. 4D will generate and score this contract. 4E may extend the schema for news-specific attribution only through an explicit later change. 4F will hold complete structured summaries fixed when studying evaluator variance.

The raw completion remains in Inspect logs alongside the parsed representation so adapter behavior and scorer reproduction remain auditable.

### Remove the 512-token limit rather than guess a replacement

Documented 4A.1 commands will keep explicit temperature and sequential execution settings but omit `--max-tokens`. The observed successful Gemma run used more than 512 output tokens because hidden reasoning shares the output budget. A new finite limit would require empirical validation across both tags and all fixtures; that experiment is not necessary for the structured baseline.

Alternative considered: raise the cap to 2,048 or 4,096. Either may work, but choosing one without measuring worst-case reasoning recreates the same avoidable failure mode.

### Keep 4A intact and add an isolated 4A.1 module

The Markdown task, tests, documentation, and logs remain available as a completed learning checkpoint. A new module and test file prevent the structured baseline from silently changing historical results. Run guidance will identify 4A.1 as the contract inherited by later milestone 4 work.

Alternative considered: rewrite 4A in place. That would erase the negative result and make existing logs incomparable with the task revision.

## Risks / Trade-offs

- [Structured generation hides ordinary JSON-format failures] → Retain raw responses and explicit JSON/schema diagnostics, and document that provider enforcement is scaffolding rather than a model-quality metric.
- [A schema-valid summary can remain materially wrong or unsupported] → Keep the semantic boundary prominent and require 4B–4F before drawing quality conclusions.
- [A model or Ollama adapter may not honor the response schema] → Cover both target tags in manual run verification and preserve failures rather than adding a Markdown fallback.
- [Removing the output cap reduces one controlled generation setting] → Use identical commands and record actual token usage; add a finite cap later only after empirical validation.
- [Two 4A tasks may confuse users] → Name the structured task and README section explicitly as 4A.1 and state which baseline downstream milestones use.

## Migration Plan

Add the isolated 4A.1 task, focused tests, and run documentation without modifying 4A behavior. Update the milestone plan so 4B–4F depend on 4A.1. Run both baseline models, inspect every structured record and diagnostic, and record any response-schema incompatibility before beginning 4B. Rollback removes only the 4A.1 module, tests, and documentation changes; the original 4A checkpoint remains runnable.
