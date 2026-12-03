# Milestone 4: Financial Summarization Details

For local setup and repeat runs, see [Running evals](Running-Evals.md).

## Purpose

Milestone 4 moves from closed-form financial extraction to open-ended financial
summarization. It is the first milestone in this project where semantic quality
cannot be established entirely by comparing model output with one locked
answer. It therefore introduces model-based evaluation gradually and treats
trust in the evaluator as a result to establish rather than an assumption.

The first three sub-milestones construct and test the evaluation system with
known constraints and controlled errors. Only after that validation does the
milestone use the evaluator to compare summaries produced by the local models.
The final sub-milestones transfer the approach to a different document type and
study the nondeterminism and bias of model-based evaluation directly.

```text
Milestone 4
|
+-- 4A Constrained transcript summaries and deterministic checks
+-- 4A.1 Structured evidence-linked transcript summaries
+-- 4B Controlled-error summary benchmark
+-- 4C Question-based evaluator validation
+-- 4D Model-generated summaries with end-to-end QAG
+-- 4E Multi-company news summarization
+-- 4F Evaluator nondeterminism and judge experiments
```

Some of these stages may later be divided into smaller implementation steps.
The initial sequence is concerned with keeping each conceptual change
attributable, not with forcing every stage into a single task or code module.

## Evaluation Principles

The summarization tasks retain the experimental discipline established by the
earlier milestones:

- Use small, frozen local fixtures; eval runs never acquire live data.
- Preserve complete model outputs, evaluator outputs, questions, answers,
  evidence, and Inspect logs for failure analysis.
- Compare models with the same documents, prompts, generation settings,
  scorers, and sample order.
- Introduce one important source of evaluator variability at a time.
- Test an evaluator against known examples before using its score as evidence
  about a summarization model.
- Review results per document and per failure type rather than relying only on
  aggregate scores.
- Validate model-based metrics on a small human-reviewed set.

No single number will stand in for summary quality during the initial work.
The evaluation should preserve separate diagnostics for distinct properties,
potentially including:

- Output-contract compliance
- Citation and evidence validity
- Numeric fidelity
- Entity attribution
- Material-fact coverage
- Factual alignment with the source
- Relevance to the requested ticker or audience
- Concision

An aggregate or pass/fail policy may be explored later, after the individual
metrics are understood. Any combined result must retain the component scores
that produced it.

## Why Question-Based Evaluation

Question-answer generation, or QAG, converts an open-ended judgment into a set
of narrower checks. It can evaluate two complementary properties:

- **Coverage:** Questions derived from the source test whether the summary
  contains important source information.
- **Alignment:** Questions or atomic claims derived from the summary test
  whether the source supports what the summary says.

These properties remain separate because an omission is different from a
contradiction or hallucination. A coverage result must not conceal weak factual
alignment, and a factually aligned but materially incomplete summary must not
appear comprehensive.

QAG is still model-based evaluation. Closed-ended questions constrain the
judge's task and make its work more inspectable, but question selection,
question quality, answer quality, and evidence selection can all introduce
error. A local model acting as both summarizer and evaluator may also share the
same blind spots or favor its own output. The milestone will measure these
effects rather than assume that QAG removes them.

## 4A: Constrained Transcript Summaries and Deterministic Checks

### What changes

This stage reuses the frozen AAPL, MSFT, and GOOG earnings-call transcripts in
`data/earnings_call_transcripts/`. The complete transcripts are already known
to fit the intended local-model context windows and contain comparable
quarterly results, prepared remarks, analyst questions, forward-looking
statements, and plausible financial distractors.

The task will define a narrow summary contract before attempting to score
semantic quality. A likely contract is an investor-oriented summary with a
fixed word or bullet limit and explicit coverage categories such as:

- Consolidated quarterly performance
- Material product or segment results
- Management outlook
- A material risk, constraint, or uncertainty

Each summary statement should cite one or more source paragraph numbers. The
exact audience, length, structure, and required categories will be finalized
before implementation and then held constant across model comparisons.

### Deterministic checks

This stage uses only checks whose expected behavior can be locked in advance,
such as:

- Output structure, bullet count, and word limit
- Citation syntax and existence
- Presence of a citation for each summary statement
- Required target-company identity
- Valid dates, percentages, and monetary values in cited evidence
- Prohibited empty or duplicate entries

These checks establish contract compliance and auditability. They do not claim
that a structurally valid or correctly cited summary is semantically complete
or factually supported.

