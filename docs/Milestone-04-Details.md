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
+-- 4D Model-summary evaluation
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

This stage evaluates QAG as a decomposed alternative or complement to the
holistic judge. QAG is closer to deterministic evaluation because it converts
one broad judgment into narrower comparisons with inspectable inputs and
outputs, but it remains model-based. Question selection, materiality, reference
answers, answering, comparison, and evidence selection can each fail.

Coverage and alignment each contain a generation task and an answering task:

```text
Coverage:  source transcript --> questions and reference answers
           candidate summary  --> answers to those questions --> compare

Alignment: candidate summary  --> questions and asserted answers
           source transcript  --> answers to those questions --> compare
```

These four model capabilities must first be evaluated separately with the
other inputs locked down. Only after their behavior is understood should they
be composed into an end-to-end generated-QAG pipeline. The 4B source-supported and
mutated summaries remain fixed test inputs so holistic judging and QAG can be
compared on the same underlying errors.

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

### 4C.1: Fixed-question coverage answering

Begin with a manually verified bank of approximately 30 material questions per
transcript. This is a practical target rather than a claim that every transcript
has exactly 30 material facts. Questions should represent atomic facts,
distinguish critical, important, and optional materiality, and cover
consolidated results, major performance drivers, outlook, and risks. Each
question has a stable identity, frozen reference answer, and auditable source
paragraphs. The bank should be small enough for complete review and broad
enough to expose meaningful omissions in the four-category summary contract.

At evaluation time, the model receives a fixed question, its frozen source
reference answer, and the candidate summary. The transcript is withheld
because the property under test is whether the summary contains the information
needed to answer the question consistently with that reference. The model
returns a constrained result such as:

```json
{
  "answer": "...",
  "status": "supported | contradicted | not_present",
  "summary_evidence": "..."
}
```

`supported`, `contradicted`, and `not_present` remain separate because an
omission differs from an explicit conflict. Compare the response with the
frozen reference answer and controlled benchmark label. In particular, an
omission mutation should normally produce `not_present`, a contradictory
mutation should produce `contradicted`, and the source-supported baseline should
produce `supported`.

Report coverage separately for critical, important, and optional questions,
including counts and denominators. Preserve per-question results and category
breakdowns; do not let an optional-fact average conceal a missed critical fact.
The initial milestone does not need to defend universal materiality weights or
produce a single publication-grade composite score.

### 4C.2: Coverage question generation

With coverage answering held fixed, give the model the source transcript and
ask it to select a bounded bank of approximately 30 atomic questions with
reference answers, materiality labels, and supporting source paragraphs. The
task is content selection, not exhaustive fact enumeration. Evaluate whether
each generated item is answerable, correct, evidence-backed, atomic, and
investor-material; whether the complete set covers the required categories and
human-authored material-fact inventory; and whether it contains redundant or
easy but incidental questions.

Question generation cannot generally use exact-string matching because many
different questions are valid. Use the fixed human question bank and material-
fact inventory for semantic coverage analysis and a small human-adjudicated set
for question quality. Generated questions do not replace the fixed bank until
their selection behavior is understood.

Measure generated-bank selection through critical-, important-, and optional-
fact recall, category balance, redundancy, unsupported-question rate, and the
rate of incidental questions. An inventory-unmatched question is a review item,
not automatically an error, because it may expose a legitimate material fact
missing from the inventory. The 4B omission labels provide an additional
case-level diagnostic: the generated bank should select a question capable of
exposing each contract-relative material omission, or the downstream coverage
answerer cannot detect it.

### 4C.3: Fixed-question alignment answering

Lock down human-authored or controlled summary-derived questions, the answer
asserted by the candidate summary, the source-supported answer, and adjudicated
source evidence. The evaluator receives the fixed question and source
transcript and answers from the source. Comparing that answer with the
summary's asserted answer tests whether the summary claim is `supported`,
`contradicted`, or `not_found` without also testing claim decomposition.

This stage should include the 4B numeric, entity, segment, temporal,
relationship, and unsupported-causality mutations so alignment behavior can be
measured by error class.

### 4C.4: Alignment question or claim generation

