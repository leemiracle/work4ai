<!-- source: DeepWiki mcp.deepwiki.com · repo browserbase/stagehand · page 10 Evaluation and CI/CD · fetched 2026-11-19 -->

# Evaluation and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.gitignore](.gitignore)
- [package.json](package.json)
- [packages/evals/README.md](packages/evals/README.md)
- [packages/evals/core/targets/browserbase.ts](packages/evals/core/targets/browserbase.ts)
- [packages/evals/framework/benchHarness.ts](packages/evals/framework/benchHarness.ts)
- [packages/evals/framework/providerConcurrency.ts](packages/evals/framework/providerConcurrency.ts)
- [packages/evals/framework/runner.ts](packages/evals/framework/runner.ts)
- [packages/evals/framework/verifierAdapter.ts](packages/evals/framework/verifierAdapter.ts)
- [packages/evals/lib/AISdkClientWrapped.ts](packages/evals/lib/AISdkClientWrapped.ts)
- [packages/evals/package.json](packages/evals/package.json)
- [packages/evals/tests/core/browserbase-target.test.ts](packages/evals/tests/core/browserbase-target.test.ts)
- [packages/evals/tests/framework/benchHarness.test.ts](packages/evals/tests/framework/benchHarness.test.ts)
- [packages/evals/tests/framework/providerConcurrency.test.ts](packages/evals/tests/framework/providerConcurrency.test.ts)
- [packages/evals/tests/framework/runnerProgressEvents.test.ts](packages/evals/tests/framework/runnerProgressEvents.test.ts)
- [packages/evals/tests/tui/run.test.ts](packages/evals/tests/tui/run.test.ts)
- [packages/evals/tui/commands/core.ts](packages/evals/tui/commands/core.ts)
- [packages/evals/tui/commands/run.ts](packages/evals/tui/commands/run.ts)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [turbo.json](turbo.json)
- [vitest.config.ts](vitest.config.ts)

</details>



## Purpose and Scope

This page provides a high-level overview of Stagehand's evaluation framework and continuous integration/continuous deployment (CI/CD) pipeline. Stagehand leverages a robust evaluation architecture that combines deterministic core tests with benchmark agent suites to ensure quality and measure capabilities [packages/evals/README.md:1-5](). This infrastructure is complemented by automated GitHub Actions workflows enforcing quality gates, workspace change filtering, and platform-specific testing [.github/workflows/ci.yml:1-45]().