### What this isolates

- Defining the desired summary behavior before selecting semantic metrics
- Extending deterministic scoring as far as it remains trustworthy
- Producing evidence-linked output that can be inspected by people and later
  evaluators
- Distinguishing output-contract failures from summary-quality failures

### Result and limitation

The strict Markdown experiment is retained as a negative result. Readable
model summaries used equivalent Markdown markers and conventional citation
punctuation that violated the exact serialization contract, causing the parser
to make otherwise independent diagnostics unavailable. A separate run also
showed that a 512-token output cap could be consumed by hidden reasoning before
the model produced a visible answer. Later milestone 4 work will not inherit
this presentation contract.

### Run the eval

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

## 4A.1: Structured Evidence-Linked Transcript Summaries

### What changes

Before building the controlled-error benchmark, add a structured replacement
for the downstream summary contract. The response is one JSON object with the
four fixed category keys. Each category contains open-ended summary text and a
non-empty array of transcript paragraph numbers:

```json
{
  "quarterly_performance": {
    "text": "...",
    "citations": [3, 18]
  },
  "product_or_segment": {
    "text": "...",
    "citations": [6]
  },
  "outlook": {
    "text": "...",
    "citations": [27]
  },
  "risk_or_uncertainty": {
    "text": "...",
    "citations": [35]
  }
}
```

Use provider-assisted structured generation so presentation formatting is not
the variable under study. Retain the raw response and explicit JSON and schema
diagnostics so adapter or provider failures remain observable. Do not add a
Markdown fallback.

### Deterministic checks

Rebuild only the narrow diagnostics that operate meaningfully on parsed
fields:

- JSON and schema validity
- Required categories and non-empty text
- Combined content-word limit
- Target-company identity and non-target dataset-company leakage
- Citation coverage and source-paragraph existence
- Exact cited monetary-value, percentage, and date surface fidelity
- Normalized duplicate category text

These values remain separate telemetry, not a summary-quality score. Drop
Markdown parseability and citation-punctuation metrics. A valid structured
response can still be semantically incomplete, immaterial, assigned to the
wrong category, or unsupported in ways lexical checks cannot detect.

### Downstream contract

The structured object becomes the canonical representation for 4B through 4F:

- 4B stores source-supported baselines and controlled mutations in the same shape.
- 4C consumes category text and evidence arrays without parsing presentation.
- 4D asks both local models to produce the 4A.1 contract and preserves its
  deterministic telemetry alongside semantic evaluator results.
- 4E extends the representation for news-specific attribution only through an
  explicit later design decision.
- 4F holds complete structured summaries fixed while measuring evaluator
  variance.

Document identical baseline commands with explicit temperature, sequential
sampling, and retained logs. Omit the unvalidated 512-token output limit;
record actual token usage and introduce a finite cap only after measuring a
safe budget for both baseline models.

### What this isolates

- Machine-readable evidence linkage without presentation-parser fragility
- Deterministic telemetry separately from open-ended semantic quality
- A stable summary representation for controlled evaluator experiments
- Provider/schema failures separately from summarizer-content failures

### Run the eval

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

## 4B: Controlled-Error Summary Benchmark

### Purpose and hypothesis

This stage creates a reusable benchmark of manually reviewed summaries and
controlled mutations for each transcript. It evaluates a holistic judge, not
the summarization models: the judge receives the complete source transcript,
the candidate structured summary, and an evaluation rubric, and must discover
and localize errors without being given targeted questions or the hidden
mutation labels.

The experiment does not assume that holistic judging will fail or that QAG
will win. Its working hypothesis is narrower: a holistic judge may detect
obvious isolated errors, but its recall, precision, localization, and
repeatability may differ by error type and may degrade when a summary contains
omissions or multiple errors. QAG may make evaluation more inspectable and
repeatable by decomposing a broad judgment into atomic checks, while adding its
own question-generation and question-answering failure modes. Milestones 4B
and 4C will benchmark these approaches rather than select a winner in advance.

### Benchmark representation

Each benchmark case uses the structured 4A.1 contract. A source-supported baseline is
paired with one or more natural, minimally different mutations. A mutation
normally changes, removes, or inserts one atomic claim inside one category;
the remainder of the complete summary stays unchanged. Candidate error classes
include:

