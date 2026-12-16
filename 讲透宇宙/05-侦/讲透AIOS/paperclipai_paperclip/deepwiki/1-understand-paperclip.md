<!-- source: DeepWiki mcp.deepwiki.com · repo paperclipai/paperclip · page 1 Understand Paperclip · fetched 2026-11-16 -->

# Understand Paperclip

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [ROADMAP.md](ROADMAP.md)
- [cli/README.md](cli/README.md)
- [cli/src/utils/banner.ts](cli/src/utils/banner.ts)
- [doc/PRODUCT.md](doc/PRODUCT.md)
- [doc/assets/four-pillars-dark.png](doc/assets/four-pillars-dark.png)
- [doc/assets/four-pillars-light.png](doc/assets/four-pillars-light.png)
- [packages/adapters/hermes/README.md](packages/adapters/hermes/README.md)
- [packages/adapters/hermes/src/index.ts](packages/adapters/hermes/src/index.ts)
- [packages/adapters/hermes/src/server/execute.instructions.test.ts](packages/adapters/hermes/src/server/execute.instructions.test.ts)
- [packages/adapters/hermes/src/server/prompt-rendering.test.ts](packages/adapters/hermes/src/server/prompt-rendering.test.ts)
- [packages/plugins/sandbox-providers/novita/README.md](packages/plugins/sandbox-providers/novita/README.md)
- [packages/plugins/sandbox-providers/novita/src/index.ts](packages/plugins/sandbox-providers/novita/src/index.ts)
- [packages/plugins/sandbox-providers/novita/src/manifest.ts](packages/plugins/sandbox-providers/novita/src/manifest.ts)
- [packages/plugins/sandbox-providers/novita/src/plugin.test.ts](packages/plugins/sandbox-providers/novita/src/plugin.test.ts)
- [packages/plugins/sandbox-providers/novita/src/plugin.ts](packages/plugins/sandbox-providers/novita/src/plugin.ts)
- [packages/plugins/sandbox-providers/novita/src/worker.ts](packages/plugins/sandbox-providers/novita/src/worker.ts)
- [packages/plugins/sandbox-providers/novita/tsconfig.json](packages/plugins/sandbox-providers/novita/tsconfig.json)
- [server/src/services/chat-channels/progress-reasons.ts](server/src/services/chat-channels/progress-reasons.ts)
- [server/src/services/chat-channels/publication-replacement.ts](server/src/services/chat-channels/publication-replacement.ts)
- [server/src/services/chat-channels/publications/worker.ts](server/src/services/chat-channels/publications/worker.ts)
- [server/src/services/chat-channels/slack/native-progress.ts](server/src/services/chat-channels/slack/native-progress.ts)
- [server/src/services/chat-channels/slack/public-progress.ts](server/src/services/chat-channels/slack/public-progress.ts)
- [server/src/services/chat-native-progress-policy.ts](server/src/services/chat-native-progress-policy.ts)
- [ui/src/components/task-detail/TaskDetailRelationsPanel.tsx](ui/src/components/task-detail/TaskDetailRelationsPanel.tsx)
- [ui/src/components/task-detail/TaskDetailTasksPanel.test.tsx](ui/src/components/task-detail/TaskDetailTasksPanel.test.tsx)
- [ui/src/components/task-detail/TaskDetailTasksPanel.tsx](ui/src/components/task-detail/TaskDetailTasksPanel.tsx)
- [ui/storybook/prototypes/originating-tasks/OriginatingTasks.tsx](ui/storybook/prototypes/originating-tasks/OriginatingTasks.tsx)
- [ui/storybook/prototypes/originating-tasks/README.md](ui/storybook/prototypes/originating-tasks/README.md)

</details>



This page introduces new contributors to Paperclip by presenting a clear mental model of the system and guiding readers through a targeted route in the handbook. It serves as a high-level roadmap, linking to detailed subsystems without going deep into technical specifics. The goal is to clarify how Paperclip is structured conceptually, how its parts fit together, and where to start exploration depending on your interests or contribution goals.

---

## High-Level Mental Model of Paperclip

At its core, Paperclip is a platform that manages complex work orchestration involving tasks, agents, executions, and integrations with external systems and services. It maintains durable state representing organizational entities (companies, projects, goals), work items (tasks/issues), execution runs, and related artifacts and metadata [doc/PRODUCT.md:13-26]().

The system separates concerns clearly:

- **Control Plane:** Governs policy enforcement such as assignment, concurrency, company isolation, and budgeting. This includes services like `heartbeat.ts` [server/src/services/heartbeat.ts:1-4351]() which orchestrates various background tasks and recovery mechanisms.
- **Execution Layer:** Runs configured agents on tasks, manages runtime environments, logs live activity, and produces deliverables. The `native-session-executor.ts` [server/src/services/native-runtime/native-session-executor.ts:1-14874]() is central to managing native agent sessions.
- **Extension and Integration Layer:** Connects Paperclip to external tools and plugins, manages credentials, and ensures secure access [ROADMAP.md:69-92]().
- **Frontend UI:** Renders the user-facing board with task threads, approvals, and conversation channels [README.md:43-46]().

The persistent state, orchestration logic, agent runtimes, and UI components collaborate through well-defined interfaces and event streams to realize the product vision: a governed, observable, and extensible system for AI-powered task automation and collaboration.

Sources:
- `doc/PRODUCT.md`
- `server/src/services/heartbeat.ts`
- `server/src/services/native-runtime/native-session-executor.ts`
- `ROADMAP.md`
- `README.md`

