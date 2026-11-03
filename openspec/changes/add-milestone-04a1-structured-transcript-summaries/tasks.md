# Tasks

## 1. Structured Summary Contract

- [x] 1.1 Add an isolated milestone 4A.1 eval module with the fixed four-category JSON Schema, category-specific investor-summary instructions, provider-assisted response schema, frozen AAPL/MSFT/GOOG sample construction, and no finite output-token cap; verify Inspect discovers exactly one 4A.1 task with the three expected sample IDs and identical schema configuration.
- [x] 1.2 Implement strict JSON parsing and schema validation for exactly four `{text, citations}` category objects; verify focused tests cover valid output, malformed JSON, missing and extra keys, extra nested properties, empty text, missing or empty citations, non-integer and non-positive citations, and fenced or surrounding prose.
- [x] 1.3 Add a concise prompt-visible JSON response template that explicitly maps every category to `text` and a transcript-paragraph-integer `citations` array while retaining the provider-enforced canonical schema; verify focused tests cover the complete response shape and citation semantics, then rerun the focused and complete repository test suites.

## 2. Structured Deterministic Diagnostics

- [x] 2.1 Implement content-only word counting, target/non-target alias checks, empty-content checks, and whitespace-normalized duplicate checks over parsed text fields; verify focused tests cover every category, the 180/181 boundary, ticker and common-name aliases, longer-word boundaries, and independent failures.
- [x] 2.2 Implement citation coverage and paragraph-existence checks over integer arrays plus the locked monetary, percentage, and calendar-date recognizers with exact cited-surface matching; verify focused tests cover multiple and repeated citations, nonexistent paragraphs, every supported token form, whitespace-only normalization, wrong evidence, no recognized tokens, and intentionally unsupported numeric forms.
- [x] 2.3 Assemble the independent `json_valid`, `schema_valid`, `word_limit`, `target_identity`, `citation_coverage`, `citation_existence`, `cited_financial_token_fidelity`, `empty_content`, and `duplicate_content` values and detailed records; verify schema-invalid responses mark content-dependent checks `not_evaluable`, one component can fail without changing unrelated components, and no aggregate or semantic-quality value is emitted.

## 3. Inspect Integration and Run Guidance

- [x] 3.1 Connect the structured diagnostics to an Inspect scorer with one named mean metric per component, complete raw-response retention, parsed structured-summary retention, and serializable source/contract metadata; verify scorer-level tests observe the expected metric keys and audit records with no aggregate metric.
- [x] 3.2 Add README test, discovery, model-run, and log-review guidance for milestone 4A.1 using identical explicit temperature and sequential settings without `--max-tokens`; verify the documented test and Inspect discovery commands run as written and the guidance identifies 4A.1 as the baseline for 4B–4F.
- [x] 3.3 Run the milestone 4A.1 focused tests and complete repository suite, resolve regressions, and record both commands passing before implementation is complete.

## Workflow follow-up

- After code review, run both documented Ollama model commands and inspect every raw response, structured record, token usage, and component diagnostic before beginning milestone 4B.
- Archive milestone 4A and this 4A.1 change in dependency order after their review and manual-run requirements are satisfied.
