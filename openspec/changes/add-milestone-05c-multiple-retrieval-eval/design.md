# Design

## Context

Milestone 5B already provides a frozen three-tool financial world, automatic tool choice, an explicit bounded loop, natural no-call stopping, trace extraction, and component scoring. Its cases require at most one fact. Milestone 5C can reuse those contracts and fixture records, but its ground truth and scorer must represent a set of independently required calls and an unordered collection of final results without losing duplicates.

Inspect can expose the same tools across repeated generations and can resolve multiple native calls emitted in one assistant message. The harness must therefore count calls independently of generations and avoid treating emission order as correctness. As in 5B, provider-level structured decoding during tool-enabled generations could interfere with native calls, so final JSON compliance remains natural behavior.

## Goals / Non-Goals

**Goals:**

- Attribute failures separately to incomplete retrieval, irrelevant retrieval, call duplication, identity confusion, grounding, and structured-output adherence.
- Support sequential or same-message independent calls without imposing a preferred order.
- Preserve every returned result entry before grouping by request identity so duplicates and conflicts remain observable.
- Give a model bounded recovery opportunities appropriate to a maximum of three required calls.

**Non-Goals:**

- Testing comparisons, rankings, threshold selection, arithmetic, dependent planning, or error-recovery policies introduced in later Milestone 5 stages.
- Treating array order or call order as task correctness.
- Provider-enforcing or repairing the final JSON.
- Changing the behavior or baselines of Milestones 5A and 5B.

## Decisions

### Use a balanced 12-case retrieval-only matrix

The locked dataset will contain six same-tool and six mixed-tool samples. Within each half, four cases will require two facts and two cases will require three facts. Same-tool cases will cover repeated metric, profile, and price retrievals with distinct canonical arguments. Mixed-tool cases will cover each two-tool pairing and at least one case using all three tools.

Every sample will have a known minimum of two or three successful calls. Cases will not request two profile fields available from one profile record, because that would ask for multiple returned values without requiring multiple independent retrieval calls. All required fixture records will be successful; unavailable data, unsupported requests, transient failures, and dependent recovery remain isolated elsewhere.

Alternative: include comparisons and rankings from the milestone examples. Rejected because a correct evidence set followed by an incorrect comparison would confound retrieval reliability with analysis.

Alternative: include multi-fact unavailable-data cases. Rejected for the initial 5C benchmark because partial-success output semantics and error recovery would overlap 5E and obscure complete evidence acquisition.

### Reuse the 5B fixture and tool contracts through shared helpers

5C will expose exactly the 5B financial metric, company profile, and market price interfaces over the existing versioned fixture. Shared fixture records, tool definitions, serialization, and trace helpers may be extracted into a neutral module if doing so leaves the existing 5B API, task behavior, and tests unchanged. The 5C case manifest will provide its own stable questions and ground truth rather than modifying the 5B case list.

Alternative: copy all fixture and tool code into the 5C module. Rejected because duplicate contracts can drift, although a thin 5C wrapper remains appropriate for its larger budgets and metadata.

### Assign prompt-visible request IDs and use a minimal result entry

Each requested fact will be labeled with a stable, human-readable `request_id`, such as `aapl_ttm_revenue`. The ID is an output association key, not a tool argument. The initial prompt will list every requested fact with its ID and require one result per ID.

The only final shape is:

```json
{
  "results": [
    {"request_id": "aapl_ttm_revenue", "value": "<exact displayed value>"},
    {"request_id": "msft_sector", "value": "<exact displayed value>"}
  ]
}
```

The array is semantically unordered. Entries repeat neither tool arguments nor source metadata, keeping the final obligation focused on identity preservation rather than copying evidence envelopes.

Alternative: require full ticker, metric, period, date, and kind fields in every entry. Rejected because it adds a larger schema-construction task without improving whether the requested values remain correctly associated.

Alternative: use an object keyed dynamically by request ID. Rejected because an array preserves duplicate IDs and unexpected entries for diagnosis, whereas object parsing can overwrite duplicate keys.

### Separate structural schema validity from semantic collection validity

The prompt-stated structural contract requires one top-level `results` array and entries containing exactly non-empty string `request_id` and `value` fields. It does not make request IDs an enum and does not enforce the expected array length. An empty array or an entry with an unexpected non-empty ID can therefore be structurally valid but semantically incomplete or incorrect.

