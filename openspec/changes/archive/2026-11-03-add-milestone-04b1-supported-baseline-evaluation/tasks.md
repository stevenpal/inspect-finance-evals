# Tasks

## 1. Supported Baseline Fixtures

- [x] 1.1 Create a versioned milestone 4B benchmark manifest and one four-category supported-summary JSON fixture for each AAPL, MSFT, and GOOG transcript; record a claim-and-citation adjudication note for every retained claim and verify the notes support conventional equivalent forms such as `B` and `billion` without requiring exact surface identity.
- [x] 1.2 Add fixture tests that load the benchmark entirely offline and verify exactly one clean case per ticker, source and period identity, the 4A.1 summary schema, category coverage, word limit, target identity, and resolvable paragraph citations; run the focused test module and verify all three cases pass.

## 2. Structured Holistic Evaluator Contract

- [x] 2.1 Add focused tests for the locked evaluator response schema and pure validator, covering an empty error set, each enum boundary, extra or missing fields, malformed JSON, present-claim and omission rules, duplicate or non-positive evidence references, exact claim-substring localization, unavailable paragraphs, and preservation of invalid raw responses; verify the focused tests fail before implementation and pass afterward.
- [x] 2.2 Implement the fixed taxonomy, provider-supported response schema constraints, parser, full pure validation including non-empty and unique evidence arrays, cross-field validation, independent diagnostic values and details, and deterministic finding-signature normalization; verify tests demonstrate that free-form explanation changes do not change the normalized signature while decision-field changes do.

## 3. Milestone 4B.1 Inspect Task and Audit Records

- [x] 3.1 Add an independently discoverable milestone 4B.1 task whose three samples contain only the complete transcript, supported candidate, focused category definitions, every taxonomy code with its canonical semantic definition, explicit evaluator-output shape and representative JSON examples, and evaluator instructions, with no candidate JSON Schema, word limit, expected count, adjudication evidence, mutation metadata, or partner summary; verify task tests inspect all three prompts and their identical provider response schema.
- [x] 3.2 Connect the pure diagnostics to an Inspect scorer with named component metrics for JSON validity, schema validity, clean acceptance, alleged-error count, claim localization, and evidence references, plus complete prompt, raw and parsed response, benchmark/source identity, evaluator settings, finding signature, and pending-adjudication details; verify scorer-level tests cover empty, non-empty, and invalid responses without emitting automatic false-positive or specificity labels.
- [x] 3.3 Add README commands for focused tests, task discovery, and three-epoch sequential runs against both documented Ollama models with fixed temperature and retained logs, plus instructions to adjudicate every allegation, correct and re-freeze a defective baseline, and report only clean-stage measurements; verify the documented offline test and discovery commands run as written.

## 4. Integration Verification

- [x] 4.1 Run the complete test suite and OpenSpec strict validation, verify existing milestone behavior remains unchanged, and inspect the task dataset and score metadata to confirm 4B.1 contains no controlled mutations or mutation-only measurements.