- Omission of one material fact
- Alteration of a monetary value or percentage
- Attachment of a correct value to the wrong product or segment
- Attribution of a fact to the wrong company
- Presentation of a historical result as future guidance
- Presentation of management guidance as an achieved result
- Reversal of a relationship such as growth versus decline
- Addition of an unsupported causal claim
- Replacement of material content with fluent but irrelevant detail

Each mutation must record its expected failure type and the source evidence
needed to verify it. Mutations should remain as natural and minimally different
from their baselines as practical so a scorer cannot succeed merely by
detecting awkward prose. The hidden benchmark label should include the affected
category and claim, expected error type, and adjudicated source paragraphs. It
must not be exposed to the evaluator.

An unexpected evaluator finding is not automatically a false positive. It must
be reviewed to determine whether the judge invented a problem or discovered a
real defect in the supposedly source-supported baseline. Confirmed defects update the
benchmark; only adjudicated unsupported findings count as false positives.

### 4B.1: Source-supported baselines

Run the holistic evaluator against the source-supported summaries before introducing
mutations. This establishes whether it accepts clean inputs and whether it
invents errors when none are intentionally present. Measure the clean-summary
pass rate, specificity, false positives per summary, evidence validity, and
repeatability across identical runs.

#### Run the eval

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

### 4B.2: Single-mutation cases

Begin controlled-error testing with exactly one mutation per candidate summary.
Use separate variants for each error class so detection performance can be
attributed to a known capability. One example per class is sufficient for an
initial smoke test, but conclusions about reliability require multiple natural
examples of each important class across the frozen transcripts.

Single-mutation cases test whether the judge detects the known error, locates
the affected claim, assigns an appropriate type, and supplies transcript
evidence without flagging unchanged source-supported content.

#### Run the eval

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

### 4B.3: Multi-mutation cases

After the isolated cases are understood, create summaries containing two or
more independently labeled mutations. These cases test whether the evaluator
stops after finding one conspicuous problem, loses precision while searching
for more errors, confuses error types, or produces weaker evidence under a
larger verification burden.

Multi-mutation results must be interpreted alongside the corresponding
single-mutation results. Otherwise a failure cannot be attributed to error
interaction rather than inability to recognize an error class at all. Keep the
initial combinations small and purposeful rather than attempting the full
combinatorial space.

#### Run the eval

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

### Holistic evaluator contract

The evaluator input should contain:

- The complete frozen transcript with stable paragraph numbers
- One candidate structured summary, including its evidence arrays
- The summary task contract and category definitions
- A fixed error taxonomy and instructions to inspect every factual claim and
  required category

The evaluator must not receive the source-supported partner, mutation metadata,
expected error count, or human-selected verification evidence. Its constrained
output should enumerate alleged errors with the affected claim and category,
classification, status such as `contradicted`, `not_found`, or
`material_omission`, and transcript evidence. Retain the complete prompt and
raw response for review.

### Evaluator measurements

The benchmark makes evaluator quality measurable against an adjudicated set of
known errors. For single-mutation pairs, it also retains the directional
expectation:

```text
score(source-supported summary) > score(controlled-error variant)
```

Results should be analyzed using properties such as:

- **Error recall:** What proportion of adjudicated known errors did the
  evaluator detect?
- **Error precision:** What proportion of the evaluator's alleged errors were
  adjudicated as legitimate?
- **Clean-summary specificity:** How often did the evaluator accept a source-supported
  baseline without an adjudicated false positive?
- **Exact error-set match:** Did it find all and only the known errors?
- **Error localization and classification:** Did it identify the affected
  claim, category, and appropriate error type?
- **Evidence accuracy:** Do the cited transcript paragraphs support the
  evaluator's decision?
- **Repeatability:** Does the same input receive the same findings across runs?
- **Ranking reliability:** Does the source-supported summary outrank its mutation?

Report per-error-class results, single- versus multi-mutation results, and clean
baseline behavior rather than relying on one average benchmark score.

### What this isolates

- Whether an evaluator detects known financial-summary errors
- Which failure types a metric can and cannot distinguish
- Measurement noise versus summarizer behavior
- Whether apparent evaluator success depends on superficial mutation artifacts

## 4C: Question-Based Evaluator Validation

### Purpose and decomposition

This stage calibrates QAG components while holding one source transcript and
one manually reviewed structured summary per company fixed. Question
generation and question answering can fail independently, so the stages add
one source of evaluator variability at a time:

