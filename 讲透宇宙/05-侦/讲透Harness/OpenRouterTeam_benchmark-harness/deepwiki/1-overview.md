<!-- source: DeepWiki mcp.deepwiki.com · repo OpenRouterTeam/benchmark-harness · page 1 Overview · fetched 2026-11-13 -->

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

