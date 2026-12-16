<!-- source: DeepWiki mcp.deepwiki.com · repo zhu1090093659/dsh-web · extra page Task Board Domain Core & UI · fetched 2026-11-13 -->

# Task Board Domain Core & UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/notes/implemented/bug-fix/2026-09-10-task-board-archive-non-running.i18n.yaml](.agents/notes/implemented/bug-fix/2026-09-10-task-board-archive-non-running.i18n.yaml)
- [.agents/notes/implemented/bug-fix/2026-09-10-task-board-archive-non-running.md](.agents/notes/implemented/bug-fix/2026-09-10-task-board-archive-non-running.md)
- [.agents/notes/implemented/bug-fix/2026-09-10-task-board-archive-non-running.zh.md](.agents/notes/implemented/bug-fix/2026-09-10-task-board-archive-non-running.zh.md)
- [packages/dsh-task-board/README.i18n.yaml](packages/dsh-task-board/README.i18n.yaml)
- [packages/dsh-task-board/README.md](packages/dsh-task-board/README.md)
- [packages/dsh-task-board/README.zh.md](packages/dsh-task-board/README.zh.md)
- [packages/dsh-task-board/src/client/board.module.css](packages/dsh-task-board/src/client/board.module.css)
- [packages/dsh-task-board/src/client/board/NewTaskModal.tsx](packages/dsh-task-board/src/client/board/NewTaskModal.tsx)
- [packages/dsh-task-board/src/client/board/TaskBoard.tsx](packages/dsh-task-board/src/client/board/TaskBoard.tsx)
- [packages/dsh-task-board/src/client/board/TaskCard.tsx](packages/dsh-task-board/src/client/board/TaskCard.tsx)
- [packages/dsh-task-board/src/client/board/TaskDetail.tsx](packages/dsh-task-board/src/client/board/TaskDetail.tsx)
- [packages/dsh-task-board/src/client/index.ts](packages/dsh-task-board/src/client/index.ts)
- [packages/dsh-task-board/src/core/controller.ts](packages/dsh-task-board/src/core/controller.ts)
- [packages/dsh-task-board/src/core/store.ts](packages/dsh-task-board/src/core/store.ts)
- [packages/dsh-task-board/src/core/tasks.ts](packages/dsh-task-board/src/core/tasks.ts)
- [packages/dsh-task-board/src/core/use-cases/task-archive.ts](packages/dsh-task-board/src/core/use-cases/task-archive.ts)
- [packages/dsh-task-board/src/core/use-cases/task-update.ts](packages/dsh-task-board/src/core/use-cases/task-update.ts)
- [packages/dsh-task-board/src/protocol.ts](packages/dsh-task-board/src/protocol.ts)
- [packages/dsh-task-board/tests/archive-controller.spec.ts](packages/dsh-task-board/tests/archive-controller.spec.ts)
- [packages/dsh-task-board/tests/controller.spec.ts](packages/dsh-task-board/tests/controller.spec.ts)
- [packages/dsh-task-board/tests/project-view.spec.tsx](packages/dsh-task-board/tests/project-view.spec.tsx)
- [packages/dsh-task-board/tests/responsive-css.spec.ts](packages/dsh-task-board/tests/responsive-css.spec.ts)
- [packages/dsh-task-board/tests/task-archive.spec.ts](packages/dsh-task-board/tests/task-archive.spec.ts)
- [packages/skins/skin-center/contracts/semantic-attrs-v1.md](packages/skins/skin-center/contracts/semantic-attrs-v1.md)

</details>



## Purpose and Scope

This page documents the core domain logic and user interface implementation for the **Task Board** plugin within the dsh-web codebase. The Task Board provides a **host-authoritative task ledger**, a **kanban-style UI**, and features such as tasks, schedules, tags, project partitioning, and complex execution workflows.

We cover the **BoardController** (the domain orchestrator), task data models and state transitions, the state store, use-cases for task mutations, the protocol interfaces for client-host communication, the React-based kanban components for UI rendering, tags management, and the project partitioning mechanism.

---

## 1. BoardController: Domain Orchestrator

The **BoardController** class is the core orchestrator owning the task ledger state, view state, and driving all modifications through defined use-cases. It handles:

