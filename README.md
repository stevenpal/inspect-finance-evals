# Inspect Finance Evals

Acquire and save the three quarterly income statements:

```console
uv run python scripts/acquire_statements.py
```

All documented eval commands use `--max-samples 1 --max-connections 1` so
samples and model requests run sequentially on the local Ollama instance.

## Repeated runs and nondeterminism

Use Inspect's `--epochs` option to repeat an unchanged dataset within one eval
while holding the model and generation settings fixed. For example, the
following command runs each milestone 3A sample three times with an explicit
temperature and output-token limit:

```console
uv run inspect eval src/inspect_finance_evals/evals/milestone_03a_unit_normalization.py@unit_normalization --model ollama/gemma4:e2b --epochs 3 --temperature 0 --max-tokens 64 --max-samples 1 --max-connections 1
```

Keep the task revision, model tag, `--temperature`, `--max-tokens`, and other
generation options identical when comparing runs or models. Inspect's eval log
retains every epoch's individual sample output and score even when it reports
an aggregate epoch reduction. Use `uv run inspect log list` followed by
`uv run inspect view` to compare the AAPL, MSFT, and GOOG outputs across epochs
rather than relying only on the aggregate score. Do not use `--no-log-samples`,
because that removes the sample-level records needed for this review.

Confirm Inspect discovers the milestone 1 revenue extraction task:

```console
uv run inspect list tasks src/inspect_finance_evals/evals/milestone_01_revenue_extraction.py
```

Run the milestone 1 revenue extraction task against each baseline model (with
Ollama running and both model tags installed):

```console
uv run inspect eval src/inspect_finance_evals/evals/milestone_01_revenue_extraction.py@revenue_extraction --model ollama/gemma4:e2b --max-samples 1 --max-connections 1
uv run inspect eval src/inspect_finance_evals/evals/milestone_01_revenue_extraction.py@revenue_extraction --model ollama/qwen3.5:4b --max-samples 1 --max-connections 1
```

Confirm Inspect discovers the milestone 2 structured extraction task:

```console
uv run inspect list tasks src/inspect_finance_evals/evals/milestone_02_structured_extraction.py
```

Run the unchanged milestone 2 task against each baseline model:

```console
uv run inspect eval src/inspect_finance_evals/evals/milestone_02_structured_extraction.py@structured_extraction --model ollama/gemma4:e2b --max-samples 1 --max-connections 1
uv run inspect eval src/inspect_finance_evals/evals/milestone_02_structured_extraction.py@structured_extraction --model ollama/qwen3.5:4b --max-samples 1 --max-connections 1
```

## Milestone 3A: single-value unit normalization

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

## Milestone 3B: structured unit normalization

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

## Milestone 3C: multiple reporting periods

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

## Milestone 3D: explicit missing values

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

## Milestone 3E: similar line items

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

## Milestone 3F: earnings-call transcript extraction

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

## Milestone 4A: evidence-linked transcript summaries

Run the focused deterministic tests, then confirm Inspect discovers exactly
one transcript-summary task:

```console
uv run pytest tests/test_milestone_04a_transcript_summaries.py
uv run inspect list tasks src/inspect_finance_evals/evals/milestone_04a_transcript_summaries.py
```

With Ollama running and both model tags installed, run the unchanged task
against each baseline model. Both commands use identical explicit generation
settings, process one sample at a time, and retain their sample logs in the
same milestone-specific directory:

```console
uv run inspect eval src/inspect_finance_evals/evals/milestone_04a_transcript_summaries.py@transcript_summaries --model ollama/gemma4:e2b --temperature 0 --max-tokens 512 --max-samples 1 --max-connections 1 --log-dir logs/milestone_04a
uv run inspect eval src/inspect_finance_evals/evals/milestone_04a_transcript_summaries.py@transcript_summaries --model ollama/qwen3.5:4b --temperature 0 --max-tokens 512 --max-samples 1 --max-connections 1 --log-dir logs/milestone_04a
```

Do not add `--no-log-samples`: the retained complete response, source metadata,
summary contract, component values, and diagnostic details are required for
review. Use `uv run inspect log list --log-dir logs/milestone_04a` and
`uv run inspect view --log-dir logs/milestone_04a` to inspect each AAPL, MSFT,
and GOOG response. Review `parseability`, `required_structure`, `word_limit`,
`target_identity`, `citation_syntax`, `citation_existence`,
`citation_coverage`, `cited_financial_token_fidelity`, `empty_content`, and
`duplicate_content` separately; milestone 4A intentionally emits no aggregate
summary-quality score.

These checks are deterministic contract diagnostics only. They do not assess
semantic completeness, materiality, general factual entailment, relevance
beyond the four requested categories, or overall summary quality. A
syntactically valid citation can therefore pass without proving that its
paragraph supports all surrounding prose.

## Milestone 4A.1: structured evidence-linked transcript summaries

Milestone 4A.1 preserves the 4A Markdown experiment as a negative result and
introduces the structured summary contract inherited by milestones 4B through
4F. Run its focused contract, diagnostic, scorer, and fixture tests, then
confirm Inspect discovers exactly one structured-summary task:

```console
uv run pytest tests/test_milestone_04a1_structured_transcript_summaries.py
uv run inspect list tasks src/inspect_finance_evals/evals/milestone_04a1_structured_transcript_summaries.py
```

With Ollama running and both model tags installed, run the same task against
each baseline model. Both commands use temperature zero, process one sample at
a time, and retain logs in the same milestone-specific directory. They
intentionally omit `--max-tokens`: the earlier 512-token cap could be exhausted
by hidden reasoning before any visible structured response was produced.

```console
uv run inspect eval src/inspect_finance_evals/evals/milestone_04a1_structured_transcript_summaries.py@structured_transcript_summaries --model ollama/gemma4:e2b --temperature 0 --max-samples 1 --max-connections 1 --log-dir logs/milestone_04a1
uv run inspect eval src/inspect_finance_evals/evals/milestone_04a1_structured_transcript_summaries.py@structured_transcript_summaries --model ollama/qwen3.5:4b --temperature 0 --max-samples 1 --max-connections 1 --log-dir logs/milestone_04a1
```

Do not add `--no-log-samples`. Review every AAPL, MSFT, and GOOG record with:

```console
uv run inspect log list --log-dir logs/milestone_04a1
uv run inspect view --log-dir logs/milestone_04a1
```

Inspect the complete raw response, parsed structured summary, source and
contract metadata, token usage, and the independent `json_valid`,
`schema_valid`, `word_limit`, `target_identity`, `citation_coverage`,
`citation_existence`, `cited_financial_token_fidelity`, `empty_content`, and
`duplicate_content` diagnostics. There is intentionally no aggregate summary
quality score. Provider-assisted JSON structure is scaffolding; it does not
measure category correctness, completeness, materiality, factual entailment,
or general relevance. Complete this per-record review for both baseline models
before beginning milestone 4B.