```text
4C.1  Fixed source + fixed summary + fixed source-derived questions
      -> calibrate coverage-question answering
4C.2  Fixed source + fixed summary + source-derived question generation
      -> inspect coverage-question selection
4C.3  Fixed source + fixed summary + fixed summary-derived questions
      -> calibrate alignment-question answering
4C.4  Fixed source + fixed summary + summary-derived question generation
      -> inspect alignment-question selection
4C.5  Fixed source + fixed summary + generated questions and answers
      -> run end-to-end coverage and alignment QAG
```

Results from 4C.1 through 4C.4 determine how much confidence to place in the
coverage and alignment scores produced by 4C.5. These are evaluator-calibration
experiments, not evaluations of model-generated summaries.

### Pragmatic validation boundary

This milestone is a learning exercise, not an attempt to establish QAG as a
generally valid research metric. Human review remains the final reference for
question- and claim-generation quality, but it is applied to small frozen
semantic inventories and representative disagreements rather than to every
future generated item. A stronger model may draft inventories, propose
semantic matches, flag duplicates, or act as a second annotator, but its
judgments are automation only until checked against the human-reviewed set.

The gold objects are material facts and atomic claims, not exact question
strings. More than one question or decomposition may validly express the same
semantic item. Automatic matching should handle clear cases while unmatched,
multiply matched, or meaningfully ambiguous items remain available for human
adjudication. Automatic and adjudicated results remain distinguishable.

Coverage is contract-relative rather than exhaustive. An investor summary is
expected to omit most facts in a long transcript, so the denominator is not
every possible factual question. It is the reviewed set of facts that the
four-category summary contract expects a concise investor-oriented summary to
preserve. Material facts are stratified as `critical`, `important`, or
`optional`, and results are reported separately by stratum instead of only as
one fraction that treats all transcript details as equally valuable.

### 4C.1: Fixed-source, fixed-summary, fixed source-derived questions

Hold the transcript, manually reviewed structured summary, and source-derived
question bank fixed. Questions are atomic closed propositions with separate
human-annotated gold answers for the source and summary contexts. Each question
is one benchmark sample with two independent trials: one receives the question
and complete source; the other receives the same question and locked summary.
Neither trial sees either gold label or the other context.

Answers use exact semantics: `yes` means the supplied context supports the
proposition, `no` means it contains enough information to contradict it, and
`idk` means it neither supports nor contradicts it. Include true propositions,
false propositions, and deliberately unanswerable controls so a model that
defaults to `yes` cannot appear reliable. The structured response is exactly:

```json
{
  "answer": "yes"
}
```

`answer` is one concrete enum value, with no explanation, evidence, confidence,
or extra property. Compare each trial only with its matching hidden gold label.
Report source- and summary-context accuracy and confusion matrices separately,
including counts, denominators, expected-answer, ticker, category, and
materiality breakdowns. This stage measures answerer reliability; it does not
yet produce a candidate-summary coverage score.

The runnable implementation is
`src/inspect_finance_evals/evals/milestone_04c1_fixed_question_coverage.py@fixed_question_coverage_answering`.
It uses frozen bank version `2.0.0`: 72 questions (24 per ticker), with two
isolated trials per question and 144 calls per complete epoch. Its manifest,
banks, locked structured summaries, and adjudication guide live in
`data/qag_coverage_benchmark/v1/`; the manifest references digest-locked source
transcripts in `data/earnings_call_transcripts/`. Generation uses temperature
zero and the strict `milestone_04c1_answer` schema. Run it sequentially with
`--max-samples 1 --max-connections 1`, retain all sample logs, and limit
interpretation to answering calibration over these frozen artifacts and the
recorded model configuration.

#### Run the eval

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

### 4C.2: Fixed-source, fixed-summary, source-derived question generation

Keep the same source and summary fixed, but ask candidate models to generate
closed questions from the source. All valid source-derived propositions should
have a source-context answer of `yes`; downstream summary answers may be `yes`,
`no`, or `idk`.

Question generation has many valid outputs, so exact-string scoring is not
appropriate. Manually inspect answerability, atomicity, factual correctness,
materiality, category breadth, redundancy, and whether generated questions
cover the human-authored material-fact inventory. Initial scoring may remain
entirely manual until a defensible semantic comparison method is established.

