<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen-Live-Delivery-Plugin · page 6 Glossary · fetched 2026-11-18 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [live-delivery/src/core.ts](live-delivery/src/core.ts)
- [live-delivery/src/state.ts](live-delivery/src/state.ts)
- [live-delivery/src/types.ts](live-delivery/src/types.ts)

</details>



## Purpose and Scope

This page defines the core terminology, architectural abstractions, and runtime entities used across the Qwen-Live-Delivery-Plugin codebase. Each term includes references to its implementation files, data structures, and functions, bridging natural language concepts to concrete code entities.

---

## Core Definitions and Code Pointers

### Live Delivery (Continuous Delivery for Agents)
The paradigm of running long-horizon AI coding tasks where the agent repeatedly stages and publishes incremental, usable versions instead of working inside an opaque "black box."
* **Code Pointers**: Implemented as a state machine managing active execution sessions under `[live-delivery/src/core.ts:1-194]()` and transition rules in `[live-delivery/src/engine.ts:1-9]()`.

### MCP (Model Context Protocol)
The standardized client-server protocol used by Codex and other agents to interact with tool surfaces. The plugin exposes its delivery capabilities via an MCP server interface.
* **Code Pointers**: Tool schemas and dispatch are structured around the core types defined in `[live-delivery/src/types.ts:1-216]()`.

### ld_* Tools (`ld_begin`, `ld_publish`, `ld_status`, `ld_done`)
The four primary MCP tools exposed to the agent:
1. `ld_begin`: Initializes or resumes a delivery session, sets budgets, and handles milestone planning [live-delivery/src/core.ts:85-147]().
2. `ld_publish`: Stages or publishes version snapshots with metadata, confidence levels, and check results [live-delivery/src/core.ts:54-66]().
3. `ld_status`: Reports current session health, budget usage, and pending feedback.
4. `ld_done`: Finalizes the task and writes summary states.
* **Code Pointers**: Core operational handlers for these tools reside in `[live-delivery/src/core.ts:1-566]()`.

### Work Floor
The minimum progress or delivery policy enforced by the engine to ensure agents do not stall or spin indefinitely without producing verifiable artifacts.
* **Code Pointers**: Evaluated via `meetsWorkFloor` and summarized via `workFloorSummary` in `[live-delivery/src/core.ts:1-9]()` and `[live-delivery/src/types.ts:27-60]`.

### Plan Revision
An incremental update to the task's milestone roadmap, tracking changes made by either the user or the agent during execution.
* **Code Pointers**: Computed and tracked via `planRevision` and `CdPlanUpdate` in `[live-delivery/src/core.ts:39]()` and `[live-delivery/src/types.ts:91-98]()`.

### Rolling Plan
A dynamic execution mode (`planMode: 'rolling'`) where milestones and timelines are continuously revised based on actual implementation results rather than fixed upfront specifications.
* **Code Pointers**: Defined in `[live-delivery/src/types.ts:134]()` and governed by validation checks in `[live-delivery/src/core.ts:98]`.

### Feedback Receipt
A record representing user input or feedback injected into the agent's context queue during task execution or upon resume.
* **Code Pointers**: Modeled by the `CdFeedback` type in `[live-delivery/src/types.ts:108-118]()`.

### Stop Request
A control flag triggered by the user or when the time budget is exhausted, signaling the engine to wrap up the active task safely.
* **Code Pointers**: Tracked via `stopRequest` in `[live-delivery/src/types.ts:175-180]()`.

### Workbench
The local HTTP control plane and browser frontend that lets users inspect progress, review version snapshots, adjust time budgets, and send feedback.
* **Code Pointers**: Frontend assets and HTTP routing manage sessions under `[live-delivery/src/state.ts:74-99]()`.

### Session Key
A unique identifier separating execution contexts and mapping a host session to its corresponding Continuous Delivery state record.
* **Code Pointers**: Derived via `sessionKeyFor` and active index lookups in `[live-delivery/src/core.ts:10]()` and `[live-delivery/src/state.ts:74-82]()`.