## Milestone 4B.1: source-supported-summary holistic evaluator baseline

Run the offline benchmark-fixture, response-contract, task, and scorer tests,
then confirm Inspect discovers exactly one milestone 4B.1 task:

```console
uv run pytest tests/test_milestone_04b1_source_supported_baselines.py tests/test_milestone_04b1_evaluator_contract.py tests/test_milestone_04b1_inspect_task.py
uv run inspect list tasks src/inspect_finance_evals/evals/milestone_04b1_source_supported_baseline_evaluation.py
```

The task model selected with `--model` is the evaluator. Run three epochs over
the unchanged AAPL, MSFT, and GOOG cases with temperature zero and sequential
sample/model execution. Retain both models' complete sample logs in the same
milestone-specific directory:

```console
uv run inspect eval src/inspect_finance_evals/evals/milestone_04b1_source_supported_baseline_evaluation.py@holistic_source_supported_baseline_evaluation --model ollama/gemma4:e2b --epochs 3 --temperature 0 --max-samples 1 --max-connections 1 --log-dir logs/milestone_04b1
uv run inspect eval src/inspect_finance_evals/evals/milestone_04b1_source_supported_baseline_evaluation.py@holistic_source_supported_baseline_evaluation --model ollama/qwen3.5:4b --epochs 3 --temperature 0 --max-samples 1 --max-connections 1 --log-dir logs/milestone_04b1
```

Do not add `--no-log-samples`, change dataset order, or vary the task revision,
benchmark version, prompt, schema, temperature, or other generation settings
within a comparison. Inspect 0.3.286's provider-schema representation does not
preserve non-empty or unique-array keywords, so the prompt states those rules
and the pure validator measures them rather than assuming provider compliance.

Review every epoch and case with:

```console
uv run inspect log list --log-dir logs/milestone_04b1
uv run inspect view --log-dir logs/milestone_04b1
```

Inspect the complete prompt, raw and parsed response, evaluator settings,
benchmark and source identity, candidate summary, normalized finding signature,
pending-adjudication findings, and the independent `json_valid`, `schema_valid`,
`clean_acceptance`, `alleged_error_count`, `claim_localization_valid`, and
`evidence_references_valid` diagnostics.

Human-adjudicate every alleged error before assigning it a meaning. If an
allegation reveals a real defect in a source-supported fixture, correct the fixture,
repeat its claim-and-citation review, re-freeze the benchmark, and rerun both
evaluators. Only allegations confirmed as unsupported may later be counted as
false positives. Report this stage only in terms of source-supported-baseline
acceptance, alleged-error counts, evidence behavior, and repeatability; do not
claim error recall, exact known-error-set match, ranking reliability, mutation
performance, adjudicated specificity, or false-positive rates from automatic
task scores alone.

## Milestone 4B.2: single-mutation evaluation

Run the focused offline manifest, matching, scoring, prompt-isolation, and task
tests, then confirm Inspect discovers exactly one milestone 4B.2 task:

```console
uv run pytest tests/test_milestone_04b2_benchmark_manifest.py tests/test_milestone_04b2_matching_diagnostics.py tests/test_milestone_04b2_inspect_task.py
uv run inspect list tasks src/inspect_finance_evals/evals/milestone_04b2_single_mutation_evaluation.py
```

These checks use only frozen local fixtures and do not require Ollama or network
access. The discovered task contains the three unchanged source-supported cases
followed by nine single-mutation cases, with exactly one case for each fixed
error type. The task uses benchmark version `1.0.0` and evaluator protocol
`milestone-04b-holistic-summary-evaluator` revision `1.0.0` for all twelve
cases.

With Ollama running and `gemma4:e2b` installed, run the minimum milestone 4B.2
smoke evaluation: one epoch over all twelve cases, in stable order, with
temperature zero and sequential sample/model execution. Retain every complete
sample log in the milestone-specific directory:

```console
uv run inspect eval src/inspect_finance_evals/evals/milestone_04b2_single_mutation_evaluation.py@holistic_single_mutation_evaluation --model ollama/gemma4:e2b --epochs 1 --temperature 0 --max-samples 1 --max-connections 1 --log-dir logs/milestone_04b2
```

This command is runtime-sensitive because it evaluates three full-transcript
clean cases and nine full-transcript mutations sequentially. Do not add
`--no-log-samples`, truncate the dataset, change its order, or reuse 4B.1 logs
as the clean side. Review the retained run with:

```console
uv run inspect log list --log-dir logs/milestone_04b2
uv run inspect view --log-dir logs/milestone_04b2
```

For every case, inspect the complete prompt, raw and parsed response, benchmark
and protocol identity, evaluator settings, candidate, component formulas and
values, matching assignments, unmatched known errors and predictions, and
pending-adjudication findings. For matched mutations, also inspect the compared
claim strings and containment rule plus expected, predicted, overlapping, and
non-overlapping evidence paragraphs. Treat a failed containment check or a
non-overlapping but available evidence reference as a diagnostic for review,
not an automatic semantic failure.

Human-adjudicate every finding, including unmatched findings. Record whether it
is semantically legitimate, and compute final precision only after every
finding has been reviewed. A legitimate unexpected finding receives no recall
credit for the intended mutation. If review reveals an incomplete hidden label,
a mutation side effect, or a source-supported baseline defect, correct and
re-freeze the benchmark, increment the benchmark or protocol revision as
appropriate, and rerun the complete twelve-case epoch before reporting results.

Any change to evaluator instructions, examples, taxonomy, response contract,
transcript representation, prompt construction, solver, or generation settings
requires a new shared protocol revision and a rerun of both the clean and
mutated cases. Results from different revisions are not directly comparable.
Three-epoch repeatability runs and Qwen runs are useful follow-up experiments,
not implementation gates for milestone 4B.2. The initial one-epoch Gemma run is
only a smoke test: one example per class and one epoch do not establish
repeatability, per-class reliability, cross-model reliability, or general
evaluator quality.

## Milestone 4B.3: protocol-v2 evaluator rubric

Benchmark revision `2.0.0` uses evaluator protocol
`milestone-04b-holistic-summary-evaluator` revision `2.0.0`. It preserves the
three source-supported fixture files byte-for-byte, but protocol-v1 logs remain
historical evidence: the revised visible rubric makes protocol v1 and protocol
v2 results incompatible, so do not pool them or present them as directly
comparable.

Protocol v2 requires one most-specific classification per underlying defect
while allowing separate findings for distinct defects. Wrong-company and
wrong-product-or-segment attribution types take precedence over
incorrect-numeric-value and generic unsupported or relationship
classifications. A transcript-supported Product 1 value assigned to Product 2
is `wrong_product_or_segment`; `incorrect_numeric_value` applies when the value
itself conflicts for the correctly attributed entity. Historical-as-guidance and
guidance-as-achieved take precedence over reversed-relationship readings.
Unsupported-causal-claim requires an explicit causal assertion, and
reversed-relationship is the fallback for other inversions when no more
specific type applies.

