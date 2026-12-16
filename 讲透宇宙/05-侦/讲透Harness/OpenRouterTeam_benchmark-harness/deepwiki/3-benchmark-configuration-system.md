<!-- source: DeepWiki mcp.deepwiki.com · repo OpenRouterTeam/benchmark-harness · page 3 Benchmark Configuration System · fetched 2026-11-13 -->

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