### Time Budget
The total allocated working duration for a delivery task, measured in seconds (or parsed from human-readable strings like `12m`), driving deadline calculations and budget exhaustion checks.
* **Code Pointers**: Stored as `timeBudgetSec` in `[live-delivery/src/types.ts:214]()`.

### Snapshot
An immutable collection of deliverable files frozen under a specific version directory when an artifact is published.
* **Code Pointers**: Path resolution and listing handled by `versionDir` and `listVersionFiles` in `[live-delivery/src/state.ts:104-124]()`.

### Preview Entry
An optional designated file path within an artifact (`previewEntry`) used by the workbench to render live previews of delivered web apps or documents.
* **Code Pointers**: Defined in `[live-delivery/src/types.ts:49]()`.

### Hook Trust
The mechanism by which lifecycle hooks process user prompts, intercept tool calls, and inject feedback into agent turns while respecting security boundaries.
* **Code Pointers**: Configured through plugin manifests and evaluated in runtime hook scripts.

### Sandbox Modes
Execution boundary levels determining whether tasks run with restricted workspace write permissions (`workspace-write`) or full host access (`danger-full-access`).
* **Code Pointers**: Governed by the `QWEN_LD_TASK_SANDBOX` environment variable as described in `[README.md:33]()`.

---

## Natural Language to Code Entity Mapping

The following diagrams illustrate how abstract system concepts map to concrete modules, functions, and data structures in the codebase.

### Diagram 1: Delivery Lifecycle & State Entities

```mermaid
graph TD
    NL_BEGIN["Natural Language: Begin Task"] --> CODE_BEGIN["live-delivery/src/core.ts:beginCd()"]
    NL_SESSION["Natural Language: Session Key"] --> CODE_SESSION["live-delivery/src/config.ts:sessionKeyFor()"]
    NL_SNAPSHOT["Natural Language: Snapshot / Artifact"] --> CODE_VERSION["live-delivery/src/state.ts:versionDir()"]
    NL_WORKFLOOR["Natural Language: Work Floor"] --> CODE_FLOOR["live-delivery/src/engine.ts:meetsWorkFloor()"]
    
    CODE_BEGIN --> CODE_STATE["live-delivery/src/types.ts:CdReleaseState"]
    CODE_SESSION --> CODE_STATE
    CODE_VERSION --> CODE_ART["live-delivery/src/types.ts:CdArtifact"]
    CODE_FLOOR --> CODE_STATE
    
    sub5["Sources: live-delivery/src/core.ts, live-delivery/src/state.ts, live-delivery/src/types.ts"]
```
Sources: [live-delivery/src/core.ts:1](), [live-delivery/src/state.ts:22](), [live-delivery/src/types.ts:1]()

### Diagram 2: Control & Configuration Entities

```mermaid
graph TD
    NL_BUDGET["Natural Language: Time Budget"] --> CODE_BUDGET["live-delivery/src/types.ts:CdReleaseState.timeBudgetSec"]
    NL_STOP["Natural Language: Stop Request"] --> CODE_STOP["live-delivery/src/types.ts:CdReleaseState.stopRequest"]
    NL_FEEDBACK["Natural Language: Feedback Receipt"] --> CODE_FB["live-delivery/src/types.ts:CdFeedback"]
    NL_SANDBOX["Natural Language: Sandbox Modes"] --> CODE_SB["README.md:QWEN_LD_TASK_SANDBOX"]
    
    CODE_BUDGET --> CODE_ENGINE["live-delivery/src/engine.ts:isBudgetExhausted()"]
    CODE_STOP --> CODE_CORE["live-delivery/src/core.ts:beginCd()"]
    CODE_FB --> CODE_CORE
    
    sub6["Sources: live-delivery/src/types.ts, live-delivery/src/core.ts, README.md"]
```
Sources: [live-delivery/src/types.ts:1](), [live-delivery/src/core.ts:1](), [README.md:1]()