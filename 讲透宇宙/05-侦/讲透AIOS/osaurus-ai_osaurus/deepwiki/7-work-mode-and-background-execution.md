<!-- source: DeepWiki mcp.deepwiki.com · repo osaurus-ai/osaurus · page 7 Work Mode and Background Execution · fetched 2026-11-16 -->

# Work Mode and Background Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Packages/OsaurusCore/Folder/ChatFolderState.swift](Packages/OsaurusCore/Folder/ChatFolderState.swift)
- [Packages/OsaurusCore/Managers/BackgroundTaskManager.swift](Packages/OsaurusCore/Managers/BackgroundTaskManager.swift)
- [Packages/OsaurusCore/Managers/ExecutionContext.swift](Packages/OsaurusCore/Managers/ExecutionContext.swift)
- [Packages/OsaurusCore/Managers/WatcherManager.swift](Packages/OsaurusCore/Managers/WatcherManager.swift)
- [Packages/OsaurusCore/Models/BackgroundTaskModels.swift](Packages/OsaurusCore/Models/BackgroundTaskModels.swift)
- [Packages/OsaurusCore/Models/Chat/DispatchRequest.swift](Packages/OsaurusCore/Models/Chat/DispatchRequest.swift)
- [Packages/OsaurusCore/Models/DirectoryFingerprint.swift](Packages/OsaurusCore/Models/DirectoryFingerprint.swift)
- [Packages/OsaurusCore/Subagent/DelegatedRunContract.swift](Packages/OsaurusCore/Subagent/DelegatedRunContract.swift)
- [Packages/OsaurusCore/Subagent/SubagentModelResolution.swift](Packages/OsaurusCore/Subagent/SubagentModelResolution.swift)
- [Packages/OsaurusCore/Tests/Subagent/DelegatedModelOverrideTests.swift](Packages/OsaurusCore/Tests/Subagent/DelegatedModelOverrideTests.swift)

</details>



Work Mode and Background Execution form Osaurus's autonomous, multi-step task execution infrastructure. While standard chat handles conversational queries, Work Mode decomposes user requests into issues, runs iterative loops, and executes background tasks via `BackgroundTaskManager` and `ExecutionContext` without requiring an open window [Packages/OsaurusCore/Managers/BackgroundTaskManager.swift:5-8](), [Packages/OsaurusCore/Managers/ExecutionContext.swift:5-7]().