The runnable implementation is
`src/inspect_finance_evals/evals/milestone_04c2_source_question_generation.py@source_question_generation`.
One complete epoch contains three source-only calls: one each for the locked
AAPL, MSFT, and GOOG transcripts. The locked summary is not included in the
generation prompt, and the source-`yes` subset of the 4C.1 human inventory is
retained only as hidden review metadata.

Each call targets about 20 propositions and accepts 16 through 24 under the
strict `milestone_04c2_source_questions` schema. The response is exactly one
object with a `questions` array. Every item contains only `proposition`,
`category`, `materiality`, and `source_evidence`. Generation uses temperature
zero without a task-level output-token cap, leaving the output limit to the
selected model and provider. Run sequentially with
`--max-samples 1 --max-connections 1`, retain every sample log, and use
`--sample-id aapl-source-question-generation`,
`--sample-id msft-source-question-generation`, or
`--sample-id goog-source-question-generation` to run one transcript.

Automatic scoring is limited to JSON, schema, count, enum, and evidence-
reference diagnostics. This stage does not run question answering and does not emit an
aggregate coverage score. Review semantic support, evidence
sufficiency, atomicity, factual fidelity, category, materiality, duplication,
set breadth, prioritization, redundancy, and human-inventory matches using
`data/qag_coverage_benchmark/v1/4C2_REVIEW.md` and
`4C2_REVIEW_RECORD_TEMPLATE.md`. Comparisons include only 4C.1 propositions
whose source-context answer is `yes`; ambiguous or multiply matched facts
remain for manual adjudication.

#### Run the eval

```sh
uv run inspect eval src/inspect_finance_evals/evals/milestone_04c2_source_question_generation.py@source_question_generation \
  --model ollama/gemma4:e2b --max-samples 1 --max-connections 1
```

### 4C.3: Fixed-source, fixed-summary, fixed summary-derived questions

Use the same paired-context answering experiment as 4C.1, but derive the fixed
closed questions from claims in the locked summary. Each question remains one
sample with separately adjudicated source and summary gold answers and two
independent trials. Summary-derived propositions should ordinarily be `yes`
against the summary; their source answers reveal whether the summary claim is
supported, contradicted, or unanswerable from the source.

Report source- and summary-context answering accuracy separately. This isolates
alignment-question answering from the later problem of generating or
decomposing summary claims.

#### Run the eval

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

### 4C.4: Fixed-source, fixed-summary, summary-derived question generation

Keep the source and summary fixed, but ask candidate models to generate closed
questions from the summary. All valid summary-derived propositions should have
a summary-context answer of `yes`; source answers may be `yes`, `no`, or `idk`.

Manually inspect whether generation captures the summary's material factual
claims, preserves numbers, entities, relationships, and temporal status,
produces atomic answerable propositions, and avoids duplicates or invented
claims. As in 4C.2, scoring may remain manual while the project learns what a
useful generated-question rubric requires.

The runnable implementation is
`src/inspect_finance_evals/evals/milestone_04c4_summary_question_generation.py@summary_question_generation`.
One complete epoch contains three summary-only calls, one each for the locked
AAPL, MSFT, and GOOG summaries. The visible prompt contains the four category
texts but excludes citations, transcripts, 4C.3 banks, controls, gold labels,
and annotations.

Each call requests 4 through 12 propositions and targets approximately eight.
The strict `milestone_04c4_summary_questions` schema constrains only the JSON
shape: one `questions` array whose items contain exactly `proposition` and
`category`. It deliberately omits array-cardinality keywords because Ollama
does not reliably enforce them. Post-generation diagnostics retain the actual proposition count,
4-through-12 compliance, category enum validity, one presence value per category,
and `all_categories_present`. Missing categories
or an out-of-range count remain distinct from JSON validity.

Run one sequential three-sample epoch each for `ollama/gemma4:e2b` and
`ollama/gemma4:e4b`, retaining complete logs. Manually review all six
inventories for support, atomicity, fidelity, category correctness, duplication,
set breadth, redundancy, and semantic recovery of only the eight positive 4C.3
items per ticker. Exclude all controls. These structural and manual diagnostics
do not answer generated propositions or produce an aggregate alignment score.

#### Run the eval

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

### 4C.5: Fixed-source, fixed-summary, end-to-end QAG

After 4C.1 through 4C.4 characterize answering and generation, compose both QAG
paths while keeping the source and summary fixed.

For coverage, generate questions from the source; each should answer `yes`
against the source. Answer every generated question independently against the
source and summary. The comparison yields a coverage score, while the retained
source answers reveal question or answering failures that would otherwise
contaminate it.

