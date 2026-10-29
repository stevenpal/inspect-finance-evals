# Milestone 3: Extraction Robustness Details

## Purpose

Milestone 3 extends the controlled extraction tasks from milestones 1 and 2 by introducing one complication at a time. Each sub-milestone is a separate Inspect task so it can be implemented, studied, and run independently before moving to the next one.

The sequence is designed to keep failures attributable. A model should not have to solve unit conversion, period selection, missing-value handling, and ambiguous labels simultaneously before we understand how it performs on each skill in isolation.

```text
Milestone 3
|
+-- 3A Single-value unit normalization
+-- 3B Structured multi-value unit normalization
+-- 3C Multiple reporting periods
+-- 3D Missing values across reporting periods
+-- 3E Similar financial line-item names
+-- 3F Earnings-call transcript extraction
```

## Common Constraints

Every sub-milestone uses the same general experimental discipline:

- Use one sample each for AAPL, MSFT, and GOOG.
- Keep acquisition separate from eval execution.
- Run evals exclusively from frozen local fixtures.
- Continue using Inspect's `generate()` solver so the new learning is concentrated in dataset, prompt, target, and scorer design.
- Use deterministic scoring and preserve raw outputs for diagnosis.
- Keep each task independently discoverable and runnable.
- Compare the same local models with unchanged inputs, prompts, targets, scorers, and generation settings.
- Review individual samples in addition to aggregate scores.
- Use repeated runs or epochs to observe nondeterminism.

The first five tasks reuse the frozen quarterly income statements in `data/income_statements/`. Sub-milestone 3F introduces a new set of frozen earnings-call transcript fixtures.

## 3A: Single-Value Unit Normalization

### What changes

This task begins with the same basic retrieval problem as milestone 1: extract TTM Total Revenue. The new complication is converting the displayed statement value into billions of dollars.

The prompt will explicitly state that the income-statement figures are expressed in thousands of dollars. The model will return only a bare decimal number representing billions of dollars.

For example:

```text
Displayed value: 466,823,000
Source unit:     thousands of dollars
Dollar value:   466,823,000,000
Expected output: 466.823
```

### Output and scoring

The scorer will parse the complete trimmed response as a decimal number and compare it with the exact expected decimal value.

- Insignificant trailing zeros are allowed: `128.930` and `128.93` are equivalent.
- Rounding is not allowed: `128.9` is not equivalent to `128.930`.
- Labels, units, currency symbols, and explanations make the response invalid.
- Decimal arithmetic is used so binary floating-point behavior does not affect scoring.

### What this isolates

- Selecting the correct row and TTM column
- Understanding the supplied source unit
- Performing a simple unit conversion
- Following a strict numeric response contract

## 3B: Structured Multi-Value Unit Normalization

### What changes

This task applies the same normalization rule to a structured response derived from milestone 2. The model will extract these TTM rows:

- Total Revenue
- Operating Income
- Net Income Common Stockholders

Diluted EPS is intentionally omitted because it is not expressed in thousands of dollars and would introduce a separate mixed-unit rule.

### Output and scoring

The response will be a bare JSON object containing exactly these keys:

```json
{
  "total_revenue": 466.823,
  "operating_income": 154.859,
  "net_income": 128.93
}
```

The values must be JSON numbers representing billions of dollars. Numeric strings do not satisfy the schema.

The custom scorer will report independent diagnostics for:

- JSON validity
- Exact schema compliance
- Total Revenue correctness
- Operating Income correctness
- Net Income correctness
- Aggregate field accuracy

Field correctness remains independent of schema correctness. For example, a parseable object with an extra key can fail schema compliance while still receiving credit for correctly valued required fields.

### What this isolates

- Applying the same conversion to multiple values
- Returning JSON numbers rather than copied strings
- Distinguishing semantic field accuracy from structured-output compliance
- Diagnosing partial success

## 3C: Multiple Reporting Periods

### What changes

This task removes arithmetic and focuses on selecting the correct columns among many similar reporting periods. The model will extract Total Revenue for:

- `2026-06-30`
- `2026-03-31`
- `2025-12-31`

The TTM column remains present as a plausible distractor.

### Output and scoring

The response will be a bare JSON object keyed by ISO date. Values will be strings copied exactly from the statement:

```json
{
  "2026-06-30": "109,417,000",
  "2026-03-31": "111,184,000",
  "2025-12-31": "143,756,000"
}
```

No unit normalization is performed. This keeps period selection as the only principal new difficulty.

The scorer will report JSON validity, schema compliance, one result per requested date, and aggregate period accuracy. Date-keyed objects make transposed values and substituted TTM values directly visible.

### What this isolates

- Selecting several explicit date columns
- Avoiding the nearby TTM value
- Preserving the association between a date and its value
- Measuring partial period-selection success

## 3D: Explicit Missing Values

### What changes

This task extends the date-keyed response from 3C with missing cells. It asks for Total Revenue at:

- `2023-03-31`
- `2022-12-31`
- `2022-09-30`

These dates create a useful difficulty ladder in the existing fixtures:

| Ticker | Missing requested values |
|---|---:|
| AAPL | 3 |
| MSFT | 2 |
| GOOG | 1 |

This means the dataset includes completely missing and mixed present/missing responses while keeping the requested dates identical across companies.

### Output and scoring

A displayed numeric value remains an exact JSON string. A cell displayed as `*` must be represented by JSON `null`:

```json
{
  "2023-03-31": null,
  "2022-12-31": null,
  "2022-09-30": "50,122,000"
}
```

The string `"null"`, `"N/A"`, or `"*"` is not equivalent to JSON `null`.

The scorer will retain the format, schema, per-date, and aggregate diagnostics from 3C while validating each field against its expected type.

### What this isolates

- Recognizing that `*` means no numeric value is available
- Returning an explicit machine-readable absence
- Mixing strings and nulls within one structured response
- Avoiding fabrication when the requested data is missing

## 3E: Similar Financial Line-Item Names

### What changes

This task asks for the TTM value from the row labeled exactly `EBITDA`. Each statement also contains a `Normalized EBITDA` row.

The prompt will request `EBITDA` without warning the model about the competing row. Calling attention to the distractor would reduce the ambiguity the task is intended to measure.

### Output and scoring

The model will return only the EBITDA value exactly as displayed. Exact string scoring is appropriate because this task tests row selection rather than unit conversion.

MSFT and GOOG have different TTM values for EBITDA and Normalized EBITDA, so they reveal which row was selected. AAPL has the same TTM value in both rows. AAPL remains useful as a control, but a correct AAPL answer does not prove that the model distinguished the labels.

Results should therefore be reviewed per ticker rather than interpreted only through aggregate accuracy.

### What this isolates

- Matching the complete requested row label
- Resisting a semantically related line-item distractor
- Recognizing when a fixture cannot discriminate between two retrieval paths
- Interpreting aggregate and per-sample results carefully

## 3F: Earnings-Call Transcript Extraction

### What changes

This task changes the document representation from a tabular income statement to an earnings-call transcript. It requires new frozen fixtures for AAPL, MSFT, and GOOG.

The initial task contract is to extract an explicitly reported quarterly revenue value exactly as stated in each transcript. TTM revenue is not requested because deriving it from a single quarterly transcript would introduce aggregation or outside information in addition to the representation change.

### Acquisition and validation checkpoint

Transcript behavior cannot be finalized until the source data is acquired. A one-time DefeatBeta acquisition operation will select explicit ticker and reporting-period inputs and save readable static files under `data/earnings_call_transcripts/`.

Before the eval is implemented, the three fixtures will be inspected for:

- Transcript availability and reporting period
- Comparable, explicitly stated quarterly revenue
- The exact wording and units used for revenue
- Prepared remarks and Q&A structure
- Character or token size relative to local-model context limits
- Formatting or representation artifacts introduced by the source

If any transcript lacks a comparable quarterly revenue value or cannot reasonably fit the intended context window, implementation pauses. The task and OpenSpec artifacts will be revised from the observed evidence rather than silently changing metrics, calculating missing values, or truncating the source.

### Output and scoring

If the validation checkpoint passes, each sample will contain the complete saved transcript and ask for the quarterly revenue exactly as reported. The expected value will be manually verified and stored with auditable ticker and period metadata.

The eval itself will never contact DefeatBeta. Exact scoring will distinguish extraction success from extra explanation or altered formatting.

### What this isolates

- Extracting a fact from narrative rather than tabular text
- Handling a substantially longer and less regular document
- Identifying a reported metric amid prepared remarks and discussion
- Evaluating whether full-document context is practical for the local models

## Implementation Sequence

Each sub-milestone should be completed before the next begins:

1. Add deterministic scorer tests for the new response contract.
2. Implement the three-sample Inspect task using `generate()`.
3. Verify task discovery and reference labels.
4. Document how to run both baseline models and inspect diagnostics.
5. Run the task, review individual failures, and discuss what the solver and scorer reveal.
6. Move to the next sub-milestone only after the current one is understood.

This sequence leaves a runnable baseline at every step and makes it possible to pause after any sub-milestone without leaving the earlier work dependent on unfinished later tasks.

## Planned Models and Experiment Review

The initial comparisons continue to use:

- `ollama/gemma4:e2b`
- `ollama/qwen3.5:4b`

For each task, record or hold constant the fixture and label versions, model tag, prompt and eval code, generation settings, number of epochs, and sample order. Inspect both aggregate diagnostics and the raw output for every sample. Repeated runs are especially useful when a model sometimes follows a strict output contract and sometimes adds explanations or selects a nearby value.

## Related Planning Artifacts

- The overall progression is described in `docs/Learning-Progression-Plan.md`.
- The implementation-ready OpenSpec change is `add-extraction-robustness-evals` under `openspec/changes/`.

