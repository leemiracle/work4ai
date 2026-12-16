# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [bun.lock](bun.lock)
- [package.json](package.json)

</details>



The **OpenRouter Benchmark Harness** is a high-performance, TypeScript-native evaluation framework built on the [Effect](https://effect.website/) ecosystem. It is designed to run large-scale LLM benchmarks—ranging from simple multiple-choice questions (MCQ) to complex, agentic software engineering tasks—with robust concurrency, streaming results, and functional error handling.

Originally developed for internal use at OpenRouter, the harness provides a standardized way to measure model performance across various providers and endpoints while maintaining transparency in scoring methodologies.

## Purpose and Scope

The harness serves as the execution engine for OpenRouter's public and private benchmarking efforts. It abstracts away the complexities of:
- **Provider Integration**: Interfacing with OpenRouter and other OpenAI-compatible APIs.
- **Dataset Management**: Streaming samples from sources like HuggingFace.
- **Execution Control**: Managing concurrency, retries, and checkpointing for long-running evaluations.
- **Scoring**: Providing a unified interface for exact matches, MCQ parsing, and LLM-as-a-judge verdicts.

For a quick setup, see [Getting Started](#1.1).

## System Architecture

The harness is built around the "Dataset-Solver-Scorer" triad. This pattern ensures that the logic for fetching data, generating model responses, and evaluating those responses remains decoupled and testable.

### Conceptual Flow

```mermaid
graph TD
    subgraph "Code Entity Space"
        CLI["src/cli/index.ts"]
        Runner["src/runner/run-by-id.ts"]
        Harness["src/harness/run.ts: runBenchmark"]
        DatasetLayer["Dataset Layer"]
        SolverLayer["Solver Layer"]
        ScorerLayer["Scorer Layer"]
        ResultStore["ResultStore Layer"]
    end

    CLI -->|calls| Runner
    Runner -->|configures| Harness
    Harness -->|streams| DatasetLayer
    DatasetLayer -->|provides Sample| SolverLayer
    SolverLayer -->|generates TaskState| ScorerLayer
    ScorerLayer -->|produces Score| ResultStore
    ResultStore -->|writes| Parquet[".parquet files"]
```
**Sources:** [src/harness/run.ts:1-100](), [src/runner/run-by-id.ts:1-50](), [src/cli/index.ts:1-40]()

## Core Subsystems

### 1. The Harness Engine
The engine (located in `src/harness`) uses Effect Streams to process benchmark samples. It handles the lifecycle of a benchmark run, including epoch management and concurrency limits.
- **Key Symbol**: `runBenchmark` function in [src/harness/run.ts:69-158]().
- **For details, see [Core Harness Architecture](#2).**

### 2. Providers and Models
The harness communicates with external LLMs via a provider abstraction. It supports standard chat completions and specialized agentic interfaces.
- **Key Symbols**: `makeOpenRouterModelLayer` in [src/providers/openrouter-model.ts:114-150]() and `ResponsesModelService` in [src/providers/responses-model.ts:25-45]().
- **For details, see [Providers and Model Integration](#5).**

### 3. Benchmark Implementations
Benchmarks are defined as modular configurations that wire together specific datasets and logic.
- **Knowledge**: GPQA, MMLU-Pro.
- **Agentic**: Deep-SWE, SWE-Atlas (utilizing Modal sandboxes).
- **Search**: BrowseComp, HLE, DSQA.
- **For details, see [Benchmark Implementations](#4).**

## Execution Model: Natural Language to Code

The following diagram maps the logical steps of a benchmark evaluation to the specific code entities that handle them.

```mermaid
sequenceDiagram
    participant User as "User (CLI)"
    participant RunLoop as "runBenchmark (src/harness/run.ts)"
    participant DS as "Dataset (src/harness/core.ts)"
    participant SV as "Solver (src/harness/core.ts)"
    participant SC as "Scorer (src/harness/core.ts)"
    participant RS as "ResultStore (src/results/result-store.ts)"

    User->>RunLoop: bun run bench --benchmark gpqa
    loop Per Sample
        RunLoop->>DS: stream samples
        DS-->>RunLoop: Sample { input, target }
        RunLoop->>SV: solve(Sample)
        SV-->>RunLoop: TaskState { messages, output }
        RunLoop->>SC: score(TaskState, Target)
        SC-->>RunLoop: Score { value, answer }
        RunLoop->>RS: record(SampleScore)
    end
    RunLoop->>User: AggregateMetrics (Accuracy, etc.)
```
**Sources:** [src/harness/core.ts:10-60](), [src/harness/run.ts:110-140](), [src/results/result-store.ts:10-25]()

## Getting Started

To run your first benchmark, you need [Bun](https://bun.sh/) installed.

1. **Install dependencies**: `bun install`
2. **Set Environment**: Export `OPENROUTER_API_KEY`.
3. **Execute**: 
   ```bash
   bun run bench --benchmark gpqa_diamond --model openai/gpt-4o-mini --limit 5
   ```

For detailed setup instructions and environment variable configurations, see **[Getting Started](#1.1)**.

## Project Navigation

- **[CLI Reference](#1.2)**: Detailed breakdown of command-line flags like `--concurrency`, `--epochs`, and `--solver-config`.
- **[Project Structure](#1.3)**: A map of the directory layout and where to add new benchmarks or providers.
- **[Benchmark Configuration System](#3)**: How to use `BenchmarkMeta` and `defineChatBenchmark` to register new evaluations.

**Sources:** [package.json:28-35](), [README.md:1-9]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [bun.lock](bun.lock)
- [package.json](package.json)

</details>



The OpenRouter Benchmark Harness is a TypeScript-based execution engine built on [Effect-TS](https://effect.website/) for running Large Language Model (LLM) evaluations. It provides a scalable infrastructure for porting and executing benchmarks like GPQA, MMLU-Pro, and agentic software engineering tasks.

This guide covers the local setup, environment configuration, and execution of your first benchmark.

## Local Setup

The harness uses [Bun](https://bun.sh/) as its runtime, package manager, and test runner.

### 1. Install Dependencies
Clone the repository and install the required packages. The harness relies on `effect` for functional primitives, `hyparquet` for result persistence, and `@openrouter/sdk` for model communication.

```bash
bun install
```
Sources: [package.json:37-52](), [README.md:6-6]()

### 2. Configure Environment Variables
Create a `.env` file or export the following variables in your terminal. These are required for model inference, dataset retrieval, and logging control.

| Variable | Description | Required |
| :--- | :--- | :--- |
| `OPENROUTER_API_KEY` | Your OpenRouter API key for model inference. | Yes |
| `HF_TOKEN` | HuggingFace read token for downloading datasets. | Yes (for HF benchmarks) |
| `LOG_LEVEL` | Controls verbosity (`debug`, `info`, `warn`, `error`). | No (defaults to `info`) |
| `BENCH_HARNESS_APP_REFERRER` | Referrer URL sent in OpenRouter headers. | No |

Sources: [src/internal/log.ts:7-15](), [src/datasets/huggingface.ts:31-31](), [src/providers/openrouter-model.ts:83-83]()

## Running Your First Benchmark

Benchmarks are executed via the `bun run bench` command, which points to the CLI entry point at `src/cli/index.ts`.

### Basic Execution
To run a specific benchmark (e.g., GPQA Diamond) against a model with a small sample limit:

```bash
bun run bench -- --benchmark gpqa_diamond --model openai/gpt-4o-mini --limit 5
```
Sources: [package.json:29-29](), [README.md:7-7]()

### Execution Data Flow
The following diagram illustrates the flow from the CLI command to the core harness execution.

**CLI to Harness Execution Flow**
```mermaid
graph TD
    subgraph "CLI Space"
        CLI["src/cli/index.ts"]
        Parser["Command Parser"]
    end

    subgraph "Logic Space"
        Runner["src/runner/run-by-id.ts: runBenchmarkById"]
        Registry["src/benchmarks/registry.ts: benchmarkRegistry"]
        Harness["src/harness/run.ts: runBenchmark"]
    end

    CLI --> Parser
    Parser -- "Parsed Flags" --> Runner
    Runner -- "Lookup Meta" --> Registry
    Runner -- "Configured Effect" --> Harness
    Harness -- "Stream Samples" --> Output["bench-results/*.parquet"]
```
Sources: [src/cli/index.ts:1-20](), [src/runner/run-by-id.ts:25-45](), [src/harness/run.ts:60-80]()

## System Architecture Overview

The harness is built around a triad of Effect Tags: `Dataset`, `Solver`, and `Scorer`. When you run a benchmark, the system constructs a layer for each, injects them into the `runBenchmark` function, and processes samples through a concurrent stream.

### Core Entity Mapping
This diagram maps the high-level benchmark concepts to their specific code implementations.

**Entity Mapping: Concepts to Code**
```mermaid
graph LR
    subgraph "Natural Language Space"
        Data["Benchmark Data"]
        Model["Model Logic"]
        Eval["Evaluation Logic"]
        Store["Result Saving"]
    end

    subgraph "Code Entity Space"
        Data --- Dataset["Dataset Tag<br/>(src/harness/core.ts)"]
        Model --- Solver["Solver Tag<br/>(src/harness/core.ts)"]
        Eval --- Scorer["Scorer Tag<br/>(src/harness/core.ts)"]
        Store --- ResultStore["ResultStore Tag<br/>(src/results/result-store.ts)"]
    end

    Dataset -.-> HFLoader["src/datasets/huggingface.ts"]
    Solver -.-> ORModel["src/providers/openrouter-model.ts"]
    ResultStore -.-> Parquet["src/results/parquet.ts"]
```
Sources: [src/harness/core.ts:40-100](), [src/results/result-store.ts:10-25](), [src/datasets/huggingface.ts:50-60]()

## Common CLI Flags

| Flag | Description |
| :--- | :--- |
| `--benchmark` | The ID of the benchmark to run (e.g., `mmlu_pro`, `gpqa_diamond`). |
| `--model` | The model identifier (e.g., `anthropic/claude-3.5-sonnet`). |
| `--limit` | Maximum number of samples to process. |
| `--concurrency` | Number of samples to process in parallel (defaults to 1). |
| `--epochs` | Number of times to repeat each sample. |

Sources: [src/cli/index.ts:1-50](), [src/harness/run.ts:60-70]()

## Troubleshooting

### Logging
If the benchmark fails or hangs, increase the log verbosity to see the internal Effect-TS traces and HTTP request logs:
```bash
LOG_LEVEL=debug bun run bench -- --benchmark gpqa_diamond --model openai/gpt-4o-mini
```
Sources: [src/internal/log.ts:10-20]()

### Missing Tokens
If you encounter `401 Unauthorized` or `403 Forbidden` errors:
1. Ensure `OPENROUTER_API_KEY` is set for model calls.
2. Ensure `HF_TOKEN` is set for benchmarks that pull from HuggingFace (most knowledge benchmarks).

Sources: [src/datasets/huggingface.ts:31-35](), [src/providers/openrouter-model.ts:80-90]()

---

# Page: CLI Reference

# CLI Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [package.json](package.json)
- [src/benchmarks/benchmark-config.ts](src/benchmarks/benchmark-config.ts)

</details>



The OpenRouter Benchmark Harness provides a unified command-line interface via `bun run bench`. This tool orchestrates the execution of various benchmark suites, handling model communication, concurrency, result persistence, and progress tracking.

## Command Overview

The primary entry point is defined in `package.json` as a script [package.json:29-29](), pointing to the CLI implementation in `src/cli/index.ts`.

```bash
bun run bench -- [flags]
```

### Execution Flow
The CLI translates command-line arguments into a `BenchmarkRunConfig` [src/benchmarks/benchmark-config.ts:333-356](), which is then passed to the core runner.

Title: CLI Execution Flow
```mermaid
graph TD
  subgraph "CLI Layer"
    CLI["src/cli/index.ts"] -- "parseArgs" --> ARGS["Command Line Args"]
    ARGS -- "createConfig" --> CFG["BenchmarkRunConfig"]
  end

  subgraph "Harness Layer"
    CFG -- "runBenchmarkById" --> RUNNER["src/runner/run-by-id.ts"]
    RUNNER -- "runBenchmark" --> LOOP["src/harness/run.ts"]
  end

  subgraph "Persistence"
    LOOP -- "SampleEndEvent" --> STORE["src/results/result-store.ts"]
    STORE -- "write" --> PARQUET["bench-results/*.parquet"]
  end

  CLI -- "Effect.runPromise" --> LOOP
```
Sources: [src/cli/index.ts:1-255](), [src/runner/run-by-id.ts:25-78](), [src/harness/run.ts:50-150]()

## Argument Reference

### Core Configuration
| Flag | Type | Description |
| :--- | :--- | :--- |
| `--benchmark` | `string` | The ID of the benchmark to run (e.g., `gpqa_diamond`, `mmlu_pro`). |
| `--model` | `string` | The OpenRouter model identifier (e.g., `openai/gpt-4o`). |
| `--limit` | `number` | Maximum number of samples to process from the dataset. |
| `--epochs` | `number` | Number of times to repeat the benchmark for each sample. |
| `--concurrency` | `number` | Number of concurrent requests/samples to process. Defaults to `1`. |

### Model Inference Overrides
These flags override the default settings defined in the benchmark metadata.
| Flag | Type | Description |
| :--- | :--- | :--- |
| `--temperature` | `number` | Sampling temperature. Note: Some benchmarks fix this to `0`. |
| `--max-tokens` | `number` | Maximum tokens for the model response. |
| `--reasoning-effort` | `low\|medium\|high` | For models supporting reasoning effort (e.g., o1). |
| `--cost-tier` | `string` | OpenRouter cost tier preference [src/harness/constants.ts:1-5](). |
| `--endpoint-id` | `string` | Specific OpenRouter endpoint ID to target. |
| `--image-detail` | `low\|high\|auto` | Detail level for vision tasks [src/harness/constants.ts:7-11](). |

### Execution Control
| Flag | Type | Description |
| :--- | :--- | :--- |
| `--start` | `number` | The starting index in the dataset (0-based). |
| `--end` | `number` | The ending index in the dataset. |
| `--resume-id` | `string` | A `runId` to resume a previous execution by skipping finished samples. |
| `--artifact-dir` | `string` | Directory for storing intermediate artifacts (used by Draco/SWE benchmarks). |
| `--solver-config` | `string` | Path to a JSON/TOML file for complex solver configurations (e.g., Search lanes). |

Sources: [src/benchmarks/benchmark-config.ts:33-57](), [src/cli/index.ts:40-120]()

## Configuration Mapping

The CLI uses Zod schemas to validate and transform inputs into internal types. The `ModelBenchmarkBaseSchema` [src/benchmarks/benchmark-config.ts:52-57]() serves as the foundation for most configurations.

Title: CLI Argument to Config Mapping
```mermaid
classDiagram
    class CLI_Args {
        --benchmark: string
        --model: string
        --concurrency: number
    }
    class BenchmarkRunConfig {
        +benchmarkId: string
        +model: string
        +concurrency: number
        +inferenceOverrides: InferenceOverride
    }
    class InferenceOverride {
        +temperature: number?
        +maxTokens: number?
        +reasoningEffort: enum?
    }
    CLI_Args ..> BenchmarkRunConfig : "parsed by zod"
    BenchmarkRunConfig *-- InferenceOverride : "contains"
```
Sources: [src/benchmarks/benchmark-config.ts:33-84](), [src/cli/index.ts:140-180]()

## Output Format

### Terminal Output
The CLI utilizes `cli-progress` to show real-time status [src/harness/progress.ts:1-30]().
- **Progress Bar**: Shows `[Completed/Total]` samples.
- **Live Metrics**: Displays current Accuracy and Error counts.

### Result Files
Results are persisted as Apache Parquet files in the `bench-results/` directory [src/results/parquet.ts:10-40](). The schema includes:
- `sample_id`: Unique identifier from the dataset.
- `input`: The prompt/messages sent to the model.
- `output`: The raw model response.
- `score`: The numerical value assigned by the `Scorer`.
- `metadata`: JSON string containing model parameters and usage stats.

Sources: [src/results/parquet-schema.ts:1-100](), [src/results/result-store.ts:10-30]()

## Exit Codes

The harness follows standard Unix exit code conventions:

| Code | Meaning | Description |
| :--- | :--- | :--- |
| `0` | Success | The benchmark completed all requested samples successfully. |
| `1` | Runtime Error | A fatal error occurred (e.g., API key missing, network failure). |
| `2` | Config Error | Invalid arguments or benchmark ID provided. |
| `130` | Interrupted | The process was terminated via `SIGINT` (Ctrl+C). |

Sources: [src/cli/index.ts:240-255](), [src/internal/log.ts:1-20]()

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)
- [src/benchmarks/define-chat-benchmark.ts](src/benchmarks/define-chat-benchmark.ts)
- [src/benchmarks/registry.ts](src/benchmarks/registry.ts)

</details>



This page provides a technical map of the `benchmark-harness` repository. The project is built using [Effect-TS](https://effect.website/), a functional programming library for TypeScript, which dictates much of the directory structure and service-oriented architecture [package.json:4-4]().

## Directory Overview

The codebase is organized into a modular structure where the core execution logic is separated from specific benchmark implementations and provider integrations.

| Directory | Purpose |
| :--- | :--- |
| `src/harness` | Core abstractions and the main execution engine (run loop). |
| `src/benchmarks` | Implementation of specific evaluation suites (e.g., GPQA, SWE-bench). |
| `src/providers` | Implementations of the `Model` interface (OpenRouter, Responses API). |
| `src/results` | Logic for persisting benchmark runs to Parquet and GCS. |
| `src/cli` | Entry point for the `bun run bench` command. |
| `src/datasets` | Utilities for streaming data from external sources like HuggingFace. |
| `src/runner` | High-level orchestrator that connects the CLI to the Harness. |
| `src/runtime` | Infrastructure for retries, generation IDs, and global state. |
| `src/judge` | Infrastructure for LLM-as-a-judge evaluations. |
| `src/internal` | Shared utilities, logging, and functional programming helpers. |
| `test/` | Unit and integration tests, including network mocking utilities. |

## Core Architecture Flow

The following diagram illustrates how a benchmark request flows through the various directories, from the CLI entry point to the final result storage.

**System Data Flow: CLI to Result**
```mermaid
graph TD
  subgraph "src/cli"
    CLI["index.ts"] -- "parses flags" --> RUN_BY_ID["runner/run-by-id.ts"]
  end

  subgraph "src/runner"
    RUN_BY_ID -- "resolves" --> REG["benchmarks/registry.ts"]
    RUN_BY_ID -- "calls" --> RUN_BENCH["harness/run.ts"]
  end

  subgraph "src/harness"
    RUN_BENCH["runBenchmark"] -- "streams" --> DATASET["dataset.ts"]
    RUN_BENCH -- "executes" --> SOLVER["solver.ts"]
    RUN_BENCH -- "evaluates" --> SCORER["scorer.ts"]
  end

  subgraph "src/providers"
    SOLVER -- "requests" --> OR_MODEL["openrouter-model.ts"]
    SOLVER -- "requests" --> RESP_MODEL["responses-model.ts"]
  end

  subgraph "src/results"
    RUN_BENCH -- "saves" --> STORE["result-store.ts"]
    STORE -- "serializes" --> PARQUET["parquet.ts"]
  end
```
Sources: [src/cli/index.ts](), [src/runner/run-by-id.ts](), [src/harness/run.ts](), [src/results/result-store.ts]()

---

## Detailed Directory Breakdown

### `src/harness`
The "brain" of the project. It defines the `Dataset`, `Solver`, and `Scorer` tags (interfaces) that every benchmark must satisfy.
*   **`run.ts`**: Contains the `runBenchmark` function, which manages the concurrency stream and epoch loops [src/harness/run.ts:19-19]().
*   **`model.ts`**: Defines the `Model` service used by solvers to generate text or tool calls [src/harness/model.ts:17-17]().

### `src/benchmarks`
Contains the domain-specific logic for every supported benchmark.
*   **`registry.ts`**: The central index of all available benchmarks [src/benchmarks/registry.ts:22-40]().
*   **`define-chat-benchmark.ts`**: A factory function that simplifies creating standard chat-based benchmarks by wiring together a dataset, model, and MCQ scorer [src/benchmarks/define-chat-benchmark.ts:42-46]().
*   **Subdirectories**: Each benchmark (e.g., `src/benchmarks/gpqa`, `src/benchmarks/deep-swe`) contains its own prompts, dataset mapping, and custom scoring logic.

### `src/providers`
Implements the connection to LLM backends.
*   **`openrouter-model.ts`**: The primary provider, handling SSE (Server-Sent Events) and OpenRouter-specific headers [src/providers/openrouter-model.ts:19-19]().
*   **`responses-model.ts`**: Implementation for the Responses API, often used in agentic benchmarks like `Deep-SWE` [src/providers/responses-model.ts:5-5]().

### `src/results`
Handles the persistence of benchmark outputs.
*   **`parquet.ts`**: Converts internal `RunResult` objects into the Parquet format for efficient storage and analysis [src/results/parquet.ts:21-21]().
*   **`result-store.ts`**: Provides the `ResultStore` service, which can be implemented locally (filesystem) or via Google Cloud Storage [src/results/result-store.ts:24-24]().

### `src/internal`
Lower-level infrastructure that supports the Effect runtime.
*   **`log.ts` & `effect-logger.ts`**: Custom logging implementation that maps Effect log levels to GCP-compatible severity levels [src/internal/log.ts:25-25](), [src/internal/effect-logger.ts:26-26]().
*   **`guards.ts`**: Type guards for safe runtime validation.

## Entity Mapping: Code to Logic

This diagram maps specific code entities (Classes, Tags, and Functions) to their functional roles within the harness.

**Entity Map: Core Abstractions**
```mermaid
classDiagram
    class Benchmark {
        <<interface>>
        +id: string
        +makeLayer(input): Layer
    }
    class Dataset {
        <<Tag>>
        +stream: Stream
    }
    class Solver {
        <<Tag>>
        +solve(state): Effect
    }
    class Scorer {
        <<Tag>>
        +score(sample, state): Effect
    }
    class Model {
        <<Tag>>
        +generate(messages): Effect
    }

    Benchmark ..> Dataset : provides
    Benchmark ..> Solver : provides
    Benchmark ..> Scorer : provides
    Solver ..> Model : uses
    
    style Dataset fill:none,stroke-dasharray: 5 5
    style Solver fill:none,stroke-dasharray: 5 5
    style Scorer fill:none,stroke-dasharray: 5 5
    style Model fill:none,stroke-dasharray: 5 5
```
Sources: [src/benchmarks/types.ts:22-22](), [src/harness/dataset.ts:12-12](), [src/harness/solver.ts:18-18](), [src/harness/scorer.ts:16-16](), [src/harness/model.ts:14-14]()

## Testing Infrastructure (`test/`)
The `test/` directory mirrors the `src/` structure and includes specialized helpers:
*   **`helpers/block-network.ts`**: Intercepts `fetch` calls to ensure tests do not make unintended API requests.
*   **`fixtures/`**: Contains static JSON and SSE responses used to mock LLM provider outputs.

Sources: [package.json:31-31](), [src/benchmarks/registry.ts:1-49](), [src/benchmarks/define-chat-benchmark.ts:1-88]()

---

# Page: Core Harness Architecture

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

# Page: Core Abstractions: Dataset, Solver, Scorer

# Core Abstractions: Dataset, Solver, Scorer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)
- [src/benchmarks/define-chat-benchmark.ts](src/benchmarks/define-chat-benchmark.ts)

</details>



This page provides a deep dive into the three fundamental Effect Tags that every benchmark implements: **Dataset**, **Solver**, and **Scorer**. These abstractions form the core execution pipeline of the OpenRouter Benchmark Harness, enabling a unified interface for streaming samples, applying models to tasks, and evaluating outputs.

## The Core Triad

The harness is built on [Effect-TS](https://effect.website/), using `Context.Tag` to define the primary services required to run a benchmark. This allows for clean dependency injection and modularity across different types of benchmarks (e.g., MCQ, Agentic, Search).

### 1. Dataset
The `Dataset` service is responsible for providing a stream of samples to be evaluated. It abstracts away the source of the data, whether it be HuggingFace, local files, or remote APIs.

*   **Role**: Stream `Sample` objects.
*   **Key Type**: `Sample` represents a single unit of work in a benchmark. It contains an `id`, `input` (the prompt or task description), and a `target` (the ground truth or criteria).
*   **Implementation**: Benchmarks typically use `makeHfDatasetLayer` to load data from HuggingFace [src/datasets/huggingface.ts:130-132]().

### 2. Solver
The `Solver` service defines how a model interacts with a sample. It takes the current state of a task and produces a final completion.

*   **Role**: Apply a model to a `TaskState`.
*   **Key Type**: `TaskState` tracks the conversation history (`ChatMessage[]`) and any metadata associated with the current sample execution.
*   **Implementation**: In chat-based benchmarks, the solver usually calls the `Model` service to generate a response and updates the `TaskState` [src/harness/solver.ts:15-17]().

### 3. Scorer
The `Scorer` service evaluates the output produced by the Solver against the target defined in the Sample.

*   **Role**: Produce a `Score` based on the `TaskState` and `Target`.
*   **Key Type**: `Score` contains a `value` (e.g., "CORRECT", "INCORRECT"), a numeric `score` (typically 0 or 1), and optional `explanation`.
*   **Implementation**: Scorers range from simple exact-match string comparisons to complex LLM-as-judge logic [src/harness/scorer.ts:17-19]().

---

## Entity Relationship Diagram

The following diagram bridges the "Natural Language Space" (benchmark concepts) to the "Code Entity Space" (specific types and interfaces).

**System Architecture: Data Flow and Types**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Data["Raw Data Source"]
        Logic["Model Interaction"]
        Eval["Evaluation Logic"]
    end

    subgraph "Code Entity Space (src/harness/)"
        D_Tag["Dataset Tag"]
        S_Tag["Solver Tag"]
        C_Tag["Scorer Tag"]
        
        Sample["Sample { id, input, target }"]
        TState["TaskState { messages, metadata }"]
        Score["Score { value, score, explanation }"]
    end

    Data --> D_Tag
    D_Tag -- "yields" --> Sample
    Logic --> S_Tag
    Sample -- "initializes" --> TState
    TState -- "processed by" --> S_Tag
    Eval --> C_Tag
    S_Tag -- "produces final" --> TState
    TState -- "evaluated by" --> C_Tag
    C_Tag -- "returns" --> Score

    style D_Tag stroke-dasharray: 5 5
    style S_Tag stroke-dasharray: 5 5
    style C_Tag stroke-dasharray: 5 5
```
**Sources**: [src/harness/dataset.ts:7-18](), [src/harness/solver.ts:5-18](), [src/harness/scorer.ts:5-20]().

---

## Data Structures and Types

### ChatMessage and TaskState
The `TaskState` is the primary object passed through the solver. It encapsulates the interaction history.

| Type | Field | Description |
| :--- | :--- | :--- |
| `ChatMessage` | `role` | "user", "assistant", or "system". |
| | `content` | The text or multimodal content of the message. |
| `TaskState` | `messages` | An array of `ChatMessage` representing the history [src/harness/model.ts:8-12](). |
| | `metadata` | Arbitrary record for tracking solver-specific data. |

### Sample and Target
A `Sample` is the input provided by the `Dataset`.

*   **`input`**: Can be a string or an array of `ChatMessage`.
*   **`target`**: The expected answer. This is often a string (for MCQ) or a list of strings (for multi-answer tasks) [src/harness/dataset.ts:7-13]().

### Score and ScoreValue
The result of a benchmark iteration.

*   **`ScoreValue`**: An enum-like string: `"CORRECT"`, `"INCORRECT"`, or `"PARTIAL"` [src/harness/scorer.ts:7-11]().
*   **`Score`**: The full object containing the `value`, the numeric `score`, and `answer` (the model's extracted answer) [src/harness/scorer.ts:13-20]().

---

## Implementation Pattern: defineChatBenchmark

Most benchmarks use the `defineChatBenchmark` factory to wire these components together. This factory standardizes how the `Dataset`, `Solver`, and `Scorer` layers are constructed and merged.

**Execution Logic: defineChatBenchmark Flow**
```mermaid
sequenceDiagram
    participant B as Benchmark
    participant D as DatasetLayer
    participant M as ModelLayer
    participant S as SolverLayer
    participant C as ScorerLayer

    Note over B: defineChatBenchmark()
    B->>D: makeDatasetLayer(retryConfig)
    B->>M: makeOpenRouterModelLayer(config)
    B->>S: layerEffect(Solver)
    S->>M: yield* Model
    S-->>B: Solver Service
    B->>C: layerSucceed(Scorer)
    Note over B: layerMergeAll(D, S, C)
```
**Sources**: [src/benchmarks/define-chat-benchmark.ts:46-80]().

### Key Functions
*   **`makeDatasetLayer`**: Returns an Effect `Layer` providing the `Dataset` service [src/benchmarks/define-chat-benchmark.ts:33]().
*   **`makeSolver`**: A factory function that takes a `ModelService` and returns a `SolverService` [src/benchmarks/define-chat-benchmark.ts:39]().
*   **`scorer`**: A static `ScorerService` implementation [src/benchmarks/define-chat-benchmark.ts:38]().

---

## Data Flow in the Run Loop

The orchestration of these components happens in `runBenchmark`. The flow is as follows:

1.  **Stream**: The `Dataset` provides a stream of `Sample` objects [src/harness/run.ts:98-100]().
2.  **Solve**: For each sample, the `Solver` is called with an initial `TaskState` derived from `Sample.input` [src/harness/run.ts:153-157]().
3.  **Score**: The resulting `TaskState` and the `Sample.target` are passed to the `Scorer` [src/harness/run.ts:167-171]().
4.  **Aggregate**: The `Score` is collected into `RunResult` for final reporting.

**Sources**: [src/harness/run.ts:86-180](), [src/harness/dataset.ts:15-18](), [src/harness/solver.ts:15-18](), [src/harness/scorer.ts:17-20]().

---

# Page: Run Loop and Concurrency

# Run Loop and Concurrency

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)
- [src/benchmarks/define-chat-benchmark.ts](src/benchmarks/define-chat-benchmark.ts)

</details>



The run loop is the heart of the OpenRouter Benchmark Harness, responsible for orchestrating the execution of benchmarks across multiple samples and epochs. It leverages the **Effect-TS** library to manage high-concurrency streaming, error handling, and resource injection.

The primary entry point for this orchestration is the `runBenchmark` function defined in `src/harness/run.ts`.

## Orchestration Logic

The `runBenchmark` function coordinates the lifecycle of a benchmark run, from sample generation to result accumulation. It transforms a stream of dataset samples into a stream of evaluated results while respecting concurrency limits.

### Data Flow Overview

1.  **Sample Generation**: The `Dataset` layer provides a stream of `Sample` objects.
2.  **Epoch Expansion**: Each sample is duplicated across the requested number of epochs using `sampleEpochStream`.
3.  **Concurrent Execution**: Samples are processed through the `Solver` and `Scorer` concurrently.
4.  **Event Reporting**: Progress is reported via the `ProgressReporter` for every step.
5.  **Aggregation**: Individual `SampleScore` objects are collected into a final `RunResult`.

### Diagram: Run Loop Orchestration

This diagram illustrates how `runBenchmark` bridges the high-level benchmark definition with the low-level Effect-TS execution stream.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Benchmark Definition"]
        B["Concurrency Control"]
        C["Error Strategy"]
    end

    subgraph "Code Entity Space (src/harness/run.ts)"
        A --> RUN["runBenchmark()"]
        B --> STR["Stream.mapEffect(runSample)"]
        C --> DEG["degradeSolverErrors flag"]
        
        RUN --> SES["sampleEpochStream()"]
        SES --> RS["runSample()"]
        RS --> SOL["Solver.solve()"]
        SOL --> SCO["Scorer.score()"]
        SCO --> ACC["RunResult accumulation"]
    end
```
Sources: [src/harness/run.ts:102-140](), [src/harness/run.ts:169-214]()

## Concurrent Execution via Streams

The harness utilizes `Effect Stream` to handle massive datasets efficiently. The concurrency is controlled by the `concurrency` parameter passed to `runBenchmark`, which is applied to the stream processing via `Stream.mapEffect`.

### The `sampleEpochStream`
This internal helper function takes the base dataset stream and repeats each sample for the specified number of epochs. It assigns a unique `sampleId` to every execution instance, combining the original sample ID with the epoch index.

### The `runSample` Function
The `runSample` function represents the atomic unit of work for a single sample in a single epoch. It performs the following steps:
1.  **Start Event**: Fires `ProgressReporter.report(SampleStartEvent)`.
2.  **Solving**: Calls `Solver.solve(sample.taskState)` to get a `ModelResponse`.
3.  **Scoring**: Passes the response and the sample's `Target` to `Scorer.score()`.
4.  **End Event**: Fires `ProgressReporter.report(SampleEndEvent)` with the resulting `SampleScore`.

Sources: [src/harness/run.ts:169-191](), [src/harness/run.ts:217-251]()

## Error Handling Strategies

The harness distinguishes between different types of failures to ensure that a single model timeout doesn't crash an entire benchmark run.

### ModelError vs. SolverError
-   **ModelError**: Represents issues at the inference provider level (e.g., rate limits, timeouts, connection resets). These are typically handled by the retry logic in the provider layer.
-   **SolverError**: Represents a failure within the benchmark's logic or a fatal error returned by the model that prevents scoring.

### The `degradeSolverErrors` Flag
In `runBenchmark`, the `degradeSolverErrors` flag (defaulting to `true`) determines how the system reacts to `SolverError`. 
-   If `true`: The error is caught, and a "skipped" `SampleScore` is returned. This allows the benchmark to continue and provide a partial result.
-   If `false`: The error is allowed to bubble up, terminating the entire benchmark stream.

| Error Type | Behavior with `degradeSolverErrors: true` | Behavior with `degradeSolverErrors: false` |
| :--- | :--- | :--- |
| **ModelError** | Retried (per provider config) | Retried (per provider config) |
| **SolverError** | Recorded as `skipped`, execution continues | Execution halts immediately |

Sources: [src/harness/run.ts:102-120](), [src/harness/run.ts:253-273]()

## Accumulation of RunResult

As samples complete, their `SampleScore` objects are collected. The final output of `runBenchmark` is a `RunResult` object, which encapsulates the entire state of the benchmark execution.

### Diagram: RunResult Data Structure
This diagram maps the internal components of the `RunResult` as defined in the harness core.

```mermaid
classDiagram
    class RunResult {
        +BenchmarkMeta benchmark
        +BenchmarkRunConfig config
        +SampleScore[] scores
        +AggregateMetrics metrics
        +DateTime completedAt
    }
    class SampleScore {
        +string sampleId
        +number epoch
        +Score score
        +ModelUsage usage
        +Error error (optional)
    }
    class AggregateMetrics {
        +number accuracy
        +number totalQuestions
        +number correctAnswers
    }

    RunResult *-- SampleScore
    RunResult *-- AggregateMetrics
```
Sources: [src/harness/run.ts:142-167](), [src/harness/metric.ts:1-20]()

## Implementation Details

The following table summarizes the key functions within `src/harness/run.ts` and their roles:

| Function | Role |
| :--- | :--- |
| `runBenchmark` | The main entry point. Orchestrates the Stream, applies concurrency, and collects results into a `RunResult`. |
| `sampleEpochStream` | Multiplies the `Dataset` stream by the number of epochs and attaches epoch metadata. |
| `runSample` | Executes the `Solver` -> `Scorer` pipeline for a single sample. |
| `accumulateResults` | A reducer-style logic that gathers `SampleScore` items and computes final metrics. |

Sources: [src/harness/run.ts:22-140]()

---

# Page: Metrics and Scoring

# Metrics and Scoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)
- [src/benchmarks/benchmark-meta.ts](src/benchmarks/benchmark-meta.ts)

</details>



The OpenRouter Benchmark Harness employs a functional approach to metric aggregation, leveraging `Effect` to process results across multiple epochs and samples. Metrics are computed at three levels: individual **Sample Scores**, **Epoch Aggregates**, and the final **Run Result**.

## Metric Abstractions and Data Flow

The scoring system transforms raw solver outputs into structured `AggregateMetrics` through a pipeline of reducers and collectors.

### Core Data Structures
The primary container for scoring information is the `SampleScore` interface, which encapsulates the evaluation of a single sample within a specific epoch.

| Type | Description | Location |
| :--- | :--- | :--- |
| `ScoreValue` | A union of `number`, `boolean`, or `null` (for skipped questions). | [src/harness/metric.ts:1-1]() |
| `SampleScore` | Includes `value` (`ScoreValue`), `answer` (raw string), and optional `metadata`. | [src/harness/metric.ts:3-7]() |
| `AggregateMetrics` | The final object containing `accuracy`, `totalQuestions`, `correctAnswers`, and `skippedQuestions`. | [src/harness/metric.ts:9-14]() |

### Implementation: Reducers and Utilities
Scoring logic is centralized in `src/harness/metric.ts`, providing pure functions for aggregation:

*   **`countByValue`**: Analyzes an array of `SampleScore` objects to count occurrences of specific `ScoreValue` types. It explicitly identifies "correct" answers (where value is `true` or `1`) and "skipped" answers (where value is `null`). [src/harness/metric.ts:16-32]()
*   **`meanEpochReducer`**: Aggregates scores across multiple epochs for the same sample. It calculates the mean of non-null scores. If all epochs for a sample are `null`, the result is `null`. [src/harness/metric.ts:34-47]()

### Natural Language to Code Mapping: Scoring Pipeline

This diagram maps the conceptual scoring stages to the specific code entities that handle them.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Individual Answer"]
        B["Sample Evaluation"]
        C["Epoch Averaging"]
        D["Final Accuracy"]
    end

    subgraph "Code Entity Space"
        direction LR
        A1["ChatMessage"] --> B1["Scorer.score"]
        B1 --> C1["SampleScore"]
        C1 --> D1["meanEpochReducer"]
        D1 --> E1["countByValue"]
        E1 --> F1["AggregateMetrics"]
    end

    A -.-> A1
    B -.-> B1
    C -.-> D1
    D -.-> F1
```
**Sources:** [src/harness/metric.ts:1-50](), [src/harness/run.ts:95-120]()

## Run-Level Scoring and Primary Metrics

Each benchmark definition specifies how its metrics should be presented in the final output via the `Benchmark` interface.

### Benchmark Metadata and Configuration
Benchmarks are registered with metadata that influences scoring, such as `defaultEpochs`. For example, `GPQA_META` defaults to 10 epochs to ensure statistical significance, while `MMLU_PRO_META` defaults to 1.

*   **BenchmarkMeta**: Defines `id`, `defaultEpochs`, and `temperature`. [src/benchmarks/benchmark-meta.ts:1-6]()
*   **Benchmark Interface**: Contains two critical properties for final reporting:
    *   `runLevelScores`: A function taking `AggregateMetrics` and returning a record of custom score names to numbers. [src/benchmarks/types.ts:40-40]()
    *   `primaryScore`: A string identifying which key in `runLevelScores` represents the main performance indicator (e.g., "accuracy"). [src/benchmarks/types.ts:41-41]()

### RunResult Computation
The `runBenchmark` function in `src/harness/run.ts` orchestrates the final aggregation. It takes the stream of `SampleScore` objects and performs the following:

1.  **Grouping**: Groups scores by `sample.id`. [src/harness/run.ts:102-105]()
2.  **Epoch Reduction**: Applies `meanEpochReducer` to each group to get a single score per sample. [src/harness/run.ts:106-108]()
3.  **Metric Calculation**: Passes the reduced scores to `countByValue` to generate `AggregateMetrics`. [src/harness/run.ts:109-114]()
4.  **Final Result Construction**: Combines these metrics with the benchmark's `runLevelScores` logic to produce a `RunResult`. [src/harness/run.ts:116-127]()

### Logic Flow: From Sample to RunResult

```mermaid
sequenceDiagram
    participant S as Scorer
    participant R as meanEpochReducer
    participant C as countByValue
    participant B as Benchmark Definition
    participant RR as RunResult

    S->>R: List of SampleScore (multiple epochs)
    R->>C: Reduced SampleScore (mean across epochs)
    C->>B: AggregateMetrics (accuracy, counts)
    B->>RR: primaryScore & runLevelScores
```
**Sources:** [src/harness/run.ts:95-130](), [src/harness/metric.ts:16-47](), [src/benchmarks/types.ts:35-42]()

## Metric Definitions Table

The following table details the fields found in the `AggregateMetrics` object produced by the harness.

| Metric | Type | Calculation Logic | Source |
| :--- | :--- | :--- | :--- |
| `accuracy` | `number` | `correctAnswers / (totalQuestions - skippedQuestions)` | [src/harness/metric.ts:28-30]() |
| `totalQuestions` | `number` | Total count of samples processed. | [src/harness/metric.ts:24-24]() |
| `correctAnswers` | `number` | Count where `value` is `true` or `1`. | [src/harness/metric.ts:25-25]() |
| `skippedQuestions`| `number` | Count where `value` is `null`. | [src/harness/metric.ts:26-26]() |

**Sources:** [src/harness/metric.ts:9-32]()

---

# Page: Progress Reporting and Checkpointing

# Progress Reporting and Checkpointing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)
- [src/benchmarks/harbor/agent-progress.ts](src/benchmarks/harbor/agent-progress.ts)

</details>



The benchmark harness utilizes a decoupled event-driven system for tracking execution progress and maintaining state persistence through the `ProgressReporter` and `CheckpointStore` Effect Tags. This architecture allows the core run loop to remain agnostic of the specific reporting mechanism—whether it be a CLI progress bar, a structured logger, or a no-op implementation for testing.

## Progress Reporting

Progress reporting is managed via the `ProgressReporter` service. It emits granular events during the lifecycle of a benchmark run, specifically targeting the transition between samples and steps within agentic solvers.

### Progress Events

The harness defines three primary event types used to communicate state changes:

| Event Type | Interface | Description |
|:---|:---|:---|
| **Sample Start** | `SampleStartEvent` | Emitted when the run loop begins processing a specific `Sample`. Includes the sample ID and the total count. |
| **Sample End** | `SampleEndEvent` | Emitted when a `Sample` has been solved and scored. Includes the final `SampleScore`. |
| **Agent Step** | `AgentStepEvent` | Emitted by agentic solvers (e.g., Harbor, SWE-bench) to signal internal state transitions like tool calls or turns. |

### The ProgressReporter Service

The `ProgressReporter` is defined as an Effect Tag in `src/harness/progress.ts`. It provides a single method, `report`, which accepts a `ProgressEvent` [src/harness/progress.ts:46-48]().

```mermaid
classDiagram
    class ProgressReporter {
        <<interface>>
        +report(event: ProgressEvent) Effect
    }
    class ProgressEvent {
        <<union>>
        SampleStartEvent
        SampleEndEvent
        AgentStepEvent
    }
    ProgressReporter ..> ProgressEvent : consumes
```

### CLI Implementation and Wiring

In the CLI entry point, the harness wires the `ProgressReporter` to the `cli-progress` library. The `makeCliProgressLayer` function initializes a multi-bar container [src/cli/progress.ts:10-40]():

1.  **Main Progress Bar**: Tracks overall completion of samples across all epochs.
2.  **Event Handling**: The `report` function updates the bar's current value on `SampleEndEvent` [src/cli/progress.ts:32-34]() and updates the "last score" status text.

For non-interactive environments or unit tests, the `noopProgressLayer` provides a implementation that discards all events [src/harness/progress.ts:50-54]().

**Sources:**
- `src/harness/progress.ts:7-54`
- `src/cli/progress.ts:10-40`
- `src/benchmarks/harbor/agent-progress.ts:3-11`

---

## Checkpointing

Checkpointing ensures that long-running benchmarks can be resumed if interrupted. The `CheckpointStore` service handles the persistence and retrieval of `CheckpointData`.

### Checkpoint Schema

The `CheckpointData` schema is a Zod-validated object that tracks the progress of a specific `runId` [src/harness/progress.ts:58-64]().

| Field | Type | Description |
|:---|:---|:---|
| `runId` | `string` | Unique identifier for the benchmark execution. |
| `completedSamples` | `number` | The number of samples successfully processed and stored. |
| `totalSamples` | `number` | The total count of samples intended for the run. |

### Implementation Details

The `CheckpointStore` provides two primary operations:
- `getCheckpoint(runId)`: Retrieves existing progress for a run [src/harness/progress.ts:68-68]().
- `recordCheckpoint(data)`: Persists the current progress [src/harness/progress.ts:69-69]().

The standard local implementation, `makeLocalCheckpointStore`, persists this data to the file system (typically within the `bench-results/` directory) as JSON files [src/harness/progress.ts:72-100]().

### Data Flow: Run Loop to Storage

The following diagram illustrates how the `runBenchmark` loop interacts with both `ProgressReporter` and `CheckpointStore`.

```mermaid
sequenceDiagram
    participant RL as runBenchmark (src/harness/run.ts)
    participant PR as ProgressReporter (src/cli/progress.ts)
    participant CS as CheckpointStore (src/harness/progress.ts)

    RL->>PR: report({ type: "sample-start", ... })
    Note over RL: Execute Solver & Scorer
    RL->>PR: report({ type: "sample-end", ... })
    RL->>CS: recordCheckpoint({ runId, completedSamples, ... })
    Note over CS: Write to .checkpoint.json
```

**Sources:**
- `src/harness/progress.ts:56-100`
- `src/harness/run.ts:50-150` (implied orchestration)

---

## Code Entity Mapping

The following diagram maps the logical concepts of progress and checkpointing to their specific implementations in the codebase.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Progress["Progress Tracking"]
        Persistence["Checkpointing"]
    end

    subgraph "Code Entity Space"
        PR_Tag["ProgressReporter (Tag)"]
        CLI_PR["makeCliProgressLayer (src/cli/progress.ts)"]
        NOOP_PR["noopProgressLayer (src/harness/progress.ts)"]
        
        CS_Tag["CheckpointStore (Tag)"]
        LCS["makeLocalCheckpointStore (src/harness/progress.ts)"]
        CP_Schema["CheckpointData (Zod Schema)"]
    end

    Progress --> PR_Tag
    PR_Tag --> CLI_PR
    PR_Tag --> NOOP_PR

    Persistence --> CS_Tag
    CS_Tag --> LCS
    CS_Tag --> CP_Schema
```

**Sources:**
- `src/harness/progress.ts:44-100`
- `src/cli/progress.ts:10-40`
- `package.json:23-24`

## Agentic Progress (Harbor)

For agentic benchmarks like Harbor, progress is more granular than a simple sample completion. The `makeHarborStreamTracker` function creates a mapping from internal agent events (like `response.output_item.added`) to the `AgentStepEvent` used by the `ProgressReporter` [src/benchmarks/harbor/agent-progress.ts:3-11](). This allows the CLI to display "turns" or "steps" within a single sample's execution.

**Sources:**
- `src/benchmarks/harbor/agent-progress.ts:1-11`

---

# Page: Benchmark Configuration System

# Benchmark Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/benchmarks/benchmark-config.ts](src/benchmarks/benchmark-config.ts)
- [src/benchmarks/benchmark-meta.ts](src/benchmarks/benchmark-meta.ts)
- [src/benchmarks/registry.ts](src/benchmarks/registry.ts)

</details>



The Benchmark Configuration System provides a structured, type-safe framework for defining, registering, and executing diverse evaluation suites. It ensures that every benchmark—from simple multiple-choice questions to complex agentic software engineering tasks—adheres to a consistent interface while allowing for benchmark-specific parameters.

The system is built on three pillars:
1.  **Static Metadata**: Immutable properties like IDs and default hyperparameters.
2.  **Runtime Configuration**: Zod-validated schemas for CLI inputs and inference overrides.
3.  **The Registry**: A central hub mapping IDs to their respective `Benchmark` implementations.

### Configuration Overview

The relationship between configuration entities and their implementation is shown below:

**Configuration Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Benchmark Identity"]
        B["Validation Rules"]
        C["Execution Logic"]
    end

    subgraph "Code Entity Space"
        A --> D["BenchmarkMeta"]
        B --> E["BenchmarkRunConfig"]
        C --> F["Benchmark Interface"]
    end

    D["BenchmarkMeta (src/benchmarks/benchmark-meta.ts)"]
    E["BenchmarkRunConfig (src/benchmarks/benchmark-config.ts)"]
    F["Benchmark (src/benchmarks/types.ts)"]

    E -- "validates" --> F
    D -- "provides defaults for" --> E
```
**Sources:** [src/benchmarks/benchmark-meta.ts:1-6](), [src/benchmarks/benchmark-config.ts:52-57](), [src/benchmarks/types.ts:1-20]()

---

### 3.1 BenchmarkMeta Registry
The `BenchmarkMeta` interface defines the static identity of a benchmark. This includes its unique `id`, `defaultEpochs`, and optional defaults for `temperature` or a `userModel` (used in multi-agent simulations). 

All supported benchmarks are registered as constants (e.g., `GPQA_META`, `SWE_ATLAS_QA_META`) and aggregated into the `BENCHMARK_META` record. This registry allows the harness to resolve metadata without loading the full benchmark logic.

For details on available benchmarks and their metadata, see **[BenchmarkMeta Registry](#3.1)**.

**Sources:** [src/benchmarks/benchmark-meta.ts:1-95](), [src/benchmarks/benchmark-meta.ts:117-123]()

---

### 3.2 BenchmarkRunConfig Schema
Runtime configuration is managed via **Zod discriminated unions**. This ensures that the parameters provided via the CLI match the requirements of the specific benchmark being executed. 

The system uses a hierarchical schema approach:
*   **`InferenceOverrideSchema`**: Common LLM parameters like `maxTokens`, `reasoningEffort`, and `costTier`.
*   **`ModelBenchmarkBaseSchema`**: The standard base for most benchmarks, requiring a `model` string.
*   **Per-Benchmark Schemas**: Specialized configs such as `SearchLaneConfigSchema` for web-search tasks or `AgenticOptionsSchema` for environment-based agents.

For details on the validation logic and type guards, see **[BenchmarkRunConfig Schema](#3.2)**.

**Sources:** [src/benchmarks/benchmark-config.ts:33-43](), [src/benchmarks/benchmark-config.ts:52-57](), [src/benchmarks/benchmark-config.ts:167-171]()

---

### 3.3 Benchmark Interface and defineChatBenchmark
The `Benchmark` interface is the technical contract that the execution engine (the Run Loop) uses to run evaluations. It requires implementations to provide "Layers" (Effect-TS dependency injection modules) for Datasets and Solvers.

To simplify the creation of standard LLM benchmarks, the harness provides a `defineChatBenchmark` factory. This utility wires together a `Dataset`, a `Model`, a `Solver`, and a `Scorer` into a complete `Benchmark` object, significantly reducing boilerplate for chat-based evaluations.

For details on the interface structure and the factory pattern, see **[Benchmark Interface and defineChatBenchmark](#3.3)**.

**Sources:** [src/benchmarks/types.ts:1-20](), [src/benchmarks/define-chat-benchmark.ts:1-30]()

---

### System Registration Flow

The following diagram illustrates how a benchmark ID is resolved into an executable instance through the registry and configuration layers.

**Registry Resolution Flow**
```mermaid
sequenceDiagram
    participant CLI as "CLI / Runner"
    participant REG as "Registry (src/benchmarks/registry.ts)"
    participant META as "Meta Registry (src/benchmarks/benchmark-meta.ts)"
    participant CFG as "Config Schema (src/benchmarks/benchmark-config.ts)"

    CLI->>META: getBenchmarkMeta(id)
    META-->>CLI: BenchmarkMeta (Defaults)
    CLI->>CFG: BenchmarkRunConfig.parse(input)
    CFG-->>CLI: Validated Config
    CLI->>REG: getBenchmark(id)
    REG-->>CLI: Benchmark Instance (Implementation)
    CLI->>CLI: runBenchmark(instance, config)
```
**Sources:** [src/benchmarks/registry.ts:22-48](), [src/benchmarks/benchmark-meta.ts:117-119](), [src/benchmarks/benchmark-config.ts:230-245]()

---

# Page: BenchmarkMeta Registry

# BenchmarkMeta Registry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/benchmarks/benchmark-meta.ts](src/benchmarks/benchmark-meta.ts)
- [src/benchmarks/registry.ts](src/benchmarks/registry.ts)

</details>



The `BenchmarkMeta` registry provides a centralized, static definition of metadata for every benchmark supported by the harness. This registry acts as the source of truth for benchmark identities, default execution parameters (such as epochs and temperature), and specific model overrides used during evaluation.

## The BenchmarkMeta Interface

The `BenchmarkMeta` interface defines the shape of the metadata objects stored in the registry. It ensures that every benchmark has a unique identifier and consistent default settings.

| Property | Type | Description |
| :--- | :--- | :--- |
| `id` | `string` | The unique identifier for the benchmark (e.g., `gpqa_diamond`). |
| `defaultEpochs` | `number` | The number of times to run each sample if not overridden by the CLI. |
| `temperature` | `number` (optional) | The default sampling temperature for the model. |
| `userModel` | `string` (optional) | A specific model string to use for benchmarks requiring a fixed evaluator or simulator. |

Sources: `[src/benchmarks/benchmark-meta.ts:1-6]()`

## Static Metadata Constants

Individual benchmarks are defined as `const` objects that satisfy the `BenchmarkMeta` interface. These constants are used to populate the internal lookup maps.

### Knowledge & Reasoning Benchmarks
*   **`GPQA_META`**: `id: "gpqa_diamond"`, 10 epochs, 0.5 temperature. `[src/benchmarks/benchmark-meta.ts:8-12]()`
*   **`MMLU_PRO_META`**: `id: "mmlu_pro"`, 1 epoch. `[src/benchmarks/benchmark-meta.ts:14-17]()`
*   **`MMMU_PRO_VISION_META`**: `id: "mmmu_pro_vision"`, 1 epoch. `[src/benchmarks/benchmark-meta.ts:19-22]()`

### Agentic & Engineering Benchmarks
*   **`TAU_BENCH_AIRLINE_META`**: `id: "tau_bench_verified_airline"`, 1 epoch, 0 temperature. Uses `google/gemini-2.5-flash` as the `userModel`. `[src/benchmarks/benchmark-meta.ts:24-29]()`
*   **`TAU3_BENCH_BANKING_META`**: `id: "tau3_bench_banking"`, 5 epochs. Uses `openai/gpt-5.4-mini` as the `userModel`. `[src/benchmarks/benchmark-meta.ts:31-35]()`
*   **`SWE_ATLAS_*`**: Three variants (`QA`, `TW`, `RF`) all defaulting to 3 epochs. `[src/benchmarks/benchmark-meta.ts:52-65]()`
*   **`DEEP_SWE_META`**: `id: "deep_swe"`, 1 epoch. `[src/benchmarks/benchmark-meta.ts:67-70]()`
*   **`TERMINAL_BENCH_META`**: `id: "terminal_bench"`, 1 epoch. `[src/benchmarks/benchmark-meta.ts:37-40]()`

### Search & Discovery Benchmarks
*   **`BROWSECOMP_META`**, **`HLE_META`**, **`DSQA_META`**, **`WIDESEARCH_META`**: All default to 1 epoch and use the `search_` prefix for their IDs. `[src/benchmarks/benchmark-meta.ts:77-95]()`

### Other Benchmarks
*   **`DRACO_META`**: `id: "draco"`, 1 epoch. `[src/benchmarks/benchmark-meta.ts:42-45]()`
*   **`IFSTRUCT_META`**: `id: "ifstruct"`, 1 epoch. `[src/benchmarks/benchmark-meta.ts:47-50]()`
*   **`WANDR_META`**: `id: "wandr"`, 1 epoch. `[src/benchmarks/benchmark-meta.ts:72-75]()`

Sources: `[src/benchmarks/benchmark-meta.ts:8-95]()`

## Registry Implementation and Lookups

The registry uses a private `BENCHMARK_META` record to map benchmark IDs to their respective `BenchmarkMeta` objects. This map is accessed through public utility functions.

### Entity Relationship Diagram
The following diagram shows how metadata constants are aggregated into the central registry and accessed by the system.

"Registry Data Flow"
```mermaid
graph TD
    subgraph "Metadata Constants"
        GPQA["GPQA_META"]
        MMLU["MMLU_PRO_META"]
        SWE["SWE_ATLAS_QA_META"]
        SEARCH["BROWSECOMP_META"]
    end

    subgraph "Internal Registry"
        MAP["BENCHMARK_META (Record<string, BenchmarkMeta>)"]
    end

    GPQA --> MAP
    MMLU --> MAP
    SWE --> MAP
    SEARCH --> MAP

    subgraph "Lookup Functions"
        GET["getBenchmarkMeta(id)"]
        IDS["benchmarkMetaIds()"]
    end

    MAP -.-> GET
    MAP -.-> IDS
```
Sources: `[src/benchmarks/benchmark-meta.ts:97-123]()`

### Key Functions

*   **`getBenchmarkMeta(id: string)`**: Returns the `BenchmarkMeta` object for a given ID, or `undefined` if not found. `[src/benchmarks/benchmark-meta.ts:117-119]()`
*   **`benchmarkMetaIds()`**: Returns a sorted array of all registered benchmark IDs. `[src/benchmarks/benchmark-meta.ts:121-123]()`

## Metadata vs. Implementation Registry

While `benchmark-meta.ts` handles the static configuration, `src/benchmarks/registry.ts` handles the actual `Benchmark` implementation objects (which include the Effect layers for Datasets, Solvers, and Scorers).

"Metadata vs Implementation Mapping"
```mermaid
graph LR
    subgraph "Meta Registry (benchmark-meta.ts)"
        META_ID["BenchmarkMeta.id"]
        DEFAULTS["Default Epochs / Temp"]
    end

    subgraph "Implementation Registry (registry.ts)"
        BENCH_OBJ["Benchmark Object"]
        LAYERS["makeLayer / makeDatasetLayer"]
    end

    META_ID -- "Shared ID Key" --- BENCH_OBJ
    
    style META_ID stroke-dasharray: 5 5
```

The `BENCHMARKS` record in `src/benchmarks/registry.ts` imports the actual benchmark implementations (e.g., `GPQA_BENCHMARK`, `DEEP_SWE_BENCHMARK`) and maps them using the `id` defined in their respective metadata.

Sources: `[src/benchmarks/registry.ts:1-40]()`, `[src/benchmarks/benchmark-meta.ts:97-115]()`

---

# Page: BenchmarkRunConfig Schema

# BenchmarkRunConfig Schema

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/benchmarks/benchmark-config.ts](src/benchmarks/benchmark-config.ts)

</details>



The `BenchmarkRunConfig` system provides a type-safe, validated structure for defining how a benchmark should be executed. Built using the **Zod** library, it ensures that all parameters—from model selection to benchmark-specific agentic settings—are correctly typed and present before execution begins.

The schema is implemented as a **discriminated union**, using the `benchmarkId` field as the discriminator to resolve specific configuration requirements for different benchmark suites.

## Schema Architecture

The configuration system is built hierarchically, starting from basic inference parameters and extending into specialized configurations for agents, search-augmented benchmarks, and software engineering tasks.

### Core Base Schemas

Most benchmarks inherit from two primary base schemas that define common LLM interaction parameters.

| Schema | Purpose | Key Fields |
|:---|:---|:---|
| `InferenceOverrideSchema` | Defines overrides for the model provider. | `temperature`, `maxTokens`, `reasoningEffort`, `costTier`, `sort`, `pinModel` |
| `ModelBenchmarkBaseSchema` | The foundation for model-based benchmarks. | `model`, `endpointId`, `maxRetries`, and all `InferenceOverrideSchema` fields |
| `FixedTemperatureBenchmarkBaseSchema` | Used for benchmarks where temperature is fixed by protocol (e.g., GPQA). | Same as `ModelBenchmarkBaseSchema` but omits `temperature`. |

**Sources:**
- `InferenceOverrideSchema` definition: [src/benchmarks/benchmark-config.ts:33-43]()
- `ModelBenchmarkBaseSchema` definition: [src/benchmarks/benchmark-config.ts:52-57]()
- `FixedTemperatureBenchmarkBaseSchema` definition: [src/benchmarks/benchmark-config.ts:59-62]()

### Discriminated Union Logic

The `BenchmarkRunConfigSchema` combines all individual benchmark configurations. This allows the harness to use a single entry point for validation while providing specific types for each benchmark.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Configuration Input (JSON/CLI)"]
    end

    subgraph "Code Entity Space (src/benchmarks/benchmark-config.ts)"
        B["BenchmarkRunConfigSchema (z.union)"]
        C["GpqaBenchmarkConfigSchema"]
        D["MmluProBenchmarkConfigSchema"]
        E["SearchBenchmarkConfigSchema"]
        F["SweAtlasQaConfigSchema"]
        G["...others"]
    end

    A --> B
    B --> C
    B --> D
    B --> E
    B --> F
    B --> G

    style B stroke-width:2px
```
**Sources:**
- `BenchmarkRunConfigSchema` definition: [src/benchmarks/benchmark-config.ts:251-267]()

## Specialized Config Components

### Agentic and SWE Options
Benchmarks involving code execution or multi-step agents (like `Deep-SWE` or `SWE-Atlas`) utilize `AgenticOptionsSchema` to manage sandbox environments and timeouts.

*   **`AgenticOptionsSchema`**: Includes `taskSubset`, `maxAgentTimeoutSec`, and `modalEnv` (defaulting to "main") [src/benchmarks/benchmark-config.ts:167-171]().
*   **`SweAtlasOptionsSchema`**: Extends agentic options with `judgeModel` and `stepLimit` [src/benchmarks/benchmark-config.ts:173-177]().

### Search and Retrieval
Search-augmented benchmarks (BrowseComp, HLE, etc.) use a specialized lane configuration.

*   **`SearchLaneConfigSchema`**: Defines the behavior of search agents, including `maxSteps`, `maxSearchQueries`, and `maxBrowseUrls` [src/benchmarks/search/core/config.ts:6-14]().
*   **`SearchBenchmarkConfigSchema`**: A base for search benchmarks that incorporates `SearchLaneConfigSchema` [src/benchmarks/benchmark-config.ts:233-238]().

## Type Guards and Extractors

To facilitate safe access to configuration properties throughout the execution pipeline, the harness provides several utility functions.

### Type Guards
These functions use TypeScript type predicates to narrow down the `BenchmarkRunConfig` union type.

*   **`isModelBenchmarkConfig(config)`**: Returns true if the config contains a `model` property. Used to determine if a benchmark requires an LLM provider [src/benchmarks/benchmark-config.ts:285-287]().
*   **`isSearchBenchmarkConfig(config)`**: Returns true if the `benchmarkId` matches one of the known search benchmarks (e.g., `hle`, `dsqa`) [src/benchmarks/benchmark-config.ts:289-299]().

### Data Extractors
These functions handle the extraction of optional or nested fields, providing defaults where necessary.

*   **`modelFromConfig(config)`**: Safely extracts the `model` string if present [src/benchmarks/benchmark-config.ts:301-303]().
*   **`endpointIdFromConfig(config)`**: Extracts the `endpointId` used for routing requests to specific provider endpoints [src/benchmarks/benchmark-config.ts:305-307]().

## Data Flow: Config to Execution

The following diagram illustrates how the `BenchmarkRunConfig` is utilized by the harness to initialize the environment.

```mermaid
graph LR
    subgraph "Input Processing"
        CLI["CLI Arguments"] --> Zod["BenchmarkRunConfigSchema.parse()"]
    end

    subgraph "Logic Branching"
        Zod --> Guard{"isModelBenchmarkConfig?"}
        Guard -- "Yes" --> ModelLayer["makeOpenRouterModelLayer"]
        Guard -- "No" --> Draco["Draco Specific Logic"]
    end

    subgraph "Layer Injection"
        ModelLayer --> Run["runBenchmark()"]
        Config["Config Object"] --> Run
    end

    style Zod stroke-width:2px
```

**Sources:**
- Guard usage in runner: [src/benchmarks/benchmark-config.ts:285-299]()
- Extraction logic: [src/benchmarks/benchmark-config.ts:301-307]()

## Summary of Config Schemas

| Benchmark ID | Schema Name | Unique Options |
|:---|:---|:---|
| `gpqa_diamond` | `GpqaBenchmarkConfigSchema` | Fixed Temperature [src/benchmarks/benchmark-config.ts:66-70]() |
| `mmmu_pro_vision` | `MmmuProVisionBenchmarkConfigSchema` | `imageDetail`, `mediaResolution` [src/benchmarks/benchmark-config.ts:119-123]() |
| `terminal_bench` | `TerminalBenchConfigSchema` | `thinking`, `piPackage`, `modalEnv` [src/benchmarks/benchmark-config.ts:138-142]() |
| `draco` | `DracoBenchmarkConfigSchema` | `panelConfig`, `artifactDir` [src/benchmarks/benchmark-config.ts:146-151]() |
| `deep_swe` | `DeepSweConfigSchema` | `stepLimit`, `modalEnv` [src/benchmarks/benchmark-config.ts:208-212]() |
| `tau3_bench_banking` | `Tau3BenchBankingConfigSchema` | `retrievalConfig`, `userModel` [src/benchmarks/benchmark-config.ts:104-108]() |

**Sources:**
- Full schema list: [src/benchmarks/benchmark-config.ts:251-267]()

---

# Page: Benchmark Interface and defineChatBenchmark

# Benchmark Interface and defineChatBenchmark

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/benchmarks/define-chat-benchmark.ts](src/benchmarks/define-chat-benchmark.ts)
- [src/benchmarks/registry.ts](src/benchmarks/registry.ts)

</details>



The benchmark system in the OpenRouter Benchmark Harness is built around a standardized `Benchmark` interface that encapsulates the logic for data retrieval, model interaction, and scoring. While complex benchmarks (like agentic SWE tasks) implement this interface directly, standard chat-based evaluations utilize the `defineChatBenchmark` factory to simplify the wiring of the Dataset, Model, Solver, and Scorer layers.

## The Benchmark Interface

The `Benchmark` interface defined in `src/benchmarks/types.ts` serves as the primary contract between a specific benchmark implementation and the execution harness. It defines how the required Effect layers are constructed and provides metadata for the run.

### Key Properties and Methods

| Property | Type | Description |
| :--- | :--- | :--- |
| `id` | `string` | Unique identifier for the benchmark (e.g., "gpqa", "mmlu-pro"). |
| `temperature` | `number` | The default sampling temperature for the LLM. |
| `defaultEpochs` | `number` | Default number of times to run the dataset. |
| `makeDatasetLayer` | `Function` | Constructs the `Layer` responsible for streaming samples. |
| `makeLayer` | `Function` | The core factory that returns a merged `Layer` containing `Dataset`, `Solver`, and `Scorer`. |
| `cliPlugin` | `CliPlugin` (Optional) | Allows benchmarks to inject custom CLI flags or logic. |
| `runLevelScores` | `Function` (Optional) | Custom logic to compute aggregate scores at the end of a run. |
| `primaryScore` | `string` (Optional) | The name of the metric used as the main leaderboard score. |

### Data Flow in makeLayer

The `makeLayer` function is the entry point for the harness to initialize the environment. It takes a `BenchmarkRunInput`—which includes the API key, model configuration, and retry settings—and returns a combined `Layer` providing the three core services: `Dataset`, `Solver`, and `Scorer`.

**Sources:** `[src/benchmarks/types.ts:1-50]()` (Interface definition), `[src/benchmarks/define-chat-benchmark.ts:47-80]()` (Implementation in factory).

---

## defineChatBenchmark Factory

The `defineChatBenchmark` function is a higher-order factory used to create `Benchmark` objects for standard chat-style evaluations. It automates the boilerplate of injecting the `Model` into the `Solver` and merging the various `Effect` layers.

### Implementation Logic

The factory follows a specific dependency injection pattern:
1.  **Dataset Layer**: Uses `makeDatasetLayerForConfig` if provided, otherwise falls back to `makeDatasetLayer` `[src/benchmarks/define-chat-benchmark.ts:56-62]()`.
2.  **Model Layer**: Defaults to `makeOpenRouterModelLayer` using the model string and API key from the input config `[src/benchmarks/define-chat-benchmark.ts:63-71]()`.
3.  **Solver Layer**: Constructed by yielding the `Model` service and passing it to the benchmark's `makeSolver` implementation. This layer is then provided with the `modelLayer` `[src/benchmarks/define-chat-benchmark.ts:72-77]()`.
4.  **Scorer Layer**: A simple success layer wrapping the provided `ScorerService` `[src/benchmarks/define-chat-benchmark.ts:78]()`.

### Code Entity Relationship: defineChatBenchmark

The following diagram illustrates how the `ChatBenchmarkDefinition` properties map to the generated `Benchmark` and the internal Effect service requirements.

**Natural Language to Code Entity Mapping: defineChatBenchmark**
```mermaid
graph TD
    subgraph "Definition (ChatBenchmarkDefinition)"
        D_ID["id"]
        D_DS["makeDatasetLayer"]
        D_SOLV["makeSolver(model, config)"]
        D_SCOR["scorer"]
    end

    subgraph "Generated Benchmark (Benchmark)"
        B_ML["makeLayer(input)"]
        B_ID["id"]
    end

    subgraph "Effect Runtime Space"
        S_DS["Dataset Service"]
        S_MOD["Model Service"]
        S_SOLV["Solver Service"]
        S_SCOR["Scorer Service"]
    end

    D_ID --> B_ID
    D_DS --> S_DS
    D_SOLV --> S_SOLV
    D_SCOR --> S_SCOR
    
    B_ML -- "Wires" --> S_MOD
    S_MOD -- "Injected into" --> S_SOLV
    B_ML -- "Merges" --> S_DS
    B_ML -- "Merges" --> S_SOLV
    B_ML -- "Merges" --> S_SCOR
```
**Sources:** `[src/benchmarks/define-chat-benchmark.ts:24-40]()` (Definition interface), `[src/benchmarks/define-chat-benchmark.ts:42-88]()` (Factory function).

---

## Benchmark Registration

All benchmarks must be registered in the central registry to be accessible via the CLI. The registry maps benchmark IDs to their respective `Benchmark` implementations.

### Registry Structure

The registry in `src/benchmarks/registry.ts` maintains a `Record<string, Benchmark>` named `BENCHMARKS`. It provides helper functions:
*   `getBenchmark(id: string)`: Retrieves a benchmark by its ID `[src/benchmarks/registry.ts:42-44]()`.
*   `benchmarkIds()`: Returns a list of all registered IDs for CLI validation `[src/benchmarks/registry.ts:46-48]()`.

**Code Entity Space: Registry Integration**
```mermaid
graph LR
    subgraph "Benchmark Implementations"
        GPQA["GPQA_BENCHMARK"]
        MMLU["MMLU_PRO_BENCHMARK"]
        SWE["DEEP_SWE_BENCHMARK"]
    end

    subgraph "Registry (src/benchmarks/registry.ts)"
        REC["BENCHMARKS: Record<string, Benchmark>"]
        GET["getBenchmark(id)"]
    end

    GPQA --> REC
    MMLU --> REC
    SWE --> REC
    REC --> GET
```
**Sources:** `[src/benchmarks/registry.ts:1-40]()` (Imports and Record definition).

---

## Summary of Data Flow

When a benchmark run is initiated, the harness follows this sequence:

1.  **Resolution**: The CLI calls `getBenchmark(id)` to retrieve the `Benchmark` implementation `[src/benchmarks/registry.ts:42]()`.
2.  **Configuration**: The `BenchmarkRunConfig` is validated against the benchmark's expectations using `isConfig` (if using `defineChatBenchmark`) `[src/benchmarks/define-chat-benchmark.ts:51-55]()`.
3.  **Layer Creation**: The harness calls `makeLayer(input)`. This instantiates the `Dataset`, `Solver`, and `Scorer` services, ensuring the `Solver` has access to the `Model` `[src/benchmarks/define-chat-benchmark.ts:72-77]()`.
4.  **Execution**: The `runBenchmark` engine (described in section 2.2) consumes these layers to process samples.

**Sources:** `[src/benchmarks/define-chat-benchmark.ts:47-80]()`, `[src/benchmarks/registry.ts:22-40]()`.

---

# Page: Benchmark Implementations

# Benchmark Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/benchmarks/benchmark-meta.ts](src/benchmarks/benchmark-meta.ts)
- [src/benchmarks/registry.ts](src/benchmarks/registry.ts)

</details>



The OpenRouter Benchmark Harness implements a diverse suite of benchmarks ranging from simple multiple-choice reasoning to complex agentic software engineering tasks. Every benchmark in the harness is unified under the `Dataset` / `Solver` / `Scorer` pattern, allowing the core `runBenchmark` loop to execute them consistently regardless of their internal complexity [src/benchmarks/types.ts:1-21]().

## Benchmark Architecture Overview

Benchmarks are registered in a central registry [src/benchmarks/registry.ts:22-40]() and defined using the `Benchmark` interface. This interface requires the implementation of Effect layers that provide the necessary logic for data fetching, task execution, and result evaluation.

### The Code-to-System Mapping
The following diagram illustrates how the abstract "Benchmark" concept maps to specific code entities and directories within the repository.

**Benchmark Implementation Mapping**
```mermaid
graph TD
    subgraph "Logic Layers (src/benchmarks/)"
        Registry["registry.ts"] -- "references" --> BMeta["benchmark-meta.ts"]
        Registry -- "exports" --> BInterface["Benchmark Interface"]
    end

    subgraph "Categories"
        Reasoning["Knowledge & Reasoning"]
        Agentic["Agentic SWE"]
        ToolUse["Tool-Use"]
        Search["Web Search"]
        Instruction["Instruction Following"]
    end

    BInterface -- "implements" --> Reasoning
    BInterface -- "implements" --> Agentic
    BInterface -- "implements" --> ToolUse
    BInterface -- "implements" --> Search
    BInterface -- "implements" --> Instruction

    Reasoning -- "files" --> GPQA["gpqa/"]
    Reasoning -- "files" --> MMLU["mmlu-pro/"]
    Agentic -- "files" --> SWE["swe-atlas/ & deep-swe/"]
    ToolUse -- "files" --> TAU["tau-bench-airline/"]
    Search -- "files" --> SCore["search/core/"]
    Instruction -- "files" --> IF["ifstruct/"]
```
Sources: [src/benchmarks/registry.ts:1-40](), [src/benchmarks/benchmark-meta.ts:8-95](), [src/benchmarks/types.ts:13-21]()

---

## Benchmark Categories

### Knowledge & Reasoning
These benchmarks focus on graduate-level science, massive multitask understanding, and multimodal vision. They primarily utilize Multiple Choice Question (MCQ) formats.
*   **GPQA Diamond**: High-difficulty science questions [src/benchmarks/benchmark-meta.ts:8-12]().
*   **MMLU-Pro**: An enhanced version of the Massively Multitask Language Understanding benchmark [src/benchmarks/benchmark-meta.ts:14-17]().
*   **MMMU-Pro Vision**: Multimodal reasoning requiring image processing [src/benchmarks/benchmark-meta.ts:19-22]().

For implementation details on HuggingFace dataset loading and MCQ scorers, see [Knowledge & Reasoning Benchmarks (#4.1)](#).

### Agentic SWE Benchmarks
These benchmarks evaluate a model's ability to act as a software engineer. They require complex environments, often utilizing **Modal sandboxes** for secure code execution.
*   **Deep-SWE**: A full agentic loop for resolving GitHub-style issues [src/benchmarks/benchmark-meta.ts:67-70]().
*   **SWE-Atlas**: Variants including Question Answering (QA), Thought-Working (TW), and Repository-Fixing (RF) [src/benchmarks/benchmark-meta.ts:52-65]().

For details on the `makeDeepSweLayer` dependency graph and Harbor agent loop, see [Agentic SWE Benchmarks (#4.2)](#).

### Tool-Use Benchmarks
Simulating real-world customer service interactions, these benchmarks test a model's ability to use provided tools (APIs) to solve user requests.
*   **Tau-Bench Airline**: Customer service for airline bookings [src/benchmarks/benchmark-meta.ts:24-29]().
*   **Tau3-Bench Banking**: Banking service simulation with retrieval configurations [src/benchmarks/benchmark-meta.ts:31-35]().

For details on user simulators and environment policies, see [Tool-Use Benchmarks (#4.3)](#).

### Search Benchmarks
These benchmarks integrate live or simulated web search capabilities into the solver loop, testing the model's ability to browse and synthesize information.
*   **BrowseComp, HLE, DSQA, WideSearch**: All share a common search core in `src/benchmarks/search/` [src/benchmarks/benchmark-meta.ts:77-95]().

For details on `SearchLaneConfig` and the grading subsystem, see [Search Benchmarks (#4.4)](#).

### Instruction Following & Specialized Benchmarks
A collection of benchmarks targeting specific capabilities like structured output adherence or CLI execution.
*   **IFStruct**: Validates JSON/YAML extraction and schema adherence [src/benchmarks/benchmark-meta.ts:47-50]().
*   **Terminal-Bench**: Executes CLI tasks via Modal [src/benchmarks/benchmark-meta.ts:37-40]().
*   **Draco**: A multi-stage LLM-as-a-judge benchmark with artifact verification [src/benchmarks/benchmark-meta.ts:42-45]().

For details on artifact stores and verification criteria, see [Instruction Following & Other Benchmarks (#4.5)](#).

---

## Execution Flow: Code Entity Space
The following diagram demonstrates how a benchmark ID is resolved and executed within the `harness` runtime.

**Benchmark Execution Logic**
```mermaid
sequenceDiagram
    participant CLI as "CLI (src/cli/)"
    participant Reg as "Registry (src/benchmarks/registry.ts)"
    participant Run as "Runner (src/harness/run.ts)"
    participant BDef as "Benchmark Implementation"

    CLI->>Reg: getBenchmark(id)
    Reg-->>CLI: Benchmark Object
    CLI->>Run: runBenchmark(config)
    Run->>BDef: makeDatasetLayer()
    Run->>BDef: makeLayer()
    Note over Run, BDef: Executes Solver/Scorer loop
    BDef-->>Run: SampleScore
    Run-->>CLI: RunResult
```
Sources: [src/benchmarks/registry.ts:42-44](), [src/benchmarks/types.ts:13-21](), [src/harness/run.ts:1-20]()

## Summary Table of Benchmarks

| Benchmark ID | Default Epochs | Category | Primary File |
| :--- | :--- | :--- | :--- |
| `gpqa_diamond` | 10 | Reasoning | `src/benchmarks/gpqa/index.ts` |
| `deep_swe` | 1 | Agentic SWE | `src/benchmarks/deep-swe/benchmark.ts` |
| `tau_bench_verified_airline` | 1 | Tool-Use | `src/benchmarks/tau-bench-airline/benchmark.ts` |
| `search_hle` | 1 | Search | `src/benchmarks/search/hle/benchmark.ts` |
| `ifstruct` | 1 | Instruction | `src/benchmarks/ifstruct/benchmark.ts` |

Sources: [src/benchmarks/benchmark-meta.ts:8-95](), [src/benchmarks/registry.ts:22-40]()

---

# Page: Knowledge & Reasoning Benchmarks (GPQA, MMLU-Pro, MMMU-Pro Vision)

# Knowledge & Reasoning Benchmarks (GPQA, MMLU-Pro, MMMU-Pro Vision)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/benchmarks/gpqa-solver.test.ts](src/benchmarks/gpqa-solver.test.ts)
- [src/benchmarks/gpqa.test.ts](src/benchmarks/gpqa.test.ts)
- [src/benchmarks/gpqa.ts](src/benchmarks/gpqa.ts)
- [src/benchmarks/mmlu-pro-dataset.ts](src/benchmarks/mmlu-pro-dataset.ts)
- [src/benchmarks/mmlu-pro-prompt.ts](src/benchmarks/mmlu-pro-prompt.ts)
- [src/benchmarks/mmlu-pro-solver.test.ts](src/benchmarks/mmlu-pro-solver.test.ts)
- [src/benchmarks/mmlu-pro.ts](src/benchmarks/mmlu-pro.ts)
- [src/benchmarks/mmmu-pro-vision.ts](src/benchmarks/mmmu-pro-vision.ts)
- [src/benchmarks/mmmu-shared.ts](src/benchmarks/mmmu-shared.ts)
- [src/benchmarks/scorers/mcq/dynamic-prompt.ts](src/benchmarks/scorers/mcq/dynamic-prompt.ts)
- [src/benchmarks/scorers/mcq/extract.ts](src/benchmarks/scorers/mcq/extract.ts)
- [src/benchmarks/scorers/mcq/mmlu-pro-extract.test.ts](src/benchmarks/scorers/mcq/mmlu-pro-extract.test.ts)

</details>



This section details the implementation of multiple-choice question (MCQ) benchmarks within the OpenRouter Benchmark Harness. These benchmarks evaluate a model's specialized knowledge and reasoning capabilities across scientific, multitask, and multimodal domains.

## Overview of MCQ Architecture

All knowledge and reasoning benchmarks in the harness follow a standardized data flow: loading records from HuggingFace, transforming them into a `Sample` with a structured prompt, executing a `Solver` (LLM call), and evaluating the result using specialized MCQ scorers.

### Data Flow and Entity Mapping

The following diagram bridges the natural language concepts of a benchmark to the specific code entities implemented in the harness.

**MCQ Implementation Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["HuggingFace Dataset"]
        B["Multiple Choice Question"]
        C["LLM Reasoning/Output"]
        D["Accuracy Score"]
    end

    subgraph "Code Entity Space"
        A1["makeHfDatasetLayer"]
        B1["recordToSample"]
        C1["SolverService"]
        D1["mcqScorer"]
        
        A --> A1
        B --> B1
        C --> C1
        D --> D1
    end

    A1 -- "streams" --> B1
    B1 -- "creates" --> Sample["Sample (src/harness/core.ts)"]
    Sample -- "processed by" --> C1
    C1 -- "returns" --> ModelOutput["ModelOutput (src/harness/core.ts)"]
    ModelOutput -- "graded by" --> D1
```
Sources: [src/harness/core.ts:13-16](), [src/benchmarks/define-chat-benchmark.ts:1-20](), [src/benchmarks/gpqa.ts:121-142]()

---

## GPQA (Graduate-Level Google-Proof Q&A)

GPQA Diamond is a challenging science benchmark. The implementation focuses on deterministic shuffling of options to prevent position bias.

### Dataset and Prompting
- **Dataset**: Loaded from `nmayorga7/gpqa_diamond` via `makeHfDatasetLayer` [src/benchmarks/gpqa.ts:85-90]().
- **Shuffling**: The `gpqaRecordToSample` function uses `seededPermutation` to ensure that for a given sample index, the options (Correct Answer, Incorrect 1-3) are always placed in the same A-D positions [src/benchmarks/gpqa.ts:51-64]().
- **Prompt Template**: Uses the `MULTIPLE_CHOICE_PROMPT_TEMPLATE` which mandates a specific suffix: `Answer: $LETTER` [src/benchmarks/gpqa.ts:24-31]().

### Solver Configuration
The `gpqaSolver` applies a `systemMessage` ("You are a helpful assistant.") and configures the model with a default temperature of `0.5` (defined in `GPQA_META`) unless overridden [src/benchmarks/gpqa.ts:92-108]().

Sources: [src/benchmarks/gpqa.ts:22-40](), [src/benchmarks/gpqa.ts:51-83](), [src/benchmarks/gpqa.ts:121-142](), [src/benchmarks/benchmark-meta.ts:1-20]()

---

## MMLU-Pro

MMLU-Pro is an enhanced version of the Massively Multitask Language Understanding benchmark, featuring more options (up to 10) and requiring Chain-of-Thought (CoT) reasoning.

### Implementation Details
- **Few-Shot Loading**: Unlike GPQA, MMLU-Pro uses a custom layer `makeMmluProFewShotDatasetLayer`. It fetches the `validation` split first to collect 5 CoT examples per category, which are then injected into the `test` split prompts [src/benchmarks/mmlu-pro-dataset.ts:103-155]().
- **Prompt Construction**: The `buildMmluProPrompt` function assembles the preamble, CoT examples, and the target question. It requires the model to output "The answer is (X)" at the end [src/benchmarks/mmlu-pro-prompt.ts:32-57]().
- **Run-Level Scoring**: MMLU-Pro implements `mmluProRunLevelScores` to provide accuracy metrics both globally and per-category (e.g., `mmlu_pro_biology`, `mmlu_pro_computer_science`) [src/benchmarks/mmlu-pro.ts:103-149]().

Sources: [src/benchmarks/mmlu-pro-dataset.ts:22-40](), [src/benchmarks/mmlu-pro-prompt.ts:12-30](), [src/benchmarks/mmlu-pro.ts:37-74](), [src/benchmarks/mmlu-pro.ts:175-178]()

---

## MMMU-Pro Vision

MMMU-Pro Vision is a multimodal benchmark requiring the model to process both text and images to answer complex questions.

### Multimodal Data Handling
- **Image Extraction**: The `mmmuProVisionRecordToSample` function checks for a primary `image` field and up to 7 additional fields (`image_1` to `image_7`). These are converted into `ContentPart` objects of type `image_url` [src/benchmarks/mmmu-pro-vision.ts:39-94]().
- **Image Detail**: The benchmark supports dynamic image detail levels (low/high/auto) via `ImageDetail` configuration, which is passed through to the `makeHfDatasetLayer` [src/benchmarks/mmmu-pro-vision.ts:105-121]().
- **Gemini Support**: Includes specific logic for `mediaResolution` in the `mmmuProVisionSolver` to support Google Gemini-specific inference parameters [src/benchmarks/mmmu-pro-vision.ts:123-140]().

Sources: [src/benchmarks/mmmu-pro-vision.ts:26-34](), [src/benchmarks/mmmu-pro-vision.ts:58-89](), [src/benchmarks/mmmu-shared.ts:1-39]()

---

## Answer Extraction and Scoring

The harness uses a robust extraction system to handle diverse LLM response formats.

### The MCQ Scorer Pipeline
1. **Extraction**: `extractMcqAnswer` (used by GPQA and MMMU-Pro) applies a series of regular expressions (`MCQ_PATTERNS`) to find the answer letter. It handles LaTeX stripping and multilingual characters [src/benchmarks/scorers/mcq/extract.ts:127-162]().
2. **Priority Matching**: The extractor sorts matches by pattern priority and match length to ensure the most specific answer (e.g., "Answer: A") is preferred over coincidental letters in the reasoning text [src/benchmarks/scorers/mcq/extract.ts:158-161]().
3. **MMLU-Pro Specifics**: MMLU-Pro uses `mmluProExtractAnswer`, which prioritizes the "The answer is (X)" pattern specifically required by that benchmark [src/benchmarks/scorers/mcq/mmlu-pro-extract.test.ts:4-17]().

**Scoring Logic Flow**
```mermaid
graph LR
    subgraph "Scorer Logic (src/benchmarks/scorers/mcq/)"
        A["Model Output Text"] --> B["stripMdLatex"]
        B --> C["extractMcqAnswer"]
        C --> D["MCQ_PATTERNS Match"]
        D --> E["MULTILINGUAL_PATTERNS Match"]
        E --> F["Candidate Selection"]
        F --> G["Compare vs Target"]
    end
    
    G --> H["Score (0 or 1)"]
```
Sources: [src/benchmarks/scorers/mcq/extract.ts:43-57](), [src/benchmarks/scorers/mcq/extract.ts:111-119](), [src/benchmarks/scorers/mcq/scorer.ts:1-10]()

### Shared Utilities
- **Option Parsing**: `parseOptions` in `mmmu-shared.ts` handles the varied ways HuggingFace datasets store MCQ options (JSON strings, Python-style lists, or standard arrays) [src/benchmarks/mmmu-shared.ts:10-39]().
- **Dynamic Prompts**: `buildDynamicMcqPrompt` generates a standard MCQ prompt for any number of options by mapping them to A, B, C... labels [src/benchmarks/scorers/mcq/dynamic-prompt.ts:1-10]().

Sources: [src/benchmarks/mmmu-shared.ts:4-8](), [src/benchmarks/scorers/mcq/extract.ts:1-18]()

---

# Page: Agentic SWE Benchmarks (Deep-SWE, SWE-Atlas)

# Agentic SWE Benchmarks (Deep-SWE, SWE-Atlas)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/benchmarks/deep-swe/benchmark.ts](src/benchmarks/deep-swe/benchmark.ts)
- [src/benchmarks/deep-swe/dataset.ts](src/benchmarks/deep-swe/dataset.ts)
- [src/benchmarks/deep-swe/prompts.ts](src/benchmarks/deep-swe/prompts.ts)
- [src/benchmarks/deep-swe/schema.ts](src/benchmarks/deep-swe/schema.ts)
- [src/benchmarks/deep-swe/scorer.ts](src/benchmarks/deep-swe/scorer.ts)
- [src/benchmarks/deep-swe/solver.ts](src/benchmarks/deep-swe/solver.ts)
- [src/benchmarks/deep-swe/tasks-source.ts](src/benchmarks/deep-swe/tasks-source.ts)
- [src/benchmarks/harbor/agent-loop.ts](src/benchmarks/harbor/agent-loop.ts)
- [src/benchmarks/harbor/modal-sandbox.ts](src/benchmarks/harbor/modal-sandbox.ts)
- [src/benchmarks/harbor/reward.ts](src/benchmarks/harbor/reward.ts)
- [src/benchmarks/harbor/sandbox.ts](src/benchmarks/harbor/sandbox.ts)

</details>



Software Engineering (SWE) benchmarks in the harness evaluate an agent's ability to navigate codebases, modify source files, and verify fixes within a sandboxed environment. These benchmarks utilize the **Harbor** agent loop and **Modal** for secure, isolated code execution.

## Overview of Agentic SWE Architecture

The SWE benchmarks share a common infrastructure for executing bash commands and managing stateful agent interactions. The core of this system is the integration between the `ResponsesModel` (for tool-calling) and `SandboxSession` (for execution).

### Dependency Graph: makeDeepSweLayer

The `makeDeepSweLayer` function orchestrates the construction of the Effect layers required for a SWE run. It wires together the model, the Modal sandbox provider, and the task-specific solver.

Title: Deep-SWE Layer Initialization
```mermaid
graph TD
    subgraph "Layer Construction (src/benchmarks/deep-swe/benchmark.ts)"
        Input["BenchmarkRunInput"] --> makeDeepSweLayer["makeDeepSweLayer()"]
        makeDeepSweLayer --> DLayer["Dataset Layer"]
        makeDeepSweLayer --> SLayer["Solver Layer"]
        makeDeepSweLayer --> ScLayer["Scorer Layer"]
        
        SLayer --> ResponsesModel["ResponsesModel (src/providers/responses-model.ts)"]
        SLayer --> SandboxSession["SandboxSession (src/benchmarks/harbor/sandbox.ts)"]
        
        SandboxSession -.-> ModalSandbox["makeModalSandboxLayer (src/benchmarks/harbor/modal-sandbox.ts)"]
    end
    
    subgraph "External Resources"
        ModalSandbox --> ModalAPI["Modal Client API"]
        DLayer --> GitRepo["Deep-SWE Git Repo (src/benchmarks/deep-swe/tasks-source.ts)"]
    end
```
**Sources:** [src/benchmarks/deep-swe/benchmark.ts:29-92](), [src/benchmarks/harbor/modal-sandbox.ts:35-46](), [src/benchmarks/deep-swe/tasks-source.ts:5-20]()

---

## Deep-SWE Implementation

Deep-SWE is a software engineering benchmark that requires agents to solve tasks within Dockerized environments. Tasks are defined via TOML files and include specific instructions, pre-artifacts, and verifiers.

### Dataset Loading
The dataset is managed by `makeDeepSweDatasetLayer` [src/benchmarks/deep-swe/dataset.ts:169-185](). It ensures the task repository is checked out locally using `ensureTasksCheckedOutEffect` [src/benchmarks/deep-swe/dataset.ts:193-195]() before streaming samples.

- **Task Metadata:** Each `Sample` contains `DeepSweSampleMeta` including `dockerImage`, `maxAgentTimeoutSec`, `cpus`, and `memoryMb` [src/benchmarks/deep-swe/dataset.ts:82-94]().
- **Task Schema:** Validated using `DeepSweTaskTomlSchema`, which defines the environment requirements and agent limits [src/benchmarks/deep-swe/schema.ts:3-38]().

### The Harbor Agent Loop
The `runAgentLoop` function in `src/benchmarks/harbor/agent-loop.ts` is the heart of the agentic execution. It manages the turn-based interaction between the LLM and the sandbox.

Title: Harbor Agent Execution Flow
```mermaid
sequenceDiagram
    participant H as Harbor Loop (runAgentLoop)
    participant M as ResponsesModel
    participant S as Modal Sandbox
    participant R as ProgressReporter

    H->>M: generate(conversation, genConfig)
    M-->>H: turn (text + functionCalls)
    H->>R: onAgentStep(event)
    
    loop For each functionCall
        H->>S: exec(command, env, timeout)
        S-->>H: ExecResult (stdout, stderr, exitCode)
    end
    
    H->>H: formatObservation(ExecResult)
    H->>H: Append to conversation
    Note over H: Repeat until stepLimit or SUBMIT_SENTINEL
```
**Sources:** [src/benchmarks/harbor/agent-loop.ts:76-180](), [src/benchmarks/harbor/prompts.ts:30-31]()

### Command Execution and Tooling
- **Bash Tool:** Agents are provided with the `BASH_RESPONSES_TOOL_DEFINITION` [src/benchmarks/harbor/prompts.ts]().
- **Persistence:** Every action is executed in a new subshell, but the filesystem persists across commands [src/benchmarks/deep-swe/prompts.ts:26-28]().
- **Submission:** The agent signals completion by running `echo __SUBMIT__` [src/benchmarks/deep-swe/prompts.ts:30-31]().

### Scoring
Deep-SWE uses a reward-based scoring mechanism. The `deepSweScorer` calls `makeRewardScorer`, which reads the `reward` and `verifierOutput` from the sample metadata [src/benchmarks/deep-swe/scorer.ts:1-6](). The reward is typically binary (1 for success, 0 for failure) [src/benchmarks/harbor/reward.ts:9-21]().

---

## Modal Sandbox Integration

The harness uses Modal to provide isolated environments for code execution.

| Function/Class | File | Description |
| :--- | :--- | :--- |
| `makeModalSandboxLayer` | `modal-sandbox.ts` | Creates a layer that provides the `SandboxSession` tag using the Modal SDK [src/benchmarks/harbor/modal-sandbox.ts:35-37](). |
| `SandboxSessionInstance` | `sandbox.ts` | Interface for interacting with a specific sandbox, providing `exec`, `uploadFile`, and `downloadFile` [src/benchmarks/harbor/sandbox.ts:27-43](). |
| `create` | `modal-sandbox.ts` | Resolves a Modal App, builds the Docker image from registry, and creates a sandbox with specific CPU/Memory limits [src/benchmarks/harbor/modal-sandbox.ts:59-88](). |
| `attach` | `modal-sandbox.ts` | Reconnects to an existing sandbox ID, enabling checkpointing and resuming [src/benchmarks/harbor/modal-sandbox.ts:156-199](). |

**Sources:** [src/benchmarks/harbor/modal-sandbox.ts](), [src/benchmarks/harbor/sandbox.ts]()

---

## Checkpointing and Resuming

To support long-running agent tasks, the harness implements a checkpointing system.

1. **Storage:** The `CheckpointStore` Effect tag handles reading and writing state [src/harness/progress.ts]().
2. **State:** Checkpoints include the `sandboxId`, the conversation `input`, current `step`, and `usage` [src/benchmarks/deep-swe/solver.ts:184-191]().
3. **Resuming:** If a `checkpointKey` is found, the solver attempts to `attach` to the existing Modal sandbox [src/benchmarks/deep-swe/solver.ts:124-131](). If re-attachment fails, it falls back to creating a new session.

**Sources:** [src/benchmarks/deep-swe/solver.ts:98-147](), [src/benchmarks/harbor/agent-loop.ts:52-65]()

## SWE-Atlas Variants

While Deep-SWE is the primary focus, the architecture supports variants like SWE-Atlas (QA/TW/RF). These variants leverage the same `SandboxSession` and `runAgentLoop` abstractions but differ in their dataset loading and specific prompts.

- **QA (Question Answering):** Focuses on codebase understanding.
- **TW (Task Writing):** Focuses on generating tests or documentation.
- **RF (Refactoring):** Focuses on code modification.

**Sources:** [src/benchmarks/benchmark-meta.ts]() (Metadata registration for SWE_ATLAS variants).

---

# Page: Tool-Use Benchmarks (Tau-Bench Airline, Tau3-Bench Banking)

# Tool-Use Benchmarks (Tau-Bench Airline, Tau3-Bench Banking)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/benchmarks/benchmark-config.ts](src/benchmarks/benchmark-config.ts)
- [src/benchmarks/benchmark-meta.ts](src/benchmarks/benchmark-meta.ts)

</details>



This section covers the implementation of agentic tool-use benchmarks within the harness, specifically focusing on the **Tau-Bench Airline** and **Tau3-Bench Banking** suites. These benchmarks evaluate a model's ability to function as a customer service agent by interacting with a simulated environment, calling tools to modify database states, and responding to a user simulator.

## Overview and Architecture

The Tau-Bench implementations utilize a complex agentic loop where the model (the "Agent") interacts with a simulated user. Unlike simple chat benchmarks, these require a stateful environment that tracks database changes and a policy-driven user simulator to drive the conversation.

### Data Flow and System Components

The benchmark architecture bridges the gap between the model's natural language responses and the structured execution of tool calls against a simulated database.

**Natural Language to Code Entity Space Mapping**

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserSim["User Simulator (LLM-based)"]
        AgentPrompt["Agent System Prompt"]
        Conversation["Chat History (Messages)"]
    end

    subgraph "Code Entity Space"
        Environment["TauEnv (AirlineEnv / BankingEnv)"]
        Tools["Tool Definitions (JSON Schema)"]
        ActionMatcher["Action Matcher (Regex/Parser)"]
        Evaluator["TauEvaluator"]
        DB["Simulated Database (SQLite/In-memory)"]
    end

    UserSim -- "Generates" --> Conversation
    Conversation -- "Input to" --> AgentPrompt
    AgentPrompt -- "Parsed by" --> ActionMatcher
    ActionMatcher -- "Invokes" --> Environment
    Environment -- "Updates" --> DB
    Environment -- "Returns Result" --> Conversation
    DB -- "State Check" --> Evaluator
    Evaluator -- "Final Score" --> Scorer["Scorer Layer"]
```

**Sources:** [src/benchmarks/tau-bench-airline/index.ts:1-50](), [src/benchmarks/tau3-bench-banking/index.ts:1-50]()

---

## Tau-Bench Airline

The Airline variant simulates a customer service representative for an airline. It involves tasks like booking flights, checking status, and managing reservations.

### Dataset and Sample Structure
The dataset is loaded via HuggingFace using the `tau-bench/tau-bench` repository. Each sample represents a specific customer service scenario with a predefined goal for the user simulator.

*   **Benchmark ID:** `tau_bench_verified_airline` [src/benchmarks/benchmark-meta.ts:24-29]()
*   **Default Epochs:** 1 [src/benchmarks/benchmark-meta.ts:26]()
*   **User Model:** `google/gemini-2.5-flash` [src/benchmarks/benchmark-meta.ts:28]()

### Environment and Policy
The `AirlineEnv` manages the state of the flight database. The agent is provided with tools to query and modify this state. The benchmark uses a specific `ActionMatcher` to extract tool calls from the model's responses, typically looking for structured blocks or specific syntax defined in the system prompt.

**Sources:** [src/benchmarks/benchmark-config.ts:90-96](), [src/benchmarks/benchmark-meta.ts:24-29]()

---

## Tau3-Bench Banking

The Banking variant is a more complex evolution, simulating a banking assistant. It introduces advanced features like retrieval-augmented generation (RAG) for banking policies.

### Configuration and Retrieval
The banking benchmark includes a `retrievalConfig` which defines how the agent accesses external knowledge (e.g., banking regulations or internal procedures).

| Config Property | Type | Description |
| :--- | :--- | :--- |
| `userModel` | `string` | The LLM used to simulate the customer. |
| `userReasoningEffort` | `enum` | Reasoning level for the user simulator (e.g., "medium"). |
| `retrievalConfig` | `BankingRetrievalConfig` | Configuration for document retrieval tools. |

**Sources:** [src/benchmarks/benchmark-config.ts:98-112]()

### Implementation Detail: The Agent Loop

The `Tau3BenchBanking` implementation uses a multi-turn solver that continues until the user simulator signals completion or a step limit is reached.

```mermaid
sequenceDiagram
    participant S as Solver (Tau3Bench)
    participant U as User Simulator
    participant A as Agent (Model Under Test)
    participant E as Banking Environment

    Note over S, E: Initialize Environment & DB State
    loop Until Task Completion
        U->>S: Provide User Message
        S->>A: Send Conversation History
        A->>S: Respond with Text + Tool Calls
        S->>E: Execute Tool Calls (Database/Retrieval)
        E-->>S: Return Tool Results
        S->>U: Send Agent Response + Tool Results
    end
    S->>E: Get Final DB State
    S->>Scorer: Compare DB State vs. Expected
```

**Sources:** [src/benchmarks/benchmark-config.ts:98-112](), [src/benchmarks/tau3-bench-banking/retrieval-config.ts:1-20]()

---

## Scoring and Evaluation

Both benchmarks rely on a "consistency-based" scoring mechanism. Rather than just checking the text output, the `TauEvaluator` examines the final state of the simulated database.

1.  **Action Matching:** The harness parses the model's output to identify tool calls using the `ActionMatcher`.
2.  **Environment Execution:** Tools are executed against the `TauEnv`. If an action is invalid or fails, the environment returns an error message which is fed back to the model.
3.  **State Verification:** At the end of the interaction, the evaluator compares the modified database state against a "Gold" state or a set of constraints defined in the sample.
4.  **Primary Score:** The `primaryScore` is typically a binary success/failure based on whether the agent fulfilled the user's request and left the database in the correct final state.

**Sources:** [src/benchmarks/benchmark-meta.ts:31-35](), [src/benchmarks/benchmark-config.ts:104-108]()

## Summary of Configurations

| Benchmark ID | Meta Constant | Config Schema |
| :--- | :--- | :--- |
| `tau_bench_verified_airline` | `TAU_BENCH_AIRLINE_META` | `TauBenchAirlineConfigSchema` |
| `tau3_bench_banking` | `TAU3_BENCH_BANKING_META` | `Tau3BenchBankingConfigSchema` |

**Sources:** [src/benchmarks/benchmark-meta.ts:24-35](), [src/benchmarks/benchmark-config.ts:90-112]()

---

# Page: Search Benchmarks (BrowseComp, HLE, DSQA, WideSearch)

# Search Benchmarks (BrowseComp, HLE, DSQA, WideSearch)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/benchmarks/benchmark-config.ts](src/benchmarks/benchmark-config.ts)
- [src/benchmarks/benchmark-meta.ts](src/benchmarks/benchmark-meta.ts)

</details>



The search benchmark suite in the OpenRouter Benchmark Harness is designed to evaluate LLMs on tasks requiring real-time information retrieval and complex reasoning over web-searched content. These benchmarks are located in `src/benchmarks/search/` and utilize a shared core infrastructure to handle search-augmented generation, progress tracking, and standardized grading.

## Search Core Infrastructure

The search benchmarks share a common core that abstracts the complexities of web search and multi-step reasoning. This core provides the configuration schemas, request handling, and progress reporting used across BrowseComp, HLE, DSQA, and WideSearch.

### SearchLaneConfig
The execution behavior of search benchmarks is governed by `SearchLaneConfig`. This configuration determines how the model interacts with the search environment, including tool usage and lane-specific settings.

| Property | Type | Description |
| :--- | :--- | :--- |
| `lane` | `string` | The specific search lane/provider to use. |
| `maxSteps` | `number` | Maximum reasoning/search steps allowed. |
| `toolChoice` | `string` | Control over how the model uses search tools (e.g., "auto"). |

Sources: [src/benchmarks/search/core/config.ts:1-20](), [src/benchmarks/benchmark-config.ts:15-15]()

### Data Flow and Request Lifecycle
The search core manages the transformation of a benchmark `Sample` into a `TaskState` that the `SearchSolver` can process. It handles the integration with search APIs and tracks usage metrics (tokens, search queries) throughout the session.

1.  **Dataset Loading**: Samples are streamed from HuggingFace or local datasets.
2.  **Solver Initialization**: The `SearchSolver` is initialized with the `SearchLaneConfig`.
3.  **Step Execution**: The solver iterates through steps, generating search queries and processing results.
4.  **Progress Reporting**: Every search action and model turn is reported via the `AgentStepEvent` to the `ProgressReporter`.

Sources: [src/benchmarks/search/core/solver.ts:1-50](), [src/harness/progress.ts:10-30]()

## Benchmark Implementations

The harness supports four distinct search-oriented benchmarks, each registered with unique metadata and configuration schemas.

### 1. BrowseComp (search_browsecomp)
Evaluates the model's ability to browse the web to compare products, services, or information across multiple sources.
*   **Metadata**: `BROWSECOMP_META` [src/benchmarks/benchmark-meta.ts:77-80]()
*   **Config**: `BrowseCompBenchmarkConfigSchema` [src/benchmarks/benchmark-config.ts:233-238]()

### 2. HLE (search_hle)
Focuses on "Hard Logically-demanding Entities" or tasks that require precise search and logical synthesis.
*   **Metadata**: `HLE_META` [src/benchmarks/benchmark-meta.ts:82-85]()
*   **Config**: `HleBenchmarkConfigSchema` [src/benchmarks/benchmark-config.ts:245-250]()

### 3. DSQA (search_dsqa)
Deep Search Question Answering, designed for questions that cannot be answered by a single search result and require multi-hop reasoning.
*   **Metadata**: `DSQA_META` [src/benchmarks/benchmark-meta.ts:87-90]()
*   **Config**: `DsqaBenchmarkConfigSchema` [src/benchmarks/benchmark-config.ts:257-262]()

### 4. WideSearch (search_widesearch)
Tests the breadth of the model's search capabilities, often involving broad queries that require filtering and summarizing large volumes of information.
*   **Metadata**: `WIDESEARCH_META` [src/benchmarks/benchmark-meta.ts:92-95]()
*   **Config**: `WideSearchBenchmarkConfigSchema` [src/benchmarks/benchmark-config.ts:269-274]()

## System Architecture

The following diagram illustrates how the Search Core bridges the "Natural Language Space" (the benchmark task) to the "Code Entity Space" (the implementation classes and configs).

### Entity Mapping: Search Benchmark Components
```mermaid
graph TD
    subgraph "Natural Language Space"
        Task["Web Search Task"]
        SearchQuery["Search Query"]
        WebResult["Web Page Content"]
    end

    subgraph "Code Entity Space"
        Config["SearchLaneConfig"]
        Meta["BenchmarkMeta"]
        Solver["SearchSolver"]
        Progress["ProgressReporter"]
        Scorer["SearchScorer"]
    end

    Task --> Meta
    Meta --> Config
    Config --> Solver
    Solver -- "generates" --> SearchQuery
    SearchQuery -- "returns" --> WebResult
    WebResult -- "processed by" --> Solver
    Solver -- "emits AgentStepEvent" --> Progress
    Solver -- "final answer" --> Scorer
```
Sources: [src/benchmarks/benchmark-meta.ts:77-95](), [src/benchmarks/search/core/config.ts:1-15](), [src/harness/progress.ts:22-28]()

## Grading Subsystem (Answer Equivalence)

Evaluation in search benchmarks typically relies on an "answer-equivalence" check. Since search tasks often result in free-form text, the `SearchScorer` compares the model's generated answer against a reference target using either exact matching or an LLM-based judge.

### Grading Logic Flow
```mermaid
sequenceDiagram
    participant S as SearchScorer
    participant J as JudgeSubsystem
    participant R as ResultStore

    S->>S: extractAnswer(modelOutput)
    alt Simple Match
        S->>S: compareExact(extracted, target)
    else LLM Grading
        S->>J: judgeCall(JudgeCallSpec)
        J-->>S: Verdict (Correct/Incorrect)
    end
    S->>R: saveScore(ScoreValue)
```
Sources: [src/benchmarks/search/core/scorer.ts:1-40](), [src/judge/index.ts:1-25]()

## Configuration Schema

All search benchmarks inherit from the `ModelBenchmarkBaseSchema` and include specific search lane options.

```typescript
// Example configuration structure for Search Benchmarks
export const SearchBenchmarkSchema = z.object({
  model: z.string(),
  endpointId: z.string().optional(),
  temperature: z.number().optional(),
  searchLaneConfig: SearchLaneConfigSchema, // Defined in src/benchmarks/search/core/config.ts
  maxRetries: z.number().optional(),
});
```
Sources: [src/benchmarks/benchmark-config.ts:52-57](), [src/benchmarks/search/core/config.ts:5-15]()

### Key Metadata Registry
The `BENCHMARK_META` registry ensures that each search benchmark is correctly identified by the runner.

| Benchmark ID | Default Epochs | Metadata Constant |
| :--- | :--- | :--- |
| `search_browsecomp` | 1 | `BROWSECOMP_META` |
| `search_hle` | 1 | `HLE_META` |
| `search_dsqa` | 1 | `DSQA_META` |
| `search_widesearch` | 1 | `WIDESEARCH_META` |

Sources: [src/benchmarks/benchmark-meta.ts:77-115]()

---

# Page: Instruction Following & Other Benchmarks (IFStruct, Terminal-Bench, Draco, WANDR)

# Instruction Following & Other Benchmarks (IFStruct, Terminal-Bench, Draco, WANDR)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/benchmarks/draco/artifact-store.ts](src/benchmarks/draco/artifact-store.ts)
- [src/benchmarks/draco/benchmark.ts](src/benchmarks/draco/benchmark.ts)
- [src/benchmarks/draco/contamination.ts](src/benchmarks/draco/contamination.ts)
- [src/benchmarks/draco/criteria.ts](src/benchmarks/draco/criteria.ts)
- [src/benchmarks/draco/generation.ts](src/benchmarks/draco/generation.ts)
- [src/benchmarks/draco/parse-verdict.ts](src/benchmarks/draco/parse-verdict.ts)
- [src/benchmarks/draco/schemas.ts](src/benchmarks/draco/schemas.ts)
- [src/benchmarks/draco/scorer-draco.ts](src/benchmarks/draco/scorer-draco.ts)
- [src/benchmarks/draco/verification.ts](src/benchmarks/draco/verification.ts)
- [src/benchmarks/ifstruct/benchmark.ts](src/benchmarks/ifstruct/benchmark.ts)
- [src/benchmarks/ifstruct/schema.ts](src/benchmarks/ifstruct/schema.ts)
- [src/benchmarks/ifstruct/scorer.ts](src/benchmarks/ifstruct/scorer.ts)
- [src/benchmarks/ifstruct/validate.ts](src/benchmarks/ifstruct/validate.ts)

</details>



This section covers the specialized benchmark suites within the OpenRouter benchmark harness that focus on structured output adherence, command-line execution, multi-stage LLM-as-a-judge evaluations, and general reasoning.

## IFStruct (Instruction Following for Structured Output)

IFStruct evaluates a model's ability to generate structured data (JSON or YAML) while strictly adhering to formatting constraints and complex schemas [src/benchmarks/ifstruct/benchmark.ts:33-44](). It uses the `LiquidAI/ifstruct-v1.0` dataset [src/benchmarks/ifstruct/benchmark.ts:115-120]().

### Data Flow and Validation
The benchmark transforms HuggingFace records into `Sample` objects containing `IfStructRequirements` [src/benchmarks/ifstruct/benchmark.ts:58-66]().

1.  **Extraction**: The solver generates a completion using `ifStructSolver` at temperature 0 [src/benchmarks/ifstruct/benchmark.ts:122-135]().
2.  **Scoring**: The `ifStructScorer` [src/benchmarks/ifstruct/scorer.ts:10-38]() invokes `validateResponse` [src/benchmarks/ifstruct/validate.ts]() to perform several checks:
    *   **Format Check**: Validates if the output is valid JSON or YAML as requested [src/benchmarks/ifstruct/schema.ts:4-7]().
    *   **Wrapper Check**: Verifies if the model used required Markdown code blocks [src/benchmarks/ifstruct/benchmark.ts:41]().
    *   **Commentary Check**: Ensures no conversational filler was included if `require_no_commentary` was set [src/benchmarks/ifstruct/benchmark.ts:42]().
    *   **Schema Check**: Validates the extracted object against a `JsonSchemaNode` [src/benchmarks/ifstruct/schema.ts:11-21](), calculating a `schemaMatchRatio` [src/benchmarks/ifstruct/scorer.ts:25]().

### IFStruct Entity Mapping
The following diagram bridges the IFStruct domain concepts to their implementation classes and schemas.

**IFStruct Implementation Map**
```mermaid
graph TD
    subgraph "Natural Language / Dataset Space"
        A["HuggingFace Record"] -- "recordToSample" --> B["Sample"]
        B -- "metadata" --> C["Requirements"]
    end

    subgraph "Code Entity Space"
        C --> D["IfStructRequirementsSchema"]
        D -- "contains" --> E["JsonSchemaNodeSchema"]
        D -- "contains" --> F["OutputFormat (JSON/YAML)"]
        
        G["ifStructScorer"] -- "calls" --> H["validateResponse"]
        H -- "returns" --> I["ValidationResult"]
        I -- "populates" --> J["Score (Correct/Incorrect)"]
    end

    style D stroke-width:2px
    style G stroke-width:2px
```
**Sources:** [src/benchmarks/ifstruct/benchmark.ts:48-77](), [src/benchmarks/ifstruct/schema.ts:11-58](), [src/benchmarks/ifstruct/scorer.ts:10-38]()

---

## Draco (Multi-Stage LLM Judge)

Draco is a complex, multi-stage benchmark that uses an LLM-as-a-judge to evaluate long-form research answers against detailed rubrics [src/benchmarks/draco/benchmark.ts:28-29](). It supports "Fusion" mode, where multiple analysis models are synthesized into a single response [src/benchmarks/draco/verification.ts:43-63]().

### Artifact Store
Draco uses an `ArtifactStore` to persist intermediate outputs (panelist responses, synthesis, and judge verdicts) [src/benchmarks/draco/artifact-store.ts:16-19]().
*   **Implementations**: Supports `FsArtifactStore` (local filesystem) [src/benchmarks/draco/artifact-store.ts:91](), `GcsArtifactStore` (Google Cloud Storage) [src/benchmarks/draco/artifact-store.ts:125](), and `NoopArtifactStore` [src/benchmarks/draco/artifact-store.ts:51]().
*   **Stages**: Data is partitioned into `panelist`, `synthesis`, `judge`, and `generation` directories [src/benchmarks/draco/artifact-store.ts:26-31]().

### Verification and Contamination
*   **Fusion Verification**: `verifyFusion` ensures the OpenRouter Fusion response contains the expected analysis models configured in `DracoPanelConfig` [src/benchmarks/draco/verification.ts:43-95]().
*   **Contamination Detection**: `detectContamination` scans outputs for `LEAK_MARKERS` (e.g., "pplx-draco") and `SELF_RECOGNITION_RE` patterns where the model identifies it is being benchmarked [src/benchmarks/draco/contamination.ts:4-39]().

### Scoring Logic
The `dracoScorer` aggregates weighted criteria [src/benchmarks/draco/scorer-draco.ts:13-72]().
1.  **Criteria Extraction**: `extractCriteria` parses the rubric JSON into `Criterion` objects with weights [src/benchmarks/draco/criteria.ts:5-58]().
2.  **Verdict Parsing**: `parseSingleVerdict` extracts "MET" or "UNMET" statuses from the judge's JSON output [src/benchmarks/draco/parse-verdict.ts:11-30]().
3.  **Aggregation**: `aggregateTaskScores` computes `meanNormalized` (weighted score 0-100) and `meanPassRate` [src/benchmarks/draco/schemas.ts:165-181]().

**Draco System Architecture**
```mermaid
graph TD
    subgraph "Infrastructure Layer"
        AS["ArtifactStoreService"]
        RESP["ResponsesClient"]
    end

    subgraph "Draco Solver Loop"
        SOL["dracoSolver"] -- "1. Generate" --> GEN["buildGenerationResult"]
        GEN -- "Check Leak" --> CONT["detectContamination"]
        GEN -- "Check Fusion" --> VF["verifyFusion"]
        SOL -- "2. Store" --> AS
    end

    subgraph "Draco Scorer"
        SCR["dracoScorer"] -- "Extract" --> CRIT["extractCriteria"]
        SCR -- "Parse" --> VP["parseSingleVerdict"]
        SCR -- "Compute" --> AGG["aggregateTaskScores"]
    end

    SOL -- "Metadata" --> SCR
    AS -- "Persist" --> SCR
```
**Sources:** [src/benchmarks/draco/benchmark.ts:33-65](), [src/benchmarks/draco/artifact-store.ts:16-31](), [src/benchmarks/draco/verification.ts:43-53](), [src/benchmarks/draco/contamination.ts:4-15](), [src/benchmarks/draco/scorer-draco.ts:13-49]()

---

## Terminal-Bench & WANDR

### Terminal-Bench
Terminal-Bench evaluates a model's ability to execute CLI tasks.
*   **Execution**: Tasks are executed via **Modal sandboxes**, allowing for a secure, ephemeral environment to run shell commands.
*   **Infrastructure**: It utilizes the `DracoToolType.Shell` infrastructure [src/benchmarks/draco/schemas.ts:186](), which supports `container_auto` or `container_reference` environments [src/benchmarks/draco/schemas.ts:198-204]().

### WANDR
WANDR is registered in the `BenchmarkMeta` registry [src/benchmarks/benchmark-meta.ts]() as `WANDR_META`. It follows the standard `defineChatBenchmark` pattern for evaluation, focusing on reasoning tasks.

| Benchmark | Primary Scorer | Dataset Source | Key Feature |
| :--- | :--- | :--- | :--- |
| **IFStruct** | `ifStructScorer` | HuggingFace | Regex & Schema validation |
| **Draco** | `dracoScorer` | Custom/Artifacts | Multi-model Fusion & LLM Judge |
| **Terminal-Bench** | Tool-based | Modal Sandbox | CLI Execution |
| **WANDR** | Chat-based | HuggingFace | General Reasoning |

**Sources:** [src/benchmarks/draco/schemas.ts:183-206](), [src/benchmarks/ifstruct/benchmark.ts:146-168](), [src/benchmarks/draco/benchmark.ts:96-104]()

---

# Page: Providers and Model Integration

# Providers and Model Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)
- [src/benchmarks/benchmark-config.ts](src/benchmarks/benchmark-config.ts)

</details>



The OpenRouter Benchmark Harness interacts with LLM endpoints through a modular provider layer. This layer abstracts the complexities of request construction, authentication, streaming, and error handling, allowing benchmarks to remain agnostic of the underlying transport protocol.

The harness primarily supports two modes of interaction: standard **Chat Completions** (via OpenRouter) and the **Responses API** (a specialized OpenAI-compatible endpoint for agentic workflows).

## Model Abstractions

The harness uses [Effect](https://effect.website/) to manage model dependencies. Every benchmark requires a model service that satisfies the `Model` interface or the `ResponsesModelService` interface, depending on the benchmark type.

### Chat Completions vs. Responses API

| Feature | Chat Completions (`openrouter-model.ts`) | Responses API (`responses-model.ts`) |
| :--- | :--- | :--- |
| **Primary Use** | Standard MCQ, Knowledge, and Reasoning | Agentic loops, Tool-use, SWE benchmarks |
| **State Management** | Stateless (client sends full history) | Stateful (server tracks turns) |
| **Configuration** | `GenerateConfig` | `ResponsesGenerateConfig` |
| **Service Tag** | `Model` | `ResponsesModelService` |
| **Key Function** | `generate` [src/harness/model.ts:25-27]() | `generate` [src/providers/responses-model.ts:50-52]() |

Sources: [src/harness/model.ts:20-30](), [src/providers/responses-model.ts:45-60]()

## Architecture Overview

The following diagram illustrates how the benchmark runner connects to external endpoints through the provider layers.

### Provider Layer Connectivity
```mermaid
graph TD
    subgraph "Natural Language Space"
        "User Prompt"
        "Model Output"
    end

    subgraph "Code Entity Space"
        subgraph "Harness Core"
            [Solver] --> |"calls"| [Model_Interface]
            [Model_Interface]:::interface
        end

        subgraph "Providers"
            [Model_Interface] -.-> |"implemented by"| [OpenRouterModel]
            [Model_Interface] -.-> |"implemented by"| [ResponsesModel]
            
            [OpenRouterModel] --> |"POST /api/v1/chat/completions"| OR_API["OpenRouter API"]
            [ResponsesModel] --> |"POST /responses"| RESP_API["Responses API"]
        end
    end

    classDef interface stroke-dasharray: 5 5;
```
Sources: [src/harness/model.ts:20-30](), [src/providers/openrouter-model.ts:135-140](), [src/providers/responses-model.ts:135-140]()

## OpenRouter Chat Completions Model

The OpenRouter provider is the default implementation for most benchmarks. It handles the construction of the OpenRouter-specific payload, including features like provider sorting, cost tiers, and reasoning effort.

- **Request Construction**: Transforms `GenerateConfig` into the OpenRouter payload, including `max_tokens`, `temperature`, and `reasoning_effort`.
- **Headers**: Automatically includes `BENCH_HARNESS_APP_REFERRER` and `BENCH_HARNESS_APP_TITLE` to identify the harness to OpenRouter.
- **Streaming**: Supports Server-Sent Events (SSE) for real-time output processing.

For details, see [OpenRouter Chat Completions Model](#5.1).

Sources: [src/providers/openrouter-model.ts:135-250](), [src/harness/constants.ts:1-15]()

## Responses API Model

The Responses API provider is designed for agentic benchmarks (such as **Deep-SWE** or **Harbor**) that require multi-turn interactions and specialized tool-calling behavior. It follows an OpenAI-compatible schema but is optimized for stateful sessions.

- **Auto-Router**: Supports the `auto-router` plugin for dynamic model selection.
- **Turn Management**: Uses `ResponsesTurn` to manage conversation history and tool outputs.
- **SSE Consumption**: Implements a robust stream consumer for the `/responses` endpoint.

For details, see [Responses API Model](#5.2).

Sources: [src/providers/responses-model.ts:15-80](), [src/benchmarks/benchmark-config.ts:203-214]()

## Infrastructure and Reliability

To ensure benchmark stability, the harness implements several cross-cutting concerns for model requests:

### Request Tracking and Retries
The harness tracks every request using unique generation IDs and extracts provider-specific request identifiers from response headers (e.g., `x-openrouter-id`). It employs a sophisticated retry logic to handle rate limits and transient network failures.

- **Retry Schedules**: Configurable exponential backoff and jitter for `429` (Rate Limit) and `5xx` errors.
- **Generation IDs**: Managed via `src/runtime/generation-ids.ts` to ensure traceability across logs and result files.

### Reliability Data Flow
```mermaid
graph LR
    subgraph "src/runtime"
        [retry.ts] --> |"governs"| [run.ts]
        [generation-ids.ts] --> |"tags"| [Model_Request]
    end

    subgraph "src/providers"
        [request-identifiers.ts] --> |"extracts"| ID_Headers["HTTP Headers"]
    end

    [Model_Request] --> ID_Headers
```

For details, see [Request Identifiers and Retry Logic](#5.3).

Sources: [src/runtime/retry.ts:1-30](), [src/runtime/generation-ids.ts:1-20](), [src/providers/request-identifiers.ts:1-15]()

## Related Pages
- [OpenRouter Chat Completions Model](#5.1)
- [Responses API Model](#5.2)
- [Request Identifiers and Retry Logic](#5.3)

---

# Page: OpenRouter Chat Completions Model

# OpenRouter Chat Completions Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)

</details>



The OpenRouter Chat Completions Model provider is the primary interface for executing inference against the OpenRouter API. It implements the `ModelService` interface using Effect-TS, providing a robust, streaming-capable layer that handles request construction, header management, and error propagation.

## Overview and Purpose

The provider, located in `src/providers/openrouter-model.ts`, translates internal harness `ChatMessage` sequences and `GenerateConfig` parameters into OpenRouter-specific API requests. It supports advanced features such as reasoning effort control, cost-based routing, and model pinning, while ensuring that all requests are properly identified with application metadata.

### Key Responsibilities
- **Request Mapping**: Converting harness types to OpenRouter API payloads [[src/providers/openrouter-model.ts:1-125]]().
- **Streaming**: Consuming Server-Sent Events (SSE) to provide real-time token generation [[src/providers/openrouter-model.ts:133-176]]().
- **Metadata**: Injecting `X-Title` and `HTTP-Referer` headers for OpenRouter analytics [[src/providers/openrouter-model.ts:114-118]]().
- **Error Handling**: Mapping HTTP and API errors into the harness's `ModelError` domain [[src/providers/openrouter-model.ts:178-185]]().

## Architecture and Data Flow

The following diagram illustrates the flow from a `Solver` calling the model service to the final response processing.

### Data Flow: Inference Request to Response
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["User Prompt / TaskState"]
    end

    subgraph "Code Entity Space: src/providers/openrouter-model.ts"
        ModelService["ModelService (Interface)"]
        MakeOpenRouter["makeOpenRouterModelLayer (Function)"]
        Generate["generate (Method)"]
        ConstructReq["Request Construction"]
        SSEParser["SSE Stream Parser"]
    end

    subgraph "External API"
        OR_API["OpenRouter API Endpoint"]
    end

    UserPrompt -->|Input| ModelService
    ModelService -->|Implementation| MakeOpenRouter
    MakeOpenRouter --> Generate
    Generate --> ConstructReq
    ConstructReq -->|POST /chat/completions| OR_API
    OR_API -->|SSE Stream| SSEParser
    SSEParser -->|ChatMessage| UserPrompt
```
Sources: [[src/providers/openrouter-model.ts:15-30]](), [[src/providers/openrouter-model.ts:93-110]](), [[src/providers/openrouter-model.ts:133-145]]()

## Implementation Details

### Model Layer Creation
The `makeOpenRouterModelLayer` function constructs the `ModelService` by injecting an `HttpClient` and environment-derived configuration.

| Component | Description | Source |
| :--- | :--- | :--- |
| `OPENROUTER_API_KEY` | Required environment variable for authentication. | [[src/providers/openrouter-model.ts:24-24]]() |
| `BENCH_HARNESS_APP_REFERRER` | Injected as `HTTP-Referer` header. | [[src/providers/openrouter-model.ts:25-25]]() |
| `BENCH_HARNESS_APP_TITLE` | Injected as `X-Title` header. | [[src/providers/openrouter-model.ts:26-26]]() |

Sources: [[src/providers/openrouter-model.ts:21-30]]()

### Request Construction
The provider maps `GenerateConfig` to the OpenRouter payload. This includes standard LLM parameters and OpenRouter-specific routing options.

```mermaid
classDiagram
    class GenerateConfig {
        +temperature: number
        +maxTokens: number
        +reasoningEffort: string
        +costTier: string
        +sort: ProviderSort
        +endpointId: string
        +cloudflareVersion: string
        +pinModel: boolean
    }
    class OpenRouterPayload {
        +model: string
        +messages: ChatMessage[]
        +temperature: number
        +max_tokens: number
        +reasoning: object
        +provider: object
        +transforms: string[]
    }
    GenerateConfig --> OpenRouterPayload : "Transformed by generate()"
```
Sources: [[src/providers/openrouter-model.ts:51-85]](), [[src/providers/openrouter-model.ts:93-125]]()

#### Configuration Mapping Logic
- **Reasoning Effort**: Mapped to `reasoning: { effort }` in the payload [[src/providers/openrouter-model.ts:101-101]]().
- **Provider Routing**: Uses the `provider` object to set `sort`, `order` (for endpoint IDs), and `cloudflare_version` [[src/providers/openrouter-model.ts:102-108]]().
- **Model Pinning**: If `pinModel` is true, the `transforms` array is empty to prevent OpenRouter's default model routing/fallback behavior [[src/providers/openrouter-model.ts:109-109]]().

### SSE Streaming and Parsing
The provider uses `Effect.Stream` to handle chunked responses. It filters for `data:` prefixes and parses the JSON content.

1.  **Stream Initiation**: A `POST` request is made with `stream: true` [[src/providers/openrouter-model.ts:121-121]]().
2.  **Chunk Processing**: The body is processed as a `TextDecoder` stream [[src/providers/openrouter-model.ts:133-134]]().
3.  **Content Extraction**: It looks for `choices[0].delta.content` or `choices[0].text` to support both chat and completion styles [[src/providers/openrouter-model.ts:149-160]]().
4.  **Reasoning Extraction**: If the model provides a `reasoning` field in the delta, it is captured [[src/providers/openrouter-model.ts:153-153]]().

Sources: [[src/providers/openrouter-model.ts:133-176]]()

### Error Handling
The provider wraps fetch operations and stream parsing in `Effect.tryPromise` or `Effect.catchAll`. Errors are converted into a unified `ModelError` type, which includes:
- **HTTP Errors**: Captured when the response status is not 2xx [[src/providers/openrouter-model.ts:127-131]]().
- **Parse Errors**: Captured if the SSE stream contains invalid JSON or unexpected structures [[src/providers/openrouter-model.ts:178-185]]().

Sources: [[src/providers/openrouter-model.ts:127-131]](), [[src/providers/openrouter-model.ts:178-185]]()

## Summary of Key Functions

| Function | Role |
| :--- | :--- |
| `makeOpenRouterModelLayer` | Entry point that creates the Effect Layer for the provider [[src/providers/openrouter-model.ts:21-30]](). |
| `generate` | Main execution logic for a single inference request [[src/providers/openrouter-model.ts:93-110]](). |
| `extractId` | Helper to pull the OpenRouter Request ID from response headers for logging/tracking [[src/providers/request-identifiers.ts:5-10]](). |

Sources: [[src/providers/openrouter-model.ts:21-110]](), [[src/providers/request-identifiers.ts:5-10]]()

---

# Page: Responses API Model

# Responses API Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/benchmarks/deep-swe/benchmark.ts](src/benchmarks/deep-swe/benchmark.ts)
- [src/benchmarks/deep-swe/solver.ts](src/benchmarks/deep-swe/solver.ts)

</details>



The Responses API Model provider implements the `ResponsesModelService` to interface with OpenAI-compatible "Responses" endpoints. This provider is specifically designed to support long-running, stateful agentic workflows where complex tool-calling and multi-turn interactions are required. It is the primary model interface for agentic benchmarks like **Deep-SWE** and **Harbor**.

## Overview and Purpose

The `ResponsesModelService` provides a high-level abstraction for generating completions that support system instructions, tool definitions, and multi-turn message histories. Unlike the standard Chat Completions API, this model is optimized for benchmarks that require high reliability in tool execution and structured reasoning.

### Key Components

| Component | Description |
| :--- | :--- |
| `ResponsesModelService` | The Effect Tag representing the model provider. |
| `ResponsesGenerateConfig` | Configuration for generation, including `reasoningEffort`, `tools`, and `instructions`. |
| `ResponsesTurn` | Represents a single turn in the conversation, containing role, content, and optional tool calls/outputs. |
| `makeResponsesModelLayer` | The constructor for the Effect Layer that provides the model service. |

Sources: [src/providers/responses-model.ts:14-118]()

## Architecture and Data Flow

The provider utilizes the `@effect/platform` `HttpClient` to communicate with the API. It handles Server-Sent Events (SSE) for streaming responses and provides an "auto-router" plugin mechanism to adjust request behavior dynamically.

### System Entity Mapping

The following diagram bridges the high-level API concepts to the internal code entities used in `responses-model.ts`.

"Natural Language Space to Code Entity Space"
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserRequest["User Request"]
        SystemPrompt["System Prompt"]
        ToolList["Available Tools"]
        ModelResponse["Model Response"]
    end

    subgraph "Code Entity Space (responses-model.ts)"
        Config["ResponsesGenerateConfig"]
        Turn["ResponsesTurn"]
        Service["ResponsesModelService"]
        Layer["makeResponsesModelLayer"]
        SSE["consumeSSE"]
    end

    UserRequest --> Turn
    SystemPrompt --> Config
    ToolList --> Config
    Config --> Service
    Turn --> Service
    Service --> SSE
    SSE --> ModelResponse
    Layer -.-> Service
```
Sources: [src/providers/responses-model.ts:14-118](), [src/providers/responses-model.ts:250-295]()

## ResponsesModelService Implementation

The core logic resides in the `generate` function returned by `makeResponsesModelLayer`. It constructs a JSON payload compatible with the Responses API and manages the HTTP lifecycle.

### Configuration (`ResponsesGenerateConfig`)
The configuration extends standard inference parameters with specific fields:
- `instructions`: The system-level prompt [src/providers/responses-model.ts:98]().
- `tools`: An array of tool definitions [src/providers/responses-model.ts:99]().
- `reasoningEffort`: Controls the internal "thought" process for reasoning models (e.g., `low`, `medium`, `high`) [src/providers/responses-model.ts:101]().
- `plugins`: An array of `ResponsesPlugin` for modifying the request (e.g., the `auto-router` plugin) [src/providers/responses-model.ts:108]().

### Request Lifecycle
1.  **Payload Construction**: The service maps `ResponsesTurn` objects into the API's message format [src/providers/responses-model.ts:182-205]().
2.  **Plugin Execution**: Any provided `ResponsesPlugin` is applied to the request [src/providers/responses-model.ts:213-217]().
3.  **HTTP POST**: The request is sent to `${baseUrl}/responses` [src/providers/responses-model.ts:223]().
4.  **SSE Consumption**: The response is processed as a stream via `consumeSSE` to handle partial updates and final completion [src/providers/responses-model.ts:241-244]().

### SSE Consumption Logic
The `consumeSSE` function processes the stream and aggregates the response into a final object containing:
- `content`: The generated text.
- `tool_calls`: Any tools the model requested to execute.
- `usage`: Token consumption metrics.

Sources: [src/providers/responses-model.ts:140-248](), [src/providers/responses-model.ts:250-295]()

## Usage in Agentic Benchmarks

Agentic benchmarks like **Deep-SWE** use the `ResponsesModel` to drive the `runAgentLoop`. The solver provides the model with a bash tool definition and manages the state between turns.

### Integration in Deep-SWE
In `src/benchmarks/deep-swe/benchmark.ts`, the `modelLayer` is initialized using `makeResponsesModelLayer`. This layer is then provided to the `Solver` which uses it to interact with the environment.

"Deep-SWE Model Dependency Flow"
```mermaid
graph LR
    subgraph "Harness Initialization"
        Input["BenchmarkRunInput"] --> ML["makeResponsesModelLayer"]
    end

    subgraph "Solver Execution"
        ML --> RM["ResponsesModel Service"]
        RM --> DS["makeDeepSweSolver"]
        DS --> AL["runAgentLoop"]
    end

    subgraph "Agent Loop"
        AL --> Tool["BASH_RESPONSES_TOOL_DEFINITION"]
        AL --> Prompt["MINI_SWE_SYSTEM_MESSAGE"]
    end
```
Sources: [src/benchmarks/deep-swe/benchmark.ts:46-54](), [src/benchmarks/deep-swe/solver.ts:158-172]()

### The Agent Loop Interaction
The `runAgentLoop` in the Harbor subsystem (used by Deep-SWE) repeatedly calls the model's `generate` method.
1.  **Input**: A sequence of `ResponsesTurn` representing the history of bash commands and outputs [src/benchmarks/deep-swe/solver.ts:161-166]().
2.  **Output**: The model returns a tool call (e.g., `ls` or `python run_test.py`).
3.  **Execution**: The solver executes the tool in a Modal sandbox and appends the result as a new turn [src/benchmarks/deep-swe/solver.ts:158-160]().

Sources: [src/benchmarks/deep-swe/solver.ts:148-172]()

## Auto-Router Plugin

The provider includes an `auto-router` plugin that automatically adjusts headers for the OpenRouter API. If the `auto-router` plugin is active, it adds `X-Title` and `HTTP-Referer` headers to identify the benchmark harness traffic, ensuring correct routing and metadata tracking on the provider side.

Sources: [src/providers/responses-model.ts:114-118](), [src/providers/responses-model.ts:213-217]()

---

# Page: Request Identifiers and Retry Logic

# Request Identifiers and Retry Logic

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)

</details>



This section details the mechanisms used by the benchmark harness to track individual model generations, extract unique request identifiers from provider responses, and manage transient failures through robust retry policies. These systems ensure that benchmark runs are traceable and resilient to network instability or provider rate limits.

## Generation ID Tracking

The harness uses a contextual tracking system to associate specific LLM generations with their respective benchmark tasks. This is primarily managed via the `GenerationIds` service, which allows the system to correlate logs and artifacts back to a specific request within a concurrent execution stream.

### Implementation Details
The `GenerationIds` service provides an Effect-based interface for managing a stack of identifiers.

*   **`GenerationIds` Service**: Defined in [src/runtime/generation-ids.ts:7-10](), it provides a `get` method to retrieve the current identifier.
*   **`withGenerationId`**: This function wraps an Effect, providing it with a specific generation ID via `FiberRef` or environmental context [src/runtime/generation-ids.ts:18-24]().
*   **Default Behavior**: If no ID is provided, the service returns "unknown" [src/runtime/generation-ids.ts:14-16]().

### Data Flow: Generation ID Propagation

The following diagram illustrates how a generation ID is assigned during the benchmark run loop and utilized by the model providers.

**Generation ID Lifecycle**
```mermaid
sequenceDiagram
    participant R as "run.ts (Run Loop)"
    participant G as "generation-ids.ts"
    participant M as "openrouter-model.ts"
    
    R->>G: "withGenerationId(sample.id)"
    activate G
    G->>M: "generate(config)"
    activate M
    M->>G: "GenerationIds.get"
    G-->>M: "sample_123"
    M->>M: "Log request with ID"
    M-->>G: "Response"
    deactivate M
    G-->>R: "Result"
    deactivate G
```
Sources: [src/runtime/generation-ids.ts:1-24](), [src/harness/run.ts:1-50]()

## Request Identifiers Extraction

While `GenerationIds` are internal to the harness, `RequestIdentifiers` are external IDs provided by the LLM gateway (e.g., OpenRouter or OpenAI). These are critical for debugging specific requests with provider support.

### The RequestIdentifiers Interface
The harness extracts these IDs from HTTP response headers. The core logic resides in `src/providers/request-identifiers.ts`.

*   **`RequestIdentifiers` Type**: A simple record containing `requestId` and `generationId` [src/providers/request-identifiers.ts:1-4]().
*   **`extractRequestIdentifiers`**: This function inspects the headers of a `Response` object. It specifically looks for the `x-openrouter-id` header [src/providers/request-identifiers.ts:6-12]().

### Code Entity Mapping: Request Extraction
| Code Entity | File Path | Role |
|:---|:---|:---|
| `RequestIdentifiers` | [src/providers/request-identifiers.ts:1-4]() | Interface for storing provider-returned IDs. |
| `extractRequestIdentifiers` | [src/providers/request-identifiers.ts:6-12]() | Utility to parse headers from `fetch` Response objects. |
| `x-openrouter-id` | [src/providers/request-identifiers.ts:9-9]() | The specific header key targeted for extraction. |

Sources: [src/providers/request-identifiers.ts:1-12]()

## Retry Logic and Rate Limiting

To handle transient errors such as `429 Too Many Requests` or `503 Service Unavailable`, the harness implements a standardized retry policy using Effect's scheduling capabilities.

### Global Retry Schedule
The `src/runtime/retry.ts` module defines the `harnessRetrySchedule`. This schedule is designed to be aggressive enough to recover quickly but polite enough to respect provider limits.

*   **Composition**: It uses `Schedule.exponential` with a base of 200ms, composed with `Schedule.recurs(5)` to limit total attempts [src/runtime/retry.ts:5-8]().
*   **Error Filtering**: The schedule is typically applied only to specific error types (like `ModelError` or `FetchError`) to avoid retrying permanent failures (like `401 Unauthorized`).

### GCS Retry Observer
For internal infrastructure tasks, specifically uploading results to Google Cloud Storage (GCS), the harness uses a specialized observer to log retry attempts.

*   **`gcsRetryObserver`**: Defined in [src/internal/gcs-retry-observer.ts:5-15](), this utility logs a warning whenever a GCS operation fails and enters a retry state.
*   **Logging**: It captures the error message and the current retry count, ensuring visibility into network flakiness between the harness and the storage backend [src/internal/gcs-retry-observer.ts:9-13]().

### Logic Space to Code Space: Retry Flow

This diagram maps the logical retry decision process to the specific Effect entities in the codebase.

**Retry Execution Logic**
```mermaid
graph TD
    subgraph "Logic Space"
        A["Request Fails"] --> B{"Is Transient?"}
        B -- "Yes" --> C["Wait (Exponential)"]
        C --> D["Retry Attempt"]
        B -- "No" --> E["Fail Immediately"]
    end

    subgraph "Code Entity Space"
        F["Effect.retry"] -- "uses" --> G["harnessRetrySchedule"]
        G -- "defined in" --> H["src/runtime/retry.ts"]
        I["gcsRetryObserver"] -- "monitors" --> J["GCS Uploads"]
        J -- "defined in" --> K["src/internal/gcs-retry-observer.ts"]
    end

    A -.-> F
    D -.-> F
```
Sources: [src/runtime/retry.ts:1-10](), [src/internal/gcs-retry-observer.ts:1-15]()

## Summary of Key Components

| Component | File | Responsibility |
|:---|:---|:---|
| **`GenerationIds`** | [src/runtime/generation-ids.ts]() | Contextual tracking of internal request IDs across asynchronous boundaries. |
| **`extractRequestIdentifiers`** | [src/providers/request-identifiers.ts]() | Parsing `x-openrouter-id` from HTTP headers for traceability. |
| **`harnessRetrySchedule`** | [src/runtime/retry.ts]() | Exponential backoff strategy (200ms base, 5 retries) for LLM calls. |
| **`gcsRetryObserver`** | [src/internal/gcs-retry-observer.ts]() | Logging and monitoring of retries during Parquet result uploads. |

Sources: [src/runtime/generation-ids.ts:1-24](), [src/providers/request-identifiers.ts:1-12](), [src/runtime/retry.ts:1-10](), [src/internal/gcs-retry-observer.ts:1-15]()

---

# Page: Data Pipeline: Datasets and Results

# Data Pipeline: Datasets and Results

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)

</details>



The benchmark harness operates as a structured data pipeline that transforms raw external datasets into standardized performance metrics and granular result logs. This pipeline is anchored by two primary abstractions: the **Dataset** layer for ingestion and the **ResultStore** layer for persistence.

## Pipeline Overview

The data flow begins with the ingestion of raw records (typically from HuggingFace) which are transformed into internal `Sample` objects. After evaluation by the `Solver` and `Scorer`, these samples are aggregated into a `RunResult` and persisted as Parquet files.

### Data Flow Architecture

"Data Pipeline Lifecycle"
```mermaid
graph TD
    subgraph "Ingestion (src/datasets/)"
        HF["HuggingFace API"] --> |"JSON Rows"| HFL["makeHfDatasetLayer"]
        HFL --> |"recordToSample()"| S["Sample Object"]
    end

    subgraph "Execution (src/harness/)"
        S --> RL["runBenchmark Loop"]
        RL --> |"Solver + Scorer"| SR["SampleScore"]
    end

    subgraph "Persistence (src/results/)"
        SR --> RR["RunResult"]
        RR --> PRS["runResultToParquet"]
        PRS --> LFS["Local File System (.parquet)"]
        PRS --> GCS["Google Cloud Storage (Optional)"]
    end

    [src/datasets/huggingface.ts:16-180]()
    [src/harness/run.ts:100-250]()
    [src/results/result-store.ts:20-60]()
```

Sources: [src/datasets/huggingface.ts:16-180](), [src/harness/run.ts:100-250](), [src/results/result-store.ts:20-60]()

## HuggingFace Dataset Loading

The harness primarily relies on HuggingFace for benchmark data. The `makeHfDatasetLayer` function provides a standardized way to stream rows from the HuggingFace `datasets` API.

- **Authentication**: Uses the `HF_TOKEN` environment variable for authorized requests [src/datasets/huggingface.ts:18-20]().
- **Pagination**: Implements `paginateHfRows` to handle large datasets by fetching chunks of rows sequentially [src/datasets/huggingface.ts:125-150]().
- **Transformation**: Each benchmark implementation defines a `recordToSample` function that maps raw HuggingFace JSON objects to the internal `Sample` type used by the harness [src/harness/core.ts:40-55]().

For detailed implementation details on pagination, retry logic, and schema validation, see [HuggingFace Dataset Loading](#6.1).

Sources: [src/datasets/huggingface.ts:18-20](), [src/datasets/huggingface.ts:125-150](), [src/harness/core.ts:40-55]()

## Result Storage and Parquet Output

Once a benchmark run completes, the data is handed off to a `ResultStore`. The harness defaults to writing results locally but supports cloud integration.

- **Parquet Serialization**: Results are stored in the Apache Parquet format using `hyparquet-writer` [package.json:47-47](). This provides a compact, columnar format suitable for analytical queries.
- **Schema Mapping**: The `parquet-schema.ts` file defines the mapping between TypeScript `RunResult` objects and Parquet columns, ensuring consistency across different benchmark types [src/results/parquet-schema.ts:1-100]().
- **Persistence Layers**:
    - **Local**: `makeLocalResultStore` saves files to the `bench-results/` directory [src/results/result-store.ts:50-80]().
    - **Cloud**: Integration points exist for uploading completed Parquet files to Google Cloud Storage (GCS) for centralized tracking [src/results/result-store.ts:85-110]().

For details on the Parquet schema, file naming conventions, and GCS configuration, see [Result Storage and Parquet Output](#6.2).

### Entity Mapping: Code to Logic

"System Entity Mapping"
```mermaid
classDiagram
    class DatasetLayer {
        <<Effect Layer>>
        makeHfDatasetLayer()
        paginateHfRows()
    }
    class ResultStore {
        <<Effect Tag>>
        logSample()
        saveResults()
    }
    class ParquetWriter {
        runResultToParquet()
        ParquetSchema
    }

    DatasetLayer ..> "src/datasets/huggingface.ts"
    ResultStore ..> "src/results/result-store.ts"
    ParquetWriter ..> "src/results/parquet.ts"
```

Sources: [src/results/result-store.ts:1-120](), [src/results/parquet.ts:1-50](), [package.json:46-47]()

---

# Page: HuggingFace Dataset Loading

# HuggingFace Dataset Loading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/benchmarks/deep-swe/dataset.ts](src/benchmarks/deep-swe/dataset.ts)
- [src/benchmarks/mmlu-pro-dataset.ts](src/benchmarks/mmlu-pro-dataset.ts)

</details>



The `src/datasets/huggingface.ts` module provides a standardized infrastructure for streaming benchmark data from the HuggingFace (HF) Datasets Server API. It leverages the Effect-TS ecosystem to handle pagination, schema validation, and retry logic, ensuring robust data ingestion for various benchmark suites.

## Overview and Data Flow

The HuggingFace loading pipeline transforms remote HF dataset rows into the internal `Sample` objects used by the harness. This process is primarily managed by the `makeHfDatasetLayer` function, which creates a `Dataset` service capable of streaming records.

### Implementation Flow

1.  **Configuration**: The benchmark provides an `HfDatasetConfig` specifying the repository, split, and a `recordToSample` transformation function.
2.  **Page Fetching**: `makeHfPageFetcher` creates a function that performs authenticated GET requests to the HF `/rows` endpoint.
3.  **Pagination**: `paginateHfRows` uses `Stream.paginateChunkEffect` to lazily fetch pages as the benchmark consumes samples.
4.  **Transformation**: Individual records are parsed via `HfRowsResponseSchema` and passed to the benchmark's `recordToSample` implementation.

### Natural Language to Code Entity Mapping

| Concept | Code Entity | File Path |
| :--- | :--- | :--- |
| Dataset Service | `Dataset` | [src/harness/dataset.ts:10-14]() |
| HF Configuration | `HfDatasetConfig` | [src/datasets/huggingface.ts:25-34]() |
| Row Schema | `HfRowsResponseSchema` | [src/datasets/huggingface.ts:11-23]() |
| Pagination Logic | `paginateHfRows` | [src/datasets/huggingface.ts:104-142]() |
| Network Layer | `HttpClient` | [src/datasets/huggingface.ts:47-47]() |

Sources: [src/datasets/huggingface.ts:1-142](), [src/harness/dataset.ts:10-14]()

## Key Components

### HfDatasetConfig
This interface defines the parameters required to locate and process a HuggingFace dataset.
*   `dataset`: The HF repository ID (e.g., `"TIGER-Lab/MMLU-Pro"`).
*   `config`: The dataset configuration name (often `"default"`).
*   `split`: The dataset split (e.g., `"test"`, `"validation"`).
*   `recordToSample`: A user-provided function that maps a raw JSON row to a `Sample`.
*   `hfToken`: Optional authentication token for private or gated datasets.

Sources: [src/datasets/huggingface.ts:25-34](), [src/benchmarks/mmlu-pro-dataset.ts:22-28]()

### makeHfPageFetcher
This function constructs the API request URL using the HF Datasets Server convention:
`https://datasets-server.huggingface.co/rows?dataset=${dataset}&config=${config}&split=${split}&offset=${offset}&length=${length}`.

It handles:
*   **Authentication**: Injects the `Authorization: Bearer ${hfToken}` header if a token is provided [src/datasets/huggingface.ts:63-65]().
*   **Retries**: Wraps the request in a retry schedule defined by `RetryConfig` [src/datasets/huggingface.ts:71-71]().
*   **Validation**: Parses the response body against `HfRowsResponseSchema` to ensure data integrity [src/datasets/huggingface.ts:74-74]().

Sources: [src/datasets/huggingface.ts:47-81]()

## Pagination and Streaming

The harness uses `Effect.Stream` to avoid loading entire datasets into memory. The `paginateHfRows` function manages the state of the current offset and yields chunks of `Sample` objects.

### Pagination Sequence

Title: HuggingFace Pagination Logic
```mermaid
sequenceDiagram
    participant S as Stream (paginateHfRows)
    participant F as Page Fetcher (makeHfPageFetcher)
    participant HF as HuggingFace API

    S->>F: Request Page (offset=0, length=100)
    F->>HF: GET /rows?offset=0&length=100
    HF-->>F: JSON (rows[], features[])
    F-->>S: Chunk<Sample>
    S->>S: Apply recordToSample()
    Note over S: Yield Samples to Runner
    S->>F: Request Next Page (offset=100)
```
Sources: [src/datasets/huggingface.ts:104-142]()

## Benchmark Implementation Example: MMLU-Pro

Benchmarks like MMLU-Pro utilize these utilities but often require complex setups, such as fetching few-shot examples from a `validation` split before streaming the `test` split.

### Data Flow in MMLU-Pro
1.  **Validation Fetch**: Calls `fetchValidationPage` to grab the first 100 rows [src/benchmarks/mmlu-pro-dataset.ts:125-126]().
2.  **Example Collection**: Groups these rows by category using `collectCotExamples` [src/benchmarks/mmlu-pro-dataset.ts:71-83]().
3.  **Stream Construction**: Returns a stream that paginates the `test` split, passing the collected `examplesByCategory` into the `recordToSample` closure [src/benchmarks/mmlu-pro-dataset.ts:140-149]().

Title: MMLU-Pro Dataset Construction
```mermaid
graph TD
    subgraph "HF_Loading_Logic"
        A["makeHfPageFetcher(validation)"] --> B["fetchValidationPage"]
        C["makeHfPageFetcher(test)"] --> D["fetchTestPage"]
    end

    subgraph "MMLU_Pro_Logic"
        B --> E["collectCotExamples"]
        E --> F["examplesByCategory Map"]
        F --> G["paginateHfRows"]
        D --> G
        G --> H["recordToSample(row, examples)"]
    end

    H --> I["Sample Object"]
```
Sources: [src/benchmarks/mmlu-pro-dataset.ts:103-155]()

## Authentication and Environment

The module respects the `HF_TOKEN` environment variable. If provided during the creation of the dataset layer, it is included in all outgoing requests to the HuggingFace Datasets Server. This is critical for accessing datasets that are not public or require agreement to terms of use.

Sources: [src/datasets/huggingface.ts:31-31](), [src/datasets/huggingface.ts:63-65]()

---

# Page: Result Storage and Parquet Output

# Result Storage and Parquet Output

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)

</details>



The `src/results/` module provides the persistence layer for benchmark executions. It transforms in-memory `RunResult` objects into standardized Parquet files, allowing for efficient analytical querying and long-term storage of benchmark performance data. The system supports both local filesystem storage and remote Google Cloud Storage (GCS) integration.

### Core Data Flow

The following diagram illustrates how raw benchmark data flows from the `runBenchmark` loop into the persistent storage layer.

**Data Persistence Pipeline**
```mermaid
graph TD
    subgraph "Harness Space"
        A["runBenchmark (src/harness/run.ts)"] -- "returns" --> B["RunResult (src/harness/run.ts)"]
    end

    subgraph "Result Storage Module"
        B -- "passed to" --> C["ResultStore.save (src/results/result-store.ts)"]
        C -- "invokes" --> D["runResultToParquet (src/results/parquet.ts)"]
        D -- "uses schema" --> E["ParquetSchema (src/results/parquet-schema.ts)"]
        E -- "produces" --> F["Uint8Array (Parquet Binary)"]
    end

    subgraph "Persistence Drivers"
        F -- "write" --> G["Local FS (bench-results/*.parquet)"]
        F -- "upload" --> H["Google Cloud Storage"]
    end
    
    C -- "calls" --> G
    C -- "calls" --> H
```
**Sources:** [src/harness/run.ts:153-203](), [src/results/result-store.ts:18-42](), [src/results/parquet.ts:16-28]()

---

### The ResultStore Effect Tag

The `ResultStore` is an Effect Tag (service definition) that abstracts the destination of the benchmark results. This allows the harness to operate without knowledge of whether it is writing to a local disk or a cloud bucket.

| Property | Type | Description |
| :--- | :--- | :--- |
| `save` | `(result: RunResult) => Effect<string, ResultStoreError, never>` | Serializes and persists a full benchmark run. Returns the path/URI of the saved file. |
| `list` | `() => Effect<string[], ResultStoreError, never>` | Lists available result files (primarily for resuming or reporting). |
| `load` | `(id: string) => Effect<RunResult, ResultStoreError, never>` | Retrieves a previously saved run by its identifier. |

**Sources:** [src/results/result-store.ts:18-28]()

---

### Local Storage Implementation

The `makeLocalResultStore` function provides the default implementation used by the CLI. It targets a local directory (defaulting to `bench-results/`) and uses the `hyparquet-writer` library to generate the files.

- **File Naming**: Results are saved using the pattern `bench-results/{benchmarkId}-{timestamp}.parquet`.
- **Directory Management**: It ensures the output directory exists before attempting to write.
- **Serialization**: It utilizes `runResultToParquet` to convert the `RunResult` object into a binary buffer.

**Sources:** [src/results/result-store.ts:44-78](), [src/results/parquet.ts:16-28]()

---

### Parquet Schema and Serialization

The harness uses a flat schema for Parquet output to ensure compatibility with data warehouse tools like BigQuery or DuckDB. The schema is defined in `src/results/parquet-schema.ts`.

#### Column Definitions
The `runResultToParquet` function maps `SampleScore` objects into the following Parquet columns:

| Column Name | Data Type | Source Field |
| :--- | :--- | :--- |
| `run_id` | String | `RunResult.id` |
| `benchmark_id` | String | `RunResult.benchmarkId` |
| `sample_id` | String | `SampleScore.sample.id` |
| `model` | String | `RunResult.config.model` |
| `score` | Double | `SampleScore.score.value` |
| `is_correct` | Boolean | Derived from `SampleScore.score.value` |
| `input_tokens` | Int64 | `SampleScore.usage.inputTokens` |
| `output_tokens` | Int64 | `SampleScore.usage.outputTokens` |
| `metadata` | JSON/String | `SampleScore.sample.metadata` |
| `error` | String | `SampleScore.error` (if present) |

**Sources:** [src/results/parquet-schema.ts:5-80](), [src/results/parquet.ts:30-110]()

#### Implementation Mapping
This diagram maps the `RunResult` interface properties to the specific logic in `parquet.ts`.

**Code Entity Mapping: RunResult to Parquet**
```mermaid
classDiagram
    class "RunResult (src/harness/run.ts)" {
        +id: string
        +benchmarkId: string
        +scores: SampleScore[]
        +metrics: AggregateMetrics
    }
    class "parquet.ts Logic" {
        +runResultToParquet()
        +sampleToRow()
    }
    class "Parquet Columns" {
        +benchmark_id
        +sample_id
        +score_value
        +total_tokens
    }
    "RunResult (src/harness/run.ts)" --> "parquet.ts Logic" : Input
    "parquet.ts Logic" --> "Parquet Columns" : Maps fields
```
**Sources:** [src/harness/run.ts:50-65](), [src/results/parquet.ts:30-60]()

---

### GCS Integration

For remote storage, the module includes a GCS integration path. This is typically activated in CI/CD environments or large-scale evaluation runs where results must be centralized.

- **Client**: Uses `@google-cloud/storage` [package.json:39-39]().
- **Retry Logic**: Integrated with `GcsRetryObserver` to handle transient network failures during large uploads [src/internal/gcs-retry-observer.ts:1-20]().
- **Configuration**: Driven by environment variables for bucket name and service account credentials.

---

### CLI Wiring

The CLI wires the `ResultStore` into the Effect runtime during the benchmark execution setup.

1. **Initialization**: The CLI checks for the `--artifact-dir` flag (or uses the default).
2. **Layer Injection**: It creates a `ResultStore` layer using `makeLocalResultStore`.
3. **Execution**: After `runBenchmark` completes, the CLI calls `ResultStore.save(result)`.
4. **Output**: The CLI logs the final path of the generated `.parquet` file to `stdout`.

**Sources:** [src/cli/index.ts:110-145](), [src/runner/run-by-id.ts:45-60]()

---

# Page: Judge Subsystem

# Judge Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/benchmarks/draco/criteria.ts](src/benchmarks/draco/criteria.ts)
- [src/benchmarks/draco/parse-verdict.ts](src/benchmarks/draco/parse-verdict.ts)
- [src/benchmarks/draco/scorer-draco.ts](src/benchmarks/draco/scorer-draco.ts)

</details>



The **Judge Subsystem** provides a standardized infrastructure for "LLM-as-a-judge" evaluations. It allows benchmarks to programmatically invoke a secondary model (the judge) to evaluate the outputs of a primary model (the solver). This subsystem handles structured output parsing, retry logic, and integration with the benchmark execution loop.

## Overview and Implementation

The core of the subsystem is the `judgeCall` function, which wraps a model call with specific evaluation logic. It is primarily used by complex benchmarks like **Draco** to verify model artifacts against multi-stage criteria.

### Key Data Structures

The subsystem relies on several key types to define how a judge should behave and how its output should be processed.

| Entity | Description | Location |
| :--- | :--- | :--- |
| `JudgeConfig` | Configuration for the judge model, including temperature, reasoning effort, and timeouts. | [src/judge/types.ts:1-10]() |
| `JudgeCallSpec` | Defines the expected output format (often a JSON schema) and functions to parse the result or handle failures. | [src/judge/types.ts:12-25]() |
| `ParsedVerdict` | A tuple containing a `VerdictValue` (Met/Unmet) and a string justification. | [src/benchmarks/draco/parse-verdict.ts:6-9]() |

### Data Flow: Verdict Evaluation

The following diagram illustrates how a model's completion is passed to the Judge Subsystem to produce a final score.

**Judge Evaluation Pipeline**
```mermaid
graph TD
    subgraph "Execution Space"
        A["TaskState (Model Output)"] --> B["judgeCall()"]
    end

    subgraph "Judge Subsystem (src/judge/)"
        B --> C["JudgeConfig"]
        B --> D["JudgeCallSpec"]
        C --> E["OpenRouterModel.generate()"]
        E --> F["Raw Text Response"]
        F --> G["parseVerdict()"]
    end

    subgraph "Verdict Space"
        G --> H["ParsedVerdict"]
        H --> I["VerdictValue (Met/Unmet)"]
        H --> J["Justification String"]
    end

    I --> K["Scorer (e.g., dracoScorer)"]
    K --> L["ScoreValue (Correct/Incorrect)"]
```
Sources: [src/judge/types.ts:1-25](), [src/benchmarks/draco/parse-verdict.ts:6-30](), [src/benchmarks/draco/scorer-draco.ts:13-72]()

---

## Judge Configuration and Execution

The `judgeCall` function is the primary entry point for evaluation. It takes a `JudgeConfig` and a `JudgeCallSpec` to perform the request.

### JudgeConfig Parameters
- **judgeModel**: The model ID used for judging (e.g., `gpt-4o`).
- **temperature**: Controls the randomness of the judge's evaluation.
- **reasoningEffort**: For models supporting reasoning tokens, defines the depth of thought.
- **timeoutMs**: The maximum time allowed for the judge to respond.
- **retry**: Retry strategy for failed judge calls.

### JudgeCallSpec and JSON Schema
The `JudgeCallSpec` often includes a JSON schema to ensure the judge returns structured data. For example, Draco uses this to ensure the judge provides both a binary verdict and a justification.

The `parseSingleVerdict` function in `src/benchmarks/draco/parse-verdict.ts` demonstrates how raw judge content is safely parsed:
1. It attempts to parse the content as JSON using `Either.try(() => JSON.parse(content))` [src/benchmarks/draco/parse-verdict.ts:12-12]().
2. It validates the object structure, ensuring the `verdict` key matches `VerdictValue.Met` or `VerdictValue.Unmet` [src/benchmarks/draco/parse-verdict.ts:20-23]().
3. It extracts the `justification` as a string [src/benchmarks/draco/parse-verdict.ts:24-28]().

Sources: [src/benchmarks/draco/parse-verdict.ts:11-30](), [src/judge/types.ts:1-25]()

---

## Use Case: Draco Benchmark

The Draco benchmark is the primary consumer of the Judge Subsystem. It uses a panel of judges to evaluate model outputs against a set of hierarchical criteria.

### Criteria Extraction
Draco extracts evaluation criteria from the sample metadata using `extractCriteria` [src/benchmarks/draco/criteria.ts:5-5](). It walks through sections and subsections to find `requirement` strings and their associated `weight` [src/benchmarks/draco/criteria.ts:22-57]().

### Scoring Logic (`dracoScorer`)
The `dracoScorer` function implements the `Scorer` interface for Draco. It performs the following steps:
1. **Metadata Retrieval**: Reads `criteria` and existing `verdicts` from the `TaskState` [src/benchmarks/draco/scorer-draco.ts:18-25]().
2. **Aggregation**: Calls `aggregateTaskScores` to calculate a `meanNormalized` score based on judge verdicts and criteria weights [src/benchmarks/draco/scorer-draco.ts:27-43]().
3. **Verdict Mapping**: If the `meanNormalized` score is $\ge 50$, the sample is marked as `ScoreValue.Correct` [src/benchmarks/draco/scorer-draco.ts:51-54]().
4. **Cost Tracking**: It calculates the `totalCost` by summing `generationCost` and `judgingCost` [src/benchmarks/draco/scorer-draco.ts:44-49]().

**Draco Scoring Entity Mapping**
```mermaid
graph LR
    subgraph "Code Entities (src/benchmarks/draco/)"
        CR["Criterion (interface)"]
        PV["ParsedVerdict (type)"]
        AS["aggregateTaskScores (fn)"]
        DS["dracoScorer (fn)"]
    end

    subgraph "Natural Language / Concepts"
        R["Requirement"] -- "maps to" --> CR
        J["Judge Justification"] -- "maps to" --> PV
        W["Weighted Average"] -- "calculated by" --> AS
        V["Final Verdict"] -- "output by" --> DS
    end

    CR --> AS
    PV --> AS
    AS --> DS
```
Sources: [src/benchmarks/draco/criteria.ts:5-58](), [src/benchmarks/draco/scorer-draco.ts:13-72](), [src/benchmarks/draco/parse-verdict.ts:6-9]()

### Handling Judge Failures
If a judge call fails or produces unparseable output, the `JudgeCallSpec` provides a `parseFailureFallback`. In Draco, this ensures that the benchmark can continue even if individual judge runs fail, marking those specific runs as failed in the `fullScore` explanation [src/benchmarks/draco/scorer-draco.ts:61-61]().

---

# Page: Internal Utilities and Infrastructure

# Internal Utilities and Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)

</details>



The `src/internal/` directory contains the foundational modules that support the OpenRouter Benchmark Harness. These utilities provide a standardized way to handle logging, functional error management, type safety, and external infrastructure integrations like Google Cloud Storage (GCS). By centralizing these concerns, the harness maintains a consistent execution environment across diverse benchmark implementations.

## Infrastructure Overview

The internal infrastructure is built primarily on top of the **Effect-TS** ecosystem, which provides the functional foundation for dependency injection, error tracking, and asynchronous flow control.

### System Architecture: Infrastructure Layer

The following diagram illustrates how internal utilities bridge the gap between the core benchmark logic and external environments.

```mermaid
graph TD
    subgraph "Core Harness Space"
        [Harness_Run_Loop] --> [Effect_Runtime]
        [Benchmark_Logic] --> [Internal_Helpers]
    end

    subgraph "Internal Infrastructure (src/internal/)"
        [Effect_Runtime] --> [ManagedRuntime_Singleton]
        [ManagedRuntime_Singleton] --> [Harness_Logger]
        [Internal_Helpers] --> [Either_Wrappers]
        [Internal_Helpers] --> [Zod_Parsers]
        [Internal_Helpers] --> [GCS_Client]
    end

    subgraph "External Environment"
        [Harness_Logger] --> [GCP_Cloud_Logging]
        [GCS_Client] --> [Google_Cloud_Storage]
        [ManagedRuntime_Singleton] --> [Environment_Variables]
    end

    style [ManagedRuntime_Singleton] stroke-dasharray: 5 5
```
**Sources:** [src/internal/log.ts:1-50](), [src/internal/effect-logger.ts:1-40](), [src/internal/gcs.ts:1-20]()

## Logging and Effect Runtime

The harness uses a custom logging implementation that integrates `Effect.Logger` with Google Cloud Platform (GCP) severity levels. This ensures that logs produced during benchmark execution are structured correctly for cloud observability while remaining readable in local terminal environments.

Key components include:
*   **`harnessEffectLogger`**: Maps Effect log levels to GCP-compatible severity strings (e.g., `DEFAULT`, `INFO`, `ERROR`).
*   **`ManagedRuntime`**: A singleton pattern used to provide a consistent Effect runtime across different entry points (CLI, tests, and workers).
*   **Environment Control**: Logging behavior is governed by the `LOG_LEVEL` environment variable.

For details, see [Logging and Effect Runtime](#8.1).

**Sources:** [src/internal/effect-logger.ts:11-35](), [src/internal/log.ts:32-48]()

## Internal Helpers and Functional Primitives

To ensure type safety and robust error handling, the harness utilizes several internal utility modules that wrap common TypeScript and Zod patterns.

| Utility Type | Code Entity | Purpose |
| :--- | :--- | :--- |
| **Error Handling** | `Either` | Functional wrapper for operations that can fail without throwing exceptions. |
| **Type Guards** | `isRecord`, `isMember` | Safe runtime checks for object structures and enum memberships. |
| **Schema Validation** | `parseSchema` | A wrapper around Zod that integrates with the harness's internal error types. |
| **Shared Errors** | `HarnessError` | Base classes for domain-specific errors like `GcsError` or `SchemaError`. |

The following diagram shows the relationship between data validation and the internal helper types:

```mermaid
graph LR
    [External_Data] -- "Raw Input" --> [parseSchema]
    [parseSchema] -- "Success" --> [Validated_Type]
    [parseSchema] -- "Failure" --> [SchemaError]
    
    [Validated_Type] -- "Logic" --> [Either_Right]
    [SchemaError] -- "Logic" --> [Either_Left]
    
    subgraph "src/internal/zod.ts"
        [parseSchema]
    end
    subgraph "src/internal/either.ts"
        [Either_Right]
        [Either_Left]
    end
```

For details, see [Internal Helpers (Either, Guards, Zod, Enums)](#8.2).

**Sources:** [src/internal/either.ts:1-15](), [src/internal/guards.ts:1-25](), [src/internal/zod.ts:1-20](), [src/internal/errors.ts:1-30]()

## Google Cloud Storage (GCS) Integration

For large-scale benchmark runs, the harness supports remote result persistence and artifact storage via Google Cloud Storage. The `src/internal/gcs.ts` module provides a thin Effect-based wrapper around the `@google-cloud/storage` SDK.

*   **`GcsClient`**: An Effect Tag used to interact with GCS buckets.
*   **`GcsRetryObserver`**: Specifically handles retries for GCS operations, ensuring that network blips do not cause benchmark data loss.

**Sources:** [src/internal/gcs.ts:1-40](), [src/internal/gcs-retry-observer.ts:1-25]()

---

## Child Pages
*   [Logging and Effect Runtime](#8.1)
*   [Internal Helpers (Either, Guards, Zod, Enums)](#8.2)

---

# Page: Logging and Effect Runtime

# Logging and Effect Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)

</details>



This section details the infrastructure supporting the benchmark harness's execution environment and observability. The harness utilizes [Effect](https://effect.website/) for its runtime and dependency injection, coupled with a specialized logging system designed for compatibility with Google Cloud Platform (GCP) and local development.

## Effect Runtime Management

The benchmark harness centralizes its Effect execution through a `ManagedRuntime`. This pattern allows the CLI and various entry points to execute Effect workflows while sharing a common set of infrastructure layers, such as logging and configuration.

### runHarnessPromise and runHarnessSync

The harness provides two primary entry points for executing Effect programs:
*   `runHarnessPromise`: Used for asynchronous operations, returning a standard JavaScript `Promise`.
*   `runHarnessSync`: Used for synchronous operations where immediate execution is required.

These functions are powered by a `ManagedRuntime` singleton that incorporates the `harnessLoggerLayer` [src/internal/log.ts:25-29]().

### ManagedRuntime Architecture

The runtime is constructed by combining the default Effect `Runtime` with the application-specific logger layer.

| Entity | Role | Location |
| :--- | :--- | :--- |
| `harnessRuntime` | The singleton `ManagedRuntime` instance used across the app. | [src/internal/log.ts:25-25]() |
| `runHarnessPromise` | Executes an Effect and returns a `Promise`. | [src/internal/log.ts:27-27]() |
| `runHarnessSync` | Executes an Effect synchronously. | [src/internal/log.ts:29-29]() |
| `makeHarnessLoggerLayer` | Factory for creating the logging layer. | [src/internal/log.ts:16-16]() |

**Sources:** [src/internal/log.ts:16-30]()

## Logging System

The logging system is built on top of `Effect.Logger`. It is designed to handle structured logging with specific support for GCP severity levels and environment-based log filtering.

### Severity Mapping

The harness maps Effect's internal `LogLevel` to GCP-compatible severity strings. This ensures that when logs are ingested into Google Cloud Logging, they are correctly categorized.

| Effect LogLevel | GCP Severity |
| :--- | :--- |
| `All` | `DEBUG` |
| `Fatal` | `CRITICAL` |
| `Error` | `ERROR` |
| `Warning` | `WARNING` |
| `Info` | `INFO` |
| `Debug` | `DEBUG` |
| `Trace` | `DEBUG` |

**Sources:** [src/internal/effect-logger.ts:8-19]()

### Log Output Format

The `harnessEffectLogger` produces a JSON-structured output (or a simple string in non-production environments) that includes:
1.  **Timestamp**: The ISO string of the log event.
2.  **Severity**: The mapped GCP severity level.
3.  **Message**: The primary log message.
4.  **Metadata**: Any additional context provided via `Effect.annotateLogs`.

**Sources:** [src/internal/effect-logger.ts:21-42]()

### Environment Configuration

The logging behavior is controlled via the `LOG_LEVEL` environment variable.
*   The `makeHarnessLoggerLayer` function reads the `LOG_LEVEL` from the environment [src/internal/log.ts:17-18]().
*   It defaults to `Info` if no variable is provided.
*   The layer is constructed by combining `Logger.replace` (to swap the default logger with `harnessEffectLogger`) and `Logger.minimumLogLevel` [src/internal/log.ts:19-22]().

**Sources:** [src/internal/log.ts:16-23]()

## Data Flow: From Effect to Console

The following diagram illustrates how a log message travels from an Effect-based benchmark component through the runtime and out to the system console.

**Log Execution Flow**
```mermaid
graph TD
    subgraph "Effect Program Space"
        A["Effect.logInfo('Starting Benchmark')"] --> B["Effect.annotateLogs('benchmarkId', 'gpqa')"]
    end

    subgraph "Runtime Entity Space (src/internal/log.ts)"
        B --> C["runHarnessPromise"]
        C --> D["harnessRuntime (ManagedRuntime)"]
    end

    subgraph "Logging Logic (src/internal/effect-logger.ts)"
        D --> E["harnessEffectLogger"]
        E --> F["GCP Severity Mapping"]
        F --> G["JSON/String Formatter"]
    end

    G --> H["process.stdout / console.log"]
```
**Sources:** [src/internal/log.ts:16-30](), [src/internal/effect-logger.ts:21-45]()

## Code Entity Relationships

The relationship between the runtime configuration and the logging implementation is defined by the interaction between `log.ts` and `effect-logger.ts`.

**Entity Mapping**
```mermaid
classDiagram
    class "ManagedRuntime" {
        +runPromise(effect)
        +runSync(effect)
    }
    class "harnessLoggerLayer" {
        <<Layer>>
        +minimumLogLevel
        +harnessEffectLogger
    }
    class "harnessEffectLogger" {
        <<Logger>>
        +log(options)
    }
    class "LogLevelMapping" {
        +Effect.LogLevel -> GCP Severity
    }

    "ManagedRuntime" *-- "harnessLoggerLayer" : uses [src/internal/log.ts:25]
    "harnessLoggerLayer" o-- "harnessEffectLogger" : replaces default [src/internal/log.ts:20]
    "harnessEffectLogger" ..> "LogLevelMapping" : applies [src/internal/effect-logger.ts:25]
```
**Sources:** [src/internal/log.ts:16-30](), [src/internal/effect-logger.ts:1-45]()

## Implementation Details

### harnessEffectLogger
The core logger implementation is a custom `Logger` defined in `src/internal/effect-logger.ts`. It extracts the log level, message, and annotations from the Effect context. If the message is a string, it formats it directly; otherwise, it utilizes a structured format [src/internal/effect-logger.ts:21-42]().

### makeHarnessLoggerLayer
This function facilitates dependency injection. It checks the `process.env.LOG_LEVEL`, parses it into an Effect `LogLevel`, and returns a `Layer` that configures the application's logging behavior [src/internal/log.ts:16-23]().

**Sources:** [src/internal/log.ts:16-23](), [src/internal/effect-logger.ts:21-45]()

---

# Page: Internal Helpers (Either, Guards, Zod, Enums)

# Internal Helpers (Either, Guards, Zod, Enums)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)

</details>



The `src/internal/` directory contains foundational utilities that standardize error handling, type safety, and data validation across the OpenRouter Benchmark Harness. These helpers bridge the gap between raw TypeScript types and the domain-specific requirements of LLM benchmarking.

## Functional Error Handling (Either)

The harness uses a custom `Either` type to handle operations that can fail without throwing exceptions. This is particularly useful for result processing and data transformation where a failure in one sample should not crash the entire benchmark run.

### Implementation and Usage
The `Either` implementation provides a standard `Left` (error) and `Right` (success) structure. It includes a `map` function to transform successful values while preserving error states.

| Function | Purpose |
| :--- | :--- |
| `left(value)` | Creates a failure container. |
| `right(value)` | Creates a success container. |
| `map(either, fn)` | Applies a function to the value if it is a `Right`, otherwise returns the `Left` as-is. |

**Data Flow: Result Transformation**
This diagram shows how `Either` is used to safely transform data.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["Raw Input Data"]
        Success["Successful Result"]
        Failure["Error Message"]
    end

    subgraph "Code Entity Space"
        direction LR
        Raw["Raw Data"] --> Either["Either<E, A>"]
        Either -- "isLeft === true" --> L["Left<E>"]
        Either -- "isLeft === false" --> R["Right<A>"]
        R --> Map["map()"]
        Map --> NewR["Right<B>"]
    end
    
    Input -.-> Raw
    Success -.-> NewR
    Failure -.-> L
```

Sources: [src/internal/either.ts:1-29]()

## Type Guards and Utility Types

The `src/internal/guards.ts` module provides runtime checks and TypeScript utility types to ensure type safety when dealing with dynamic data (like JSON responses or environment variables).

### Key Guards and Types
*   **`isRecord(value)`**: A type guard that verifies if an unknown value is a non-null object. This is used extensively when parsing API responses before passing them to Zod schemas [src/internal/guards.ts:1-3]().
*   **`isMember(value, array)`**: Checks if a value exists within a read-only array and narrows the type to the array's elements [src/internal/guards.ts:5-7]().
*   **`ValueOf<T>`**: A utility type that extracts the union of values from a constant object [src/internal/guards.ts:9-9]().

Sources: [src/internal/guards.ts:1-9]()

## Zod Schema Validation

While the project uses Zod for schema definition, `src/internal/zod.ts` provides a wrapper to standardize how schemas are parsed and how errors are reported.

### `parseSchema`
The `parseSchema` function takes a Zod schema and an input, returning a typed result or throwing a structured error. It is the primary mechanism for validating:
1.  **Benchmark Configurations**: Validating CLI flags against `BenchmarkRunConfig` [src/benchmarks/benchmark-config.ts:1-125]().
2.  **Dataset Rows**: Ensuring HuggingFace data matches expected formats [src/datasets/huggingface.ts:31-36]().
3.  **Agentic Schemas**: Validating tool calls and environment responses in benchmarks like Deep-SWE [src/benchmarks/deep-swe/schema.ts:1-50]().

Sources: [src/internal/zod.ts:1-7]()

## Shared Enums and Constants

Internal enums define standardized options for the harness infrastructure, particularly for provider interactions.

### ProviderSort
The `ProviderSort` enum defines how OpenRouter should prioritize models/endpoints during a benchmark run.

| Enum Value | Description |
| :--- | :--- |
| `PriceAsc` | Prioritizes the cheapest available provider. |
| `LatencyDesc` | Prioritizes providers with lower latency. |
| `ThroughputDesc` | Prioritizes providers with higher throughput. |

Sources: [src/internal/enums.ts:1-5]()

## Shared Error Types

The `src/internal/errors.ts` module defines the base error classes used throughout the Effect-based runtime. By using class-based errors, the harness can use `Effect.catchTag` to handle specific failure modes (like network timeouts vs. model logic errors).

**System Mapping: Error Handling**
This diagram maps high-level failure scenarios to the internal error classes.

```mermaid
graph LR
    subgraph "System Scenarios"
        API_FAIL["OpenRouter API Timeout"]
        VAL_FAIL["Invalid Config Flag"]
        HF_FAIL["HuggingFace Download Error"]
    end

    subgraph "Internal Error Classes"
        ModelError["ModelError (src/harness/model.ts)"]
        DatasetError["DatasetError (src/datasets/huggingface.ts)"]
        ConfigError["ZodError / ValidationError"]
    end

    API_FAIL --> ModelError
    VAL_FAIL --> ConfigError
    HF_FAIL --> DatasetError
```

Sources: [src/internal/errors.ts:1-10](), [src/harness/model.ts:25-35]()

## Integration in the Harness

These helpers are utilized by the `ManagedRuntime` and various benchmark layers to maintain a clean separation between "business logic" (benchmark scoring) and "infrastructure" (parsing, logging, and error propagation).

*   **Logging**: `src/internal/log.ts` and `src/internal/effect-logger.ts` use these helpers to format error metadata before sending it to the GCP-compatible logger [src/internal/effect-logger.ts:13-35]().
*   **Retry Logic**: The `GcsRetryObserver` uses internal guards to determine if a storage operation should be retried [src/internal/gcs-retry-observer.ts:8-25]().

Sources: [src/internal/log.ts:1-20](), [src/internal/effect-logger.ts:1-50](), [src/internal/gcs-retry-observer.ts:1-30]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/benchmarks/deep-swe/dataset.test.ts](src/benchmarks/deep-swe/dataset.test.ts)
- [src/benchmarks/deep-swe/scorer.test.ts](src/benchmarks/deep-swe/scorer.test.ts)
- [src/benchmarks/deep-swe/solver.test.ts](src/benchmarks/deep-swe/solver.test.ts)
- [src/benchmarks/draco/benchmark.test.ts](src/benchmarks/draco/benchmark.test.ts)
- [src/benchmarks/registry.test.ts](src/benchmarks/registry.test.ts)

</details>



The benchmark-harness utilizes the **Bun test runner** for its unit and integration testing suite. The infrastructure is designed to test the three pillars of any benchmark implementation—**Datasets**, **Solvers**, and **Scorers**—while providing robust utilities to mock network activity, simulate model responses, and verify agentic behavior in sandboxed environments.

## Core Test Runner

The project leverages `bun:test` as its primary testing framework. Tests are co-located with the source code (e.g., `src/benchmarks/deep-swe/solver.test.ts`) or located in the `test/` directory for global infrastructure tests.

- **Bun Test Runner**: Provides high-speed execution and built-in support for TypeScript and JSX.
- **Effect Integration**: Since the harness is built on `Effect-TS`, tests frequently use `runPromise` or `runSync` to execute the logic under test within a controlled environment [src/benchmarks/deep-swe/scorer.test.ts:3-7]().

## Test Helpers and Fixtures

The `test/helpers/` directory contains essential utilities for isolating tests from external dependencies and side effects.

| Helper | Purpose |
| :--- | :--- |
| `blockNetwork` | Stubs `globalThis.fetch` to ensure no real network requests are made during tests [src/benchmarks/registry.test.ts:3-3](). |
| `noopProgressLayer` | A NOOP implementation of the `ProgressReporter` and `CheckpointStore` tags, preventing console noise and disk I/O during unit tests [src/benchmarks/deep-swe/solver.test.ts:15-18](). |
| `fetchSequence` | (Details in child page) Mocks a sequence of HTTP responses, useful for testing SSE (Server-Sent Events) and JSON API interactions. |
| `exitAsserts` | (Details in child page) Utilities for asserting that the CLI or specific processes exit with expected codes. |

For details, see [Test Helpers and Fixtures](#9.1).

## Benchmark Testing Patterns

Testing a benchmark typically involves verifying the "Triad" of Dataset, Solver, and Scorer.

### Dataset Tests
These tests ensure that raw data (from HuggingFace or local files) is correctly transformed into the `Sample` schema. They often involve creating temporary file structures to simulate local datasets [src/benchmarks/deep-swe/dataset.test.ts:45-64]().
- **Focus**: Task ID listing, metadata extraction, and sample input formatting [src/benchmarks/deep-swe/dataset.test.ts:71-84]().

### Solver Tests
Solver tests are the most complex as they often require mocking LLM providers and execution sandboxes.
- **Mocking Models**: Tests use `layerSucceed` to provide a scripted `ResponsesModel` or `OpenRouterModel` that returns pre-defined tool calls or text [src/benchmarks/deep-swe/solver.test.ts:117-123]().
- **Mocking Sandboxes**: For agentic benchmarks like Deep-SWE, a `makeFakeSandboxLayer` is used to intercept shell commands and file uploads, allowing assertions on the agent's trajectory [src/benchmarks/deep-swe/solver.test.ts:89-115]().

### Scorer Tests
Scorer tests verify that the `TaskState` (the result of a Solver's work) is correctly evaluated against a `Target`.
- **Focus**: Correctness of `ScoreValue` (Correct/Incorrect), extraction of explanations, and handling of malformed metadata [src/benchmarks/deep-swe/scorer.test.ts:29-53]().

### Registry and Config Tests
The `registry.test.ts` file ensures that all benchmarks are correctly registered with the system, have valid default configurations, and that the `BenchmarkRunConfigSchema` correctly parses and defaults various flags [src/benchmarks/registry.test.ts:20-28]().

## Code to Infrastructure Mapping

The following diagram bridges the high-level testing concepts to the specific code entities and files used to implement them.

**Testing Entity Association**
```mermaid
graph TD
    subgraph "Test Runner Space"
        BUN["Bun Test Runner"]
    end

    subgraph "Code Entity Space"
        direction LR
        HELP["test/helpers/"]
        FIX["test/fixtures/"]
        REG["src/benchmarks/registry.test.ts"]
        
        subgraph "Benchmark Unit Tests"
            DT["dataset.test.ts"]
            SL["solver.test.ts"]
            SC["scorer.test.ts"]
        end
    end

    BUN --> DT
    BUN --> SL
    BUN --> SC
    
    DT --> HELP
    SL --> HELP
    SL --> FIX
    
    REG --> |"Validates"| B_META["BenchmarkMeta"]
    REG --> |"Validates"| B_REG["Benchmark Registry"]
```
Sources: [src/benchmarks/deep-swe/solver.test.ts:1-30](), [src/benchmarks/registry.test.ts:1-13]()

## Development Toolchain

The project maintains high code quality through a modern toolchain centered around Bun and Oxlint.

- **Linting**: Managed via `oxlint.config.ts`, utilizing the `ultracite/oxlint/core` preset.
- **Formatting**: Handled by `oxfmt.config.ts`.
- **Build Pipeline**: Uses `@effect/tsgo` for building the TypeScript project.

For details, see [Tooling: Linting, Formatting, and Build](#9.2).

**Tooling Integration**
```mermaid
graph LR
    subgraph "CLI Entry"
        BUN_BIN["bun run bench"]
    end

    subgraph "Quality & Build"
        OXLINT["oxlint.config.ts"]
        OXFMT["oxfmt.config.ts"]
        TSGO["@effect/tsgo"]
    end

    subgraph "Runtime"
        EFF_RT["ManagedRuntime"]
        BUN_RT["Bun Runtime"]
    end

    BUN_BIN --> BUN_RT
    BUN_RT --> EFF_RT
    OXLINT --> BUN_RT
    OXFMT --> BUN_RT
    TSGO --> BUN_RT
```
Sources: [src/benchmarks/registry.test.ts:7-13](), [src/benchmarks/deep-swe/solver.test.ts:6-14]()

---

### Child Pages
- [Test Helpers and Fixtures](#9.1) — Detailed documentation on network blocking, sequence mocking, and SSE fixtures.
- [Tooling: Linting, Formatting, and Build](#9.2) — Configuration details for oxlint, oxfmt, and the Bun-based build pipeline.

---

# Page: Test Helpers and Fixtures

# Test Helpers and Fixtures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/benchmarks/deep-swe/dataset.test.ts](src/benchmarks/deep-swe/dataset.test.ts)
- [src/benchmarks/deep-swe/solver.test.ts](src/benchmarks/deep-swe/solver.test.ts)

</details>



This page details the testing infrastructure used to validate the OpenRouter Benchmark Harness. The harness relies on a robust suite of helpers to simulate network activity, mock provider responses, and provide no-op implementations of core Effect layers.

## Overview

The testing infrastructure is primarily located in the `test/` directory. It is designed to support unit and integration tests for datasets, solvers, and scorers without requiring live API keys or network access.

Key components include:
- **Network Stubbing**: Utilities to intercept and mock `globalThis.fetch`.
- **Effect Layer Mocks**: No-op implementations of progress reporting and checkpointing.
- **Fixtures**: Static JSON and SSE (Server-Sent Events) data used to simulate model outputs.

Sources: `test/helpers/` [], `test/fixtures/` []

## Core Test Helpers

### Network Mocking
The harness provides two primary ways to handle network requests during tests:

1.  **`blockNetwork`**: A safety utility that stubs `globalThis.fetch` to throw an error if any code attempts to make an unmocked network request.
2.  **`fetchSequence`**: A helper that allows developers to define a queue of `Response` objects. Each call to `fetch` consumes the next response in the sequence, enabling the simulation of multi-step API interactions (e.g., an authentication call followed by a data fetch).

### Effect Layer Fixtures
Since the harness is built on **Effect-TS**, tests often require providing layers for services like progress reporting.

- **`noopProgressLayer`**: An implementation of the `ProgressReporter` tag that performs no actions. This is used in almost every solver and benchmark test to satisfy dependency requirements without cluttering test output.
- **`noopCheckpointLayer`**: An implementation of the `CheckpointStore` tag that does not persist any data, allowing tests to run without side effects on the filesystem.

### Sandbox Mocking
For agentic benchmarks like Deep-SWE, the `makeFakeSandboxLayer` utility allows tests to intercept shell commands and file uploads that would normally happen inside a Modal container.

| Function | File | Purpose |
| :--- | :--- | :--- |
| `blockNetwork` | `test/helpers/block-network.ts` | Prevents accidental external API calls. |
| `fetchSequence` | `test/helpers/fetch-sequence.ts` | Mocks a series of HTTP responses. |
| `noopProgressLayer` | `test/helpers/noop-progress-layer.ts` | Satisfies `ProgressReporter` dependency. |
| `makeFakeSandboxLayer` | `src/benchmarks/harbor/sandbox.ts` | Mocks Modal/Harbor container execution. |

Sources: `src/benchmarks/deep-swe/solver.test.ts:16-26` [], `test/helpers/noop-progress-layer.ts:1-18` []

## Test Data Flow: Deep-SWE Example

The following diagram illustrates how test helpers and fixtures are wired into a benchmark solver test, specifically for `Deep-SWE`.

### Deep-SWE Solver Test Architecture
"This diagram shows how `makeDeepSweSolver` is tested using mocked `ResponsesModel` and `SandboxSession` layers."

```mermaid
graph TD
    subgraph "Test Setup (solver.test.ts)"
        A["scriptedModel()"] -- "Provides" --> B["ResponsesModel Layer"]
        C["fakeSandbox()"] -- "Provides" --> D["SandboxSession Layer"]
        E["noopProgressLayer"] -- "Provides" --> F["ProgressReporter"]
        G["noopCheckpointLayer"] -- "Provides" --> H["CheckpointStore"]
    end

    subgraph "Execution Logic"
        I["runDeepSweSolver"] --> J["makeDeepSweSolver"]
        J --> K["Solver Effect"]
        K --> L["initialTaskState(sample)"]
    end

    B & D & F & H --> I
    L --> M["Final TaskState"]
    M --> N["Expectations (Reward/Output)"]

    style A stroke-dasharray: 5 5
    style C stroke-dasharray: 5 5
```
Sources: `src/benchmarks/deep-swe/solver.test.ts:33-60` [], `src/benchmarks/deep-swe/solver.test.ts:89-115` []

## Writing New Benchmark Tests

When implementing a new benchmark, tests should follow the established pattern of testing the **Dataset**, **Solver**, and **Scorer** in isolation.

### 1. Dataset Testing
Dataset tests verify that raw data (e.g., from HuggingFace or local files) is correctly transformed into `Sample` objects.
- Use `tmpdir()` and `writeFileSync` to create mock local datasets.
- Assert that `metadata` fields are correctly populated.

### 2. Solver Testing
Solver tests are the most complex as they require mocking the model provider.
- Use `layerSucceed` to provide a mock `ResponsesModel` or `OpenRouterModel`.
- The mock `generate` function should return predefined `outputItems` (function calls or text).
- Use `SandboxLog` or similar patterns to capture and verify the commands the solver sends to the environment.

### 3. Scorer Testing
Scorer tests are pure functional tests.
- Provide a `TaskState` with specific `completion` text.
- Verify the `ScoreValue` (Correct, Incorrect, Partial) and the `Score` object structure.

### Entity Mapping: Test Space to Code Space
"This diagram maps the natural language testing requirements to the specific code entities used to implement them."

```mermaid
graph LR
    subgraph "Testing Requirement"
        R1["Mock API Responses"]
        R2["Suppress Logs"]
        R3["Verify Shell Commands"]
        R4["Simulate Local Files"]
    end

    subgraph "Code Entity"
        E1["fetchSequence"]
        E2["noopProgressLayer"]
        E3["execHandler (Sandbox)"]
        E4["makeFakeTasksRoot"]
    end

    R1 --- E1
    R2 --- E2
    R3 --- E3
    R4 --- E4
```
Sources: `src/benchmarks/deep-swe/dataset.test.ts:45-65` [], `src/benchmarks/deep-swe/solver.test.ts:97-113` []

## Fixtures

The harness uses fixtures to simulate complex provider behaviors, particularly for **Server-Sent Events (SSE)**.

- **SSE Fixtures**: Located in `test/fixtures/`, these contain raw string chunks mimicking the OpenRouter or OpenAI stream format. They are used to test the robustness of the stream parsers in `src/providers/`.
- **JSON Fixtures**: Used to test answer extraction logic for MCQ (Multiple Choice Question) benchmarks, ensuring that various LLM formatting quirks (e.g., "The answer is (A)", "A", or markdown blocks) are handled correctly by the `mcqScorer`.

Sources: `src/benchmarks/deep-swe/solver.test.ts:87-91` [], `src/benchmarks/deep-swe/dataset.test.ts:13-43` []

---

# Page: Tooling: Linting, Formatting, and Build

# Tooling: Linting, Formatting, and Build

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bun.lock](bun.lock)
- [oxfmt.config.ts](oxfmt.config.ts)
- [oxlint.config.ts](oxlint.config.ts)

</details>



The OpenRouter Benchmark Harness utilizes a modern, high-performance development toolchain centered around **Bun** and **Oxc**. The toolchain is designed to minimize developer friction and CI latency by leveraging Rust-based tooling for linting and formatting, while using the Effect ecosystem for build orchestration.

## Runtime and Package Management

The project exclusively uses **Bun** as its JavaScript runtime, package manager, and test runner [bun.lock:1-7](). Bun provides the necessary performance for handling large-scale benchmark datasets and concurrent LLM requests.

### Key Dependencies
The project leverages several specialized libraries for its core functionality:
*   **Effect Ecosystem**: `@effect/platform` and `effect` for functional programming and dependency injection [bun.lock:8-15]().
*   **Data Formats**: `hyparquet` and `hyparquet-writer` for high-performance result storage [bun.lock:16-17]().
*   **Schema Validation**: `zod` for configuration and API response validation [bun.lock:21]().

## Linting: oxlint

The harness uses **oxlint**, a Rust-based linter, to ensure code quality with significantly faster execution times than ESLint.

### Configuration Strategy
The configuration is defined in `oxlint.config.ts` [oxlint.config.ts:1-106](). It extends the `ultracite/oxlint/core` preset [oxlint.config.ts:10]().

The project adopts a "deferred churn" strategy. Rules that would cause repository-wide mechanical changes without immediate functional benefit are explicitly disabled to keep PRs focused on benchmark logic [oxlint.config.ts:4-8]().

| Rule Category | Key Disabled Rules | Rationale |
| :--- | :--- | :--- |
| **Convention** | `eslint/sort-keys`, `eslint/func-style` | Prevents high-churn reordering of object keys and function declarations [oxlint.config.ts:14-16](). |
| **Complexity** | `eslint/complexity`, `eslint/max-classes-per-file` | Allows flexible implementation of complex benchmark logic [oxlint.config.ts:23-25](). |
| **Async/Loops** | `eslint/no-await-in-loop`, `promise/no-nesting` | Permitted for sequential benchmark steps where concurrency is managed by Effect [oxlint.config.ts:32-43](). |
| **TypeScript** | `typescript/no-explicit-any`, `typescript/no-non-null-assertion` | Allows for pragmatic handling of dynamic dataset schemas [oxlint.config.ts:46-47](). |

### Warnings vs Errors
Specific rules are downgraded to `warn` to surface potential issues without blocking CI:
*   `eslint/no-unused-vars` [oxlint.config.ts:90]()
*   `promise/avoid-new` [oxlint.config.ts:96]()
*   `unicorn/no-array-reduce` [oxlint.config.ts:100]()

### Tooling Integration Diagram
The following diagram illustrates how the linting and formatting tools interact with the source code and the `ultracite` shared configuration.

**Development Toolchain Flow**
```mermaid
graph TD
    subgraph "Configuration Space"
        UC_OXL["ultracite/oxlint/core"]
        UC_OXF["ultracite/oxfmt"]
    end

    subgraph "Project Config Entities"
        OLC["oxlint.config.ts"]
        OFC["oxfmt.config.ts"]
    end

    subgraph "Execution Layer"
        OXL_BIN["oxlint (Binary)"]
        OXF_BIN["oxfmt (Binary)"]
    end

    subgraph "Source Code"
        SRC["src/**/*.ts"]
    end

    UC_OXL --> OLC
    UC_OXF --> OFC
    OLC --> OXL_BIN
    OFC --> OXF_BIN
    OXL_BIN --> SRC
    OXF_BIN --> SRC
```
Sources: [oxlint.config.ts:1-10](), [oxfmt.config.ts:1-5]()

## Formatting: oxfmt

Formatting is handled by **oxfmt**, which provides a fast alternative to Prettier.

The configuration in `oxfmt.config.ts` is a direct export of the `ultracite/oxfmt` preset [oxfmt.config.ts:1-6](). This ensures a consistent coding style across OpenRouter projects without local overrides.

## Build Pipeline: @effect/tsgo

The project uses **@effect/tsgo** for its build pipeline [bun.lock:24](). This tool is specifically designed for TypeScript projects using the Effect library, managing the compilation and distribution of the harness.

### Build Artifacts
The build process generates the following:
*   **CLI Entrypoint**: The `effect-tsgo` binary compiles the source into `dist/effect-tsgo.cjs` [bun.lock:54]().
*   **Platform Support**: The build pipeline includes optional dependencies for various architectures (darwin, linux, win32) to ensure the harness can run in diverse environments like local dev machines and Modal sandboxes [bun.lock:54-68]().

### Data Flow: Code to Execution
This diagram maps the relationship between the configuration files and the runtime entities produced by the build system.

**Build and Runtime Entity Mapping**
```mermaid
graph LR
    subgraph "Source Entities"
        TS["src/index.ts"]
        CONF["oxlint.config.ts"]
        LOCK["bun.lock"]
    end

    subgraph "Build System"
        TSGO["@effect/tsgo"]
        BUN["Bun Runtime"]
    end

    subgraph "Distribution"
        CJS["dist/effect-tsgo.cjs"]
        BIN["bin/effect-tsgo"]
    end

    TS --> TSGO
    TSGO --> CJS
    CJS --> BIN
    LOCK --> BUN
    BUN --> BIN
```
Sources: [bun.lock:1-7](), [bun.lock:54]()

## Summary of Tools

| Tool | Role | Configuration File |
| :--- | :--- | :--- |
| **Bun** | Runtime, Package Manager, Test Runner | `bun.lock` |
| **oxlint** | Static Analysis / Linting | `oxlint.config.ts` |
| **oxfmt** | Code Formatting | `oxfmt.config.ts` |
| **@effect/tsgo** | Build Pipeline / Transpilation | N/A (CLI driven) |
| **ultracite** | Shared Config Presets | N/A (External dep) |

Sources: [bun.lock:1-32](), [oxlint.config.ts:1-12](), [oxfmt.config.ts:1-6]()

---

# Page: Glossary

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