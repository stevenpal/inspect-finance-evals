# Proposal

## Why

The milestone 4B.2 smoke runs exposed substantial classification noise: overlapping error definitions and an unconstrained notion of material omission make it difficult to distinguish evaluator weakness from rubric ambiguity. Milestone 4B.3 should repair those measurement problems before testing multiple simultaneous errors, while retaining the single-mutation controls needed to identify interaction effects.

## What Changes

- Revise the evaluator-facing rubric under a new protocol revision with operational error definitions, a most-specific-classification rule, explicit precedence for overlapping types, and a contract-relative definition of `material_omission`.
- Review and, where necessary, revise the existing single-mutation fixtures and labels so each expected error is entailed by the visible summary contract and repaired rubric rather than a hidden preference.
- Add exactly six manually adjudicated multi-mutation candidates: two same-category cases, two cross-category cases, one conspicuous-plus-subtle case, and one taxonomy-overlap case. Every constituent error will have a corresponding single-mutation control.
- Extend hidden labels, validation, claim-aware one-to-one matching, diagnostics, and reporting to support multiple independently labeled errors, including two errors with the same category and type.
- Evaluate the three clean baselines, nine single-mutation controls, and six multi-mutation cases together through one shared protocol-v2 path in a single 18-sample Gemma smoke run.
- Keep multi-epoch reliability, exhaustive mutation combinations, new error classes, and broad per-class sample expansion out of scope.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `holistic-summary-evaluator-benchmark`: Clarify the evaluator rubric and omission boundary, add purposeful multi-mutation cases and claim-aware matching, and require a shared clean/single/multi protocol-v2 smoke evaluation.

## Impact

- Changes the evaluator-facing prompt protocol, so prior protocol-v1 results remain historical evidence but are not directly comparable to new results.
- Extends `data/holistic_summary_benchmark/` with revised versioned metadata and multi-mutation fixtures while preserving the three source-supported baseline summaries.
- Extends the milestone 4B evaluation task, matching and diagnostic logic, aggregate reporting, tests, and adjudication documentation.
- Adds no runtime service or network dependency; benchmark construction and automated tests remain local and offline.