- Managing the in-memory snapshot of tasks, filters, execution options (workspaces, agent presets, models).
- Orchestrating state mutations via actionable use-cases (create/update/delete/schedule/archive/restore).
- Subscribing UI renderers to state changes.
- Persisting task ledger state via an abstracted store interface.
- Mediating navigation awareness with DSH session controller.
- Submitting host-authoritative actions asynchronously over transport.
- Loading initial host ledger snapshot and incremental updates.

Key properties:

- `tasks: TaskRecord[]` – current tasks in-memory.
- `boardOpen: boolean` – UI board open state.
- `archiveView: boolean` – toggle between active/archive task view.
- `selectedTaskId: string|undefined` – currently selected task.
- `executionOptions: ExecutionOptionsSnapshot` – runtime-provided workspaces, presets, models.
- `pendingTaskIds: Set<string>` – IDs of tasks with in-flight mutations.
- `transport?: TaskBoardTransport` – optional Host communication layer.
- `store: TaskStore` – persistent storage implementation.
- `sessions: SessionsControllerFace` – interface to sessions context.

The controller maintains an immutable snapshot view for React UI to subscribe on.

See detailed implementation in [packages/dsh-task-board/src/core/controller.ts:1-169,158-649]().

```mermaid
flowchart TD
  subgraph Host_Ledger
    LedgerFile["$DSH_HOME/task-board/ledger-v2.json"]
  end

  subgraph BoardController
    BC["BoardController"]
    Store["TaskStore interface"]
    Sessions["SessionsControllerFace"]
  end

  subgraph UI_React
    BoardView["TaskBoard React components"]
  end

  Host_Ledger -->|load, save| Store
  Store -->|read/write state| BC
  BC -->|state snapshot| BoardView
  BoardView -->|user actions (create, update, delete)| BC
  BC -->|API actions| Sessions
  BC -->|action sync| LedgerFile
```

**Sources:** packages/dsh-task-board/src/core/controller.ts, packages/dsh-task-board/tests/controller.spec.ts

---

## 2. Task Domain Model and Lifecycle

The core domain model for a task and related entities is defined with immutable pure functions for state transitions.

### TaskRecord Shape and Status

- **TaskStatus:** `backlog | todo | running | done | failed`
- **TaskRecord:** contains properties like `id`, `title`, `description`, `prompt`, `status`, `archivedAt`, optional `freeze` snapshot, `schedule` rules, `handover` bundle, and a list of `tags`.
- **ExecutionRecord:** tracks individual execution attempts (id, sessionId, timestamps, result, error, provenance).
- **ScheduleRule:** cron-based scheduled run definitions per task.
- **TaskTag:** up to 8 tags per task; tags carry name and optional promptPrefix injected into execution prompts.
- **TaskFreeze:** frozen continuation card context snapshot.

### Key Domain Behaviors

- **retainRecentExecutions:** keeps only the latest 20 executions per task.
- **normalizeTags:** cleans persisted tags by trimming, de-duplicating, and validating.
- **isTaskTagList:** strict validation of tags from untrusted input.

Pure task transition functions are provided for mutations: create, update, delete, archive, restore, schedule next run etc.

See model and functions in [packages/dsh-task-board/src/core/tasks.ts:1-157]()

```mermaid
classDiagram
  class TaskRecord {
    +string id
    +string title
    +string description
    +string prompt
    +TaskStatus status
    +number? archivedAt
    +TaskFreeze? freeze
    +ScheduleRule? schedule
    +TaskHandover? handover
    +TaskTag[]? tags
  }

  class ExecutionRecord {
    +string id
    +string? sessionId
    +number startedAt
    +number? endedAt
    +'succeeded'|'failed'|'cancelled'|undefined result
    +string? error
    +string? initiatedBy
    +number? frozenAt
    +string? frozenBy
  }

  class TaskTag {
    +string name
    +string? promptPrefix
  }

  TaskRecord "1" o-- "*" ExecutionRecord : executions
  TaskRecord "*" o-- "*" TaskTag : tags
  TaskRecord "0..1" o-- "1" ScheduleRule : schedule
  TaskRecord "0..1" o-- "1" TaskFreeze : freeze
```

**Sources:** packages/dsh-task-board/src/core/tasks.ts

