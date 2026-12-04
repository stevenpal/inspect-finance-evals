# Inspect Finance Evals - AI Agent Evaluation & Reliability

A self-directed technical exploration of AI agent evaluation, reliability, and safety using [Inspect AI](https://inspect.aisi.org.uk/) and local language models.

The project investigates how evaluation methodologies and guardrails must evolve as AI systems progress from simple single-turn tasks to autonomous agents with tools, state, memory, and multi-agent coordination.

Financial data provides a domain with verifiable ground truth, complex reasoning requirements, and meaningful failure modes. Each milestone introduces a controlled increase in complexity, enabling reproducible experiments, systematic failure analysis, and comparisons across models and agent architectures.

The project is ongoing, with runnable evaluations currently covering financial extraction, structured outputs, summarization, tool-use trajectories, and tool-error recovery.

## Why small local models?

Frontier models would likely pass many of the early evals, leaving fewer failures to investigate. Small models running in Ollama make it easier to observe what happens near the limits of a model's capabilities. What is the smallest, least expensive model that meets the task's quality bar? How does it fail, and which guardrails help it recover or keep a mistake from propagating?

Local runs incur no API charges, so you can repeat experiments freely with the hardware you have. The main costs of learning are your time and access to a machine with suitable hardware.

## Quickstart

Install [uv](https://docs.astral.sh/uv/getting-started/installation/) and [Ollama](https://ollama.com/download). From the repository root, install the pinned Python version and project dependencies.

```sh
uv python install 3.15
uv sync --locked
```

Start Ollama. If the Ollama app or service is already running, continue to the model downloads. Otherwise, run `ollama serve` in a separate terminal. Download the three models used across the progression.

```sh
ollama pull qwen3.5:4b
ollama pull gemma4:e2b
ollama pull gemma4:e4b
```

Run the first eval with the three checked-in income statements. The model extracts each company's trailing-twelve-month revenue, and Inspect checks the response against the expected value.

```sh
uv run inspect eval src/inspect_finance_evals/evals/milestone_01_revenue_extraction.py@revenue_extraction \
  --model ollama/gemma4:e2b --max-samples 1 --max-connections 1
uv run inspect view
```

Open the run in the Inspect viewer to see each sample's prompt, response, and score. See [Running evals](docs/Running-Evals.md) for instructions on repeating runs and comparing sample outputs.

## Learning progression

| Milestone | What it evaluates | Status |
| --- | --- | --- |
| [1. Single-value extraction](docs/Milestone-01-Details.md) | Exact revenue extraction from income statements | Runnable |
| [2. Structured multi-value extraction](docs/Milestone-02-Details.md) | Multiple financial values and the response format | Runnable |
| [3. Extraction robustness](docs/Milestone-03-Details.md) | Units, reporting periods, missing values, similar line items, and transcripts | Runnable |
| [4. Financial summarization](docs/Milestone-04-Details.md) | Source support, coverage, and reliability of model-based evaluators | Runnable through 4E |
| [5. Tool-using financial agent](docs/Milestone-05-Details.md) | Tool selection, arguments, dependent calls, and recovery from tool errors | Runnable through 5E |
| [6. Stateful financial agent](docs/Learning-Progression-Plan.md#milestone-6-stateful-financial-agent) | State transitions, behavior across turns, and memory | Planned |
| [7. Multi-agent evaluation](docs/Learning-Progression-Plan.md#milestone-7-multi-agent-evaluation) | Delegation, coordination, and comparison with a single-agent baseline | Planned |

The [learning progression plan](docs/Learning-Progression-Plan.md) describes the goals and experiment design across all seven milestones.

## License

Project code is available under the [MIT License](LICENSE). Third-party source materials are subject to their respective terms.