---

## Conceptual Boundary Map and Exploration Paths

This page links to foundational perspectives to build your understanding of Paperclip’s code and runtime behavior. These child pages cover core domains deeply and are recommended reading for contributors focused on implementation or design improvements:

### Architecture and Repository Map (1.1)

This map presents the running processes, package boundaries, persistence layers, and primary extension points. It helps you locate where key responsibilities live and how to navigate the code repository structure. Understanding this layout is essential before changing or adding features.

For details, see [Architecture and Repository Map](#1.1).

Sources:
- `README.md`

### Domain Model and Invariants (1.2)

This page connects product vocabulary (companies, projects, tasks, goals, runs, sessions) to databases and internal entities. It explains the key invariants Paperclip guarantees to keep data consistent and policies enforced. An issue has at most one assignee, either an agent or a user, but not both [doc/execution-semantics.md:58-64]().

For details, see [Domain Model and Invariants](#1.2).

Sources:
- `doc/execution-semantics.md`

### A Task from Request to Work Product (1.3)

For an end-to-end understanding, this page traces how a user-initiated task flows through Paperclip’s layers: from frontend input to persistent execution, agent orchestration, policy decisions, and final deliverable generation. It anchors mental models in concrete code paths and runtime states. The heartbeat service handles dispatch, recovery, and completion [server/src/services/heartbeat.ts:1-4351]().

For details, see [A Task from Request to Work Product](#1.3).

Sources:
- `server/src/services/heartbeat.ts`

### Projects, Goals, and Workspace Policy (1.4)

This page connects projects, goals, and execution-workspace policy to the task model: what a project owns, how repositories and environments attach, and how policy constrains realized workspaces.

For details, see [Projects, Goals, and Workspace Policy](#1.4).

Sources:
- `doc/PRODUCT.md`

---

## Bridging Natural Language to Code Entities

To help grasp Paperclip’s runtime orchestration and code layout, the following diagrams show how natural language concepts like "Task," "Run," and "Agent" correspond with specific packages, classes, routes, or files in the codebase.

### Overview: From Concepts to Code Areas

```mermaid
flowchart TB
  NL["NaturalLanguageSpace"] -->|RealizedBy| CP["ControlPlane"]
  NL -->|RealizedBy| EX["ExecutionLayer"]
  NL -->|RealizedBy| IN["IntegrationAndPlugins"]
  NL -->|RealizedBy| UI["FrontendUI"]

  CP -.-> DB["DatabasePersistedState"]
  EX -.-> RT["AgentRuntimes"]
  IN -.-> PL["PluginRuntimeAndAPI"]

  CP -->|ImplementedIn| SP["server/* packages"]
  EX -->|ImplementedIn| AD["packages/adapters/*"]
  EX -->|ImplementedIn| RN["server/src/services/native-runtime"]
  IN -->|ImplementedIn| PLG["packages/plugins/*"]
  UI -->|ImplementedIn| UI_PACK["ui/ package"]
```

Sources:
- `server/src/services/heartbeat.ts`
- `server/src/services/recovery/service.ts`
- `server/src/services/native-runtime/native-session-executor.ts`
- `packages/adapters/codex-local`

### Detailed Mapping: Task and Run Lifecycle Code Entities

```mermaid
flowchart LR
  Request["UserTaskRequest"]
  UIComponent["TaskDetailPage"]
  APIRoute["PostIssuesRoute"]
  IssueService["IssueService"]
  HeartbeatService["HeartbeatScheduling"]
  RunDispatchWork["RunDispatchWork"]
  NativeSessionExecutor["NativeSessionExecutor"]
  RunLifecycle["RunLifecycle"]
  RunCompletion["RunCompletion"]
  NativeRunFinalizer["NativeRunFinalizer"]

  Request --> UIComponent
  UIComponent --> APIRoute
  APIRoute --> IssueService
  IssueService --> HeartbeatService
  HeartbeatService --> RunDispatchWork
  RunDispatchWork --> NativeSessionExecutor
  NativeSessionExecutor --> RunLifecycle
  RunLifecycle --> RunCompletion
  RunCompletion --> NativeRunFinalizer
```

Sources:
- `ui/src/routes/board/index.tsx`
- `server/src/routes/issues.ts`
- `server/src/services/issues.ts`
- `server/src/services/heartbeat/scheduling.ts`
- `server/src/services/heartbeat/dispatch-work.js`
- `server/src/services/native-runtime/native-session-executor.ts`
- `server/src/services/heartbeat/run-lifecycle.ts`
- `server/src/services/heartbeat/run-completion.ts`
- `server/src/services/native-runtime/native-run-finalizer.ts`

---

## Child Pages

- [Architecture and Repository Map](#1.1) — Map running processes, package boundaries, persistence, and extension points to the code that owns them.
- [Domain Model and Invariants](#1.2) — Connect the product vocabulary to persisted entities and the invariants a contributor must preserve.
- [A Task from Request to Work Product](#1.3) — Provide the flagship end-to-end code tour from a user's task request to persisted execution, task disposition, and a visible deliverable.
- [Projects, Goals, and Workspace Policy](#1.4) — Connect projects, goals, and execution-workspace policy to the task model: what a project owns, how repositories and environments attach, and how policy constrains realized workspaces.

Sources:
- `server/src/services/heartbeat.ts`
- `doc/execution-semantics.md`
- `doc/PRODUCT.md`

---

