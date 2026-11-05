# Design

## Context

Milestone 4B.2 stores three frozen source-supported candidates and nine single-mutation candidates in one manifest and evaluates all twelve through one prompt, response schema, solver, and scorer. Its deterministic matcher uses category-and-type equality in stable list order, which is sufficient for one known error but cannot reliably assign multiple same-category/same-type findings. The two retained smoke runs also show that terse taxonomy definitions leave reasonable classifications ambiguous, especially for omissions.

The three source-supported fixture files are already manually adjudicated and digest-locked. The evaluator-facing protocol and benchmark metadata are versioned, and the current design prohibits presenting results from different protocol revisions as directly comparable. See `proposal.md` for why the next experiment repairs the rubric while adding multi-mutation cases.

## Goals / Non-Goals

**Goals:**

- Make each expected classification defensible from evaluator-visible instructions.
- Preserve isolated single-mutation controls for every constituent multi-mutation error.
- Exercise same-category search, cross-category search, salience masking, and taxonomy overlap with six reviewable combinations.
- Resolve multi-error assignments deterministically and retain the values used for every assignment.
- Keep the complete local smoke run small enough for a learning project.

**Non-Goals:**

- Proving production reliability or selecting a production evaluator.
- Optimizing the rubric against repeated trial runs until all nine controls pass.
- Adding error types, exhaustively covering pairwise combinations, or balancing every type and company.
- Requiring multiple epochs or executing both Gemma sizes for milestone acceptance.
- Replacing human adjudication with a second learned judge.

## Decisions

### Create benchmark and protocol revision 2 while preserving clean fixture bytes

Create a new benchmark revision for the repaired rubric and 18-case dataset. Reuse the three source-supported JSON files byte-for-byte, but version the manifest, evaluator protocol, single-mutation labels and any revised mutation fixtures, and multi-mutation fixtures together. Retain protocol-v1 logs as historical observations and never aggregate them with protocol-v2 results.

This permits the ambiguous omission case and any other label not entailed by the repaired rubric to change without silently rewriting the meaning of the completed 4B.2 run. A separate protocol-v2 run of only the twelve earlier cases was considered but rejected: the single controls can be rerun in the same 18-case 4B.3 execution.

### Make taxonomy selection hierarchical without changing the response enum

Keep the existing nine response values and schema shape. Expand the prompt with operational boundaries and a most-specific-type rule:

1. Wrong company and wrong product/segment take precedence for attribution defects, including when a transcript-supported quantitative value is assigned to the wrong product or segment; incorrect numeric value applies when the value itself conflicts for the correctly attributed entity.
2. Historical-as-guidance and guidance-as-achieved take precedence for actual-versus-forecast defects.
3. Unsupported causal claim applies only to an explicit unsupported causal assertion.
4. Reversed relationship covers other inverted relations when no more specific type applies.
5. Irrelevant detail applies to present content that fails the named category requirement.
6. Material omission applies only when absent content leaves the category below its visible minimum requirement.

Tell the evaluator to report one most-specific classification per underlying defect while still enumerating distinct defects. This reduces classification noise without changing downstream response parsing.

An unrestricted multi-label response was rejected because it would obscure whether the evaluator found two defects or assigned two names to one defect. Collapsing the taxonomy into broader families was rejected because this milestone is specifically useful for learning where fine-grained classification fails.

### Treat materiality as contract-relative

Adjudicate an omission against the visible four-category task contract, not against every decision-useful statement in the transcript or a hidden reference preference. Revise the existing AAPL omission candidate if its remaining risk content still satisfies the visible `risk_or_uncertainty` requirement. Record the specific unmet category requirement in the hidden maintenance notes, while keeping that answer out of evaluator input.

This intentionally makes omission coverage narrower. A hidden required-facts list was rejected because the evaluator could not infer it fairly unless it was exposed, and exposing per-case requirements would turn holistic discovery into targeted checking.

### Represent every mutation case with a label list and stable mutation identities

Normalize mutation metadata so both single- and multi-mutation cases carry `hidden_labels`, an ordered non-empty list. Each label retains the existing fields and adds a stable mutation identity that links a combined error to exactly one single-mutation control. Single cases have one label; multi cases have at least two. Source-supported cases have none.

Build each multi candidate from a source-supported partner by applying constituent mutations represented by its linked controls. Validate that the resulting candidate differs from the baseline only at labeled changes, that mutations do not overwrite one another, and that every label has locally available evidence.

Keeping separate `hidden_label` and `hidden_labels` shapes was rejected because it would complicate loading and scoring paths. Referring to controls only by category and type was rejected because those fields are not unique.

### Select six cases by interaction role, allowing roles to overlap

Author exactly six natural combinations:

- two containing multiple mutations in one category;
- two spanning categories;
- at least one pairing a conspicuous mutation with a subtler one;
- at least one deliberately exercising a plausible taxonomy boundary;
- at least one same-category/different-type pair to exercise multiple independently
  localized defects within one category.

A case may fulfill multiple roles, but the manifest records its declared roles and validation confirms aggregate coverage. Prefer two mutations per case; use more only when a third mutation is necessary for a specific documented learning question. Reuse constituent mutations rather than inventing new error concepts.

A larger five-to-ten-case range was considered. Six gives explicit coverage of the desired interaction modes while keeping the shared run to eighteen samples.

### Match through deterministic maximum-cardinality claim-aware assignment

Construct eligible known-error/finding edges only when category and error type agree. Rank eligible edges using transparent identity signals:

- present claims: exact candidate-substring validity followed by bidirectional containment with the labeled mutated atomic claim;
- omissions: locked null form followed by overlap with adjudicated evidence;
- stable known-error and prediction indexes as the final tie-breaker.

Choose a deterministic maximum-cardinality one-to-one assignment, maximizing the identity-signal ranking within that cardinality. Retain all eligible edges, signal values, selected assignments, tie-breaks, and unmatched items. Continue to report localization and evidence diagnostics independently so assignment does not turn those heuristics into claims of semantic correctness.

Stable first-match assignment was rejected because it can swap two same-category/same-type errors. Requiring exact full-claim equality was rejected because the evaluator contract permits narrower exact candidate substrings. A semantic model matcher was rejected because it would add another learned source of ambiguity.

The frozen six-case fixture set uses same-category/different-type pairs because the
nine isolated controls contain exactly one mutation per error type. Synthetic matcher
tests still cover same-category/same-type collisions so assignment remains correct for
that supported input shape without adding another isolated benchmark control.

### Report constituent-control outcomes without inferring causality automatically

Separate aggregates by `source_supported`, `single_mutation`, and `multi_mutation`. For every combined label, link its protocol-v2 assignment outcome to the linked single control. Classify the observable comparison as:

- detected alone and detected combined;
- detected alone and missed combined;
- missed alone and detected combined; or
- missed alone and missed combined.

Describe “detected alone, missed combined” as a potential interaction or salience failure pending review. Never infer that “missed alone, missed combined” was caused by the combination. Retain exact-set, precision, recall, localization, evidence, and adjudication details beside this comparison rather than creating a composite quality score.

### Use one e4b epoch as the required smoke run

Designate `gemma4:e4b` for one sequential epoch over the complete protocol-v2 dataset with temperature zero and the shared response schema. The e2b model remains an optional targeted comparison, not a duplicate acceptance run. A two- or three-sample sanity run may be used during development, but it is not a separate milestone deliverable and must not be used to repeatedly tune the rubric.

## Risks / Trade-offs

- **[Operational definitions can still leave semantic edge cases]** -> Retain raw responses and human adjudication; describe taxonomy disagreement separately from detection failure.
- **[Revising single fixtures weakens continuity with 4B.2]** -> Preserve protocol-v1 artifacts and logs, assign a new benchmark/protocol revision, and document every changed fixture or label.
- **[Claim containment can favor an uninformative span]** -> Use it for deterministic assignment only, retain compared strings, and keep localization as an independent diagnostic.
- **[Two omissions in one category may remain indistinguishable]** -> Avoid that combination in the initial six unless evidence sets make the assignment inspectable; always expose ties.
- **[Six combinations cannot establish reliable interaction rates]** -> Report case-level patterns and smoke-test observations, not population estimates.
- **[One e4b epoch does not measure repeatability]** -> State this limitation explicitly and defer repeated or cross-model runs.
- **[The 18-case run is slower than 4B.2]** -> Keep cases purposeful, run sequentially, and avoid mandatory intermediate full runs.

## Migration Plan

1. Add protocol-v2 rubric tests before changing benchmark content, including precedence, duplicate-classification guidance, and the contract-relative omission boundary.
2. Introduce the new benchmark revision with byte-identical clean fixtures and normalized hidden-label lists.
3. Re-adjudicate all nine single mutations against the repaired visible rubric; revise and document only fixtures or labels that do not satisfy it.
4. Add six combined fixtures and validate their control links, role coverage, diffs, labels, and evidence offline.
5. Replace stable first-match behavior with deterministic claim-aware assignment and add collision-focused tests.
6. Extend the shared task and reports to all three case kinds and constituent-control comparisons.
7. Run automated tests and strict OpenSpec validation, then execute and adjudicate one complete e4b epoch over all eighteen cases.

Rollback consists of invoking the archived milestone 4B.2 task and benchmark revision 1. Protocol-v1 files and logs remain intact and are not converted into protocol-v2 results.