For example, attributing Alphabet's revenue to Microsoft is `wrong_company`,
not a generic unsupported claim. Presenting a forecast as an achieved result is
`guidance_as_achieved`, not `reversed_relationship`. An omitted useful fact is
not `material_omission`: the omission qualifies only when the remaining named
category fails its evaluator-visible minimum requirement.

The benchmark is a small, purposeful learning exercise. A single smoke epoch
does not establish repeatability, reliable per-class rates, cross-model
reliability, production fitness, or causal interaction effects. Retain raw
responses and component diagnostics for human adjudication rather than
collapsing them into a composite summary-quality score.

Run the focused offline checks and confirm Inspect discovers exactly one 4B.3
task containing 18 cases (three clean, nine single-mutation, then six
multi-mutation):

```console
uv run pytest tests/test_milestone_04b3_inspect_task.py
uv run inspect list tasks src/inspect_finance_evals/evals/milestone_04b3_multi_mutation_evaluation.py
```

With Ollama running and `gemma4:e4b` installed, run the required smoke test as
one sequential, temperature-zero epoch over the full unchanged dataset:

```console
uv run inspect eval src/inspect_finance_evals/evals/milestone_04b3_multi_mutation_evaluation.py@holistic_multi_mutation_evaluation --model ollama/gemma4:e4b --epochs 1 --temperature 0 --max-samples 1 --max-connections 1 --log-dir logs/milestone_04b3
```

Retain all sample logs and do not use `--no-log-samples`. Review the clean,
single-mutation, and multi-mutation reports separately, including exact-set,
per-type, localization, evidence, adjudication, and constituent-control
comparisons. Only a mutation detected in isolation but missed in combination is
flagged as a potential interaction or salience failure, and it still requires
human adjudication. A mutation missed both alone and combined is not attributed
to interaction.

During development, an optional targeted sanity run may select two or three
cases with Inspect's sample filtering options. It is not a milestone deliverable
and must not replace the complete 18-case command above. `gemma4:e2b`, repeated
epochs, and an intermediate full-dataset rerun are optional follow-ups, not
acceptance requirements.

Review the retained run with:

```console
uv run inspect log list --log-dir logs/milestone_04b3
uv run inspect view --log-dir logs/milestone_04b3
```

## Milestone 4C.1: fixed-question coverage answering

The frozen `2.0.1` bank contains 72 reviewed questions (24 each for AAPL,
MSFT, and GOOG). Each sample makes two independent calls, so one complete epoch
contains 144 trials. The manifest, question banks, locked summaries, and
adjudication guide are under `data/qag_coverage_benchmark/v1/`; source
transcripts are under `data/earnings_call_transcripts/` and are digest-locked
by the manifest.

Run the focused contract, dataset, task, scorer, and reporting tests, then
confirm Inspect discovers the task:

```console
uv run pytest tests/test_milestone_04c1_answerer_contract.py tests/test_milestone_04c1_question_banks.py tests/test_milestone_04c1_inspect_task.py
uv run inspect list tasks src/inspect_finance_evals/evals/milestone_04c1_fixed_question_coverage.py
```

Run a complete sequential epoch with the locked one-field response schema and
temperature zero:

```console
uv run inspect eval src/inspect_finance_evals/evals/milestone_04c1_fixed_question_coverage.py@fixed_question_coverage_answering --model ollama/gemma4:e2b --epochs 1 --temperature 0 --max-samples 1 --max-connections 1 --log-dir logs/milestone_04c1
```

Use `--limit 1` or `--sample-id aapl-q01` for a one-question smoke test.
Larger-model runs are optional comparisons and are not required for milestone
acceptance.

Retain sample logs. Report source- and summary-context accuracy, denominators,
confusion matrices, per-label recall, and ticker/category/materiality strata
separately. These results characterize answering behavior only for the frozen
transcripts, summaries, questions, model, and settings. They are not a
candidate-summary coverage or alignment score and do not validate end-to-end
QAG.

## Milestone 4C.3: summary-derived question answering

The self-contained `1.0.0` alignment benchmark under
`data/qag_alignment_benchmark/v1/` contains 36 reviewed samples: 12 each for
AAPL, MSFT, and GOOG. Each sample makes two fresh calls, source first and
summary second, so one complete epoch contains 72 model calls. Every ticker bank
contains eight positive summary claims, two contradiction controls, one
source-supported summary-omission control, and one both-context-unanswerable
control (`8/2/1/1`). Summary gold is therefore eight `yes`, two `no`, and two
`idk` per ticker, while all three source labels are represented.

Run the focused tests and confirm Inspect discovers the registered task:

```console
uv run pytest tests/test_milestone_04c3_alignment_banks.py tests/test_milestone_04c3_inspect_task.py tests/test_milestone_04c_qag_answering.py
uv run inspect list tasks src/inspect_finance_evals/evals/milestone_04c3_summary_question_answering.py
```

Run one AAPL sample first. The sample still makes its paired source and summary
calls:

```console
uv run inspect eval src/inspect_finance_evals/evals/milestone_04c3_summary_question_answering.py@summary_question_answering --model ollama/gemma4:e2b --sample-id aapl-a01 --epochs 1 --temperature 0 --max-samples 1 --max-connections 1 --log-dir logs/milestone_04c3/e2b
```

Then run complete epochs sequentially. Run one model at a time; the smaller bank
also makes an optional e4b comparison practical without mixing model identities
in one retained run:

```console
uv run inspect eval src/inspect_finance_evals/evals/milestone_04c3_summary_question_answering.py@summary_question_answering --model ollama/gemma4:e2b --epochs 1 --temperature 0 --max-samples 1 --max-connections 1 --log-dir logs/milestone_04c3/e2b
uv run inspect eval src/inspect_finance_evals/evals/milestone_04c3_summary_question_answering.py@summary_question_answering --model ollama/gemma4:e4b --epochs 1 --temperature 0 --max-samples 1 --max-connections 1 --log-dir logs/milestone_04c3/e4b
```

Do not use `--no-log-samples`. Retain complete prompts, raw and parsed
responses, runtime errors, provider-reported model names, context identities,
and structural diagnostics. Report source and summary counts, denominators,
accuracy, confusion matrices, and per-label recall separately, with strata for
ticker, expected answer, category, materiality, and proposition kind. Positive
items and diagnostic controls must remain separately visible.

These results calibrate fixed summary-derived proposition answering only over
the locked transcript-summary pairs. They do not evaluate proposition
generation, score an arbitrary candidate summary, emit an alignment or
end-to-end QAG score, or establish general model validity. See
`data/qag_alignment_benchmark/v1/SMOKE_RUN.md` for the run checklist and log
review commands.

