# Design

## Context

Milestone 4B established frozen transcripts and manually reviewed source-supported structured summaries, but its holistic-judge benchmark does not isolate QAG answering ability. Milestone 4C.1 must calibrate that component before later milestones add question generation or use QAG scores to evaluate summaries. See `proposal.md` for motivation and `specs/qag-coverage-evaluation/spec.md` for observable behavior.

The source transcript is substantially longer than its summary. A model may therefore answer the same proposition correctly from one context and incorrectly from the other. Those are separate evaluator behaviors, not evidence that either context is intrinsically better.

## Goals / Non-Goals

**Goals:**

- Measure fixed closed-question answering accuracy over long source and concise summary contexts.
- Preserve one benchmark sample per question while keeping its two answering trials independent.
- Distinguish explicit contradiction from insufficient context through locked `yes`/`no`/`idk` semantics.
- Expose per-label answer bias and context-length sensitivity through gold comparisons and confusion matrices.
- Keep every failure reconstructable without exposing gold annotations to the evaluator.

**Non-Goals:**

- Generating questions or evaluating question-generation quality.
- Calculating an end-to-end coverage or alignment score.
- Evaluating the 4B mutation candidates or arbitrary model-generated summaries.
- Asking the evaluator to compare a candidate answer with a supplied reference answer.
- Establishing universal materiality weights or research-grade QAG validity.

## Decisions

### Represent one question as one sample with two independent trials

Each dataset item is one source-derived closed proposition. Its hidden metadata contains `source_expected_answer` and `summary_expected_answer`. Execution invokes the answerer once with the complete transcript and once with the locked structured summary. The two prompts share instructions and question identity but not conversation state or prior output.

Representing the trials as separate samples was rejected because the benchmark unit under review is the question and its paired behavior across contexts. Combining both contexts into one prompt was rejected because the model could compare them or transfer information, invalidating independent measurement.

### Use propositions that admit yes, no, or idk

Rewrite open fact questions such as “What revenue did Apple report?” into closed propositions such as “Did Apple report June-quarter revenue of $109.4 billion?” A `yes` question is directly supported. A `no` control is contradicted by available context, such as a deliberately incorrect amount. An `idk` control is neither established nor refuted by the supplied context.

`no` and `idk` are not interchangeable: absence of evidence is insufficient for `no`. The authoring guide and examples must enforce this boundary in both source and summary annotations.

### Annotate source and summary gold answers independently

Human review assigns both labels from the actual frozen context. Source-derived true propositions will commonly be `yes` for the transcript, while summary answers may be `yes` or `idk` depending on compression. Negative controls may be `no` where a context establishes an incompatible value and `idk` where it does not contain enough information.

Deriving the summary label automatically from the source label was rejected because omission changes answerability. Supplying either gold value or the open-question reference answer to the evaluator was rejected because that changes the task into reference-conditioned verification.

### Lock one transcript and one source-supported summary per ticker

Use the three existing frozen transcripts and the corresponding manually reviewed 4B protocol-v2 source-supported structured summaries. Record content digests in the 4C.1 manifest so source and summary identities fail closed if bytes change.

The nine single-mutation and six multi-mutation candidates are excluded. They test candidate error sensitivity rather than the baseline answerer calibration defined here.

### Balance diagnostic value rather than force equal labels

Retain a bounded, completely reviewable bank per transcript with all three expected answers represented across the paired trials. Include material true propositions, contradicted facts, and unanswerable controls. Report the observed distributions and per-label metrics instead of forcing an artificial one-third quota that could distort materiality.

An all-true bank was rejected because a model that defaults to `yes` could appear accurate. Arbitrary trivia controls are allowed only when their expected `idk` status is unambiguous and their purpose is documented.

### Lock a minimal one-field response contract

Use exactly:

```json
{
  "answer": "yes"
}
```

The schema constrains `answer` to the enum `yes`, `no`, or `idk`.
Provider-assisted structure constrains output where supported; pure validation still checks raw JSON, exact keys, and the enum without repair. Explanations, evidence, and confidence are excluded because this experiment measures answer classification and extra fields introduce additional generation tasks.

### Score trials separately and join them at the question record

Each trial compares its predicted enum only with its matching hidden gold enum. The retained question record contains source and summary trial results side by side. Aggregation reports separate accuracy, confusion matrices, and per-label recall by context, plus ticker, category, and materiality strata.

The summary trial's predicted `yes` rate is not labeled a coverage score in 4C.1. It is meaningful only after answering reliability has been characterized and later question-generation stages define the question population.

### Preserve hidden metadata boundaries and complete audit records

Visible input contains fixed instructions, one proposition, and exactly one serialized context. Hidden metadata contains both gold answers, evidence, category, materiality, context digests, and annotation provenance. Records retain both prompts and all raw, parsed, diagnostic, expected, and predicted values.

### Use gemma4:e2b for the required local calibration epoch

Designate `ollama/gemma4:e2b` as the local evaluator required for milestone acceptance. A complete sequential epoch over the 72-question bank produces 144 independent trials and is sufficient to exercise the retained-record, adjudication, and reporting workflow without imposing the substantially longer local runtime of `gemma4:e4b`.

Larger local models may be run as optional comparisons, but they are not required for milestone 4C.1 acceptance. This choice limits the findings to the designated e2b model and does not change the model-agnostic benchmark or response contract.

## Risks / Trade-offs

- **[A proposition can be interpreted differently from its annotation]** -> Require atomic wording, evidence-linked human review, debatable-item notes, and question versioning.
- **[`no` and `idk` can be confused by annotators or models]** -> Lock definitions and representative boundary examples, then report their confusion directly.
- **[Long-source failures may reflect retrieval rather than semantic answering]** -> Treat source-context accuracy as an empirical capability result and compare it with summary-context accuracy without collapsing them.
- **[Controls can be too easy or unnatural]** -> Keep them financially plausible where practical, document their diagnostic purpose, and preserve question-level results.
- **[One sample requires two model calls]** -> Retain trial-level runtime errors independently so one failed call does not erase the other result.
- **[A small fixed bank may not generalize]** -> Limit conclusions to these transcripts, summaries, questions, models, and settings; later stages add generation variability only after calibration.
- **[Existing implementation follows the superseded reference-conditioned design]** -> Reset implementation tasks and replace incompatible fixtures, validators, and tests during apply.

## Migration Plan

1. Replace the open-question, reference-answer, baseline-vector, mutation-override, and 4B-candidate contracts with closed propositions, dual gold labels, and fixed context identities.
2. Rewrite and human-review the three banks, explicitly checking `yes`, `no`, and `idk` semantics against both frozen contexts.
3. Replace the three-field response contract with the exact one-field enum object and pure diagnostics.
4. Build one Inspect sample per question with isolated source and summary trials and context-specific scoring.
5. Add separate source and summary aggregation, confusion matrices, and complete audit records.
6. Run tests, strict OpenSpec validation, and one sequential calibration epoch; adjudicate every malformed response and disagreement.

Rollback consists of removing the 4C.1 task and revised benchmark. The frozen transcripts and 4B source-supported summaries remain unchanged.
