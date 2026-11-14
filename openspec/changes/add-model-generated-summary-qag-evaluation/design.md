# Design

## Context

See `proposal.md` for motivation. Milestone 4A.1 owns the canonical four-category summary prompt, schema, parser, and deterministic diagnostics. Milestone 4C.5 owns the composed source-derived coverage and summary-derived alignment pipeline, including model-role resolution, usable-inventory selection, paired answer aggregation, audit records, and localized QAG failures. Milestone 4D must connect those components without copying their contracts or changing how 4C.5 presents a structured summary to either QAG path.

The Inspect dataset is fixed before solver execution, so each sample must start with a frozen transcript and create its candidate summary inside the solver. Local Ollama execution remains sequential and potentially long-running.

## Goals / Non-Goals

**Goals:**

- Reuse 4A.1 and 4C.5 as the sources of truth for their respective contracts.
- Make the summary eligibility decision explicit and reproducible from retained diagnostics.
- Preserve exactly one generated summary throughout both QAG paths.
- Support one, two, or three resolved models through three independently assigned roles.
- Preserve complete partial records when summary generation or downstream QAG calls fail.
- Keep summary diagnostics, QAG metrics, contamination diagnostics, and operational telemetry separate.

**Non-Goals:**

- Add summary regeneration, retry, repair, or multi-turn contract correction.
- Make semantic 4A.1 diagnostics or the 180-word limit prerequisites for QAG.
- Change the 4C.2, 4C.4, or answer response contracts and scoring formulas.
- Automatically execute a Cartesian product of candidate models or choose a best model.
- Produce a combined summary-quality score or claim QAG is ground truth.

## Decisions

### Add summary generation ahead of a reused QAG orchestration boundary

The 4D solver first makes one timed call with the 4A.1 prompt and response schema. If the result is eligible, it constructs the same metadata boundary consumed by the 4C.5 pipeline, substituting the generated structured summary for the locked summary while leaving the frozen source unchanged.

The generated summary is serialized as produced for the answer contexts. The alignment question generator receives the same visible category-text representation that 4C.5 derives from a structured summary; citations are neither added to nor exposed through that existing boundary. No prose is paraphrased, category text rewritten, or content repaired.

Alternative: clone the 4C.5 pipeline into the 4D module. This would make later fixes and prompt changes prone to drift, so shared orchestration and aggregation helpers should be extracted only where necessary while keeping the existing 4C.5 behavior unchanged.

### Use JSON and exact schema validity as the sole downstream gate

The 4A.1 diagnostic function remains the single parser and validator. QAG eligibility is exactly `json_valid == 1` and `schema_valid == 1`. The schema already requires the four exact category keys, exact `text` and `citations` fields, non-empty text, and non-empty arrays of positive integers.

All other 4A.1 components remain in the record but do not affect eligibility. This includes word limit, target identity, citation coverage and existence, cited financial-token fidelity, empty content, and duplicate content. Some overlap with schema validity is intentionally retained for continuity with 4A.1 reporting.

Alternative: gate on every deterministic component. This would reject summaries for narrow lexical or formatting diagnostics that do not establish semantic invalidity and would conflict with the intended 4D experiment.

Alternative: evaluate malformed or partial content. This would change the summary representation across candidates and produce QAG numbers for outputs that a normal structured-summary consumer could not use.

### Short-circuit both QAG paths for an ineligible summary

Both coverage and alignment require the same candidate summary. A summary call error or structural gate failure therefore ends the sample's semantic pipeline: retain the summary attempt and diagnostics, create explicit `not_executed` records for both paths, and expose unavailable headline metrics. Do not generate source questions merely because that generation input would otherwise be available.

This makes the call record distinguish a poor-but-valid summary from a failed summary contract and avoids spending up to dozens of evaluator calls on an unusable candidate.

Alternative: run the coverage inventory despite summary ineligibility. It cannot produce the paired coverage metric and adds cost without evaluating the requested candidate.

### Resolve three roles with task-model fallbacks

The task accepts optional `summarizer_model`, `generator_model`, and `answerer_model` identifiers. Each omitted role independently resolves to the task model selected with `--model`.

This yields flexible assignments without separate modes:

```text
one model:   task model -> summarizer, generator, answerer
two models:  any two roles share one resolved model
three models: each role resolves independently
```

Requested identifiers, resolved identities, provider-reported identities, and role-specific generation settings remain separate. Summary generation uses the canonical 4A.1 response schema; question generation and answering retain their 4C.5 settings.

Alternative: add one shared `evaluator_model` override. That is convenient for one two-model arrangement but cannot express all two-model assignments and obscures the distinct question-generation and answering roles.

### Extend the hierarchical record without changing QAG metrics

Add a summary-generation level above the existing path, inventory, proposition, and trial records. It contains the complete prompt, raw and parsed response, deterministic diagnostics, eligibility decision and reasons, role identity, settings, runtime error, and elapsed time.

For eligible summaries, reuse the existing QAG aggregation unchanged and add `summarizer_model` to reporting strata. Overall operational telemetry includes the one summary attempt plus all attempted downstream calls. At expected inventory sizes, an eligible ticker uses approximately 59 calls; the permitted range becomes 43 through 75. An ineligible ticker attempts only the one summary call.

Unavailable QAG values retain explicit evaluability indicators rather than turning structural failure into zero coverage or zero alignment. Summary component values remain independent and are never averaged with QAG values.

### Keep one stable sample per ticker

Each dataset sample contains one frozen transcript and its identity metadata. A stable sample ID permits a single-ticker smoke run; an unfiltered epoch evaluates all three. The summary is generated once per sample execution and shared by both QAG paths, never independently regenerated per path.

Alternative: create a separate summary-generation run and feed retained logs into 4C.5. That introduces cross-run artifact discovery, makes role configuration less coherent, and weakens end-to-end timing and failure attribution.

## Risks / Trade-offs

- **Same-model role correlation can favor a model's own wording or repeat shared blind spots** -> Preserve all three resolved roles and compare one-, two-, and three-model configurations explicitly; interpret results with 4C calibration limits.
- **A structurally valid but nonsensical summary proceeds to QAG** -> This is intentional: the structural gate protects the pipeline contract, while QAG and retained diagnostics evaluate observable quality without pretending deterministic checks establish semantics.
- **Non-gating invalid citations can affect audit interpretation** -> Retain citation-existence and token-fidelity failures beside QAG results and document that citations are telemetry rather than QAG evidence inputs.
- **Refactoring 4C.5 for reuse can regress the completed evaluator** -> Add parity and regression tests covering prompts, schemas, scoring, records, and task behavior before the 4D smoke run.
- **Long sequential runs can fail after summary generation** -> Preserve 4C.5's per-path and per-trial recovery, stable per-ticker samples, complete call telemetry, and retained partial output.
- **Provider output serialization could differ from parsed content** -> Retain both raw and parsed summary forms and test that every downstream context is derived without changing the parsed category text.

## Migration Plan

This is additive. Introduce the Milestone 4D task, shared helpers where required, tests, and documentation without changing frozen data or the externally observable behavior of 4A.1 or 4C.5. Run focused contract and orchestration tests, then the existing 4A.1 and 4C.5 regression suites, followed by one same-model single-ticker Ollama smoke evaluation. Rollback removes the additive task and any unused shared abstraction while leaving the prior milestone tasks and benchmark artifacts intact.