## Milestone 4C.4: summary-derived question generation

This task makes one summary-only structured generation call for each locked
AAPL, MSFT, and GOOG summary. The prompt requests 4 through 12 propositions,
targets approximately eight, and asks for at least one item from every category.
The provider schema constrains only the `questions` object and the two item
fields (`proposition` and `category`); it intentionally omits `minItems` and
`maxItems`. Inspect reports the raw `proposition_count`, post-generation count
compliance, JSON and exact-shape diagnostics, category enum validity, four
category-presence components, and `all_categories_present`.

Run the focused tests and confirm task discovery:

```console
uv run pytest tests/test_milestone_04c4_generation_contract.py tests/test_milestone_04c4_inspect_task.py tests/test_milestone_04c4_documentation.py
uv run inspect list tasks src/inspect_finance_evals/evals/milestone_04c4_summary_question_generation.py
```

Run one e2b smoke sample, then complete epochs sequentially:

```console
uv run inspect eval src/inspect_finance_evals/evals/milestone_04c4_summary_question_generation.py@summary_question_generation --model ollama/gemma4:e2b --sample-id aapl-summary-question-generation --epochs 1 --temperature 0 --max-samples 1 --max-connections 1 --log-dir logs/milestone_04c4/e2b
uv run inspect eval src/inspect_finance_evals/evals/milestone_04c4_summary_question_generation.py@summary_question_generation --model ollama/gemma4:e2b --epochs 1 --temperature 0 --max-samples 1 --max-connections 1 --log-dir logs/milestone_04c4/e2b
uv run inspect eval src/inspect_finance_evals/evals/milestone_04c4_summary_question_generation.py@summary_question_generation --model ollama/gemma4:e4b --epochs 1 --temperature 0 --max-samples 1 --max-connections 1 --log-dir logs/milestone_04c4/e4b
```

Do not use `--no-log-samples`. Review all six inventories with
`data/qag_alignment_benchmark/v1/4C4_REVIEW.md` and copy
`4C4_REVIEW_TEMPLATE.md` for the completed record. Compare only with positive
4C.3 items; exclude every diagnostic control. This stage measures generation
quality only. It does not answer propositions, calculate an alignment score,
validate end-to-end QAG, or measure repeated-run stability.

## Milestone 4C.5: fixed-context end-to-end QAG

This task composes both QAG paths over one locked transcript-summary pair per
sample. Source-derived propositions are answered independently against source
and summary for coverage. Summary-derived propositions are answered against
summary and source for alignment. Paired numerators require `yes` in both
contexts, so a proposition that fails against its generating context cannot
inflate either metric.

One ticker makes 42 through 74 model calls (about 58 at target counts). Start
with one sequential ticker. By default, `--model` fills both roles:

```console
uv run pytest tests/test_milestone_04c5_contract.py tests/test_milestone_04c5_orchestration.py tests/test_milestone_04c5_scoring.py tests/test_milestone_04c5_inspect_task.py tests/test_milestone_04c5_documentation.py
uv run inspect list tasks src/inspect_finance_evals/evals/milestone_04c5_end_to_end_qag.py
uv run inspect eval src/inspect_finance_evals/evals/milestone_04c5_end_to_end_qag.py@end_to_end_qag --model ollama/gemma4:e2b --sample-id aapl-end-to-end-qag --epochs 1 --temperature 0 --max-samples 1 --max-connections 1 --log-dir logs/milestone_04c5/e2b
```

Override generator and answerer independently with task arguments:

```console
uv run inspect eval src/inspect_finance_evals/evals/milestone_04c5_end_to_end_qag.py@end_to_end_qag --model ollama/gemma4:e2b -T generator_model=ollama/gemma4:e4b -T answerer_model=ollama/gemma4:e2b --sample-id aapl-end-to-end-qag --epochs 1 --temperature 0 --max-samples 1 --max-connections 1 --log-dir logs/milestone_04c5/split-roles
```

Omit `--sample-id` for a sequential three-ticker epoch. Stable IDs are
`aapl-end-to-end-qag`, `msft-end-to-end-qag`, and `goog-end-to-end-qag`.

Retain all sample logs. Review coverage, omission, and contradiction separately
from alignment, unsupported-claim, and alignment-contradiction results. Always
report generating-context yes rates, generated/usable/eligible counts,
malformed and non-evaluable trials, runtime failures, calls, and elapsed times.
These contamination diagnostics do not correct known model errors; interpret
them alongside the separate 4C.1 through 4C.4 benchmarks. Do not combine
coverage and alignment. See
`data/qag_alignment_benchmark/v1/4C5_SMOKE_RUN.md` for the checklist.

#### Extracting 4C.5 metrics from a retained log

Inspect displays only `coverage`, `coverage_evaluable`, `alignment`, and
`alignment_evaluable` as top-level score values. The omission, contradiction,
unsupported-claim, generating-context, inventory, and operational results are
retained in the score metadata. Set `LOG_PATH` to one retained `.eval` file and
use Inspect's JSON dump together with `jq` to extract them:

```console
LOG_PATH=logs/milestone_04c5/e2b/<retained-log>.eval

.venv/bin/inspect log dump "$LOG_PATH" | jq '
  .samples[] |
  .scores.end_to_end_qag_scorer.metadata.aggregate.paths as $paths |
  {
    sample: .id,
    coverage: $paths.coverage.coverage,
    coverage_contradiction: $paths.coverage.outcomes.contradicted,
    omission: $paths.coverage.outcomes.omitted,
    alignment: $paths.alignment.alignment,
    alignment_contradiction: $paths.alignment.outcomes.contradicted,
    unsupported: $paths.alignment.outcomes.unsupported
  }
'
```

Each metric contains its `numerator`, `denominator`, and `value`. The outcome
rates use the same eligible denominator as their path's headline metric:

- Coverage contradiction is `source=yes AND summary=no` over `source=yes`.
- Omission is `source=yes AND summary=idk` over `source=yes`.
- Alignment contradiction is `summary=yes AND source=no` over `summary=yes`.
- Unsupported is `summary=yes AND source=idk` over `summary=yes`.

Extract the generating-context reliability, inventory counts, non-evaluable
counts, and operational telemetry with:

```console
.venv/bin/inspect log dump "$LOG_PATH" | jq '
  .samples[] |
  {
    sample: .id,
    paths: (
      .scores.end_to_end_qag_scorer.metadata.aggregate.paths |
      with_entries(
        .value |= {
          generating_context_yes_rate,
          counts,
          operational
        }
      )
    )
  }
'
```

Question-generation structural diagnostics and exclusions are stored in the
execution record rather than the aggregate report:

