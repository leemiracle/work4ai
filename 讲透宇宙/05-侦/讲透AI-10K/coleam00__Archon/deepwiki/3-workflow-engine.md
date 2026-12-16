<!-- source: DeepWiki mcp.deepwiki.com · repo coleam00/Archon · page 3 Workflow Engine · fetched 2026-11-19 -->

# Workflow Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/src/db/workflows.resume-cas.integration.test.ts](packages/core/src/db/workflows.resume-cas.integration.test.ts)
- [packages/core/src/db/workflows.ts](packages/core/src/db/workflows.ts)
- [packages/core/src/workflows/store-adapter.test.ts](packages/core/src/workflows/store-adapter.test.ts)
- [packages/core/src/workflows/store-adapter.ts](packages/core/src/workflows/store-adapter.ts)
- [packages/workflows/src/dag-executor.test.ts](packages/workflows/src/dag-executor.test.ts)
- [packages/workflows/src/dag-executor.ts](packages/workflows/src/dag-executor.ts)
- [packages/workflows/src/executor.ts](packages/workflows/src/executor.ts)
- [packages/workflows/src/include-expander.test.ts](packages/workflows/src/include-expander.test.ts)
- [packages/workflows/src/include-expander.ts](packages/workflows/src/include-expander.ts)
- [packages/workflows/src/loader.test.ts](packages/workflows/src/loader.test.ts)
- [packages/workflows/src/loader.ts](packages/workflows/src/loader.ts)
- [packages/workflows/src/schemas/dag-node.ts](packages/workflows/src/schemas/dag-node.ts)
- [packages/workflows/src/schemas/index.ts](packages/workflows/src/schemas/index.ts)
- [packages/workflows/src/schemas/workflow-run.ts](packages/workflows/src/schemas/workflow-run.ts)
- [packages/workflows/src/script-node-deps.test.ts](packages/workflows/src/script-node-deps.test.ts)
- [packages/workflows/src/store.ts](packages/workflows/src/store.ts)
- [packages/workflows/src/workflow-discovery.ts](packages/workflows/src/workflow-discovery.ts)

</details>



The Archon Workflow Engine, located in the `@archon/workflows` package, is a Directed Acyclic Graph (DAG) execution system designed for AI-driven coding agents and deterministic task orchestration [packages/workflows/src/executor.ts:1-75](). It handles the discovery, parsing, validation, execution, and testing of multi-step workflows across isolated environments.

## System Overview

The workflow engine coordinates between YAML-defined specifications, the underlying AI provider adapters, and system storage ports. The following diagram illustrates how natural language workflow definitions translate into concrete code execution entities.

**Workflow Initialization and Dispatch**
```mermaid
graph TD
    YAML["Workflow YAML (.archon/workflows/*.yaml)"] -- "parseWorkflow()" --> WD["WorkflowDefinition"]
    WD -- "executeWorkflow()" --> WE["Workflow Engine (executor.ts)"]
    
    subgraph "Execution Context"
        WE -- "createWorkflowRun()" --> DB[("IWorkflowStore (store.ts)")]
        WE -- "prepareRunPaths()" --> Paths["Artifacts & Logs Paths"]
    end
    
    WE -- "executeDagWorkflow()" --> DAG["DAG Executor (dag-executor.ts)"]
    
    subgraph "Node Execution Loop"
        DAG -- "runLayers()" --> Layers["Execution Layers"]
        Layers -- "Promise.allSettled()" --> Exec["Node Execution"]
    end
    
    Exec -- "sendQuery()" --> AI["IAgentProvider (claude, codex, etc)"]
    Exec -- "execFileAsync()" --> Shell["System Shell (@archon/git)"]
```
Sources: [packages/workflows/src/executor.ts:1-75](), [packages/workflows/src/dag-executor.ts:1-124](), [packages/workflows/src/loader.ts:135-194](), [packages/workflows/src/store.ts:129-171]()

---

## Sub-Topics and Child Pages

### 3.1 DAG Executor
The DAG executor resolves workflow dependency graphs into topological layers and runs independent nodes concurrently using `Promise.allSettled` [packages/workflows/src/dag-executor.ts:4-55](). It manages trigger rules, condition evaluation, output-ref resolution (`$nodeId.output`), artifacts, idle timeouts, retries, resume semantics, sub-runs, and the store seam [packages/workflows/src/dag-executor.ts:50-120]().

