# Financial LLM Evals Learning Progression

## Purpose

This project is a step-by-step learning environment for evaluating language models on financial tasks with Inspect AI. It begins with tightly controlled, deterministic tasks and gradually introduces ambiguity, structured outputs, model-based grading, tools, and agent orchestration.

The progression is intentionally incremental. Each milestone should add one important source of complexity while keeping the earlier variables stable. This makes failures easier to diagnose and comparisons between local Ollama models more meaningful.

## Guiding Principles

- Use small, static datasets so repeated runs evaluate the same inputs.
- Keep data acquisition separate from eval execution.
- Start with deterministic scoring before introducing model-based judgment.
- Preserve raw model outputs and Inspect logs for failure analysis.
- Compare models with the same prompts, samples, generation settings, and scorers.
- Add one major source of variability at a time.
- Treat aggregate scores as a starting point; inspect individual failures to understand why a model failed.

## Milestone 1: Single-Value Extraction

Test whether a model can find one explicitly requested value in a financial document.

The initial dataset contains frozen quarterly income statements for AAPL, MSFT, and GOOG. A one-time acquisition script retrieves each statement using Defeat Beta's `ticker.quarterly_income_statement()` method and saves it as a local fixture. Eval runs never fetch live financial data.

Each sample asks the same question:

> What is the total revenue for the most recent reporting period? Return only the value exactly as it appears in the income statement.

The expected `total_revenue` value is manually verified and stored as the sample target. The model output is compared with the target using deterministic exact matching. No unit conversion, numeric normalization, or recovery from explanatory text is performed.

The first comparison uses these local Ollama models:

- `gemma4:e2b`
- `qwen3.5:4b`

Learning goals:

- Understand the Inspect task, dataset, solver, scorer, and log model.
- Run the same eval against multiple local models.
- Distinguish data-acquisition failures, model failures, and format-following failures.
- Review per-sample outputs as well as aggregate accuracy.

## Milestone 2: Structured Multi-Value Extraction

Ask each model to extract several fields from the same document and return a defined JSON object. Keep the source documents fixed so the principal new variables are multi-field extraction and structured-output compliance.

Potential fields include total revenue, operating income, net income, and diluted earnings per share.

Add field-level scoring so a response can receive useful diagnostic results even when only some fields are correct. Score semantic correctness separately from JSON validity and schema compliance.

Learning goals:

- Evaluate structured output.
- Build or compose multiple deterministic scorers.
- Measure partial success instead of relying only on whole-response pass/fail.

## Milestone 3: Extraction Robustness

Introduce controlled complications one at a time, such as:

- Unit normalization between raw dollars, thousands, millions, and billions.
- Multiple reporting periods with similar values.
- Missing values that require an explicit not-found response.
- Distracting or similarly named line items.
- Additional financial statement types and document representations.

See [Milestone-03-Details.md](Milestone-03-Details.md) for the planned 3A-3F sub-milestones, task contracts, scoring approach, and implementation sequence.

Learning goals:

- Design adversarial and edge-case samples.
- Separate retrieval, period selection, unit handling, and output-format errors.
- Decide when exact, numeric, and custom scoring are appropriate.
- Use repeated runs or epochs to observe nondeterminism.

## Milestone 4: Financial Summarization

Move from closed-form extraction to summaries of financial documents or news. Define the desired summary behavior before selecting scorers, including factual accuracy, coverage of material information, relevance, concision, and avoidance of unsupported claims.

Combine deterministic checks where possible with rubric-based human review or LLM-as-a-judge. Validate judge behavior on a small set of human-reviewed examples rather than assuming a judge model is reliable.

Learning goals:

- Write clear scoring rubrics for open-ended outputs.
- Understand judge-model bias, variance, and position effects.
- Combine multiple complementary scores rather than hiding quality behind one number.
- Evaluate factuality separately from style.

## Milestone 5: Tool-Using Financial Agent

Evaluate an agent that must select and call tools before answering a financial question. Begin with one or two deterministic tools over frozen local data before introducing live APIs.

Evaluate both the final result and the trajectory:

- Was the appropriate tool selected?
- Were valid arguments supplied?
- Was the returned evidence used correctly?
- Did the final answer remain grounded in tool results?
- Did the agent avoid unnecessary calls?

Learning goals:

- Evaluate tool selection and argument construction.
- Distinguish orchestration failures from model reasoning failures.
- Score trajectories without overfitting to one exact valid path.

## Milestone 6: Multi-Agent Evaluation

Extend the tool-using task to agents that delegate research, extraction, verification, or synthesis to sub-agents. Only introduce delegation after equivalent single-agent tasks and scoring are understood.

Evaluate final-answer quality alongside coordination behavior, such as whether delegation was useful, responsibilities were clear, evidence survived synthesis, and additional agents improved results enough to justify their cost and complexity.

Learning goals:

- Evaluate systems rather than isolated model responses.
- Compare single-agent and multi-agent baselines.
- Analyze coordination reliability, latency, and resource use.

## Experiment Discipline Across Milestones

For meaningful model comparisons, record or control:

- Exact fixture and label versions.
- Model names and, where practical, immutable model digests.
- Prompt and eval code versions.
- Generation settings such as temperature and token limits.
- Inspect and provider versions.
- Number of epochs and sample order.
- Runtime errors and unscored samples, not just successful completions.

Each milestone should leave behind a runnable baseline. Later experiments may extend that baseline, but should not silently change its fixtures, targets, prompt, or scoring contract.
