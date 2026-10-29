# Design

## Context

The repository currently has two compact Inspect modules. Milestone 1 uses `generate()` with Inspect's exact scorer for one copied TTM value. Milestone 2 retains `generate()` but adds a custom deterministic scorer that parses JSON and reports format, schema, per-field, and aggregate diagnostics. Both tasks construct three in-memory samples from frozen AAPL, MSFT, and GOOG income-statement text files.

The existing statements identify no unit in their rendered table, although their values represent thousands of dollars. They also contain the periods and competing EBITDA rows needed for the first five robustness tasks. Transcript availability, reporting-period selection, representation, and size remain unknown until DefeatBeta data is acquired and inspected.

## Goals / Non-Goals

**Goals:**

- Preserve `generate()` as the solver so each task teaches prompt, dataset, target, and scorer design rather than solver orchestration.
- Give every complication its own module and task, with only one principal difficulty added at a time.
- Make deterministic scorers expose enough independent diagnostics to distinguish formatting, schema, selection, null-handling, and value errors.
- Keep labels embedded and manually auditable at the current three-sample scale.
- Make transcript acquisition a visible checkpoint before committing to labels or context-size assumptions.

**Non-Goals:**

- Adding calculators, model tools, agents, or tool-trajectory scoring.
- Combining the six complications into a single composite robustness score.
- Changing the milestone 1 or milestone 2 prompt, fixtures, targets, or scoring behavior.
- Automatically deriving reference labels from the documents at eval runtime.
- Truncating transcripts or introducing retrieval before fixture sizes and local-model context limits have been observed.

## Decisions

### 1. Use six sequential modules with one public task each

Use ordered milestone 3 module names, one for each complication, rather than placing several tasks in one large module. Each module will follow the existing pattern: constants for prompt and labels, a task factory, `generate()`, and the smallest suitable scorer.

This makes the implementation order and Inspect discovery commands obvious and permits stopping after any task for a learning review. A shared utility module is intentionally deferred; small duplication is preferable until repeated scorer behavior is understood. If duplication becomes distracting after several tasks, a later refactor can extract helpers without changing task contracts.

### 2. Represent normalized values as exact decimal quantities

The prompt will state that displayed statement amounts are in thousands of dollars and request values in billions of dollars. Conversion therefore divides the displayed quantity by `1,000,000`. Targets will encode the exact converted decimal values.

Scorers will parse plain numeric output and JSON numeric tokens using decimal arithmetic, then compare mathematical decimal equality. This accepts insignificant trailing zeros but rejects rounding. Binary floating-point conversion is unsuitable because it can introduce representation differences unrelated to model behavior.

For the structured task, schema validation will independently require exactly three keys and numeric JSON values. Booleans must not count as numbers even though Python treats `bool` as an `int` subtype.

Alternative considered: require a fixed three-decimal textual format. That would conflate numeric conversion with formatting and incorrectly reject values such as `128.93` for `128.930`.

### 3. Preserve displayed strings when testing period selection

The multiple-period task will use the date strings as exact JSON keys and copied statement values as JSON strings. It will not normalize units. Its scorer will follow milestone 2's diagnostic shape: JSON validity, exact schema validity, one diagnostic per date, and aggregate period accuracy.

This isolates column selection from arithmetic. Using a list was considered, but date-keyed objects make a transposition failure directly attributable and do not rely on array ordering.

### 4. Extend the period schema with typed nulls for missingness

The missing-value task will retain the date-keyed object but use `null` targets for cells displayed as `*`. Present values remain exact strings. The chosen dates create different missingness patterns across the three fixtures, including mixed present/missing objects.

Schema validation will require each key to have the type implied by its reference value. A string such as `"null"`, `"N/A"`, or `"*"` will not satisfy a missing target. Field scoring remains independent of whole-object schema compliance.

### 5. Test the exact EBITDA label without warning about the distractor

The prompt will identify the requested row as `EBITDA` but will not call attention to `Normalized EBITDA`. Calling out the distractor would reduce the intended ambiguity. Exact string scoring is sufficient because this task tests row selection, not numeric normalization.

AAPL's matching TTM values cannot establish which row the model selected, so per-ticker analysis must treat it as a control. MSFT and GOOG provide discriminating samples. The dataset remains balanced across the same three companies for comparability.

### 6. Separate transcript acquisition, inspection, and eval authoring

First, extend or add a small acquisition script that calls the available DefeatBeta transcript API for explicitly selected ticker/period pairs and saves readable text fixtures with auditable metadata. The acquisition step must report missing data rather than save empty placeholders.

Second, inspect the three fixtures for:

- the selected period and whether all documents are comparable;
- an explicitly stated quarterly revenue value and its wording/units;
- prepared-remarks and Q&A structure;
- character/token size relative to the intended local models' context limits; and
- artifacts introduced by the source representation.

Only then finalize targets and author the transcript eval. The initial contract is exact extraction of explicitly reported quarterly revenue from each complete saved transcript. If any fixture lacks a comparable value or cannot reasonably fit, stop and revise the planning artifacts rather than silently switching metrics, calculating revenue, or truncating inputs.

Alternative considered: request TTM revenue. A single transcript generally reports one quarter, so TTM would add aggregation or external knowledge and no longer isolate document representation.

### 7. Add focused deterministic scorer tests before model runs

Introduce a small test structure for pure scoring functions. Cover valid responses, trailing-zero equivalence, rounding rejection, surrounding prose, invalid JSON, extra/missing keys, JSON strings where numbers are required, booleans, partial field success, date transposition, and `null` versus `"null"`.

Inspect task discovery and a lightweight dataset/task inspection should supplement unit tests. Full model runs remain manual because they depend on Ollama and model availability.

### 8. Document repeated runs without embedding generation policy in the tasks

README commands will show task discovery, both baseline models, relevant diagnostics, and Inspect's repeated-run or epoch option. The task definitions will not silently change temperature or other generation settings; comparisons should use the same explicit CLI settings and record them in logs.

## Risks / Trade-offs

- **[The prompt supplies unit metadata absent from the fixture]** -> State the source unit explicitly and record it in sample metadata; this task measures conversion given known units, not unit inference.
- **[Strict decimal equality exposes arithmetic mistakes but gives no near-credit]** -> Preserve the model's raw answer and report field-level results; approximate scoring is deliberately outside this milestone.
- **[Small datasets produce weak aggregate statistics]** -> Treat scores as diagnostics, inspect every sample, and use epochs to study nondeterminism rather than claiming broad model quality.
- **[AAPL cannot discriminate EBITDA from Normalized EBITDA at TTM]** -> Keep AAPL as a documented control and interpret MSFT/GOOG individually.
- **[Transcript API shape or availability differs from expectations]** -> Inspect the installed API and acquired outputs first, report unavailable inputs explicitly, and pause before eval authoring if the spec cannot be met.
- **[A full transcript exceeds a local model's context limit]** -> Measure fixture size before implementation; revise the task design explicitly rather than silently truncating evidence.
- **[Separate modules duplicate scorer code]** -> Accept limited duplication during the learning progression and consider extraction only after behavior is established by tests.

## Migration Plan

Add the six tasks in order without modifying existing modules. After each task, run its scorer tests and Inspect discovery checks, update README commands, and optionally run both local models before proceeding. Transcript fixtures are additive and acquired once. Rollback consists of removing the new task or fixture set; existing milestone behavior remains unaffected.