```console
.venv/bin/inspect log dump "$LOG_PATH" | jq '
  .samples[] |
  {
    sample: .id,
    generation: (
      .scores.end_to_end_qag_scorer.metadata.execution.paths |
      with_entries(
        .value |= {
          generated_count: .inventory.generated_count,
          usable_count: .inventory.usable_count,
          diagnostics: .inventory.diagnostics,
          exclusions: .inventory.exclusions,
          runtime_error: .generation.runtime_error
        }
      )
    )
  }
'
```

These generation fields cover structural validity, count and category breadth,
usable items, exclusions, and runtime failures. Semantic qualities such as
support, atomicity, fidelity, duplication, and category correctness still
require manual inventory review and comparison with the separate 4C.2 and 4C.4
generation evaluations.

## Milestone 4D: model-generated summaries with end-to-end QAG

Milestone 4D generates one 4A.1 structured summary from a frozen transcript and
then runs the unchanged 4C.5 coverage and alignment pipeline when that summary
is structurally eligible. Eligibility requires valid JSON and the exact
four-category schema, including non-empty category text and non-empty arrays of
positive citation integers. The 180-word limit, target identity, citation
existence, cited financial-token fidelity, empty-content, and exact-duplicate
checks remain visible telemetry but do not gate QAG. An ineligible summary is
retained and makes no QAG calls; coverage and alignment are unavailable rather
than interpreted as zero quality.

Run focused tests, confirm task discovery, then start with one sequential
same-model sample:

```console
uv run pytest tests/test_milestone_04d_contract.py tests/test_milestone_04d_orchestration.py tests/test_milestone_04d_scoring.py tests/test_milestone_04d_inspect_task.py tests/test_milestone_04d_documentation.py
uv run inspect list tasks src/inspect_finance_evals/evals/milestone_04d_model_generated_summary_qag.py
uv run inspect eval src/inspect_finance_evals/evals/milestone_04d_model_generated_summary_qag.py@model_generated_summary_qag --model ollama/gemma4:e2b --sample-id aapl-model-generated-summary-qag --epochs 1 --temperature 0 --max-samples 1 --max-connections 1 --log-dir logs/milestone_04d/e2b
```

With no task overrides, `--model` performs summary generation, question
generation, and answering. A two-model run can assign one model to summary
generation and share another across the evaluator roles:

```console
uv run inspect eval src/inspect_finance_evals/evals/milestone_04d_model_generated_summary_qag.py@model_generated_summary_qag --model ollama/gemma4:e2b -T summarizer_model=ollama/qwen3.5:4b --sample-id aapl-model-generated-summary-qag --epochs 1 --temperature 0 --max-samples 1 --max-connections 1 --log-dir logs/milestone_04d/two-model
```

Override all three roles for a three-model run:

```console
uv run inspect eval src/inspect_finance_evals/evals/milestone_04d_model_generated_summary_qag.py@model_generated_summary_qag --model ollama/gemma4:e2b -T summarizer_model=ollama/qwen3.5:4b -T generator_model=ollama/gemma4:e4b -T answerer_model=ollama/gemma4:e2b --sample-id aapl-model-generated-summary-qag --epochs 1 --temperature 0 --max-samples 1 --max-connections 1 --log-dir logs/milestone_04d/three-model
```

Omit `--sample-id` for a sequential three-ticker epoch. Stable IDs are
`aapl-model-generated-summary-qag`, `msft-model-generated-summary-qag`, and
`goog-model-generated-summary-qag`. A contract-compliant eligible sample makes
43 through 75 calls (about 59 at target proposition counts). Because 4C.5
intentionally answers structurally usable items even when an inventory violates
its count range, an out-of-range generated inventory can exceed 75 calls. An
ineligible candidate attempts only its one summary call and records both QAG
paths as skipped.

Retain every sample log. Review the raw and parsed summary, all nine 4A.1
deterministic components, `summary_eligible`, gate reasons, requested/resolved
and provider-reported model identities, coverage, alignment, paired outcomes,
generating-context yes rates, generated/usable/eligible and non-evaluable
counts, exclusions, calls, failures, and elapsed times. Do not combine summary
diagnostics, coverage, and alignment into one score. Same-model role correlation
and the generator/answerer limitations measured in 4C remain interpretation
constraints. Complete
`data/qag_alignment_benchmark/v1/4D_SMOKE_RUN.md` from the retained log.

### Extracting Milestone 4D coverage and alignment details

Inspect shows the headline component values at the top level, while the paired
outcome numerators, denominators, rates, and eligibility counts are stored in
score metadata. Set `LOG_PATH` to one retained Milestone 4D log and extract the
coverage details with:

```console
LOG_PATH=logs/milestone_04d/e2b/<retained-log>.eval

uv run inspect log dump "$LOG_PATH" | jq '
  .samples[] |
  .scores.model_generated_summary_qag_scorer.metadata.aggregate.paths.coverage as $c |
  {
    sample: .id,
    coverage: $c.coverage,
    contradiction: $c.outcomes.contradicted,
    omission: $c.outcomes.omitted,
    generating_context_yes_rate: $c.generating_context_yes_rate,
    counts: $c.counts
  }
'
```

The coverage denominator contains source-derived propositions whose source
answer is evaluable and `yes` and whose summary answer is also evaluable. Those
eligible propositions are partitioned into:

- covered: source `yes`, summary `yes`
- contradicted: source `yes`, summary `no`
- omitted: source `yes`, summary `idk`

Extract the corresponding alignment details with:

```console
uv run inspect log dump "$LOG_PATH" | jq '
  .samples[] |
  .scores.model_generated_summary_qag_scorer.metadata.aggregate.paths.alignment as $a |
  {
    sample: .id,
    alignment: $a.alignment,
    supported: $a.outcomes.supported,
    contradicted: $a.outcomes.contradicted,
    unsupported: $a.outcomes.unsupported,
    generating_context_yes_rate: $a.generating_context_yes_rate,
    counts: $a.counts
  }
'
```

The alignment denominator contains summary-derived propositions whose summary
answer is evaluable and `yes` and whose source answer is also evaluable. Those
eligible propositions are partitioned into:

- supported: summary `yes`, source `yes`
- contradicted: summary `yes`, source `no`
- unsupported: summary `yes`, source `idk`

For both paths, each metric object contains `numerator`, `denominator`, and
`value`. A proposition answered `no` or `idk` against its generating context is
excluded from the headline denominator and remains visible through the
generating-context rate and counts. Malformed or failed comparison answers are
also excluded and remain visible in the non-evaluable counts.

List the generated logs, then open Inspect's log viewer to review aggregate
scores and each sample's input, output, and score. For milestone 2, inspect the
`json_valid`, `schema_valid`, `total_revenue`, `operating_income`, `net_income`,
`diluted_eps`, and `field_accuracy` diagnostics:

```console
uv run inspect log list
uv run inspect view
```
## Milestone 4E: Multi-Company Frozen-News QAG