As a PARENT page, this document outlines the high-level architecture and links to detailed child pages:
- [Evaluation System Architecture](#10.1) — Two-tier eval framework: EvalTask, categories, harness registry, tool surfaces, task discovery, suites, datasets, benchPlanner.
- [Running Evaluations](#10.2) — Evals CLI/TUI: run/list/config/experiments commands, flags parsing, welcome screen, doctor, REPL, tracing.
- [CI/CD Pipeline and Quality Gates](#10.3) — GitHub Actions workflows, determine-changes filters, extension-drift, python-wheel-smoke, external contributor PR workflows, coverage actions.
- [Verifier and Trajectory System](#10.4) — V3Evaluator, Verifier gates, Trajectory/TrajectoryStep, Rubric scoring and cache, trajectory persistence, benchmark datasets.
- [External Agent Runners and Adapters](#10.5) — External harness runners and tool adapters in packages/evals/framework and their shared externalRunner/adapter contracts.

Sources:
[packages/evals/README.md:1-5](), [.github/workflows/ci.yml:1-45]()

---

## System Overview

Stagehand's validation and testing infrastructure consists of three key subsystems that work together to maintain code quality and advance capabilities:

1. **Evaluation Framework (`packages/evals`):**  
   A two-tier harness structure validates Stagehand's core primitives (`act`, `extract`, `observe`) as well as more complex LLM agent trajectories. The framework supports lightweight deterministic tests in the core tier alongside external agent benchmarks in the bench tier. A rich CLI and text-based UI provide interfaces to run and inspect evaluations, featuring telemetry and tracing integrations with Braintrust, OpenTelemetry, and LangSmith systems [packages/evals/lib/AISdkClientWrapped.ts:30-39](), [packages/evals/README.md:33-45]().

2. **CI/CD Pipeline (`.github/workflows`):**  
   Automated GitHub Actions workflows implement quality gates that include linting, formatting checks, typechecking, test execution, and protocol synchronization verification. The central `determine-changes` job efficiently filters which tests and builds need to run based on changed files, optimizing pipeline run times [.github/workflows/ci.yml:27-87]().

3. **Build and Release Orchestration:**  
   The monorepo build uses Turbo to manage task dependency graphs and coordinate incremental builds across packages. Changesets maintain multi-language release versions synchronizing TypeScript, Python, and Go SDKs and applications [package.json:16-31](), [turbo.json:1-14]().

Sources:  
[packages/evals/lib/AISdkClientWrapped.ts:30-39](), [packages/evals/README.md:33-45](), [.github/workflows/ci.yml:27-87](), [package.json:16-31](), [turbo.json:1-14]()

---

## Architecture Overview

At its core, the evaluation system leverages automatic task discovery and a unified runner that supports distinct execution logic for core deterministic tests vs. bench agent harnesses. Tasks are organized by categories and tiers, with rich meta tags and configurations to support granular CLI filtering and reporting [packages/evals/README.md:5-6](), [packages/evals/framework/benchHarness.ts:77-100]().

### CI/CD Workflow and Evaluation Command Mapping

```mermaid
graph TB
    subgraph "CI_Environment [.github/workflows/ci.yml]"
        GITHUB["GitHub Actions PR Workflow"]
        DETERMINE_CHANGES["determine-changes job"]
        TURBO["Turbo test-evals task [turbo.json]"]
        GITHUB --> DETERMINE_CHANGES --> TURBO
    end

    subgraph "Evaluation_Framework [packages/evals]"
        TURBO --> EVALS_CLI["evals CLI binary [packages/evals/package.json]"]
        EVALS_CLI --> DISCOVERY["discoverTasks() [runner.ts]"]
        DISCOVERY --> TASKS["Core & Bench Task Registry"]
        EVALS_CLI --> RUN_OPTIONS["RunEvalsOptions [runner.ts]"]
        RUN_OPTIONS --> EXECUTE["executeTask()"]
    end

    subgraph "Harness_Execution"
        EXECUTE --> CORE["executeCoreTask()"]
        EXECUTE --> BENCH["executeBenchTask()"]
        BENCH --> HARNESS["Harness BenchHarness"]
        HARNESS --> STAGEHAND_INSTANCE["stagehand SDK"]
        HARNESS --> CLAUDE_CODE["claude_code harness"]
        HARNESS --> CODEX["codex harness"]
    end

    EXECUTE --> TRACED["tracedSpan [braintrust.ts]"]
    TRACED --> TELEMETRY["Braintrust or OpenTelemetry"]
```

This diagram maps CI workflows and Turbo build tasks (`[turbo.json]`) to evaluation entry points (`[packages/evals/package.json]`) and runner functions (`[runner.ts]`).

Sources:  
[packages/evals/framework/benchHarness.ts:77-100](), [packages/evals/package.json:6-8](), [turbo.json:1-14](), [.github/workflows/ci.yml:1-45]()

---

### Evaluation Runtime: Bridging Natural Language to Code Entities

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        UserIntent["User Command 'evals run act'"]
        DiscoveredTask["DiscoveredTask (bench tier)"]
        Category["primaryCategory 'act'"]
        UserIntent --> DiscoveredTask --> Category
    end

    subgraph "Code_Entity_Space"
        DiscoveredTask --> GenTests["generateTestcases() [runner.ts]"]
        GenTests --> TC["Testcase Object"]
        TC --> EvalInput["EvalInput Data Structure"]
        EvalInput --> ResolveModel["resolveUnambiguousModel() [trajectoryGroup.ts]"]
    end

    subgraph "Telemetry_and_Tracing"
        ResolveModel --> Span["tracedSpan() [braintrust.ts]"]
        Span --> WrappedAISDK["AISdkClientWrapped [AISdkClientWrapped.ts]"]
        WrappedAISDK --> GenText["ai.generateText()"]
        WrappedAISDK --> GenObject["ai.generateObject()"]
    end
```

This diagram illustrates how user intent and discovered tasks map to test cases and model resolution via `AISdkClientWrapped` calls [packages/evals/lib/AISdkClientWrapped.ts:41-65]().

Sources:  
[packages/evals/lib/AISdkClientWrapped.ts:41-65](), [packages/evals/framework/runner.ts:1-45]()

---

## Key Components

### Evaluation Runner and CLI

The `evals` CLI (entry point defined in `packages/evals/package.json` bin field) orchestrates evaluation runs. It provides commands to run tests, list tasks, configure experiments, and interact with tracing backends [packages/evals/package.json:6-8](). For details, see [Running Evaluations](#10.2).

Sources:
[packages/evals/package.json:6-8]()

### Task Discovery and Configuration

Tasks are automatically discovered by scanning the filesystem under core and bench task directories, eliminating manual registration and enabling dynamic task categorization and subset filtering [packages/evals/README.md:5-6](). For details, see [Evaluation System Architecture](#10.1).

Sources:
[packages/evals/README.md:5-6]()

### Verifiers and Benchmarks

Stagehand uses advanced evaluation systems with components such as `V3Evaluator`, `Verifier`, and trajectory abstractions to score runs against rubric criteria across benchmark suites like WebVoyager, OnlineMind2Web, WebTailBench, Odysseys, and HardBench [packages/evals/README.md:3](). For details, see [Verifier and Trajectory System](#10.4).

Sources:
[packages/evals/README.md:3]()

### Telemetry and Tracing

If `BRAINTRUST_API_KEY` is set, runs stream tracing data to Braintrust via `AISdkClientWrapped`; otherwise, a local summary is written to stdout [packages/evals/lib/AISdkClientWrapped.ts:30-39](), [packages/evals/README.md:121-123](). For details, see [Running Evaluations](#10.2).

Sources:
[packages/evals/lib/AISdkClientWrapped.ts:30-39](), [packages/evals/README.md:121-123]()

### CI/CD Quality Gates

GitHub Actions workflows enforce quality gates consistently across pull requests and pushes [.github/workflows/ci.yml:1-45]():
- File filtering (`determine-changes` job) [.github/workflows/ci.yml:27-42]()
- Linting, formatting, and typechecking
- Protocol schema verification and documentation validation [.github/workflows/ci.yml:146-164]()
- Python wheel build smoke tests and extension runtime artifacts

For details, see [CI/CD Pipeline and Quality Gates](#10.3).

Sources:  
[.github/workflows/ci.yml:1-164]()

---

## Child Pages

- [Evaluation System Architecture](#10.1) — Two-tier eval framework: EvalTask, categories, harness registry, tool surfaces, task discovery, suites, datasets, benchPlanner.
- [Running Evaluations](#10.2) — Evals CLI/TUI: run/list/config/experiments commands, flags parsing, welcome screen, doctor, REPL, tracing.
- [CI/CD Pipeline and Quality Gates](#10.3) — GitHub Actions workflows, determine-changes filters, extension-drift, python-wheel-smoke, external contributor PR workflows, coverage actions.
- [Verifier and Trajectory System](#10.4) — V3Evaluator, Verifier gates, Trajectory/TrajectoryStep, Rubric scoring and cache, trajectory persistence, benchmark datasets.
- [External Agent Runners and Adapters](#10.5) — External harness runners and tool adapters in packages/evals/framework and their shared externalRunner/adapter contracts.

Sources:  
[packages/evals/README.md:1-5](), [.github/workflows/ci.yml:1-45]()

---