For alignment, generate questions from the summary; each should answer `yes`
against the summary. Answer every generated question independently against the
summary and source. The comparison yields an alignment score, while the
retained summary answers expose generation or answering failures.

Preserve every generated question, both context-specific prompts and answers,
model settings, and intermediate comparison. Interpret coverage and alignment
in light of the reliability measured in 4C.1 through 4C.4 rather than treating
either score as ground truth.

#### Run the eval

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

### Optional independent baseline

After the QAG path is established, one non-generative factual-alignment
baseline, such as an NLI- or alignment-model metric, may be compared against it.
ROUGE or semantic-similarity scores may be retained as secondary diagnostics,
but they will not be treated as primary measures of factual accuracy or summary
quality.

### What this isolates

- Source-context answering separately from summary-context answering
- Fixed-question answering before question-generation variability
- Coverage-question generation separately from alignment-question generation
- `yes`, `no`, and `idk` confusion rather than a binary correct/incorrect view
- Component failures separately from end-to-end coverage and alignment scores

## 4D: Model-Generated Summaries with End-to-End QAG

### Entry criteria and transition

Milestone 4D begins only after 4C records answering accuracy, question-
generation behavior, known blind spots, ambiguous cases, and conditions that
still require human review. No QAG component is assumed universally reliable;
4C's measured limitations must accompany every interpretation in 4D.

### What changes

This stage removes the fixed-summary constraint. A candidate model generates a
structured summary from the fixed source transcript. End-to-end QAG then:

1. Generates closed questions from the source and answers them against the
   summary to estimate coverage. Source-context answers are also retained as a
   control.
2. Generates closed questions from the generated summary and answers them
   against the source to estimate alignment. Summary-context answers are also
   retained as a control.

The initial comparisons may continue to use:

- `ollama/gemma4:e2b`
- `ollama/gemma4:e4b`

Both models summarize the same three frozen transcripts with the 4A.1
structured contract. Preserve the generated summary, all generated questions,
every source and summary answer, coverage and alignment calculations,
deterministic telemetry, and complete model records. Do not collapse them into
one opaque summary-quality score.

### Result interpretation

The first model comparison should answer diagnostic questions such as:

- Which material source-derived questions receive `yes`, `no`, or `idk` from
  the generated summary?
- Which summary-derived propositions receive `yes`, `no`, or `idk` from the
  source?
- Do source and summary control answers indicate that the QAG answerer or
  question generator failed before the summarizer is blamed?
- Are observed model differences larger than the evaluator uncertainty measured
  in 4C?

The evaluator's known weaknesses from 4C must accompany conclusions about the
summarizers. A score difference smaller than observed evaluator variability is
not meaningful. Component disagreement remains a review signal rather than
being silently resolved by averaging.

### What this isolates

- Summary-generation variability added after evaluator calibration
- End-to-end coverage and alignment over previously unseen summaries
- Summarizer failures separately from known QAG component limitations
- Per-question traces that explain aggregate coverage and alignment differences

### Run the eval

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

#### Extracting Milestone 4D coverage and alignment details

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

## 4E: Multi-Company News Summarization

### What changes

This stage transfers the evaluation approach from long earnings-call
transcripts to financial news. It adds one frozen article for each target
ticker: AAPL, GOOGL, and MSFT. The preferred articles should discuss the target
company materially while also mentioning other companies, comparable financial
figures, or sector-level developments.

The task should be explicitly ticker-directed, for example asking for the
article's implications for AAPL rather than requesting an undirected article
summary. This makes relevance and entity attribution part of the task contract.

### Acquisition and validation checkpoint

Before the task or labels are finalized, the available DefeatBeta news data
must be inspected for:

- Stable article identity, publication metadata, and complete readable content
- Material discussion of the target ticker
- Mentions of at least one useful comparator or other company
- Numbers or claims whose company attribution can be verified
- Article size relative to local-model context limits
- Terms or practical constraints governing frozen local use

If suitable comparable articles are not available, the acquisition choice and
task contract should be revised explicitly rather than silently accepting weak
fixtures.

### Entity-attribution evaluation

The evaluation should determine whether:

- Facts about another company are incorrectly attributed to the target
- Comparative values remain attached to the correct subject and comparator
- Sector-level claims are rewritten incorrectly as ticker-specific facts
- Journalistic analysis is presented incorrectly as company-issued guidance
- The summary remains relevant to the requested ticker