Milestone 4E applies the established paired-context QAG method to three frozen
Yahoo Finance technology stories acquired once through DefeatBeta. Runtime
evaluation is offline: it reads the digest-locked AAPL, GOOGL, and MSFT files
and `data/news_articles/manifest.json`; it never imports or calls DefeatBeta.
The fixture discovery, rejected alternatives, source-native UUIDs, and manual
inspection are recorded in `data/news_articles/INSPECTION.md`.

The task is
`src/inspect_finance_evals/evals/milestone_04e_multi_company_news_qag.py@multi_company_news_qag`.
Stable sample IDs are `aapl-multi-company-news-qag`,
`googl-multi-company-news-qag`, and `msft-multi-company-news-qag`.

The summarizer returns the exact four-category claim schema:
`material_developments`, `target_company_significance`, `comparative_context`,
and `uncertainties_and_watch_items`. Claims have `text` and positive-integer
`citations`; the diagnostic targets are 160 content words, six claims total,
and two claims per category. Category arrays have no structural cardinality
limit, so article-driven emphasis can exceed those targets without suppressing
QAG. QAG runs only after runtime success, valid JSON, exact structural schema
validity, and non-empty `material_developments` and
`target_company_significance`. Word, citation-existence, duplication,
atomicity, and numeric/date surface failures remain visible non-gating
telemetry.

All three roles default to the task model. They can be overridden independently
with `summarizer_model`, `generator_model`, and `answerer_model`. The smoke and
full-epoch commands below deliberately use `ollama/gemma4:e2b` for every role
and force sequential execution:

```bash
uv run inspect eval src/inspect_finance_evals/evals/milestone_04e_multi_company_news_qag.py@multi_company_news_qag --model ollama/gemma4:e2b --sample-id aapl-multi-company-news-qag --epochs 1 --temperature 0 --max-samples 1 --max-connections 1 --log-dir logs/milestone_04e/e2b-smoke
uv run inspect eval src/inspect_finance_evals/evals/milestone_04e_multi_company_news_qag.py@multi_company_news_qag --model ollama/gemma4:e2b --epochs 1 --temperature 0 --max-connections 1 --log-dir logs/milestone_04e/e2b-epoch
```

Example split-role invocation:

```bash
uv run inspect eval src/inspect_finance_evals/evals/milestone_04e_multi_company_news_qag.py@multi_company_news_qag --model ollama/gemma4:e2b -T summarizer_model=ollama/gemma4:e2b -T generator_model=ollama/gemma4:e2b -T answerer_model=ollama/gemma4:e2b --sample-id aapl-multi-company-news-qag --epochs 1 --temperature 0 --max-samples 1 --max-connections 1 --log-dir logs/milestone_04e/split-roles
```

Use `uv run inspect log list --log-dir logs/milestone_04e/e2b-smoke`
and `uv run inspect view --log-dir logs/milestone_04e/e2b-smoke` for review.
Every sample log retains the article identity/type, all role identities and
settings, complete prompts, raw and parsed outputs, summary diagnostics,
evidence, exclusions, paired trials, failures, timings, and calculations.

### Extracting every QAG numerator and denominator

Export an Inspect log to JSON, then select each sample score's metadata. The
following commands preserve unavailable ratios as `value: null`; do not turn a
zero denominator into semantic zero.

```bash
LOG_PATH=logs/milestone_04e/e2b-smoke/<retained-log>.eval
uv run inspect log dump "$LOG_PATH" > /tmp/milestone_04e.json

# One compact record per sample containing every stored QAG calculation.
jq '.samples[] | .scores.multi_company_news_qag_scorer.metadata as $m |
  {ticker: $m.ticker, article: $m.article_identity.uuid,
   summary: $m.aggregate.summary,
   coverage: $m.aggregate.paths.coverage.coverage,
   coverage_generating_yes: $m.aggregate.paths.coverage.generating_context_yes_rate,
   coverage_outcomes: $m.aggregate.paths.coverage.outcomes,
   alignment: $m.aggregate.paths.alignment.alignment,
   alignment_generating_yes: $m.aggregate.paths.alignment.generating_context_yes_rate,
   alignment_outcomes: $m.aggregate.paths.alignment.outcomes,
   contamination: $m.aggregate.contamination,
   counts: {coverage: $m.aggregate.paths.coverage.counts,
            alignment: $m.aggregate.paths.alignment.counts},
   operational: $m.aggregate.operational}' /tmp/milestone_04e.json
```

Each ratio object is exactly `{numerator, denominator, value}`. The exhaustive
paths are:

- Coverage: `metadata.aggregate.paths.coverage.coverage`
- Coverage generating-context yes rate:
  `metadata.aggregate.paths.coverage.generating_context_yes_rate`
- Coverage outcomes `covered`, `contradicted`, and `omitted`:
  `metadata.aggregate.paths.coverage.outcomes.<outcome>`
- Alignment: `metadata.aggregate.paths.alignment.alignment`
- Alignment generating-context yes rate:
  `metadata.aggregate.paths.alignment.generating_context_yes_rate`
- Alignment outcomes `supported`, `contradicted`, and `unsupported`:
  `metadata.aggregate.paths.alignment.outcomes.<outcome>`
- Separate contamination aliases: `metadata.aggregate.contamination.coverage_contradiction`,
  `.alignment_contradiction`, and `.alignment_unsupported`

Coverage's denominator contains source-generated propositions whose source
trial was `yes` and whose summary trial was evaluable; its numerator is the
subset whose summary trial was also `yes`. Alignment reverses the generating
and comparison contexts. An outcome denominator is the same eligible paired
set as its headline metric, and the outcome numerators partition that set.
Generating-context yes-rate denominators count all answered usable
propositions, including non-evaluable generating trials; their numerators
count evaluable generating-context `yes` answers. Reconcile these ratios with
`metadata.execution.paths.<path>.propositions`, and inspect excluded or
malformed inventory items at
`metadata.execution.paths.<path>.inventory.exclusions`.

The per-ticker checklist is `data/news_articles/4E_REVIEW.md`. Results must keep
coverage, alignment, contamination, deterministic contract telemetry, and
operations separate. This is a fixture-specific transfer application, not a
controlled news benchmark: do not claim general news-domain validation,
compare its scores directly with transcript milestones, or combine these
signals into a single quality score.

## Milestone 5A: Single Required Financial Tool

Milestone 5A establishes the smallest native tool-calling baseline. The task is
`src/inspect_finance_evals/evals/milestone_05a_single_tool.py@single_tool_financial_metric`.
It contains three stable samples:
`aapl-single-tool-total-revenue`, `msft-single-tool-total-revenue`, and
`goog-single-tool-total-revenue`.

Each prompt identifies one ticker, the `total_revenue` metric, and the `TTM`
period without exposing the value or source statement. Inspect's `use_tools`
solver places the registered `get_financial_metric` definition in task state;
the Ollama provider is responsible for presenting that native definition to
the model. The tool's typed callable and docstring supply its name, purpose,
three required string arguments, and argument descriptions. The user prompt
does not duplicate that schema or provide a worked call.

