# Tasks

## 1. Frozen revenue cases

- [x] 1.1 Source and freeze the nine comparisons and their exact quarter records. Validate ticker, chronology, comparable units, provenance, stable ordering, and all three unrounded change buckets per ticker. Check that every small change retains its sign after rounding.
- [x] 1.2 Wire the 5D metric lookup to the frozen records and build prompts and expected metadata. Verify offline lookup results, unsupported lookup errors, and that prompts reveal neither input values nor expected answers.

## 2. Calculator and smoke task

- [x] 2.1 Implement the single-operation calculator. Verify operation validation, operand order, decimal rounding, zero baseline, malformed values, and nonfinite inputs with deterministic tests.
- [x] 2.2 Register the one-case calculator-only task. Verify Inspect discovery, the tool menu, and a scripted native call followed by a natural numeric JSON answer. Cover reversed operands and a correct answer without a successful call.

## 3. Chained 5D task

- [x] 3.1 Register the nine-case task and wire the bounded automatic tool loop. Verify both lookup orders, batching, natural stopping, call and generation limits, and diagnostic finalization through scripted runs.
- [x] 3.2 Score evidence availability at call emission, operation, ordered values, calculator result grounding, final answer, recovery, and excess calls. Verify a valid batched lookup path, a calculator call in the lookup batch, operands from a wrong lookup, swapped operands, a corrected retry, and an unsupported correct final value. Verify trace metadata can reconstruct each failure.
- [x] 3.3 Document task entry points, sample scope, percent and rounding convention, baseline commands, and score interpretation in the milestone docs. Verify documented paths and explicit Qwen3.5 reasoning-off and Gemma reasoning-on settings.

## 4. Integration verification

- [x] 4.1 Run the 5D and earlier milestone test suites. Verify discovery and offline execution through a scripted Inspect integration run.
- [x] 4.2 Run the calculator smoke and nine-case baseline with matching settings on the available local Qwen3.5 and Gemma configurations. Verify retained logs and report smoke outcomes separately from chained pass counts and component diagnostics. Record unavailable models or provider compatibility failures explicitly.
