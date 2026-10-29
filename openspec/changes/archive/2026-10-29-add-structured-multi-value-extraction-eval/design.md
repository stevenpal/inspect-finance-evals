# Design

## Context

The repository currently keeps the acquisition and milestone 1 eval scripts at its root, while an otherwise empty Python package exists under `src/`. Three frozen Defeat Beta statement renderings live under `data/revenue_extraction/`. The milestone 1 implementation and labels use the TTM column, but its durable specification describes the latest reporting period. See `proposal.md` for motivation and the capability deltas for behavioral requirements.

## Goals / Non-Goals

**Goals:**

- Establish a simple package layout that can accommodate subsequent milestone evals.
- Preserve the existing milestone 1 behavior while correcting its documented period contract.
- Make structured-output failures distinguishable from extraction failures.
- Keep target labels and scoring logic small enough to audit directly.

**Non-Goals:**

- Build generic financial-statement parsing or data-acquisition abstractions.
- Normalize numbers, currencies, units, or alternate textual representations.
- Add Pydantic or another schema dependency solely for four fields.
- Add unit-test infrastructure, dynamic fixture generation, or live-data access during evals.
- Modify the frozen contents of the three existing statement files.

## Decisions

### Organize scripts and evals by responsibility and milestone

Move the one-time acquisition entry point to `scripts/acquire_statements.py`. Place Inspect eval modules in `src/inspect_finance_evals/evals/` as `milestone_01_revenue_extraction.py` and `milestone_02_structured_extraction.py`, with an `__init__.py` for the subpackage. Move the fixtures to `data/income_statements/` because they are shared income-statement inputs rather than revenue-only data.

Milestone-prefixed module names make the learning sequence visible while keeping valid descriptive Python module names. A flatter root layout was rejected because it becomes harder to scan as milestones accumulate. A separate package per milestone was rejected as unnecessary at this scale.

Eval modules will resolve fixture locations from the repository tree rather than the process working directory so documented commands work when invoked from the project. The README will use the new module paths in Inspect CLI examples.

### Reuse identical frozen documents across both evals

Both milestones will read the same three files from `data/income_statements/`. Only prompts, targets, and scoring change. The acquisition script retains its hardcoded AAPL, MSFT, and GOOG list and writes to the renamed data directory.

Copying the fixtures into a milestone 2 directory was rejected because duplicated inputs could drift and would obscure that structured extraction is the principal new variable.

### Represent structured targets as exact strings

Each structured sample will define these four keys:

```json
{
  "total_revenue": "466,823,000",
  "operating_income": "154,859,000",
  "net_income": "128,930,000",
  "diluted_eps": "8.72"
}
```

All target values remain strings so commas, signs, and decimal formatting are preserved exactly. `net_income` maps only to the `Net Income Common Stockholders` row, including for GOOG where another net-income-related row differs. Numeric normalization and aliases are deferred to milestone 3.

### Use a strict bare-JSON prompt contract

The prompt will explicitly identify the TTM column, the four source rows, the exact output keys, string value types, and the prohibition on extra keys, Markdown fences, or explanatory text. The scorer will parse the model response directly as JSON after insignificant surrounding whitespace handling; it will not recover JSON from prose or code fences.

This keeps JSON validity meaningful. Permissive extraction of an embedded object was rejected because it would hide instruction-following failures.

### Return independent deterministic diagnostics

A small custom deterministic scorer will parse the response once and report:

- `json_valid`
- `schema_valid`
- `total_revenue`
- `operating_income`
- `net_income`
- `diluted_eps`
- `field_accuracy`

Schema validity requires a JSON object with exactly the four required keys and string values. When a response is a parseable object, every required key with an exact string match receives field credit even if the overall schema is invalid because a key is missing, an extra key is present, or another value has the wrong type. Missing and non-string required values receive no field credit. An unparseable response receives zero format and field credit. Field accuracy is the number of exact field matches divided by four.

Using only whole-object exact matching was rejected because it cannot distinguish partial extraction success. Using an LLM judge was rejected because every expected result is deterministic and directly observable.

### Keep labels adjacent to each eval

The milestone modules will keep their small, manually verified target mappings in code, alongside ticker and audit metadata. A separate manifest or shared data model was rejected for three samples because it adds indirection without improving auditability. Milestone 1 and milestone 2 may repeat their small target declarations so each remains an independently understandable baseline.

## Risks / Trade-offs

- **Moving modules changes existing CLI paths** -> Update every README example in the same change and retain the task names as clear milestone entry points.
- **Repository-relative fixture lookup is sensitive to package depth** -> Centralize the resolved data-directory constant within each small eval module and verify task loading from the documented command.
- **Custom metric presentation depends on Inspect's scorer result model** -> Use Inspect's supported multi-metric/custom-score mechanism and confirm every named diagnostic appears in a smoke eval or scorer invocation.
- **Schema-invalid objects can still earn semantic credit** -> This is intentional and is made visible by the independent `schema_valid` result.
- **Only three samples limit benchmark conclusions** -> Continue treating the eval as a learning baseline rather than a general model ranking.

## Migration Plan

1. Create the `scripts/` and eval package directories, then move the existing acquisition and milestone 1 code without changing their core behavior.
2. Move the three unchanged fixtures to `data/income_statements/` and update both moved modules to resolve the new location.
3. Add the milestone 2 task, manually verified targets, and deterministic structured scorer.
4. Update README commands for acquisition and both milestone evals.
5. Verify imports or compilation, Inspect task discovery, the three-sample datasets, and deterministic scorer behavior with representative valid and invalid responses without adding a permanent unit-test suite.

Because all source and fixture moves are version-controlled, rollback consists of reverting the change; no external state or data migration is involved.