The scorer will first retain the parsed entry sequence, then group entries by `request_id`. It will never convert directly to a single-value dictionary. Diagnostics will include expected IDs missing, expected IDs uniquely correct, expected IDs with wrong values, swapped expected values, unexpected IDs, duplicate IDs, conflicting duplicate values, and entries unsupported by retrieved evidence.

Returned-result recall is the number of expected IDs represented exactly once with the expected value divided by the number of expected IDs. Returned-result precision uses that same numerator divided by the total number of returned entries, so duplicates and unexpected entries lower precision. Empty denominators will use an explicit deterministic convention documented in scorer details; a nonempty expected set means recall is always defined.

Alternative: encode the ID enum and exact item count into a provider response schema. Rejected because it would collapse useful semantic errors into constrained generation behavior and prevent observing natural extras.

### Represent ground truth as request records plus a minimum call set

Each case will carry an ordered prompt presentation solely for readability, while scoring uses request IDs as keys and treats the final array as unordered. Every request record will include its ID, expected value, expected tool and arguments, the evidence field used to obtain the value, and source identity. The case will also store the deduplicated minimum successful call set.

Evidence recall will be the fraction of required request evidence obtained. Retrieved-evidence precision will be computed over successful relevant versus successful total retrieval calls; failed calls remain visible through separate protocol, execution, and recovery diagnostics. Duplicate identical calls and calls beyond the minimum will be counted independently so a broad profile payload or a failed attempt does not silently distort the metric.

A final entry is grounded only when its request ID maps to the expected fact and its exact value is supported by a successful matching call. Coincidentally correct output can pass value association while failing evidence and grounding.

### Extend the bounded natural-stopping loop to six calls and six tool generations

5C will retain the 5B stopping rule: the first assistant generation with no native call becomes final. It will permit at most six executed information calls and six tool-enabled generations. This provides one recovery attempt per fact in the largest three-fact cases while keeping trajectories finite. A generation may emit several independent calls; each attempted and executed call is counted and retained separately.

If either ceiling prevents normal completion, tools are removed and one additional unconstrained generation is allowed under the original prompt contract. This forced finalization is diagnostic and can never qualify as clean completion. No response schema is passed during normal or forced finalization.

Alternative: cap calls at the exact required count. Rejected because it prevents recovery from a malformed or mistaken call and would make 5C less comparable to 5B's bounded recovery behavior.

Alternative: require the model to emit all calls in one generation. Rejected because batching behavior is provider/model dependent and is not the capability under test.

### Score collection correctness without imposing order

`task_complete` requires all required evidence, exactly one correct grounded result for every expected ID, no duplicate or unexpected entry, structural validity, natural completion, and no unsupported result. Calls may occur in any order and entries may occur in any order.

`clean_completion` additionally requires no malformed, failed, incorrect, duplicate, unrelated, or beyond-minimum call and no forced finalization. `recovered_completion` identifies task completion after at least one incorrect or unsuccessful attempt. A valid recovery may complete the task even though it is not clean; extra successful irrelevant retrievals prevent clean completion and reduce retrieval precision.

Component scores will remain flat enough for Inspect aggregation, while detailed per-request and per-call classifications live in score metadata for trajectory review.

## Risks / Trade-offs

- **[Human-readable request IDs make association easier]** -> Accept this as part of the explicit output contract; the evaluation measures preservation of declared identities, not invention of labels.
- **[A broad profile response contains unrequested fields]** -> Score relevance at the call and requested-field levels; do not treat fields inherently returned by the narrow profile tool as agent-requested hallucinations.
- **[Multiple calls in one provider response are handled differently across models]** -> Accept both batched and sequential trajectories, retain raw provider evidence, and report protocol incompatibility separately.
- **[Six-call recovery headroom permits inefficient completion]** -> Separate task completion from clean completion, call efficiency, duplicates, and evidence precision.
- **[Structural validity can pass for an empty or semantically wrong collection]** -> Report semantic collection metrics independently; this separation is intentional and makes failure attribution clearer.
- **[Extracting shared 5B helpers could regress an established task]** -> Keep public behavior stable and run the complete 5A/5B suite alongside new 5C tests.

## Migration Plan

Add the 5C case manifest, task/solver/scorer, registration, tests, and documentation. Extract shared frozen-tool helpers only where tests demonstrate unchanged 5B behavior. Run deterministic contract, solver, and scorer tests first; then run a retained one-sample local smoke evaluation before the full 12-case baseline. Rollback removes the additive 5C task and any neutral helper extraction while preserving the existing 5A/5B interfaces and fixtures.
