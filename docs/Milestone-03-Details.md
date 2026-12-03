# Milestone 3: Extraction Robustness Details

For local setup and repeat runs, see [Running evals](Running-Evals.md).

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

### Run the eval

Run the focused deterministic scorer tests, then confirm Inspect discovers the
unit-normalization task:

```console
uv run pytest tests/test_milestone_03a_unit_normalization.py
uv run inspect list tasks src/inspect_finance_evals/evals/milestone_03a_unit_normalization.py
```

Run the same milestone 3A task against each baseline model:

```console
uv run inspect eval src/inspect_finance_evals/evals/milestone_03a_unit_normalization.py@unit_normalization --model ollama/gemma4:e2b --max-samples 1 --max-connections 1
uv run inspect eval src/inspect_finance_evals/evals/milestone_03a_unit_normalization.py@unit_normalization --model ollama/qwen3.5:4b --max-samples 1 --max-connections 1
```

The prompt identifies the source values as thousands of dollars and asks for
TTM Total Revenue in billions. The scorer parses the complete trimmed response
as a decimal and compares it using exact decimal arithmetic. Insignificant
trailing zeros are accepted, but rounding, surrounding prose, units, currency
symbols, and other non-numeric output are rejected.

After a run, use `inspect log list` and `inspect view`. Review the aggregate
`accuracy` score and each AAPL, MSFT, and GOOG sample's raw output, target,
score, and metadata to audit the source value and conversion.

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

### Run the eval

Run the structured decimal scorer tests, then confirm Inspect discovers the
task:

```console
uv run pytest tests/test_milestone_03b_structured_unit_normalization.py
uv run inspect list tasks src/inspect_finance_evals/evals/milestone_03b_structured_unit_normalization.py
```

Run the same milestone 3B task against each baseline model:

```console
uv run inspect eval src/inspect_finance_evals/evals/milestone_03b_structured_unit_normalization.py@structured_unit_normalization --model ollama/gemma4:e2b --max-samples 1 --max-connections 1
uv run inspect eval src/inspect_finance_evals/evals/milestone_03b_structured_unit_normalization.py@structured_unit_normalization --model ollama/qwen3.5:4b --max-samples 1 --max-connections 1
```

The prompt asks for TTM Total Revenue, Operating Income, and Net Income Common
Stockholders as JSON numbers in billions. It states that the source statement
is in thousands and includes a short thousands-to-billions example. The scorer
reports independent `json_valid`, `schema_valid`, `total_revenue`,
`operating_income`, `net_income`, and `field_accuracy` diagnostics. Field
values use exact decimal comparison: insignificant trailing zeros are accepted,
rounding is rejected, and correct fields retain credit even when the whole
object violates the schema.

After a run, use `inspect log list` and `inspect view` to review every
diagnostic, raw response, exact target, and the source-value metadata for each
ticker.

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

### Run the eval

Run the date-keyed exact-string scorer and frozen-reference tests, then confirm
Inspect discovers the task:

```console
uv run pytest tests/test_milestone_03c_multiple_reporting_periods.py
uv run inspect list tasks src/inspect_finance_evals/evals/milestone_03c_multiple_reporting_periods.py
```

Run the same milestone 3C task against each baseline model:

```console
uv run inspect eval src/inspect_finance_evals/evals/milestone_03c_multiple_reporting_periods.py@multiple_reporting_periods --model ollama/gemma4:e2b --max-samples 1 --max-connections 1
uv run inspect eval src/inspect_finance_evals/evals/milestone_03c_multiple_reporting_periods.py@multiple_reporting_periods --model ollama/qwen3.5:4b --max-samples 1 --max-connections 1
```

The prompt requests Total Revenue for `2026-06-30`, `2026-03-31`, and
`2025-12-31`. The response must be a bare JSON object with exactly those dates
as keys and their displayed values copied exactly as strings, including commas.
Values are not unit-normalized, and substituting the TTM value is incorrect.

The scorer reports independent `json_valid`, `schema_valid`, `2026-06-30`,
`2026-03-31`, `2025-12-31`, and `period_accuracy` diagnostics. A correct date
retains credit even if another date is missing, transposed, or incorrect, or an
extra key makes the complete schema invalid. After a run, use
`uv run inspect log list` and `uv run inspect view` to inspect these diagnostics,
the raw date-keyed response, exact target, and requested-period metadata for
each ticker.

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

### Run the eval

Run the typed missing-value scorer and frozen-reference tests, then confirm
Inspect discovers the task:

```console
uv run pytest tests/test_milestone_03d_explicit_missing_values.py
uv run inspect list tasks src/inspect_finance_evals/evals/milestone_03d_explicit_missing_values.py
```

Run the same milestone 3D task against each baseline model:

```console
uv run inspect eval src/inspect_finance_evals/evals/milestone_03d_explicit_missing_values.py@explicit_missing_values --model ollama/gemma4:e2b --max-samples 1 --max-connections 1
uv run inspect eval src/inspect_finance_evals/evals/milestone_03d_explicit_missing_values.py@explicit_missing_values --model ollama/qwen3.5:4b --max-samples 1 --max-connections 1
```

