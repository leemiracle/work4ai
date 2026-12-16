<!-- source: DeepWiki mcp.deepwiki.com · repo gsd-build/get-shit-done · page 10 GSD SDK (@gsd-build/sdk) · fetched 2026-11-19 -->

# GSD SDK (@gsd-build/sdk)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/curious-bears-zip.md](.changeset/curious-bears-zip.md)
- [.changeset/witty-hawks-jump.md](.changeset/witty-hawks-jump.md)
- [.githooks/pre-commit](.githooks/pre-commit)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [CONTEXT.md](CONTEXT.md)
- [docs/INVENTORY-MANIFEST.json](docs/INVENTORY-MANIFEST.json)
- [docs/INVENTORY.md](docs/INVENTORY.md)
- [docs/RELEASE-v1.39.0-rc.4.md](docs/RELEASE-v1.39.0-rc.4.md)
- [get-shit-done/bin/lib/project-root.generated.cjs](get-shit-done/bin/lib/project-root.generated.cjs)
- [get-shit-done/workflows/profile-user.md](get-shit-done/workflows/profile-user.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [sdk/package.json](sdk/package.json)
- [sdk/scripts/check-project-root-fresh.mjs](sdk/scripts/check-project-root-fresh.mjs)
- [sdk/scripts/gen-project-root.mjs](sdk/scripts/gen-project-root.mjs)
- [sdk/scripts/gen-state-document.ts](sdk/scripts/gen-state-document.ts)
- [sdk/src/context-engine.test.ts](sdk/src/context-engine.test.ts)
- [sdk/src/context-engine.ts](sdk/src/context-engine.ts)
- [sdk/src/context-truncation.test.ts](sdk/src/context-truncation.test.ts)
- [sdk/src/context-truncation.ts](sdk/src/context-truncation.ts)
- [sdk/src/index.ts](sdk/src/index.ts)
- [sdk/src/init-runner.test.ts](sdk/src/init-runner.test.ts)
- [sdk/src/init-runner.ts](sdk/src/init-runner.ts)
- [sdk/src/milestone-runner.test.ts](sdk/src/milestone-runner.test.ts)
- [sdk/src/phase-prompt.test.ts](sdk/src/phase-prompt.test.ts)
- [sdk/src/phase-prompt.ts](sdk/src/phase-prompt.ts)
- [sdk/src/runtime-bridge-options.test.ts](sdk/src/runtime-bridge-options.test.ts)
- [sdk/src/tool-scoping.ts](sdk/src/tool-scoping.ts)
- [sdk/src/types.ts](sdk/src/types.ts)
- [tests/workflow-shell-pinning.test.cjs](tests/workflow-shell-pinning.test.cjs)

</details>



The GSD SDK is a TypeScript-based programmatic interface for the "Get Shit Done" framework. It enables developers to integrate GSD's autonomous project execution capabilities into their own applications, CI/CD pipelines, or custom AI runtimes. While the GSD CLI provides an interactive experience within existing AI environments (like Claude Code), the SDK provides a headless engine for executing plans, phases, and full milestones autonomously.

## Core Purpose and Capabilities

The SDK abstracts the complexity of GSD's internal state machine, tool-calling protocols, and prompt engineering into a high-level API.

*   **Programmatic Execution**: Run specific `PLAN.md` files or entire roadmap phases via code.
*   **Headless Operation**: Execute workflows without requiring a human-in-the-loop, using "Auto Mode" for self-discussion and autonomous decision-making. [sdk/src/index.ts:65-65](), [sdk/src/index.ts:165-168]()
*   **Event-Driven Architecture**: Monitor execution progress through a structured event stream (e.g., tool calls, task progress, cost updates). [sdk/src/index.ts:69-69](), [sdk/src/index.ts:113-115]()
*   **State Bridge**: Uses `GSDTools` to ensure that programmatic execution remains perfectly synchronized with the `.planning/` directory structure, supporting both native TypeScript dispatch and synchronous CJS compatibility. [sdk/src/index.ts:128-146](), [CONTEXT.md:22-23]()

### High-Level Architecture

The following diagram illustrates how the SDK bridges the gap between high-level user intent (Natural Language) and the underlying codebase entities.

**Diagram: SDK Intent-to-Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserIntent["'Build a Login Page'"]
        PhaseGoal["'Complete Phase 01'"]
    end

    subgraph "GSD SDK (Code Entity Space)"
        GSDClass["class GSD"]
        PhaseRunner["class PhaseRunner"]
        PlanningRuntime["class PlanningRuntime"]
        GSDTools["class GSDTools"]
        SyncRuntimeBridge["Sync Runtime Bridge Module"]
    end

    subgraph "System Artifacts"
        PLAN["PLAN.md"]
        ROADMAP["ROADMAP.md"]
        STATE["STATE.md"]
    end

    UserIntent -->|bootstraps| PlanningRuntime
    PlanningRuntime -->|manages| STATE
    PhaseGoal -->|orchestrated by| PhaseRunner
    GSDClass -->|instantiates| PhaseRunner
    PhaseRunner -->|executes| PLAN
    PhaseRunner -->|queries state via| GSDTools
    GSDTools -->|routes through| SyncRuntimeBridge
    SyncRuntimeBridge -->|reads/writes| SystemArtifacts
```
Sources: [sdk/src/index.ts:44-66](), [sdk/src/index.ts:158-180](), [sdk/src/index.ts:40-40](), [CONTEXT.md:22-23]()

---

## SDK Overview and GSD Class

The `GSD` class is the primary entry point for the SDK. It manages configuration, event streaming, and orchestration of execution sessions. It utilizes a `GSDTools` instance to decide whether to execute state operations natively or via a bridge.

*   **`executePlan(planPath)`**: Executes a single atomic plan file. It parses the plan, loads project config, and runs a `runPlanSession`. [sdk/src/index.ts:82-108]()
*   **`runPhase(phaseNumber)`**: Orchestrates the full lifecycle of a phase (Discuss to Advance). [sdk/src/index.ts:158-180]()
*   **`run(prompt)`**: The highest-level method; it analyzes the roadmap and executes all incomplete phases in order to achieve a milestone goal. [sdk/src/index.ts:182-185]()
*   **`createTools()`**: Factory for the `GSDTools` bridge, which provides typed access to the underlying project state. [sdk/src/index.ts:128-146]()

For details, see [SDK Overview and GSD Class](#10.1).

---

## Phase Runner and Lifecycle

The `PhaseRunner` is the core state machine that drives a phase through its mandatory steps. It ensures that no phase is executed without proper research and that no work is advanced without verification.

### The Lifecycle State Machine
The runner follows a strict monotonic progression:
`Discuss` → `Research` → `Plan` → `Execute` → `Verify` → `Advance`. [sdk/src/index.ts:149-149]()

**Diagram: SDK Dispatch and Runtime Bridge**
```mermaid
graph TD
    subgraph "Execution Request"
        Req["RuntimeBridgeExecuteInput"]
    end

    subgraph "Routing Logic"
        SyncBridge["Sync Runtime Bridge Module"]
        DispatchPolicy["Dispatch Policy Module"]
    end

    subgraph "Adapters"
        Native["Native Dispatch Adapter Module"]
        Subprocess["Query Subprocess Adapter Module"]
    end

    Req --> SyncBridge
    SyncBridge --> DispatchPolicy
    DispatchPolicy -->|preferNative| Native
    DispatchPolicy -->|fallback| Subprocess
```
Sources: [CONTEXT.md:11-21](), [CONTEXT.md:22-23](), [CONTEXT.md:31-33](), [CONTEXT.md:43-45]()

For details, see [Phase Runner and Lifecycle](#10.2).

---

## SDK Internals and Transports

The SDK relies on several internal engines and a robust bridge layer to handle execution policy and communication.

*   **Sync Runtime Bridge**: Enables CJS dispatchers to invoke SDK query handlers in-process using `synckit` for synchronous-friendly execution. [CONTEXT.md:22-23]()
*   **Project-Root Resolution**: A unified module that applies four heuristics (including `.planning/` guard and `sub_repos` traversal) to find the project root across CJS and SDK runtimes. [CONTEXT.md:67-68](), [.changeset/curious-bears-zip.md:5-5]()
*   **Context Engine**: Resolves the specific set of files and environment needed for a phase. [sdk/src/index.ts:35-35](), [sdk/src/index.ts:161-161]()
*   **Prompt Factory**: Assembles complete prompts for each phase type by reading workflow and agent definition files. [sdk/src/index.ts:36-36](), [sdk/src/index.ts:160-160]()
*   **State Document Module**: Shared pure transform module for parsing and reconstructing `STATE.md` frontmatter. [CONTEXT.md:37-38]()

For details, see [SDK Internals and Transports](#10.3).

---

## Configuration and Defaults

The SDK reads from `.planning/config.json` and merges it with defaults from `config-defaults.manifest.json`. [sdk/src/index.ts:90-90](), [CONTEXT.md:58-59]()

| Config Key | Default | Description |
|:---|:---|:---|
| `maxBudgetUsd` | `5.0` | Maximum cost allowed for an execution session. [sdk/src/index.ts:63-63]() |
| `maxTurns` | `50` | Maximum agentic turns before the session is terminated. [sdk/src/index.ts:64-64]() |
| `autoMode` | `false` | When enabled, sets `auto_advance=true` and `skip_discuss=false`. [sdk/src/index.ts:65-65](), [sdk/src/index.ts:165-168]() |
| `strictSdk` | `undefined` | If true, fail fast when a query command has no native adapter. [sdk/src/index.ts:53-53](), [sdk/src/types.ts:206-207]() |

Sources: [sdk/src/index.ts:57-70](), [sdk/src/types.ts:197-220](), [CONTEXT.md:58-59]()

---