---

## 3. Task Store

The **TaskStore** interface abstracts persistence backends exposed to the BoardController. It supports:

- `load(): TaskRecord[]` – load all tasks from persistent storage.
- `save(tasks: TaskRecord[]): void` – persist all tasks atomically.

Implementations include in-memory store (for tests) and LocalStorage-based store for client-side persistence.

The store is used by the BoardController to persist mutations and reload ledger state.

See usage in [packages/dsh-task-board/src/core/store.ts](), references in [packages/dsh-task-board/src/core/controller.ts:14-25]()

**Sources:** packages/dsh-task-board/src/core/controller.ts, packages/dsh-task-board/src/core/store.ts

---

## 4. Use-Cases: Domain Transitions

Task domain transitions are modularized into use-case functions imported and applied by the controller:

- `applyCreateTask`
- `applyUpdateTask`
- `applyDeleteTask`
- `applyArchiveTask`
- `applyRestoreTask`
- `applySetSchedule`
- `applyScheduleNextRun`

Each function receives the current task state(s), input data, and produces a new state or errors immutably.

The controller invokes these functions in reaction to user or programmatic actions, then persists the new state.

See source implementations in [packages/dsh-task-board/src/core/use-cases/task-create.ts](), [task-update.ts](), [task-archive.ts](), [task-schedule.ts]() and usage in [packages/dsh-task-board/src/core/controller.ts:16-19]()

**Sources:** packages/dsh-task-board/src/core/controller.ts, packages/dsh-task-board/src/core/use-cases/

---

## 5. Host-Client Protocol

The plugin uses a defined protocol for host-authoritative snapshot synchronization and actions submission. The `TaskBoardTransport` interface abstracts:

- `bootstrap(legacy: TaskRecord[]): Promise<TaskBoardSnapshot>`: initial ledger snapshot loading, with legacy fallback.
- `state(): Promise<TaskBoardSnapshot>`: polling or refresh of current ledger snapshot.
- `action(action: TaskBoardAction, initiator?: string): Promise<TaskBoardSnapshot>`: submit a mutation command, optionally indicating the acting DSH session ID (audit metadata).
- `subscribe(listener: (event?: TaskBoardEventPayload) => void): () => void`: receive incremental events.
- `parseDraft(request: TaskBoardParseRequest, signal?: AbortSignal): Promise<TaskBoardParseDraft>`: optional AI parsing of pasted text into task fields.

This interface enables UI to relay user intentions securely and get authoritative updates from the host runtime.

Refer to the protocol definition in [packages/dsh-task-board/src/protocol.ts]() and the transport usage in [packages/dsh-task-board/src/core/controller.ts:29-43]()

**Sources:** packages/dsh-task-board/src/core/controller.ts, packages/dsh-task-board/src/protocol.ts

---

## 6. React UI Components

The client UI is React-based, driven by BoardController snapshots and user interactions.

### 6.1 Sidebar Entry

- Entry button mounted in the left sidebar.
- Shows icon and label in full mode, icon-only in collapsed rail.
- Clicking opens or closes the main task board view.

See mount and style in [packages/dsh-task-board/src/client/sidebar-entry.ts](), styles in [board.module.css:50-115](),

### 6.2 Task Board View

- A kanban board with 5 columns (`backlog | todo | running | done | failed`).
- Columns contain draggable task cards filtered by search and tags.
- Project partition dropdown to filter by workspace/project.
- Button to create new tasks or register new projects.
- Dedicated "archive view" to show archived tasks.

### 6.3 Task Card

- Shows summary with task title, tags, status dot.
- Color-coded tag badges (consistent color hashing per tag name).
- Selecting a card opens the **Task Detail** panel.

### 6.4 Task Detail

- Full task view: title, description, prompt, freeze snapshot readout.
- Execution history list with individual run details.
- Manual status updates, archive/restore, delete.
- Execution settings pickers for workspace, mode, permission, and model.
- Button to trigger task execution.
- Confirmation dialogs for destructive actions.
  
### 6.5 New Task Modal

