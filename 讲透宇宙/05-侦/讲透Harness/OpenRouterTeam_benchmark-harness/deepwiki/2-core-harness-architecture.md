<!-- source: DeepWiki mcp.deepwiki.com · repo OpenRouterTeam/benchmark-harness · page 2 Core Harness Architecture · fetched 2026-11-13 -->

# Core Harness Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)
- [src/benchmarks/benchmark-meta.ts](src/benchmarks/benchmark-meta.ts)

</details>



The OpenRouter Benchmark Harness is built on a functional, effect-oriented architecture using **Effect-TS**. This design allows for high-performance concurrent execution, robust error handling, and a flexible dependency-injection model that decouples benchmark logic from infrastructure concerns like logging, API communication, and result persistence.

The execution engine is centered around a unified run loop that processes benchmarks through a standardized pipeline of data acquisition, model interaction, and evaluation.

### The Triad: Dataset, Solver, Scorer

Every benchmark in the harness is defined by three primary abstractions, represented as Effect `Tags` (dependency-injected services). This separation of concerns allows the harness to swap out data sources or evaluation logic without modifying the core execution engine.

1.  **Dataset**: Responsible for streaming `Sample` objects. It abstracts away the source (e.g., HuggingFace, local files) and provides a consistent interface for the run loop to consume tasks.
2.  **Solver**: Defines how the model interacts with a `Sample`. It transforms a `TaskState` (the current conversation and context) into a completed state by calling LLM providers.
3.  **Scorer**: Evaluates the output of the Solver against a `Target`. It produces a `Score` which includes numerical values and qualitative explanations.

For details on these abstractions and their data structures, see [Core Abstractions: Dataset, Solver, Scorer](#2.1).

### Logical Architecture to Code Mapping

The following diagram maps the conceptual components of the benchmark harness to their specific implementations in the codebase.

**System Architecture Map**
```mermaid
graph TD
  subgraph "Natural Language Space"
    A["Benchmark Definition"]
    B["Execution Engine"]
    C["Data Source"]
    D["LLM Provider"]
    E["Metrics Output"]
  end

  subgraph "Code Entity Space"
    A -->|"implements"| A1["Benchmark Interface"]
    A1 -->|"src/benchmarks/types.ts"| A2["Benchmark<br/>(DatasetLayer | Scorer | Solver)"]
    
    B -->|"orchestrates"| B1["runBenchmark"]
    B1 -->|"src/harness/run.ts"| B2["Stream.runForEach"]
    
    C -->|"provides"| C1["Dataset Tag"]
    C1 -->|"src/harness/core.ts"| C2["Dataset.samples Stream"]
    
    D -->|"exposed via"| D1["Model Tag"]
    D1 -->|"src/harness/model.ts"| D2["Model.generate"]
    
    E -->|"stored by"| E1["ResultStore Tag"]
    E1 -->|"src/results/result-store.ts"| E2["ResultStore.logResult"]
  end
```
Sources: [src/benchmarks/types.ts:5-15](), [src/harness/run.ts:60-70](), [src/harness/core.ts:40-55](), [src/harness/model.ts:25-35](), [src/results/result-store.ts:10-20]()

### The Run Loop and Dependency Injection

The harness uses a "Layer" based dependency injection system. When a benchmark is executed, the `runBenchmark` function constructs an Effect environment where specific implementations of `Dataset`, `Solver`, and `Scorer` are provided.

The run loop operates as an Effect `Stream`, which enables:
*   **Concurrency**: Multiple samples can be processed in parallel using `.mapEffect(..., { concurrency: n })` [src/harness/run.ts:105-115]().
*   **Backpressure**: The system only pulls samples from the dataset as fast as the solvers can process them.
*   **Resilience**: Errors are categorized into `ModelError` (provider issues) and `SolverError` (logic issues), allowing for granular retry or failure policies [src/harness/run.ts:150-165]().

For details on orchestration and concurrency controls, see [Run Loop and Concurrency](#2.2).

### Execution Flow

The following sequence diagram illustrates how the `runBenchmark` function coordinates the lifecycle of a single sample across the core tags.

**Sample Execution Lifecycle**
```mermaid
sequenceDiagram
    participant R as runBenchmark (src/harness/run.ts)
    participant D as Dataset (src/harness/core.ts)
    participant P as ProgressReporter (src/harness/progress.ts)
    participant Sol as Solver (src/harness/core.ts)
    participant Sco as Scorer (src/harness/core.ts)

    R->>D: .samples (Stream)
    D-->>R: yield Sample
    R->>P: report(SampleStartEvent)
    R->>Sol: solve(TaskState)
    Note over Sol: Calls Model.generate
    Sol-->>R: return TaskState (completed)
    R->>Sco: score(TaskState, Target)
    Sco-->>R: return Score
    R->>P: report(SampleEndEvent)
    R->>R: aggregateMetrics(Score)
```
Sources: [src/harness/run.ts:80-140](), [src/harness/core.ts:10-60](), [src/harness/progress.ts:5-20]()

### Metrics and Result Persistence

As the run loop processes samples, it accumulates `RunResult` objects. These results contain the full transcript of the interaction, the final score, and metadata about the model used.

*   **Scoring**: Scores are aggregated into `AggregateMetrics` (e.g., accuracy, pass@k) using reducers like `meanEpochReducer` [src/harness/metric.ts:45-55]().
*   **Checkpointing**: The `CheckpointStore` tag allows the harness to save progress and resume interrupted runs by tracking which sample IDs have already been completed [src/harness/progress.ts:40-50]().
*   **Storage**: Final results are passed to the `ResultStore`, which typically persists them as Parquet files for efficient downstream analysis [src/results/result-store.ts:25-35]().

For details on how scores are calculated, see [Metrics and Scoring](#2.3). For details on how the harness tracks progress, see [Progress Reporting and Checkpointing](#2.4).

### Core Components Summary

| Component | Code Entity | Role |
| :--- | :--- | :--- |
| **Harness Engine** | `runBenchmark` | Orchestrates the Stream of samples and manages the Effect environment. |
| **Data Provider** | `Dataset` | Streams `Sample` records containing input messages and targets. |
| **Execution Logic** | `Solver` | Implements the "how" of the benchmark (e.g., Chain of Thought, Tool Use). |
| **Evaluation Logic** | `Scorer` | Compares model output to the expected target to produce a `ScoreValue`. |
| **Infrastructure** | `Model` | Provides the `generate` capability to interact with LLM endpoints. |
| **Persistence** | `ResultStore` | Saves the `RunResult` (logs, scores, metadata) to disk or cloud storage. |

Sources: [src/harness/run.ts:47-48](), [src/harness/core.ts:43-46](), [src/harness/core.ts:71-74](), [src/harness/core.ts:114-117](), [src/harness/model.ts:28-31](), [src/results/result-store.ts:12-15]()

---

