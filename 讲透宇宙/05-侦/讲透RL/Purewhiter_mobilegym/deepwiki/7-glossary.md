<!-- source: DeepWiki mcp.deepwiki.com · repo Purewhiter/mobilegym · page 7 Glossary · fetched 2026-12-07 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/designing-bench-task/SKILL.md](.claude/skills/designing-bench-task/SKILL.md)
- [.claude/skills/testing-bench-task/SKILL.md](.claude/skills/testing-bench-task/SKILL.md)
- [.claude/skills/writing-bench-task-judge/SKILL.md](.claude/skills/writing-bench-task-judge/SKILL.md)
- [.env.example](.env.example)
- [.gitignore](.gitignore)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [apps/Alipay/manifest.ts](apps/Alipay/manifest.ts)
- [apps/Alipay/navigation.declaration.ts](apps/Alipay/navigation.declaration.ts)
- [apps/Alipay/state.ts](apps/Alipay/state.ts)

</details>



This glossary defines codebase-specific terms, abbreviations, and domain concepts used across the MobileGym project. It serves as a technical reference for onboarding engineers to understand the mapping between simulated mobile concepts and their implementation in the React/Python stack.

## Core Architectural Terms

| Term | Definition | Code Pointer |
|:---|:---|:---|
| **Activity** | A single screen or UI component within a Task. A Task can maintain a stack of Activities. | [os/TaskManager.ts:14-22]() |
| **AppId** | A unique string identifier for an application (e.g., `alipay`, `settings`). | [os/types.ts:1-5]() |
| **Content Provider** | A service that manages access to a structured set of data (Contacts, SMS, Media). | [os/OsStateStore.ts:30-40]() |
| **Intent** | An abstract description of an operation to be performed, used for cross-app communication. | [os/IntentResolver.ts:10-25]() |
| **Runtime Overlay** | The volatile Zustand state of an app that is captured in snapshots but reset on environment reload. | [os/AppStateRegistry.ts:5-15]() |
| **Shadow History** | A manual tracking of the `MemoryRouter` stack used to implement `popTo` and `finishActivity`. | [os/utils/memoryHistoryTracker.ts:1-10]() |
| **Task** | A "running instance" of an app in the OS, containing one or more Activities. | [os/TaskManager.ts:24-35]() |
| **World Data** | Static or large read-only JSON datasets (e.g., `defaults.json`) that are not part of the state snapshot. | [apps/Alipay/state.ts:83-84]() |

**Sources:** [os/TaskManager.ts](), [os/types.ts](), [os/IntentResolver.ts](), [os/AppStateRegistry.ts](), [apps/Alipay/state.ts]()

---

## OS Layer Concepts

### System Services
The simulator provides a set of "Services" that apps must use instead of native browser APIs to ensure determinism and allow the benchmark to control environmental factors.

*   **TimeService**: Replaces `new Date()` and `Date.now()`. Essential for tasks involving timestamps or scheduling. [os/TimeService.ts:1-15]()
*   **BackDispatcher**: Manages the hardware "Back" button logic using a priority-based registration system. [os/BackDispatcher.ts:10-30]()
*   **TaskManager**: Handles the lifecycle of Tasks and Activities, including `launchMode` logic. [os/TaskManager.ts:40-60]()

### State & Persistence
The OS state is split into **Persistent** (survives reloads) and **Volatile** (lost on reload).

*   **OsStateStore**: The central repository for hardware settings (Battery, Network), permissions, and provider data. [os/OsStateStore.ts:50-70]()
*   **Storage Isolation**: A mechanism to prevent cross-contamination between benchmark runs by isolating `localStorage` based on tab or load. [.env.example:65-70]()

**Sources:** [os/TimeService.ts](), [os/BackDispatcher.ts](), [os/TaskManager.ts](), [os/OsStateStore.ts](), [.env.example]()

---

## Benchmark Layer (bench_env)

### The CRUD Model
A methodology for classifying tasks to determine the correct evaluation strategy in `check_goals()`.

| CRUD Type | Strategy | Code Implementation Pattern |
|:---|:---|:---|
| **Create** | Diff | Compare `init` vs `current` state; verify new item existence. |
| **Delete** | Diff | Verify target ID exists in `init` but is absent in `current`. |
| **Modify** | Lookup | Use `init` to resolve identity; use `current` to verify the change. |
| **Query** | Read | Read ground truth from `init`; compare against `input.answer`. |

### Evaluation Entities
*   **JudgeInput**: Data structure passed to the judge containing `apps_init`, `apps` (final), `os_init`, `os`, and the agent's `answer`. [bench_env/docs/REFERENCE.md]()
*   **match_value**: A fuzzy matcher that extracts numbers or substrings from natural language responses. [.claude/skills/testing-bench-task/SKILL.md:14-24]()
*   **expected_changes**: A list of state paths that are allowed to change; used to detect unintended side effects. [bench_env/docs/REFERENCE.md]()

**Sources:** [.claude/skills/writing-bench-task-judge/SKILL.md:23-35](), [.claude/skills/testing-bench-task/SKILL.md](), [bench_env/docs/REFERENCE.md]()

---

## Navigation Artifacts
MobileGym uses a declarative navigation system. Artifacts are generated from `navigation.declaration.ts` files.

*   **Nav Graph**: A JSON representation of all possible routes and transitions within an app. [scripts/build_nav_artifacts.mjs:38-42]()
*   **Action Tasks**: A generated list of atomic UI actions (clicks, toggles) used for training or automated exploration. [scripts/build_nav_artifacts.mjs:42-44]()

**Sources:** [scripts/build_nav_artifacts.mjs](), [AGENTS.md:24-35]()

---

## System Architecture Diagram

This diagram bridges the Natural Language concepts of the mobile environment to the specific Code Entities that implement them.

### Natural Language to Code Entity Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserAction["User Interaction (Tap/Type)"]
        SysEvent["System Event (Back Button)"]
        AppState["App State (Balance/Settings)"]
        CrossApp["App Switching (Intent)"]
    end

    subgraph "Code Entity Space"
        InputAPI["window.__SIM_INPUT__"]
        BackDisp["BackDispatcher.ts"]
        Store["Zustand Store (state.ts)"]
        IntentRes["IntentResolver.ts"]
        TaskMgr["TaskManager.ts"]
    end

    UserAction --> InputAPI
    SysEvent --> BackDisp
    AppState --> Store
    CrossApp --> IntentRes
    IntentRes --> TaskMgr
```
**Sources:** [AGENTS.md:7-10](), [os/TaskManager.ts](), [os/BackDispatcher.ts](), [os/IntentResolver.ts]()

---

## Task Evaluation Data Flow

This diagram illustrates how a benchmark task moves from initialization to judging, highlighting the role of state snapshots.

### Benchmark Data Flow
```mermaid
sequenceDiagram
    participant Runner as bench_env/run.py
    participant Sim as Browser Simulator
    participant Task as BaseTask (_prepare)
    participant Judge as check_goals()

    Runner->>Sim: reset()
    Task->>Sim: Inject World Data / Init State
    Sim-->>Runner: Capture apps_init / os_init
    Runner->>Sim: Execute Agent Trajectory
    Sim-->>Runner: Capture final apps / os
    Runner->>Judge: Pass JudgeInput (init + final)
    Note over Judge: Apply CRUD Strategy
    Judge-->>Runner: Return JudgeResult (passed: bool)
```
**Sources:** [.claude/skills/writing-bench-task-judge/SKILL.md:88-96](), [.claude/skills/designing-bench-task/SKILL.md:30-40]()