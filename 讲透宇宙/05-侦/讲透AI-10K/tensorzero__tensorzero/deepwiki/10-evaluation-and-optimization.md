<!-- source: DeepWiki mcp.deepwiki.com · repo tensorzero/tensorzero · page 10 Evaluation and Optimization · fetched 2026-11-19 -->

# Evaluation and Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/evaluations/Cargo.toml](crates/evaluations/Cargo.toml)
- [crates/evaluations/src/sse_events.rs](crates/evaluations/src/sse_events.rs)
- [crates/evaluations/src/stats.rs](crates/evaluations/src/stats.rs)
- [crates/gateway/src/routes/evaluations.rs](crates/gateway/src/routes/evaluations.rs)
- [crates/tensorzero-node/lib/bindings/EvaluationRunCompleteEvent.ts](crates/tensorzero-node/lib/bindings/EvaluationRunCompleteEvent.ts)
- [crates/tensorzero-node/lib/bindings/EvaluationRunSuccessEvent.ts](crates/tensorzero-node/lib/bindings/EvaluationRunSuccessEvent.ts)
- [crates/tensorzero-node/lib/bindings/EvaluationRunUsageSummary.ts](crates/tensorzero-node/lib/bindings/EvaluationRunUsageSummary.ts)
- [crates/tensorzero-optimizers/src/gepa/analyze.rs](crates/tensorzero-optimizers/src/gepa/analyze.rs)
- [crates/tensorzero-optimizers/tests/e2e/gepa/analyze.rs](crates/tensorzero-optimizers/tests/e2e/gepa/analyze.rs)
- [docs/evaluations/inference-evaluations/cli-reference.mdx](docs/evaluations/inference-evaluations/cli-reference.mdx)
- [docs/evaluations/inference-evaluations/configuration-reference.mdx](docs/evaluations/inference-evaluations/configuration-reference.mdx)
- [docs/evaluations/inference-evaluations/tutorial.mdx](docs/evaluations/inference-evaluations/tutorial.mdx)
- [docs/faq.mdx](docs/faq.mdx)
- [docs/gateway/benchmarks.mdx](docs/gateway/benchmarks.mdx)
- [docs/gateway/guides/batch-inference.mdx](docs/gateway/guides/batch-inference.mdx)
- [docs/index.mdx](docs/index.mdx)
- [examples/evaluations/tutorial/README.md](examples/evaluations/tutorial/README.md)
- [examples/evaluations/tutorial/config/functions/write_haiku/evaluators/compare_haikus/system_instructions.txt](examples/evaluations/tutorial/config/functions/write_haiku/evaluators/compare_haikus/system_instructions.txt)
- [examples/evaluations/tutorial/config/functions/write_haiku/evaluators/metaphor_count/system_instructions.txt](examples/evaluations/tutorial/config/functions/write_haiku/evaluators/metaphor_count/system_instructions.txt)
- [examples/evaluations/tutorial/config/functions/write_haiku/evaluators/valid_haiku/system_instructions.txt](examples/evaluations/tutorial/config/functions/write_haiku/evaluators/valid_haiku/system_instructions.txt)
- [examples/evaluations/tutorial/config/tensorzero.toml](examples/evaluations/tutorial/config/tensorzero.toml)

</details>



This document provides an overview of TensorZero's evaluation and optimization subsystems. These systems work together to enable continuous model improvement through a data-driven feedback loop.