This is a parent page providing a high-level overview. For deep technical details, see the child pages:
- [Work Session and Execution Engine](#7.1) — Document the work/execution engine and delegate callbacks, clarification flows, and artifact viewing.
- [Issue and Task Management](#7.2) — Document issue/task lifecycle, dependency blocking, decomposition, and persistence.
- [Background Tasks, Execution Contexts, and Folder Scope](#7.3) — Document `BackgroundTaskManager`, `ExecutionContext`, `ChatFolderState`, and security-scoped bookmarks.

---

## Overview

The autonomous execution architecture bridges user intents with long-running, window-free operations. Tasks can be dispatched from schedules, shortcuts, HTTP endpoints, plugins, or filesystem watchers, running asynchronously and independently of UI windows [Packages/OsaurusCore/Managers/BackgroundTaskManager.swift:5-8]().

Osaurus supports this execution by layering several key components to encapsulate task tracking, execution context, and working folder scoping.

### Architecture Overview

| Subsystem              | Primary Class / Actor          | Role                                                                                           |
|------------------------|-------------------------------|------------------------------------------------------------------------------------------------|
| Background Management  | `BackgroundTaskManager`       | Single owner of all dispatched chat tasks; drives sidebar activity, manages task lifecycle and completion signaling |
| Headless Execution      | `ExecutionContext`             | Window-free execution primitive that owns a `ChatSession` and runs it headlessly, supporting lazy window creation when needed |
| Folder Scope            | `ChatFolderState`              | Session-scoped working-folder state owning security-scoped bookmarks, folder access, and built `FolderContext` for prompt composition |
| Task-Local Binding      | `ChatExecutionContext`         | Carries session state, run scopes, and Active permissions through tool execution and task dispatch |

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserIntent["User Intent"]
        BackgroundTrigger["Schedule / Shortcut / HTTP / Plugin / Watcher Trigger"]
        FolderSelection["Folder Selection"]
    end
    subgraph "Code Entity Space"
        BkgMgr["BackgroundTaskManager"]
        ExecCtx["ExecutionContext"]
        FolderState["ChatFolderState"]
        ExecCtx --> BkgMgr
        FolderSelection --> FolderState
        BackgroundTrigger --> BkgMgr
    end
    UserIntent --> BackgroundTrigger
```

Sources: [Packages/OsaurusCore/Managers/BackgroundTaskManager.swift:78-80](), [Packages/OsaurusCore/Managers/ExecutionContext.swift:5-7](), [Packages/OsaurusCore/Folder/ChatFolderState.swift:5-10](), [Packages/OsaurusCore/Folder/ChatExecutionContext.swift:99-108]()

---

## 7.1. Work Session and Execution Engine

The Work Session and Execution Engine coordinate the autonomous multi-step execution of AI agent tasks. They handle iterative processes involving tool calls, clarifications, artifact generation, and response streaming.

This system manages execution states transitioning between queued, running, waiting for user input, and terminal statuses. It also supports integrating clarifications in the flow, managing undo for file operations, and switching `ChatWindowState` modes dynamically as execution progresses.

Interactions with `BackgroundTaskManager` allow these sessions to run headlessly or with UI-attached windows as tabs. Completion, cancellation, or failure events are centrally tracked.

For comprehensive details on delegate callbacks during work sessions, clarification handling, artifact viewing, file operation undo, and UI mode switching, see [Work Session and Execution Engine](#7.1).

Sources: [Packages/OsaurusCore/Managers/BackgroundTaskManager.swift:5-8]()

---

## 7.2. Issue and Task Management

Osaurus models multi-step work as discrete issues or tasks, tracked with explicit lifecycle states and transitions. The robust task manager supports decomposition, dependency blocking, and handoff context for collaborative, incremental work.

### Task Status Lifecycle and Transitions

Tasks progress through a defined state machine independently of UI presence:

- `queued` — Task accepted but awaiting execution slot
- `running` — Actively executing task
- `waitingForInput` — Paused awaiting user input (clarification)
- `completed` — Successful completion with summary
- `failed` — Completion with error
- `cancelled` — Early cancellation

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserTask["User Request"]
        TaskDone["Completed Summary"]
    end
    subgraph "Code Entity Space"
        Queued["BackgroundTaskStatus.queued"]
        Running["BackgroundTaskStatus.running"]
        Waiting["BackgroundTaskStatus.waitingForInput"]
        Completed["BackgroundTaskStatus.completed"]
        Failed["BackgroundTaskStatus.failed"]
        Cancelled["BackgroundTaskStatus.cancelled"]
        UserTask --> Queued
        Queued --> Running
        Running --> Waiting
        Waiting --> Running
        Running --> Completed
        Running --> Failed
        Queued --> Cancelled
        Running --> Cancelled
        Completed -.-> TaskDone
    end
```

Tasks are persistently stored backed by `AgentDatabase` instances, enabling restoration and management across application sessions.

For detailed coverage of issue/task lifecycle, status transitions, dependency blocking, decomposition, handoff context, and `AgentDatabase`-backed persistence, see [Issue and Task Management](#7.2).

Sources: [Packages/OsaurusCore/Models/BackgroundTaskModels.swift:13-38]()

---

## 7.3. Background Tasks, Execution Contexts, and Folder Scope

This layer handles headless or background AI task execution detached from any visible chat window.

### Background Task Management

`BackgroundTaskManager` is the single owner of all dispatched chat tasks running in the background. It manages task queueing under concurrency limits, adoption of detached tasks, and event buffering until windows are available. It persists completions as Activity tabs and sustains power assertions while active [Packages/OsaurusCore/Managers/BackgroundTaskManager.swift:78-160]().

### Execution Contexts

`ExecutionContext` provides a lightweight runtime environment for window-free chat tasks. It instantiates and owns a `ChatSession` headlessly, applying session state and delegation budgets/clamps as needed. It supports both local agent runs and Mode 2 shared workspace agent runs [Packages/OsaurusCore/Managers/ExecutionContext.swift:16-166]().

### Working Folder Scoping

Every chat session can own its own `ChatFolderState`, managing its active working folder securely via macOS security-scoped bookmarks. This ensures permissions and context for folder-level tools and prompt composition are properly isolated per session. Folder selection integrates with the UI folder picker for user-driven folder assignment [Packages/OsaurusCore/Folder/ChatFolderState.swift:5-169]().

### Folder and Background Execution Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
        FolderPick["User selects folder"]
        BackgroundRun["Agent runs background task"]
    end
    subgraph "Code Entity Space"
        FolderState["ChatFolderState.setFolder(...)"]
        Bookmark["Bookmark Data"]
        FolderContext["FolderContext (Built)"]
        ExecCtx["ExecutionContext (headless run)"]
        BkgMgr["BackgroundTaskManager (manages queue and execution)"]

        FolderPick --> FolderState
        FolderState --> Bookmark
        FolderState --> FolderContext
        BackgroundRun --> ExecCtx
        ExecCtx --> BkgMgr
    end
```

### Additional Folder State Features
- Secures folder access with automatic balanced `startAccessingSecurityScopedResource()` and stopping on clear or deinit.
- Persists bookmarks with the owning chat session for durable folder recall.
- Manages lazy registration of folder-scoped tools that resolve the current execution scope folder at runtime.
- Integrates with `RecentFoldersStore` for quick access to previously used folders.

For complete documentation of background task queueing, execution context usage, folder scope management, security-scoped bookmarks, and folder tools, see [Background Tasks, Execution Contexts, and Folder Scope](#7.3).

Sources: [Packages/OsaurusCore/Managers/BackgroundTaskManager.swift:78-160](), [Packages/OsaurusCore/Managers/ExecutionContext.swift:16-166](), [Packages/OsaurusCore/Folder/ChatFolderState.swift:21-169](), [Packages/OsaurusCore/Folder/RecentFoldersStore.swift:18-21]()

---

# Summary

Osaurus's Work Mode and Background Execution subsystems enable autonomous, multi-turn AI workflows spanning from user-initiated scheduling or event triggers, through durable task tracking, to efficient headless execution with secure working directories.

This high-level infrastructure separates concerns cleanly:

- **BackgroundTaskManager** orchestrates task lifecycles, concurrency, and UI visibility.
- **ExecutionContext** runs chat sessions without windows, handling agent binding and delegation budgets.
- **ChatFolderState** manages per-session folder permissions and context for safe, scoped autonomy.

Together, these systems provide a robust platform for running AI agents in the background or foreground with consistent, composable context and resource management.

For implementation details, developer-oriented designs, and extensibility, explore the dedicated child pages linked above.

---

---