For details, see [DAG Executor](#3.1).

Sources: [packages/workflows/src/dag-executor.ts:4-120](), [packages/workflows/src/dag-executor.test.ts:30-47]()

### 3.2 Node Types and Schemas
Every step in a workflow schema validates against strict Zod definitions implemented across node modules [packages/workflows/src/schemas/dag-node.ts:1-45](). The engine supports agent nodes, execution/script nodes, loops, loop groups, gate/approval nodes, waits, halts, and workflow sub-runs with model bindings and structured outputs [packages/workflows/src/schemas/dag-node.ts:135-151]().

For details, see [Node Types and Schemas](#3.2).

Sources: [packages/workflows/src/schemas/dag-node.ts:1-158](), [packages/workflows/src/loader.ts:135-194]()

### 3.3 Workflow Discovery, Includes and Bundled Defaults
Workflows are discovered via a three-tier system: bundled defaults embedded in binaries, global user workflows in `~/.archon/workflows/`, and project-specific `.archon/workflows/` directories [packages/workflows/src/workflow-discovery.ts:50-86](). The loader handles include expansion via `expandWorkflowIncludes` and workflow-source capture [packages/workflows/src/include-expander.ts:120-146]().

For details, see [Workflow Discovery, Includes and Bundled Defaults](#3.3).

Sources: [packages/workflows/src/workflow-discovery.ts:50-121](), [packages/workflows/src/include-expander.ts:120-146]()

### 3.4 Authoring Workflows and Commands
Workflows are authored in YAML with structural declarations, dependencies, inputs, variables, `when:` conditions, output formats, hooks, script nodes, and loops [packages/workflows/src/loader.test.ts:71-90](). Commands are markdown prompt templates that define agent tasks.

For details, see [Authoring Workflows and Commands](#3.4).

Sources: [packages/workflows/src/loader.test.ts:71-185](), [packages/workflows/src/loader.ts:71-116]()

### 3.5 Dry Run and Fixture Testing
The engine provides `dryRunWorkflow`, `DryRunStubs` scaffolding, and the `archon workflow test` fixture runner to validate workflow structures and execute test scenarios without invoking live AI models [packages/workflows/src/dag-executor.ts:100-130](). It handles exec-code workspaces and tolerated missing stubs on `all_done` joins.

For details, see [Dry Run and Fixture Testing](#3.5).

Sources: [packages/workflows/src/dag-executor.ts:100-130](), [packages/workflows/src/loader.test.ts:1-30]()

### 3.6 The SDLC Workflow Pack
Archon includes a built-in SDLC pack under `.archon/workflows/sdlc` covering plan, triage, investigate, implement, validate, review, deliver, ship, and upkeep queues [packages/workflows/src/executor.ts:1-75](). It incorporates specialist review lenses, gates, correction loops, outcome scripts, and fork-safe PR rules.

For details, see [The SDLC Workflow Pack](#3.6).

Sources: [packages/workflows/src/executor.ts:1-75](), [packages/workflows/src/workflow-discovery.ts:50-86]()

### 3.7 Workflow Packs, Plugins and Marketplace
Archon supports installable workflow packs and plugins managed via the `@archon/plugin-manifest` schema and store, the `archon plugin install` CLI command, the `plugins/` directory of bundled plugin binaries, and marketplace validation scripts [packages/workflows/src/workflow-discovery.ts:128-155]().

For details, see [Workflow Packs, Plugins and Marketplace](#3.7).

Sources: [packages/workflows/src/workflow-discovery.ts:128-155](), [packages/workflows/src/store.ts:60-72]()

### 3.8 Attention Queue, Triggers and Run Ownership
Archon manages paused runs through an attention queue (`attention-watch`, store conformance, file-store), a run-attention router, live-owner/process-tree tracking, run stop bounds, and workflow triggers (`archon trigger`, webhook source plugins) [packages/core/src/db/workflows.ts:34-43]().

For details, see [Attention Queue, Triggers and Run Ownership](#3.8).

Sources: [packages/core/src/db/workflows.ts:34-67](), [packages/workflows/src/dag-executor.ts:1-50]()

---

## AI Provider Integration

**Code Entity Mapping: AI Orchestration**
```mermaid
classDiagram
    class IAgentProvider {
        <<interface>>
        +sendQuery(options) AsyncGenerator
        +getCapabilities() ProviderCapabilities
    }
    class ExecuteDagWorkflowOptions {
        +workflow ResolvedWorkflow
        +deps WorkflowDeps
        +platform IWorkflowPlatform
    }
    class executeDagWorkflow {
        +executeDagWorkflow(options) Promise
    }
    class IWorkflowStore {
        <<interface>>
        +createWorkflowRun()
        +completeWorkflowRun()
    }

    executeDagWorkflow ..> ExecuteDagWorkflowOptions : accepts
    executeDagWorkflow ..> IAgentProvider : uses via deps.getAgentProvider()
    executeDagWorkflow ..> IWorkflowStore : updates run state via deps.store
    IAgentProvider <|-- ClaudeProvider : implements
    IAgentProvider <|-- CodexProvider : implements
```
Sources: [packages/workflows/src/dag-executor.ts:64-107](), [packages/workflows/src/store.ts:129-171]()

---