**Scope**: This page introduces the high-level architecture and workflows for both evaluation and optimization. For detailed information on specific topics, see:
- [Evaluation Framework](#10.1) — Document the evaluation CLI, evaluator types (exact_match, llm_judge, regex, tool_use, typescript_judge), adaptive stopping, and pass/fail cutoffs
- [Workflow Evaluations](#10.2) — Document the workflow evaluation system for end-to-end agent/pipeline evaluation, including projects, runs, episodes, task names, run statistics, and the UI views for browsing workflow evaluation results
- [Optimization System Overview](#10.3) — Explain the optimization pipeline, render_samples for data preparation, launching optimization jobs, and polling for results
- [Fine-tuning (SFT and RFT)](#10.4) — Document supervised fine-tuning and reinforcement fine-tuning configurations, supported providers, self-hosted recipes (axolotl, torchtune, unsloth), and optimization configs
- [GEPA (Genetic Evolutionary Pareto Algorithm)](#10.5) — Explain GEPA for genetic prompt evolution, how it works, configuration options, and use cases
- [DICL (Dynamic In-Context Learning)](#10.6) — Document DICL variant configuration, embedding-based example retrieval, and how it augments prompts with relevant historical examples

For observability and data management that feeds these systems, see [Data Management](#8) and [Feedback System](#8.3).

## The Learning Flywheel

TensorZero implements a continuous improvement cycle where evaluation metrics drive optimization, which produces better variants, leading to improved inference performance.

```mermaid
graph TB
    subgraph "Production Traffic"
        Inference["Inference Requests"]
        Response["Inference Responses"]
        Feedback["User Feedback<br/>(explicit metrics)"]
    end
    
    subgraph "Evaluation System"
        Dataset["Datasets<br/>(Datapoints)"]
        EvalRun["Evaluation Run"]
        Evaluators["Evaluators<br/>(ExactMatch, LLMJudge, Regex, etc.)"]
        Metrics["Evaluation Metrics<br/>(BooleanMetricFeedback,<br/>FloatMetricFeedback)"]
    end
    
    subgraph "Optimization System"
        OptJob["Optimization Job"]
        OptTypes["Optimization Types<br/>(SFT, RFT, GEPA, DICL)"]
        NewVariant["New Variant"]
    end
    
    subgraph "Deployment"
        Config["Configuration Update"]
        ABTest["A/B Testing"]
    end
    
    Inference --> Response
    Response --> Feedback
    Response --> Dataset
    Feedback --> Dataset
    
    Dataset --> EvalRun
    EvalRun --> Evaluators
    Evaluators --> Metrics
    
    Metrics --> OptJob
    Dataset --> OptJob
    OptJob --> OptTypes
    OptTypes --> NewVariant
    
    NewVariant --> Config
    Config --> ABTest
    ABTest --> Inference
```

Sources: [crates/evaluations/src/sse_events.rs:1-19](), [crates/evaluations/src/stats.rs:1-19]()

The flywheel operates in four phases:

1.  **Production Data Collection**: Inferences and user feedback are stored in ClickHouse as potential training data.
2.  **Evaluation**: Datasets are evaluated using automated evaluators to generate metrics.
3.  **Optimization**: Metrics and datasets are used to fine-tune models, optimize prompts, or improve inference strategies.
4.  **Deployment**: New variants are deployed and A/B tested against existing variants.

## Evaluation System Architecture

The evaluation system measures model performance by running inferences on test datasets and computing metrics using various evaluator types defined in the configuration.

### High-Level Components

```mermaid
graph TD
    subgraph "Entry Points"
        CLI["`evaluations` binary<br/>`crates/evaluations/src/main.rs`"]
        GatewayAPI["`/evaluations/run`<br/>`crates/gateway/src/routes/evaluations.rs`"]
    end
    
    subgraph "Core Evaluation Engine"
        RunEvaluationWithAppState["`run_evaluation_with_app_state`<br/>`crates/evaluations/src/lib.rs`"]
        EvaluateInference["`evaluate_inference`<br/>`crates/evaluations/src/evaluators/mod.rs`"]
        StoppingManager["`StoppingManager`<br/>`crates/evaluations/src/stopping.rs`"]
    end
    
    subgraph "Evaluator Types"
        ExactMatch["`ExactMatch`<br/>`ExactMatchConfig`"]
        LLMJudge["`LLMJudge`<br/>`LLMJudgeConfig`"]
        Regex["`Regex`<br/>`RegexConfig`"]
        ToolUse["`ToolUse`<br/>`ToolUseConfig`"]
        TSJudge["`TypescriptJudge`<br/>`TypescriptJudgeConfig`"]
    end
    
    subgraph "Data & Persistence"
        DBQueries["`DelegatingDatabaseQueries`<br/>Postgres / ClickHouse"]
        ClickHouse["ClickHouse<br/>Boolean/Float Feedback"]
    end
    
    CLI --> RunEvaluationWithAppState
    GatewayAPI --> RunEvaluationWithAppState
    
    RunEvaluationWithAppState --> DBQueries
    RunEvaluationWithAppState --> EvaluateInference
    RunEvaluationWithAppState --> StoppingManager
    
    EvaluateInference --> ExactMatch
    EvaluateInference --> LLMJudge
    EvaluateInference --> Regex
    EvaluateInference --> ToolUse
    EvaluateInference --> TSJudge
    
    ExactMatch --> ClickHouse
    LLMJudge --> ClickHouse
    Regex --> ClickHouse
    ToolUse --> ClickHouse
    TSJudge --> ClickHouse
```

Sources: [crates/evaluations/src/lib.rs:21-23](), [crates/evaluations/src/evaluators/mod.rs:1-10](), [crates/evaluations/src/stopping.rs:1-20](), [crates/gateway/src/routes/evaluations.rs:1-13](), [crates/tensorzero-core/src/evaluations/mod.rs:78-86]()

### Evaluator Types

TensorZero supports multiple evaluator types to validate model outputs. These are configured within the `tensorzero.toml` file under `[functions.function_name.evaluators.evaluator_name]` sections.

| Type | Output | Description |
| :--- | :--- | :--- |
| `exact_match` | Boolean | Evaluates whether the generated output exactly matches the reference output. |
| `llm_judge` | Boolean/Float | Uses a TensorZero function as a judge to evaluate outputs. |
| `regex` | Boolean | Checks whether the generated text output matches (or doesn't match) a regex pattern. |
| `tool_use` | Boolean | Checks whether the inference's tool calls match the expected behavior. |
| `typescript_judge` | Boolean/Float | Runs custom TypeScript code to evaluate outputs. |

For details, see [Evaluation Framework](#10.1).

Sources: [docs/evaluations/inference-evaluations/configuration-reference.mdx:43-53](), [crates/tensorzero-core/src/evaluations/mod.rs:78-86](), [examples/evaluations/tutorial/config/tensorzero.toml:23-66]()

### Adaptive Stopping

Evaluations can stop evaluators early when sufficient precision is achieved, reducing compute costs while maintaining statistical confidence. The `StoppingManager` tracks per-evaluator statistics and cancels evaluators when their 95% confidence interval half-width meets the precision target set via CLI or API. This is configured using the `--adaptive-stopping-precision` flag in the CLI.

For details, see [Evaluation Framework](#10.1).

Sources: [crates/evaluations/src/stopping.rs:1-20](), [docs/evaluations/inference-evaluations/cli-reference.mdx:82-93]()

## Optimization System Architecture

The optimization system improves model performance using datasets and evaluation metrics to train models, optimize prompts, or enhance inference strategies.

### Optimization Workflow

Optimization jobs are typically launched via the client and managed as asynchronous tasks. The process involves preparing data, launching the job, and then polling for results.

```mermaid
graph TD
    Client["TensorZero Client<br/>(Rust, Python, Node.js)"]
    Gateway["TensorZero Gateway<br/>`/optimization/launch`"]
    OptimizerService["Optimizer Service<br/>(Internal)"]
    
    subgraph "Data Preparation"
        RenderSamples["`render_samples`<br/>`crates/tensorzero-optimizers/src/lib.rs`"]
        Dataset["Dataset<br/>(Datapoints)"]
        Inferences["Inferences<br/>(from ClickHouse)"]
    end
    
    subgraph "Optimization Job Execution"
        LaunchOptimization["`launch_optimization`<br/>`crates/tensorzero-client/src/lib.rs`"]
        PollOptimization["`poll_optimization`<br/>`crates/tensorzero-client/src/lib.rs`"]
        OptimizerOutput["`OptimizerOutput`<br/>(e.g., `ModelConfig`)"]
    end
    
    Client -- "Launch Job Request" --> Gateway
    Gateway -- "Forward Request" --> OptimizerService
    
    OptimizerService -- "Prepares Data" --> RenderSamples
    RenderSamples -- "Uses" --> Dataset
    RenderSamples -- "Uses" --> Inferences
    
    OptimizerService -- "Executes Optimization" --> OptimizationTypes
    OptimizationTypes["Optimization Types<br/>(SFT, RFT, GEPA, DICL)"]
    
    OptimizerService -- "Returns Result" --> OptimizerOutput
    OptimizerOutput -- "Polled by" --> Client
```

For details, see [Optimization System Overview](#10.3).

Sources: [crates/tensorzero-client/src/lib.rs:25-27](), [crates/tensorzero-client/src/lib.rs:127-130](), [crates/tensorzero-optimizers/tests/e2e/gepa/analyze.rs:1-32]()

### Optimization Categories

TensorZero supports various optimization techniques to enhance LLM performance:

| Category | Description | Key Components |
| :--- | :--- | :--- |
| **Fine-tuning (SFT and RFT)** | Supervised Fine-Tuning (SFT) and Reinforcement Fine-Tuning (RFT) to update model weights. Supports providers like OpenAI, Fireworks, and self-hosted recipes (Axolotl, TorchTune, Unsloth). | `FineTuneConfig`, `OptimizationConfig` |
| **GEPA (Genetic Evolutionary Pareto Algorithm)** | A genetic algorithm for evolving and optimizing prompts based on evaluation metrics. It analyzes inference outputs to identify errors and improvements. | `GEPAConfig`, `analyze_inferences` |
| **DICL (Dynamic In-Context Learning)** | Augments prompts with relevant historical examples retrieved using embedding-based similarity, improving model performance without fine-tuning. | `DiclVariantConfig`, `EmbeddingModel` |

For details, see [Fine-tuning (SFT and RFT)](#10.4), [GEPA (Genetic Evolutionary Pareto Algorithm)](#10.5), and [DICL (Dynamic In-Context Learning)](#10.6).

Sources: [crates/tensorzero-optimizers/src/gepa/analyze.rs:1-6](), [crates/tensorzero-optimizers/src/gepa/analyze.rs:148-182]()

## Configuration and Persistence

Evaluation and optimization configurations are stored in the database (Postgres) to ensure they are self-contained and reproducible.

-   **Stored Configs**: Configurations are versioned and stored in tables like `gateway_configs`, `evaluation_configs`, and `optimizer_configs`.
-   **File References**: Prompts and system instructions are stored as `StoredFileRef` to ensure the config remains functional even if local files are deleted.

Sources: [docs/evaluations/inference-evaluations/configuration-reference.mdx:1-10](), [crates/tensorzero-core/src/evaluations/mod.rs:1-10]()

For details on specific subsystems, see the following pages:
-   [Evaluation Framework](#10.1)
-   [Workflow Evaluations](#10.2)
-   [Optimization System Overview](#10.3)
-   [Fine-tuning (SFT and RFT)](#10.4)
-   [GEPA (Genetic Evolutionary Pareto Algorithm)](#10.5)
-   [DICL (Dynamic In-Context Learning)](#10.6)

---

