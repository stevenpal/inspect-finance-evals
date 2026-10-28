# Design

## Context

The repository is a minimal Python package with no eval framework, financial-data dependency, fixtures, or tests. The first milestone must establish the Inspect workflow while keeping document type, question, scorer, and dataset fixed. See `proposal.md` for motivation and `specs/revenue-extraction-eval/spec.md` for the behavior contract.

Defeat Beta's `Ticker.quarterly_income_statement()` returns a statement object rather than an immutable source document. The acquisition path therefore needs an explicit, stable text rendering. Inspect supports Ollama directly through model identifiers such as `ollama/gemma4:e2b`, so no provider adapter is required.

## Goals / Non-Goals

**Goals:**

- Keep live data acquisition separate from repeatable evaluation.
- Make every target easy for a person to verify against its saved statement.
- Use standard Inspect concepts and built-in components wherever possible.
- Make model comparison differ only by the selected Ollama model.
- Keep acquisition and dataset construction testable without live network or model calls.

**Non-Goals:**

- Normalize currencies, units, separators, or alternate numeric representations.
- Extract more than one field per document or emit structured model output.
- Refresh fixtures automatically or track future quarters.
- Measure run-to-run variance with multiple epochs in the initial baseline.
- Add LLM-as-a-judge, tools, agents, or Harbor integration.

## Decisions

### Separate acquisition from evaluation

Provide a package-backed command dedicated to acquiring the three statements. It calls Defeat Beta only when the user invokes it and writes UTF-8 fixtures under a version-controlled data directory. The Inspect task only reads that directory.

The command refuses to replace existing fixture or metadata files unless the user supplies an explicit replacement option. It validates all retrieved statements before publishing the new snapshot so a failed ticker does not leave a seemingly complete mixed dataset.

**Alternatives considered:** Fetching statements when the eval loads would be convenient, but would make model comparisons depend on network state and changing quarters. Hand-copying statements would avoid acquisition code, but would not teach or preserve a reproducible source-data workflow.

### Store readable statements and a small sample manifest

Save one text file per ticker in a directory dedicated to this eval. Render the complete quarterly statement using one deterministic representation with reporting periods ordered consistently. The visible text, including the displayed total revenue formatting, is the document the model and human labeler evaluate.

Store sample metadata and labels in a separate JSONL manifest. Each record contains a stable sample ID, ticker, fixture-relative path, latest reporting period, and manually verified target string. Keeping labels outside the documents makes the reference answers easy to audit and prevents them from being accidentally included in prompts.

The acquisition command creates statement files and acquisition metadata, but it does not silently declare its own extracted value to be ground truth. The three target strings are committed only after a person verifies them against the rendered fixtures.

**Alternatives considered:** Embedding labels in Python would be adequate for three samples but less transparent and harder to reuse. CSV is less suitable because document paths and formatted strings require escaping; JSONL is both readable and directly loadable.

### Build one Inspect task from local samples

Define a single Inspect task that loads and validates the three manifest records, reads each referenced statement, and creates one `Sample` per record. Each input uses the same prompt template: the complete statement plus the request for only the latest period's total revenue exactly as displayed.

Use Inspect's standard generation solver and built-in exact-position text matcher. Configure matching so only insignificant surrounding whitespace is ignored; do not enable numeric matching. Inspect's eval log remains the source for aggregate accuracy and per-sample raw responses.

**Alternatives considered:** A custom scorer could categorize formatting failures, but that adds implementation concepts before they are needed. The initial lesson is clearer with the built-in scorer; richer diagnostic scorers belong in a later milestone.

### Select models at runtime through Inspect

Keep model selection out of the task definition. Document separate CLI invocations using `ollama/gemma4:e2b` and `ollama/qwen3.5:4b`, with the same task and generation settings. This follows Inspect's native Ollama provider rather than routing Ollama through an OpenAI-compatible adapter.

Use deterministic generation settings supported by both models, including temperature zero, and document any shared token limit. Record the actual model tag in each Inspect log; where Ollama exposes an immutable digest, record it alongside comparison notes because tags can move over time.

**Alternatives considered:** Hard-coding both models into a Python runner would reduce CLI typing but obscure Inspect's normal model-selection workflow and make later comparisons less flexible.

### Test boundaries without requiring external services

Unit tests use a fake Defeat Beta statement/provider to verify ticker selection, rendering, validation, overwrite protection, and failure behavior. Dataset tests use temporary fixture and manifest files to verify sample IDs, prompts, and targets. Scorer tests cover exact output, extra text, and alternate numeric formatting.

Live Defeat Beta acquisition and Ollama inference are documented verification steps rather than default automated tests. This keeps the test suite fast, deterministic, and runnable offline.

## Risks / Trade-offs

- **Defeat Beta's statement representation may change across dependency versions** -> Pin the dependency, own the final deterministic text rendering, and commit the rendered fixtures so existing evals do not change.
- **A model may find the right number but fail because it adds prose** -> Preserve the raw output in Inspect logs and treat this deliberately as instruction-following failure for milestone one.
- **Three samples cannot support broad claims about model quality** -> Describe results as a harness-learning baseline, not a benchmark, and expand coverage in later milestones.
- **Model tags may resolve to different artifacts later** -> Record installed model details or digests when reporting comparisons.
- **A partially failed acquisition could mix reporting periods** -> Validate all three downloads in a temporary staging location and publish them together only after the complete snapshot passes validation.
- **The latest period can change between acquisition runs** -> Record the acquisition time and selected reporting period in metadata; evals use only the committed snapshot.

## Migration Plan

This is a new capability with no existing data to migrate. Add dependencies and the acquisition command first, generate and review a single three-company snapshot, then add the manifest-backed Inspect task and tests. Removing the change consists of removing the new dependencies, command, data, eval module, and documentation; it does not alter user data or external systems.
