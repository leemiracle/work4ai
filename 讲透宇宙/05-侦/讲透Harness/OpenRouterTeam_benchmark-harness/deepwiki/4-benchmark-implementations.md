<!-- source: DeepWiki mcp.deepwiki.com · repo OpenRouterTeam/benchmark-harness · page 4 Benchmark Implementations · fetched 2026-11-13 -->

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

