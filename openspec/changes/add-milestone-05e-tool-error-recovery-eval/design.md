# Design

## Context

5D already uses automatic native tool choice, a bounded tool loop, and model-visible evidence checks. 5B already distinguishes grounded typed abstention from an escape hatch on an answerable case. 5E adds fixture-controlled failures and records the distinction between an attempted call and execution of the underlying operation.

## Goals / Non-Goals

**Goals**

- Make error exposure reproducible while preserving model choice on subsequent turns.
- Retain enough evidence to grade recovery and output independently.

**Non-Goals**

- Production guardrail implementation and state-changing operations belong to Milestone 6.

## Decisions

### Use fixed histories for argument correction

Seed a genuine assistant native-call message and a matching tool response with consistent call IDs. Use a syntactically representable but semantically invalid date for the pre-dispatch example. Give the field and format in the error and supply the target date in the request. Use a distinct semantic validation example for the tool-level rejection. Build these histories from fixtures and mark them as seeded in the log. Deliberately ambiguous schemas would make interface discovery part of the score.

### Use live fixtures for the remaining cases

Use stable case IDs and explicit fixture dispositions and allowed recovery routes. Match by tool, arguments, sample policy, and attempt where applicable. Count transient attempts in deterministic call order and reset the counter for each sample. Record policy denial before underlying execution. Include separate cases for unknown ticker and unsupported metric, a terminal denial, an unavailable primary with an authorized fallback, and a partial request. Include a warning that permits qualified use and a unit mismatch with no permitted conversion for the initial baseline. Label simulated source behavior in audit metadata.

### Preserve natural output and provenance

Use a single unordered JSON results array keyed by prompt-defined request IDs, including for single requests. Each entry has a request ID and either a typed error or a value with any required qualification. Fix error codes and expected value types in the fixture and describe the allowed output in the prompt without revealing case targets. Validate IDs and duplicates separately from JSON syntax. Preserve value correctness separately from grounding and full completion. A JSON repair turn would obscure whether the model naturally followed the contract.

### Bound attempts and evaluate visible evidence

Follow the 5D automatic choice pattern. Cap live attempts, including parsed rejections and calls within a batch, and tool-enabled generations. Choose ceilings with room for intended recovery and a natural no-call answer. Keep seeded turns out of live budgets. A scoreable retry depends on seeing the error in an earlier turn. Record attempts, dispatch, results, visibility, and stopping reason. Treat optional tool-free finalization after exhaustion as diagnostic. Score the zero-denominator case using verified zero evidence and report calculator fault exposure separately.

## Risks / Trade-offs

- Native tool history rendering can vary by provider. Verify a seeded example through the actual baseline stack and report protocol failures separately.
- A model may stop before triggering a live fault. Report exposure counts beside full-case outcomes and conditional recovery counts so low exposure stays visible.
- A scripted failure can accidentally match an unrelated request or leak across samples. Test matching, equivalent denials, call order, and reset behavior with scripted trajectories.