With source answering held fixed, give the model a candidate summary and ask it
to decompose every material factual assertion into atomic questions or claims
with the answer asserted by the summary. Evaluate whether all material claims
are captured, each item is atomic and checkable, meaning is preserved, numeric
values and entities remain attached correctly, historical and forward-looking
status survives decomposition, and no duplicate or invented claims appear.

As with coverage generation, several decompositions may be valid. Compare the
generated set with a human-authored atomic-claim inventory and adjudicate a
small representative set rather than requiring one exact serialization.
Use the 4B present-claim mutation labels as direct probes: decomposition should
retain the mutated number, entity, segment, temporal status, relationship, or
causal assertion rather than silently correcting or dropping the error before
source answering can evaluate it.

### 4C.5: End-to-end QAG and comparison with 4B

After the four component capabilities meet defined acceptance criteria, compose
the generated coverage and alignment paths. Preserve every generated question,
reference or asserted answer, evaluator answer, comparison result, evidence
span, and model response so end-to-end failures can be attributed to question
selection, reference-answer generation, answering, comparison, or evidence
selection.

Compare holistic judging and QAG on the same clean, single-mutation, and
multi-mutation cases. The expected outcome is a measured capability profile,
not necessarily one universally superior evaluator. One approach may have
better recall while another has better precision or may be more reliable for a
particular error class.

### Optional independent baseline

After the QAG path is established, one non-generative factual-alignment
baseline, such as an NLI- or alignment-model metric, may be compared against it.
ROUGE or semantic-similarity scores may be retained as secondary diagnostics,
but they will not be treated as primary measures of factual accuracy or summary
quality.

### What this isolates

- Coverage answering before coverage-question generation variability
- Alignment answering before summary-claim decomposition variability
- Coverage separately from contradiction and hallucination
- Omission separately from explicit factual conflict
- The materiality of fixed questions versus the selection behavior of generated
  questions
- The evaluator's ability to return inspectable evidence for its decisions
- Component failures separately from end-to-end QAG behavior

## 4D: Model-Summary Evaluation

### Entry criteria and transition

Milestone 4D begins only after 4B and 4C establish which evaluator components
are sufficiently reliable for each intended use. The transition must record:

- Holistic-judge recall, precision, specificity, localization, evidence
  accuracy, and repeatability by error class
- The same results for fixed and generated QAG where comparable
- Question- and claim-generation quality, including material-fact coverage and
  redundancy
- Known blind spots, ambiguous cases, and conditions requiring human review
- Evaluator variance large enough that smaller model-score differences should
  not be interpreted as meaningful

No evaluator must be declared universally best. The validated 4D profile may
combine deterministic telemetry, fixed material-fact coverage, selected QAG
components, and a holistic judge only for error classes on which each has shown
useful behavior.

### What changes

After the evaluator demonstrates useful behavior on controlled examples, this
stage applies the validated metric profile to summaries generated by the local
models. The initial comparisons continue to use:

- `ollama/gemma4:e2b`
- `ollama/qwen3.5:4b`

Both models will summarize the same three frozen transcripts with the structured
contract defined in 4A.1. The evaluation will preserve deterministic checks, fixed
material-fact coverage, factual-alignment results, and evidence traces rather
than collapsing them into one quality score.

### Result interpretation

The first model comparison should answer diagnostic questions such as:

- Does a model cover critical facts while omitting optional details?
- Are its numbers and company or segment attributions correct?
- Does it distinguish historical results from management outlook?
- Are unsupported claims concentrated in particular kinds of content?
- Do deterministic failures agree with or expose gaps in model-based scores?
- Which outputs require human review because evaluators disagree?

The scorer's known weaknesses from 4B and 4C must accompany conclusions about
the summarizers. A score difference smaller than the evaluator's observed
variability should not be treated as a meaningful model difference. Disagreement
between validated components should be retained as a review signal rather than
silently resolved by averaging.

### What this isolates

- Applying a tested evaluator to previously unseen model summaries
- Comparing local models on a multidimensional quality profile
- Separating summarizer failures from known evaluator limitations
- Using evidence and per-question traces to explain aggregate differences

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