The controlled-error benchmark should be extended with company-name swaps,
transposed figures, removed comparison language, and other natural
entity-attribution errors before the evaluator is trusted on model-generated
news summaries.

### What this isolates

- Transfer of the evaluation method to a shorter and differently structured
  document
- Ticker-directed relevance
- Entity and numeric attribution in multi-company material
- Whether an evaluator validated on transcripts generalizes to financial news

### Run the eval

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

#### Extracting every QAG numerator and denominator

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

## 4F: Evaluator Nondeterminism and Judge Experiments

### What changes

The final stage treats evaluator behavior as the subject of experimentation.
It uses repeated runs and different summarizer/evaluator pairings to build
intuition about model-based scoring rather than merely producing a leaderboard.

A useful comparison matrix is:

| Summary model | Evaluator | Condition |
| --- | --- | --- |
| Gemma | Gemma | Same-model evaluation |
| Gemma | Qwen | Cross-model evaluation |
| Qwen | Gemma | Cross-model evaluation |
| Qwen | Qwen | Same-model evaluation |

Repeated evaluations should hold the summary fixed so evaluator variance is not
confounded with summarizer variance. Separate experiments may then repeat
summary generation while holding the evaluation procedure fixed.

### Questions to investigate

- Does the same model score its own summaries more favorably?
- Which questions, classifications, or evidence selections change across runs?
- Are coverage and alignment equally stable?
- Does disagreement concentrate around omissions, implicit claims, or
  materiality judgments?
- Do cross-model judges share errors or provide genuinely independent signals?
- How large must a score difference be before it exceeds observed evaluator
  variation?
- Does an independent alignment metric agree with either local judge on the
  controlled-error benchmark?

### Human calibration

A small stratified set should receive manual review. It should include both
models, both document types, controlled error classes, strong and weak outputs,
same-model and cross-model disagreements, and borderline coverage cases.

Human review is used to evaluate the automated metrics, not necessarily to
replace them for every run. The review should identify which evaluator is
reliable for each error type, where automation remains ambiguous, and which
diagnostics are safe to use for future regression testing.

### What this isolates

- Evaluator variance independently of summary-generation variance
- Same-model judge bias and shared blind spots
- Agreement and disagreement between complementary metrics
- The limits of conclusions supported by a small local-model experiment

## Candidate Result Profile

The exact Inspect score representation will be selected during implementation,
but the conceptual output should resemble a profile rather than a scalar:

```text
json_validity
schema_validity
citation_validity
numeric_fidelity
entity_attribution
critical_fact_coverage
important_fact_coverage
optional_fact_coverage
claim_alignment
concision
```

If a later experiment needs a pass condition, a conservative policy may require
valid output, complete critical-fact coverage, and factual alignment above a
validated threshold. Such a policy must not erase the underlying diagnostics or
average away a material hallucination.

## Implementation Sequence

Within each sub-milestone, follow the existing incremental pattern where it
applies:

1. Finalize the task or evaluator contract using the frozen fixtures.
2. Create deterministic tests or controlled examples with known expectations.
3. Implement the smallest independently runnable Inspect task or scorer needed
   for that stage.
4. Verify task discovery, frozen references, and diagnostic output.
5. Run the current stage, inspect every failure, and record what was learned
   about both the summarizer and evaluator.
6. Proceed only after the current source of variability is understood well
   enough to interpret the next one.

Finer sub-milestones should be introduced when a stage would otherwise add
question generation, answer judgment, a new metric, and a new document type at
the same time.

## Planned Models and Experiment Review

The initial summarization and local-judge experiments use:

- `ollama/gemma4:e2b`
- `ollama/qwen3.5:4b`

For each experiment, record or hold constant the fixture and benchmark version,
model tag and available digest, prompt and eval code, generation settings,
evaluator settings, question bank or generation procedure, number of epochs,
and sample order. Record runtime errors and unscored samples alongside semantic
results.

Model-based evaluation adds an additional reproducibility requirement: preserve
the exact evaluator inputs and outputs, not merely the final metric values.

## Related Planning Artifacts

- The overall progression is described in `Learning-Progression-Plan.md`.
- The preceding extraction-robustness progression is described in
  `Milestone-03-Details.md`.
- No OpenSpec change for Milestone 4 has been proposed yet.
