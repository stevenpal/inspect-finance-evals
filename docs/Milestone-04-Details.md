# Milestone 4: Financial Summarization Details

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

### 4B.2: Single-mutation cases

Begin controlled-error testing with exactly one mutation per candidate summary.
Use separate variants for each error class so detection performance can be
attributed to a known capability. One example per class is sufficient for an
initial smoke test, but conclusions about reliability require multiple natural
examples of each important class across the frozen transcripts.

Single-mutation cases test whether the judge detects the known error, locates
the affected claim, assigns an appropriate type, and supplies transcript
evidence without flagging unchanged source-supported content.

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
- `ollama/qwen3.5:4b`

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