- Collects title, description, prompt.
- Allows pasting FREEZE blocks for continuation cards.
- Offers AI parse of pasted text to auto-fill fields via host parseDraft transport.
- Selection of workspace, mode, permission, model.
- Schedule rule editor with cron validation.
- Tag editor component.
- Submits through controller to persist and get host confirmation.

---

### Data Flow in the UI

```mermaid
flowchart LR
  BoardController -->|snapshot| TaskBoard
  TaskBoard -->|select/open| TaskDetail
  TaskDetail -->|update| BoardController
  TaskDetail -->|execute| BoardController
  TaskBoard -->|filter by tags/projects| BoardController
  NewTaskModal -->|create| BoardController
  BoardController -->|persist & sync| HostTransport
  HostTransport -->|confirm & snapshot| BoardController
```

All UI components subscribe to immutable snapshots from the `BoardController` and render reactively. Modifications flow back as commands to the controller.

See component mounts and logic in:

- [packages/dsh-task-board/src/client/index.ts:6-159]()
- [packages/dsh-task-board/src/client/board/TaskBoard.tsx:1-149]()
- [packages/dsh-task-board/src/client/board/TaskDetail.tsx:1-149]()
- [packages/dsh-task-board/src/client/board/NewTaskModal.tsx:1-143]()

Styles are scoped under `data-dsh-taskboard-view` and `data-dsh-plugin="task-board"` with light/dark theme tokens in [board.module.css]().

**Sources:** 
- packages/dsh-task-board/src/client/index.ts
- packages/dsh-task-board/src/client/board/TaskBoard.tsx
- packages/dsh-task-board/src/client/board/TaskDetail.tsx
- packages/dsh-task-board/src/client/board/NewTaskModal.tsx
- packages/dsh-task-board/src/client/board.module.css

---

## 7. Tags

Tasks may have up to 8 tags, each with:

- A unique trimmed name (max 32 chars).
- Optional execution prompt prefix injected at run time.

Features:

- Tag badges on cards.
- Multi-select tag filters in board header.
- Tags colors are deterministic hashed tones; no stored color value.
- Tags with promptPrefix inject instructions into task prompts.
- Tags are editable after first task execution to shape future runs.
- Tag validation and normalization applies on load and update.

Tag filtering logic conjunctively matches all selected labels.

See domain tag type and utilities in [src/core/tasks.ts:98-157](), filtering helpers in [src/client/board/TaskBoard.tsx:33-38]()

```mermaid
graph TB
  TaskRecord -->|has many| TaskTag
  TaskTag -->|name + promptPrefix| Execution Prompt Injection
  TaskBoardUI -->|multi-select tag filter| BoardController
  BoardController -->|tag-based filter| visible tasks
```

**Sources:** packages/dsh-task-board/src/core/tasks.ts, packages/dsh-task-board/src/client/board/TaskBoard.tsx

---

## 8. Project Partitioning

This feature partitions the task board by **DSH projects** (workspaces):

- The board header gains a project dropdown.
- Selecting a project filters tasks to those pinned to that workspace (tasks without pinned workspace show only under "all projects").
- The "new task" form pre-selects the current project as default workspace.
- A "new project" option triggers registering a new host directory workspace at runtime.
- Permissions control whether "register new project" is offered.
- The controller stores available workspace options in its `executionOptions.workspaces`.
- Workspace creation async flow is exposed by the controller.

The partition partitioning implementation leverages workspace controller integration (from the runtime environment) coordinated in the BoardController.

See UI logic and project handling in the board component at [packages/dsh-task-board/src/client/board/TaskBoard.tsx:60-149](), workspace creation code in [src/core/controller.ts:70-83]().

```mermaid
flowchart LR
  RuntimeWorkspaceController --> BoardController["BoardController executionOptions.workspaces"]
  BoardController --> TaskBoardUI["Project Filter Dropdown"]
  TaskBoardUI -->|selection| BoardController
  BoardController -->|filtered tasks| displayedTasks
  TaskBoardUI -->|new project action| BoardController
  BoardController -->|async register workspace| RuntimeWorkspaceController
```

**Sources:** packages/dsh-task-board/src/core/controller.ts, packages/dsh-task-board/src/client/board/TaskBoard.tsx

---

## 9. Semantic Attributes and CSS Conventions

The Task Board defines and uses semantic `data-dsh-part` attributes as part of the dsh-web skin/decoration system for styling and behavioral anchoring:

- `data-dsh-part="sidebar-entry"` on sidebar entry button.
- `data-dsh-part="header"`, `column`, `card`, `detail` on board elements.
- `data-dsh-part="tag-filter"`, `tag-chip`, `tag-badge` for tags.
- `data-dsh-part="project-filter"` on the project partition dropdown element.
- CSS scoped in `board.module.css` applies styles using these attributes.
- Colors and theming follow the base dsh tokens and skin system.
- No global CSS leakage; modular and strict styling is enforced.

The semantic attributes for the board components are part of the broader dsh skin semantic attributes in the skin-center repository `[packages/skins/skin-center/contracts/semantic-attrs-v1.md]`.

```mermaid
graph LR
  UIElement1["Sidebar entry"] --> |data-dsh-part="sidebar-entry"| CSSStyles
  UIElement2["Board header"] --> |data-dsh-part="header"| CSSStyles
  UIElementN["Tag filter"] --> |data-dsh-part="tag-filter"| CSSStyles
  CSSStyles --> ThemeTokens["--dsw-* tokens"]
```

**Sources:** packages/dsh-task-board/src/client/board.module.css, packages/skins/skin-center/contracts/semantic-attrs-v1.md

---

# Summary Mermaid Diagram: Natural Language to Code Entities

```mermaid
flowchart TB
  %% Natural Language Layer
  subgraph Natural_Language_Space
    TaskBoard["Task Board"]
    Tasks["Tasks"]
    Tags["Tags"]
    Projects["Project Partition"]
    Schedule["Scheduling"]
    UI["User Interface"]
  end

  %% Code Entity Layer
  subgraph Code_Entity_Space
    BoardController[/"BoardController\n(src/core/controller.ts)"/]
    TasksModel[/"TaskRecord, ExecutionRecord\n(src/core/tasks.ts)"/]
    UseCases["Use-cases\n(task-create/update/delete/archive/schedule)\n(src/core/use-cases/)"]
    TaskStore["TaskStore Interface\n(src/core/store.ts)"]
    HostTransport["TaskBoardTransport\n(src/core/controller.ts)"]
    Protocol["Protocol Types\n(src/protocol.ts)"]
    BoardUI["React Kanban Components\n(src/client/board/*.tsx)"]
    SidebarEntry["Sidebar Entry\n(src/client/sidebar-entry.ts)"]
    TagManagement["Tag Filtering\n(src/client/board/TaskBoard.tsx)"]
    ProjectPartition["Project Partition\n(src/client/board/TaskBoard.tsx, core/controller.ts)"]
    CSSModule["Scoped CSS\n(board.module.css)"]
    SemanticAttrs["Semantic Attributes\n(skin-center/contracts/semantic-attrs-v1.md)"]
  end

  %% Edges illustrating mapping
  TaskBoard --> BoardController
  Tasks --> TasksModel
  Tasks --> UseCases
  Tasks --> TaskStore
  Tasks --> HostTransport
  Tags --> TagManagement
  Projects --> ProjectPartition
  Schedule --> UseCases
  Schedule --> BoardController
  UI --> BoardUI
  UI --> SidebarEntry
  UI --> CSSModule
  UI --> SemanticAttrs

  BoardController --> HostTransport
  BoardController --> TaskStore
  BoardController --> UseCases
  BoardController --> BoardUI
  BoardUI --> CSSModule
  BoardUI --> SemanticAttrs
```

---

# References

- packages/dsh-task-board/src/core/controller.ts
- packages/dsh-task-board/src/core/tasks.ts
- packages/dsh-task-board/src/core/store.ts
- packages/dsh-task-board/src/core/use-cases/
- packages/dsh-task-board/src/protocol.ts
- packages/dsh-task-board/src/client/index.ts
- packages/dsh-task-board/src/client/board/TaskBoard.tsx
- packages/dsh-task-board/src/client/board/TaskDetail.tsx
- packages/dsh-task-board/src/client/board/NewTaskModal.tsx
- packages/dsh-task-board/src/client/board.module.css
- packages/skins/skin-center/contracts/semantic-attrs-v1.md
- packages/dsh-task-board/tests/controller.spec.ts

---

