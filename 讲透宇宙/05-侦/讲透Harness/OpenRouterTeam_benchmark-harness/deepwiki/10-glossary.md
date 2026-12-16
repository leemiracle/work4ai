<!-- source: DeepWiki mcp.deepwiki.com · repo OpenRouterTeam/benchmark-harness · page 10 Glossary · fetched 2026-11-13 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bun.lock](bun.lock)
- [package.json](package.json)
- [src/benchmarks/benchmark-config.ts](src/benchmarks/benchmark-config.ts)
- [src/benchmarks/benchmark-meta.ts](src/benchmarks/benchmark-meta.ts)
- [src/benchmarks/deep-swe/benchmark.ts](src/benchmarks/deep-swe/benchmark.ts)
- [src/benchmarks/define-chat-benchmark.ts](src/benchmarks/define-chat-benchmark.ts)
- [src/benchmarks/registry.ts](src/benchmarks/registry.ts)

</details>



This page provides definitions for codebase-specific terms, abbreviations, and domain concepts used throughout the OpenRouter Benchmark Harness. It serves as a technical reference for onboarding engineers to understand the implementation details and data flow within the [Effect-TS](https://effect.website/) powered architecture.

## Core Abstractions

The harness is built on a "triad" of core abstractions defined as [Effect Tags](https://effect.website/docs/guides/context-management/services), allowing for modular benchmark definitions and dependency injection.

### Dataset
A service responsible for streaming benchmark samples. It typically wraps a data source (like HuggingFace) and converts raw rows into a standardized `Sample` type.
*   **Implementation**: Defined in [src/harness/dataset.ts:1-10]().
*   **Data Flow**: The `runBenchmark` loop consumes an `Effect.Stream` of samples from the `Dataset` layer [src/harness/run.ts:60-75]().

### Solver
 the logic that applies a model to a specific task state. It encapsulates the "agent loop" or "chat completion" logic.
*   **Implementation**: Defined in [src/harness/solver.ts:1-15]().
*   **Role**: It takes a `TaskState` (containing the prompt and message history) and returns a completed `TaskState` [src/harness/solver.ts:10-14]().

### Scorer
The evaluation logic that compares the `Solver`'s output against a `Target` (the ground truth).
*   **Implementation**: Defined in [src/harness/scorer.ts:1-20]().
*   **Output**: Produces a `Score` object containing a `ScoreValue` (typically a number or boolean) and optional metadata [src/harness/scorer.ts:12-18]().

### TaskState
An object representing the current state of a benchmark task, including the messages exchanged and any intermediate tool calls or agent steps.
*   **Implementation**: [src/harness/model.ts:25-35]().

---

## Domain Concepts

### Epoch
A single full pass through the dataset. Benchmarks often run multiple epochs (configured via `defaultEpochs`) to account for model variance.
*   **Reference**: `BenchmarkMeta` interface [src/benchmarks/benchmark-meta.ts:1-6]().

### Model vs. Responses Model
The harness distinguishes between two primary model interaction patterns:
1.  **Model**: Standard chat completions (OpenRouter compatible). Defined in [src/harness/model.ts:1-20]().
2.  **Responses Model**: A specialized provider for agentic benchmarks (like Deep-SWE) that provides OpenAI-compatible Responses API features. Defined in [src/providers/responses-model.ts:10-30]().

### Judge
An "LLM-as-a-judge" utility used to evaluate complex outputs that cannot be scored via simple string matching (e.g., in the Draco or SWE-Atlas benchmarks).
*   **Reference**: `judgeCall` function and `JudgeConfig` [src/judge/index.ts]().

---

## Technical Mapping: Natural Language to Code

The following diagrams bridge high-level benchmark concepts to their specific implementation entities in the codebase.

### Benchmark Execution Flow
This diagram shows how natural language components like "The Benchmark Configuration" and "The Evaluation Loop" map to specific code classes and functions.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Config["Benchmark Configuration"]
        Loop["Evaluation Loop"]
        Result["Persistence"]
    end

    subgraph "Code Entity Space"
        Config --> BRC["BenchmarkRunConfig [src/benchmarks/benchmark-config.ts]"]
        Loop --> RB["runBenchmark [src/harness/run.ts]"]
        Loop --> DS["Dataset Layer [src/harness/dataset.ts]"]
        Loop --> SL["Solver Layer [src/harness/solver.ts]"]
        Result --> RS["ResultStore [src/results/result-store.ts]"]
        Result --> PQ["runResultToParquet [src/results/parquet.ts]"]
    end
```
**Sources**: [src/harness/run.ts:1-100](), [src/benchmarks/benchmark-config.ts:1-100](), [src/results/result-store.ts:1-20]().

### Agentic Benchmark Implementation (Deep-SWE)
This diagram maps the components of an agentic benchmark (using sandboxes and specialized models) to the specific layers used in the `DEEP_SWE_BENCHMARK`.

```mermaid
graph LR
    subgraph "Agentic Concept"
        Agent["Agent Logic"]
        Sandbox["Code Execution"]
        ModelAPI["Responses API"]
    end

    subgraph "Code Entity Space"
        Agent --> DSS["makeDeepSweSolver [src/benchmarks/deep-swe/solver.ts]"]
        Sandbox --> MSL["makeModalSandboxLayer [src/benchmarks/harbor/modal-sandbox.ts]"]
        ModelAPI --> RML["makeResponsesModelLayer [src/providers/responses-model.ts]"]
        
        DSS --> DSL["DEEP_SWE_BENCHMARK [src/benchmarks/deep-swe/benchmark.ts]"]
        MSL --> DSL
        RML --> DSL
    end
```
**Sources**: [src/benchmarks/deep-swe/benchmark.ts:29-93](), [src/providers/responses-model.ts:1-50]().

---

## Glossary Table

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **BenchmarkMeta** | Static metadata (ID, default epochs, temperature) for a benchmark. | [src/benchmarks/benchmark-meta.ts:1-6]() |
| **InferenceOverride** | User-provided overrides for model parameters like `temperature` or `maxTokens`. | [src/benchmarks/benchmark-config.ts:33-43]() |
| **ResultStore** | Service interface for persisting benchmark results (Local or GCS). | [src/results/result-store.ts:5-15]() |
| **Sample** | A single unit of work from a dataset, containing an ID and input messages. | [src/harness/dataset.ts:5-15]() |
| **ScoreValue** | The raw result of a scorer (Boolean, Number, or Null). | [src/harness/scorer.ts:5-10]() |
| **ProviderSort** | Enum determining model selection logic (e.g., `price`, `throughput`). | [src/internal/enums.ts]() |
| **CheckpointStore** | Logic for saving/resuming benchmark progress to prevent data loss. | [src/harness/progress.ts]() |

**Sources**: [src/benchmarks/benchmark-meta.ts:1-124](), [src/benchmarks/benchmark-config.ts:1-100](), [src/harness/dataset.ts:1-20](), [src/harness/scorer.ts:1-20]().

## System Constants

The harness uses several standardized string unions and constants to ensure type safety across providers.

*   **REASONING_EFFORTS**: `["low", "medium", "high"]` [src/harness/constants.ts]().
*   **COST_TIERS**: `["low", "medium", "high"]` [src/harness/constants.ts]().
*   **IMAGE_DETAIL_VALUES**: `["low", "high", "auto"]` [src/harness/constants.ts]().

**Sources**: [src/benchmarks/benchmark-config.ts:1-8]()