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

- 4B stores supported baselines and controlled mutations in the same shape.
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

### What changes

This stage creates a small benchmark of manually reviewed summaries and
controlled mutations for each transcript. It evaluates candidate scorers, not
the summarization models.

The benchmark should include a supported baseline summary and variants with
one deliberate error at a time. Candidate error classes include:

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
detecting awkward prose.

### Evaluator measurements

The benchmark makes evaluator quality measurable through paired expectations:

```text
score(supported summary) > score(controlled-error variant)
```

Results should be analyzed using properties such as:

- **Sensitivity:** Does the evaluator detect the introduced error?
- **Specificity:** Does it avoid marking unchanged supported content wrong?
- **Repeatability:** Does the same input receive a stable result across runs?
- **Ranking reliability:** Does the supported summary outrank its mutation?
- **Error localization:** Does the evaluator identify the affected claim and
  relevant evidence?

This stage should favor per-error detection results over one average benchmark
score.

### What this isolates

- Whether an evaluator detects known financial-summary errors
- Which failure types a metric can and cannot distinguish
- Measurement noise versus summarizer behavior
- Whether apparent evaluator success depends on superficial mutation artifacts

## 4C: Question-Based Evaluator Validation

### What changes

This stage introduces model-based evaluation in controlled increments. It
begins with a fixed, manually verified question bank for each transcript rather
than asking a model to choose both the questions and the answers at once.

The fixed questions should represent atomic facts and distinguish their
materiality. A question bank may contain critical, important, and optional
facts covering consolidated results, major performance drivers, outlook, and
risks. Each question will have a frozen reference answer and auditable source
paragraphs.

The evaluator will answer each question using only a candidate summary and
return a constrained result such as:

```json
{
  "answer": "...",
  "status": "supported | contradicted | not_present",
  "summary_evidence": "..."
}
```

The fixed reference answer and controlled-error benchmark make it possible to
measure the evaluator's QA behavior before introducing generated questions.

### Generated coverage and alignment checks

After fixed-question answering is understood, the stage may add generated QAG
in separate steps:

1. Generate questions from the source to test coverage.
2. Generate questions or atomic claims from the summary to test alignment.
3. Require the evaluator to identify `supported`, `contradicted`, or
   `not_found` and provide source paragraphs or evidence spans.

Question-generation quality must itself be inspected. In particular, generated
source questions may overrepresent easy or incidental details rather than the
facts an investor would consider material. Generated questions should not
replace the fixed material-fact bank until their behavior is understood.

### Optional independent baseline

After the QAG path is established, one non-generative factual-alignment
baseline, such as an NLI- or alignment-model metric, may be compared against it.
ROUGE or semantic-similarity scores may be retained as secondary diagnostics,
but they will not be treated as primary measures of factual accuracy or summary
quality.

### What this isolates

- QA judgment before question-generation variability
- Coverage separately from contradiction and hallucination
- Omission separately from explicit factual conflict
- The materiality of fixed questions versus the selection behavior of generated
  questions
- The evaluator's ability to return inspectable evidence for its decisions

## 4D: Model-Summary Evaluation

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
variability should not be treated as a meaningful model difference.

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