The prompt requests Total Revenue for `2023-03-31`, `2022-12-31`, and
`2022-09-30`. Present values must be copied exactly as JSON strings, while a
cell displayed as `*` must be represented by the JSON value `null`. The strings
`"null"`, `"N/A"`, and `"*"` are not substitutes for true null. The fixtures
deliberately progress from three missing AAPL values to two for MSFT and one for
GOOG.

The scorer reports independent `json_valid`, `schema_valid`, `2023-03-31`,
`2022-12-31`, `2022-09-30`, and `period_accuracy` diagnostics. Schema validity
requires each date's value to have the type implied by that ticker's target;
per-date credit remains independent, so correct present and missing fields are
preserved in a mixed response. After a run, use `uv run inspect log list` and
`uv run inspect view` to inspect these diagnostics, the raw response, exact
target, and missing-period metadata for each ticker.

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

### Run the eval

Run the frozen-row checks, then confirm Inspect discovers the similar-line-item
task:

```console
uv run pytest tests/test_milestone_03e_similar_line_items.py
uv run inspect list tasks src/inspect_finance_evals/evals/milestone_03e_similar_line_items.py
```

Run the same milestone 3E task against each baseline model:

```console
uv run inspect eval src/inspect_finance_evals/evals/milestone_03e_similar_line_items.py@similar_line_items --model ollama/gemma4:e2b --max-samples 1 --max-connections 1
uv run inspect eval src/inspect_finance_evals/evals/milestone_03e_similar_line_items.py@similar_line_items --model ollama/qwen3.5:4b --max-samples 1 --max-connections 1
```

The prompt asks for the TTM value from the row labeled exactly `EBITDA`, and
the exact scorer accepts only that copied string. Interpret MSFT and GOOG
per-sample results separately: their EBITDA and Normalized EBITDA values differ,
so they reveal whether the requested row was selected. AAPL's two TTM values
are identical, so its sample is a non-discriminating control and a correct AAPL
answer alone is not evidence that the model distinguished the labels.

After a run, use `uv run inspect log list` and `uv run inspect view` to review
each ticker's raw response, target, exact score, and `is_discriminating`
metadata rather than relying only on aggregate accuracy.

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

### Run the eval

Transcript acquisition is a one-time, networked operation, separate from eval
execution:

```console
uv run python scripts/acquire_earnings_call_transcripts.py
```

The script requests the hardcoded AAPL FY2026 Q3, MSFT FY2026 Q4, and GOOG
FY2026 Q2 calls from DefeatBeta. These differently labeled fiscal periods all
cover the quarter ending in June 2026. It saves one readable, complete fixture
per ticker under `data/earnings_call_transcripts/`, or reports an unavailable
selection without creating a placeholder. Do not run acquisition as part of an
eval; milestone 3F reads only the saved files and makes no DefeatBeta calls.

The fixture checkpoint is recorded in
`data/earnings_call_transcripts/INSPECTION.md`. The complete AAPL, MSFT, and
GOOG transcripts are 50,589, 59,810, and 54,938 characters respectively. Each
contains prepared remarks followed by analyst Q&A, as well as competing annual,
segment, product, prior-period, and forward-looking revenue figures. Their
manually verified consolidated quarterly-revenue targets and source locations
are:

| Ticker | Exact target | Source location |
| --- | --- | --- |
| AAPL | `$109.4 billion` | paragraph 3, Tim Cook |
| MSFT | `$90 billion` | paragraph 23, Amy Hood |
| GOOG | `$119.8 billion` | paragraph 25, Anat Ashkenazi |

All three fixtures fit the configured context windows reported during
inspection (131,072 tokens for `gemma4:e2b` and 262,144 for `qwen3.5:4b`), so
the task supplies each complete transcript without truncation or retrieval.
Model context configuration can change; confirm the installed model's context
window before running if its configuration differs from the inspected setup.

Run the exact-value scorer and fixture checks, then confirm Inspect discovers
the transcript task:

```console
uv run pytest tests/test_milestone_03f_transcript_extraction.py
uv run inspect list tasks src/inspect_finance_evals/evals/milestone_03f_transcript_extraction.py
```

Run the same local-fixture task against each baseline model:

```console
uv run inspect eval src/inspect_finance_evals/evals/milestone_03f_transcript_extraction.py@transcript_extraction --model ollama/gemma4:e2b --max-samples 1 --max-connections 1
uv run inspect eval src/inspect_finance_evals/evals/milestone_03f_transcript_extraction.py@transcript_extraction --model ollama/qwen3.5:4b --max-samples 1 --max-connections 1
```

The prompt asks for consolidated quarterly revenue exactly as stated. The
scorer permits surrounding whitespace only: currency symbols, decimals, and
units must match, while normalized values, alternate unit formatting, labels,
and explanations fail. After a run, use `uv run inspect log list` and
`uv run inspect view` to review AAPL, MSFT, and GOOG separately. Inspect each
raw response, exact score, and the `source_file`, `source_paragraph`,
`source_speaker`, and `source_quote` metadata; the transcripts contain enough
revenue distractors that aggregate accuracy alone does not explain a failure.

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

