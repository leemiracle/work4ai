<!-- source: DeepWiki mcp.deepwiki.com · repo OpenRouterTeam/benchmark-harness · page 9 Testing Infrastructure · fetched 2026-11-13 -->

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