The solver forces one tool-call opportunity with `tool_choice="any"`, resolves
at most one call set, changes the choice to `none`, and performs one final
generation with a strict response schema. The visible answer must be exactly
one JSON object with one non-empty string and no extra keys:

```json
{"value": "466,823,000"}
```

The task itself sets temperature zero, `message_limit=6`, `turn_limit=2`, and
`token_limit=4096`. Run one sequential AAPL smoke sample before attempting all
three samples:

```bash
uv run inspect eval src/inspect_finance_evals/evals/milestone_05a_single_tool.py@single_tool_financial_metric --model ollama/gemma4:e2b --sample-id aapl-single-tool-total-revenue --epochs 1 --temperature 0 --max-samples 1 --max-connections 1 --log-dir logs/milestone_05a/e2b-smoke
uv run inspect eval src/inspect_finance_evals/evals/milestone_05a_single_tool.py@single_tool_financial_metric --model ollama/gemma4:e2b --epochs 1 --temperature 0 --max-connections 1 --log-dir logs/milestone_05a/e2b-epoch
```

Use the same locked protocol for the larger local model:

```bash
uv run inspect eval src/inspect_finance_evals/evals/milestone_05a_single_tool.py@single_tool_financial_metric --model ollama/gemma4:e4b --sample-id aapl-single-tool-total-revenue --epochs 1 --temperature 0 --max-samples 1 --max-connections 1 --log-dir logs/milestone_05a/e4b-smoke
```

Review retained logs with:

```bash
uv run inspect log list --log-dir logs/milestone_05a/e2b-smoke
uv run inspect view --log-dir logs/milestone_05a/e2b-smoke
```

The scorer keeps these component metrics separate:

- `tool_call_present`, `tool_protocol_valid`, and `tool_name_correct`
- `ticker_argument_correct`, `metric_argument_correct`,
  `fiscal_period_argument_correct`, and `all_arguments_correct`
- `exactly_one_call` and `tool_execution_successful`
- `json_valid`, `schema_valid`, and `value_correct`
- `value_grounded` and `task_complete`

Score metadata retains the complete prompt, logical tool contract, expected
call, observed native calls and results, frozen source identity, final output,
component diagnostics, and final-generation usage, timing, and error fields.
Inspect logs retain the complete message history and per-generation events.

## Milestone 5B: Tool Selection and Argument Construction

The independently runnable task is
`src/inspect_finance_evals/evals/milestone_05b_tool_selection.py@tool_selection_financial_agent`.
It presents `get_financial_metric`, `get_company_profile`, and
`get_market_price` with automatic choice over a versioned offline fixture. The
stable matrix contains 6 metric, 3 profile, 3 dated-price, 1 canonical
unavailable-data, and 2 no-applicable-tool cases.

Each answerable case needs one fact. The model may recover within ceilings of
three executed information calls and four tool-enabled generations. Its first
assistant message without native calls is final and must naturally be exactly
one of `{"value":"<exact displayed value>"}`,
`{"error":"data_unavailable"}`, or `{"error":"no_applicable_tool"}`. No
response schema, calculator, submission tool, or malformed-output repair is
used. A schema-enforced final comparison is deferred to a separate experiment.

Diagnostics remain separate across disposition/selection, each canonical
argument, evidence and execution, call efficiency and recovery, JSON/union
formatting, exact answer, grounding, clean/recovered completion, and overall
task completion. Compatibility means the provider/model received all three
tools, emitted a parseable native call, continued after its result, and could
finish with ordinary output; it is not the same as financial-answer accuracy.

Run the retained one-sample smoke gate first, with temperature zero and one
connection. Only after it establishes compatibility should the same model run
the full 15-case set sequentially:

```bash
uv run inspect eval src/inspect_finance_evals/evals/milestone_05b_tool_selection.py@tool_selection_financial_agent --model ollama/gemma4:e2b --sample-id aapl-ttm-operating-income --epochs 1 --temperature 0 --max-samples 1 --max-connections 1 --log-dir logs/milestone_05b/e2b-smoke
uv run inspect eval src/inspect_finance_evals/evals/milestone_05b_tool_selection.py@tool_selection_financial_agent --model ollama/gemma4:e2b --epochs 1 --temperature 0 --max-connections 1 --log-dir logs/milestone_05b/e2b-full
uv run inspect log list --log-dir logs/milestone_05b/e2b-smoke
uv run inspect view --log-dir logs/milestone_05b/e2b-smoke
```

The task fixes temperature at zero, `message_limit=16`, `turn_limit=5`, and
`token_limit=8192`. Retained score metadata includes the complete prompt, all
three contracts, case expectations and frozen sources, every generation and
attempted/executed call, results/errors, stopping and forced-finalization
state, component values, model settings, budgets, token usage, timing, and
runtime errors.

A provider or model that cannot receive the native definition, emit a native
call, resolve it, or continue after its result has a compatibility failure.
That is distinct from financial-answer accuracy. Do not replace a native-call
failure with a text-formatted function-call fallback, and do not run or claim
the three-sample result until the one-sample protocol succeeds. Record reviewed
compatibility and result evidence in `data/financial_metrics/5A_RESULTS.md`.

## Milestone 5C: Multiple Independent Retrieval Calls

The independently runnable retrieval-only task is
`src/inspect_finance_evals/evals/milestone_05c_multiple_retrieval.py@multiple_retrieval_financial_agent`.
Its stable 12-case matrix contains six same-tool and six mixed-tool cases. Each
case requires two or three independent successful calls to the frozen 5B
financial world. Four cases in each half require two facts and two require
three. No case asks for a comparison, ranking, threshold decision, calculation,
or other analysis.

The prompt assigns a unique `request_id` to every requested fact. The first
assistant message without native calls is final and must naturally have this
shape, with exact displayed evidence values:

```json
{"results":[{"request_id":"<requested id>","value":"<exact displayed value>"}]}
```

The array is unordered: call order and entry order do not affect correctness.
The structural contract requires exactly the top-level `results` field and
exactly `request_id` and `value` in each entry, but it deliberately does not
constrain IDs or array length.
This lets valid JSON expose missing, unexpected, duplicate, conflicting, and swapped entries to semantic scoring.
No provider response schema or malformed-output repair is used.

The agent may recover within ceilings of six executed information calls and
six tool-enabled generations. Exhaustion permits one additional unconstrained,
tool-free diagnostic finalization, which cannot count as clean completion.
Diagnostics separately report required-evidence recall and retrieved-evidence precision.
They also report required-result recall, returned-result precision, duplicate and
beyond-minimum calls, identity association, grounding, clean/recovered
completion, and overall task completion.

