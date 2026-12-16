<!-- source: DeepWiki mcp.deepwiki.com · repo Yeachan-Heo/oh-my-codex · page 8 State and Persistence · fetched 2026-11-19 -->

# State and Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/modes/base.ts](src/modes/base.ts)
- [src/ralplan/__tests__/advisory-activation.test.ts](src/ralplan/__tests__/advisory-activation.test.ts)
- [src/ralplan/advisory-activation-verifier.ts](src/ralplan/advisory-activation-verifier.ts)
- [src/ralplan/advisory-activation.ts](src/ralplan/advisory-activation.ts)
- [src/state/__tests__/operations.test.ts](src/state/__tests__/operations.test.ts)
- [src/state/__tests__/skill-active.test.ts](src/state/__tests__/skill-active.test.ts)
- [src/state/operations.ts](src/state/operations.ts)
- [src/state/skill-active.ts](src/state/skill-active.ts)

</details>



## Purpose and Scope

This document describes oh-my-codex's file-based persistence architecture, including state file organization, locking mechanisms, directory-based leases, and atomic write patterns. It covers how OMX manages durable state across single-agent sessions, team mode coordination, and workflow execution.

For details on the specific directory structure, path resolution utilities, and team scoping, see [State File Architecture](#8.1). For concurrency control, directory-based locks, mode binding leases, and file durability/fsync, see [Locking, Durability and Concurrency](#8.2). For session files, mode state contexts, handoff carriers, and `skill-active-state.json`, see [Session and Mode State](#8.3).

---

## Persistence Architecture Overview

OMX uses a file-based, directory-organized persistence model designed for multi-process coordination without an external database dependency [src/mcp/state-paths.ts:1-7](). State is primarily stored within the `.omx/` directory of a project, which serves as the local authority for runtime data [src/mcp/state-paths.ts:12-26]().

Title: "State Persistence and Scoping Architecture"
```mermaid
graph TB
    subgraph "Natural Language Space"
        A["Global Project State Root"]
        B["Session-Scoped State Isolation"]
        C["Active Skill Registry"]
    end
    
    subgraph "Code Entity Space"
        D["getBaseStateDir() src/mcp/state-paths.ts:12-18"]
        E["resolveWritableStateScope() src/mcp/state-paths.ts:19-25"]
        F["writeSkillActiveStateCopies() src/state/skill-active.ts:15-18"]
    end
    
    A --> D
    B --> E
    C --> F
```
Sources: [src/mcp/state-paths.ts:12-25](), [src/state/skill-active.ts:15-18]()

---

## State Hierarchy and Scoping

State is resolved based on a hierarchy of scopes: Root (Global) and Session-specific subdirectories [src/mcp/state-paths.ts:12-18]().

- **Root Scope**: Shared across all sessions in a project, located in `.omx/state/` [src/mcp/state-paths.ts:12-18]().
- **Session Scope**: Isolated to a specific execution session, located under `.omx/state/sessions/{session_id}/` [src/mcp/state-paths.ts:19-26]().

The system determines active scope via path resolution utilities such as `resolveWritableStateScope` and `resolveRuntimeStateScope` [src/mcp/state-paths.ts:18-20](). When a session identifier is present, state operations prioritize session-specific directories while falling back to root structures for backwards compatibility.

For details, see [State File Architecture](#8.1).

Sources: [src/mcp/state-paths.ts:12-26]()

---

## Mode State Management and Entities

OMX tracks operational progress across standardized workflow modes (e.g., `ralph`, `autopilot`, `team`, `ralplan`, `deep-interview`) using JSON state projections [src/state/operations.ts:67-78]().

| Mode | State File | Primary Responsibility |
|------|------------|------------------------|
| **Ralph** | `ralph-state.json` | Tracks planning phases, iterations, and owner session IDs [src/modes/base.ts:141-145]() |
| **Autopilot** | `autopilot-state.json` | Manages sequential pipeline execution and stage progress [src/modes/base.ts:43-56]() |
| **Team** | `team-state.json` | Tracks high-level team status, workers, and phase [src/modes/base.ts:43-56]() |
| **Ralplan** | `ralplan-state.json` | Governs advisory and active planning workflows [src/ralplan/advisory-activation-verifier.ts:85-90]() |
| **Skill Active** | `skill-active-state.json` | Global registry of currently running skills and active sessions [src/state/skill-active.ts:11-13]() |

For details, see [Session and Mode State](#8.3).

Sources: [src/modes/base.ts:43-56](), [src/state/skill-active.ts:11-13](), [src/ralplan/advisory-activation-verifier.ts:85-90]()

---

## Concurrency, Locking, and Durability

To prevent state corruption in multi-process environments, OMX enforces strict transaction boundaries and atomic file operations across all state writers.

Title: "Atomic State Write and Transaction Lifecycle"
```mermaid
graph TB
    subgraph "Natural Language Space"
        G["Single-Writer Invariant Enforcement"]
        H["Atomic Temporary File Replacement"]
        I["Explicit Mode State Sync"]
    end
    
    subgraph "Code Entity Space"
        J["withStateFileWriteTransaction() src/state/operations.ts:58-60"]
        K["writeAtomicFile() src/state/operations.ts:157-166"]
        L["syncExplicitSessionModeState() src/state/operations.ts:116-151"]
    end
    
    G --> J
    H --> K
    I --> L
```
Sources: [src/state/operations.ts:58-166]()

Every mode projection writer must route through `writeStateFile`, which acquires a mode binding lease lock before executing `writeAtomicFile` via a temporary file rename pattern [src/state/operations.ts:97-166](). Regular files and directory descriptors are verified before syncing state to disk.

For details, see [Locking, Durability and Concurrency](#8.2).

Sources: [src/state/operations.ts:97-166]()

---