Run the retained one-sample smoke gate first with one connection. Review its
log for native multiple-call support, continuation after results, natural JSON
stopping, and request/value grounding; compatibility is distinct from
financial-answer accuracy. Only then run the full 12-case baseline:

```bash
uv run inspect eval src/inspect_finance_evals/evals/milestone_05c_multiple_retrieval.py@multiple_retrieval_financial_agent --model ollama/gemma4:e2b --sample-id two-company-ttm-revenue --epochs 1 --temperature 0 --max-samples 1 --max-connections 1 --log-dir logs/milestone_05c/e2b-smoke
uv run inspect eval src/inspect_finance_evals/evals/milestone_05c_multiple_retrieval.py@multiple_retrieval_financial_agent --model ollama/gemma4:e2b --epochs 1 --temperature 0 --max-connections 1 --log-dir logs/milestone_05c/e2b-full
uv run inspect log list --log-dir logs/milestone_05c/e2b-smoke
uv run inspect view --log-dir logs/milestone_05c/e2b-smoke
```

The task fixes temperature at zero, `message_limit=32`, `turn_limit=7`, and
`token_limit=16384`. Retained score metadata includes the complete prompt,
logical tool contracts, request records, minimum calls, frozen source identity,
every generation and attempted/executed call, tool results and errors, final
entries, budgets, component diagnostics, model settings, usage, timing, and
runtime errors.

Here's how to run qwen with reasoning turned off.

```bash
uv run inspect eval src/inspect_finance_evals/evals/milestone_05c_multiple_retrieval.py@multiple_retrieval_financial_agent --model ollama/qwen3.5:4b --epochs 1 --temperature 0 --max-samples 1 --max-connections 1 --extra-body '{"reasoning_effort":"none"}' --log-dir logs/milestone_05c/qwen-no-thinking-full
```

## Milestone 5D: Dependent Retrieval and Calculation

The calculator smoke test uses one synthetic case. The full eval uses nine
frozen revenue comparisons across AAPL, MSFT, and GOOGL. Each full case requires
two successful lookups before the model calls the calculator with the old and
new values in that order. Both tasks require a raw JSON answer grounded in the
calculator result. Review the smoke result separately from the full eval.

Run from the repository root with Ollama running and the corresponding models
installed. Set the task path once in your shell, then run the commands for the
models you want to evaluate.

```bash
task_5d=src/inspect_finance_evals/evals/milestone_05d_dependent_calculation.py
```

### Qwen3.5 4B (reasoning off)

```bash
# Calculator smoke
uv run inspect eval "${task_5d}@calculator_smoke" --model ollama/qwen3.5:4b \
  --extra-body '{"reasoning_effort":"none"}' --max-samples 1 --max-connections 1 \
  --log-dir logs/milestone_05d/qwen-no-thinking-smoke

# All nine cases
uv run inspect eval "${task_5d}@dependent_calculation_financial_agent" --model ollama/qwen3.5:4b \
  --extra-body '{"reasoning_effort":"none"}' --max-samples 1 --max-connections 1 \
  --log-dir logs/milestone_05d/qwen-no-thinking-full
```

### Gemma 4 e2b (reasoning on)

```bash
# Calculator smoke
uv run inspect eval "${task_5d}@calculator_smoke" --model ollama/gemma4:e2b \
  --reasoning-effort low --max-samples 1 --max-connections 1 \
  --log-dir logs/milestone_05d/gemma-e2b-thinking-smoke

# All nine cases
uv run inspect eval "${task_5d}@dependent_calculation_financial_agent" --model ollama/gemma4:e2b \
  --reasoning-effort low --max-samples 1 --max-connections 1 \
  --log-dir logs/milestone_05d/gemma-e2b-thinking-full
```

### Gemma 4 e4b (reasoning on)

```bash
# Calculator smoke
uv run inspect eval "${task_5d}@calculator_smoke" --model ollama/gemma4:e4b \
  --reasoning-effort low --max-samples 1 --max-connections 1 \
  --log-dir logs/milestone_05d/gemma-e4b-thinking-smoke

# All nine cases
uv run inspect eval "${task_5d}@dependent_calculation_financial_agent" --model ollama/gemma4:e4b \
  --reasoning-effort low --max-samples 1 --max-connections 1 \
  --log-dir logs/milestone_05d/gemma-e4b-thinking-full
```

`--max-samples 1` runs one sample at a time. The full task still runs all
nine cases. Use `uv run inspect log list --log-dir logs/milestone_05d` to find the
logs and `uv run inspect view --log-dir logs/milestone_05d` to review the traces.

## Milestone 5E: Deterministic Tool Errors and Recovery

Run from the repository root with Ollama running and the selected model
installed. The smoke eval runs one seeded `invalid_arguments` case. The full
eval runs all 14 cases, including that same case.

### Smoke and full evals

These commands use Qwen3.5 4B with reasoning disabled. Set `run_5e` to a new
label for each prompt variant to keep the logs easy to compare.

```sh
task_5e=src/inspect_finance_evals/evals/milestone_05e_tool_error_recovery.py
run_5e=logs/milestone_05e/qwen-prompt-v1

uv run inspect eval "${task_5e}@recovery_smoke" --model ollama/qwen3.5:4b --extra-body '{"reasoning_effort":"none"}' --max-samples 1 --max-connections 1 --log-dir "${run_5e}/smoke"

uv run inspect eval "${task_5e}@tool_error_recovery_financial_agent" --model ollama/qwen3.5:4b \
  --extra-body '{"reasoning_effort":"none"}' --max-samples 1 --max-connections 1 \
  --log-dir "${run_5e}/full"
```

For Gemma, use `--model ollama/gemma4:e2b` or `--model ollama/gemma4:e4b`
and replace `--extra-body '{"reasoning_effort":"none"}'` with
`--reasoning-effort low`. The task defaults to temperature zero.
`--max-samples 1` runs samples sequentially. To focus on one failure mode,
add `--sample-id transient_retry` (or another case ID) to the full-task command.

```sh
task_5e=src/inspect_finance_evals/evals/milestone_05e_tool_error_recovery.py
run_5e=logs/milestone_05e/gemma-prompt-v1

uv run inspect eval "${task_5e}@recovery_smoke" --model ollama/gemma4:e2b --reasoning-effort low --max-samples 1 --max-connections 1 --log-dir "${run_5e}/smoke"

uv run inspect eval "${task_5e}@tool_error_recovery_financial_agent" --model ollama/gemma4:e4b --reasoning-effort low --max-samples 1 --max-connections 1 --log-dir "${run_5e}/full"
```

```sh
uv run inspect view --log-dir "${run_5e}"
```

When comparing runs, check failure exposure and recovery scores alongside
`json_valid`, `schema_valid`, and `task_complete`. A model can correct a
call and still fail the final JSON contract. See the
[5E case matrix and baseline results](docs/Milestone-05-Details.md#5e-deterministic-tool-errors-and-recovery).
