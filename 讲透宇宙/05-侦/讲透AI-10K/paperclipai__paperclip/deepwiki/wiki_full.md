# Page: Understand Paperclip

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

# Page: Architecture and Repository Map

# Architecture and Repository Map

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/honeycomb-tracing/SKILL.md](.agents/skills/honeycomb-tracing/SKILL.md)
- [.agents/skills/honeycomb-tracing/agents/openai.yaml](.agents/skills/honeycomb-tracing/agents/openai.yaml)
- [.agents/skills/honeycomb-tracing/references/ci.md](.agents/skills/honeycomb-tracing/references/ci.md)
- [.agents/skills/honeycomb-tracing/references/runtime.md](.agents/skills/honeycomb-tracing/references/runtime.md)
- [.agents/skills/honeycomb-tracing/references/trace-design.md](.agents/skills/honeycomb-tracing/references/trace-design.md)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/scripts/check-pr-coauthors.mjs](.github/scripts/check-pr-coauthors.mjs)
- [.github/scripts/check-pr-dedup-search.mjs](.github/scripts/check-pr-dedup-search.mjs)
- [.github/scripts/check-pr-linked-issue.mjs](.github/scripts/check-pr-linked-issue.mjs)
- [.github/scripts/check-pr-release-bootstrap.mjs](.github/scripts/check-pr-release-bootstrap.mjs)
- [.github/scripts/run-quality-gates.mjs](.github/scripts/run-quality-gates.mjs)
- [.github/scripts/tests/check-pr-coauthors.test.mjs](.github/scripts/tests/check-pr-coauthors.test.mjs)
- [.github/scripts/tests/check-pr-dedup-search.test.mjs](.github/scripts/tests/check-pr-dedup-search.test.mjs)
- [.github/scripts/tests/check-pr-linked-issue.test.mjs](.github/scripts/tests/check-pr-linked-issue.test.mjs)
- [.github/scripts/tests/check-pr-release-bootstrap.test.mjs](.github/scripts/tests/check-pr-release-bootstrap.test.mjs)
- [.greptile/files.json](.greptile/files.json)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [cli/CHANGELOG.md](cli/CHANGELOG.md)
- [cli/package.json](cli/package.json)
- [doc/execution-semantics.md](doc/execution-semantics.md)
- [doc/run-log-events.md](doc/run-log-events.md)
- [doc/spec/agents-runtime.md](doc/spec/agents-runtime.md)
- [doc/testing-native-remote-continuity.md](doc/testing-native-remote-continuity.md)
- [docs/agents-runtime.md](docs/agents-runtime.md)
- [docs/specs/agent-config-ui.md](docs/specs/agent-config-ui.md)
- [packages/adapter-utils/CHANGELOG.md](packages/adapter-utils/CHANGELOG.md)
- [packages/adapter-utils/package.json](packages/adapter-utils/package.json)
- [packages/adapters/claude-local/CHANGELOG.md](packages/adapters/claude-local/CHANGELOG.md)
- [packages/adapters/claude-local/package.json](packages/adapters/claude-local/package.json)
- [packages/adapters/codex-local/CHANGELOG.md](packages/adapters/codex-local/CHANGELOG.md)
- [packages/adapters/codex-local/package.json](packages/adapters/codex-local/package.json)
- [packages/db/CHANGELOG.md](packages/db/CHANGELOG.md)
- [packages/db/package.json](packages/db/package.json)
- [packages/shared/CHANGELOG.md](packages/shared/CHANGELOG.md)
- [packages/shared/package.json](packages/shared/package.json)
- [packages/shared/src/telemetry/readme-contract.test.ts](packages/shared/src/telemetry/readme-contract.test.ts)
- [rules/README.md](rules/README.md)
- [rules/api-route-expectations.mdc](rules/api-route-expectations.mdc)
- [rules/company-scope-exceptions.mdc](rules/company-scope-exceptions.mdc)
- [rules/data-paths.mdc](rules/data-paths.mdc)
- [rules/product-harness-responsibility.mdc](rules/product-harness-responsibility.mdc)
- [rules/pull-request-review.mdc](rules/pull-request-review.mdc)
- [rules/sleep-aware-background-work.mdc](rules/sleep-aware-background-work.mdc)
- [rules/ui-render-cost.mdc](rules/ui-render-cost.mdc)
- [scripts/bootstrap-npm-package.mjs](scripts/bootstrap-npm-package.mjs)
- [scripts/bootstrap-npm-package.test.mjs](scripts/bootstrap-npm-package.test.mjs)
- [scripts/check-release-package-bootstrap.mjs](scripts/check-release-package-bootstrap.mjs)
- [scripts/check-release-package-bootstrap.test.mjs](scripts/check-release-package-bootstrap.test.mjs)
- [server/CHANGELOG.md](server/CHANGELOG.md)
- [server/package.json](server/package.json)
- [server/scripts/benchmark-upgrade-readiness.ts](server/scripts/benchmark-upgrade-readiness.ts)
- [server/src/services/heartbeat/upgrade-readiness-header-memo.test.ts](server/src/services/heartbeat/upgrade-readiness-header-memo.test.ts)
- [server/src/services/heartbeat/upgrade-readiness.test.ts](server/src/services/heartbeat/upgrade-readiness.test.ts)
- [server/src/services/heartbeat/upgrade-readiness.ts](server/src/services/heartbeat/upgrade-readiness.ts)
- [server/src/services/native-runtime/native-controller-recovery-inventory.ts](server/src/services/native-runtime/native-controller-recovery-inventory.ts)
- [server/src/services/native-runtime/native-recovered-owner-followup.test.ts](server/src/services/native-runtime/native-recovered-owner-followup.test.ts)
- [server/src/services/native-runtime/native-restart-recovery.test.ts](server/src/services/native-runtime/native-restart-recovery.test.ts)
- [server/src/services/native-runtime/native-restart-recovery.ts](server/src/services/native-runtime/native-restart-recovery.ts)
- [server/src/services/native-runtime/native-runner-restart-recovery.integration.test.ts](server/src/services/native-runtime/native-runner-restart-recovery.integration.test.ts)
- [server/src/services/native-runtime/native-session-executor.test.ts](server/src/services/native-runtime/native-session-executor.test.ts)
- [server/src/services/native-runtime/native-session-executor.ts](server/src/services/native-runtime/native-session-executor.ts)
- [server/src/services/native-runtime/native-session-root-entries.test.ts](server/src/services/native-runtime/native-session-root-entries.test.ts)
- [server/src/services/native-runtime/native-session-root-entries.ts](server/src/services/native-runtime/native-session-root-entries.ts)

</details>



## Purpose and Scope

This page provides a contributor's map of the Paperclip control plane, documenting how task ownership, execution runs, recovery coordination, and persistence map to the codebase. In Paperclip's API and persistence schemas, user-facing tasks are typically referred to as issues [doc/execution-semantics.md:7-20](). 

The control plane is implemented across modular Node.js packages and Express services. The primary packages and directory boundaries defined in the repository map include:
- `server/`: Express REST API and orchestration services [AGENTS.md:54-54]()
- `ui/`: React and Vite board UI [AGENTS.md:55-55]()
- `packages/db/`: Drizzle ORM schema, migrations, and database clients [AGENTS.md:56-56]()
- `packages/shared/`: Shared types, constants, validators, and API path definitions [AGENTS.md:57-57]()
- `packages/adapters/`: Agent adapter implementations (e.g., Claude, Codex, Cursor) [AGENTS.md:58-58]()
- `cli/`: `paperclipai` CLI package and command handlers [AGENTS.md:63-63]()

Sources: [doc/execution-semantics.md:7-20](), [AGENTS.md:54-63]()

## Mental Model: The Control Plane Coordinates Work

Paperclip separates four distinct concepts that govern automated and human workflows: structure (parent/sub-issue hierarchies), dependency (blocker relationships), ownership (assignee agent or human), and execution (active heartbeat and runtime processes) [doc/execution-semantics.md:13-20](). An assignee expresses ownership, whereas a run represents execution [doc/execution-semantics.md:13-20](). Crucially, an agent-owned task in `in_progress` requires an execution path, but a successful run does not by itself establish that the task is complete [doc/execution-semantics.md:105-135]().

The coordinator entry point (`server/src/services/heartbeat.ts`) composes distinct subsystems for queueing, wake planning, workspace preparation, runtime selection, execution, and finalization.

Sources: [doc/execution-semantics.md:13-20](), [doc/execution-semantics.md:105-135]()

## Architecture Map: Control Plane to Runtime and Persisted State

The diagram below illustrates the flow from task requests through runtime coordination, native session execution, and persistence tables such as `heartbeatRuns`, `heartbeatRunEvents`, `issues`, `nativeRunResults`, and `nativeRunFinalizations`.

**Diagram: Task ownership, run coordination, execution, and persistence**

```mermaid
flowchart LR
  Task["TaskOrIssue"]
  IssueService["issueService"]
  Heartbeat["heartbeat.ts"]
  Queue["heartbeat/queue.ts"]
  Scheduling["heartbeat/scheduling.ts"]
  Workspace["heartbeat/workspace-preparation.ts"]
  RuntimeSelection["heartbeat/runtime-selection.ts"]
  RuntimeExecution["heartbeat/runtime-execution.ts"]
  NativeExecutor["executePaperclipNativeSession"]
  Finalizer["finalizeNativeRun"]
  Issues["issues"]
  Runs["heartbeatRuns"]
  Events["heartbeatRunEvents"]
  Results["nativeRunResults"]
  Finalizations["nativeRunFinalizations"]

  Task -->|"business mutations"| IssueService
  IssueService -->|"task state"| Issues
  Heartbeat -->|"registers coordination"| Queue
  Heartbeat -->|"registers wake planning"| Scheduling
  Heart

---

# Page: Domain Model and Invariants

# Domain Model and Invariants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/DATABASE.md](doc/DATABASE.md)
- [doc/execution-semantics.md](doc/execution-semantics.md)
- [doc/plans/2026-10-24-recurring-server-sleep-stack.md](doc/plans/2026-10-24-recurring-server-sleep-stack.md)
- [doc/run-log-events.md](doc/run-log-events.md)
- [doc/testing-native-remote-continuity.md](doc/testing-native-remote-continuity.md)
- [packages/db/src/client.ts](packages/db/src/client.ts)
- [packages/db/src/migrations/meta/_journal.json](packages/db/src/migrations/meta/_journal.json)
- [packages/db/src/schema/chat_channels.ts](packages/db/src/schema/chat_channels.ts)
- [packages/db/src/schema/heartbeat_runs.ts](packages/db/src/schema/heartbeat_runs.ts)
- [packages/db/src/schema/index.ts](packages/db/src/schema/index.ts)
- [packages/shared/src/constants.ts](packages/shared/src/constants.ts)
- [packages/shared/src/index.ts](packages/shared/src/index.ts)
- [packages/shared/src/types/index.ts](packages/shared/src/types/index.ts)
- [packages/shared/src/types/issue.ts](packages/shared/src/types/issue.ts)
- [packages/shared/src/validators/index.ts](packages/shared/src/validators/index.ts)
- [packages/shared/src/validators/issue.test.ts](packages/shared/src/validators/issue.test.ts)
- [packages/shared/src/validators/issue.ts](packages/shared/src/validators/issue.ts)
- [server/scripts/benchmark-upgrade-readiness.ts](server/scripts/benchmark-upgrade-readiness.ts)
- [server/src/__tests__/app-private-hostname-gate.test.ts](server/src/__tests__/app-private-hostname-gate.test.ts)
- [server/src/__tests__/chat-channels.integration.test.ts](server/src/__tests__/chat-channels.integration.test.ts)
- [server/src/__tests__/issues-service.test.ts](server/src/__tests__/issues-service.test.ts)
- [server/src/__tests__/openapi-routes.test.ts](server/src/__tests__/openapi-routes.test.ts)
- [server/src/__tests__/server-startup-feedback-export.test.ts](server/src/__tests__/server-startup-feedback-export.test.ts)
- [server/src/app.ts](server/src/app.ts)
- [server/src/index.ts](server/src/index.ts)
- [server/src/routes/issues.ts](server/src/routes/issues.ts)
- [server/src/routes/openapi.ts](server/src/routes/openapi.ts)
- [server/src/services/chat-channels.ts](server/src/services/chat-channels.ts)
- [server/src/services/chat-channels/interactions/confirmation-actions.ts](server/src/services/chat-channels/interactions/confirmation-actions.ts)
- [server/src/services/delivery-work-notifications.ts](server/src/services/delivery-work-notifications.ts)
- [server/src/services/heartbeat/upgrade-readiness-header-memo.test.ts](server/src/services/heartbeat/upgrade-readiness-header-memo.test.ts)
- [server/src/services/heartbeat/upgrade-readiness.test.ts](server/src/services/heartbeat/upgrade-readiness.test.ts)
- [server/src/services/heartbeat/upgrade-readiness.ts](server/src/services/heartbeat/upgrade-readiness.ts)
- [server/src/services/issues.ts](server/src/services/issues.ts)
- [server/src/services/native-runtime/native-controller-recovery-inventory.ts](server/src/services/native-runtime/native-controller-recovery-inventory.ts)
- [server/src/services/native-runtime/native-recovered-owner-followup.test.ts](server/src/services/native-runtime/native-recovered-owner-followup.test.ts)
- [server/src/services/native-runtime/native-restart-recovery.test.ts](server/src/services/native-runtime/native-restart-recovery.test.ts)
- [server/src/services/native-runtime/native-restart-recovery.ts](server/src/services/native-runtime/native-restart-recovery.ts)
- [server/src/services/native-runtime/native-runner-restart-recovery.integration.test.ts](server/src/services/native-runtime/native-runner-restart-recovery.integration.test.ts)
- [server/src/services/native-runtime/native-session-executor.test.ts](server/src/services/native-runtime/native-session-executor.test.ts)
- [server/src/services/native-runtime/native-session-executor.ts](server/src/services/native-runtime/native-session-executor.ts)
- [server/src/services/native-runtime/native-session-root-entries.test.ts](server/src/services/native-runtime/native-session-root-entries.test.ts)
- [server/src/services/native-runtime/native-session-root-entries.ts](server/src/services/native-runtime/native-session-root-entries.ts)
- [ui/src/api/issues.ts](ui/src/api/issues.ts)
- [ui/src/lib/queryKeys.ts](ui/src/lib/queryKeys.ts)

</details>



This page connects the product vocabulary familiar to users and contributors to persisted database entities and the core invariants encoded in the codebase. It clarifies the data structures, execution semantics, and constraints contributors must maintain to ensure system correctness across the control plane.

---

## 1. Domain Model Overview and Purpose

Paperclip's product vocabulary distinguishes several concepts that map precisely to persisted tables and services. A user-facing **Task** maps internally to an **Issue** stored in the `issues` table [doc/execution-semantics.md:7-19](). An issue represents a unit of assignable, trackable work carrying a status, priority, single assignee, and associated metadata. 

The purpose of this page is to:
- Connect product terminology (Task, Issue, Run, Case, Goal, Project, Workspace) to persisted counterparts.
- Detail the key architectural and transactional invariants.
- Trace entity relationships and data flow through core service modules.
- Provide clear diagrams bridging product concepts to concrete code entities.

Sources: `doc/execution-semantics.md:7-19](), [server/src/services/issues.ts:1-129]().

---

## 2. Core Domain Entities and Relationships

Paperclip enforces strict boundaries between structural nesting, dependencies, ownership, and active execution [doc/execution-semantics.md:13-20]().

### 2.1 Issue / Task (`issues` table)
- **Persistence**: Stored in `issues` [packages/db/src/schema/index.ts]() and defined across shared validators [packages/shared/src/validators/issue.ts]().
- **Fields**: Include `id`, `companyId`, `title`, `status`, `priority`, `assigneeAgentId`, `assigneeUserId`, `projectId`, and `goalId` [server/src/services/issues.ts:98-129]().
- **Status Model**: Supports lifecycle states including `backlog`, `todo`, `in_progress`, `in_review`, `blocked`, `done`, and `cancelled` [doc/execution-semantics.md:89-112]().

### 2.2 Assignee and Ownership Invariant
An issue has at most one assignee at any time [doc/execution-semantics.md:67-75](). 
- `assigneeAgentId` indicates assignment to an AI agent.
- `assigneeUserId` indicates assignment to a human board user.
- Both cannot be set simultaneously [doc/execution-semantics.md:71-74](). Single-assignee ownership is strictly enforced by service guards [server/src/services/issues.ts:1-129]().

### 2.3 Cases, Runs, and Work Products
- **Case (`caseHandoffs`)**: Supports prompt-driven agent workflows over tasks [doc/execution-semantics.md:7-11](). Managed via `server/src/services/case-handoff-delivery.ts` and `server/src/services/heartbeat/case-handoff-lifecycle.ts` [server/src/services/issues.ts:36]().
- **Run / Execution (`heartbeatRuns`)**: Represents active or completed executions performed by agents on an issue [packages/db/src/schema/heartbeat_runs.ts](). Successful execution does not by itself complete a task; task disposition requires explicit finalization or review.
- **Work Product / Artifact (`issueWorkProducts`)**: Durable outputs generated by agent runs and bound to an issue.

Sources: `doc/execution-semantics.md:13-75](), [server/src/services/issues.ts:98-129]().

---

## 3. Implementation Invariants and Control Plane Rules

### 3.1 Company Isolation
Every persisted entity belongs definitively to one company (`companyId`). All data access, authorization checks, and execution contexts enforce strict company scoping [server/src/services/issues.ts:1-129]().

### 3.2 Status and Execution Alignment
- For agent-owned tasks, `in_progress` is a strict execution-backed state [doc/execution-semantics.md:129-135]() managed by heartbeat runs.
- Entering `blocked` requires a routable waiting path (such as blockers in `issueRelations`, pending interactions, or structured unblock descriptors) [doc/execution-semantics.md:126-131]().

### 3.3 Checkout Atomicity and Governance
Project workspaces, realized execution workspaces (`executionWorkspaces`), governed approvals, budget enforcement, and mutation audit histories are managed centrally by the control plane [server/src/services/issues.ts:118-125](). Provider permission settings do not grant Paperclip authority or cross-company access.

Sources: `doc/execution-semantics.md:126-135](), [server/src/services/issues.ts:1-129]().

---

## 4. Bridging Natural Language to Code Entities

### Diagram: Product Vocabulary to Database Tables
```mermaid
graph LR
  Task["Task"] --> IssuesTable["issues"]
  Case["Case"] --> CaseTable["caseHandoffs"]
  Run["Run"] --> RunsTable["heartbeatRuns"]
  Artifact["Work Product"] --> ProductsTable["issueWorkProducts"]
  Comment["Comment"] --> CommentsTable["issueComments"]
  Project["Project"] --> ProjectsTable["projects"]
  Goal["Goal"] --> GoalsTable["goals"]
  Workspace["Workspace"] --> WorkspacesTable["executionWorkspaces"]
```
Sources: `server/src/services/issues.ts:98-129](), [packages/db/src/schema/index.ts]().

### Diagram: Product Concepts to Service Modules
```mermaid
graph TB
  UserReq["User Task Request"] --> IssueRoutes["server/src/routes/issues.ts"]
  IssueRoutes --> IssueService["server/src/services/issues.ts"]
  IssueService --> RunService["server/src/services/run-identity.ts"]
  IssueService --> WorkspaceService["server/src/services/execution-workspaces.ts"]
  IssueService --> DbLayer["packages/db schema & drizzle-orm"]
  CaseDelivery["Case Handoff"] --> CaseService["server/src/services/case-handoff-delivery.ts"]
  CaseService --> IssueService
```
Sources: `server/src/routes/issues.ts:1-45](), [server/src/services/issues.ts:1-50](), [server/src/services/run-identity.ts]().

---

## 5. Where to Change Behavior

| Responsibility | Source File(s) | Relevant Tests |
| --- | --- | --- |
| Issue CRUD & Workflows | `server/src/services/issues.ts` [server/src/services/issues.ts:1]() | `server/src/__tests__/issues-service.test.ts` |
| Case Handoff Lifecycle | `server/src/services/case-handoff-delivery.ts`, `server/src/services/heartbeat/case-handoff-lifecycle.ts` [server/src/services/issues.ts:36]() | `server/src/__tests__/chat-channels.integration.test.ts` [server/src/__tests__/chat-channels.integration.test.ts:1]() |
| Run Identity & Assignment | `server/src/services/run-identity.ts` [server/src/services/issues.ts:75]() | `server/src/__tests__/openapi-routes.test.ts` |
| Workspace Policies | `server/src/services/execution-workspaces.ts` [server/src/services/issues.ts:43]() | `server/src/__tests__/issues-service.test.ts` |

Sources: `server/src/services/issues.ts:1-50](), [server/src/__tests__/issues-service.test.ts]().

---

# Page: A Task from Request to Work Product

# 1.3 A Task from Request to Work Product

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/execution-semantics.md](doc/execution-semantics.md)
- [doc/plans/2026-10-09-task-workspaces.md](doc/plans/2026-10-09-task-workspaces.md)
- [doc/run-log-events.md](doc/run-log-events.md)
- [doc/testing-native-remote-continuity.md](doc/testing-native-remote-continuity.md)
- [docs/deploy/secrets.md](docs/deploy/secrets.md)
- [packages/adapter-utils/src/workspace-seed-cache.test.ts](packages/adapter-utils/src/workspace-seed-cache.test.ts)
- [packages/adapter-utils/src/workspace-seed-cache.ts](packages/adapter-utils/src/workspace-seed-cache.ts)
- [packages/adapter-utils/src/workspace-seed-reuse.test.ts](packages/adapter-utils/src/workspace-seed-reuse.test.ts)
- [server/scripts/benchmark-upgrade-readiness.ts](server/scripts/benchmark-upgrade-readiness.ts)
- [server/src/__tests__/assigned-work-invariant.test.ts](server/src/__tests__/assigned-work-invariant.test.ts)
- [server/src/__tests__/assigned-work-sweep-round-trips.test.ts](server/src/__tests__/assigned-work-sweep-round-trips.test.ts)
- [server/src/__tests__/failed-continuation-continues-again.test.ts](server/src/__tests__/failed-continuation-continues-again.test.ts)
- [server/src/__tests__/heartbeat-execution-configuration.test.ts](server/src/__tests__/heartbeat-execution-configuration.test.ts)
- [server/src/__tests__/heartbeat-process-recovery.test.ts](server/src/__tests__/heartbeat-process-recovery.test.ts)
- [server/src/__tests__/heartbeat-project-repositories.test.ts](server/src/__tests__/heartbeat-project-repositories.test.ts)
- [server/src/__tests__/heartbeat-retry-scheduling.test.ts](server/src/__tests__/heartbeat-retry-scheduling.test.ts)
- [server/src/__tests__/heartbeat-workspace-branch-containment.test.ts](server/src/__tests__/heartbeat-workspace-branch-containment.test.ts)
- [server/src/__tests__/helpers/heartbeat-queue.ts](server/src/__tests__/helpers/heartbeat-queue.ts)
- [server/src/__tests__/legacy-workspace-restore-recovery.test.ts](server/src/__tests__/legacy-workspace-restore-recovery.test.ts)
- [server/src/__tests__/native-session-resumption.test.ts](server/src/__tests__/native-session-resumption.test.ts)
- [server/src/__tests__/native-workspace-sync-history.test.ts](server/src/__tests__/native-workspace-sync-history.test.ts)
- [server/src/__tests__/native-workspace-sync.test.ts](server/src/__tests__/native-workspace-sync.test.ts)
- [server/src/__tests__/run-output-secret-env-redaction.test.ts](server/src/__tests__/run-output-secret-env-redaction.test.ts)
- [server/src/__tests__/run-trust-preset.test.ts](server/src/__tests__/run-trust-preset.test.ts)
- [server/src/services/agent-identity-redaction.test.ts](server/src/services/agent-identity-redaction.test.ts)
- [server/src/services/agent-identity-redaction.ts](server/src/services/agent-identity-redaction.ts)
- [server/src/services/execution-preparation-timing.test.ts](server/src/services/execution-preparation-timing.test.ts)
- [server/src/services/execution-preparation-timing.ts](server/src/services/execution-preparation-timing.ts)
- [server/src/services/fresh-continuation-fallback.test.ts](server/src/services/fresh-continuation-fallback.test.ts)
- [server/src/services/fresh-continuation-fallback.ts](server/src/services/fresh-continuation-fallback.ts)
- [server/src/services/heartbeat.ts](server/src/services/heartbeat.ts)
- [server/src/services/heartbeat/execution-configuration.ts](server/src/services/heartbeat/execution-configuration.ts)
- [server/src/services/heartbeat/retries.test.ts](server/src/services/heartbeat/retries.test.ts)
- [server/src/services/heartbeat/retries.ts](server/src/services/heartbeat/retries.ts)
- [server/src/services/heartbeat/run-completion.test.ts](server/src/services/heartbeat/run-completion.test.ts)
- [server/src/services/heartbeat/run-completion.ts](server/src/services/heartbeat/run-completion.ts)
- [server/src/services/heartbeat/run-lifecycle.ts](server/src/services/heartbeat/run-lifecycle.ts)
- [server/src/services/heartbeat/run-output.test.ts](server/src/services/heartbeat/run-output.test.ts)
- [server/src/services/heartbeat/run-output.ts](server/src/services/heartbeat/run-output.ts)
- [server/src/services/heartbeat/runtime-execution.test.ts](server/src/services/heartbeat/runtime-execution.test.ts)
- [server/src/services/heartbeat/runtime-execution.ts](server/src/services/heartbeat/runtime-execution.ts)
- [server/src/services/heartbeat/runtime-selection.test.ts](server/src/services/heartbeat/runtime-selection.test.ts)
- [server/src/services/heartbeat/runtime-selection.ts](server/src/services/heartbeat/runtime-selection.ts)
- [server/src/services/heartbeat/stalled-queued-run.ts](server/src/services/heartbeat/stalled-queued-run.ts)
- [server/src/services/heartbeat/upgrade-readiness-header-memo.test.ts](server/src/services/heartbeat/upgrade-readiness-header-memo.test.ts)
- [server/src/services/heartbeat/upgrade-readiness.test.ts](server/src/services/heartbeat/upgrade-readiness.test.ts)
- [server/src/services/heartbeat/upgrade-readiness.ts](server/src/services/heartbeat/upgrade-readiness.ts)
- [server/src/services/legacy-execution-recovery.test.ts](server/src/services/legacy-execution-recovery.test.ts)
- [server/src/services/legacy-execution-recovery.ts](server/src/services/legacy-execution-recovery.ts)
- [server/src/services/native-runtime/native-controller-recovery-inventory.ts](server/src/services/native-runtime/native-controller-recovery-inventory.ts)
- [server/src/services/native-runtime/native-finalization-reconciler.ts](server/src/services/native-runtime/native-finalization-reconciler.ts)
- [server/src/services/native-runtime/native-recovered-owner-followup.test.ts](server/src/services/native-runtime/native-recovered-owner-followup.test.ts)
- [server/src/services/native-runtime/native-restart-recovery.test.ts](server/src/services/native-runtime/native-restart-recovery.test.ts)
- [server/src/services/native-runtime/native-restart-recovery.ts](server/src/services/native-runtime/native-restart-recovery.ts)
- [server/src/services/native-runtime/native-runner-restart-recovery.integration.test.ts](server/src/services/native-runtime/native-runner-restart-recovery.integration.test.ts)
- [server/src/services/native-runtime/native-session-executor.test.ts](server/src/services/native-runtime/native-session-executor.test.ts)
- [server/src/services/native-runtime/native-session-executor.ts](server/src/services/native-runtime/native-session-executor.ts)
- [server/src/services/native-runtime/native-session-root-entries.test.ts](server/src/services/native-runtime/native-session-root-entries.test.ts)
- [server/src/services/native-runtime/native-session-root-entries.ts](server/src/services/native-runtime/native-session-root-entries.ts)
- [server/src/services/native-runtime/native-terminal-status-projection.test.ts](server/src/services/native-runtime/native-terminal-status-projection.test.ts)
- [server/src/services/native-runtime/native-workspace-sync.ts](server/src/services/native-runtime/native-workspace-sync.ts)
- [server/src/services/recovery/assigned-work-invariant.test.ts](server/src/services/recovery/assigned-work-invariant.test.ts)
- [server/src/services/recovery/assigned-work-invariant.ts](server/src/services/recovery/assigned-work-invariant.ts)
- [server/src/services/recovery/assigned-work-sweep.ts](server/src/services/recovery/assigned-work-sweep.ts)
- [server/src/services/recovery/continuation-ledger.ts](server/src/services/recovery/continuation-ledger.ts)
- [server/src/services/recovery/service.pause-durability.test.ts](server/src/services/recovery/service.pause-durability.test.ts)
- [server/src/services/recovery/service.ts](server/src/services/recovery/service.ts)
- [server/src/services/recovery/stranded-notice.test.ts](server/src/services/recovery/stranded-notice.test.ts)
- [server/src/services/recovery/stranded-notice.ts](server/src/services/recovery/stranded-notice.ts)
- [server/src/services/recovery/sweep-saved-work-continuation.ts](server/src/services/recovery/sweep-saved-work-continuation.ts)
- [server/src/services/recovery/task-automatic-attempts.ts](server/src/services/recovery/task-automatic-attempts.ts)
- [server/src/services/run-secret-redaction.ts](server/src/services/run-secret-redaction.ts)
- [ui/src/lib/honeycomb-run-link.test.ts](ui/src/lib/honeycomb-run-link.test.ts)
- [ui/src/lib/honeycomb-run-link.ts](ui/src/lib/honeycomb-run-link.ts)

</details>



This page provides the flagship end-to-end code tour through Paperclip's core lifecycle: from when a user requests a task, through the persistent execution runs managed by agents, to the final disposition of the task and delivery of a visible work product. It explains the problem Paperclip solves in orchestrating autonomous agents and human operators to realize tasks as auditable, governed, live work. We trace the data flow, key classes and functions, and core persistence boundaries that bring an initial task request into fully realized output. Two mermaid diagrams bridge the higher-level natural language and UI concepts of "task" and "work product" with the underlying code entities and system subsystems involved.

---

## Overview and Problem Statement

Paperclip enables autonomous agent orchestration and human work coordination through first-class *tasks*. A *task* represents a discrete unit of work requested by a user on the board UI or via an external interface. This can range from a text prompt for AI-assisted generation to a multi-step project goal decomposition.

However, tasks are durable, concurrent, and collaborative: the system must coordinate agents that asynchronously run code on the user's behalf, track execution status, handle recovery from interruptions, apply business rules on assignment and authorization, and record every state transition and generated artifact with auditability.

The code implements a complete control plane lifecycle that
- Accepts and persists the initial task request,
- Allocates agent ownership and enforces concurrency controls,
- Produces and manages *runs* that represent discrete executions of the task payload,
- Tracks run state and emits live events to update UI threads,
- Coordinates explicit and implicit continuations to support retries and expansions,
- Oversees task disposition transitions (`todo`, `in_progress`, `in_review`, `done`, etc),
- Persists rich work products or artifacts generated during runs,
- Surfaces final deliverables to the user-facing front-end thread.

This page walks through this lifecycle with concrete code references and architectural explanations. Contributors will discover where in the code each transition or operation occurs, what data is authoritative and immutable, and how the live frontend presentation connects downward to the durable persisted state.

Sources:
- [doc/execution-semantics.md:1-20]()
- [server/src/services/heartbeat.ts:1-81]()

---

## High-Level Actor and Entity Model

Paperclip separates the following core concepts:

| Concept               | Meaning/Role                                       |
|-----------------------|---------------------------------------------------|
| **Task/Issue**        | The user-visible request. Persisted in `issues` table; guided by board roles and permissions. |
| **Agent**             | Autonomous or automated worker entity assigned a task. Has `adapterType` and runtime config. |
| **Heartbeat Run**     | An execution attempt by an agent on a task. Captures runtime info, status, logs, and events. |
| **Execution Workspace** | The runtime environment (e.g. git checkout, sandbox) allocated for a run. |
| **Run Events**        | Immutable event stream (`heartbeat_run_events`) for telemetry and audit of a run's progress. |
| **Work Product**      | Durable output artifacts linked to a task, surfaced in the task chat or UI. |

Sources:
- [doc/execution-semantics.md:11-20]()
- [server/src/__tests__/heartbeat-process-recovery.test.ts:40-105]()

---

## The Journey from Request to Work Product

We illustrate, then explain the sequential journey through the flagship canonical flow:

```mermaid
sequenceDiagram
  participant User as "User (Board UI)"
  participant Server as "Paperclip Server"
  participant Db as "PostgreSQL DB"
  participant Agent as "Agent (paperclip_runner)"
  participant Workspace as "Execution Workspace"
  participant RunLog as "Run Log (heartbeat_run_events)"
  participant UI as "Board UI (TaskChatThread)"

  Note over User, Server: "1. User creates a task request (issue)"
  User->>Server: "POST /issues { details }"
  Server->>Db: "INSERT into issues (new task persistent record)"
  Db-->>Server: "Insert confirmation"

  Note over Server, Agent: "2. Agent assigned & heartbeat run queued"
  Server->>Db: "Assign agentId, INSERT heartbeat_runs status=queued"
  Db-->>Server: "Run record with id"
  Server->>Agent: "Heartbeat trigger for run execution"

  Note over Agent, Workspace: "3. Agent prepares execution workspace"
  Agent->>Workspace: "Clone/setup workspace (git checkout, sandbox)"
  Workspace-->>Agent: "Ready workspace"

  Note over Agent: "4. Agent runs code, logs events"
  Agent->>RunLog: "Emit heartbeat_run_events (start, progress, results)"
  RunLog-->>Agent: "Ack events"

  Note over Agent, Server: "5. Agent reports run status changes"
  Agent->>Server: "PATCH /heartbeat_run/status (running → done)"
  Server->>Db: "Update heartbeat_runs status & result"
  Server->>Db: "Insert run events"

  Note over Server, Db: "6. Server marks task disposition"
  Server->>Db: "UPDATE issues SET status='done', save work product records"
  Db-->>Server: "Confirmation"

  Note over Server, UI: "7. UI renders task chat and work product"
  Server->>UI: "Sends consolidated task state & comments"
  UI->>User: "Show final work product and chat"
```

Sources:
- [server/src/services/heartbeat.ts:73-78]()
- [server/src/services/native-runtime/native-session-executor.ts:1-71]()
- [server/src/services/heartbeat/run-completion.ts:1-74]()
- [server/src/__tests__/heartbeat-process-recovery.test.ts:80-81]()

---

## 1. Task Request and Persistence

A task starts when a user creates a new issue requesting work. This triggers the `issues` table insertion, an authoritative durable record keyed by a UUID. The API endpoint managing this delivers validation, business rules on fields like `assigneeAgentId`, and initial status (`backlog`, `todo`).

The key classes involved are the REST issue controllers and internal issue persistence services. This initial creation includes metadata for assignment, project/workspace linkage, and user context.

Sources:
- [doc/execution-semantics.md:22-41]()
- [doc/execution-semantics.md:89-104]()
- [server/src/__tests__/heartbeat-process-recovery.test.ts:85]()

---

## 2. Agent Assignment and Heartbeat Run Creation

Once created, the system assigns the task to an appropriate agent. This assignment is atomic: the invariant enforces a single assignee and sets `issues.assigneeAgentId`. The agent will be notified to begin execution using heartbeat-driven mechanisms [doc/execution-semantics.md:58-74]().

The heartbeat run represents the concrete execution work queued for the agent. A new `heartbeat_runs` record is created, keyed by the run UUID, with a `status` such as `queued` or `scheduled_retry` [server/src/__tests__/heartbeat-process-recovery.test.ts:81]().

The heartbeat service manages these records and invokes agents to pick up runs for processing, passing runtime config and session metadata. This orchestration occurs in `server/src/services/heartbeat.ts` in functions that create and claim runs and manage an agent's execution control.

Sources:
- [doc/execution-semantics.md:58-74]()
- [server/src/services/heartbeat.ts:1-81]()
- [server/src/__tests__/heartbeat-process-recovery.test.ts:81]()

---

## 3. Execution Workspace Materialization

Before execution, an agent prepares an *execution workspace* — the concrete working environment like a git checkout or sandboxed directory. Paperclip tracks workspaces with their own persisted entity (`execution_workspaces`) capturing linkage to projects, git repo refs, and state [server/src/__tests__/heartbeat-process-recovery.test.ts:79]().

Workspace provisioning includes validation, refresh, and restoration of baseline state (like git snapshots). This ensures determinism and repeatability. If workspace materialization fails or diverges, recovery actions and warnings are raised.

These functions are implemented within `server/src/services/heartbeat.ts`, especially workspace-related utilities such as `prepareHeartbeatWorkspace` [server/src/services/heartbeat.ts:64]() and workspace validation utilities tested in `server/src/__tests__/heartbeat-process-recovery.test.ts`.

Sources:
- [server/src/services/heartbeat.ts:64]()
- [server/src/__tests__/heartbeat-process-recovery.test.ts:79]()

---

## 4. Agent Run Execution and Event Logging

The agent runtime executes within the prepared workspace, logging detailed and immutable run events into the `heartbeat_run_events` table [doc/run-log-events.md:3-6](). These granular records include run phase timings, outputs, tool actions, and native coordination messages.

Run events are not mixed telemetry; they are durable audit events managing reconciliation and recovery [doc/run-log-events.md:3-6]().

The agent process reports run status transitions back to the server, which updates the runs table and triggers further workflow [server/src/services/heartbeat.ts:1-81]().

The key relevant files are `server/src/services/heartbeat-run-events.ts` and the native runner integration `server/src/services/native-runtime/`. Run-log event semantics are described in detail in `doc/run-log-events.md`.

Sources:
- [doc/run-log-events.md:1-112]()
- [server/src/services/heartbeat.ts:1-81]()
- [server/src/services/native-runtime/native-session-executor.ts:1-71]()
- [server/src/__tests__/heartbeat-process-recovery.test.ts:80]()

---

## 5. Task Disposition and Work Product Persistence

Once the run finishes successfully or fails, the server updates the task's disposition accordingly. This includes transitioning the issue's status, updating assignment if needed, and persisting *work products*, which are durable artifacts such as generated documents, images, code snippets, or external references [doc/execution-semantics.md:79-87]().

Work product records are stored and linked for easy UI access and audit. Persistence occurs transactionally with updates to `issues` status and related tables such as `issue_work_products` [server/src/__tests__/heartbeat-process-recovery.test.ts:106]().

Sources:
- [doc/execution-semantics.md:79-87]()
- [server/src/__tests__/heartbeat-process-recovery.test.ts:106]()

---

## 6. UI Thread Rendering of Task Chat and Work Product

The UI renders the entire task lifecycle as a *chat thread* combining user comments, agent turns, execution summaries, and embedded work products. The canonical component `TaskChatThread` loads task data, live run transcripts, and work product artifacts, providing a unified view.

Subcomponents like `TaskChatTurn`, `TaskChatBubble`, `TaskChatRunnerTurn`, and `TaskChatPlanPreviewCard` materialize different parts of the conversation. Interaction cards for approvals, protocol messages, or runtime requests enrich the dialog.

This thread drives user feedback, allows retry, and shows execution status live. It is the user’s direct control plane to the agent-driven task execution.

Sources:
- `ui/src/components/TaskChatThread.tsx`

---

## Bridging Natural Language Space to Code Entities

### Diagram 1: Task Request to Agent Run Assignment

```mermaid
graph TD
  NL_User["User (Natural Language Request)"]
  UI_Board["Board UI (TaskChatThread)"]
  API_Server["Paperclip REST API Server"]
  Db_Issues["DB: issues"]
  Db_Heartbeats["DB: heartbeat_runs"]
  Agent_Scheduler["Heartbeat Service (server/src/services/heartbeat.ts)"]
  Agent_Workspace["Execution Workspace Service"]
  Agent_Runtime["Agent Runtime (paperclip_runner, adapters)"]

  NL_User --> UI_Board
  UI_Board --> API_Server["POST /api/issues"]
  API_Server --> Db_Issues["INSERT into issues"]
  API_Server --> Agent_Scheduler["createHeartbeatQueue()"]
  Agent_Scheduler --> Db_Heartbeats["INSERT heartbeat_runs record"]
  Agent_Scheduler --> Agent_Runtime["executeHeartbeatRuntime()"]
  Agent_Runtime --> Agent_Workspace["prepareHeartbeatWorkspace()"]

  style NL_User stroke-width:2px
  style API_Server stroke-width:2px
  style Agent_Scheduler stroke-width:2px
  style Agent_Runtime stroke-width:2px
```

*This diagram connects the natural language task request and board UI with the REST API server, database tables (tasks & runs), the heartbeat schedule process, and finally the agent runtime and workspace provisioning code.*

Sources:
- [server/src/services/heartbeat.ts:64]()
- [server/src/services/heartbeat.ts:66]()
- [server/src/__tests__/heartbeat-process-recovery.test.ts:81]()
- [server/src/__tests__/heartbeat-process-recovery.test.ts:85]()

---

### Diagram 2: From Run Execution to Work Product Rendering

```mermaid
graph TD
  Agent_Runtime["Agent Runtime (executeHeartbeatRuntime)"]
  Run_Events["heartbeat_run_events (DB table)"]
  Heartbeat_Service["Heartbeat Service (server/src/services/heartbeat.ts)"]
  Work_Product_Service["Work Product Persistence (issueWorkProducts table)"]
  Issue_Service["Issue Status & Disposition (issues table)"]
  UI_Thread["TaskChatThread (React Component)"]
  User["User (Board UI)"]

  Agent_Runtime --> Run_Events["appendHeartbeatRunEvent()"]
  Agent_Runtime --> Heartbeat_Service["createHeartbeatRunCompletion()"]
  Heartbeat_Service --> Issue_Service["issueService.updateIssue()"]
  Heartbeat_Service --> Work_Product_Service["issueWorkProducts.insert()"]
  Issue_Service --> UI_Thread["Fetch issue & work product data"]
  Work_Product_Service --> UI_Thread
  UI_Thread --> User["Render task chat & deliverable"]

  style Agent_Runtime stroke-width:2px
  style Heartbeat_Service stroke-width:2px
  style UI_Thread stroke-width:2px
```

*This diagram bridges the runtime execution's generation of run events and status updates to the backend services that finalize task disposition and save durable work products, which are then fetched by the UI `TaskChatThread` component for presentation.*

Sources:
- [server/src/services/heartbeat/run-completion.ts:46]()
- [server/src/services/recovery/service.ts:1-136]()
- [server/src/__tests__/heartbeat-process-recovery.test.ts:106]()

---

## Detailed Code and Data Flow

### Task Persistence (`issues` and `heartbeat_runs` tables)

- The authoritative task record is created in the `issues` table [server/src/__tests__/heartbeat-process-recovery.test.ts:85]() with fields like `id`, `title`, `status`, `assigneeAgentId`, and timestamps.
- The assignment phase updates the task to assign an agent and inserts a new heartbeat run into `heartbeat_runs` [server/src/__tests__/heartbeat-process-recovery.test.ts:81]() with status `"queued"`.
- The `heartbeatService` (`server/src/services/heartbeat.ts`) manages task wakeups and run assignments, exposing execution control APIs.
- The heartbeat run includes execution context, agent ID, runtime mode (`"native"` or `"legacy"`), adapter type, and a context snapshot.

Sources:
- [server/src/services/heartbeat.ts:1-81]()
- [server/src/__tests__/heartbeat-process-recovery.test.ts:81]()
- [server/src/__tests__/heartbeat-process-recovery.test.ts:85]()

### Execution Workspace Provisioning

- Before run execution, `prepareHeartbeatWorkspace` [server/src/services/heartbeat.ts:64]() and related helpers prepare the workspace snapshot, either cloning a git ref or syncing from a project workspace.
- Workspace state validation functions check for conflicts or unsafe conditions, preventing runs that would corrupt the workspace.
- Workspace metadata is merged into the run's context for reproducibility.

Sources:
- [server/src/services/heartbeat.ts:64]()
- [server/src/__tests__/heartbeat-process-recovery.test.ts:79]()

### Agent Runtime and Run Event Handling

- Agents receive a run request via heartbeat invocation, starting in status `"running"`.
- Run progress, command outputs, tool invocations, and errors are logged as immutable entries in `heartbeat_run_events` [server/src/services/recovery/service.ts:1-136]().
- Native runner integration manages session synchronization, execution control, and graceful termination [server/src/services/native-runtime/native-session-executor.ts:1-71]().
- The `heartbeatService` processes status updates, and run completions trigger task disposition decisions and potential retry or recovery.

Sources:
- [server/src/services/heartbeat.ts:1-81]()
- [server/src/services/native-runtime/native-session-executor.ts:1-71]()
- [server/src/services/recovery/service.ts:1-136]()

### Task Completion and Work Product Delivery

- When runs complete successfully, `issues.status` is updated to `"done"` or another final state [doc/execution-semantics.md:110-139]().
- The `issueWorkProducts` table persists associated artifacts, linking them by `issueId` [server/src/__tests__/heartbeat-process-recovery.test.ts:106]().
- The Board UI renders these products in the task chat thread, combining historic comments and run transcripts via the `TaskChatThread` component.

Sources:
- [doc/execution-semantics.md:110-139]()
- [server/src/__tests__/heartbeat-process-recovery.test.ts:106]()

---

## Where to Change Behavior

| Responsibility                        | Source Path / Files                                           | Tests to Consult                                |
|-------------------------------------|--------------------------------------------------------------|------------------------------------------------|
| Task and Run Table Persistence      | `server/src/services/issues.ts`<br>`server/src/services/heartbeat.ts` [server/src/services/heartbeat.ts:1-81]() | `server/src/__tests__/heartbeat-process-recovery.test.ts` [server/src/__tests__/heartbeat-process-recovery.test.ts:1-148]() |
| Heartbeat Run Scheduling & Wakeups | `server/src/services/heartbeat.ts` [server/src/services/heartbeat.ts:1-81]()                            | `server/src/__tests__/heartbeat-process-recovery.test.ts` [server/src/__tests__/heartbeat-process-recovery.test.ts:1-148]() |
| Execution Workspace Provisioning    | `server/src/services/heartbeat.ts` (workspace methods) [server/src/services/heartbeat.ts:64]()       | `server/src/__tests__/heartbeat-process-recovery.test.ts` [server/src/__tests__/heartbeat-process-recovery.test.ts:1-148]() |
| Agent Runtime Execution & Adapter   | `server/src/adapters/`<br>Native session in `server/src/services/native-runtime/native-session-executor.ts` [server/src/services/native-runtime/native-session-executor.ts:1-71]() | `server/src/services/native-runtime/native-session-executor.test.ts` [server/src/services/native-runtime/native-session-executor.test.ts:1-132]() |
| Run Event Logging                   | `server/src/services/heartbeat-run-events.ts`                 | No direct public tests; verify integration     |
| Task Disposition and Recovery       | `server/src/services/recovery/service.ts` [server/src/services/recovery/service.ts:1-136]()                     | `server/src/__tests__/heartbeat-process-recovery.test.ts` [server/src/__tests__/heartbeat-process-recovery.test.ts:1-148]() |
| Work Product Persistence            | `server/src/services/issue-recovery-actions.ts`               | `server/src/__tests__/heartbeat-process-recovery.test.ts` [server/src/__tests__/heartbeat-process-recovery.test.ts:1-148]() |
| Frontend Task Chat Rendering        | `ui/src/components/TaskChatThread.tsx` & `task-chat/*`        | `ui/src/components/TaskChatThread.test.tsx`    |

Sources:
- [server/src/services/heartbeat.ts:1-81]()
- [server/src/services/native-runtime/native-session-executor.ts:1-71]()
- [server/src/services/native-runtime/native-session-executor.test.ts:1-132]()
- [server/src/services/recovery/service.ts:1-136]()
- [server/src/__tests__/heartbeat-process-recovery.test.ts:1-148]()

---

## Debugging and Investigation Tips

When investigating a task that does not progress or has unexpected state:

- Start by querying the `issues` table for status, assignment, and timestamps.
- Look at related `heartbeat_runs` for current/previous execution attempts and their statuses.
- Check `heartbeat_run_events` for detailed logs and events within runs.
- Inspect workspace provisioning logs or validation failures from `server/src/services/heartbeat.ts`.
- Verify agent heartbeat logs and adapter runtime output.
- Consult recovery and disposition logic traces in `server/src/services/recovery/service.ts` [server/src/services/recovery/service.ts:1-136]().
- Use the frontend live UI (`TaskChatThread`) to observe what chat and artifacts are visible, correlating to backend state.

Sources:
- [server/src/services/heartbeat.ts:1-81]()
- [server/src/services/recovery/service.ts:1-136]()

---

## Summary

Paperclip's flagship flow from task request to work product is a multi-stage lifecycle tightly coordinated between user requests, persistent datastore records, autonomous agent runtimes, and live UI threads. The system enforces strong invariants like single-assignee ownership, preserves execution audit trails via run events, and presents consolidated and actionable chat threads incorporating durable generated work products.

Contributors working on this area should orient to the main persistence tables (`issues`, `heartbeat_runs`, `heartbeat_run_events`), the heartbeat scheduling and execution code in `server/src/services/heartbeat.ts`, workspace management, and UI components rendering the final deliverables.

Sources:
- [doc/execution-semantics.md:1-139]()
- [doc/run-log-events.md:1-112]()
- [server/src/services/heartbeat.ts:1-81]()
- [server/src/services/native-runtime/native-session-executor.ts:1-71]()
- [server/src/services/recovery/service.ts:1-136]()
- [server/src/__tests__/heartbeat-process-recovery.test.ts:1-148]()

---

# Page: Contribute to Paperclip

# Contribute to Paperclip

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/honeycomb-tracing/SKILL.md](.agents/skills/honeycomb-tracing/SKILL.md)
- [.agents/skills/honeycomb-tracing/agents/openai.yaml](.agents/skills/honeycomb-tracing/agents/openai.yaml)
- [.agents/skills/honeycomb-tracing/references/ci.md](.agents/skills/honeycomb-tracing/references/ci.md)
- [.agents/skills/honeycomb-tracing/references/runtime.md](.agents/skills/honeycomb-tracing/references/runtime.md)
- [.agents/skills/honeycomb-tracing/references/trace-design.md](.agents/skills/honeycomb-tracing/references/trace-design.md)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/scripts/check-pr-coauthors.mjs](.github/scripts/check-pr-coauthors.mjs)
- [.github/scripts/check-pr-dedup-search.mjs](.github/scripts/check-pr-dedup-search.mjs)
- [.github/scripts/check-pr-linked-issue.mjs](.github/scripts/check-pr-linked-issue.mjs)
- [.github/scripts/check-pr-release-bootstrap.mjs](.github/scripts/check-pr-release-bootstrap.mjs)
- [.github/scripts/run-quality-gates.mjs](.github/scripts/run-quality-gates.mjs)
- [.github/scripts/tests/check-pr-coauthors.test.mjs](.github/scripts/tests/check-pr-coauthors.test.mjs)
- [.github/scripts/tests/check-pr-dedup-search.test.mjs](.github/scripts/tests/check-pr-dedup-search.test.mjs)
- [.github/scripts/tests/check-pr-linked-issue.test.mjs](.github/scripts/tests/check-pr-linked-issue.test.mjs)
- [.github/scripts/tests/check-pr-release-bootstrap.test.mjs](.github/scripts/tests/check-pr-release-bootstrap.test.mjs)
- [.greptile/files.json](.greptile/files.json)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [cli/src/__tests__/worktree-merge-history.test.ts](cli/src/__tests__/worktree-merge-history.test.ts)
- [cli/src/__tests__/worktree.test.ts](cli/src/__tests__/worktree.test.ts)
- [cli/src/commands/worktree-lib.ts](cli/src/commands/worktree-lib.ts)
- [cli/src/commands/worktree-merge-history-lib.ts](cli/src/commands/worktree-merge-history-lib.ts)
- [cli/src/commands/worktree.ts](cli/src/commands/worktree.ts)
- [doc/DEVELOPING.md](doc/DEVELOPING.md)
- [doc/spec/agents-runtime.md](doc/spec/agents-runtime.md)
- [docs/agents-runtime.md](docs/agents-runtime.md)
- [docs/specs/agent-config-ui.md](docs/specs/agent-config-ui.md)
- [packages/db/src/migration-runtime.ts](packages/db/src/migration-runtime.ts)
- [packages/shared/src/telemetry/readme-contract.test.ts](packages/shared/src/telemetry/readme-contract.test.ts)
- [rules/README.md](rules/README.md)
- [rules/api-route-expectations.mdc](rules/api-route-expectations.mdc)
- [rules/company-scope-exceptions.mdc](rules/company-scope-exceptions.mdc)
- [rules/data-paths.mdc](rules/data-paths.mdc)
- [rules/product-harness-responsibility.mdc](rules/product-harness-responsibility.mdc)
- [rules/pull-request-review.mdc](rules/pull-request-review.mdc)
- [rules/sleep-aware-background-work.mdc](rules/sleep-aware-background-work.mdc)
- [rules/ui-render-cost.mdc](rules/ui-render-cost.mdc)
- [scripts/bootstrap-npm-package.mjs](scripts/bootstrap-npm-package.mjs)
- [scripts/bootstrap-npm-package.test.mjs](scripts/bootstrap-npm-package.test.mjs)
- [scripts/check-release-package-bootstrap.mjs](scripts/check-release-package-bootstrap.mjs)
- [scripts/check-release-package-bootstrap.test.mjs](scripts/check-release-package-bootstrap.test.mjs)
- [server/src/__tests__/ui-branding.test.ts](server/src/__tests__/ui-branding.test.ts)
- [server/src/__tests__/worktree-config.test.ts](server/src/__tests__/worktree-config.test.ts)
- [server/src/ui-branding.ts](server/src/ui-branding.ts)
- [server/src/worktree-config.ts](server/src/worktree-config.ts)
- [ui/src/lib/worktree-branding.ts](ui/src/lib/worktree-branding.ts)

</details>



This page helps contributors choose the correct implementation layers, repository workflow, and validation strategies for a proposed change to the Paperclip codebase. As a parent page, it provides a high-level overview and links to specialized child pages for deep technical details.

---

## Choosing Implementation Layers

Contributions to Paperclip span several distinct architectural layers, ranging from backend orchestration services and persistence boundaries to frontend board UI components and extension surfaces. Choosing the correct layer ensures clean separation of concerns and maintains core invariants.

For instance, core domain processes and heartbeat coordination reside in backend services, whereas UI routes and interactions are implemented under the React frontend layers [AGENTS.md:52-64](). Developers should align changes with existing module boundaries and verify modifications against appropriate domain tests [AGENTS.md:80-101]().

For details, see:
- [Local Development and Worktrees](#2.1)
- [Frontend Architecture and Design System](#2.3)
- [Data Model and Migrations](#2.4)
- [HTTP API Layer: Routing, Validation, and Error Handling](#2.7)

Sources:
- [AGENTS.md:52-101]()

---

## Repository Workflow and Contribution Standards

Paperclip utilizes GitHub-centric pull request workflows governed by strict quality gates, automated checks, and templated contribution requirements [CONTRIBUTING.md:1-28](). Contributors must follow repository rules regarding branch naming, public issue references, and PR templates [.github/PULL_REQUEST_TEMPLATE.md:1-50]().

Automated quality scripts coordinate validation tasks such as template checks, linked issue verification, and dependency reviews before changes can be merged [.github/scripts/run-quality-gates.mjs:1-50]().

```mermaid
sequenceDiagram
  participant Contributor as "Contributor"
  participant GitHub as "GitHub PR"
  participant QualityGates as "Quality Gates (.github/scripts/run-quality-gates.mjs)"
  participant CI as "CI Pipelines"

  Contributor->>GitHub: "Open Pull Request"
  GitHub->>QualityGates: "Trigger check scripts"
  QualityGates->>CI: "Evaluate quality & dependency rules"
  CI->>GitHub: "Report status & post feedback comments"
```
Sources:
- [CONTRIBUTING.md:1-55]()
- [.github/scripts/run-quality-gates.mjs:1-50]()

For details, see:
- [Command-Line Interface and Installation](#2.6)
- [Repository Maps, Rules, and Authoring Skills](#2.8)

Sources:
- [CONTRIBUTING.md:1-55]()
- [.github/scripts/run-quality-gates.mjs:1-50]()

---

## Validation and Testing Strategies

To prevent regressions, changes must be validated using the appropriate testing tiers, ranging from isolated unit tests and integration suites to browser-based product journeys. Incremental local verification scripts allow developers to run only affected test files [AGENTS.md:107-120]().

Changes touching configuration, CLI commands, or database layers should leverage embedded PostgreSQL test helpers and worktree verification utilities [cli/src/commands/worktree.ts:1-70]().

```mermaid
flowchart TD
  CodeChange["Proposed Change"] --> SelectTests{Affects Which Layer?}
  SelectTests -->|CLI / Worktree| WorktreeTest["Run cli/__tests__/worktree.test.ts"]
  SelectTests -->|Server Config| ConfigTest["Run server/__tests__/worktree-config.test.ts"]
  SelectTests -->|General Server| Vitest["Run Affected Vitest Shards"]
  WorktreeTest & ConfigTest & Vitest --> LocalVerify["pnpm verify"]
  LocalVerify --> CI["Remote CI & Quality Gates"]
```
Sources:
- [cli/src/__tests__/worktree.test.ts:1-75]()
- [server/src/__tests__/worktree-config.test.ts:1-15aison]()

For details, see:
- [Testing and Evaluations](#2.2)

Sources:
- [cli/src/__tests__/worktree.test.ts:1-75]()
- [server/src/__tests__/worktree-config.test.ts:1-15]()

---

## Natural Language Concepts to Code Entities

To bridge high-level contributor goals to actual code modules, the following maps associate system concepts with their owning source paths.

### 1. Worktree and CLI Infrastructure
```mermaid
graph TB
  NL_Worktree["Isolated Worktree Setup"]
  NL_ConfigRepair["Config & Env Repair"]
  NL_PortRegistry["Port Allocation Registry"]
  
  CE_WorktreeCmd["cli/src/commands/worktree.ts"]
  CE_WorktreeConfig["server/src/worktree-config.ts"]
  CE_MigrationRuntime["packages/db/src/migration-runtime.ts"]
  
  NL_Worktree --> CE_WorktreeCmd
  NL_ConfigRepair --> CE_WorktreeConfig
  NL_PortRegistry --> CE_MigrationRuntime
```
Sources:
- [cli/src/commands/worktree.ts:25-75]()
- [server/src/worktree-config.ts:1-20]()
- [packages/db/src/migration-runtime.ts:1-30]()

### 2. Quality Automation and Contribution Flows
```mermaid
graph LR
  NL_PRTemplate["Pull Request Template"]
  NL_QualityGates["Quality Gates Orchestrator"]
  NL_AgentRules["Repository Contribution Rules"]
  
  CE_PRTemplate[".github/PULL_REQUEST_TEMPLATE.md"]
  CE_QualityGates[".github/scripts/run-quality-gates.mjs"]
  CE_AgentsGuide["AGENTS.md"]
  
  NL_PRTemplate --> CE_PRTemplate
  NL_QualityGates --> CE_QualityGates
  NL_AgentRules --> CE_AgentsGuide
```
Sources:
- [.github/PULL_REQUEST_TEMPLATE.md:1-20]()
- [.github/scripts/run-quality-gates.mjs:1-25]()
- [AGENTS.md:1-30]()

---

## Child Pages Navigation

- [Local Development and Worktrees](#2.1) — Explain how to run and verify an isolated development checkout without sharing live instance state.
- [Testing and Evaluations](#2.2) — Provide a decision guide for choosing tests and understanding what each kind of evidence does and does not prove.
- [Frontend Architecture and Design System](#2.3) — Trace how board UI routes, company context, API state, live events, and task-thread components work together.
- [Data Model and Migrations](#2.4) — Explain schema ownership, transactions, compatibility, and the supported workflow for changing persisted data.
- [Deployment and Releases](#2.5) — Connect deployment topology, configuration, artifacts, migrations, and release verification for contributors changing operational behavior.
- [Command-Line Interface and Installation](#2.6) — Explain the `paperclipai` CLI: install/onboard/configure/doctor/service commands, config schema and env resolution, the client subcommands that talk to a running board, and how CLI flows differ from the server's own bootstrap.
- [HTTP API Layer: Routing, Validation, and Error Handling](#2.7) — Describe the Express app composition, shared Zod validators, OpenAPI generation, request logging/redaction, and the error-handling contract every route is expected to follow.
- [Repository Maps, Rules, and Authoring Skills](#2.8) — Explain the non-code guidance surfaces a contributor or coding agent must distinguish: maps/feature-map and agent-access-map, rules/, .agents/skills (repo workflows) versus skills/ (runtime coordination), and how to keep them accurate.

---

# Page: Local Development and Worktrees

# Local Development and Worktrees

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/src/__tests__/worktree-merge-history.test.ts](cli/src/__tests__/worktree-merge-history.test.ts)
- [cli/src/__tests__/worktree.test.ts](cli/src/__tests__/worktree.test.ts)
- [cli/src/commands/worktree-lib.ts](cli/src/commands/worktree-lib.ts)
- [cli/src/commands/worktree-merge-history-lib.ts](cli/src/commands/worktree-merge-history-lib.ts)
- [cli/src/commands/worktree.ts](cli/src/commands/worktree.ts)
- [doc/DEVELOPING.md](doc/DEVELOPING.md)
- [packages/db/src/migration-runtime.ts](packages/db/src/migration-runtime.ts)
- [scripts/dev-runner-options.ts](scripts/dev-runner-options.ts)
- [scripts/dev-runner-output.mjs](scripts/dev-runner-output.mjs)
- [scripts/dev-runner-output.ts](scripts/dev-runner-output.ts)
- [scripts/dev-runner-paths.mjs](scripts/dev-runner-paths.mjs)
- [scripts/dev-runner-snapshot.mjs](scripts/dev-runner-snapshot.mjs)
- [scripts/dev-runner.mjs](scripts/dev-runner.mjs)
- [scripts/dev-runner.ts](scripts/dev-runner.ts)
- [scripts/dev-service-profile.ts](scripts/dev-service-profile.ts)
- [scripts/dev-service.ts](scripts/dev-service.ts)
- [server/src/__tests__/dev-runner-options.test.ts](server/src/__tests__/dev-runner-options.test.ts)
- [server/src/__tests__/dev-runner-output.test.ts](server/src/__tests__/dev-runner-output.test.ts)
- [server/src/__tests__/dev-runner-paths.test.ts](server/src/__tests__/dev-runner-paths.test.ts)
- [server/src/__tests__/dev-runner-snapshot.test.ts](server/src/__tests__/dev-runner-snapshot.test.ts)
- [server/src/__tests__/dev-runner-worktree.test.ts](server/src/__tests__/dev-runner-worktree.test.ts)
- [server/src/__tests__/dev-server-status.test.ts](server/src/__tests__/dev-server-status.test.ts)
- [server/src/__tests__/ui-branding.test.ts](server/src/__tests__/ui-branding.test.ts)
- [server/src/__tests__/worktree-config.test.ts](server/src/__tests__/worktree-config.test.ts)
- [server/src/dev-runner-worktree.ts](server/src/dev-runner-worktree.ts)
- [server/src/dev-server-status.ts](server/src/dev-server-status.ts)
- [server/src/ui-branding.ts](server/src/ui-branding.ts)
- [server/src/worktree-config.ts](server/src/worktree-config.ts)
- [ui/src/components/DevRestartBanner.tsx](ui/src/components/DevRestartBanner.tsx)
- [ui/src/lib/worktree-branding.ts](ui/src/lib/worktree-branding.ts)

</details>



This section explains how to set up, run, and verify isolated local development checkouts of the Paperclip codebase using git worktrees and instance environments. Worktrees allow multiple independent development instances to coexist on the same machine without sharing or contaminating live instance state such as databases, ports, or configuration. This ensures contributors can safely iterate on changes, test new features, or reproduce issues without affecting the main production or canonical local instance.

---

## Purpose and Scope

- Enable running Paperclip fully locally without requiring manual external database configuration.
- Isolate development environment state (database files, ports, secrets, storage) for each checkout/worktree.
- Use CLI commands (`cli/src/commands/worktree.ts`) and environment bootstrapping (`server/src/dev-runner-worktree.ts`) to create independent, reproducible

---

# Page: Testing and Evaluations

# Testing and Evaluations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/commitperclip-review.yml](.github/workflows/commitperclip-review.yml)
- [.github/workflows/e2e.yml](.github/workflows/e2e.yml)
- [.github/workflows/pr.yml](.github/workflows/pr.yml)
- [.github/workflows/refresh-lockfile.yml](.github/workflows/refresh-lockfile.yml)
- [.github/workflows/release-smoke.yml](.github/workflows/release-smoke.yml)
- [.github/workflows/runner-full-stack-e2e.yml](.github/workflows/runner-full-stack-e2e.yml)
- [.github/workflows/runner-protocol-live-evals.yml](.github/workflows/runner-protocol-live-evals.yml)
- [doc/evals.md](doc/evals.md)
- [docker/daytona-runner/Dockerfile](docker/daytona-runner/Dockerfile)
- [docker/daytona-runner/README.md](docker/daytona-runner/README.md)
- [packages/paperclip-runner/docs/runner-protocol-live-evals.md](packages/paperclip-runner/docs/runner-protocol-live-evals.md)
- [packages/paperclip-runner/scripts/controlled-evals/archive.mjs](packages/paperclip-runner/scripts/controlled-evals/archive.mjs)
- [packages/paperclip-runner/scripts/controlled-evals/build-runtime.mjs](packages/paperclip-runner/scripts/controlled-evals/build-runtime.mjs)
- [packages/paperclip-runner/scripts/controlled-evals/controller-fixture.mjs](packages/paperclip-runner/scripts/controlled-evals/controller-fixture.mjs)
- [packages/paperclip-runner/scripts/controlled-evals/controller.test.mjs](packages/paperclip-runner/scripts/controlled-evals/controller.test.mjs)
- [packages/paperclip-runner/scripts/controlled-evals/evidence-files.mjs](packages/paperclip-runner/scripts/controlled-evals/evidence-files.mjs)
- [packages/paperclip-runner/scripts/controlled-evals/hosted-defaults.json](packages/paperclip-runner/scripts/controlled-evals/hosted-defaults.json)
- [packages/paperclip-runner/scripts/controlled-evals/hosted.mjs](packages/paperclip-runner/scripts/controlled-evals/hosted.mjs)
- [packages/paperclip-runner/scripts/controlled-evals/hosted.test.mjs](packages/paperclip-runner/scripts/controlled-evals/hosted.test.mjs)
- [packages/paperclip-runner/scripts/controlled-evals/manifest.mjs](packages/paperclip-runner/scripts/controlled-evals/manifest.mjs)
- [packages/paperclip-runner/scripts/controlled-evals/observability.mjs](packages/paperclip-runner/scripts/controlled-evals/observability.mjs)
- [packages/paperclip-runner/scripts/controlled-evals/portable.test.mjs](packages/paperclip-runner/scripts/controlled-evals/portable.test.mjs)
- [packages/paperclip-runner/scripts/controlled-evals/report.mjs](packages/paperclip-runner/scripts/controlled-evals/report.mjs)
- [packages/paperclip-runner/scripts/controlled-evals/run.mjs](packages/paperclip-runner/scripts/controlled-evals/run.mjs)
- [packages/paperclip-runner/scripts/controlled-evals/shared-cost-runtime.ts](packages/paperclip-runner/scripts/controlled-evals/shared-cost-runtime.ts)
- [packages/paperclip-runner/scripts/provision-kimi-package.test.mjs](packages/paperclip-runner/scripts/provision-kimi-package.test.mjs)
- [packages/paperclip-runner/scripts/run-pr-vitest-lane.mjs](packages/paperclip-runner/scripts/run-pr-vitest-lane.mjs)
- [packages/paperclip-runner/scripts/runner-protocol-eval-campaign.mjs](packages/paperclip-runner/scripts/runner-protocol-eval-campaign.mjs)
- [packages/paperclip-runner/scripts/runner-protocol-eval-campaign.test.mjs](packages/paperclip-runner/scripts/runner-protocol-eval-campaign.test.mjs)
- [packages/paperclip-runner/scripts/runner-protocol-eval-workflow-security.test.mjs](packages/paperclip-runner/scripts/runner-protocol-eval-workflow-security.test.mjs)
- [packages/paperclip-runner/scripts/runner-protocol-testops-contract.json](packages/paperclip-runner/scripts/runner-protocol-testops-contract.json)
- [packages/paperclip-runner/scripts/runner-protocol-testops.mjs](packages/paperclip-runner/scripts/runner-protocol-testops.mjs)
- [packages/paperclip-runner/scripts/runner-protocol-testops.test.mjs](packages/paperclip-runner/scripts/runner-protocol-testops.test.mjs)
- [packages/paperclip-runner/scripts/stage-runner-provider-node.mjs](packages/paperclip-runner/scripts/stage-runner-provider-node.mjs)
- [packages/paperclip-runner/scripts/stage-runner-provider-node.test.mjs](packages/paperclip-runner/scripts/stage-runner-provider-node.test.mjs)
- [packages/paperclip-runner/src/cli/eval-failure-diagnostics.test.ts](packages/paperclip-runner/src/cli/eval-failure-diagnostics.test.ts)
- [packages/paperclip-runner/src/cli/eval-failure-diagnostics.ts](packages/paperclip-runner/src/cli/eval-failure-diagnostics.ts)
- [scripts/__tests__/run-vitest-stable-shard.test.mjs](scripts/__tests__/run-vitest-stable-shard.test.mjs)
- [scripts/chat-shard-durations.json](scripts/chat-shard-durations.json)
- [scripts/ci/pr-run-durations.mjs](scripts/ci/pr-run-durations.mjs)
- [scripts/ci/refresh-chat-shard-durations.mjs](scripts/ci/refresh-chat-shard-durations.mjs)
- [scripts/ci/refresh-test-durations.mjs](scripts/ci/refresh-test-durations.mjs)
- [scripts/ci/test-selection-pr-timings.test.mjs](scripts/ci/test-selection-pr-timings.test.mjs)
- [scripts/general-server-shard-durations.json](scripts/general-server-shard-durations.json)
- [scripts/run-vitest-stable.mjs](scripts/run-vitest-stable.mjs)
- [scripts/test-line-shard.mjs](scripts/test-line-shard.mjs)
- [server/src/__tests__/vitest-chat-shards.test.ts](server/src/__tests__/vitest-chat-shards.test.ts)
- [tests/e2e/runner-e2e-dashboard.spec.ts](tests/e2e/runner-e2e-dashboard.spec.ts)
- [tests/runner-e2e/FIXTURES.md](tests/runner-e2e/FIXTURES.md)
- [tests/runner-e2e/README.md](tests/runner-e2e/README.md)
- [tests/runner-e2e/SECURITY.md](tests/runner-e2e/SECURITY.md)
- [tests/runner-e2e/catalog.test.ts](tests/runner-e2e/catalog.test.ts)
- [tests/runner-e2e/catalog.ts](tests/runner-e2e/catalog.ts)
- [tests/runner-e2e/codex-ci-sandbox.test.ts](tests/runner-e2e/codex-ci-sandbox.test.ts)
- [tests/runner-e2e/codex-ci-sandbox.ts](tests/runner-e2e/codex-ci-sandbox.ts)
- [tests/runner-e2e/dashboard-regenerate.ts](tests/runner-e2e/dashboard-regenerate.ts)
- [tests/runner-e2e/dashboard.ts](tests/runner-e2e/dashboard.ts)
- [tests/runner-e2e/daytona-image-content.ts](tests/runner-e2e/daytona-image-content.ts)
- [tests/runner-e2e/daytona-image.test.ts](tests/runner-e2e/daytona-image.test.ts)
- [tests/runner-e2e/eval-gateway.test.ts](tests/runner-e2e/eval-gateway.test.ts)
- [tests/runner-e2e/eval-gateway.ts](tests/runner-e2e/eval-gateway.ts)
- [tests/runner-e2e/eval-otlp-payload.ts](tests/runner-e2e/eval-otlp-payload.ts)
- [tests/runner-e2e/eval-otlp-receipts.ts](tests/runner-e2e/eval-otlp-receipts.ts)
- [tests/runner-e2e/first-task-report.test.ts](tests/runner-e2e/first-task-report.test.ts)
- [tests/runner-e2e/first-task-report.ts](tests/runner-e2e/first-task-report.ts)
- [tests/runner-e2e/history-index.ts](tests/runner-e2e/history-index.ts)
- [tests/runner-e2e/history-publish.ts](tests/runner-e2e/history-publish.ts)
- [tests/runner-e2e/history.test.ts](tests/runner-e2e/history.test.ts)
- [tests/runner-e2e/launch.ts](tests/runner-e2e/launch.ts)
- [tests/runner-e2e/live-fixtures.ts](tests/runner-e2e/live-fixtures.ts)
- [tests/runner-e2e/paid-runner-routing.test.mjs](tests/runner-e2e/paid-runner-routing.test.mjs)
- [tests/runner-e2e/report-brand.ts](tests/runner-e2e/report-brand.ts)
- [tests/runner-e2e/report-browser.ts](tests/runner-e2e/report-browser.ts)
- [tests/runner-e2e/report-catalog.ts](tests/runner-e2e/report-catalog.ts)
- [tests/runner-e2e/report-format.ts](tests/runner-e2e/report-format.ts)
- [tests/runner-e2e/report-history.ts](tests/runner-e2e/report-history.ts)
- [tests/runner-e2e/report-navigation.test.ts](tests/runner-e2e/report-navigation.test.ts)
- [tests/runner-e2e/report-navigation.ts](tests/runner-e2e/report-navigation.ts)
- [tests/runner-e2e/report.test.ts](tests/runner-e2e/report.test.ts)
- [tests/runner-e2e/report.ts](tests/runner-e2e/report.ts)
- [tests/runner-e2e/runner.spec.ts](tests/runner-e2e/runner.spec.ts)
- [tests/runner-e2e/task-chat-progress.ts](tests/runner-e2e/task-chat-progress.ts)
- [tests/runner-e2e/task-chat-report.ts](tests/runner-e2e/task-chat-report.ts)
- [tests/runner-e2e/types.ts](tests/runner-e2e/types.ts)
- [tests/runner-e2e/workflow-security.test.ts](tests/runner-e2e/workflow-security.test.ts)

</details>



This page serves as a decision guide for choosing tests and understanding what each kind of evidence does and does not prove in the Paperclip codebase. Testing in Paperclip spans fast unit checks, concurrent integration suites, localized chaos harnesses, and full end-to-end product journey evaluations.

---

## Purpose and Scope

Testing and evaluations in Paperclip protect system invariants, verify agent runtime protocols, and validate user-facing product journeys under near-production conditions. Because Paperclip orchestrates autonomous agents, live subprocesses, and external provider APIs, different testing layers provide distinct forms of evidence:

- **Unit and Integration Tests**: Verify core control plane logic, route validations, and database state transitions in isolation or multi-component groups.
- **CI Pipelines and Test Selection**: Orchestrate parallel test execution, sharding, and typecheck quality gates across PR workflows.
- **Chaos and Resilience Harnesses**: Prove recovery and continuation across agent crashes, controller replacements, and infrastructure outages.
- **Product Journeys and Chat Evals**: Execute browser-driven scenarios and conversational catalogs against live test stacks.

For detailed exploration of specific test subsystems, see the child pages:
- [CI Pipelines and Test Selection](#2.2.1)
- [Restart Chaos and Resilience Harness](#2.2.2)
- [Product Journeys and Chat Feature Catalog Testing](#2.2.3)

Sources: `tests/runner-e2e/README.md:1-100`(), `doc/evals.md:1-60`()

---

## Testing Types and Evidence Matrix

Paperclip employs a stratified test strategy. Each layer offers specific guarantees and leaves certain conditions unproven.

| Test Type | What It Proves | What It Does Not Prove | Code & Execution Sources |
|---|---|---|---|
| **Unit & Integration** | Logical correctness of isolated modules, Zod validators, and route authz rules. | Real network latency, live provider LLM behavior, or distributed failure recovery. | `scripts/run-vitest-stable.mjs:27-76`(), `scripts/__tests__/run-vitest-stable-shard.test.mjs:58-94`() |
| **CI Sharded Lanes** | Non-overlapping partition coverage across Vitest suites and sandbox typecheck lanes. | Production performance under commercial load or third-party API outages. | `.github/workflows/pr.yml:1-20`(), `tests/runner-e2e/workflow-security.test.ts:65-83`() |
| **Restart Chaos** | System resilience, active session leasing, and workspace recovery across outages. | Exhaustive bug-free behavior for custom third-party agent runtime forks. | `tests/runner-e2e/README.md:65-88`(), `tests/runner-e2e/catalog.test.ts:64-101`() |
| **Product Journeys & TestOps** | End-to-end browser workflows, chat conversational catalog logic, and artifact delivery. | Subscription costs, external provider rate-limit quirks, or human acceptance. | `doc/evals.md:1-58`(), `tests/runner-e2e/README.md:57-63`() |

Sources: `tests/runner-e2e/README.md:1-100`(), `doc/evals.md:1-58`(), `scripts/run-vitest-stable.mjs:27-76`()

---

## Subsystem Navigation: Child Pages

Paperclip divides its advanced evaluation and testing topics into three focused child pages:

1. **[CI Pipelines and Test Selection](#2.2.1)**: Explains how PR, trusted-PR, and routing workflows select, shard, and time tests using scripts like `scripts/run-vitest-stable.mjs` [scripts/run-vitest-stable.mjs:1-128](), where quality gates live, and how lockfile and report-lock policies govern execution costs.
2. **[Restart Chaos and Resilience Harness](#2.2.2)**: Documents the `tests/restart-chaos` style harnesses [tests/runner-e2e/README.md:65-88](), workload seeding, restart scheduling, observers, TTFT/wave-speed baselines, and resilience proof boundaries.
3. **[Product Journeys and Chat Feature Catalog Testing](#2.2.3)**: Covers the product-journey launcher, chat feature catalog manifests, scenario execution against live stacks [doc/evals.md:1-58](), and how TestOps plans are evaluated.

Sources: `scripts/run-vitest-stable.mjs:1-128`(), `tests/runner-e2e/README.md:65-88`(), `doc/evals.md:1-58`()

---

## Natural Language Space to Code Entity Space Mappings

To connect user-facing test goals and natural-language scenario definitions to concrete codebase structures, the following diagrams link system execution flows and test suites to their owning modules.

### Diagram 1: CI Sharding and Vitest Execution Flow

```mermaid
flowchart TB
  subgraph NaturalLanguageSpace ["Natural Language & Workflow Intent"]
    PR["Pull Request & CI Trigger\n.github/workflows/pr.yml"]
  end

  subgraph CodeEntitySpace ["Code Entity Space"]
    Script["Test Orchestrator\nscripts/run-vitest-stable.mjs"]
    ShardTest["Shard Partition Tests\nscripts/__tests__/run-vitest-stable-shard.test.mjs"]
    VitestEngine["Vitest Workspace Engine\nvitest.config.ts"]
    ServerTests["Server Integration Suites\nserver/src/__tests__/"]
  end

  PR -->|Invokes| Script
  Script -->|Uses Durations| ShardTest
  Script -->|Dispatches| VitestEngine
  VitestEngine -->|Runs| ServerTests

  style PR fill:#fff,stroke:#333,stroke-width:1px
  style Script fill:#fff,stroke:#333,stroke-width:1px
  style ShardTest fill:#fff,stroke:#333,stroke-width:1px
  style VitestEngine fill:#fff,stroke:#333,stroke-width:1px
  style ServerTests fill:#fff,stroke:#333,stroke-width:1px
```

**Explanation**: This diagram bridges pull request workflow triggers [.github/workflows/pr.yml:1-19]() to the test sharding orchestration script [scripts/run-vitest-stable.mjs:1-128]() and the underlying Vitest test execution engine.

Sources: `.github/workflows/pr.yml:1-20`(), `scripts/run-vitest-stable.mjs:1-128`(), `scripts/__tests__/run-vitest-stable-shard.test.mjs:58-94`()

---

### Diagram 2: E2E Runner Catalog and Resilience Test Execution

```mermaid
flowchart TB
  subgraph NaturalLanguageSpace ["Natural Language & Test Requirements"]
    E2EGoal["Resilience & Restart Chaos Scenarios\ntests/runner-e2e/README.md"]
  end

  subgraph CodeEntitySpace ["Code Entity Space"]
    Catalog["Test Catalog\ntests/runner-e2e/catalog.ts"]
    CatalogTest["Catalog Assertion Suite\ntests/runner-e2e/catalog.test.ts"]
    RunnerSpec["Runner E2E Specification\ntests/runner-e2e/runner.spec.ts"]
    WorkflowSecurity["Workflow Security Assertions\ntests/runner-e2e/workflow-security.test.ts"]
  end

  E2EGoal -->|Declares Scenarios| Catalog
  Catalog -->|Validated By| CatalogTest
  Catalog -->|Executed By| RunnerSpec
  WorkflowSecurity -->|Guards| WorkflowSecurity

  style E2EGoal fill:#fff,stroke:#333,stroke-width:1px
  style Catalog fill:#fff,stroke:#333,stroke-width:1px
  style CatalogTest fill:#fff,stroke:#333,stroke-width:1px
  style RunnerSpec fill:#fff,stroke:#333,stroke-width:1px
  style WorkflowSecurity fill:#fff,stroke:#333,stroke-width:1px
```

**Explanation**: This diagram connects high-level end-to-end chaos/resilience documentation [tests/runner-e2e/README.md:65-88]() to the test catalog definitions [tests/runner-e2e/catalog.ts:1-50](), catalog test assertions [tests/runner-e2e/catalog.test.ts:36-101](), and Playwright runner execution modules [tests/runner-e2e/runner.spec.ts:1-50]().

Sources: `tests/runner-e2e/README.md:65-88`(), `tests/runner-e2e/catalog.ts:1-50`(), `tests/runner-e2e/catalog.test.ts:36-101`(), `tests/runner-e2e/runner.spec.ts:1-50`()

---

## Where to Change and Investigate

| Responsibility | Source File & Lines | Related Tests | Investigation Steps |
|---|---|---|---|
| Test Sharding & Shard Balancing | `scripts/run-vitest-stable.mjs:1-128` | `scripts/__tests__/run-vitest-stable-shard.test.mjs:1-111` | Run dry-run shard tests locally to verify partition coverage and non-overlap. |
| Runner E2E Catalog & Fixtures | `tests/runner-e2e/catalog.ts:1-60` | `tests/runner-e2e/catalog.test.ts:36-101` | Inspect matrix definitions, active profiles, and environment build inputs. |
| Workflow Security & Credentials | `.github/workflows/runner-full-stack-e2e.yml:84-141` | `tests/runner-e2e/workflow-security.test.ts:17-42` | Check runner permission grants, actor allowlists, and secret scoping. |
| Product E2E Evaluation Flows | `doc/evals.md:1-58` | `tests/runner-e2e/runner.spec.ts:1-86` | Verify TestOps plan bootstrapping and oracle verification logic. |

Sources: `scripts/run-vitest-stable.mjs:1-128`(), `scripts/__tests__/run-vitest-stable-shard.test.mjs:1-111`(), `tests/runner-e2e/catalog.ts:1-60`(), `tests/runner-e2e/catalog.test.ts:36-101`(), `doc/evals.md:1-58`()

---

# Page: Frontend Architecture and Design System

# Frontend Architecture and Design System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/live-transcript-delivery.md](doc/live-transcript-delivery.md)
- [doc/plans/2026-10-22-hot-upgrade-qualification.md](doc/plans/2026-10-22-hot-upgrade-qualification.md)
- [packages/shared/src/issue-activity-identity.test.ts](packages/shared/src/issue-activity-identity.test.ts)
- [packages/shared/src/issue-activity-identity.ts](packages/shared/src/issue-activity-identity.ts)
- [packages/shared/src/project-mentions.test.ts](packages/shared/src/project-mentions.test.ts)
- [packages/shared/src/project-mentions.ts](packages/shared/src/project-mentions.ts)
- [server/src/__tests__/cloud-tenant-company-provisioning.test.ts](server/src/__tests__/cloud-tenant-company-provisioning.test.ts)
- [server/src/__tests__/heartbeat-agent-session-message.test.ts](server/src/__tests__/heartbeat-agent-session-message.test.ts)
- [server/src/__tests__/heartbeat-run-status-payload.test.ts](server/src/__tests__/heartbeat-run-status-payload.test.ts)
- [server/src/__tests__/helpers/observer-replay-report.ts](server/src/__tests__/helpers/observer-replay-report.ts)
- [server/src/__tests__/idle-accounting-work.test.ts](server/src/__tests__/idle-accounting-work.test.ts)
- [server/src/__tests__/live-events-run-read.test.ts](server/src/__tests__/live-events-run-read.test.ts)
- [server/src/__tests__/live-events-toast.test.ts](server/src/__tests__/live-events-toast.test.ts)
- [server/src/__tests__/live-events-ws.test.ts](server/src/__tests__/live-events-ws.test.ts)
- [server/src/__tests__/native-observer-replay.test.ts](server/src/__tests__/native-observer-replay.test.ts)
- [server/src/__tests__/plugin-agent-sessions.test.ts](server/src/__tests__/plugin-agent-sessions.test.ts)
- [server/src/realtime/live-event-delivery.cost.test.ts](server/src/realtime/live-event-delivery.cost.test.ts)
- [server/src/realtime/live-event-delivery.test.ts](server/src/realtime/live-event-delivery.test.ts)
- [server/src/realtime/live-event-delivery.ts](server/src/realtime/live-event-delivery.ts)
- [server/src/realtime/live-events-ws.ts](server/src/realtime/live-events-ws.ts)
- [server/src/services/heartbeat-run-status-payload.ts](server/src/services/heartbeat-run-status-payload.ts)
- [server/src/services/issue-prefix.test.ts](server/src/services/issue-prefix.test.ts)
- [server/src/services/issue-prefix.ts](server/src/services/issue-prefix.ts)
- [server/src/services/live-run-event-redaction.ts](server/src/services/live-run-event-redaction.ts)
- [tests/e2e/archived-company-url.spec.ts](tests/e2e/archived-company-url.spec.ts)
- [ui/src/App.tsx](ui/src/App.tsx)
- [ui/src/api/companies-query.test.ts](ui/src/api/companies-query.test.ts)
- [ui/src/api/companies-query.ts](ui/src/api/companies-query.ts)
- [ui/src/api/companies.test.ts](ui/src/api/companies.test.ts)
- [ui/src/components/CommentThread.test.tsx](ui/src/components/CommentThread.test.tsx)
- [ui/src/components/CommentThread.tsx](ui/src/components/CommentThread.tsx)
- [ui/src/components/InlineEditor.test.tsx](ui/src/components/InlineEditor.test.tsx)
- [ui/src/components/InlineEditor.tsx](ui/src/components/InlineEditor.tsx)
- [ui/src/components/IssueProperties.test.tsx](ui/src/components/IssueProperties.test.tsx)
- [ui/src/components/IssueProperties.tsx](ui/src/components/IssueProperties.tsx)
- [ui/src/components/Layout.production.tsx](ui/src/components/Layout.production.tsx)
- [ui/src/components/Layout.test.tsx](ui/src/components/Layout.test.tsx)
- [ui/src/components/Layout.tsx](ui/src/components/Layout.tsx)
- [ui/src/components/Layout.viewport.test.tsx](ui/src/components/Layout.viewport.test.tsx)
- [ui/src/components/MarkdownBody.test.tsx](ui/src/components/MarkdownBody.test.tsx)
- [ui/src/components/MarkdownBody.tsx](ui/src/components/MarkdownBody.tsx)
- [ui/src/components/MarkdownEditor.test.tsx](ui/src/components/MarkdownEditor.test.tsx)
- [ui/src/components/MarkdownEditor.tsx](ui/src/components/MarkdownEditor.tsx)
- [ui/src/components/MarkdownExternalLink.test.tsx](ui/src/components/MarkdownExternalLink.test.tsx)
- [ui/src/components/NewIssueDialog.test.tsx](ui/src/components/NewIssueDialog.test.tsx)
- [ui/src/components/NewIssueDialog.tsx](ui/src/components/NewIssueDialog.tsx)
- [ui/src/components/Sidebar.test.tsx](ui/src/components/Sidebar.test.tsx)
- [ui/src/components/Sidebar.tsx](ui/src/components/Sidebar.tsx)
- [ui/src/components/issue-properties/IssueProperties.tsx](ui/src/components/issue-properties/IssueProperties.tsx)
- [ui/src/components/issue-properties/relation-controls.tsx](ui/src/components/issue-properties/relation-controls.tsx)
- [ui/src/context/CompanyContext.test.tsx](ui/src/context/CompanyContext.test.tsx)
- [ui/src/context/CompanyContext.tsx](ui/src/context/CompanyContext.tsx)
- [ui/src/context/LiveUpdatesProvider.mention-pool.test.ts](ui/src/context/LiveUpdatesProvider.mention-pool.test.ts)
- [ui/src/context/LiveUpdatesProvider.test.ts](ui/src/context/LiveUpdatesProvider.test.ts)
- [ui/src/context/LiveUpdatesProvider.tsx](ui/src/context/LiveUpdatesProvider.tsx)
- [ui/src/hooks/useMobileVisualViewport.test.tsx](ui/src/hooks/useMobileVisualViewport.test.tsx)
- [ui/src/hooks/useMobileVisualViewport.ts](ui/src/hooks/useMobileVisualViewport.ts)
- [ui/src/index.css](ui/src/index.css)
- [ui/src/lib/company-routes.test.ts](ui/src/lib/company-routes.test.ts)
- [ui/src/lib/company-routes.ts](ui/src/lib/company-routes.ts)
- [ui/src/lib/company-selection.test.ts](ui/src/lib/company-selection.test.ts)
- [ui/src/lib/company-selection.ts](ui/src/lib/company-selection.ts)
- [ui/src/lib/equals-markdown.test.ts](ui/src/lib/equals-markdown.test.ts)
- [ui/src/lib/equals-markdown.ts](ui/src/lib/equals-markdown.ts)
- [ui/src/lib/issue-reference.test.ts](ui/src/lib/issue-reference.test.ts)
- [ui/src/lib/issue-reference.ts](ui/src/lib/issue-reference.ts)
- [ui/src/lib/mention-chips.ts](ui/src/lib/mention-chips.ts)
- [ui/src/lib/normalize-markdown.test.ts](ui/src/lib/normalize-markdown.test.ts)
- [ui/src/lib/normalize-markdown.ts](ui/src/lib/normalize-markdown.ts)
- [ui/src/lib/optimistic-issue-comments.test.ts](ui/src/lib/optimistic-issue-comments.test.ts)
- [ui/src/lib/optimistic-issue-comments.ts](ui/src/lib/optimistic-issue-comments.ts)
- [ui/src/lib/paste-normalization.ts](ui/src/lib/paste-normalization.ts)
- [ui/src/lib/project-workspaces-tab.test.ts](ui/src/lib/project-workspaces-tab.test.ts)
- [ui/src/lib/project-workspaces-tab.ts](ui/src/lib/project-workspaces-tab.ts)
- [ui/src/lib/router.company-task-link.test.tsx](ui/src/lib/router.company-task-link.test.tsx)
- [ui/src/lib/underscore-markdown.test.ts](ui/src/lib/underscore-markdown.test.ts)
- [ui/src/lib/underscore-markdown.ts](ui/src/lib/underscore-markdown.ts)
- [ui/src/pages/Auth.test.tsx](ui/src/pages/Auth.test.tsx)
- [ui/src/pages/Auth.tsx](ui/src/pages/Auth.tsx)
- [ui/src/pages/CompanySettingsArchive.test.tsx](ui/src/pages/CompanySettingsArchive.test.tsx)
- [ui/src/pages/CompanySettingsRenameHint.test.tsx](ui/src/pages/CompanySettingsRenameHint.test.tsx)
- [ui/src/pages/InstanceAccess.test.tsx](ui/src/pages/InstanceAccess.test.tsx)
- [ui/src/pages/InviteLanding.test.tsx](ui/src/pages/InviteLanding.test.tsx)
- [ui/src/pages/InviteLanding.tsx](ui/src/pages/InviteLanding.tsx)
- [ui/src/pages/ProjectDetail.tsx](ui/src/pages/ProjectDetail.tsx)

</details>



This page provides a high-level overview of the Paperclip frontend architecture. It traces how board UI routes, company scoping, React Query state management, live WebSocket events, and task-thread components work together to deliver an interactive web interface. 

As a parent page, this document outlines system boundaries and high-level data flows, deferring granular UI behaviors, component hierarchies, and implementation details to its designated child pages:
- [Board, Inbox, and Task Authoring UI](#2.3.1) — Covers surfaces outside the task thread: inbox aggregation, kanban/issue lists, task trees, command palette, persisted query caches, and markdown/mention authoring.
- [Task Detail and Transcript Rendering](#2.3.2) — Covers `IssueDetail`, chat threads, transcript adapters, run pills, and runner turns.

---

## 1. Routing, Company Context, and Shell Layouts

The application is structured as a single-page React application powered by React Router [ui/src/App.tsx:1-88] and wrapped in administrative shell layers [ui/src/components/Layout.tsx:1-145]. Navigation routes are typically scoped under a company prefix (e.g., `/PAP/tasks/123`), ensuring that all data fetching, mutations, and permissions are isolated to the active company context.

The shell layout (`Layout`) classifies routes to dynamically render sidebars, contextual panels, breadcrumbs, and plugin slots depending on whether the user is viewing an inbox, project board, or individual task [ui/src/components/Layout.tsx:60-145]. 

```mermaid
flowchart TB
  subgraph "Natural Language Space"
    NL_Route[""Company-Scoped Board Route""`]`
    NL_Context[""Company Isolation Context""`]`
    NL_Shell[""Application Shell & Sidebars""`]`
  end

  subgraph "Code Entity Space"
    CE_App[""ui/src/App.tsx""`]`
    CE_CompanyCtx[""ui/src/context/CompanyContext.tsx""`]`
    CE_Layout[""ui/src/components/Layout.tsx""`]`
  end

  NL_Route --> CE_App
  NL_Context --> CE_CompanyCtx
  NL_Shell --> CE_Layout
  CE_App --> CE_Layout
  CE_CompanyCtx --> CE_Layout
```
_Sources: [ui/src/App.tsx:1-88](), [ui/src/components/Layout.tsx:1-145](), [ui/src/context/CompanyContext.tsx:1-80]()_

For details on board views, inbox tabs, and task creation dialogs, see [Board, Inbox, and Task Authoring UI](#2.3.1).

---

## 2. API State Management and Realtime Events

Server state is synchronized across components using TanStack React Query alongside a custom realtime event architecture. The client maintains a single shared WebSocket connection per company via `LiveUpdatesProvider`, which receives server-sent events such as run progress updates and log activities [ui/src/context/LiveUpdatesProvider.tsx:1-179].

When live events or user mutations occur, query invalidation batchers and optimistic update helpers synchronize caches without requiring full-page reloads.

```mermaid
flowchart TB
  subgraph "Natural Language Space"
    NL_Socket[""Company WebSocket Stream""`]`
    NL_Events[""Live Run Progress & Activity""`]`
    NL_Cache[""React Query Cache Invalidation""`]`
  end

  subgraph "Code Entity Space"
    CE_Provider[""ui/src/context/LiveUpdatesProvider.tsx""`]`
    CE_Hook[""useCompanyLiveEvent()""`]`
    CE_QueryClient[""QueryClient Cache""`]`
  end

  NL_Socket --> CE_Provider
  NL_Events --> CE_Hook
  CE_Provider --> CE_QueryClient
  CE_Hook --> CE_QueryClient
```
_Sources: [ui/src/context/LiveUpdatesProvider.tsx:1-179]()_

---

## 3. Task Authoring and Transcript Rendering

Task authoring integrates rich-text editing (`MarkdownEditor`), mention autocomplete (`MentionOption`), and file attachment staging (`NewIssueDialog`) [ui/src/components/NewIssueDialog.tsx:1-116, ui/src/components/MarkdownEditor.tsx:70-117]. 

Once created, tasks render detailed timelines containing comments, run metadata, and execution transcripts. The UI adapts dynamically to active agent turns and streaming text responses [ui/src/components/CommentThread.tsx:32-112].

For details on issue details, timeline rendering, and chat transcript components, see [Task Detail and Transcript Rendering](#2.3.2).

---

## 4. Where to Change Behavior and Investigate

| Responsibility | Code Location | Key Tests | Notes / Investigation Tips |
| :------------- | :------------ | :-------- | :----------------------- |
| Application Routing | [ui/src/App.tsx]() | [ui/src/components/Layout.test.tsx]() | Modify route structures, lazy-loaded pages, or wrapper gates. |
| Company State | [ui/src/context/CompanyContext.tsx]() | [ui/src/context/CompanyContext.test.tsx]() | Inspect company selection persistence and archived checks. |
| Layout Shell | [ui/src/components/Layout.tsx]() | [ui/src/components/Layout.test.tsx]() | Adjust sidebars, mobile navigation, and plugin slot rendering. |
| Live Updates | [ui/src/context/LiveUpdatesProvider.tsx]() | [ui/src/context/LiveUpdatesProvider.test.ts]() | Tune WebSocket reconnection logic, batching, and cache invalidation. |
| Task Composition | [ui/src/components/NewIssueDialog.tsx]() | [ui/src/components/NewIssueDialog.test.tsx]() | Modify staged file attachments, draft persistence, and create payloads. |

_Sources: [ui/src/App.tsx](), [ui/src/context/CompanyContext.tsx](), [ui/src/components/Layout.tsx](), [ui/src/context/LiveUpdatesProvider.tsx](), [ui/src/components/NewIssueDialog.tsx]()_

---

# Page: Data Model and Migrations

# Data Model and Migrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/DATABASE.md](doc/DATABASE.md)
- [doc/architecture/paperclip-runner-daytona-networking.md](doc/architecture/paperclip-runner-daytona-networking.md)
- [doc/architecture/runner-copilot-capabilities.md](doc/architecture/runner-copilot-capabilities.md)
- [doc/architecture/runner-pi-capabilities.md](doc/architecture/runner-pi-capabilities.md)
- [doc/architecture/runner-rich-acp-capabilities.md](doc/architecture/runner-rich-acp-capabilities.md)
- [doc/plans/2026-10-24-recurring-server-sleep-stack.md](doc/plans/2026-10-24-recurring-server-sleep-stack.md)
- [packages/db/src/backup-lib.test.ts](packages/db/src/backup-lib.test.ts)
- [packages/db/src/backup-lib.ts](packages/db/src/backup-lib.ts)
- [packages/db/src/client.ts](packages/db/src/client.ts)
- [packages/db/src/migrations/meta/_journal.json](packages/db/src/migrations/meta/_journal.json)
- [packages/db/src/schema/chat_channels.ts](packages/db/src/schema/chat_channels.ts)
- [packages/db/src/schema/heartbeat_runs.ts](packages/db/src/schema/heartbeat_runs.ts)
- [packages/db/src/schema/index.ts](packages/db/src/schema/index.ts)
- [packages/paperclip-runner/docs/protocol-compatibility.md](packages/paperclip-runner/docs/protocol-compatibility.md)
- [packages/paperclip-runner/runner/crates/runner-core/tests/listener_port.rs](packages/paperclip-runner/runner/crates/runner-core/tests/listener_port.rs)
- [packages/shared/src/constants.ts](packages/shared/src/constants.ts)
- [packages/shared/src/index.ts](packages/shared/src/index.ts)
- [packages/shared/src/types/index.ts](packages/shared/src/types/index.ts)
- [packages/shared/src/types/issue.ts](packages/shared/src/types/issue.ts)
- [packages/shared/src/validators/index.ts](packages/shared/src/validators/index.ts)
- [packages/shared/src/validators/issue.test.ts](packages/shared/src/validators/issue.test.ts)
- [packages/shared/src/validators/issue.ts](packages/shared/src/validators/issue.ts)
- [server/src/__tests__/app-private-hostname-gate.test.ts](server/src/__tests__/app-private-hostname-gate.test.ts)
- [server/src/__tests__/chat-channels.integration.test.ts](server/src/__tests__/chat-channels.integration.test.ts)
- [server/src/__tests__/issues-service.test.ts](server/src/__tests__/issues-service.test.ts)
- [server/src/__tests__/openapi-routes.test.ts](server/src/__tests__/openapi-routes.test.ts)
- [server/src/__tests__/server-startup-feedback-export.test.ts](server/src/__tests__/server-startup-feedback-export.test.ts)
- [server/src/app.ts](server/src/app.ts)
- [server/src/index.ts](server/src/index.ts)
- [server/src/routes/issues.ts](server/src/routes/issues.ts)
- [server/src/routes/openapi.ts](server/src/routes/openapi.ts)
- [server/src/services/chat-channels.ts](server/src/services/chat-channels.ts)
- [server/src/services/chat-channels/interactions/confirmation-actions.ts](server/src/services/chat-channels/interactions/confirmation-actions.ts)
- [server/src/services/delivery-work-notifications.ts](server/src/services/delivery-work-notifications.ts)
- [server/src/services/issues.ts](server/src/services/issues.ts)
- [ui/src/api/issues.ts](ui/src/api/issues.ts)
- [ui/src/lib/queryKeys.ts](ui/src/lib/queryKeys.ts)

</details>



This page details Paperclip's data model ownership and schema migration system. It explains how persisted data is managed with PostgreSQL, how schema changes are applied transactionally, how backward compatibility is preserved, and the supported workflows for safely evolving the database state. Understanding these aspects is crucial for contributors working on storage-layer changes, data consistency, or operational tooling.

---

## Schema Ownership and Persistence Boundary

In Paperclip, the **database schema is owned and managed primarily by the `@paperclipai/db` package**, which handles:

- Database client creation and pooling using `postgres.js` and `drizzle-orm` [packages/db/src/client.ts]().
- Schema definitions using Drizzle ORM's schema DSL (e.g., tables under `schema/`).
- Migration scripts maintained in versioned SQL files under `packages/db/src/migrations/`.
- Migration orchestration, including migration inspection, reconciliation, and applying pending migrations.
- Utility functions for inspecting schema state and resetting or seeding databases.

The actual data is stored in a PostgreSQL backend, for which Paperclip supports three modes:

1. **Embedded PostgreSQL:**
   - Default for local development.
   - Zero config; embedded cluster auto-starts under an instance-specific directory.
   - Managed transparently by the server (`server` package invoking migration runtime).

2. **Local PostgreSQL deployed via Docker:**
   - Full production-like local server managed externally.
   - Migrations applied manually or via CLI.

3. **Hosted PostgreSQL on a cloud provider like Supabase:**
   - Production mode supported.
   - Connection tuning and pooling options available (`DATABASE_URL`, `DATABASE_MIGRATION_URL`).

Paperclip uses **Drizzle ORM's migration mechanism with SQL script files** to upgrade the schema safely, applying any pending migrations on startup or CLI commands.

Sources:
- [packages/db/src/client.ts]()
- [doc/DATABASE.md]()
- [packages/db/src/migration-runtime.ts]()

---

## Transactional Schema Updates and Migrations

### Migration State Tracking

Paperclip tracks schema migration states using Drizzle's migration system, which stores migration metadata in a special Postgres table `__drizzle_migrations`. Each migration file is versioned with a filename like `0142_test.sql` and associated with a hash [packages/db/src/client.ts]().

The system determines migration status by comparing **available migration files** to the **applied migrations recorded** in the table, yielding three primary states:

- `upToDate`: All migrations applied.
- `needsMigrations` with reasons like `pending-migrations` or no migration journal on non-empty DB [packages/db/src/client.ts]().

### Applying Migrations

- Migrations are **applied in transaction batches per SQL file**, using `applyPendingMigrations()` from the DB package [packages/db/src/client.ts]().
- Migration SQL scripts may contain multiple statements separated by a custom breakpoint comment `--> statement-breakpoint` [packages/db/src/client.ts]().
- Idempotency and ordering are crucial since migrations may be reapplied safely or in recovery scenarios.
- For production, migrations are run atomically during server startup or via CLI (`pnpm db:migrate`).
- Migration application is guarded by checks on database connectivity and ensures correct schema version is enforced.

### Migration Rollout Policy

- Migrations are **shall be backward-compatible** with running code [doc/DATABASE.md]().
- Schema changes follow a path of **deprecating and migrating data**, never sudden incompatible removals.
- Updates that touch user-visible timestamp columns (`updated_at`) are regulated by allowlists to avoid spurious UI data changes.
- Rollbacks are not supported; instead, switches to a previous migration state require special intervention.
- The migration workflow integrates with the instance configuration and CLI tooling.

Sources:
- [packages/db/src/client.ts]()
- [packages/db/src/client.test.ts]()
- [doc/DATABASE.md]()

---

## Schema Compatibility and Data Model Invariants

Paperclip enforces strong domain invariants in the schema layer to maintain data consistency and system guarantees:

- Tables like `issues`, `company_memberships`, `execution_workspaces`, and `heartbeat_runs` reflect core domain aggregates [packages/db/src/schema/index.ts]().
- Business logic invariants are reflected in schema constraints and guarded in migration scripts [packages/db/src/migrations/meta/_journal.json]().
- Many domain objects have explicit owner principals and foreign keys enforcing company isolation [server/src/__tests__/issues-service.test.ts]().
- Identity row locks (`FOR NO KEY UPDATE`) serialize identity changes during checkout and run steps [server/src/routes/issues.ts]().
- The schema evolves to support features like issue references, agent roles, and execution sessions, while preserving compatibility.

Contributors must maintain these invariants when evolving schema or changing data representations.

Sources:
- [doc/DATABASE.md]()
- [packages/db/src/schema/index.ts]()
- [server/src/__tests__/heartbeat-process-recovery.test.ts]()

---

## Worktree and Persistent Data Management

Paperclip supports **isolated "worktrees"**, lightweight instance environments for development and testing:

- Each worktree contains its own config, env files, embedded database directory, and backups [server/src/worktree-config.ts]().
- Worktree config and environment are stored under `<worktree>/.paperclip/`, managed via `server/src/worktree-config.ts` [server/src/worktree-config.ts]().
- On startup or CLI commands, the system repairs or isolates legacy configs to avoid cross-instance interference [server/src/worktree-config.ts]().
- Worktrees may seed initial database state from a canonical source using seed manifests [packages/db/src/backup-lib.ts]().
- Migration state and backups are worktree-scoped to enable independent development instances [packages/db/src/client.ts]().

This design enables safe schema migrations per worktree without global state corruption.

Sources:
- [server/src/worktree-config.ts]()
- [cli/src/commands/worktree.ts]()
- [cli/src/__tests__/worktree-config.test.ts]()

---

## Migration Data Flow: From Natural Language to Code Entities

Below is a diagram tracing the flow from concepts like "schema change request" to actual migration file application and data persistence.

Title: "Migration Data Flow Architecture"
```mermaid
flowchart TD
  NLSchema[""NaturalLanguageSchemaChangeRequest""]
  MFiles[""MigrationSqlFiles_packages/db/src/migrations""]
  Inspector[""MigrationInspector_inspectMigrations""]
  Applier[""MigrationApplier_applyPendingMigrations""]
  DB[""PostgresDatabase_SchemaAndTables""]
  ORM[""DrizzleOrmSchema_schema/index.ts""]
  CLI[""CliMigrateCommand_db:migrate""]
  Server[""ServerStartup_SchemaCheck""]

  NLSchema --> MFiles
  MFiles --> Inspector
  Inspector -->|Finds pending migrations| Applier
  CLI --> Applier
  Server --> Inspector
  Applier --> DB
  ORM --> DB
```
Sources:
- [packages/db/src/client.ts]()
- [cli/src/commands/worktree.ts]()

---

## Ownership of Key Classes and Functions

| Responsibility | Owner Location | Key Functions / Classes |
| :------------- | :------------- | :---------------------- |
| PostgreSQL client and pool | `packages/db/src/client.ts` | `createDb()`, `applyPendingMigrations()`, `inspectMigrations()` [packages/db/src/client.ts]() |
| Migration runtime and embedded PG | `packages/db/src/migration-runtime.ts` | `resolveMigrationConnection()`, `ensureEmbeddedPostgresConnection()` [packages/db/src/migration-runtime.ts]() |
| Worktree runtime config and repair | `server/src/worktree-config.ts` | `maybeRepairLegacyWorktreeConfigAndEnvFiles()` [server/src/worktree-config.ts]() |
| CLI commands for migrations | `cli/src/commands/worktree.ts` | `applyPendingMigrations()`, migration invocation hooks [cli/src/commands/worktree.ts]() |
| Backup and restore utilities | `packages/db/src/backup-lib.ts` | `runDatabaseBackup()`, `runDatabaseRestore()` [packages/db/src/backup-lib.ts]() |

Sources:
- [packages/db/src/client.ts]()
- [packages/db/src/migration-runtime.ts]()
- [server/src/worktree-config.ts]()
- [cli/src/commands/worktree.ts]()

---

## Supported Workflow for Changing Persisted Data

1. **Define migration in SQL**: Add a new migration file with incremental version number and idempotent SQL schema changes under `packages/db/src/migrations/` [packages/db/src/client.ts]().

2. **Update Drizzle ORM schema if needed**: Reflect structural changes in database tables within `schema/` for query consistency [packages/db/src/schema/index.ts]().

3. **Run migration locally**: Use `pnpm db:migrate` or start dev server (`pnpm dev`) which auto-applies pending migrations on startup [packages/db/src/client.ts]().

4. **Validate compatibility**: Run regression tests (`vitest`) covering migration scripts, data integrity, and application behaviors. For example, recovery tests check various scenarios that rely on consistent data models [server/src/__tests__/issues-service.test.ts]().

5. **Seed or backfill data** if needed: For issue references or new columns, run specific backfill commands [packages/db/src/backup-lib.ts]().

6. **Apply to production**: Use direct connections (no pooling) for migrations; configure environment variables carefully (`DATABASE_URL`, `DATABASE_MIGRATION_URL`) [doc/DATABASE.md]().

7. **Maintain backward compatibility**: Avoid breaking schema changes that are not backward compatible until runtime supports the new schema [doc/DATABASE.md]().

8. **Version control and rollback plans**: Keep migrations permanent and additive; rollbacks require separate compensating migrations or restore from backups [packages/db/src/client.ts]().

9. **Backups and data safety**: Use Paperclip backup features to snapshot and prune backups according to retention policies [packages/db/src/backup-lib.ts]().

Sources:
- [doc/DATABASE.md]()
- [packages/db/src/client.test.ts]()
- [packages/db/src/backup-lib.ts]()
- [cli/src/commands/worktree.ts]()
- [server/src/__tests__/issues-service.test.ts]()

---

## Diagnostic and Operational Notes

- The **embedded PostgreSQL instance** uses a data directory inside instance roots (e.g., `~/.paperclip/instances/default/db`) and is auto-provisioned by the migration runtime [packages/db/src/migration-runtime.ts]().
- The migration system ensures **single ownership of migration application** to prevent conflicts [packages/db/src/client.ts]().
- On connection loss during a transaction, no automatic retry is attempted; clients must handle and restart fresh transactions [packages/db/src/client.ts]().
- Application and migration clients are named distinctly in PostgreSQL (`application_name`) to support monitoring and debugging [packages/db/src/client.ts]().
- Applying migrations updates the `__drizzle_migrations` table, maintaining a consistent schema version state [packages/db/src/client.ts]().
- Migration inspection tools detect inconsistencies between applied and available migrations, alerting operators [packages/db/src/client.ts]().
- Worktrees isolate environment variables and database ports to avoid clashing parallel sessions [server/src/worktree-config.ts]().

Sources:
- [doc/DATABASE.md]()
- [packages/db/src/migration-runtime.ts]()
- [packages/db/src/client.ts]()
- [server/src/worktree-config.ts]()

---

## Mapping from Natural Language Concepts to Code Entities: Instance and Migration

### Diagram: "Schema Change" to Migration System and PostgreSQL

Title: "Schema Change Routing Architecture"
```mermaid
graph LR
  NaturalLanguage[""SchemaChangeProposal_DesignDocs""]
  VersionedMigrations[""SqlMigrationFiles_packages/db/src/migrations""]
  DrizzleSchema[""DrizzleOrmSchema_packages/db/src/schema""]
  MigrationInspector[""MigrationInspector_inspectMigrations""]
  MigrationApplier[""MigrationApplier_applyPendingMigrations""]
  EmbeddedPG[""EmbeddedPostgresInstance_migration-runtime.ts""]
  RuntimeDB[""RuntimeDbClient_packages/db/src/client.ts""]
  CLI[""CliMigrateCommand_cli/src/commands/worktree.ts""]

  NaturalLanguage --> VersionedMigrations
  VersionedMigrations -->|Defines changes| DrizzleSchema
  CLI --> MigrationApplier
  MigrationInspector --> MigrationApplier
  MigrationApplier --> RuntimeDB
  RuntimeDB --> EmbeddedPG
```
Sources:
- [packages/db/src/client.ts]()
- [cli/src/commands/worktree.ts]()
- [packages/db/src/migration-runtime.ts]()

### Diagram: "Worktree" to Isolated Database and Config Files

Title: "Worktree Isolation Architecture"
```mermaid
graph TD
  UserWorktree[""UserWorktreeEnvironment""]
  WorktreeConfig[""WorktreeConfigAndEnv_server/src/worktree-config.ts""]
  EmbeddedPGInstance[""EmbeddedPostgresInstance_DataDirAndPort""]
  SeedManifest[""SeedManifestAndBackup_DatabaseSeeding""]
  LocalDB[""LocalDatabaseState_Postgres""]

  UserWorktree --> WorktreeConfig
  WorktreeConfig --> EmbeddedPGInstance
  SeedManifest --> EmbeddedPGInstance
  EmbeddedPGInstance --> LocalDB
```
Sources:
- [server/src/worktree-config.ts]()
- [cli/src/commands/worktree.ts]()

---

## Where to Change It / Contributor Map

| Responsibility | Relevant Source & Lines | Related Tests | Notes for Contributors |
| :------------- | :---------------------- | :------------ | :--------------------- |
| Define and maintain migration SQL files | `packages/db/src/migrations/*.sql` | Migration tests in `packages/db/src/client.test.ts` [packages/db/src/client.test.ts]() | Write idempotent, backward-compatible SQL |
| Migration runtime, embedded PG control | `packages/db/src/migration-runtime.ts` [packages/db/src/migration-runtime.ts]() | Embedded PostgreSQL support tests | Controls embedded PG lifecycle and ports |
| Schema inspection & migration application | `packages/db/src/client.ts` [packages/db/src/client.ts]() | `packages/db/src/client.test.ts` [packages/db/src/client.test.ts]() | Orchestrate migration application |
| Worktree config repair & isolation | `server/src/worktree-config.ts` [server/src/worktree-config.ts]() | `server/src/__tests__/worktree-config.test.ts` | Updates isolated .paperclip configs/envs |
| CLI migration commands and integration | `cli/src/commands/worktree.ts` [cli/src/commands/worktree.ts]() | `cli/src/__tests__/worktree.test.ts` | Worktree environment migration entry points |
| Backups related to migration safety | `packages/db/src/backup-lib.ts` [packages/db/src/backup-lib.ts]() | `packages/db/src/backup-lib.test.ts` [packages/db/src/backup-lib.test.ts]() | For backup & pruning in production |

Sources:
- [packages/db/src/client.ts]()
- [packages/db/src/migration-runtime.ts]()
- [server/src/worktree-config.ts]()
- [cli/src/commands/worktree.ts]()
- [packages/db/src/backup-lib.ts]()
- [cli/src/__tests__/worktree.test.ts]()
- [server/src/__tests__/worktree-config.test.ts]()

---

## How to Investigate Migration or Data Model Issues

- **Migration status:** Use `inspectMigrations()` to verify what is applied vs. pending [packages/db/src/client.ts]().
- **Schema mismatches:** Compare table and column existence with expected Drizzle schema [packages/db/src/schema/index.ts]().
- **Embedded PG issues:** Check instance data directory, pid files, and active ports (logs from `migration-runtime.ts`) [packages/db/src/migration-runtime.ts]().
- **Migration test failures:** Look into `packages/db/src/client.test.ts` for migration reapplication and compatibility tests [packages/db/src/client.test.ts]().
- **Worktree config repair:** Debug with `server/src/worktree-config.ts` to verify environment variable injection and config isolation [server/src/worktree-config.ts]().
- **Backup validation:** Confirm backups exist and pruning honors retention with `backup-lib` [packages/db/src/backup-lib.ts]().

Sources:
- [doc/DATABASE.md]()
- [packages/db/src/migration-runtime.ts]()
- [packages/db/src/client.ts]()
- [server/src/worktree-config.ts]()

---

# Summary

Paperclip's data model is the authoritative persisted state stored in PostgreSQL managed via Drizzle ORM and version-controlled SQL migrations [packages/db/src/client.ts](). The embedded PostgreSQL strategy provides a seamless development experience with isolated worktrees, configuration repair, and on-demand migration application [packages/db/src/migration-runtime.ts](). Migrations apply atomically and must preserve compatibility with running code [doc/DATABASE.md](). The migration lifecycle coordinates tightly with instance config and CLI tooling, ensuring schema correctness and safe schema evolution [cli/src/commands/worktree.ts]().

For contributors, direct changes only belong in migration scripts and the Drizzle ORM schema [packages/db/src/schema/index.ts](). All migrations must be thoroughly tested under the embedded PostgreSQL environment and satisfy backward compatibility policies before production rollout [packages/db/src/client.test.ts](). Worktree config and embedded instance management centralize deployment isolation, backed by robust backup and restore procedures [server/src/worktree-config.ts]().

Sources:
- [packages/db/src/client.ts]()
- [packages/db/src/migration-runtime.ts]()
- [doc/DATABASE.md]()
- [server/src/worktree-config.ts]()
- [cli/src/commands/worktree.ts]()
- [packages/db/src/backup-lib.ts]()
- [cli/src/__tests__/worktree.test.ts]()
- [server/src/__tests__/worktree-config.test.ts]()

---

This page is a LEAF page; for deeper domain entity relationships see [1.2 Domain Model and Invariants](), for runtime flows see [1.3 A Task from Request to Work Product](), and for deployment guidance see [2.5 Deployment and Releases]().

---

# Page: Deployment and Releases

# Deployment and Releases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/tests/cloud-readiness.test.mjs](.github/scripts/tests/cloud-readiness.test.mjs)
- [.github/scripts/tests/lockfile-refresh-workflows.test.mjs](.github/scripts/tests/lockfile-refresh-workflows.test.mjs)
- [.github/scripts/tests/post-merge-runner-routing.test.mjs](.github/scripts/tests/post-merge-runner-routing.test.mjs)
- [.github/scripts/tests/release-runner-cache.test.mjs](.github/scripts/tests/release-runner-cache.test.mjs)
- [.github/workflows/cloud-readiness.yml](.github/workflows/cloud-readiness.yml)
- [.github/workflows/docker-app-check.yml](.github/workflows/docker-app-check.yml)
- [.github/workflows/docker-merge-group.yml](.github/workflows/docker-merge-group.yml)
- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [.github/workflows/merge-queue-checks.yml](.github/workflows/merge-queue-checks.yml)
- [.github/workflows/release-verify.yml](.github/workflows/release-verify.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/runner-chaos-evals.yml](.github/workflows/runner-chaos-evals.yml)
- [.github/workflows/runner-image.yml](.github/workflows/runner-image.yml)
- [Dockerfile](Dockerfile)
- [cli/esbuild.config.mjs](cli/esbuild.config.mjs)
- [doc/DOCKER.md](doc/DOCKER.md)
- [doc/PUBLISHING.md](doc/PUBLISHING.md)
- [doc/RELEASE-AUTOMATION-SETUP.md](doc/RELEASE-AUTOMATION-SETUP.md)
- [doc/RELEASING.md](doc/RELEASING.md)
- [doc/cloud-build-readiness.md](doc/cloud-build-readiness.md)
- [doc/plans/2026-03-17-release-automation-and-versioning.md](doc/plans/2026-03-17-release-automation-and-versioning.md)
- [doc/preview-release-artifacts.md](doc/preview-release-artifacts.md)
- [doc/runner-image-contract.md](doc/runner-image-contract.md)
- [doc/spec/invite-flow.md](doc/spec/invite-flow.md)
- [packages/paperclip-runner/scripts/build-inputs.mjs](packages/paperclip-runner/scripts/build-inputs.mjs)
- [packages/paperclip-runner/scripts/build-provider-pack.mjs](packages/paperclip-runner/scripts/build-provider-pack.mjs)
- [scripts/__tests__/merge-queue-checks-workflow.test.mjs](scripts/__tests__/merge-queue-checks-workflow.test.mjs)
- [scripts/__tests__/release-dry-run-notes.test.mjs](scripts/__tests__/release-dry-run-notes.test.mjs)
- [scripts/__tests__/release-verify-workflow.test.mjs](scripts/__tests__/release-verify-workflow.test.mjs)
- [scripts/acpx-patch-packaging.test.mjs](scripts/acpx-patch-packaging.test.mjs)
- [scripts/check-release-runner-lockfile.mjs](scripts/check-release-runner-lockfile.mjs)
- [scripts/check-runner-image-expectation.mjs](scripts/check-runner-image-expectation.mjs)
- [scripts/cli-bundled-npm-dependencies.mjs](scripts/cli-bundled-npm-dependencies.mjs)
- [scripts/cloud-readiness-runner-loss.mjs](scripts/cloud-readiness-runner-loss.mjs)
- [scripts/cloud-readiness-runner-loss.test.mjs](scripts/cloud-readiness-runner-loss.test.mjs)
- [scripts/cloud-release-admission.mjs](scripts/cloud-release-admission.mjs)
- [scripts/cloud-source-verification.mjs](scripts/cloud-source-verification.mjs)
- [scripts/cloud-source-verification.test.mjs](scripts/cloud-source-verification.test.mjs)
- [scripts/create-github-release.sh](scripts/create-github-release.sh)
- [scripts/create-provider-pack-archive.mjs](scripts/create-provider-pack-archive.mjs)
- [scripts/generate-npm-package-json.mjs](scripts/generate-npm-package-json.mjs)
- [scripts/github-actions-reader.mjs](scripts/github-actions-reader.mjs)
- [scripts/merge-group-image.mjs](scripts/merge-group-image.mjs)
- [scripts/merge-group-image.test.mjs](scripts/merge-group-image.test.mjs)
- [scripts/prepare-bundled-package.mjs](scripts/prepare-bundled-package.mjs)
- [scripts/preview-artifacts.mjs](scripts/preview-artifacts.mjs)
- [scripts/preview-artifacts.test.mjs](scripts/preview-artifacts.test.mjs)
- [scripts/release-lib.sh](scripts/release-lib.sh)
- [scripts/release-lib.test.mjs](scripts/release-lib.test.mjs)
- [scripts/release.sh](scripts/release.sh)
- [scripts/reuse-canary-image.test.mjs](scripts/reuse-canary-image.test.mjs)
- [scripts/rollback-latest.sh](scripts/rollback-latest.sh)
- [scripts/runner-image-layout.mjs](scripts/runner-image-layout.mjs)
- [scripts/runner-image-oci.mjs](scripts/runner-image-oci.mjs)
- [scripts/runner-image-publish.mjs](scripts/runner-image-publish.mjs)
- [scripts/runner-image-resolve.mjs](scripts/runner-image-resolve.mjs)
- [scripts/watch-release-source.mjs](scripts/watch-release-source.mjs)
- [server/scripts/prepare-runner-vendor.mjs](server/scripts/prepare-runner-vendor.mjs)
- [server/scripts/prepare-runner-vendor.test.mjs](server/scripts/prepare-runner-vendor.test.mjs)
- [server/src/__tests__/access-routes-permissions-upgrade.test.ts](server/src/__tests__/access-routes-permissions-upgrade.test.ts)
- [server/src/__tests__/cloud-image-bundled-plugins.test.ts](server/src/__tests__/cloud-image-bundled-plugins.test.ts)
- [server/src/__tests__/cloud-image-sentry.test.ts](server/src/__tests__/cloud-image-sentry.test.ts)
- [server/src/__tests__/docker-build-stamp.test.ts](server/src/__tests__/docker-build-stamp.test.ts)
- [server/src/__tests__/docker-image-layer-reuse.test.ts](server/src/__tests__/docker-image-layer-reuse.test.ts)
- [server/src/__tests__/docker-runner-workflows.test.ts](server/src/__tests__/docker-runner-workflows.test.ts)
- [server/src/__tests__/runner-image-identity.test.ts](server/src/__tests__/runner-image-identity.test.ts)
- [server/src/__tests__/runner-image-layout.test.ts](server/src/__tests__/runner-image-layout.test.ts)
- [server/src/__tests__/runner-image-publish.test.ts](server/src/__tests__/runner-image-publish.test.ts)
- [server/src/__tests__/runner-image-resolve.test.ts](server/src/__tests__/runner-image-resolve.test.ts)
- [server/src/__tests__/runner-image-workflow.test.ts](server/src/__tests__/runner-image-workflow.test.ts)
- [server/src/__tests__/runner-lockfile-guards.test.ts](server/src/__tests__/runner-lockfile-guards.test.ts)
- [server/src/services/native-runtime/remote-provider-pack-authority.test.ts](server/src/services/native-runtime/remote-provider-pack-authority.test.ts)
- [server/src/services/native-runtime/remote-provider-pack-authority.ts](server/src/services/native-runtime/remote-provider-pack-authority.ts)
- [server/src/services/native-runtime/remote-provider-pack-verification.test.ts](server/src/services/native-runtime/remote-provider-pack-verification.test.ts)
- [server/src/services/native-runtime/remote-provider-pack-verification.ts](server/src/services/native-runtime/remote-provider-pack-verification.ts)
- [server/src/services/native-runtime/remote-provider-pack.test.ts](server/src/services/native-runtime/remote-provider-pack.test.ts)
- [server/src/services/native-runtime/remote-provider-pack.ts](server/src/services/native-runtime/remote-provider-pack.ts)

</details>



This page provides a high-level overview of the deployment and release processes in Paperclip, connecting the deployment topology, configuration, build artifacts, database migrations, and release verification. It is intended for contributors who modify or extend Paperclip's operational behavior and need to understand how code changes propagate into running instances and published releases. For detailed networking and public ingress configuration, refer to the child page [Public Access and the Tailscale HTTPS Broker](#2.5.1).

---

## Overview

Paperclip’s deployment and release architecture is designed around a multi-channel versioning and promotion model that ensures quality at every stage—from development commits to public stable releases. Releases propagate through sequential channels defined in release workflows and scripts:

- **Canary**: Automatically published on every push to the `master` branch, representing the latest development snapshot [doc/RELEASING.md:5-7]().
- **Nightly**: Scheduled promotion of the newest canary passing smoke tests [doc/RELEASING.md:8-10]().
- **Beta**: Manually approved promotion of a nightly, intended for broader soak testing [doc/RELEASING.md:10-12]().
- **Stable**: Manually approved promotion of a beta that has soaked for at least three days (or given a documented exception), published to users [doc/RELEASING.md:11-13]().

Each channel produces distinct Docker images, npm packages, git tags, and release artifacts.

Sources:  
- `doc/RELEASING.md:1-20`()  
- `.github/workflows/release.yml:1-30`()  

---

## Deployment Topology

Paperclip instances can be deployed in various configurations from local development environments to fully authenticated cloud deployments. These configurations are controlled primarily via environment variables and Docker image targets.

The Docker image built from the root `Dockerfile` contains:
- Node.js 24 runtime with bundled CLI and server packages [Dockerfile:2-8]()
- Agent CLI tools and dependencies (`git`, `gh`, `curl`, `wget`, `ripgrep`, `python3`) [Dockerfile:5-7]()
- Pre-built runtime bundles such as `server/dist-runtime/index.mjs` [doc/DOCKER.md:36-39]()

The standard Docker build produces multi-architecture images (Linux AMD64 and ARM64). The application image takes its isolated Runner daemon directly from the `runner-artifacts` build stage without requiring a local Rust toolchain or C compiler during the application build [doc/DOCKER.md:81-98]().

Sources:  
- `Dockerfile:1-130`()  
- `doc/DOCKER.md:1-124`()  

---

## Build Artifacts and Packaging

The release system builds several artifact types:
- **npm Packages**: The `paperclipai` CLI and related public workspace packages (`@paperclipai/server`, adapters, shared libraries) published via npm trusted publishing [doc/RELEASE-AUTOMATION-SETUP.md:30-40]().
- **Docker Images**: Multi-arch production images tagged with semantic versioning tags per release channel (`:canary`, `:nightly`, `:beta`, `:latest`) [doc/RELEASING.md:21-30]().
- **Runner Artifacts**: Isolated daemon binaries and remote provider packs built and verified independently per the runner image contract [doc/runner-image-contract.md:1-35]().

Version rewrites occur in temporary states during release execution to embed the appropriate calendar or pre-release version into all packages consistently without polluting version control [scripts/release.sh:56-58]().

Sources:  
- `doc/RELEASING.md:21-50`()  
- `doc/runner-image-contract.md:1-50`()  
- `scripts/release.sh:50-75`()  

---

## Release Workflow and Versioning Model

Paperclip uses calendar-friendly semver-compatible versions managed by shell libraries and automated workflows:

| Channel | Version Format | Description |
|---|---|---|
| Stable | `YYYY.MDD.P` | Official, user-facing release [doc/RELEASING.md:25]() |
| Canary | `YYYY.MDD.P-canary.N` | Latest commit on `master` branch [doc/RELEASING.md:26]() |
| Nightly | `YYYY.MDD.P-nightly.N` | Promoted canary after smoke testing [doc/RELEASING.md:27]() |
| Beta | `YYYY.MDD.P-beta.N` | Manually approved promotion of nightly [doc/RELEASING.md:28]() |

The release entrypoint `scripts/release.sh` enforces branch requirements, computes next versions using `scripts/release-lib.sh`, verifies registry package visibility, and manages git tagging [scripts/release.sh:170-200]().

Sources:  
- `doc/RELEASING.md:21-80`()  
- `scripts/release.sh:1-150`()  
- `scripts/release-lib.sh:1-120`()  

---

## Release Automation Diagram

```mermaid
flowchart TB
  subgraph "Release Execution"
    A[PushToMaster] -->|"scripts/release.sh canary"| B[CanaryPublish]
    B --> C[ScheduledNightly]
    C --> D[NightlySmokeTest]
    D -->|"Pass"| E[NightlyPublish]
    E --> F[ManualBetaRequest]
    F --> G[GithubEnvironmentNpmBeta]
    G --> H[BetaPublish]
    H --> I[ManualStableRequest]
    I --> J[GithubEnvironmentNpmStable]
    J --> K[StablePublishAndTag]
  end
  
  subgraph "Artifact Targets"
  B & E & H & K --> L[NpmPackages]
  E & H & K --> M[DockerImagesMultiArch]
  K --> N[GitHubReleaseAndChangelog]
  end

  Sources:
- `scripts/release.sh`()
- `scripts/release-lib.sh`()
- `.github/workflows/release.yml`()
- `.github/workflows/docker.yml`()
```

Sources:
- `scripts/release.sh:1-190`()
- `scripts/release-lib.sh:1-100`()
- `.github/workflows/release.yml:1-50`()
- `.github/workflows/docker.yml:1-40`()

---

## Where to Change Deployment and Release Behavior

| Responsibility | Code Location / File | Tests / Validation |
|---|---|---|
| Release versioning and tagging flow | `scripts/release.sh`, `scripts/release-lib.sh` | `scripts/release-lib.test.mjs` [scripts/release.sh:1-50]() |
| Docker image builds and multi-arch setup | `.github/workflows/docker.yml`, `Dockerfile` | `.github/workflows/docker.yml` [Dockerfile:1-30]() |
| CI workflows and approval gates | `.github/workflows/release.yml`, GitHub environment settings | `.github/workflows/release.yml` [doc/RELEASE-AUTOMATION-SETUP.md:110-180]() |
| Public ingress and Tailscale networking | `packages/tailscale-https-broker/` | See child page [Public Access and the Tailscale HTTPS Broker](#2.5.1) |

Sources:
- `scripts/release.sh:1-60`()
- `.github/workflows/docker.yml:1-50`()
- `.github/workflows/release.yml:1-40`()

---

## Child Pages

- **2.5.1 Public Access and the Tailscale HTTPS Broker** — Document the `tailscale-https-broker` package and related networking/hostname gating: what it provisions, its deployment assumptions, and how it interacts with the server's allowed-hostname checks. For details, see [Public Access and the Tailscale HTTPS Broker](#2.5.1).

Sources:
- `packages/tailscale-https-broker/`()

---

# Page: Orchestrate Work

# Orchestrate Work

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [maps/agent-access-map/tasks.md](maps/agent-access-map/tasks.md)
- [maps/feature-map/tasks.md](maps/feature-map/tasks.md)
- [server/src/__tests__/assigned-work-invariant.test.ts](server/src/__tests__/assigned-work-invariant.test.ts)
- [server/src/__tests__/assigned-work-sweep-round-trips.test.ts](server/src/__tests__/assigned-work-sweep-round-trips.test.ts)
- [server/src/__tests__/failed-continuation-continues-again.test.ts](server/src/__tests__/failed-continuation-continues-again.test.ts)
- [server/src/__tests__/heartbeat-process-recovery.test.ts](server/src/__tests__/heartbeat-process-recovery.test.ts)
- [server/src/__tests__/heartbeat-retry-scheduling.test.ts](server/src/__tests__/heartbeat-retry-scheduling.test.ts)
- [server/src/__tests__/heartbeat-workspace-branch-containment.test.ts](server/src/__tests__/heartbeat-workspace-branch-containment.test.ts)
- [server/src/__tests__/helpers/heartbeat-queue.ts](server/src/__tests__/helpers/heartbeat-queue.ts)
- [server/src/__tests__/issue-monitor-scheduler.test.ts](server/src/__tests__/issue-monitor-scheduler.test.ts)
- [server/src/__tests__/legacy-workspace-restore-recovery.test.ts](server/src/__tests__/legacy-workspace-restore-recovery.test.ts)
- [server/src/__tests__/native-session-resumption.test.ts](server/src/__tests__/native-session-resumption.test.ts)
- [server/src/services/fresh-continuation-fallback.test.ts](server/src/services/fresh-continuation-fallback.test.ts)
- [server/src/services/fresh-continuation-fallback.ts](server/src/services/fresh-continuation-fallback.ts)
- [server/src/services/heartbeat.ts](server/src/services/heartbeat.ts)
- [server/src/services/heartbeat/retries.test.ts](server/src/services/heartbeat/retries.test.ts)
- [server/src/services/heartbeat/retries.ts](server/src/services/heartbeat/retries.ts)
- [server/src/services/heartbeat/run-completion.test.ts](server/src/services/heartbeat/run-completion.test.ts)
- [server/src/services/heartbeat/run-completion.ts](server/src/services/heartbeat/run-completion.ts)
- [server/src/services/heartbeat/run-lifecycle.ts](server/src/services/heartbeat/run-lifecycle.ts)
- [server/src/services/heartbeat/scheduling.test.ts](server/src/services/heartbeat/scheduling.test.ts)
- [server/src/services/heartbeat/scheduling.ts](server/src/services/heartbeat/scheduling.ts)
- [server/src/services/heartbeat/stalled-queued-run.ts](server/src/services/heartbeat/stalled-queued-run.ts)
- [server/src/services/legacy-execution-recovery.test.ts](server/src/services/legacy-execution-recovery.test.ts)
- [server/src/services/legacy-execution-recovery.ts](server/src/services/legacy-execution-recovery.ts)
- [server/src/services/native-runtime/native-finalization-reconciler.ts](server/src/services/native-runtime/native-finalization-reconciler.ts)
- [server/src/services/native-runtime/native-terminal-status-projection.test.ts](server/src/services/native-runtime/native-terminal-status-projection.test.ts)
- [server/src/services/recovery/assigned-work-invariant.test.ts](server/src/services/recovery/assigned-work-invariant.test.ts)
- [server/src/services/recovery/assigned-work-invariant.ts](server/src/services/recovery/assigned-work-invariant.ts)
- [server/src/services/recovery/assigned-work-sweep.ts](server/src/services/recovery/assigned-work-sweep.ts)
- [server/src/services/recovery/continuation-ledger.ts](server/src/services/recovery/continuation-ledger.ts)
- [server/src/services/recovery/service.pause-durability.test.ts](server/src/services/recovery/service.pause-durability.test.ts)
- [server/src/services/recovery/service.ts](server/src/services/recovery/service.ts)
- [server/src/services/recovery/stranded-notice.test.ts](server/src/services/recovery/stranded-notice.test.ts)
- [server/src/services/recovery/stranded-notice.ts](server/src/services/recovery/stranded-notice.ts)
- [server/src/services/recovery/sweep-saved-work-continuation.ts](server/src/services/recovery/sweep-saved-work-continuation.ts)
- [server/src/services/recovery/task-automatic-attempts.ts](server/src/services/recovery/task-automatic-attempts.ts)
- [ui/src/components/IssueMonitorBanner.test.tsx](ui/src/components/IssueMonitorBanner.test.tsx)
- [ui/src/components/IssueMonitorBanner.tsx](ui/src/components/IssueMonitorBanner.tsx)
- [ui/src/lib/issue-monitor.test.tsx](ui/src/lib/issue-monitor.test.tsx)
- [ui/src/lib/issue-monitor.ts](ui/src/lib/issue-monitor.ts)

</details>



## Purpose and scope

This parent page explains the control-plane question behind task orchestration: **who owns the next action, and what makes that action proceed or wait?** In Paperclip’s implementation language, a task is often an issue. Assignment, status, execution, and task relationships describe different things; keeping them distinct helps contributors find the right policy to change. [doc/execution-semantics.md:7-20]()

This page is a route through the orchestration subsystem, not a detailed policy reference. Use the child pages below for assignment and execution gates, durable scheduling, completion and review, or cancellation and recovery. [server/src/services/heartbeat.ts:1-17]()

Sources: [doc/execution-semantics.md:7-20](), [server/src/services/heartbeat.ts:1-17]()

## Mental model: ownership is not execution

An issue has at most one assignee: an agent or a human user. That ownership answers who is responsible for the next action; it does not, by itself, prove that an agent run is active. Issue status also signals expectations: for example, agent-owned `in_progress` work is execution-backed, while user-owned `in_progress` represents human ownership. [doc/execution-semantics.md:57-65](), [doc/execution-semantics.md:78-113]()

Paperclip separately tracks issue structure, blocker dependencies, ownership, and execution. Parentage is not a blocker, and a successful run is not the same decision as completing the issue. For an issue to wait safely, the system needs a routable waiting path rather than prose alone. [doc/execution-semantics.md:13-20](), [doc/execution-semantics.md:115-134]()

Sources: [doc/execution-semantics.md:13-20](), [doc/execution-semantics.md:57-65](), [doc/execution-semantics.md:78-113](), [doc/execution-semantics.md:115-134]()

## From ownership to the next action

A practical way to investigate a task is to ask, in order: **Who is assigned? What status and blockers govern it? Is there an execution run or a durable wake? If execution stopped, what evidence and recovery action are recorded?** The orchestration entry point, `server/src/services/heartbeat.ts`, composes scheduling, dispatch, run control, lifecycle, and recovery responsibilities; the specific decisions are implemented in their narrower services. [server/src/services/heartbeat.ts:1-17](), [server/src/services/heartbeat.ts:53-101]()

The diagram maps product concepts to code entities. It is an orientation map, not a claim that every task follows one synchronous path: scheduling, gating, completion, and recovery are distinct policies. [server/src/services/heartbeat.ts:1-17](), [server/src/services/heartbeat.ts:53-101](), [doc/execution-semantics.md:13-20]()

### Diagram: Task ownership and orchestration entities

```mermaid
flowchart LR
  User["User or board operator"] -->|"assigns"| Issue["issues: assigneeAgentId or assigneeUserId"]
  Issue -->|"has status and dependencies"| Policy["Issue status and blocker policy"]
  Policy -->|"may admit work"| Wake["agentWakeupRequests and scheduling"]
  Wake -->|"dispatches"| Heartbeat["server/src/services/heartbeat.ts"]
  Heartbeat -->|"creates or controls"| Run["heartbeatRuns"]
  Run -->|"result is assessed"| Finalizer["native-run-finalizer.ts"]
  Finalizer -->|"commits a status decision"| Decision["statusDecisions and statusDecisionEffects"]
  Run -->|"interruption is reconciled"| Recovery["server/src/services/recovery/service.ts"]
```

Sources: [server/src/services/heartbeat.ts:1-17](), [server/src/services/heartbeat.ts:53-101](), [server/src/services/native-runtime/native-run-finalizer.ts:14-65](), [server/src/services/recovery/service.ts:24-33](), [server/src/services/recovery/service.ts:65-89](), [doc/execution-semantics.md:57-65]()

### How the child pages fit together

The child pages divide the lifecycle by the policy question being answered: whether work has an owner and may start, whether it should be scheduled for later, how a result becomes a task decision, and how an interruption is handled. The heartbeat service registers dispatch and recovery work alongside separate completion, review, and scheduling work, illustrating why these are related but distinct concerns. [server/src/services/heartbeat.ts:1-17](), [server/src/services/heartbeat.ts:53-101]()

| Policy question | Read next |
|---|---|
| Who owns the task, and may an execution start? | [Assignment, Checkout, and Execution Gates](#3.1) |
| How is future work represented and resumed? | [Scheduling, Routines, and Continuations](#3.2) |
| What turns a run result into a task disposition or human decision? | [Completion, Review, and Human Decisions](#3.3) |
| How is a stop verified, and what happens after interruption? | [Cancellation and Recovery](#3.4) |

Sources: [server/src/services/heartbeat.ts:1-17](), [server/src/services/heartbeat.ts:53-101]()

## Child pages

### 3.1 Assignment, Checkout, and Execution Gates

Start here when the question is whether a task has the right owner and whether policy permits a run to execute. The assignment invariant is single-assignee; execution and issue status are separate concerns, so inspect both ownership and the relevant gate rather than inferring a live run from assignment alone. [doc/execution-semantics.md:57-76](), [doc/execution-semantics.md:78-113]()

For details, see [Assignment, Checkout, and Execution Gates](#3.1).

Sources: [doc/execution-semantics.md:57-76](), [doc/execution-semantics.md:78-113]()

### 3.2 Scheduling, Routines, and Continuations

Start here when work is eligible later, deferred, or needs a continuation. The heartbeat orchestration registers dispatch and recovery work separately from scheduling, so a queued or scheduled wake should be investigated as a durable admission path—not treated as proof that an execution run has started. [server/src/services/heartbeat.ts:1-17](), [server/src/services/heartbeat.ts:53-101]()

For details, see [Scheduling, Routines, and Continuations](#3.2).

Sources: [server/src/services/heartbeat.ts:1-17](), [server/src/services/heartbeat.ts:53-101]()

### 3.3 Completion, Review, and Human Decisions

Start here when an agent has returned a result but the task’s final status or next owner is unclear. The implementation separates run-result handling, status decisions, and review-related work; do not infer task completion from successful execution alone. [server/src/services/native-runtime/native-run-finalizer.ts:14-25](), [server/src/services/native-runtime/native-run-finalizer.ts:53-65]()

For details, see [Completion, Review, and Human Decisions](#3.3).

Sources: [server/src/services/native-runtime/native-run-finalizer.ts:14-25](), [server/src/services/native-runtime/native-run-finalizer.ts:53-65]()

### 3.4 Cancellation and Recovery

Start here when a run is interrupted, cancellation is pending, or a task appears stranded. Recovery considers run and task state and includes reconciliation paths; a retry acknowledgement alone should not be mistaken for evidence that execution resumed. [server/src/services/recovery/service.ts:24-33](), [maps/feature-map/recovery.md:7-10]()

For details, see [Cancellation and Recovery](#3.4).

Sources: [server/src/services/recovery/service.ts:24-33](), [maps/feature-map/recovery.md:7-10]()

## Tracing a stalled task

Use persisted ownership, status, run, wake, and recovery evidence to locate the decision boundary. If the issue is `blocked`, check that it has a routable wait—such as a blocker, pending interaction or linked approval, or a structured unblock descriptor. Prose that merely names an owner or action is not itself a routable wait. [doc/execution-semantics.md:115-134]()

Then follow the matching child page: admission and ownership in [Assignment, Checkout, and Execution Gates](#3.1); future eligibility in [Scheduling, Routines, and Continuations](#3.2); task disposition in [Completion, Review, and Human Decisions](#3.3); or stop evidence and repair in [Cancellation and Recovery](#3.4). The heartbeat orchestration service brings these work categories together, while recovery has its own service. [server/src/services/heartbeat.ts:1-17](), [server/src/services/recovery/service.ts:24-33]()

Sources: [doc/execution-semantics.md:115-134](), [server/src/services/heartbeat.ts:1-17](), [server/src/services/recovery/service.ts:24-33]()

---

# Page: Assignment, Checkout, and Execution Gates

# Assignment, Checkout, and Execution Gates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/LOW-TRUST-PRESETS.md](doc/LOW-TRUST-PRESETS.md)
- [doc/plans/2026-10-15-retained-reader-query-batches.md](doc/plans/2026-10-15-retained-reader-query-batches.md)
- [packages/db/src/migrations/0485_moaning_ultimatum.sql](packages/db/src/migrations/0485_moaning_ultimatum.sql)
- [packages/db/src/migrations/0486_heartbeat_runs_company_finished_index.sql](packages/db/src/migrations/0486_heartbeat_runs_company_finished_index.sql)
- [packages/db/src/migrations/meta/0485_snapshot.json](packages/db/src/migrations/meta/0485_snapshot.json)
- [packages/db/src/migrations/meta/0486_snapshot.json](packages/db/src/migrations/meta/0486_snapshot.json)
- [packages/db/src/schema/automatic_run_brakes.ts](packages/db/src/schema/automatic_run_brakes.ts)
- [packages/paperclip-runner/src/live/runnerd-codex-transport-close-proof.test.ts](packages/paperclip-runner/src/live/runnerd-codex-transport-close-proof.test.ts)
- [server/scripts/benchmark-workspace-admission.ts](server/scripts/benchmark-workspace-admission.ts)
- [server/src/__tests__/assigned-work-stalled-queued-run.test.ts](server/src/__tests__/assigned-work-stalled-queued-run.test.ts)
- [server/src/__tests__/authorization-service.test.ts](server/src/__tests__/authorization-service.test.ts)
- [server/src/__tests__/automatic-run-brake-import.test.ts](server/src/__tests__/automatic-run-brake-import.test.ts)
- [server/src/__tests__/heartbeat-lock-release-on-reassignment.test.ts](server/src/__tests__/heartbeat-lock-release-on-reassignment.test.ts)
- [server/src/__tests__/heartbeat-native-predispatch-retry.test.ts](server/src/__tests__/heartbeat-native-predispatch-retry.test.ts)
- [server/src/__tests__/heartbeat-stale-queue-invalidation.test.ts](server/src/__tests__/heartbeat-stale-queue-invalidation.test.ts)
- [server/src/__tests__/heartbeat-undispatched-execution-wait.test.ts](server/src/__tests__/heartbeat-undispatched-execution-wait.test.ts)
- [server/src/__tests__/issue-agent-mutation-ownership-routes.test.ts](server/src/__tests__/issue-agent-mutation-ownership-routes.test.ts)
- [server/src/__tests__/issues-goal-context-routes.test.ts](server/src/__tests__/issues-goal-context-routes.test.ts)
- [server/src/__tests__/legacy-continuation-authority.test.ts](server/src/__tests__/legacy-continuation-authority.test.ts)
- [server/src/__tests__/legacy-workspace-rehome.test.ts](server/src/__tests__/legacy-workspace-rehome.test.ts)
- [server/src/__tests__/low-trust-red-team-routes.test.ts](server/src/__tests__/low-trust-red-team-routes.test.ts)
- [server/src/__tests__/recovery-wake-herd.test.ts](server/src/__tests__/recovery-wake-herd.test.ts)
- [server/src/__tests__/repository-root-reader-queries.test.ts](server/src/__tests__/repository-root-reader-queries.test.ts)
- [server/src/__tests__/task-workspace-repositories-persistence.test.ts](server/src/__tests__/task-workspace-repositories-persistence.test.ts)
- [server/src/__tests__/task-workspace-source-copy-privacy.test.ts](server/src/__tests__/task-workspace-source-copy-privacy.test.ts)
- [server/src/modules/agent-lifecycle/__tests__/resource-wait-stop.test.ts](server/src/modules/agent-lifecycle/__tests__/resource-wait-stop.test.ts)
- [server/src/modules/run-dispatch/adapters/postgres.test.ts](server/src/modules/run-dispatch/adapters/postgres.test.ts)
- [server/src/modules/run-dispatch/adapters/postgres.ts](server/src/modules/run-dispatch/adapters/postgres.ts)
- [server/src/modules/run-dispatch/domain/policy.test.ts](server/src/modules/run-dispatch/domain/policy.test.ts)
- [server/src/modules/run-dispatch/domain/policy.ts](server/src/modules/run-dispatch/domain/policy.ts)
- [server/src/modules/run-dispatch/domain/wake-context.test.ts](server/src/modules/run-dispatch/domain/wake-context.test.ts)
- [server/src/modules/run-dispatch/domain/wake-context.ts](server/src/modules/run-dispatch/domain/wake-context.ts)
- [server/src/modules/run-dispatch/index.ts](server/src/modules/run-dispatch/index.ts)
- [server/src/services/__tests__/run-failure-report-project-access.test.ts](server/src/services/__tests__/run-failure-report-project-access.test.ts)
- [server/src/services/authorization.ts](server/src/services/authorization.ts)
- [server/src/services/execution-recovery-attempt.test.ts](server/src/services/execution-recovery-attempt.test.ts)
- [server/src/services/execution-recovery-attempt.ts](server/src/services/execution-recovery-attempt.ts)
- [server/src/services/execution-recovery-resolution.ts](server/src/services/execution-recovery-resolution.ts)
- [server/src/services/execution-workspace-repositories.ts](server/src/services/execution-workspace-repositories.ts)
- [server/src/services/execution-workspace-source-roots.ts](server/src/services/execution-workspace-source-roots.ts)
- [server/src/services/heartbeat/__tests__/run-control-fixtures.ts](server/src/services/heartbeat/__tests__/run-control-fixtures.ts)
- [server/src/services/heartbeat/queue.test.ts](server/src/services/heartbeat/queue.test.ts)
- [server/src/services/heartbeat/queue.ts](server/src/services/heartbeat/queue.ts)
- [server/src/services/heartbeat/queued-run-dispatch-order.test.ts](server/src/services/heartbeat/queued-run-dispatch-order.test.ts)
- [server/src/services/heartbeat/queued-run-dispatch-order.ts](server/src/services/heartbeat/queued-run-dispatch-order.ts)
- [server/src/services/heartbeat/queued-run-line.test.ts](server/src/services/heartbeat/queued-run-line.test.ts)
- [server/src/services/heartbeat/queued-run-line.ts](server/src/services/heartbeat/queued-run-line.ts)
- [server/src/services/heartbeat/run-control-event-failure.test.ts](server/src/services/heartbeat/run-control-event-failure.test.ts)
- [server/src/services/heartbeat/run-control.test.ts](server/src/services/heartbeat/run-control.test.ts)
- [server/src/services/heartbeat/run-control.ts](server/src/services/heartbeat/run-control.ts)
- [server/src/services/low-trust-runtime-containment.ts](server/src/services/low-trust-runtime-containment.ts)
- [server/src/services/native-runtime/predecessor-retirement.ts](server/src/services/native-runtime/predecessor-retirement.ts)
- [server/src/services/native-runtime/refused-task-retry.live.test.ts](server/src/services/native-runtime/refused-task-retry.live.test.ts)
- [server/src/services/pre-dispatch-execution-evidence.ts](server/src/services/pre-dispatch-execution-evidence.ts)
- [server/src/services/pre-dispatch-execution-wait.ts](server/src/services/pre-dispatch-execution-wait.ts)
- [server/src/services/pre-dispatch-review-wait.ts](server/src/services/pre-dispatch-review-wait.ts)
- [server/src/services/recovery-continuation-pacing.ts](server/src/services/recovery-continuation-pacing.ts)
- [server/src/services/recovery-queue-admission.ts](server/src/services/recovery-queue-admission.ts)
- [server/src/services/recovery/legacy-workspace-rehome.ts](server/src/services/recovery/legacy-workspace-rehome.ts)
- [server/src/services/trust-preset-resolver.ts](server/src/services/trust-preset-resolver.ts)

</details>



## Purpose and Scope

This page details the control flow and decision logic that govern how a task (`issues`) in Paperclip acquires an owner, how that ownership translates into a queued execution run (`heartbeatRuns`), and how concurrency, ownership, and policy checks determine whether a run proceeds to execution or defers via execution gates. It covers the core interaction between the task assignment model, wakeup requests (`agentWakeupRequests`), and the pure policy functions [server/src/modules/run-dispatch/domain/policy.ts:1-78]() that validate whether a run may execute.

---

## Overview

Paperclip decouples durable task *ownership* from active *execution locks* and run concurrency. When an issue is assigned, an agent becomes the designated owner of the next action. To execute work, the heartbeat queue and dispatch system evaluate strict gating rules:

- **Ownership Gate:** Ensures the assigned agent (or authorized review participant) still holds rights to execute the task [server/src/modules/run-dispatch/domain/wake-context.ts:1-86]().
- **Status Gate:** Verifies the issue is not in a terminal state (`done`, `cancelled`) unless explicitly bypassed by specialized recovery or retry rules [server/src/modules/run-dispatch/adapters/postgres.ts:1-130]().
- **Policy & Budget Gate:** Checks for budget exhaustion, pause holds, or dependency blocks [server/src/services/authorization.ts:1-100](), [server/src/modules/run-dispatch/adapters/postgres.ts:1-130]().
- **Workspace Concurrency Gate:** Serializes or permits parallel execution based on project and repository workspace policies.

Sources:
- [server/src/modules/run-dispatch/domain/policy.ts:1-78]()
- [server/src/modules/run-dispatch/domain/wake-context.ts:1-86]()
- [server/src/modules/run-dispatch/adapters/postgres.ts:1-130]()

---

## Key Concepts

| Term | Code Symbol / Entity | Meaning |
|---|---|---|
| **Issue (Task)** | `issues` | The core business entity representing a unit of work. |
| **Assignee Agent ID** | `assigneeAgentId` | The agent currently designated as the owner of the issue. |
| **Execution Run** | `heartbeatRuns` | A discrete attempt to execute work for an issue, managed by `heartbeat` [server/src/services/heart

---

# Page: Scheduling, Routines, and Continuations

# Scheduling, Routines, and Continuations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api/issues.md](docs/api/issues.md)
- [docs/api/routines.md](docs/api/routines.md)
- [maps/agent-access-map/routines.md](maps/agent-access-map/routines.md)
- [maps/feature-map/routines.md](maps/feature-map/routines.md)
- [packages/db/src/schema/routines.ts](packages/db/src/schema/routines.ts)
- [packages/shared/src/types/execution-continuation.ts](packages/shared/src/types/execution-continuation.ts)
- [packages/shared/src/types/execution-projection.ts](packages/shared/src/types/execution-projection.ts)
- [packages/shared/src/types/routine.ts](packages/shared/src/types/routine.ts)
- [packages/shared/src/validators/routine.test.ts](packages/shared/src/validators/routine.test.ts)
- [packages/shared/src/validators/routine.ts](packages/shared/src/validators/routine.ts)
- [server/src/__tests__/heartbeat-comment-wake-batching.test.ts](server/src/__tests__/heartbeat-comment-wake-batching.test.ts)
- [server/src/__tests__/issue-queued-comments-routes.test.ts](server/src/__tests__/issue-queued-comments-routes.test.ts)
- [server/src/__tests__/routines-e2e.test.ts](server/src/__tests__/routines-e2e.test.ts)
- [server/src/__tests__/routines-routes.test.ts](server/src/__tests__/routines-routes.test.ts)
- [server/src/__tests__/routines-service.test.ts](server/src/__tests__/routines-service.test.ts)
- [server/src/__tests__/task-interruption-automatic-path.test.ts](server/src/__tests__/task-interruption-automatic-path.test.ts)
- [server/src/__tests__/task-interruption-query.test.ts](server/src/__tests__/task-interruption-query.test.ts)
- [server/src/modules/wake-queue/adapters/postgres.test.ts](server/src/modules/wake-queue/adapters/postgres.test.ts)
- [server/src/modules/wake-queue/adapters/postgres.ts](server/src/modules/wake-queue/adapters/postgres.ts)
- [server/src/modules/wake-queue/adapters/promoted-retry-scope.test.ts](server/src/modules/wake-queue/adapters/promoted-retry-scope.test.ts)
- [server/src/modules/wake-queue/application/ports.ts](server/src/modules/wake-queue/application/ports.ts)
- [server/src/modules/wake-queue/application/types.ts](server/src/modules/wake-queue/application/types.ts)
- [server/src/modules/wake-queue/application/use-cases.test.ts](server/src/modules/wake-queue/application/use-cases.test.ts)
- [server/src/modules/wake-queue/application/use-cases.ts](server/src/modules/wake-queue/application/use-cases.ts)
- [server/src/modules/wake-queue/domain/context.test.ts](server/src/modules/wake-queue/domain/context.test.ts)
- [server/src/modules/wake-queue/domain/context.ts](server/src/modules/wake-queue/domain/context.ts)
- [server/src/modules/wake-queue/domain/policy.test.ts](server/src/modules/wake-queue/domain/policy.test.ts)
- [server/src/modules/wake-queue/domain/policy.ts](server/src/modules/wake-queue/domain/policy.ts)
- [server/src/modules/wake-queue/index.ts](server/src/modules/wake-queue/index.ts)
- [server/src/routes/routines.ts](server/src/routes/routines.ts)
- [server/src/services/cancelled-native-startup.ts](server/src/services/cancelled-native-startup.ts)
- [server/src/services/execution-continuation-provenance.test.ts](server/src/services/execution-continuation-provenance.test.ts)
- [server/src/services/execution-continuation.test.ts](server/src/services/execution-continuation.test.ts)
- [server/src/services/execution-continuation.ts](server/src/services/execution-continuation.ts)
- [server/src/services/explicit-native-continuation.test.ts](server/src/services/explicit-native-continuation.test.ts)
- [server/src/services/explicit-native-continuation.ts](server/src/services/explicit-native-continuation.ts)
- [server/src/services/failed-preparation-settlement.ts](server/src/services/failed-preparation-settlement.ts)
- [server/src/services/fresh-continuation-move-forward-offer.test.ts](server/src/services/fresh-continuation-move-forward-offer.test.ts)
- [server/src/services/fresh-workspace-seed.ts](server/src/services/fresh-workspace-seed.ts)
- [server/src/services/issue-assignment-wakeup.ts](server/src/services/issue-assignment-wakeup.ts)
- [server/src/services/legacy-preparation-retry-hold.test.ts](server/src/services/legacy-preparation-retry-hold.test.ts)
- [server/src/services/native-local-process-stop.ts](server/src/services/native-local-process-stop.ts)
- [server/src/services/native-runtime/native-harness-filesystem-independence-continuation.integration.test.ts](server/src/services/native-runtime/native-harness-filesystem-independence-continuation.integration.test.ts)
- [server/src/services/quarantined-task-retry.test.ts](server/src/services/quarantined-task-retry.test.ts)
- [server/src/services/queued-interaction-response.ts](server/src/services/queued-interaction-response.ts)
- [server/src/services/recovery-run-ancestry.ts](server/src/services/recovery-run-ancestry.ts)
- [server/src/services/remote-workspace-recovery-attachments.ts](server/src/services/remote-workspace-recovery-attachments.ts)
- [server/src/services/remote-workspace-recovery-receipt-fallback.test.ts](server/src/services/remote-workspace-recovery-receipt-fallback.test.ts)
- [server/src/services/routines.ts](server/src/services/routines.ts)
- [server/src/services/task-interruption-presentation.test.ts](server/src/services/task-interruption-presentation.test.ts)
- [server/src/services/task-interruption-presentation.ts](server/src/services/task-interruption-presentation.ts)
- [server/src/services/task-retry-refusal.test.ts](server/src/services/task-retry-refusal.test.ts)
- [server/src/services/task-retry.test.ts](server/src/services/task-retry.test.ts)
- [server/src/services/task-retry.ts](server/src/services/task-retry.ts)
- [server/src/services/workspace-recovery-preparation-dispatch.test.ts](server/src/services/workspace-recovery-preparation-dispatch.test.ts)
- [server/src/services/workspace-recovery-preparation-gates.test.ts](server/src/services/workspace-recovery-preparation-gates.test.ts)
- [server/src/services/workspace-recovery-preparation-proof.test.ts](server/src/services/workspace-recovery-preparation-proof.test.ts)
- [server/src/services/workspace-recovery-preparation.test.ts](server/src/services/workspace-recovery-preparation.test.ts)
- [server/src/services/workspace-recovery-scheduled-preparation.test.ts](server/src/services/workspace-recovery-scheduled-preparation.test.ts)
- [ui/src/api/routines.ts](ui/src/api/routines.ts)
- [ui/src/components/ExecutionBlockerNotice.test.tsx](ui/src/components/ExecutionBlockerNotice.test.tsx)
- [ui/src/components/ExecutionBlockerNotice.tsx](ui/src/components/ExecutionBlockerNotice.tsx)
- [ui/src/components/IssueGroupHeader.tsx](ui/src/components/IssueGroupHeader.tsx)
- [ui/src/components/RoutineActivityRow.tsx](ui/src/components/RoutineActivityRow.tsx)
- [ui/src/components/RoutineList.tsx](ui/src/components/RoutineList.tsx)
- [ui/src/components/RoutineOverview.test.tsx](ui/src/components/RoutineOverview.test.tsx)
- [ui/src/components/RoutineOverview.tsx](ui/src/components/RoutineOverview.tsx)
- [ui/src/components/RoutineSaveBar.test.tsx](ui/src/components/RoutineSaveBar.test.tsx)
- [ui/src/components/RoutineSaveBar.tsx](ui/src/components/RoutineSaveBar.tsx)
- [ui/src/components/RoutineSubSidebar.test.tsx](ui/src/components/RoutineSubSidebar.test.tsx)
- [ui/src/components/RoutineSubSidebar.tsx](ui/src/components/RoutineSubSidebar.tsx)
- [ui/src/components/RoutineTriggerCard.tsx](ui/src/components/RoutineTriggerCard.tsx)
- [ui/src/components/ScheduleEditor.test.tsx](ui/src/components/ScheduleEditor.test.tsx)
- [ui/src/components/ScheduleEditor.tsx](ui/src/components/ScheduleEditor.tsx)
- [ui/src/components/routine-sections/context.tsx](ui/src/components/routine-sections/context.tsx)
- [ui/src/components/routine-sections/editable-sections.tsx](ui/src/components/routine-sections/editable-sections.tsx)
- [ui/src/components/routine-sections/operate-sections.tsx](ui/src/components/routine-sections/operate-sections.tsx)
- [ui/src/components/task-chat/TaskChatQueuedMessages.test.tsx](ui/src/components/task-chat/TaskChatQueuedMessages.test.tsx)
- [ui/src/components/task-chat/TaskChatQueuedMessages.tsx](ui/src/components/task-chat/TaskChatQueuedMessages.tsx)
- [ui/src/hooks/useTaskRetry.test.tsx](ui/src/hooks/useTaskRetry.test.tsx)
- [ui/src/hooks/useTaskRetry.ts](ui/src/hooks/useTaskRetry.ts)
- [ui/src/lib/cron-fires.test.ts](ui/src/lib/cron-fires.test.ts)
- [ui/src/lib/cron-fires.ts](ui/src/lib/cron-fires.ts)
- [ui/src/lib/routine-run-display.test.ts](ui/src/lib/routine-run-display.test.ts)
- [ui/src/lib/routine-run-display.ts](ui/src/lib/routine-run-display.ts)
- [ui/src/lib/workspace-routines.test.ts](ui/src/lib/workspace-routines.test.ts)
- [ui/src/lib/workspace-routines.ts](ui/src/lib/workspace-routines.ts)
- [ui/src/pages/RoutineDetail.tsx](ui/src/pages/RoutineDetail.tsx)
- [ui/src/pages/Routines.test.tsx](ui/src/pages/Routines.test.tsx)
- [ui/src/pages/Routines.tsx](ui/src/pages/Routines.tsx)

</details>



This page explains how Paperclip durably represents future work as **routines**, manages their **scheduling** and **wakeup triggers**, and survives restarts without duplicating execution by using **continuations**. It covers core concepts, data flows, server implementation details, and how scheduled work is safely enqueued and resumed.

---

## Overview

Paperclip uses **routines** to represent repeatable, scheduled, or triggered work items that agents must execute. These range from time-based schedules (cron-like) to event and webhook triggers. The system guarantees:
- **Durability:** Routines and their future runs are persisted in PostgreSQL tables.
- **Scheduling:** Triggers determine when routines become eligible for execution.
- **Enqueuing:** Eligible runs are enqueued via the wake queue adapter for agent execution.
- **Survivability:** Active runs and deferred work survive server restarts without loss or duplication.
- **Continuation Support:** Complex workflows use explicit continuation mechanisms to resume from the exact state after interruptions.

Sources:
- [server/src/services/routines.ts:1-177]()
- [server/src/modules/wake-queue/adapters/postgres.ts:1-122]()

---

## Fundamental Concepts

### Routines
- Represent repeatable or scheduled tasks assigned to agents, persisted in the `routines` table [server/src/services/routines.ts:34]().
- Each routine owns an assignee agent, priority, and concurrency/catch-up policies (`coalesce_if_active`, `always_enqueue`, `skip_if_active`) [ui/src/pages/Routines.tsx:74-80]().

### Routine Triggers
- Define activation conditions, stored in `routineTriggers` [server/src/services/routines.ts:35]().
- Triggers can be schedule-based (cron expressions with timezones) or event-based (webhooks).

### Heartbeat Runs and Wake Queue
- Executable units are tracked in `heartbeatRuns` [server/src/services/routines.ts:26]() with statuses such as `queued`, `running`, or `scheduled_retry`.
- The wake queue adapter [server/src/modules/wake-queue/adapters/postgres.ts:1-25]() handles atomic claiming and isolation of wakeup requests (`agentWakeupRequests`).

### Continuations and Retries
- Interrupted or failed runs can be continued using explicit native continuation logic (`admitExplicitNativeContinuation`) [server/src/services/explicit-native-continuation.ts]() and task retry intents (`requestTaskRetry`) [server/src/services/task-retry.ts:11]().
- Ensures operations resume from a known snapshot without redundant side effects.

Sources:
- [server/src/services/routines.ts:26-35]()
- [ui/src/pages/Routines.tsx:74-80]()
- [server/src/modules/wake-queue/adapters/postgres.ts:1-25]()
- [server/src/services/task-retry.ts:11]()

---

## Data Flow: From Routine Trigger to Execution Run

```mermaid
graph TD
  Trigger["RoutineTrigger (routine_triggers table)"] -->|evaluates cron/webhook| RoutineSvc["routineService (server/src/services/routines.ts)"]
  RoutineSvc -->|enforces concurrency policy| RunTable["heartbeat_runs table"]
  RunTable -->|registers wake request| WakeQueue["createPostgresWakeQueueAdapter (server/src/modules/wake-queue/adapters/postgres.ts)"]
  WakeQueue -->|notifies agent| AgentRunner["Agent Runtime Session"]
```
Sources:
- [server/src/services/routines.ts:1-177]()
- [server/src/modules/wake-queue/adapters/postgres.ts:1-122]()

---

## Key Server Implementations and Code Entities

### Routine Service
- Defined in `server/src/services/routines.ts`, `routineService` manages the full lifecycle of routines, revisions (`routineRevisions`), and routine runs (`routineRuns`). It validates cron schedules via `validateCron` and `parseCron` [server/src/services/routines.ts:78]().

### Wake Queue Adapter
- Implemented in `server/src/modules/wake-queue/adapters/postgres.ts`, the Postgres wake queue adapter manages deferred wakes, session continuity, and transitions for `agentWakeupRequests`.

### Explicit Continuations and Task Retries
- `admitExplicitNativeContinuation` in `server/src/services/explicit-native-continuation.ts` validates whether a failed or interrupted native run can safely continue using retained snapshots and receipts.
- `requestTaskRetry` in `server/src/services/task-retry.ts` governs authorized retries for failed tasks and handles intention validation (`TaskRetryIntent`) [server/src/services/task-retry.ts:56-64]().

Sources:
- [server/src/services/routines.ts:70-80]()
- [server/src/modules/wake-queue/adapters/postgres.ts:1-100]()
- [server/src/services/explicit-native-continuation.ts:1-43]()
- [server/src/services/task-retry.ts:33-64]()

---

## Bridging Natural Language to Code Entities

### Diagram: Routine Scheduling and Execution Flow
```mermaid
graph LR
  User["User / Webhook"] -->|POST /api/routines| RoutineRoutes["routineRoutes (server/src/routes/routines.ts)"]
  RoutineRoutes -->|calls| RoutineService["routineService (server/src/services/routines.ts)"]
  RoutineService -->|inserts| RoutineTable["routines table"]
  RoutineService -->|schedules| RunTable["heartbeat_runs table"]
  RunTable -->|enqueues wake| WakeAdapter["createPostgresWakeQueueAdapter (server/src/modules/wake-queue/adapters/postgres.ts)"]
  WakeAdapter -->|triggers| AgentExec["Agent Runtime Execution"]
```
Sources:
- [server/src/services/routines.ts:1-177]()
- [server/src/modules/wake-queue/adapters/postgres.ts:1-50]()

### Diagram: Continuation and Retry Admission Flow
```mermaid
graph LR
  FailedRun["Failed Heartbeat Run (heartbeat_runs)"] -->|requests retry| TaskRetry["requestTaskRetry() (server/src/services/task-retry.ts)"]
  TaskRetry -->|generates intent| WakeReq["agentWakeupRequests table"]
  WakeReq -->|admitted by| Continuation["admitExplicitNativeContinuation() (server/src/services/explicit-native-continuation.ts)"]
  Continuation -->|resumes execution| SuccessorRun["Successor heartbeat_runs row"]
```
Sources:
- [server/src/services/explicit-native-continuation.ts:1-45]()
- [server/src/services/task-retry.ts:1-35]()

---

## Where to Change It Map

| Responsibility | Source File / Module | Key Functions / Classes | Regression Tests |
| :--- | :--- | :--- | :--- |
| **Routine Lifecycle & Triggers** | `server/src/services/routines.ts` | `routineService`, `validateCron`, `finalizeRoutineRun` | `server/src/__tests__/routines-service.test.ts` |
| **Wake Queue & Deferred Wakes** | `server/src/modules/wake-queue/adapters/postgres.ts` | `createPostgresWakeQueueAdapter`, `toRunSnapshot` | `server/src/modules/wake-queue/adapters/postgres.test.ts` |
| **Explicit Continuations** | `server/src/services/explicit-native-continuation.ts` | `admitExplicitNativeContinuation` | `server/src/services/explicit-native-continuation.test.ts` |
| **Task Retry & Intent Validation** | `server/src/services/task-retry.ts` | `requestTaskRetry`, `readTaskRetryIntent` | `server/src/services/task-retry.test.ts` |
| **Routine UI & Schedule Editor** | `ui/src/pages/Routines.tsx`, `ui/src/pages/RoutineDetail.tsx` | `RoutineDetail`, `buildRoutineGroups` | `ui/src/pages/Routines.test.tsx` |

Sources:
- [server/src/services/routines.ts:1-177]()
- [server/src/modules/wake-queue/adapters/postgres.ts:1-122]()
- [server/src/services/explicit-native-continuation.ts:1-45]()
- [server/src/services/task-retry.ts:1-79]()
- [ui/src/pages/Routines.tsx:1-100]()

---

# Page: Completion, Review, and Human Decisions

# Completion, Review, and Human Decisions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/AGENT-ARTIFACTS.md](doc/AGENT-ARTIFACTS.md)
- [doc/architecture/native-status-arbitration.md](doc/architecture/native-status-arbitration.md)
- [doc/plans/2026-10-02-stock-harness-paperclip-checklist.md](doc/plans/2026-10-02-stock-harness-paperclip-checklist.md)
- [doc/plans/2026-10-06-native-delegation-handoff.md](doc/plans/2026-10-06-native-delegation-handoff.md)
- [packages/shared/src/types/heartbeat.ts](packages/shared/src/types/heartbeat.ts)
- [server/src/__tests__/issue-execution-policy-persistence.test.ts](server/src/__tests__/issue-execution-policy-persistence.test.ts)
- [server/src/__tests__/issue-execution-policy-routes.test.ts](server/src/__tests__/issue-execution-policy-routes.test.ts)
- [server/src/__tests__/issue-execution-policy.test.ts](server/src/__tests__/issue-execution-policy.test.ts)
- [server/src/__tests__/issue-thread-interaction-routes.test.ts](server/src/__tests__/issue-thread-interaction-routes.test.ts)
- [server/src/__tests__/issue-thread-interactions-service.test.ts](server/src/__tests__/issue-thread-interactions-service.test.ts)
- [server/src/__tests__/native-child-task-read-routes.test.ts](server/src/__tests__/native-child-task-read-routes.test.ts)
- [server/src/__tests__/native-finalization-retry-budget.test.ts](server/src/__tests__/native-finalization-retry-budget.test.ts)
- [server/src/services/issue-execution-policy.ts](server/src/services/issue-execution-policy.ts)
- [server/src/services/issue-thread-interactions.ts](server/src/services/issue-thread-interactions.ts)
- [server/src/services/native-runtime/chat-attachment-read.test.ts](server/src/services/native-runtime/chat-attachment-read.test.ts)
- [server/src/services/native-runtime/chat-attachment-read.ts](server/src/services/native-runtime/chat-attachment-read.ts)
- [server/src/services/native-runtime/native-child-completion-delivery.ts](server/src/services/native-runtime/native-child-completion-delivery.ts)
- [server/src/services/native-runtime/native-completion-feedback.test.ts](server/src/services/native-runtime/native-completion-feedback.test.ts)
- [server/src/services/native-runtime/native-completion-feedback.ts](server/src/services/native-runtime/native-completion-feedback.ts)
- [server/src/services/native-runtime/native-deliverable-feedback.test.ts](server/src/services/native-runtime/native-deliverable-feedback.test.ts)
- [server/src/services/native-runtime/native-deliverable-feedback.ts](server/src/services/native-runtime/native-deliverable-feedback.ts)
- [server/src/services/native-runtime/native-execution-policy-review-stage-race.test.ts](server/src/services/native-runtime/native-execution-policy-review-stage-race.test.ts)
- [server/src/services/native-runtime/native-execution-policy-review-stage.test.ts](server/src/services/native-runtime/native-execution-policy-review-stage.test.ts)
- [server/src/services/native-runtime/native-run-finalizer-telemetry.test.ts](server/src/services/native-runtime/native-run-finalizer-telemetry.test.ts)
- [server/src/services/native-runtime/native-run-finalizer.ts](server/src/services/native-runtime/native-run-finalizer.ts)
- [server/src/services/native-runtime/native-runner-file-handoff.test.ts](server/src/services/native-runtime/native-runner-file-handoff.test.ts)
- [server/src/services/native-runtime/native-runner-file-handoff.ts](server/src/services/native-runtime/native-runner-file-handoff.ts)
- [server/src/services/native-runtime/native-ssh-command-runner.test.ts](server/src/services/native-runtime/native-ssh-command-runner.test.ts)
- [server/src/services/native-runtime/native-stale-owner-completion.test.ts](server/src/services/native-runtime/native-stale-owner-completion.test.ts)
- [server/src/services/native-runtime/native-status-reassessment.ts](server/src/services/native-runtime/native-status-reassessment.ts)
- [server/src/services/native-runtime/remote-attachment-staging.test.ts](server/src/services/native-runtime/remote-attachment-staging.test.ts)
- [server/src/services/native-runtime/remote-attachment-staging.ts](server/src/services/native-runtime/remote-attachment-staging.ts)
- [server/src/services/native-runtime/status-arbiter.test.ts](server/src/services/native-runtime/status-arbiter.test.ts)
- [server/src/services/native-runtime/status-arbiter.ts](server/src/services/native-runtime/status-arbiter.ts)
- [server/src/services/native-runtime/status-decision-committer.ts](server/src/services/native-runtime/status-decision-committer.ts)
- [tests/e2e/plan-task-fixture.spec.ts](tests/e2e/plan-task-fixture.spec.ts)
- [tests/runner-e2e/plan-task-ui.ts](tests/runner-e2e/plan-task-ui.ts)
- [ui/src/components/ApprovalCard.tsx](ui/src/components/ApprovalCard.tsx)
- [ui/src/components/ApprovalPayload.test.tsx](ui/src/components/ApprovalPayload.test.tsx)
- [ui/src/components/ApprovalPayload.tsx](ui/src/components/ApprovalPayload.tsx)
- [ui/src/components/AttentionInteractionResolver.test.tsx](ui/src/components/AttentionInteractionResolver.test.tsx)
- [ui/src/components/AttentionInteractionResolver.tsx](ui/src/components/AttentionInteractionResolver.tsx)
- [ui/src/components/CompanySwitcher.tsx](ui/src/components/CompanySwitcher.tsx)
- [ui/src/components/ExecutionParticipantPicker.test.tsx](ui/src/components/ExecutionParticipantPicker.test.tsx)
- [ui/src/components/ExecutionParticipantPicker.tsx](ui/src/components/ExecutionParticipantPicker.tsx)
- [ui/src/components/InteractionPreparationNotice.tsx](ui/src/components/InteractionPreparationNotice.tsx)
- [ui/src/components/IssueThreadInteractionCard.test.tsx](ui/src/components/IssueThreadInteractionCard.test.tsx)
- [ui/src/components/IssueThreadInteractionCard.tsx](ui/src/components/IssueThreadInteractionCard.tsx)
- [ui/src/components/ToolActionAuditHashCopy.test.tsx](ui/src/components/ToolActionAuditHashCopy.test.tsx)
- [ui/src/components/ToolActionAuditHashCopy.tsx](ui/src/components/ToolActionAuditHashCopy.tsx)
- [ui/src/components/task-chat/TaskChatCompactInteractionCard.tsx](ui/src/components/task-chat/TaskChatCompactInteractionCard.tsx)
- [ui/src/components/task-chat/TaskChatInteractionCard.test.tsx](ui/src/components/task-chat/TaskChatInteractionCard.test.tsx)
- [ui/src/fixtures/issueThreadInteractionFixtures.ts](ui/src/fixtures/issueThreadInteractionFixtures.ts)
- [ui/src/hooks/useExecutionPolicy.test.tsx](ui/src/hooks/useExecutionPolicy.test.tsx)
- [ui/src/hooks/useExecutionPolicy.ts](ui/src/hooks/useExecutionPolicy.ts)
- [ui/src/lib/issue-execution-policy.test.ts](ui/src/lib/issue-execution-policy.test.ts)
- [ui/src/lib/issue-execution-policy.ts](ui/src/lib/issue-execution-policy.ts)
- [ui/src/lib/issue-thread-interactions.test.ts](ui/src/lib/issue-thread-interactions.test.ts)
- [ui/src/lib/issue-thread-interactions.ts](ui/src/lib/issue-thread-interactions.ts)
- [ui/src/pages/ApprovalDetail.tsx](ui/src/pages/ApprovalDetail.tsx)
- [ui/src/pages/Approvals.tsx](ui/src/pages/Approvals.tsx)
- [ui/src/pages/Org.tsx](ui/src/pages/Org.tsx)

</details>



This page explains the architectural and implementation distinctions between various decisional states and actions surrounding task completion, review participation, approvals, and user interactions within the Paperclip system. We detail why execution results, task status changes, review participation, approvals, and user interactions, while often related in workflow, represent separate responsibilities and decisions managed by distinct components and persisted states. Understanding these distinctions is crucial for contributors modifying task lifecycles, authorization flows, or UX interactions around task resolution.

---

## Purpose and Scope

Paperclip’s control plane orchestrates complex workflows where a task's completion involves multiple layered decisions:

- Continuous *execution results* from automated or agent-driven runs.
- Explicit *task status* transitions reflecting business workflow state.
- Active *review participation*, that is, who reviews and when.
- Formal *approvals* that govern governance and compliance.
- *User interactions* such as comments, confirmations, or responses that convey situational context and coordinate participants.

This page explains why these are distinct types of decisions, the key code entities managing each responsibility, and the flow between them.

Sources: [server/src/services/native-runtime/native-run-finalizer.ts:1-116](), [server/src/services/issue-execution-policy.ts:1-63]()

---

## Distinguishing Execution Results, Task Status, Review, Approvals, and User Interactions

### 1. Execution Results

**What:** Raw results and outcomes from an agent's or system's execution run (`heartbeatRuns` table records).

**Role:** Execution results indicate if automation succeeded or failed but do **not** directly change the task's business status or control review/approval flows.

- Execution runs produce artifact outputs, telemetry, and metadata stored in `heartbeat_runs` [server/src/services/native-runtime/native-run-finalizer.ts:46-61]().
- Individual runs have lifecycle phases managed via finalizers and run projections [server/src/services/native-runtime/native-run-finalizer.ts:8-10]().
- Execution completions trigger evaluation steps in the status arbiter to determine if a task should progress.

*Key code*:
- `heartbeatRuns` and `nativeRunFinalizations` tables [server/src/services/native-runtime/native-run-finalizer.ts:46-61]()
- Finalization logic in `server/src/services/native-runtime/native-run-finalizer.ts` and `server/src/services/native-runtime/status-decision-committer.ts`.
Sources: [server/src/services/native-runtime/native-run-finalizer.ts:46-61](), [server/src/services/native-runtime/status-decision-committer.ts:35-51

---

# Page: Cancellation and Recovery

# Cancellation and Recovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/experimental/issue-worktree-support.md](doc/experimental/issue-worktree-support.md)
- [doc/plans/2026-11-09-explicit-native-lease-claim-tokens.md](doc/plans/2026-11-09-explicit-native-lease-claim-tokens.md)
- [doc/task-recovery.md](doc/task-recovery.md)
- [maps/agent-access-map/recovery.md](maps/agent-access-map/recovery.md)
- [maps/feature-map/recovery.md](maps/feature-map/recovery.md)
- [server/src/__tests__/heartbeat-native-orphan-sweep-lease-race.test.ts](server/src/__tests__/heartbeat-native-orphan-sweep-lease-race.test.ts)
- [server/src/__tests__/heartbeat-native-restart-suspension.test.ts](server/src/__tests__/heartbeat-native-restart-suspension.test.ts)
- [server/src/__tests__/heartbeat-remote-workspace-busy.test.ts](server/src/__tests__/heartbeat-remote-workspace-busy.test.ts)
- [server/src/__tests__/heartbeat-run-lease-release-terminalization.test.ts](server/src/__tests__/heartbeat-run-lease-release-terminalization.test.ts)
- [server/src/__tests__/heartbeat-workspace-busy.test.ts](server/src/__tests__/heartbeat-workspace-busy.test.ts)
- [server/src/__tests__/issue-recovery-actions.test.ts](server/src/__tests__/issue-recovery-actions.test.ts)
- [server/src/__tests__/live-recovery-work.test.ts](server/src/__tests__/live-recovery-work.test.ts)
- [server/src/__tests__/native-recovery-dispatch-lease-reacquire.test.ts](server/src/__tests__/native-recovery-dispatch-lease-reacquire.test.ts)
- [server/src/modules/run-dispatch/adapters/workspace-busy-wait.ts](server/src/modules/run-dispatch/adapters/workspace-busy-wait.ts)
- [server/src/services/__tests__/workspace-recovery-fixture.ts](server/src/services/__tests__/workspace-recovery-fixture.ts)
- [server/src/services/acknowledged-native-stop.test.ts](server/src/services/acknowledged-native-stop.test.ts)
- [server/src/services/acknowledged-native-stop.ts](server/src/services/acknowledged-native-stop.ts)
- [server/src/services/chat-channels/failed-run-retry.ts](server/src/services/chat-channels/failed-run-retry.ts)
- [server/src/services/environment-lease-handoff.ts](server/src/services/environment-lease-handoff.ts)
- [server/src/services/heartbeat/recovery.test.ts](server/src/services/heartbeat/recovery.test.ts)
- [server/src/services/heartbeat/recovery.ts](server/src/services/heartbeat/recovery.ts)
- [server/src/services/issue-recovery-actions.ts](server/src/services/issue-recovery-actions.ts)
- [server/src/services/legacy-shutdown-workspace-settlement.ts](server/src/services/legacy-shutdown-workspace-settlement.ts)
- [server/src/services/native-runtime/native-bootstrap-proof.test.ts](server/src/services/native-runtime/native-bootstrap-proof.test.ts)
- [server/src/services/native-runtime/native-bootstrap-proof.ts](server/src/services/native-runtime/native-bootstrap-proof.ts)
- [server/src/services/native-runtime/native-cancelled-workspace-preservation.test.ts](server/src/services/native-runtime/native-cancelled-workspace-preservation.test.ts)
- [server/src/services/native-runtime/native-execution-lease-batch.test.ts](server/src/services/native-runtime/native-execution-lease-batch.test.ts)
- [server/src/services/native-runtime/native-execution-lease-reacquire.test.ts](server/src/services/native-runtime/native-execution-lease-reacquire.test.ts)
- [server/src/services/native-runtime/native-execution-lease.test.ts](server/src/services/native-runtime/native-execution-lease.test.ts)
- [server/src/services/native-runtime/native-execution-lease.ts](server/src/services/native-runtime/native-execution-lease.ts)
- [server/src/services/native-runtime/native-failed-workspace-recovery.test.ts](server/src/services/native-runtime/native-failed-workspace-recovery.test.ts)
- [server/src/services/native-runtime/native-failed-workspace-recovery.ts](server/src/services/native-runtime/native-failed-workspace-recovery.ts)
- [server/src/services/native-runtime/native-failure-redaction.test.ts](server/src/services/native-runtime/native-failure-redaction.test.ts)
- [server/src/services/native-runtime/native-failure-redaction.ts](server/src/services/native-runtime/native-failure-redaction.ts)
- [server/src/services/native-runtime/native-startup-retry.integration.test.ts](server/src/services/native-runtime/native-startup-retry.integration.test.ts)
- [server/src/services/native-runtime/retained-provider-cache.ts](server/src/services/native-runtime/retained-provider-cache.ts)
- [server/src/services/recovery/successful-run-handoff.test.ts](server/src/services/recovery/successful-run-handoff.test.ts)
- [server/src/services/recovery/successful-run-handoff.ts](server/src/services/recovery/successful-run-handoff.ts)
- [server/src/services/remote-workspace-writer-hold.ts](server/src/services/remote-workspace-writer-hold.ts)
- [server/src/services/system-recovery-state.test.ts](server/src/services/system-recovery-state.test.ts)
- [server/src/services/system-recovery-state.ts](server/src/services/system-recovery-state.ts)
- [server/src/services/system-recovery.ts](server/src/services/system-recovery.ts)
- [server/src/services/workspace-recovery-capture-policy.test.ts](server/src/services/workspace-recovery-capture-policy.test.ts)
- [server/src/services/workspace-recovery-capture-policy.ts](server/src/services/workspace-recovery-capture-policy.ts)
- [server/src/services/workspace-recovery-disk-full.test.ts](server/src/services/workspace-recovery-disk-full.test.ts)
- [server/src/services/workspace-recovery-fallback-discovery.ts](server/src/services/workspace-recovery-fallback-discovery.ts)
- [server/src/services/workspace-recovery-fallback.test.ts](server/src/services/workspace-recovery-fallback.test.ts)
- [server/src/services/workspace-recovery-fallback.ts](server/src/services/workspace-recovery-fallback.ts)
- [server/src/services/workspace-recovery-retry-copyback.test.ts](server/src/services/workspace-recovery-retry-copyback.test.ts)
- [server/src/services/workspace-recovery-source.ts](server/src/services/workspace-recovery-source.ts)
- [server/src/services/workspace-recovery-stop-proof.test.ts](server/src/services/workspace-recovery-stop-proof.test.ts)
- [server/src/services/workspace-recovery-stop-proof.ts](server/src/services/workspace-recovery-stop-proof.ts)
- [server/src/services/workspace-recovery-warm-handoff.test.ts](server/src/services/workspace-recovery-warm-handoff.test.ts)
- [server/src/services/workspace-recovery-work.ts](server/src/services/workspace-recovery-work.ts)
- [server/src/services/workspace-recovery.ts](server/src/services/workspace-recovery.ts)

</details>



## Purpose and Scope

Cancellation and recovery keep execution state, task ownership, and the next permitted action consistent when a run is stopped, crashes, or encounters an infrastructure failure. This page focuses on the server control plane: how stop evidence, database locks, execution leases, and workspace recovery constrain follow-up work, and how `createHeartbeatRecovery` [server/src/services/heartbeat/recovery.ts:12-17]() and associated recovery services coordinate restarts, retries, and escalations. It does not treat a terminal run status, a retry acknowledgement, or a provider's claim as independent proof that execution stopped or that a task is complete. [doc/task-recovery.md:3-6]()[maps/feature-map/recovery.md:7-10]()

Sources: `server/src/services/heartbeat/recovery.ts`, `doc/task-recovery.md`, `maps/feature-map/recovery.md`

## Problem and Mental Model

A task's assignee answers who owns the work; a run describes an execution attempt. Stopping a run therefore does not inherently change the assignee, make the task complete, or authorize another execution. Recovery has to establish whether the old execution has actually stopped, preserve current ownership while that is uncertain, and choose a safe next action without duplicating dispatches or losing uncommitted workspace files. [doc/task-recovery.md:10-17]()[maps/feature-map/recovery.md:7-11]()

The implementation separates these concerns across `server/src/services/heartbeat/recovery.ts` [server/src/services/heartbeat/recovery.ts:1-128](), execution lease acquisition modules [server/src/services/native-runtime/native-execution-lease.ts:14-40](), workspace recovery services [server/src/services/workspace-recovery.ts:31-44](), and issue recovery actions [server/src/services/issue-recovery-actions.ts:44-44](). A core invariant of the control plane is that **uncertainty about the old executor is a reason to hold or investigate, not proof that a replacement executor may safely start.** [doc/task-recovery.md:17-25]()

Sources: `server/src/services/heartbeat/recovery.ts`, `server/src/services/native-runtime/native-execution-lease.ts`, `server/src/services/workspace-recovery.ts`, `doc/task-recovery.md`

## Representative Flow: Stop, Reconcile, Then Continue or Escalate

The diagram below bridges natural language space to code entity space, illustrating how heartbeat recovery coordinates stop proofs, lease reacquisition, workspace preservation, and retry scheduling across the server control plane.

**Diagram: Cancellation and recovery control path**

```mermaid
flowchart LR
  Runtime["Agent or provider execution"]
  Stop["cancelHeartbeatNativeRun"]
  Recovery["createHeartbeatRecovery"]
  Lease["lockNativeExecutionLeaseForReacquire"]
  Workspace["preserveNativeFailedWorkspace"]
  Action["issueRecoveryActionService"]

  Runtime -->|"stop request or interruption"| Stop
  Stop -->|"heartbeat tick invokes"| Recovery
  Recovery -->|"checks lease validity"| Lease
  Lease -->|"if lease lapsed or clean"| Workspace
  Workspace -->|"saves work and sets recovery action"| Action
```

Sources: `server/src/services/heartbeat/recovery.ts`, `server/src/services/native-runtime/native-execution-lease.ts`, `server/src/services/workspace-recovery.ts`

## Cancellation, Stop Evidence, and Leases

Stop requests and cancellation signals are distinct from confirmed execution termination. The heartbeat recovery process inspects run liveness, process group status, and runner checkpoints (`listExpiredNativeRunnerAuthorities`) [server/src/services/heartbeat/recovery.ts:30-30]() before settling orphaned or interrupted runs. 

For native runtime executions, execution leases govern whether a controller process maintains authority over a run. As defined in `lockNativeExecutionLeaseForReacquire`, takeover of an execution lease is explicit rather than inferred purely from wall-clock expiry, because host sleep or clock jumps can cause `lease_expires_at` to lapse while processes are still healthy [server/src/services/native-runtime/native-execution-lease.ts:14-40]().

Sources: `server/src/services/heartbeat/recovery.ts`, `server/src/services/native-runtime/native-execution-lease.ts`

## Ownership Preservation, Fencing, and Restarts

Paperclip enforces single-assignee ownership. When a run fails or is cancelled, the system verifies whether local or remote workspace resources remain bound. 

When a task is retried (`requestTaskRetry`), the system inspects whether the task's local workspace (such as a git worktree or isolated directory) is safe to reuse [doc/task-recovery.md:19-23]():
- **Directory Reuse:** If the prior executor is fully stopped, its leases are released, and no running workspace operation or restart orphan holds the directory, the retry continues directly in that same directory with a fresh session [doc/task-recovery.md:19-29]().
- **Fresh Isolated Attempt:** Otherwise, the retry continues in a fresh isolated workspace seeded from committed files, preserving the prior directory unmodified and attaching a `priorWorkspace` recovery hint [doc/task-recovery.md:31-37]().

Sources: `doc/task-recovery.md`, `server/src/services/workspace-recovery.ts`

## Workspace Recovery and Failed Work Preservation

When native workspace synchronizations or remote workspace exports fail (e.g. `native_workspace_sync_out_unrecoverable` or disk full conditions like `ENOSPC`), the workspace recovery service (`server/src/services/workspace-recovery.ts`) and native failed workspace recovery (`server/src/services/native-runtime/native-failed-workspace-recovery.ts`) capture failure states and set up structured repair paths [server/src/services/workspace-recovery.ts:31-48]()[server/src/services/native-runtime/native-failed-workspace-recovery.ts:81-90]().

Retained-file recovery ensures that uncommitted or generated work products are not silently discarded when infrastructure errors occur.

**Diagram: Workspace recovery and failed work flow**

```mermaid
flowchart TD
  Fail["Native workspace sync or sandbox failure"]
  Classify["classifyNativeWorkspaceFailure"]
  Preserve["preserveNativeFailedWorkspace"]
  Action["Create workspace recovery action"]
  Retry["requestTaskRetry with workspace strategy"]

  Fail -->|"triggers check"| Classify
  Classify -->|"identifies failure type"| Preserve
  Preserve -->|"pins observed workspace & holds files"| Action
  Action -->|"operator inspects or triggers"| Retry
```

Sources: `server/src/services/workspace-recovery.ts`, `server/src/services/native-runtime/native-failed-workspace-recovery.ts`, `doc/task-recovery.md`

## Recovery Decisions, Retry Actions, and Durable Work

Recovery records durable decisions via `issueRecoveryActionService` [server/src/services/issue-recovery-actions.ts:44-44]() and `systemRecovery` services [server/src/services/system-recovery.ts:31-31](). When a run terminates without providing an explicit task disposition (such as `successful_run_missing_issue_disposition`), successful run handoff validators check whether downstream workflows, routine executions, or manual review steps own the next action [server/src/services/recovery/successful-run-handoff.ts:38-43]()[server/src/services/recovery/successful-run-handoff.ts:135-148]().

Sources: `server/src/services/recovery/service.ts`, `server/src/services/recovery/successful-run-handoff.ts`, `server/src/services/issue-recovery-actions.ts`

## Where to Change It

| Responsibility | Starting point | Relevant test or contract |
|---|---|---|
| Heartbeat recovery orchestration | `server/src/services/heartbeat/recovery.ts` [server/src/services/heartbeat/recovery.ts:1-128]() | `server/src/services/heartbeat/recovery.test.ts` [server/src/services/heartbeat/recovery.test.ts:1-100]() |
| Native execution lease reacquisition | `server/src/services/native-runtime/native-execution-lease.ts` [server/src/services/native-runtime/native-execution-lease.ts:14-40]() | `server/src/services/native-runtime/native-execution-lease-reacquire.test.ts` |
| Workspace recovery and sync failures | `server/src/services/workspace-recovery.ts` [server/src/services/workspace-recovery.ts:31-44]() | `server/src/services/workspace-recovery-disk-full.test.ts` [server/src/services/workspace-recovery-disk-full.test.ts:1-49]() |
| Native failed workspace preservation | `server/src/services/native-runtime/native-failed-workspace-recovery.ts` [server/src/services/native-runtime/native-failed-workspace-recovery.ts:81-90]() | `server/src/services/native-runtime/native-failed-workspace-recovery.test.ts` |
| Issue recovery actions and retry intent | `server/src/services/issue-recovery-actions.ts` [server/src/services/issue-recovery-actions.ts:44-44]() | `server/src/__tests__/issue-recovery-actions.test.ts` [server/src/__tests__/issue-recovery-actions.test.ts:92-165]() |

Sources: `server/src/services/heartbeat/recovery.ts`, `server/src/services/native-runtime/native-execution-lease.ts`, `server/src/services/workspace-recovery.ts`, `server/src/services/native-runtime/native-failed-workspace-recovery.ts`, `server/src/services/issue-recovery-actions.ts`

## Practical Investigation Steps

1. **Inspect Durable Run and Task State:** Query `heartbeat_runs` and `issue_recovery_actions` to verify the recorded cause, error code, attempt count, and lease expiration time. [server/src/services/heartbeat/recovery.ts:80-88]()
2. **Examine Execution Lease Status:** Check whether a native execution lease lapsed due to wall-clock skew or whether another process successfully acquired ownership via `lockNativeExecutionLeaseForReacquire`. [server/src/services/native-runtime/native-execution-lease.ts:102-119]()
3. **Verify Workspace Preservation:** Review workspace operations and finalization records (`native_run_finalizations`) to determine if uncommitted work was successfully preserved or if a workspace export failure requires operator intervention. [server/src/services/workspace-recovery.ts:64-70]()
4. **Check Retry and Continuation Constraints:** Confirm that retry requests respect idempotency keys and do not duplicate dispatches for running or un-settled generations. [doc/task-recovery.md:9-17]()

Sources: `server/src/services/heartbeat/recovery.ts`, `server/src/services/native-runtime/native-execution-lease.ts`, `server/src/services/workspace-recovery.ts`, `doc/task-recovery.md`

## Summary

Cancellation and recovery are rigorous control-plane mechanisms designed to guarantee safety across server restarts, network partitions, and process crashes. By enforcing explicit lease reacquisition, single-assignee ownership invariants, and durable workspace preservation, Paperclip ensures that interrupted work is neither silently lost nor blindly replayed. [server/src/services/heartbeat/recovery.ts:1-128]()[server/src/services/native-runtime/native-execution-lease.ts:14-40]()[doc/task-recovery.md:1-15]()

Sources: `server/src/services/heartbeat/recovery.ts`, `server/src/services/native-runtime/native-execution-lease.ts`, `doc/task-recovery.md`

---

# Page: Run Agents

# Run Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/src/adapters/registry.ts](cli/src/adapters/registry.ts)
- [doc/plans/2026-10-09-task-workspaces.md](doc/plans/2026-10-09-task-workspaces.md)
- [docs/deploy/secrets.md](docs/deploy/secrets.md)
- [packages/adapter-utils/src/index.ts](packages/adapter-utils/src/index.ts)
- [packages/adapter-utils/src/types.ts](packages/adapter-utils/src/types.ts)
- [packages/adapter-utils/src/workspace-seed-cache.test.ts](packages/adapter-utils/src/workspace-seed-cache.test.ts)
- [packages/adapter-utils/src/workspace-seed-cache.ts](packages/adapter-utils/src/workspace-seed-cache.ts)
- [packages/adapter-utils/src/workspace-seed-reuse.test.ts](packages/adapter-utils/src/workspace-seed-reuse.test.ts)
- [packages/adapters/claude-local/src/server/index.ts](packages/adapters/claude-local/src/server/index.ts)
- [packages/adapters/claude-local/src/server/parse.test.ts](packages/adapters/claude-local/src/server/parse.test.ts)
- [packages/adapters/claude-local/src/server/parse.ts](packages/adapters/claude-local/src/server/parse.ts)
- [packages/adapters/codex-local/src/server/index.ts](packages/adapters/codex-local/src/server/index.ts)
- [server/src/__tests__/adapter-registry.test.ts](server/src/__tests__/adapter-registry.test.ts)
- [server/src/__tests__/adapter-routes.test.ts](server/src/__tests__/adapter-routes.test.ts)
- [server/src/__tests__/heartbeat-execution-configuration.test.ts](server/src/__tests__/heartbeat-execution-configuration.test.ts)
- [server/src/__tests__/heartbeat-project-repositories.test.ts](server/src/__tests__/heartbeat-project-repositories.test.ts)
- [server/src/__tests__/native-workspace-sync-history.test.ts](server/src/__tests__/native-workspace-sync-history.test.ts)
- [server/src/__tests__/native-workspace-sync.test.ts](server/src/__tests__/native-workspace-sync.test.ts)
- [server/src/__tests__/run-output-secret-env-redaction.test.ts](server/src/__tests__/run-output-secret-env-redaction.test.ts)
- [server/src/__tests__/run-trust-preset.test.ts](server/src/__tests__/run-trust-preset.test.ts)
- [server/src/adapters/index.ts](server/src/adapters/index.ts)
- [server/src/adapters/registry.ts](server/src/adapters/registry.ts)
- [server/src/adapters/types.ts](server/src/adapters/types.ts)
- [server/src/routes/adapters.ts](server/src/routes/adapters.ts)
- [server/src/services/agent-identity-redaction.test.ts](server/src/services/agent-identity-redaction.test.ts)
- [server/src/services/agent-identity-redaction.ts](server/src/services/agent-identity-redaction.ts)
- [server/src/services/execution-preparation-timing.test.ts](server/src/services/execution-preparation-timing.test.ts)
- [server/src/services/execution-preparation-timing.ts](server/src/services/execution-preparation-timing.ts)
- [server/src/services/heartbeat/execution-configuration.ts](server/src/services/heartbeat/execution-configuration.ts)
- [server/src/services/heartbeat/run-output.test.ts](server/src/services/heartbeat/run-output.test.ts)
- [server/src/services/heartbeat/run-output.ts](server/src/services/heartbeat/run-output.ts)
- [server/src/services/heartbeat/runtime-execution.test.ts](server/src/services/heartbeat/runtime-execution.test.ts)
- [server/src/services/heartbeat/runtime-execution.ts](server/src/services/heartbeat/runtime-execution.ts)
- [server/src/services/heartbeat/runtime-selection.test.ts](server/src/services/heartbeat/runtime-selection.test.ts)
- [server/src/services/heartbeat/runtime-selection.ts](server/src/services/heartbeat/runtime-selection.ts)
- [server/src/services/native-runtime/native-workspace-sync.ts](server/src/services/native-runtime/native-workspace-sync.ts)
- [server/src/services/run-secret-redaction.ts](server/src/services/run-secret-redaction.ts)
- [ui/src/adapters/dynamic-loader.ts](ui/src/adapters/dynamic-loader.ts)
- [ui/src/adapters/registry.ts](ui/src/adapters/registry.ts)
- [ui/src/adapters/sandboxed-parser-worker.test.ts](ui/src/adapters/sandboxed-parser-worker.test.ts)
- [ui/src/adapters/sandboxed-parser-worker.ts](ui/src/adapters/sandboxed-parser-worker.ts)
- [ui/src/adapters/use-adapter-capabilities.ts](ui/src/adapters/use-adapter-capabilities.ts)
- [ui/src/api/adapters.ts](ui/src/api/adapters.ts)
- [ui/src/lib/honeycomb-run-link.test.ts](ui/src/lib/honeycomb-run-link.test.ts)
- [ui/src/lib/honeycomb-run-link.ts](ui/src/lib/honeycomb-run-link.ts)
- [ui/src/pages/AdapterManager.tsx](ui/src/pages/AdapterManager.tsx)

</details>



This section provides a high-level overview of how Paperclip manages *run agents* — the runtime components responsible for executing agent tasks during a *run*. It explains how the system selects and configures these runtime agents, manages their lifecycle, and keeps execution concerns separate from business workflow authorization and control. Detailed technical aspects of each subsystem are covered in dedicated child pages:

- [Direct Adapters and Custom Runtimes](#4.1)
- [Paperclip Runner and PRP](#4.2)
- [Sessions, Context, and Live Events](#4.3)
- [Workspaces, Environments, and Sandboxes](#4.4)
- [Agent Roster, Configuration, and Onboarding](#4.5)

---

## Purpose and Scope

The *run agents* subsystem orchestrates the execution of agent code or processes that perform the actual work — such as issuing prompt completions, running code, or interacting with external APIs. This subsystem is distinct from the control plane that manages task ownership, workflow gating, scheduling, or authorization. It provides a clean boundary that shields business logic from runtime complexity and platform variance, enabling flexible runtime selection and robust run lifecycle management.

Run agents:

- Choose an execution environment according to policy and configuration.
- Launch and manage the lifecycle of runtime processes reading from and writing to the system.
- Integrate with transient or persistent *sessions* that capture conversational or incremental state.
- Inject required *skills* for the agent to access domain-specific capabilities.
- Provide diagnostic telemetry and logs for execution activities.

This parent page introduces these responsibilities and the key coordination concepts. For implementation details and code-level insights, refer to the child pages linked above.

Sources:
`server/src/adapters/registry.ts:1-152`
`server/src/services/heartbeat/runtime-selection.ts:1-136`

---

## Runtime Selection: Direct Adapters vs. Paperclip Runner

Paperclip supports multiple runtime execution models, chosen per run based on adapter configuration, experimental flags, and runtime environment targeting.

- **Direct Adapters**: These are traditional runtime agents, implemented as external processes or libraries (e.g., `adapter-codex-local`, `adapter-claude-local`). They form a defined adapter boundary and provide full integration surfaces for direct runtime interactions, authentication, skill management, and execution orchestration [server/src/adapters/registry.ts:1-140]().

- **Paperclip Runner (PRP)**: An experimental, source-backed, protocol-driven agent execution service introduced to support advanced extension mechanisms. It runs agent code with enhanced modularity and security postures.

The runtime selection mechanism evaluates the adapter type, client configuration, run policies, and system state to determine which execution model to activate for a given run [server/src/services/heartbeat/runtime-selection.ts:106-136]().

> For details, see [Direct Adapters and Custom Runtimes](#4.1) and [Paperclip Runner and PRP](#4.2).

Title: Runtime Selection Architecture
```mermaid
flowchart TB
  subgraph Natural_Language_Space
    UI["AgentRuntimeSettings"]
    Config["AdapterConfig"]
    Policy["RuntimeSelectionPolicy"]
  end

  subgraph Code_Entity_Space
    Registry["server/src/adapters/registry.ts"]
    Adapters["packages/adapters/*/src/server/execute.ts"]
    RunnerProvider["server/src/services/native-runtime/provider-profile.ts"]
    PaperclipRunner["@paperclipai/paperclip-runner"]
    SelectRuntime["server/src/services/heartbeat/runtime-selection.ts"]
  end

  UI --> Config
  Config --> SelectRuntime
  Policy --> SelectRuntime
  SelectRuntime --> Registry
  SelectRuntime --> RunnerProvider
  Registry --> Adapters
  RunnerProvider --> PaperclipRunner
```

Sources:
`server/src/adapters/registry.ts:1-140`
`server/src/services/heartbeat/runtime-selection.ts:106-136`

---

## Run Lifecycle and Sessions

A *run* in Paperclip represents an instance of agent execution tied to a user task but separated from the task's workflow lifecycle. Run agents operate within this lifecycle to:

- Initialize runtime state.
- Inject domain *skills* directly into the agent runtime's environment for capability extension.
- Manage *sessions* capturing dialogue turns, run context, and live interaction state.
- Handle process spawning, environment preparation, timeout and signal management [packages/adapter-utils/src/types.ts:102-115]().
- Capture execution artifacts, logs, and telemetry with traceability.

The core run execution logic is encapsulated in `executeHeartbeatRuntime` [server/src/services/heartbeat/runtime-execution.ts:1-120](). Session management and live events streaming are crucial for introspection and recovery:

- Sessions correlate runtime state with persisted records.
- Live events emitted by agents enrich board transcripts and the run record.
- Workspace and environment setups ensure authorized, sandboxed execution contexts [server/src/services/native-runtime/native-workspace-sync.ts:56-117]().

> For details, see [Sessions, Context, and Live Events](#4.3), [Workspaces, Environments, and Sandboxes](#4.4), and [Agent Roster, Configuration, and Onboarding](#4.5).

Title: Run Lifecycle and Execution Flow
```mermaid
flowchart TB
  subgraph Natural_Language_Space
    RunLifecycle["RunLifecycleAndHeartbeat"]
    Sessions["RunSessions"]
    Events["LiveExecutionEvents"]
    Workspace["WorkspaceAndEnvironmentSetup"]
  end

  subgraph Code_Entity_Space
    ExecuteRuntime["server/src/services/heartbeat/runtime-execution.ts"]
    SessionPreparation["server/src/services/heartbeat/session-preparation.ts"]
    WorkspacePreparation["server/src/services/native-runtime/native-workspace-sync.ts"]
    RunLifecycleService["server/src/services/heartbeat/run-lifecycle.ts"]
  end

  RunLifecycle --> ExecuteRuntime
  Sessions --> SessionPreparation
  Workspace --> WorkspacePreparation
  ExecuteRuntime --> RunLifecycleService
  SessionPreparation --> ExecuteRuntime
  WorkspacePreparation --> ExecuteRuntime
```

Sources:
`server/src/services/heartbeat/runtime-execution.ts:1-120`
`packages/adapter-utils/src/types.ts:102-115`
`server/src/services/native-runtime/native-workspace-sync.ts:56-117`

---

## Separation of Execution from Business Workflow Authority

Paperclip enforces a strict boundary between:

- **Business workflow authority**: Task ownership, permissions, checkout status, concurrency, approvals, and human decisions that gate task progress.
- **Execution runtime**: The actual agent runs performing work, which are authorized tokens scoped to a run, ephemeral sessions, and constrained environments [server/src/services/heartbeat/runtime-execution.ts:1-50]().

This separation ensures that agent executions do not gain implicit control over task state or company resources beyond what business logic allows. The runtime environment is furnished only with scoped credentials and environment variables that enable safe operation without exposing broader system or company secrets.

Sources:
`server/src/services/heartbeat/runtime-execution.ts:1-50`

---

## Where to Change Behavior

| Responsibility | Source Location | Tests & Validation | Notes |
|---|---|---|---|
| Runtime adapter selection | `server/src/services/heartbeat/runtime-selection.ts` | `server/src/services/heartbeat/runtime-selection.test.ts` | Determines which adapter (direct or Runner) to use for a run. |
| Direct adapter runtime execution | `server/src/adapters/registry.ts` | `server/__tests__/adapter-registry.test.ts` | Implements lifecycle, skill injection, environment shaping, session tracking. |
| Paperclip Runner execution | `server/src/services/heartbeat/runtime-execution.ts` | `server/src/services/heartbeat/runtime-execution.test.ts` | Handles protocol, provider drivers, and server authority boundary. |
| Workspace synchronization | `server/src/services/native-runtime/native-workspace-sync.ts` | `server/__tests__/native-workspace-sync.test.ts` | Manages local/remote execution workspace setup. |

Sources:
`server/src/services/heartbeat/runtime-selection.ts`
`server/src/services/heartbeat/runtime-selection.test.ts`
`server/src/adapters/registry.ts`
`server/src/services/heartbeat/runtime-execution.ts`
`server/src/services/heartbeat/runtime-execution.test.ts`
`server/src/services/native-runtime/native-workspace-sync.ts`

---

## Investigating Failures in Run Agents

When runtime execution anomalies occur:

- Start by examining the run logs and live events collected during the run.
- Verify skill injection succeeded and that the runtime environment contained correct `PAPERCLIP_` variables.
- Check if the execution environment (local, SSH remote, sandbox, etc.) was reachable and correctly prepared.
- Review session state records for mismatches or session recovery failures.
- Confirm adapter runtime commands were resolved and installed correctly [server/routes/adapters.ts:16-60]().
- Verify authorization tokens scoped to the run did not expire or get revoked.

Sources:
`server/routes/adapters.ts:16-60`

---

## Child Pages for Details

- **4.1 Direct Adapters and Custom Runtimes**
  Explains the adapter boundary and the full set of integration surfaces needed to add or change a direct runtime.
  See [Direct Adapters and Custom Runtimes](#4.1)

- **4.2 Paperclip Runner and PRP**
  Explains the experimental Runner process, protocol, provider drivers, and server authority boundary with source-backed extension guidance.
  See [Paperclip Runner and PRP](#4.2)

- **4.3 Sessions, Context, and Live Events**
  Traces context into an agent turn and execution events back into persisted records and the board transcript.
  See [Sessions, Context, and Live Events](#4.3)

- **4.4 Workspaces, Environments, and Sandboxes**
  Explains how a project repository becomes an execution workspace with managed runtime services and an authorized local or remote environment.
  See [Workspaces, Environments, and Sandboxes](#4.4)

- **4.5 Agent Roster, Configuration, and Onboarding**
  Explains how an agent is created and configured: onboarding wizard, agent config forms and validators, runner selection/qualification, and environment test probes that decide where an agent can run.
  See [Agent Roster, Configuration, and Onboarding](#4.5)

---

# Page: Direct Adapters and Custom Runtimes

# Direct Adapters and Custom Runtimes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/src/adapters/registry.ts](cli/src/adapters/registry.ts)
- [doc/acp-run-lifecycle.md](doc/acp-run-lifecycle.md)
- [doc/adapter-model-audit-2026-10-02.md](doc/adapter-model-audit-2026-10-02.md)
- [doc/adapter-model-audit-2026-10-23.md](doc/adapter-model-audit-2026-10-23.md)
- [doc/spec/agent-runs.md](doc/spec/agent-runs.md)
- [docs/adapters/claude-local.md](docs/adapters/claude-local.md)
- [docs/adapters/codex-local.md](docs/adapters/codex-local.md)
- [docs/adapters/overview.md](docs/adapters/overview.md)
- [packages/adapter-utils/src/acpx-engine/constants.ts](packages/adapter-utils/src/acpx-engine/constants.ts)
- [packages/adapter-utils/src/acpx-engine/execute.test.ts](packages/adapter-utils/src/acpx-engine/execute.test.ts)
- [packages/adapter-utils/src/acpx-engine/execute.ts](packages/adapter-utils/src/acpx-engine/execute.ts)
- [packages/adapter-utils/src/acpx-engine/startup-timing.test.ts](packages/adapter-utils/src/acpx-engine/startup-timing.test.ts)
- [packages/adapter-utils/src/acpx-engine/startup-timing.ts](packages/adapter-utils/src/acpx-engine/startup-timing.ts)
- [packages/adapter-utils/src/duplex-frame-codec.test.ts](packages/adapter-utils/src/duplex-frame-codec.test.ts)
- [packages/adapter-utils/src/duplex-frame-codec.ts](packages/adapter-utils/src/duplex-frame-codec.ts)
- [packages/adapter-utils/src/duplex-frame-vectors.json](packages/adapter-utils/src/duplex-frame-vectors.json)
- [packages/adapter-utils/src/execution-target-sandbox.test.ts](packages/adapter-utils/src/execution-target-sandbox.test.ts)
- [packages/adapter-utils/src/execution-target.ts](packages/adapter-utils/src/execution-target.ts)
- [packages/adapter-utils/src/http2-bridge-server.test.ts](packages/adapter-utils/src/http2-bridge-server.test.ts)
- [packages/adapter-utils/src/http2-bridge-server.ts](packages/adapter-utils/src/http2-bridge-server.ts)
- [packages/adapter-utils/src/index.ts](packages/adapter-utils/src/index.ts)
- [packages/adapter-utils/src/sandbox-callback-bridge.test.ts](packages/adapter-utils/src/sandbox-callback-bridge.test.ts)
- [packages/adapter-utils/src/sandbox-callback-bridge.ts](packages/adapter-utils/src/sandbox-callback-bridge.ts)
- [packages/adapter-utils/src/types.ts](packages/adapter-utils/src/types.ts)
- [packages/adapters/claude-local/src/index.test.ts](packages/adapters/claude-local/src/index.test.ts)
- [packages/adapters/claude-local/src/index.ts](packages/adapters/claude-local/src/index.ts)
- [packages/adapters/claude-local/src/server/acp.test.ts](packages/adapters/claude-local/src/server/acp.test.ts)
- [packages/adapters/claude-local/src/server/acp.ts](packages/adapters/claude-local/src/server/acp.ts)
- [packages/adapters/claude-local/src/server/claude-config.test.ts](packages/adapters/claude-local/src/server/claude-config.test.ts)
- [packages/adapters/claude-local/src/server/claude-config.ts](packages/adapters/claude-local/src/server/claude-config.ts)
- [packages/adapters/claude-local/src/server/cli-capabilities.test.ts](packages/adapters/claude-local/src/server/cli-capabilities.test.ts)
- [packages/adapters/claude-local/src/server/cli-capabilities.ts](packages/adapters/claude-local/src/server/cli-capabilities.ts)
- [packages/adapters/claude-local/src/server/execute.remote.test.ts](packages/adapters/claude-local/src/server/execute.remote.test.ts)
- [packages/adapters/claude-local/src/server/index.ts](packages/adapters/claude-local/src/server/index.ts)
- [packages/adapters/claude-local/src/server/models.ts](packages/adapters/claude-local/src/server/models.ts)
- [packages/adapters/claude-local/src/server/parse.test.ts](packages/adapters/claude-local/src/server/parse.test.ts)
- [packages/adapters/claude-local/src/server/parse.ts](packages/adapters/claude-local/src/server/parse.ts)
- [packages/adapters/claude-local/src/server/test.probe.test.ts](packages/adapters/claude-local/src/server/test.probe.test.ts)
- [packages/adapters/claude-local/src/server/test.remote.test.ts](packages/adapters/claude-local/src/server/test.remote.test.ts)
- [packages/adapters/claude-local/src/server/test.ts](packages/adapters/claude-local/src/server/test.ts)
- [packages/adapters/codex-local/src/index.test.ts](packages/adapters/codex-local/src/index.test.ts)
- [packages/adapters/codex-local/src/index.ts](packages/adapters/codex-local/src/index.ts)
- [packages/adapters/codex-local/src/server/acp.cli-version.test.ts](packages/adapters/codex-local/src/server/acp.cli-version.test.ts)
- [packages/adapters/codex-local/src/server/acp.quota.test.ts](packages/adapters/codex-local/src/server/acp.quota.test.ts)
- [packages/adapters/codex-local/src/server/acp.test.ts](packages/adapters/codex-local/src/server/acp.test.ts)
- [packages/adapters/codex-local/src/server/acp.ts](packages/adapters/codex-local/src/server/acp.ts)
- [packages/adapters/codex-local/src/server/cli-version.ts](packages/adapters/codex-local/src/server/cli-version.ts)
- [packages/adapters/codex-local/src/server/codex-args.test.ts](packages/adapters/codex-local/src/server/codex-args.test.ts)
- [packages/adapters/codex-local/src/server/codex-args.ts](packages/adapters/codex-local/src/server/codex-args.ts)
- [packages/adapters/codex-local/src/server/index.ts](packages/adapters/codex-local/src/server/index.ts)
- [packages/adapters/codex-local/src/server/test.remote.test.ts](packages/adapters/codex-local/src/server/test.remote.test.ts)
- [packages/adapters/codex-local/src/server/test.ts](packages/adapters/codex-local/src/server/test.ts)
- [packages/adapters/codex-local/src/ui/build-config.test.ts](packages/adapters/codex-local/src/ui/build-config.test.ts)
- [packages/adapters/codex-local/src/ui/build-config.ts](packages/adapters/codex-local/src/ui/build-config.ts)
- [packages/adapters/gemini-local/src/server/acp.test.ts](packages/adapters/gemini-local/src/server/acp.test.ts)
- [packages/adapters/gemini-local/src/server/acp.ts](packages/adapters/gemini-local/src/server/acp.ts)
- [packages/adapters/opencode-local/src/index.ts](packages/adapters/opencode-local/src/index.ts)
- [packages/shared/src/telemetry/README.md](packages/shared/src/telemetry/README.md)
- [server/src/__tests__/adapter-models.test.ts](server/src/__tests__/adapter-models.test.ts)
- [server/src/__tests__/adapter-registry.test.ts](server/src/__tests__/adapter-registry.test.ts)
- [server/src/__tests__/adapter-routes.test.ts](server/src/__tests__/adapter-routes.test.ts)
- [server/src/__tests__/claude-local-adapter-environment.test.ts](server/src/__tests__/claude-local-adapter-environment.test.ts)
- [server/src/__tests__/claude-local-execute.test.ts](server/src/__tests__/claude-local-execute.test.ts)
- [server/src/__tests__/environment-execution-target.test.ts](server/src/__tests__/environment-execution-target.test.ts)
- [server/src/__tests__/instrumentation.test.ts](server/src/__tests__/instrumentation.test.ts)
- [server/src/adapters/index.ts](server/src/adapters/index.ts)
- [server/src/adapters/registry.ts](server/src/adapters/registry.ts)
- [server/src/adapters/types.ts](server/src/adapters/types.ts)
- [server/src/instrumentation.ts](server/src/instrumentation.ts)
- [server/src/routes/adapters.ts](server/src/routes/adapters.ts)
- [server/src/services/native-runtime/setup-readiness.test.ts](server/src/services/native-runtime/setup-readiness.test.ts)
- [server/src/services/native-runtime/setup-readiness.ts](server/src/services/native-runtime/setup-readiness.ts)
- [ui/src/adapters/claude-local/config-fields.tsx](ui/src/adapters/claude-local/config-fields.tsx)
- [ui/src/adapters/codex-local/config-fields.tsx](ui/src/adapters/codex-local/config-fields.tsx)
- [ui/src/adapters/dynamic-loader.ts](ui/src/adapters/dynamic-loader.ts)
- [ui/src/adapters/registry.ts](ui/src/adapters/registry.ts)
- [ui/src/adapters/sandboxed-parser-worker.test.ts](ui/src/adapters/sandboxed-parser-worker.test.ts)
- [ui/src/adapters/sandboxed-parser-worker.ts](ui/src/adapters/sandboxed-parser-worker.ts)
- [ui/src/adapters/types.ts](ui/src/adapters/types.ts)
- [ui/src/adapters/use-adapter-capabilities.ts](ui/src/adapters/use-adapter-capabilities.ts)
- [ui/src/api/adapters.ts](ui/src/api/adapters.ts)
- [ui/src/components/PathInstructionsModal.tsx](ui/src/components/PathInstructionsModal.tsx)
- [ui/src/components/agent-config-defaults.ts](ui/src/components/agent-config-defaults.ts)
- [ui/src/pages/AdapterManager.tsx](ui/src/pages/AdapterManager.tsx)

</details>



Direct adapters encapsulate the contract between Paperclip's control plane and external language model agents or AI runtimes implemented outside Paperclip's core codebase. They expose model discovery, configuration schemas, environment validation, session lifecycles, and workspace integration, allowing Paperclip to coordinate diverse agent runtimes (`claude_local`, `codex_local`, `cursor_local`, etc.) with unified execution semantics.

---

## 1. Core Responsibilities and Adapter Boundary

Direct adapters abstract away vendor-specific protocols, providing a uniform API for the Paperclip server. Every direct runtime integration must fulfill the following operational responsibilities:

- **Model Listing and Configuration Schema:** Expose discoverable models and static configuration fields (such as engine selection, prompt templates, and reasoning effort) via adapter module exports [server/src/adapters/registry.ts:30-48]().
- **Environment Testing and Validation:** Provide pre-flight checks (`testEnvironment`) to verify binary availability, authentication state, CLI versions, and API keys [server/src/adapters/registry.ts:22]().
- **Session and Turn Lifecycle:** Manage session continuity (`sessionCodec`) and execute individual agent turns with streaming event output and usage accounting [packages/adapter-utils/src/types.ts:19-27]().
- **Execution Target Integration:** Operate across local processes, SSH remotes, or sandboxed containers using uniform execution target structures [packages/adapter-utils/src/execution-target.ts:135-187]().

Sources:
- [server/src/adapters/registry.ts:22-48]()
- [packages/adapter-utils/src/execution-target.ts:135-187]()
- [packages/adapter-utils/src/types.ts:19-27]()

---

## 2. Key Integration Interfaces and Data Contracts

The adapter boundary is defined by shared TypeScript types that separate control plane intent from runtime execution details. The primary interfaces include `AdapterExecutionTarget`, `EffectiveExecutionCapabilities`, and `AdapterExecutionResult`.

```mermaid
classDiagram
  class AdapterExecutionTarget {
    <<interface>>
    +string kind
    +string transport
    +string remoteCwd
    +number timeoutMs
  }
  class AdapterLocalExecutionTarget {
    +string kind: "local"
    +string environmentId
    +string leaseId
  }
  class AdapterSandboxExecutionTarget {
    +string kind: "remote"
    +string transport: "sandbox"
    +string providerKey
  }
  class EffectiveExecutionCapabilities {
    <<interface>>
    +boolean reusableLeases
    +boolean nativeSyncIn
    +boolean nativeSyncOut
    +boolean persistentProcessSessions
    +boolean duplexCommandStream
  }
  class AdapterExecutionResult {
    <<interface>>
    +number exitCode
    +boolean timedOut
    +UsageSummary usage
    +string sessionId
    +Record sessionParams
  }

  AdapterExecutionTarget <|-- AdapterLocalExecutionTarget
  AdapterExecutionTarget <|-- AdapterSandboxExecutionTarget
  AdapterExecutionTarget --> EffectiveExecutionCapabilities : "has capability config"
  AdapterExecutionResult --> AdapterExecutionTarget : "executes within"
```
Sources:
- [packages/adapter-utils/src/execution-target.ts:135-187](), [packages/adapter-utils/src/types.ts:102-163]()

- **Execution Targets:** Targets specify whether a run occurs in a local process (`AdapterLocalExecutionTarget`), over SSH (`AdapterSshExecutionTarget`), or inside an isolated sandbox (`AdapterSandboxExecutionTarget`) [packages/adapter-utils/src/execution-target.ts:135-187]().
- **Effective Capabilities:** Read-only capability flags (`EffectiveExecutionCapabilities`) determine whether a target supports persistent sessions, duplex command streams, or native syncing [packages/adapter-utils/src/execution-target.ts:158-169]().
- **Execution Results:** Returns exit statuses, error families, billing metadata, and token accounting summaries (`AdapterExecutionResult`) [packages/adapter-utils/src/types.ts:102-163]().

Sources:
- [packages/adapter-utils/src/execution-target.ts:135-187]()
- [packages/adapter-utils/src/types.ts:102-163]()

---

## 3. End-to-End Execution Flow

When a task run is dispatched, Paperclip resolves the appropriate adapter through the registry, prepares the execution target and environment, and initiates the runtime turn.

```mermaid
sequenceDiagram
  participant ServerAdapterRegistry as "server/src/adapters/registry.ts"
  participant AdapterExecutionModule as "adapter-claude-local/server or codex-local"
  participant ExecutionTargetModule as "packages/adapter-utils/src/execution-target.ts"
  participant RuntimeProcess as "Agent CLI / ACP Runtime Process"

  ServerAdapterRegistry->>AdapterExecutionModule: execute(ctx)
  AdapterExecutionModule->>ExecutionTargetModule: prepareAdapterExecutionTargetRuntime()
  ExecutionTargetModule->>RuntimeProcess: runAdapterExecutionTargetProcess()
  RuntimeProcess-->>AdapterExecutionModule: Stream events & final result
  AdapterExecutionModule-->>ServerAdapterRegistry: Return AdapterExecutionResult
```
Sources:
- [server/src/adapters/registry.ts:1-50]()
- [packages/adapter-utils/src/execution-target.ts:30-48]()

The server routes incoming execution requests by adapter type, invoking the registered module's `execute` function [server/src/adapters/registry.ts:30-50](). The adapter relies on utilities in `execution-target.ts` to manage working directories, authentication home seeding, and process execution [packages/adapter-utils/src/execution-target.ts:30-48]().

Sources:
- [server/src/adapters/registry.ts:30-50]()
- [packages/adapter-utils/src/execution-target.ts:30-48]()

---

## 4. Authoring or Modifying a Direct Runtime

To add a new direct adapter or modify an existing one, contributors must implement and wire up the following surfaces:

1. **Adapter Package:** Create or update an adapter package (e.g., `packages/adapters/my-adapter/`) exporting its type string, model catalogs, and configuration documentation.
2. **Server Integration:** Register the adapter in `server/src/adapters/registry.ts` by importing its server-side entrypoints (`execute`, `testEnvironment`, `listSkills`, `sessionCodec`) [server/src/adapters/registry.ts:30-50]().
3. **Configuration and Pricing:** Define default models, reasoning effort scales, and cost rules [packages/adapters/codex-local/src/index.ts:16-91]().
4. **Environment Probes:** Implement `testEnvironment` to validate prerequisites, CLI binaries, and API keys before permitting agent assignment [packages/adapters/codex-local/src/server/test.ts:1-50]().

Sources:
- [server/src/adapters/registry.ts:30-50]()
- [packages/adapters/codex-local/src/index.ts:16-91]()
- [packages/adapters/codex-local/src/server/test.ts:1-50]()

---

## 5. Where to Change It Map

| Responsibility | Code Entity / Source File | Regression Tests | Investigation Tips |
|----------------|---------------------------|------------------|--------------------|
| Adapter Registration & Routing | `server/src/adapters/registry.ts` | `server/src/__tests__/adapter-registry.test.ts` | Verify that new adapter types are correctly mapped to server execution modules. |
| Execution Target Setup | `packages/adapter-utils/src/execution-target.ts` | `packages/adapter-utils/src/execution-target-sandbox.test.ts` | Inspect working directory realization and environment sanitization. |
| Model Discovery & Fallbacks | `server/src/__tests__/adapter-models.test.ts` | `server/src/__tests__/adapter-models.test.ts` | Check API key detection and static fallback model arrays. |
| Sandbox Bridge & Callbacks | `packages/adapter-utils/src/sandbox-callback-bridge.ts` | `packages/adapter-utils/src/sandbox-callback-bridge.test.ts` | Debug HTTP/2 or queue bridge communication failures inside sandboxes. |

Sources:
- [server/src/adapters/registry.ts:1-50]()
- [packages/adapter-utils/src/execution-target.ts:1-50]()
- [server/src/__tests__/adapter-models.test.ts:1-50]()
- [packages/adapter-utils/src/sandbox-callback-bridge.ts:1-50]()

---

# Page: Paperclip Runner and PRP

# Paperclip Runner and PRP

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/runner-api-tools.md](doc/runner-api-tools.md)
- [maps/agent-access-map/runs-adapters.md](maps/agent-access-map/runs-adapters.md)
- [maps/feature-map/runs-adapters.md](maps/feature-map/runs-adapters.md)
- [packages/adapter-utils/src/workspace-snapshot-thread.test.ts](packages/adapter-utils/src/workspace-snapshot-thread.test.ts)
- [packages/paperclip-runner/README.md](packages/paperclip-runner/README.md)
- [packages/paperclip-runner/docs/durable-recovery.md](packages/paperclip-runner/docs/durable-recovery.md)
- [packages/paperclip-runner/generated/capability/semantic-tool-contracts.json](packages/paperclip-runner/generated/capability/semantic-tool-contracts.json)
- [packages/paperclip-runner/generated/semantic-action-catalog.json](packages/paperclip-runner/generated/semantic-action-catalog.json)
- [packages/paperclip-runner/package.json](packages/paperclip-runner/package.json)
- [packages/paperclip-runner/protocol/fixtures/evals/native-execution-seeded.json](packages/paperclip-runner/protocol/fixtures/evals/native-execution-seeded.json)
- [packages/paperclip-runner/protocol/manifest.json](packages/paperclip-runner/protocol/manifest.json)
- [packages/paperclip-runner/runner/Cargo.lock](packages/paperclip-runner/runner/Cargo.lock)
- [packages/paperclip-runner/runner/Cargo.toml](packages/paperclip-runner/runner/Cargo.toml)
- [packages/paperclip-runner/runner/DURABLE_TRANSPORT.md](packages/paperclip-runner/runner/DURABLE_TRANSPORT.md)
- [packages/paperclip-runner/runner/crates/runner-core/Cargo.toml](packages/paperclip-runner/runner/crates/runner-core/Cargo.toml)
- [packages/paperclip-runner/runner/crates/runner-core/src/acpx_park_preparation.rs](packages/paperclip-runner/runner/crates/runner-core/src/acpx_park_preparation.rs)
- [packages/paperclip-runner/runner/crates/runner-core/src/acpx_provider_backend.rs](packages/paperclip-runner/runner/crates/runner-core/src/acpx_provider_backend.rs)
- [packages/paperclip-runner/runner/crates/runner-core/src/acpx_provider_generation.rs](packages/paperclip-runner/runner/crates/runner-core/src/acpx_provider_generation.rs)
- [packages/paperclip-runner/runner/crates/runner-core/src/acpx_provider_session.rs](packages/paperclip-runner/runner/crates/runner-core/src/acpx_provider_session.rs)
- [packages/paperclip-runner/runner/crates/runner-core/src/acpx_provider_state.rs](packages/paperclip-runner/runner/crates/runner-core/src/acpx_provider_state.rs)
- [packages/paperclip-runner/runner/crates/runner-core/src/acpx_provider_turn.rs](packages/paperclip-runner/runner/crates/runner-core/src/acpx_provider_turn.rs)
- [packages/paperclip-runner/runner/crates/runner-core/src/acpx_provider_turn_wait.rs](packages/paperclip-runner/runner/crates/runner-core/src/acpx_provider_turn_wait.rs)
- [packages/paperclip-runner/runner/crates/runner-core/src/acpx_sidecar_transport.rs](packages/paperclip-runner/runner/crates/runner-core/src/acpx_sidecar_transport.rs)
- [packages/paperclip-runner/runner/crates/runner-core/src/bin/fake-acpx-sidecar.rs](packages/paperclip-runner/runner/crates/runner-core/src/bin/fake-acpx-sidecar.rs)
- [packages/paperclip-runner/runner/crates/runner-core/src/bin/fake-codex-app-server.rs](packages/paperclip-runner/runner/crates/runner-core/src/bin/fake-codex-app-server.rs)
- [packages/paperclip-runner/runner/crates/runner-core/src/bin/paperclip-runnerd.rs](packages/paperclip-runner/runner/crates/runner-core/src/bin/paperclip-runnerd.rs)
- [packages/paperclip-runner/runner/crates/runner-core/src/codex_provider.rs](packages/paperclip-runner/runner/crates/runner-core/src/codex_provider.rs)
- [packages/paperclip-runner/runner/crates/runner-core/src/durable/mod.rs](packages/paperclip-runner/runner/crates/runner-core/src/durable/mod.rs)
- [packages/paperclip-runner/runner/crates/runner-core/src/durable/runner.rs](packages/paperclip-runner/runner/crates/runner-core/src/durable/runner.rs)
- [packages/paperclip-runner/runner/crates/runner-core/src/durable/state.rs](packages/paperclip-runner/runner/crates/runner-core/src/durable/state.rs)
- [packages/paperclip-runner/runner/crates/runner-core/src/durable/transport.rs](packages/paperclip-runner/runner/crates/runner-core/src/durable/transport.rs)
- [packages/paperclip-runner/runner/crates/runner-core/src/lib.rs](packages/paperclip-runner/runner/crates/runner-core/src/lib.rs)
- [packages/paperclip-runner/runner/crates/runner-core/src/native_provider_backend.rs](packages/paperclip-runner/runner/crates/runner-core/src/native_provider_backend.rs)
- [packages/paperclip-runner/runner/crates/runner-core/src/provider_backend.rs](packages/paperclip-runner/runner/crates/runner-core/src/provider_backend.rs)
- [packages/paperclip-runner/runner/crates/runner-core/src/provider_bridge.rs](packages/paperclip-runner/runner/crates/runner-core/src/provider_bridge.rs)
- [packages/paperclip-runner/runner/crates/runner-core/tests/acpx_park_preparation.rs](packages/paperclip-runner/runner/crates/runner-core/tests/acpx_park_preparation.rs)
- [packages/paperclip-runner/runner/crates/runner-core/tests/acpx_park_readiness.rs](packages/paperclip-runner/runner/crates/runner-core/tests/acpx_park_readiness.rs)
- [packages/paperclip-runner/runner/crates/runner-core/tests/acpx_provider_turns.rs](packages/paperclip-runner/runner/crates/runner-core/tests/acpx_provider_turns.rs)
- [packages/paperclip-runner/runner/crates/runner-core/tests/acpx_quiet_turn_continuation.rs](packages/paperclip-runner/runner/crates/runner-core/tests/acpx_quiet_turn_continuation.rs)
- [packages/paperclip-runner/runner/crates/runner-core/tests/acpx_sidecar_transport.rs](packages/paperclip-runner/runner/crates/runner-core/tests/acpx_sidecar_transport.rs)
- [packages/paperclip-runner/runner/crates/runner-core/tests/acpx_warm_attachment.rs](packages/paperclip-runner/runner/crates/runner-core/tests/acpx_warm_attachment.rs)
- [packages/paperclip-runner/runner/crates/runner-core/tests/codex_provider.rs](packages/paperclip-runner/runner/crates/runner-core/tests/codex_provider.rs)
- [packages/paperclip-runner/runner/crates/runner-core/tests/durable_recovery.rs](packages/paperclip-runner/runner/crates/runner-core/tests/durable_recovery.rs)
- [packages/paperclip-runner/runner/crates/runner-core/tests/native_provider_backend.rs](packages/paperclip-runner/runner/crates/runner-core/tests/native_provider_backend.rs)
- [packages/paperclip-runner/runner/crates/runner-core/tests/provider_bridge.rs](packages/paperclip-runner/runner/crates/runner-core/tests/provider_bridge.rs)
- [packages/paperclip-runner/runner/crates/runner-core/tests/support/acpx_quiet_turn_restart.rs](packages/paperclip-runner/runner/crates/runner-core/tests/support/acpx_quiet_turn_restart.rs)
- [packages/paperclip-runner/runner/crates/runner-core/tests/support/codex_assigned_tool_validation.rs](packages/paperclip-runner/runner/crates/runner-core/tests/support/codex_assigned_tool_validation.rs)
- [packages/paperclip-runner/runner/crates/runner-core/tests/support/codex_human_input_validation.rs](packages/paperclip-runner/runner/crates/runner-core/tests/support/codex_human_input_validation.rs)
- [packages/paperclip-runner/spec/capability/mcp-tool-map.yaml](packages/paperclip-runner/spec/capability/mcp-tool-map.yaml)
- [packages/paperclip-runner/src/backends/harness-driver-backend.test.ts](packages/paperclip-runner/src/backends/harness-driver-backend.test.ts)
- [packages/paperclip-runner/src/backends/harness-driver-backend.ts](packages/paperclip-runner/src/backends/harness-driver-backend.ts)
- [packages/paperclip-runner/src/catalog/semantic-action-catalog.test.ts](packages/paperclip-runner/src/catalog/semantic-action-catalog.test.ts)
- [packages/paperclip-runner/src/catalog/semantic-action-catalog.ts](packages/paperclip-runner/src/catalog/semantic-action-catalog.ts)
- [packages/paperclip-runner/src/catalog/semantic-action-types.ts](packages/paperclip-runner/src/catalog/semantic-action-types.ts)
- [packages/paperclip-runner/src/contracts/harness-driver.ts](packages/paperclip-runner/src/contracts/harness-driver.ts)
- [packages/paperclip-runner/src/contracts/native-session-backend.ts](packages/paperclip-runner/src/contracts/native-session-backend.ts)
- [packages/paperclip-runner/src/control-plane/durable-prp-control-plane.test.ts](packages/paperclip-runner/src/control-plane/durable-prp-control-plane.test.ts)
- [packages/paperclip-runner/src/control-plane/durable-prp-control-plane.ts](packages/paperclip-runner/src/control-plane/durable-prp-control-plane.ts)
- [packages/paperclip-runner/src/drivers/codex/codex-app-server-driver-impl.ts](packages/paperclip-runner/src/drivers/codex/codex-app-server-driver-impl.ts)
- [packages/paperclip-runner/src/drivers/codex/codex-app-server-driver.events.test.ts](packages/paperclip-runner/src/drivers/codex/codex-app-server-driver.events.test.ts)
- [packages/paperclip-runner/src/drivers/codex/codex-app-server-driver.recovery.test.ts](packages/paperclip-runner/src/drivers/codex/codex-app-server-driver.recovery.test.ts)
- [packages/paperclip-runner/src/drivers/codex/codex-driver-values.ts](packages/paperclip-runner/src/drivers/codex/codex-driver-values.ts)
- [packages/paperclip-runner/src/drivers/codex/codex-harness-session.ts](packages/paperclip-runner/src/drivers/codex/codex-harness-session.ts)
- [packages/paperclip-runner/src/drivers/codex/codex-session-notifications.ts](packages/paperclip-runner/src/drivers/codex/codex-session-notifications.ts)
- [packages/paperclip-runner/src/drivers/codex/codex-session-state.ts](packages/paperclip-runner/src/drivers/codex/codex-session-state.ts)
- [packages/paperclip-runner/src/drivers/codex/codex-session-terminal.ts](packages/paperclip-runner/src/drivers/codex/codex-session-terminal.ts)
- [packages/paperclip-runner/src/index.ts](packages/paperclip-runner/src/index.ts)
- [packages/paperclip-runner/src/live/runnerd-codex-transport-deadlines.test.ts](packages/paperclip-runner/src/live/runnerd-codex-transport-deadlines.test.ts)
- [packages/paperclip-runner/src/live/runnerd-codex-transport.test.ts](packages/paperclip-runner/src/live/runnerd-codex-transport.test.ts)
- [packages/paperclip-runner/src/live/runnerd-codex-transport.ts](packages/paperclip-runner/src/live/runnerd-codex-transport.ts)
- [packages/paperclip-runner/src/native-session-runtime.test.ts](packages/paperclip-runner/src/native-session-runtime.test.ts)
- [packages/paperclip-runner/src/native-session-runtime.ts](packages/paperclip-runner/src/native-session-runtime.ts)
- [packages/paperclip-runner/src/protocol-actions/call-api.ts](packages/paperclip-runner/src/protocol-actions/call-api.ts)
- [packages/paperclip-runner/src/protocol-actions/core-contracts.test.ts](packages/paperclip-runner/src/protocol-actions/core-contracts.test.ts)
- [packages/paperclip-runner/src/protocol-actions/question-payload-schema.ts](packages/paperclip-runner/src/protocol-actions/question-payload-schema.ts)
- [packages/paperclip-runner/src/protocol-actions/set-task-monitor.ts](packages/paperclip-runner/src/protocol-actions/set-task-monitor.ts)
- [scripts/__tests__/vitest-worker-isolation.test.mjs](scripts/__tests__/vitest-worker-isolation.test.mjs)
- [scripts/benchmark-ci-work.mjs](scripts/benchmark-ci-work.mjs)
- [server/scripts/benchmark-assigned-mcp-tools-memory.ts](server/scripts/benchmark-assigned-mcp-tools-memory.ts)
- [server/src/__tests__/heartbeat-session-preparation.test.ts](server/src/__tests__/heartbeat-session-preparation.test.ts)
- [server/src/__tests__/project-workspace-provider.integration.test.ts](server/src/__tests__/project-workspace-provider.integration.test.ts)
- [server/src/middleware/runner-call-outcome.test.ts](server/src/middleware/runner-call-outcome.test.ts)
- [server/src/middleware/runner-call-outcome.ts](server/src/middleware/runner-call-outcome.ts)
- [server/src/services/issue-monitors.ts](server/src/services/issue-monitors.ts)
- [server/src/services/native-runtime/assigned-mcp-tools.test.ts](server/src/services/native-runtime/assigned-mcp-tools.test.ts)
- [server/src/services/native-runtime/assigned-mcp-tools.ts](server/src/services/native-runtime/assigned-mcp-tools.ts)
- [server/src/services/native-runtime/native-skill-test-scope.ts](server/src/services/native-runtime/native-skill-test-scope.ts)
- [server/src/services/native-runtime/paperclip-runner-tool-authority.test.ts](server/src/services/native-runtime/paperclip-runner-tool-authority.test.ts)
- [server/src/services/native-runtime/paperclip-runner-tool-authority.ts](server/src/services/native-runtime/paperclip-runner-tool-authority.ts)
- [server/src/services/native-runtime/runner-api-artifacts.integration.test.ts](server/src/services/native-runtime/runner-api-artifacts.integration.test.ts)
- [server/src/services/native-runtime/runner-api-catalog.ts](server/src/services/native-runtime/runner-api-catalog.ts)
- [server/src/services/native-runtime/runner-api-client.ts](server/src/services/native-runtime/runner-api-client.ts)
- [server/src/services/native-runtime/runner-api.integration.test.ts](server/src/services/native-runtime/runner-api.integration.test.ts)
- [server/src/services/native-runtime/runner-api.test.ts](server/src/services/native-runtime/runner-api.test.ts)
- [server/src/services/native-runtime/task-monitor.integration.test.ts](server/src/services/native-runtime/task-monitor.integration.test.ts)
- [server/src/services/project-workspace-provider.ts](server/src/services/project-workspace-provider.ts)
- [server/src/services/recovery-effect-receipts.ts](server/src/services/recovery-effect-receipts.ts)
- [server/src/vendor/paperclip-runner/index.ts](server/src/vendor/paperclip-runner/index.ts)
- [ui/src/components/ProjectProperties.concurrency.test.tsx](ui/src/components/ProjectProperties.concurrency.test.tsx)

</details>



## Purpose and Scope

This page explains the Paperclip Runner architecture, the Paperclip Runner Protocol (PRP), supervised runner processes (`paperclip-runnerd`), provider drivers (Codex, ACPX, OpenCode, Claude Managed, AWS AgentCore), and the strict authority boundary between local/remote agent execution and Paperclip's server. It details how the standalone runner package (`@paperclipai/paperclip-runner`) interacts with the control plane, how durable WebSocket transport and encrypted secure frames maintain communication across restarts, and how tasks remain governed by server-side status arbitration and tool authorities [packages/paperclip-runner/README.md:1-22](), [packages/paperclip-runner/src/control-plane/durable-prp-control-plane.ts:51-69]().

Sources: `packages/paperclip-runner/README.md`, `packages/paperclip-runner/src/control-plane/durable-prp-control-plane.ts`

---

## Mental Model: Execution and Process Boundary

Paperclip separates business workflow authority from agent execution mechanics. A task is a server-managed issue state with associated review and approval policies; a run is a supervised execution attempt managed by a standalone runner process [packages/paperclip-runner/README.md:10-22](). 

The runner stack is implemented with a Rust production binary (`paperclip-runnerd`) under `runner/` and a TypeScript control-plane reference, browser SDK, and conformance oracle under `packages/paperclip-runner/` [packages/paperclip-runner/README.md:10-15](). None of these standalone runtime components import Paperclip's server database, web UI, or main CLI directly; instead, they communicate through authenticated WebSocket transports and governed control-plane primitives [packages/paperclip-runner/README.md:16-22]().

### Natural-Language Space to Code Entity Space

```mermaid
flowchart LR
  TaskReq["UserTaskRequest"]
  Heartbeat["selectHeartbeatRuntime"]
  NativeExec["executeNativeSession"]
  Runnerd["paperclip-runnerd"]
  ControlPlane["DurablePrpControlPlane"]
  Finalizer["native-run-finalizer.ts"]
  ServerDecision["commitNativeStatusDecision"]

  TaskReq --> Heartbeat
  Heartbeat --> NativeExec
  NativeExec --> ControlPlane
  ControlPlane --> Runnerd
  Runnerd --> Finalizer
  Finalizer --> ServerDecision
```

Sources: `packages/paperclip-runner/README.md`, `server/src/services/native-runtime/native-session-executor.ts`, `server/src/services/native-runtime/native-run-finalizer.ts`

---

## Paperclip Runner Protocol (PRP) and Durable Transport

The Paperclip Runner Protocol (PRP) manages communication between the control plane and the supervised runner process. PRP v1 through v3 define authenticated secure frames, command journals, event streams, and checkpoint recovery [packages/paperclip-runner/src/control-plane/durable-prp-control-plane.ts:51-67]().

### Secure Frames and Transport Architecture

Durable recovery uses an RFC 6455 WebSocket carrier with mutually authenticated, encrypted session frames (`paperclip.runner.secure-frame.v1`) [packages/paperclip-runner/src/control-plane/durable-prp-control-plane.ts:51-56](), [packages/paperclip-runner/docs/durable-recovery.md:3-10](). Loopback position and WebSocket acceptance headers do not suffice for authority; frames are decrypted and validated against cryptographic check digests and connection lease records [packages/paperclip-runner/src/control-plane/durable-prp-control-plane.ts:146-170](), [packages/paperclip-runner/docs/durable-recovery.md:3-13]().

```mermaid
flowchart TD
  Runner["paperclip-runnerd"]
  SecureTransport["DurablePrpControlPlane"]
  CommandJournal["commandJournal"]
  EventStream["committedEvents"]
  SessionBackend["NativeSessionBackend"]

  Runner -->|"WebSocket Secure Frame"| SecureTransport
  SecureTransport -->|"Validate Lease & Epoch"| CommandJournal
  CommandJournal -->|"Dispatch Command"| SessionBackend
  SessionBackend -->|"Emit Event Batch"| EventStream
  EventStream -->|"Acknowledge (Ack Seq)"| Runner
```

Sources: `packages/paperclip-runner/src/control-plane/durable-prp-control-plane.ts`, `packages/paperclip-runner/docs/durable-recovery.md`

### Connection Leases and Renewal

The authenticated welcome advertises `connectionLeaseRenewalVersion: 1`. Runners issue `lease_renew` requests halfway through remaining lease intervals independently of provider output [packages/paperclip-runner/docs/durable-recovery.md:34-43](). The controller validates the lease identity and revocation epoch, persists an extended expiry, and replies with `lease_renewed` without blocking on event processing chains [packages/paperclip-runner/docs/durable-recovery.md:34-51]().

Sources: `packages/paperclip-runner/docs/durable-recovery.md`

---

## Provider Drivers, Admission, and Tool Authority

The runner supports multiple underlying provider drivers, including Codex (`CodexAppServerDriver`), ACPX (Agent Client Protocol proxy profiles), OpenCode, Claude Managed, and AWS AgentCore [packages/paperclip-runner/README.md:16-19](), [packages/paperclip-runner/src/live/runnerd-codex-transport.ts:59-61](), [packages/paperclip-runner/runner/crates/runner-core/src/acpx_provider_backend.rs:1-3]().

### Qualified Profiles and Admission

`acpx-profiles.json` and associated package manifests define package versions, command/profile digests, and required execution policies for Rust and TypeScript integration [packages/paperclip-runner/README.md:90-95](). When a runner starts, it undergoes candidate admission (`parseAcpxCandidateAdmission`, `bindAcpxCandidateAdmission`) to verify executable containment, package integrity, and credential bindings [packages/paperclip-runner/src/live/runnerd-codex-transport.ts:13-23]().

### Tool Authority and Semantic Call Execution

Server-side tool execution is governed by `paperclip-runner-tool-authority.ts`, which validates requested tool operations, checks project permissions, enforces sandbox path restrictions, and routes semantic tools through authorized MCP connections [server/src/services/native-runtime/paperclip-runner-tool-authority.ts:24-58]().

```mermaid
flowchart LR
  RunnerToolCall["SemanticToolCall"]
  ToolAuthority["paperclip-runner-tool-authority.ts"]
  PermissionCheck["assertAgentInteraction"]
  BudgetCheck["budgetServiceInTransaction"]
  Connector["executeConnectorTool"]
  ResultCapture["captureRunnerToolResult"]

  RunnerToolCall --> ToolAuthority
  ToolAuthority --> PermissionCheck
  PermissionCheck --> BudgetCheck
  BudgetCheck --> Connector
  Connector --> ResultCapture
```

Sources: `packages/paperclip-runner/README.md`, `packages/paperclip-runner/src/live/runnerd-codex-transport.ts`, `server/src/services/native-runtime/paperclip-runner-tool-authority.ts`

---

## Server Authority Boundary and State Arbitration

Execution is strictly separated from task ownership and business workflow authority [packages/paperclip-runner/README.md:26-47](). 

- **The Runner** executes prompts, handles tool calls within sandbox boundaries, and emits structured results (`PrpStructuredRunResult`) [packages/paperclip-runner/src/native-session-runtime.ts:43-47]().
- **The Server** receives execution outputs, runs native run finalization (`native-run-finalizer.ts`), arbitrates status evidence, and commits state transitions transactionally [server/src/services/native-runtime/native-run-finalizer.ts:53-65]().

A successful provider turn or tool output does not automatically complete an issue; task closure requires explicit server-side validation against completion criteria and policy constraints [packages/paperclip-runner/README.md:62-68]().

Sources: `packages/paperclip-runner/README.md`, `packages/paperclip-runner/src/native-session-runtime.ts`, `server/src/services/native-runtime/native-run-finalizer.ts`

---

## Recovery, Chaos, and Session Cleanup

When a runner process terminates abruptly or encounters network partition, the durable control plane leverages checkpoint snapshots and command journals to restore state without duplicate execution [packages/paperclip-runner/src/control-plane/durable-prp-control-plane.ts:110-137]().

### Session Cleanup Domains

The native session runtime manages cleanup isolation using `NativeSessionCleanupDomain` [packages/paperclip-runner/src/native-session-runtime.ts:80-94](). Unrecoverable closes or quarantined session cleanups block conflicting task assignments within the same company without locking unrelated issues [packages/paperclip-runner/src/native-session-runtime.ts:119-170]().

Sources: `packages/paperclip-runner/src/native-session-runtime.ts`, `packages/paperclip-runner/src/control-plane/durable-prp-control-plane.ts`

---

## Where to Change It & Investigation Map

| Subsystem Goal | Primary Source File | Key Functions / Classes | Relevant Tests |
|---|---|---|---|
| Configure Runner Control Plane & PRP Frames | `packages/paperclip-runner/src/control-plane/durable-prp-control-plane.ts` | `DurablePrpControlPlane`, `queueCommand` | `packages/paperclip-runner/src/control-plane/durable-prp-control-plane.test.ts` |
| Trace Codex / ACPX Transport & Admission | `packages/paperclip-runner/src/live/runnerd-codex-transport.ts` | `createCapabilityRunnerdCodexTransport`, `parseAcpxCandidateAdmission` | `packages/paperclip-runner/src/live/runnerd-codex-transport.test.ts` |
| Manage Native Session Execution & Recovery | `packages/paperclip-runner/src/native-session-runtime.ts` | `executeNativeSession`, `nativeSessionCleanupBlock` | `packages/paperclip-runner/src/native-session-runtime.test.ts` |
| Enforce Tool Authority & MCP Routing | `server/src/services/native-runtime/paperclip-runner-tool-authority.ts` | `executeRunnerApi`, `executeSkillLibraryTool` | `server/src/services/native-runtime/paperclip-runner-tool-authority.test.ts` |

Sources: `packages/paperclip-runner/src/control-plane/durable-prp-control-plane.ts`, `packages/paperclip-runner/src/live/runnerd-codex-transport.ts`, `packages/paperclip-runner/src/native-session-runtime.ts`, `server/src/services/native-runtime/paperclip-runner-tool-authority.ts`

---

# Page: Sessions, Context, and Live Events

# Sessions, Context, and Live Events

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/live-transcript-delivery.md](doc/live-transcript-delivery.md)
- [doc/plans/2026-10-22-hot-upgrade-qualification.md](doc/plans/2026-10-22-hot-upgrade-qualification.md)
- [doc/plans/2026-10-30-external-run-logs-and-provider-traces.md](doc/plans/2026-10-30-external-run-logs-and-provider-traces.md)
- [doc/run-evidence-storage.md](doc/run-evidence-storage.md)
- [packages/shared/src/agent-observability.ts](packages/shared/src/agent-observability.ts)
- [packages/shared/src/issue-activity-identity.test.ts](packages/shared/src/issue-activity-identity.test.ts)
- [packages/shared/src/issue-activity-identity.ts](packages/shared/src/issue-activity-identity.ts)
- [server/scripts/migrate-run-evidence.ts](server/scripts/migrate-run-evidence.ts)
- [server/scripts/qualify-native-log-recovery.ts](server/scripts/qualify-native-log-recovery.ts)
- [server/scripts/qualify-object-run-logs.ts](server/scripts/qualify-object-run-logs.ts)
- [server/src/__tests__/agent-conversations.test.ts](server/src/__tests__/agent-conversations.test.ts)
- [server/src/__tests__/agent-observability-status-guidance.test.ts](server/src/__tests__/agent-observability-status-guidance.test.ts)
- [server/src/__tests__/agent-observability.test.ts](server/src/__tests__/agent-observability.test.ts)
- [server/src/__tests__/ephemeral-migration.test.ts](server/src/__tests__/ephemeral-migration.test.ts)
- [server/src/__tests__/heartbeat-agent-session-message.test.ts](server/src/__tests__/heartbeat-agent-session-message.test.ts)
- [server/src/__tests__/heartbeat-ephemeral-queued-migration.test.ts](server/src/__tests__/heartbeat-ephemeral-queued-migration.test.ts)
- [server/src/__tests__/heartbeat-run-status-payload.test.ts](server/src/__tests__/heartbeat-run-status-payload.test.ts)
- [server/src/__tests__/heartbeat-task-context.test.ts](server/src/__tests__/heartbeat-task-context.test.ts)
- [server/src/__tests__/helpers/observer-replay-report.ts](server/src/__tests__/helpers/observer-replay-report.ts)
- [server/src/__tests__/idle-accounting-work.test.ts](server/src/__tests__/idle-accounting-work.test.ts)
- [server/src/__tests__/live-events-run-read.test.ts](server/src/__tests__/live-events-run-read.test.ts)
- [server/src/__tests__/live-events-toast.test.ts](server/src/__tests__/live-events-toast.test.ts)
- [server/src/__tests__/live-events-ws.test.ts](server/src/__tests__/live-events-ws.test.ts)
- [server/src/__tests__/native-observer-replay.test.ts](server/src/__tests__/native-observer-replay.test.ts)
- [server/src/__tests__/plugin-agent-sessions.test.ts](server/src/__tests__/plugin-agent-sessions.test.ts)
- [server/src/maintenance/ephemeral-migration-data.ts](server/src/maintenance/ephemeral-migration-data.ts)
- [server/src/realtime/live-event-delivery.cost.test.ts](server/src/realtime/live-event-delivery.cost.test.ts)
- [server/src/realtime/live-event-delivery.test.ts](server/src/realtime/live-event-delivery.test.ts)
- [server/src/realtime/live-event-delivery.ts](server/src/realtime/live-event-delivery.ts)
- [server/src/realtime/live-events-ws.ts](server/src/realtime/live-events-ws.ts)
- [server/src/routes/agent-observability.ts](server/src/routes/agent-observability.ts)
- [server/src/services/agent-conversations.ts](server/src/services/agent-conversations.ts)
- [server/src/services/heartbeat-run-status-payload.ts](server/src/services/heartbeat-run-status-payload.ts)
- [server/src/services/heartbeat/__tests__/object-log-fixture.ts](server/src/services/heartbeat/__tests__/object-log-fixture.ts)
- [server/src/services/heartbeat/task-context.ts](server/src/services/heartbeat/task-context.ts)
- [server/src/services/heartbeat/task-markdown.test.ts](server/src/services/heartbeat/task-markdown.test.ts)
- [server/src/services/heartbeat/task-markdown.ts](server/src/services/heartbeat/task-markdown.ts)
- [server/src/services/live-run-event-redaction.ts](server/src/services/live-run-event-redaction.ts)
- [server/src/services/native-log-archive.integration.test.ts](server/src/services/native-log-archive.integration.test.ts)
- [server/src/services/native-runtime/native-log-archive-source.ts](server/src/services/native-runtime/native-log-archive-source.ts)
- [server/src/services/native-runtime/native-run-log-recovery.ts](server/src/services/native-runtime/native-run-log-recovery.ts)
- [server/src/services/native-runtime/native-session-diagnostics.test.ts](server/src/services/native-runtime/native-session-diagnostics.test.ts)
- [server/src/services/native-runtime/native-session-diagnostics.ts](server/src/services/native-runtime/native-session-diagnostics.ts)
- [server/src/services/object-byte-journal.test.ts](server/src/services/object-byte-journal.test.ts)
- [server/src/services/object-byte-journal.ts](server/src/services/object-byte-journal.ts)
- [server/src/services/object-run-log-store-tail-read.test.ts](server/src/services/object-run-log-store-tail-read.test.ts)
- [server/src/services/object-run-log-store.test.ts](server/src/services/object-run-log-store.test.ts)
- [server/src/services/object-run-log-store.ts](server/src/services/object-run-log-store.ts)
- [server/src/services/offline-migration-execution.ts](server/src/services/offline-migration-execution.ts)
- [server/src/services/offline-workspace-operation-reconciliation.test.ts](server/src/services/offline-workspace-operation-reconciliation.test.ts)
- [server/src/services/offline-workspace-operation-reconciliation.ts](server/src/services/offline-workspace-operation-reconciliation.ts)
- [server/src/services/provider-trace-object-store.test.ts](server/src/services/provider-trace-object-store.test.ts)
- [server/src/services/provider-trace-object-store.ts](server/src/services/provider-trace-object-store.ts)
- [server/src/services/provider-trace-store.ts](server/src/services/provider-trace-store.ts)
- [server/src/services/run-evidence-migration.integration.test.ts](server/src/services/run-evidence-migration.integration.test.ts)
- [server/src/services/run-evidence-migration.ts](server/src/services/run-evidence-migration.ts)
- [server/src/services/run-log-store.test.ts](server/src/services/run-log-store.test.ts)
- [server/src/services/run-log-store.ts](server/src/services/run-log-store.ts)
- [server/src/services/workspace-operation-log-store.ts](server/src/services/workspace-operation-log-store.ts)
- [ui/src/context/LiveUpdatesProvider.mention-pool.test.ts](ui/src/context/LiveUpdatesProvider.mention-pool.test.ts)
- [ui/src/context/LiveUpdatesProvider.test.ts](ui/src/context/LiveUpdatesProvider.test.ts)
- [ui/src/context/LiveUpdatesProvider.tsx](ui/src/context/LiveUpdatesProvider.tsx)

</details>



This page explains the architecture and implementation details tracing *context* into agent turns and execution events, and flowing these live events back into persistent records and the board transcript UI. This cycle of context propagation is critical to enable real-time collaborative execution workflows, reactive UI updates, and durable audit trails in Paperclip.

---

## 4.3.1 Overview and Problem Statement

Agent runtime sessions generate incremental execution outputs and context during task processing. These ephemeral events must be:

- Correlated to persisted entities (sessions, runs, issues)
- Propagated live to the UI for immediate operator feedback
- Applied to the board transcript and state for durable history and navigation

This subsystem owns the bridging logic from live agent turn execution contexts and events (from adapters and runners) into persisted run state and issue transcripts. It also processes live event streams into UI updates and query cache invalidations [ui/src/context/LiveUpdatesProvider.tsx:1]().

Without this flow, agents and operators lose synchronization between live work and stored state, limiting interactivity and auditability.

Sources:
- `server/src/services/heartbeat.ts`
- `ui/src/context/LiveUpdatesProvider.tsx`

---

## 4.3.2 System Boundaries and Ownership

**Subsystem Ownership:**

- **Heartbeat Service** (`server/src/services/heartbeat.ts`): Orchestrates the entire lifecycle of a run, including preparing sessions, contexts, and handling execution events. It is the central point for managing run state and persisting events.
- **Task Context Preparation** (`server/src/services/heartbeat/task-context.ts`): Assembles markdown summaries, wake comments, timezones, and directives like `AGENT_CHAT_DIRECTIVE` [server/src/services/agent-conversations.ts:93]() into the agent turn payload.
- **Run Log Store** (`server/src/services/run-log-store.ts`): Manages writing execution logs with transparent durability or local file fallbacks.
- **Live Updates Provider** (`ui/src/context/LiveUpdatesProvider.tsx`): Manages WebSocket subscriptions for company live events and dispatches cache invalidations.

**Input Spaces:**

- Agent execution stdout/stderr and run events (tool calls, results, activity signals) from adapters and runners.
- Wakeup requests (`agentWakeupRequests` table) that trigger new runs or continuations [server/src/services/agent-conversations.ts:17]().
- Persisted session data (`agentTaskSessions` table) for resuming previous work [server/src/services/agent-conversations.ts:16]().

**Output Spaces:**

- Persisted run events and run state (`heartbeatRuns` table) [server/src/services/agent-conversations.ts:18]().
- Updates to issue status and comments (`issues`, `issueComments` tables) [server/src/services/agent-conversations.ts:19]().
- WebSocket events broadcasting progress to connected dashboard clients [ui/src/context/LiveUpdatesProvider.tsx:92]().

Sources:
- `server/src/services/heartbeat.ts`
- `server/src/services/heartbeat/task-context.ts`
- `server/src/services/run-log-store.ts`
- `ui/src/context/LiveUpdatesProvider.tsx`

---

## 4.3.3 Data Flow and Trace Example

We illustrate the trace of context and events for a single agent turn from execution through live event handling into persisted and UI state.

```mermaid
sequenceDiagram
  participant Wakeup as "agentWakeupRequests"
  participant Heartbeat as "server/src/services/heartbeat.ts"
  participant TaskContext as "prepareHeartbeatTaskContext()"
  participant RunLogStore as "server/src/services/run-log-store.ts"
  participant WebSocketServer as "server/src/realtime/live-events-ws.ts"
  participant UIProvider as "ui/src/context/LiveUpdatesProvider.tsx"

  Wakeup->>Heartbeat: "Trigger heartbeat run"
  Heartbeat->>TaskContext: "Assemble markdown & context"
  TaskContext-->>Heartbeat: "Task prompt ready"
  Heartbeat->>RunLogStore: "begin() and append() chunks"
  RunLogStore-->>Heartbeat: "Log bytes committed"
  Heartbeat->>WebSocketServer: "Publish live event"
  WebSocketServer->>UIProvider: "WebSocket event message"
  UIProvider->>UIProvider: "Invalidate React Query cache"
```

1.  **Wakeup Request**: An `agentWakeupRequests` entry triggers the `Heartbeat` service execution workflow.
2.  **Task Context Preparation**: `prepareHeartbeatTaskContext` [server/src/services/heartbeat/task-context.ts:53]() gathers issue definitions, ancestors, and comments, feeding them into `buildPaperclipTaskMarkdown` [server/src/services/heartbeat/task-markdown.ts:8]().
3.  **Run Log Storage**: As execution progresses, logs are appended via `createDurableRunLogStore` [server/src/services/run-log-store.ts:146]() ensuring persistence across restarts.
4.  **Live Broadcasting**: Events are published over websockets (`server/src/realtime/live-events-ws.ts`) [server/src/realtime/live-events-ws.ts:1]() to connected client browsers.
5.  **UI Invalidation**: `LiveUpdatesProvider` [ui/src/context/LiveUpdatesProvider.tsx:135]() intercepts company events and triggers query cache invalidations.

Sources:
- `server/src/services/heartbeat.ts`
- `server/src/services/heartbeat/task-context.ts`
- `server/src/services/run-log-store.ts`
- `server/src/realtime/live-events-ws.ts`
- `ui/src/context/LiveUpdatesProvider.tsx`

---

## 4.3.4 Core Components and Key Classes/Functions

### Task Context Assembly (`server/src/services/heartbeat/task-context.ts`)

- **`prepareHeartbeatTaskContext`**: [server/src/services/heartbeat/task-context.ts:53]() Rebuilds prompt fields on the run's context, resolving token scopes, continuation summaries, and wake comments securely based on trust presets.
- **`buildPaperclipTaskMarkdown`**: [server/src/services/heartbeat/task-markdown.ts:8]() Constructs the primary task context markdown containing directives like `AGENT_CHAT_DIRECTIVE` [server/src/services/agent-conversations.ts:93]() and task URLs.

### Durable Run Logging (`server/src/services/run-log-store.ts`)

- **`createDurableRunLogStore`**: [server/src/services/run-log-store.ts:146]() Provides an implementation with transparent durability. Writes locally for fast I/O while backing up to S3-compatible object storage either on finalize or via throttle intervals (`inflightMirrorMs`) [server/src/services/run-log-store.ts:150]().
- **`RunLogStore` interface**: [server/src/services/run-log-store.ts:71]() Defines contract methods: `begin`, `append`, `flush`, `finalize`, and `read`.

### Live Updates

---

# Page: Workspaces, Environments, and Sandboxes

# Workspaces, Environments, and Sandboxes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/plans/2026-10-15-runner-startup-latency.md](doc/plans/2026-10-15-runner-startup-latency.md)
- [doc/recoverable-disk-cleanup.md](doc/recoverable-disk-cleanup.md)
- [packages/db/src/migrations/0376_clear_committed_native_recovery_state.sql](packages/db/src/migrations/0376_clear_committed_native_recovery_state.sql)
- [packages/plugins/sandbox-providers/SANDBOX-REQUIREMENTS.md](packages/plugins/sandbox-providers/SANDBOX-REQUIREMENTS.md)
- [packages/plugins/sandbox-providers/cloudflare/bridge-template/src/exec.test.ts](packages/plugins/sandbox-providers/cloudflare/bridge-template/src/exec.test.ts)
- [packages/plugins/sandbox-providers/cloudflare/bridge-template/src/exec.ts](packages/plugins/sandbox-providers/cloudflare/bridge-template/src/exec.ts)
- [packages/plugins/sandbox-providers/daytona/README.md](packages/plugins/sandbox-providers/daytona/README.md)
- [packages/plugins/sandbox-providers/daytona/src/file-sync.test.ts](packages/plugins/sandbox-providers/daytona/src/file-sync.test.ts)
- [packages/plugins/sandbox-providers/daytona/src/file-sync.ts](packages/plugins/sandbox-providers/daytona/src/file-sync.ts)
- [packages/plugins/sandbox-providers/daytona/src/manifest.ts](packages/plugins/sandbox-providers/daytona/src/manifest.ts)
- [packages/plugins/sandbox-providers/daytona/src/plugin.test.ts](packages/plugins/sandbox-providers/daytona/src/plugin.test.ts)
- [packages/plugins/sandbox-providers/daytona/src/plugin.ts](packages/plugins/sandbox-providers/daytona/src/plugin.ts)
- [packages/plugins/sandbox-providers/daytona/src/session-command-completion.test.ts](packages/plugins/sandbox-providers/daytona/src/session-command-completion.test.ts)
- [packages/plugins/sandbox-providers/daytona/src/session-stream-exit.ts](packages/plugins/sandbox-providers/daytona/src/session-stream-exit.ts)
- [packages/plugins/sdk/src/define-plugin.ts](packages/plugins/sdk/src/define-plugin.ts)
- [packages/plugins/sdk/src/host-client-factory.ts](packages/plugins/sdk/src/host-client-factory.ts)
- [packages/plugins/sdk/src/index.ts](packages/plugins/sdk/src/index.ts)
- [packages/plugins/sdk/src/protocol.ts](packages/plugins/sdk/src/protocol.ts)
- [packages/plugins/sdk/src/testing.ts](packages/plugins/sdk/src/testing.ts)
- [packages/plugins/sdk/src/types.ts](packages/plugins/sdk/src/types.ts)
- [packages/plugins/sdk/src/worker-rpc-host.ts](packages/plugins/sdk/src/worker-rpc-host.ts)
- [packages/plugins/sdk/tests/host-client-factory.test.ts](packages/plugins/sdk/tests/host-client-factory.test.ts)
- [packages/plugins/sdk/tests/worker-rpc-host.test.ts](packages/plugins/sdk/tests/worker-rpc-host.test.ts)
- [packages/shared/src/validators/execution-workspace.ts](packages/shared/src/validators/execution-workspace.ts)
- [packages/shared/src/validators/task-workspace.ts](packages/shared/src/validators/task-workspace.ts)
- [server/src/__tests__/environment-runtime.test.ts](server/src/__tests__/environment-runtime.test.ts)
- [server/src/__tests__/execution-workspaces-routes.test.ts](server/src/__tests__/execution-workspaces-routes.test.ts)
- [server/src/__tests__/execution-workspaces-service.test.ts](server/src/__tests__/execution-workspaces-service.test.ts)
- [server/src/__tests__/git-mount-boundary.test.ts](server/src/__tests__/git-mount-boundary.test.ts)
- [server/src/__tests__/git-workspace-expiration-eligibility.test.ts](server/src/__tests__/git-workspace-expiration-eligibility.test.ts)
- [server/src/__tests__/git-workspace-expiration.test.ts](server/src/__tests__/git-workspace-expiration.test.ts)
- [server/src/__tests__/heartbeat-workspace-session.test.ts](server/src/__tests__/heartbeat-workspace-session.test.ts)
- [server/src/__tests__/local-service-supervisor.test.ts](server/src/__tests__/local-service-supervisor.test.ts)
- [server/src/__tests__/native-interaction-bridge.test.ts](server/src/__tests__/native-interaction-bridge.test.ts)
- [server/src/__tests__/plugin-host-services-span.test.ts](server/src/__tests__/plugin-host-services-span.test.ts)
- [server/src/__tests__/plugin-orchestration-apis.test.ts](server/src/__tests__/plugin-orchestration-apis.test.ts)
- [server/src/__tests__/plugin-sdk-testing.test.ts](server/src/__tests__/plugin-sdk-testing.test.ts)
- [server/src/__tests__/workspace-runtime.test.ts](server/src/__tests__/workspace-runtime.test.ts)
- [server/src/config.ts](server/src/config.ts)
- [server/src/routes/execution-workspaces.ts](server/src/routes/execution-workspaces.ts)
- [server/src/services/environment-runtime.ts](server/src/services/environment-runtime.ts)
- [server/src/services/execution-workspaces.ts](server/src/services/execution-workspaces.ts)
- [server/src/services/git-mount-boundary-message.ts](server/src/services/git-mount-boundary-message.ts)
- [server/src/services/git-restore-point-storage.ts](server/src/services/git-restore-point-storage.ts)
- [server/src/services/git-workspace-contents.ts](server/src/services/git-workspace-contents.ts)
- [server/src/services/git-workspace-expiration.ts](server/src/services/git-workspace-expiration.ts)
- [server/src/services/git-workspace-restoration.ts](server/src/services/git-workspace-restoration.ts)
- [server/src/services/heartbeat/workspaces.ts](server/src/services/heartbeat/workspaces.ts)
- [server/src/services/local-service-supervisor.ts](server/src/services/local-service-supervisor.ts)
- [server/src/services/managed-repository-checkout.ts](server/src/services/managed-repository-checkout.ts)
- [server/src/services/native-runtime/native-finalization-recovery-state.test.ts](server/src/services/native-runtime/native-finalization-recovery-state.test.ts)
- [server/src/services/native-runtime/provider-pack-extraction.ts](server/src/services/native-runtime/provider-pack-extraction.ts)
- [server/src/services/plugin-host-services.ts](server/src/services/plugin-host-services.ts)
- [server/src/services/remote-workspace-archive-worker.test.ts](server/src/services/remote-workspace-archive-worker.test.ts)
- [server/src/services/remote-workspace-snapshot-archive-environments.test.ts](server/src/services/remote-workspace-snapshot-archive-environments.test.ts)
- [server/src/services/remote-workspace-snapshot-archive.test.ts](server/src/services/remote-workspace-snapshot-archive.test.ts)
- [server/src/services/remote-workspace-snapshot-archive.ts](server/src/services/remote-workspace-snapshot-archive.ts)
- [server/src/services/remote-workspace-transport.test.ts](server/src/services/remote-workspace-transport.test.ts)
- [server/src/services/remote-workspace-transport.ts](server/src/services/remote-workspace-transport.ts)
- [server/src/services/remote-workspaces.integration.test.ts](server/src/services/remote-workspaces.integration.test.ts)
- [server/src/services/remote-workspaces.ts](server/src/services/remote-workspaces.ts)
- [server/src/services/workspace-runtime.ts](server/src/services/workspace-runtime.ts)
- [ui/src/api/execution-workspaces.test.ts](ui/src/api/execution-workspaces.test.ts)
- [ui/src/api/execution-workspaces.ts](ui/src/api/execution-workspaces.ts)
- [ui/src/components/ExecutionWorkspaceCloseDialog.tsx](ui/src/components/ExecutionWorkspaceCloseDialog.tsx)
- [ui/src/pages/ExecutionWorkspaceDetail.tsx](ui/src/pages/ExecutionWorkspaceDetail.tsx)
- [ui/src/pages/ProjectWorkspaceDetail.tsx](ui/src/pages/ProjectWorkspaceDetail.tsx)

</details>



This page explains how a Paperclip project repository transforms into a live execution workspace. It details the interplay between managed runtime services running alongside, and an authorized environment that may be local or remote — referred to as a sandbox. This orchestrated setup enables isolated, reproducible, and policy-controlled code execution anchored to project state and user context.

---

## 1. Problem and Mental Model

Projects in Paperclip start as source code repositories tied to project workspaces. To execute tasks or runs, these repositories must become mutable, observable execution environments. Paperclip supports this by:

-   **Workspaces**: Representing the filesystem root checked out for execution, often a Git worktree of a project repo [server/src/services/workspace-runtime.ts:1]() [server/src/services/execution-workspaces.ts:50]().
-   **Environments**: The runtime context where code executes. This is a local shell, VM, container, or remote sandboxed environment managed by plugins [server/src/services/environment-runtime.ts:1]() [packages/plugins/sandbox-providers/daytona/src/plugin.ts:1]().
-   **Sandboxes**: Specialized remote environments dynamically provisioned and controlled by Paperclip’s environment runtime system and sandbox providers.

Each execution workspace has a related **runtime** managing supporting services like dev servers or language runtimes. Together, these systems form an isolated, credentialed, version-controlled setup for reproducible code execution.

Sources:
* `server/src/services/workspace-runtime.ts:1-63`
* `server/src/services/environment-runtime.ts:1-125`
* `server/src/services/execution-workspaces.ts:33-85`

---

## 2. How a Project Repository Becomes an Execution Workspace

At runtime, Paperclip realizes a workspace from a project’s Git repository via `realizeExecutionWorkspace`:

1.  **Workspace Realization**
    *   Anchors to a **project primary workspace** or a git worktree tied to a task or agent session [server/src/services/workspace-runtime.ts:43]() [server/src/services/execution-workspaces.ts:33]().
    *   Establishes a unique local checkout directory path (`cwd`) for the workspace, supporting isolation and lifespan control [server/src/services/workspace-runtime.ts:62]().
    *   Runs provisioning scripts to bootstrap configuration like `.paperclip/config.json` and `.env` [server/src/__tests__/workspace-runtime.test.ts:166]().
    *   Performs health checks to ensure base CLI and dependencies are resolvable inside the execution root.

2.  **Runtime Services**
    *   Instantiates managed runtime services per workspace configuration, e.g., dev servers, language servers [server/src/services/workspace-runtime.ts:40]().
    *   Allocates network ports and controls their publication or exposure for dev previews or pipeline execution [server/src/services/workspace-runtime.ts:108]().
    *   Tracks and reconciles persisted runtime service state in the database for fault recovery and concurrency control via `workspaceRuntimeServices` [server/src/__tests__/workspace-runtime.test.ts:26]().

3.  **Environment Authorization and Usage**
    *   Associates a selected **Sandbox Environment** which may be a local shell or a plugin-driven remote environment like Daytona [packages/plugins/sandbox-providers/daytona/src/plugin.ts:1]().
    *   Acquires a lease on the environment, ensuring credentials and permissions are validated [server/src/services/environment-runtime.ts:96]().
    *   Streams commands and execution logs into the environment through capabilities exposed by the sandbox provider plugin [packages/plugins/sandbox-providers/daytona/src/plugin.ts:29]().
    *   Coordinates environment lifecycle (start, stop, recycle) and captures metrics on readiness and live connectivity.

4.  **Execution Isolation and Cooperation**
    *   The workspace plus environment define the execution boundary for runs spawned by the Paperclip control plane.
    *   All artifact and state mutations are auditable and tied back to specific runs and organizational identities.
    *   Multiple runtime services and provisions can coexist and coordinate via Paperclip’s control APIs.

Sources:
* `server/src/services/workspace-runtime.ts:35-63`
* `server/src/services/execution-workspaces.ts:62-85`
* `server/src/__tests__/workspace-runtime.test.ts:17-27`
* `server/src/services/environment-runtime.ts:96-104`

---

### Key Types and Interfaces

```ts
// Incoming workspace realization input (project checkout and optional extras)
export interface ExecutionWorkspaceInput {
  baseCwd: string;                // Local file path root for checkout
  source: "project_primary" | "task_session" | "agent_home";
  projectId: string | null;
  workspaceId: string | null;
  repoUrl: string | null;
  repoRef: string | null;
  additionalWorkspaces?: ExecutionWorkspaceAdditionalInput[];
}

// Result of workspace realization with checkout and state
export interface RealizedExecutionWorkspace extends ExecutionWorkspaceInput {
  strategy: "project_primary" | "git_worktree";
  cwd: string;                   // Absolute local path for execution root
  branchName: string | null;
  worktreePath: string | null;
  warnings: string[];
  created: boolean;              // True if a fresh checkout was created
}
```

-   The workspace path is typically a unique worktree directory within or alongside a project repo checkout.
-   Metadata flags encode if the branch is runtime-owned or user-created, enabling safe concurrent use.
-   Functions like `buildEffectiveRunWorkspaceConfigMetadata` and `resolveExecutionWorkspaceConfigFreshness` manage workspace configuration and freshness [server/src/__tests__/heartbeat-workspace-session.test.ts:12-35]().

Sources:
* `server/src/services/workspace-runtime.ts:62-148`
* `server/src/__tests__/heartbeat-workspace-session.test.ts:12-35`

---

## 3. Workspace Realization and Provisioning Flow

The provisioning of a workspace (and its environment) occurs through a series of layered services:

-   **`executionWorkspaceService`** owns workspace state, config, and persistence [server/src/services/execution-workspaces.ts:40]().
-   **`workspaceRuntimeService`** manages associated runtime services and their lifecycle [server/src/services/workspace-runtime.ts:43]().
-   The provisioning scripts bootstrap the checkout with Paperclip-specific config and health verification.
-   The `realizeExecutionWorkspace` function [server/src/services/workspace-runtime.ts:43]() orchestrates the workspace preparation.

The provisioning flow:

```mermaid
sequenceDiagram
  participant Controller as "Controller"
  participant RealizeWS as "realizeExecutionWorkspace()"
  participant ExecWS as "executionWorkspaceService"
  participant RuntimeWS as "workspaceRuntimeService"
  participant LocalFS as "Local File System"
  participant Environment as "Sandbox Environment"

  Controller->>RealizeWS: "request realization with repoUrl, branch, projectId"
  RealizeWS->>ExecWS: "resolve workspace details"
  ExecWS->>LocalFS: "verify or clone repo, checkout branch"
  LocalFS-->>ExecWS: "workspace path (cwd)"
  ExecWS->>LocalFS: "run provision script to setup .paperclip config"
  RealizeWS->>RuntimeWS: "reconcile runtime services from workspace config"
  RuntimeWS->>Environment: "acquire environment lease (local shell or remote sandbox)"
  Environment-->>RuntimeWS: "provide connectivity, port info"
  RuntimeWS-->>RealizeWS: "runtime service status and exposure info"
  RealizeWS-->>Controller: "realized workspace details (cwd, branch, env info, warnings)"
```

-   Workspace realization guarantees that the workspace is ready to run with correct git state and environment context.
-   Sandbox environment leases are acquired according to configured environment ID or policies, supporting remote or local runtime boundaries.
-   Runtime services are launched or resumed automatically and monitored for liveness [server/src/services/workspace-runtime.ts:58]().

Sources:
* `server/src/services/workspace-runtime.ts:43-63`
* `server/src/services/execution-workspaces.ts:40-80`

---

## 4. Runtime Services for Workspaces

### Role and Data Flow

-   **Runtime Services** represent auxiliary services tightly coupled to a workspace, such as language servers, hot module reload servers, or command APIs.
-   They are **persisted** in the `workspaceRuntimeServices` table and tracked by `workspaceRuntimeService` [server/src/__tests__/workspace-runtime.test.ts:26]().
-   Runtime state desires are reconciled continuously via `buildWorkspaceRuntimeDesiredStatePatch` and `reconcilePersistedRuntimeServicesOnStartup` [server/src/services/workspace-runtime.ts:35]().
-   Ports are allocated with collision checks and may be **exposed** through loopback or reverse proxies with public URLs [server/src/services/workspace-runtime.ts:108]().
-   When a run completes, runtime services may be released or restarted via `releaseRuntimeServicesForRun` [server/src/services/workspace-runtime.ts:45]().

```mermaid
graph TB
  WS["ExecutionWorkspace"]
  RTS["workspaceRuntimeServices"]
  ENV["EnvironmentLease"]
  LN["LocalNetworkPorts"]
  PUB["PublicURLProxy"]

  WS --> RTS
  RTS --> LN
  RTS -->|binds port| PUB
  ENV --> RTS
```

---

### Key Functions and Reflections

-   `realizeExecutionWorkspace()` [server/src/services/workspace-runtime.ts:43]()
    Realizes the execution workspace and checkout structure.
-   `startRuntimeServicesForWorkspaceControl()` [server/src/services/workspace-runtime.ts:58]()
    Starts the prepared runtime services for control operations.
-   `releaseRuntimeServicesForRun()` [server/src/services/workspace-runtime.ts:45]()
    Releases runtime resources associated with a completed execution run.

Sources:
* `server/src/services/workspace-runtime.ts:35-63`
* `server/src/__tests__/workspace-runtime.test.ts:26-30`

---

## 5. Authorized Local or Remote Environments (Sandboxes)

### Environment Leasing and Management

-   Environments are managed by the **environment runtime service** (`environmentRuntimeService`) which orchestrates leases on local shells or remote sandboxes [server/src/__tests__/environment-runtime.test.ts:48]().
-   Paperclip supports **sandbox providers** implemented as plugins, e.g., the **Daytona sandbox provider** plugin (`daytona`), which performs remote container provisioning and lifecycle [packages/plugins/sandbox-providers/daytona/src/plugin.ts:32]().
-   Environment leases are durable (`environmentLeases` table) and grant authorization to run commands, sync files, and allocate resources [server/src/__tests__/environment-runtime.test.ts:30]().
-   Capabilities such as duplex streams, session management, incremental output streaming, and concurrent sync are negotiated via `resolveDeclaredSandboxCapabilities` [server/src/services/environment-runtime.ts:57]().

---

### Daytona Plugin Example

-   The Daytona sandbox provider plugin interacts with the Daytona cloud API to create containers/sandboxes [packages/plugins/sandbox-providers/daytona/src/plugin.ts:3]().
-   It supports reusable leases allowing sandbox start/stop without destruction [packages/plugins/sandbox-providers/daytona/src/plugin.test.ts:51]().
-   Implements lifecycle hooks such as `onEnvironmentInspectLease` and `onEnvironmentAcquireLease` [packages/plugins/sandbox-providers/daytona/src/plugin.test.ts:53]().

```mermaid
graph TB
  PE["environmentRuntimeService"]
  DP["DaytonaPlugin"]
  DS["DaytonaSDK"]
  SP["ManagedContainerSandbox"]

  PE -->|requests lease and exec| DP
  DP -->|calls Daytona API| DS
  DS -->|provisions/controls sandbox| SP
  SP -->|status, output streaming| DP
  DP -->|lease handle, session streams| PE
```

-   Leasing involves caching sandbox handles and recovering from failures.

Sources:
* `server/src/services/environment-runtime.ts:48-105`
* `packages/plugins/sandbox-providers/daytona/src/plugin.ts:3-55`
* `packages/plugins/sandbox-providers/daytona/src/plugin.test.ts:51-70`

---

## 6. Bridging Natural Language to Code Entities

The control plane transitions user-facing workspace concepts into internal runtime and environment abstractions.

### Diagram 1: Workspace Realization Anchor Points and Code Entities

```mermaid
graph LR
  UI_User["NaturalLanguage: User requests workspace"]
  realizeExecutionWorkspace["Code: realizeExecutionWorkspace()"]
  buildWorkspaceRuntimeDesiredStatePatch["Code: buildWorkspaceRuntimeDesiredStatePatch()"]
  environmentRuntimeService["Code: environmentRuntimeService"]
  executionWorkspaces["Persistence: executionWorkspaces"]
  Plugin_Daytona["Plugin: Daytona plugin"]

  UI_User -->|Creates/asks for workspace| realizeExecutionWorkspace
  realizeExecutionWorkspace -->|Persists record| executionWorkspaces
  realizeExecutionWorkspace -->|Configures runtime services| buildWorkspaceRuntimeDesiredStatePatch
  buildWorkspaceRuntimeDesiredStatePatch -->|Allocates environment| environmentRuntimeService
  environmentRuntimeService -->|Delegates provisioning| Plugin_Daytona
```
Sources:
* `server/src/services/workspace-runtime.ts:35-43`
* `server/src/services/environment-runtime.ts:48`
* `packages/plugins/sandbox-providers/daytona/src/plugin.ts:32`

### Diagram 2: Environment Leasing and Runtime Service Integration

```mermaid
graph TB
  environmentRuntimeService["environmentRuntimeService"]
  acquireSandboxProviderLease["acquireSandboxProviderLease()"]
  environmentLeases["Persistence: environmentLeases"]
  Plugin_SDK["PluginSDK: sandbox-provider"]
  DaytonaSDK["DaytonaSDK: Daytona"]
  SandboxContainer["SandboxInstance: Container"]

  environmentRuntimeService --> acquireSandboxProviderLease
  acquireSandboxProviderLease --> environmentLeases
  acquireSandboxProviderLease --> Plugin_SDK
  Plugin_SDK --> DaytonaSDK
  DaytonaSDK --> SandboxContainer

  environmentRuntimeService -->|Exec commands| SandboxContainer
```
Sources:
* `server/src/services/environment-runtime.ts:48-104`
* `packages/plugins/sandbox-providers/daytona/src/plugin.ts:3`

---

## 7. Where to Change It

| Responsibility | Source Files/Functions | Tests/Fixtures |
| --- | --- | --- |
| Workspace realization state machine | `server/src/services/workspace-runtime.ts` (`realizeExecutionWorkspace`) | `server/src/__tests__/workspace-runtime.test.ts` |
| Runtime services lifecycle management | `server/src/services/workspace-runtime.ts` (`startRuntimeServicesForWorkspaceControl`) | `server/src/__tests__/workspace-runtime.test.ts` |
| Environment runtime and leasing | `server/src/services/environment-runtime.ts` (`environmentRuntimeService`) | `server/src/__tests__/environment-runtime.test.ts` |
| Daytona Sandbox plugin integration | `packages/plugins/sandbox-providers/daytona/src/plugin.ts` | `packages/plugins/sandbox-providers/daytona/src/plugin.test.ts` |
| Workspace service persistence | `server/src/services/execution-workspaces.ts` (`executionWorkspaceService`) | `server/src/__tests__/execution-workspaces-service.test.ts` |

Sources:
* `server/src/services/workspace-runtime.ts:35-63`
* `server/src/services/environment-runtime.ts:48-105`
* `server/src/services/execution-workspaces.ts:33-85`
* `server/src/__tests__/workspace-runtime.test.ts:1-75`
* `server/src/__tests__/environment-runtime.test.ts:30-65`
* `packages/plugins/sandbox-providers/daytona/src/plugin.ts:32-55`

---

## 8. Practical Investigations and Debugging Tips

-   Start with the `executionWorkspaces` database table record to verify branch and checkout state [server/src/__tests__/workspace-runtime.test.ts:19]().
-   Check the `workspaceRuntimeServices` table for runtime service health and port assignments [server/src/__tests__/workspace-runtime.test.ts:26]().
-   Inspect local service supervisor registry records via `findAdoptableLocalService` to trace spawned background worker processes [server/src/services/workspace-runtime.ts:68]().
-   Verify the assigned `EnvironmentLease` status in `environmentLeases` to diagnose sandbox availability or permission issues [server/src/__tests__/environment-runtime.test.ts:30]().
-   For plugin-backed sandboxes like Daytona, inspect lease metadata and plugin execution logs.
-   Use OpenTelemetry spans in runtime, environment, and plugin service layers to correlate failures.

Sources:
* `server/src/__tests__/workspace-runtime.test.ts:19-27`
* `server/src/services/workspace-runtime.ts:68-79`
* `server/src/__tests__/environment-runtime.test.ts:30-50`

---

# Summary

-   Paperclip transforms code repositories into **Execution Workspaces** via managed checkout directories and Git worktrees [server/src/services/workspace-runtime.ts:1]().
-   These run **Runtime Services**, managing ports and exposing proxies and APIs relevant to the project [server/src/services/workspace-runtime.ts:35]().
-   Workspaces are anchored by an **Environment** — a sandboxed runtime session, leased and authorized via plugin-backed environment providers [server/src/services/environment-runtime.ts:1]().
-   The Daytona sandbox plugin serves as a primary remote environment provider implementation [packages/plugins/sandbox-providers/daytona/src/plugin.ts:1]().
-   The control plane tracks these components persistently, coordinating workflows and cleanup.

---

# Page: Extend and Integrate

# Extend and Integrate

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/src/adapters/registry.ts](cli/src/adapters/registry.ts)
- [doc/connections/CONNECTOR-PLAYBOOK.md](doc/connections/CONNECTOR-PLAYBOOK.md)
- [doc/plugins/PLUGIN_AUTHORING_GUIDE.md](doc/plugins/PLUGIN_AUTHORING_GUIDE.md)
- [doc/plugins/PLUGIN_SPEC.md](doc/plugins/PLUGIN_SPEC.md)
- [doc/plugins/ideas-from-opencode.md](doc/plugins/ideas-from-opencode.md)
- [maps/feature-map/task-coordination.md](maps/feature-map/task-coordination.md)
- [packages/adapter-utils/src/index.ts](packages/adapter-utils/src/index.ts)
- [packages/adapter-utils/src/types.ts](packages/adapter-utils/src/types.ts)
- [packages/adapters/claude-local/src/server/index.ts](packages/adapters/claude-local/src/server/index.ts)
- [packages/adapters/claude-local/src/server/parse.test.ts](packages/adapters/claude-local/src/server/parse.test.ts)
- [packages/adapters/claude-local/src/server/parse.ts](packages/adapters/claude-local/src/server/parse.ts)
- [packages/adapters/codex-local/src/server/index.ts](packages/adapters/codex-local/src/server/index.ts)
- [packages/plugins/sdk/README.md](packages/plugins/sdk/README.md)
- [packages/plugins/sdk/src/ui/hooks.ts](packages/plugins/sdk/src/ui/hooks.ts)
- [packages/plugins/sdk/src/ui/index.ts](packages/plugins/sdk/src/ui/index.ts)
- [packages/plugins/sdk/src/ui/types.ts](packages/plugins/sdk/src/ui/types.ts)
- [server/src/__tests__/adapter-registry.test.ts](server/src/__tests__/adapter-registry.test.ts)
- [server/src/__tests__/adapter-routes.test.ts](server/src/__tests__/adapter-routes.test.ts)
- [server/src/__tests__/agent-connection-catalog.integration.test.ts](server/src/__tests__/agent-connection-catalog.integration.test.ts)
- [server/src/__tests__/agent-refusal-finality.test.ts](server/src/__tests__/agent-refusal-finality.test.ts)
- [server/src/__tests__/github-health-recovery.test.ts](server/src/__tests__/github-health-recovery.test.ts)
- [server/src/__tests__/issue-access-grants-routes.test.ts](server/src/__tests__/issue-access-grants-routes.test.ts)
- [server/src/__tests__/mcp-tasks-demo-server.test.ts](server/src/__tests__/mcp-tasks-demo-server.test.ts)
- [server/src/__tests__/plugin-organization-switcher.test.ts](server/src/__tests__/plugin-organization-switcher.test.ts)
- [server/src/adapters/index.ts](server/src/adapters/index.ts)
- [server/src/adapters/registry.ts](server/src/adapters/registry.ts)
- [server/src/adapters/types.ts](server/src/adapters/types.ts)
- [server/src/routes/adapters.ts](server/src/routes/adapters.ts)
- [server/src/services/mcp-connection-failure.ts](server/src/services/mcp-connection-failure.ts)
- [server/src/services/plugin-capability-validator.ts](server/src/services/plugin-capability-validator.ts)
- [server/src/services/tool-access/catalog/discovery.ts](server/src/services/tool-access/catalog/discovery.ts)
- [server/src/services/tool-access/catalog/failures.ts](server/src/services/tool-access/catalog/failures.ts)
- [server/src/services/tool-access/catalog/health.ts](server/src/services/tool-access/catalog/health.ts)
- [server/src/services/tool-access/catalog/publication.ts](server/src/services/tool-access/catalog/publication.ts)
- [server/src/services/tool-access/credential-access.ts](server/src/services/tool-access/credential-access.ts)
- [ui/src/adapters/dynamic-loader.ts](ui/src/adapters/dynamic-loader.ts)
- [ui/src/adapters/registry.ts](ui/src/adapters/registry.ts)
- [ui/src/adapters/sandboxed-parser-worker.test.ts](ui/src/adapters/sandboxed-parser-worker.test.ts)
- [ui/src/adapters/sandboxed-parser-worker.ts](ui/src/adapters/sandboxed-parser-worker.ts)
- [ui/src/adapters/use-adapter-capabilities.ts](ui/src/adapters/use-adapter-capabilities.ts)
- [ui/src/api/adapters.ts](ui/src/api/adapters.ts)
- [ui/src/components/PluginOrganizationSwitcher.test.tsx](ui/src/components/PluginOrganizationSwitcher.test.tsx)
- [ui/src/components/PluginOrganizationSwitcher.tsx](ui/src/components/PluginOrganizationSwitcher.tsx)
- [ui/src/components/task-side-panel/TaskSidePanel.test.tsx](ui/src/components/task-side-panel/TaskSidePanel.test.tsx)
- [ui/src/components/task-side-panel/TaskSidePanel.tsx](ui/src/components/task-side-panel/TaskSidePanel.tsx)
- [ui/src/hooks/useTaskPluginPanels.test.tsx](ui/src/hooks/useTaskPluginPanels.test.tsx)
- [ui/src/hooks/useTaskPluginPanels.ts](ui/src/hooks/useTaskPluginPanels.ts)
- [ui/src/pages/AdapterManager.tsx](ui/src/pages/AdapterManager.tsx)
- [ui/src/pages/PluginPage.tsx](ui/src/pages/PluginPage.tsx)
- [ui/src/plugins/bridge-init.ts](ui/src/plugins/bridge-init.ts)
- [ui/src/plugins/bridge.ts](ui/src/plugins/bridge.ts)
- [ui/src/plugins/slots.tsx](ui/src/plugins/slots.tsx)
- [ui/storybook/stories/documents-artifacts/html-artifacts/03-task-journey.stories.tsx](ui/storybook/stories/documents-artifacts/html-artifacts/03-task-journey.stories.tsx)

</details>



## Purpose and Scope

This chapter guides contributors in choosing the correct extension mechanism when customizing Paperclip or integrating external tools, platforms, and services. Paperclip provides multiple modular expansion surfaces—ranging from Model Context Protocol (MCP) tool integrations and chat channel adapters to portable team bundles, custom plugins, and assistant integrations.

Because Paperclip enforces strict company isolation, checkout atomicity, governed approvals, and budget controls, extensions must adhere to established production contracts. This parent page provides a high-level overview of the ecosystem's integration boundaries. For deep implementation details, authoring workflows, and test suites, refer to the dedicated child pages below.

```mermaid
graph TD
    subgraph "Paperclip Extension Mechanisms"
        A[""External Tools & MCP""] -->|5.1| B[""Connections, Credentials, and MCP""]
        C[""Messaging & Chat""] -->|5.2| D[""Channels and Task-Backed Conversations""]
        E[""Instructions & Bundles""] -->|5.3| F[""Skills, Teams, and Company Portability""]
        G[""Modular Workers & UI""] -->|5.4| H[""Plugins""]
        I[""Assistant & IDE Plugins""] -->|5.5| J[""Assistant and IDE Plugin Integrations""]
    end

    classDef default stroke:#333,fill:#fff;
```
Sources: [server/src/adapters/registry.ts:1-170](), [packages/adapter-utils/src/types.ts:1-163]()

---

## 5.1 Connections, Credentials, and MCP

External tools and model capabilities are connected securely through governed identity grants, credential resolvers, and Model Context Protocol (MCP) integrations. Paperclip handles tool invocations by isolating client calls, validating user or agent authorization policies, enforcing review workflows, and recording execution traces. This includes managing various adapter types like `claude_local`, `codex_local`, `gemini_local`, and `paperclip_runner` [server/src/adapters/registry.ts:29-151]().

For details, see [Connections, Credentials, and MCP](#5.1).

Sources: [server/src/adapters/registry.ts:1-170](), [packages/adapter-utils/src/types.ts:1-163]()

---

## 5.2 Channels and Task-Backed Conversations

External communication channels integrate with Paperclip by mapping incoming messages directly to persistent task identities, interactive threads, live execution runs, and deliverable artifacts. This ensures that conversations occurring outside the web board maintain full contextual continuity and access control within the target company workspace.

For details, see [Channels and Task-Backed Conversations](#5.2).

Sources: [doc/connections/CONNECTOR-PLAYBOOK.md:1-45]()

---

## 5.3 Skills, Teams, and Company Portability

Reusable instructions, specialized agent behaviors, team hierarchies, and company-wide configurations can be packaged, governed, versioned, and exported or imported across instances. This modular portability allows organizations to share standard operating procedures and agent roster templates reliably. Adapters can list and sync skills, as seen with `listClaudeSkills` and `syncClaudeSkills` [server/src/adapters/registry.ts:18-19]().

For details, see [Skills, Teams, and Company Portability](#5.3).

Sources: [server/src/adapters/registry.ts:18-19]()

---

## 5.4 Plugins

Paperclip features a robust plugin architecture defined by `@paperclipai/plugin-sdk`, supporting custom worker logic, manifest discovery, sandboxed execution boundaries, host service integrations, and embedded UI extensions rendered directly inside the board. Plugins declare capabilities such as agent tools and scheduled jobs or webhooks [packages/adapter-utils/src/index.ts:1-165](). The UI provides an Adapter Manager page to install, view, and manage external adapters [ui/src/pages/AdapterManager.tsx:1-6]().

```mermaid
graph TD
    subgraph "Plugin Architecture"
        P[/"Plugin Manifest"/] -->|Declares| PJ[""Scheduled Jobs""]
        P -->|Declares| PW[""Webhooks""]
        P -->|Declares| PT[""Agent Tools""]
        
        PJ -- "Background Tasks" --> HostServices[/"Host Services"/]
        PW -- "Ingress Events" --> HostServices
        PT -- "Tool Execution" --> AgentRuntime[/"Agent Runtime"/]
        
        UI[/"Plugin UI Components"/] -- "Renders via" --> HostUI[/"Host Extension Slots"/]
    end

    classDef default stroke:#333,fill:#fff;
```
Sources: [ui/src/pages/AdapterManager.tsx:1-6](), [doc/plugins/PLUGIN_SPEC.md:1-50]()

For details, see [Plugins](#5.4).

---

## 5.5 Assistant and IDE Plugin Integrations

The `integrations/assistant-plugins` packages (Claude, OpenAI, and shared utilities) bridge external AI assistant clients and IDE environments with Paperclip's control plane. They expose standardized command specifications, context serialization layers, and secure transport handlers that allow assistant extensions to interact with tasks, project workspaces, and runtime servers without breaking instance isolation rules.

For details, see [Assistant and IDE Plugin Integrations](#5.5).

Sources: [packages/adapter-utils/src/index.ts:1-48]()

---

# Page: Connections, Credentials, and MCP

# Connections, Credentials, and MCP

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/benchmarks/2026-11-02-profile-projection.json](doc/benchmarks/2026-11-02-profile-projection.json)
- [doc/connections/CONNECTOR-PERMISSION-AUDIT.md](doc/connections/CONNECTOR-PERMISSION-AUDIT.md)
- [doc/connections/GENERIC-REMOTE-MCP.md](doc/connections/GENERIC-REMOTE-MCP.md)
- [doc/connections/GITHUB.md](doc/connections/GITHUB.md)
- [doc/connections/README.md](doc/connections/README.md)
- [doc/connections/tool-method-permission-reviews.json](doc/connections/tool-method-permission-reviews.json)
- [doc/mcp-discovery-performance.md](doc/mcp-discovery-performance.md)
- [packages/db/src/schema/tool_access.ts](packages/db/src/schema/tool_access.ts)
- [packages/shared/src/app-definitions-url.test.ts](packages/shared/src/app-definitions-url.test.ts)
- [packages/shared/src/app-definitions.generated.ts](packages/shared/src/app-definitions.generated.ts)
- [packages/shared/src/app-definitions.test.ts](packages/shared/src/app-definitions.test.ts)
- [packages/shared/src/app-definitions.ts](packages/shared/src/app-definitions.ts)
- [packages/shared/src/self-serve-mcp-research.json](packages/shared/src/self-serve-mcp-research.json)
- [packages/shared/src/types/tool-access.ts](packages/shared/src/types/tool-access.ts)
- [packages/shared/src/validators/tool-access.ts](packages/shared/src/validators/tool-access.ts)
- [scripts/ingest-app-definitions.mjs](scripts/ingest-app-definitions.mjs)
- [server/scripts/benchmark-profile-review-projection.ts](server/scripts/benchmark-profile-review-projection.ts)
- [server/scripts/benchmark-tool-policy-matching.ts](server/scripts/benchmark-tool-policy-matching.ts)
- [server/scripts/benchmark-tool-profile-matching.ts](server/scripts/benchmark-tool-profile-matching.ts)
- [server/scripts/profile-tool-projection/benchmark.mjs](server/scripts/profile-tool-projection/benchmark.mjs)
- [server/scripts/profile-tool-projection/compile.mjs](server/scripts/profile-tool-projection/compile.mjs)
- [server/scripts/profile-tool-projection/probe.mjs](server/scripts/profile-tool-projection/probe.mjs)
- [server/scripts/profile-tool-projection/register.mjs](server/scripts/profile-tool-projection/register.mjs)
- [server/scripts/profile-tool-projection/responsiveness.mjs](server/scripts/profile-tool-projection/responsiveness.mjs)
- [server/src/__tests__/connection-intents-service.test.ts](server/src/__tests__/connection-intents-service.test.ts)
- [server/src/__tests__/connection-management.integration.test.ts](server/src/__tests__/connection-management.integration.test.ts)
- [server/src/__tests__/generic-mcp-connection.test.ts](server/src/__tests__/generic-mcp-connection.test.ts)
- [server/src/__tests__/helpers/tool-policy-index-fixture.ts](server/src/__tests__/helpers/tool-policy-index-fixture.ts)
- [server/src/__tests__/helpers/tool-profile-matching-fixture.ts](server/src/__tests__/helpers/tool-profile-matching-fixture.ts)
- [server/src/__tests__/helpers/tool-profile-projection-fixture.ts](server/src/__tests__/helpers/tool-profile-projection-fixture.ts)
- [server/src/__tests__/tool-access-policy-index.test.ts](server/src/__tests__/tool-access-policy-index.test.ts)
- [server/src/__tests__/tool-access-service.test.ts](server/src/__tests__/tool-access-service.test.ts)
- [server/src/__tests__/tool-effective-assignments.test.ts](server/src/__tests__/tool-effective-assignments.test.ts)
- [server/src/__tests__/tool-gateway-service.test.ts](server/src/__tests__/tool-gateway-service.test.ts)
- [server/src/__tests__/tool-gateway.test.ts](server/src/__tests__/tool-gateway.test.ts)
- [server/src/__tests__/tool-profile-matching.test.ts](server/src/__tests__/tool-profile-matching.test.ts)
- [server/src/__tests__/tool-profile-pending-projection.test.ts](server/src/__tests__/tool-profile-pending-projection.test.ts)
- [server/src/__tests__/tool-profile-review-service.test.ts](server/src/__tests__/tool-profile-review-service.test.ts)
- [server/src/routes/tool-access.ts](server/src/routes/tool-access.ts)
- [server/src/routes/tool-gateway.ts](server/src/routes/tool-gateway.ts)
- [server/src/services/chat-github-management.ts](server/src/services/chat-github-management.ts)
- [server/src/services/chat-github-sponsor.test.ts](server/src/services/chat-github-sponsor.test.ts)
- [server/src/services/connection-intents.ts](server/src/services/connection-intents.ts)
- [server/src/services/mcp-http.ts](server/src/services/mcp-http.ts)
- [server/src/services/tool-access-policy.ts](server/src/services/tool-access-policy.ts)
- [server/src/services/tool-access.ts](server/src/services/tool-access.ts)
- [server/src/services/tool-access/actor.ts](server/src/services/tool-access/actor.ts)
- [server/src/services/tool-access/applications/projection.ts](server/src/services/tool-access/applications/projection.ts)
- [server/src/services/tool-access/catalog/action-summary.ts](server/src/services/tool-access/catalog/action-summary.ts)
- [server/src/services/tool-access/catalog/contracts.ts](server/src/services/tool-access/catalog/contracts.ts)
- [server/src/services/tool-access/connections/organization-grant.ts](server/src/services/tool-access/connections/organization-grant.ts)
- [server/src/services/tool-access/connections/personal-identity.ts](server/src/services/tool-access/connections/personal-identity.ts)
- [server/src/services/tool-access/connections/setup-policy.ts](server/src/services/tool-access/connections/setup-policy.ts)
- [server/src/services/tool-access/oauth/access-finalization.ts](server/src/services/tool-access/oauth/access-finalization.ts)
- [server/src/services/tool-access/oauth/authorization-constraints.ts](server/src/services/tool-access/oauth/authorization-constraints.ts)
- [server/src/services/tool-access/oauth/authorization-start.ts](server/src/services/tool-access/oauth/authorization-start.ts)
- [server/src/services/tool-access/oauth/catalog-completion.ts](server/src/services/tool-access/oauth/catalog-completion.ts)
- [server/src/services/tool-access/oauth/client-registration.ts](server/src/services/tool-access/oauth/client-registration.ts)
- [server/src/services/tool-access/oauth/cloud-callback.ts](server/src/services/tool-access/oauth/cloud-callback.ts)
- [server/src/services/tool-access/oauth/direct-callback.ts](server/src/services/tool-access/oauth/direct-callback.ts)
- [server/src/services/tool-access/oauth/state.ts](server/src/services/tool-access/oauth/state.ts)
- [server/src/services/tool-access/oauth/vercel-callback.ts](server/src/services/tool-access/oauth/vercel-callback.ts)
- [server/src/services/tool-access/policy-selector-index.ts](server/src/services/tool-access/policy-selector-index.ts)
- [server/src/services/tool-access/profiles/projection.ts](server/src/services/tool-access/profiles/projection.ts)
- [server/src/services/tool-access/profiles/resolution.ts](server/src/services/tool-access/profiles/resolution.ts)
- [server/src/services/tool-gateway.ts](server/src/services/tool-gateway.ts)
- [server/src/services/tool-profile-binding-precedence.test.ts](server/src/services/tool-profile-binding-precedence.test.ts)
- [server/src/services/tool-profile-binding-precedence.ts](server/src/services/tool-profile-binding-precedence.ts)
- [ui/public/brands/apps/manifest.json](ui/public/brands/apps/manifest.json)
- [ui/src/api/tools.ts](ui/src/api/tools.ts)
- [ui/src/features/connections/ConnectionSetupFlow.tsx](ui/src/features/connections/ConnectionSetupFlow.tsx)
- [ui/src/features/connections/GenericMcpConnectStep.test.ts](ui/src/features/connections/GenericMcpConnectStep.test.ts)
- [ui/src/features/connections/GenericMcpConnectStep.tsx](ui/src/features/connections/GenericMcpConnectStep.tsx)
- [ui/src/lib/app-gallery-copy.ts](ui/src/lib/app-gallery-copy.ts)
- [ui/src/pages/apps/AppsConnect.test.tsx](ui/src/pages/apps/AppsConnect.test.tsx)
- [ui/src/pages/apps/chat/GitHubBotConfiguration.tsx](ui/src/pages/apps/chat/GitHubBotConfiguration.tsx)
- [ui/src/pages/apps/chat/GitHubBotManagement.test.tsx](ui/src/pages/apps/chat/GitHubBotManagement.test.tsx)
- [ui/src/pages/apps/chat/GitHubSponsorSelect.test.tsx](ui/src/pages/apps/chat/GitHubSponsorSelect.test.tsx)
- [ui/src/pages/apps/chat/GitHubSponsorSelect.tsx](ui/src/pages/apps/chat/GitHubSponsorSelect.tsx)
- [ui/src/pages/apps/generic-mcp-connect.test.ts](ui/src/pages/apps/generic-mcp-connect.test.ts)
- [ui/src/pages/apps/generic-mcp-connect.ts](ui/src/pages/apps/generic-mcp-connect.ts)

</details>



## Purpose and Scope

This page traces the lifecycle of a connected tool call and Model Context Protocol (MCP) integration within Paperclip. It covers catalog registration, setup, identity grants, credential resolution, policy gating, review workflows, and runtime execution. 

Paperclip separates business workflow authority from runtime execution. Provider permission settings do not grant Paperclip authority, credentials, or cross-company access; instead, the control plane governs all tool integrations, credential bindings, and MCP server sessions.

As a parent page, this chapter provides a high-level architectural overview. For deep technical dives into specific sub-topics, refer to the child pages:
- For secret storage and AI provider connections, see [Secrets Storage and AI Model Connections](#5.1.1).
- For first-party MCP servers and the Paperclip skill API, see [First-Party MCP Servers and the Paperclip Skill API](#5.1.2).

Sources: [server/src/services/tool-access.ts:1](), [server/src/services/tool-gateway.ts:1]()

---

## 1. Problem and Mental Model

External integrations and MCP servers allow agents to inspect repositories, query external databases, post messages, and invoke third-party tools. To prevent unauthorized data access or unconstrained side effects, Paperclip enforces a strict boundary between defining a connection and executing a tool.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["User configures an App/Tool"] --> B["Agent requests a tool call"]
    end
    subgraph "CodeEntitySpace"
        C["AppDefinition (packages/shared/src/app-definitions.ts)"] --> D["toolAccessService (server/src/services/tool-access.ts)"]
        D --> E["toolGatewayService (server/src/services/tool-gateway.ts)"]
    end
    A --> C
    B --> E
```
*Figure 1: Bridging Natural Language Configuration to Code Entities*

Sources: [packages/shared/src/app-definitions.ts:19](), [server/src/services/tool-access.ts:83](), [server/src/services/tool-gateway.ts:59]()

---

## 2. Catalog, Setup, and Identity Grants

The catalog of connectable applications is defined by `APP_DEFINITIONS` [packages/shared/src/app-definitions.generated.ts:5]() and exposed through `CONNECTABLE_APP_DEFINITIONS` [packages/shared/src/app-definitions.ts:19](). These definitions include details about connection methods, authentication types, and available tools.

When an operator connects an application via the UI (e.g., `AppsConnect` [ui/src/pages/apps/AppsConnect.test.tsx:13]()), the `toolAccessService.connectApp` method [server/src/services/tool-access.ts:105]() is invoked. This process involves application registration, connection creation, OAuth flow handling, and generating `ConnectionGrant` records [server/src/services/tool-access.ts:9]() that link the connection to specific users, agents, or the organization.

```mermaid
sequenceDiagram
    participant UI as "UI (AppsConnect)"
    participant API as "API (tool-access routes)"
    participant TAS as "ToolAccessService"
    participant DB as "Database"
    participant OAuthProvider as "OAuth Provider"

    UI->>API: "POST /api/tools/connect"
    API->>TAS: "connectApp()"
    TAS->>DB: "Insert ToolApplication, ToolConnection"
    alt OAuth Connection
        TAS->>TAS: "createOAuthAuthorizationStart()"
        TAS->>OAuthProvider: "Redirect for Authorization"
        OAuthProvider-->>UI: "Callback with Code/State"
        UI->>API: "POST /api/tools/oauth/callback"
        API->>TAS: "handleOAuthCallback()"
        TAS->>TAS: "createOAuthAccessFinalization()"
        TAS->>DB: "Store OAuth Credentials"
    end
    TAS->>TAS: "createConnectionGrants()"
    TAS->>DB: "Insert ConnectionGrants"
    API-->>UI: "Connection Success"
```
*Sequence: Catalog Registration and Identity Grants*

Sources: [packages/shared/src/app-definitions.generated.ts:5](), [packages/shared/src/app-definitions.ts:19](), [server/src/services/tool-access.ts:105](), [server/src/services/tool-access.ts:9]()

---

## 3. Credential Resolution and AI Connections

Credentials for connected tools and MCP servers are securely stored and resolved via the control plane. Paperclip separates durable third-party credentials from runtime agent context.

For detailed information on secret storage providers, secret proposals, AI provider connections, runtime resolution, and how credentials reach a run without leaking into logs, see [Secrets Storage and AI Model Connections](#5.1.1).

Sources: [server/src/services/secrets.js:1](), [server/src/services/tool-access.ts:39]()

---

## 4. Policy, Review, and Authorization Boundaries

Before any connected tool or MCP server processes a request, the control plane evaluates authorization policies through `toolAccessPolicyService` [server/src/__tests__/tool-access-service.test.ts:90](). This involves checking `toolProfiles` [server/src/__tests__/tool-gateway.test.ts:38](), evaluating `toolPolicies` [server/src/__tests__/tool-gateway.test.ts:38](), classifying tool risk via `classifyRisk` [server/src/services/tool-access.ts:13](), and managing `ask_first` actions via `createToolActionReviewQueue` [server/src/services/tool-access.ts:51]().

Sources: [server/src/__tests__/tool-access-service.test.ts:90](), [server/src/__tests__/tool-gateway.test.ts:38](), [server/src/services/tool-access.ts:13](), [server/src/services/tool-access.ts:51]()

---

## 5. Execution, MCP, and Skill API

Once a tool call passes credential resolution and policy checks, it is dispatched by the `toolGatewayService` [server/src/services/tool-gateway.ts:59]() to the appropriate runtime adapter or MCP client.

For detailed information on the MCP servers shipped in this repository, remote transports, and the paperclip skill board API surface used by agents to update tasks and upload artifacts, see [First-Party MCP Servers and the Paperclip Skill API](#5.1.2).

Sources: [server/src/services/tool-gateway.ts:59]()

---

## 6. Where to Change It & Investigation Map

| Responsibility | Source Path / Module | Key Files | Protection / Tests |
| :--- | :--- | :--- | :--- |
| **Tool Catalog & Definitions** | `packages/shared/src/app-definitions.ts` | `app-definitions.ts` [packages/shared/src/app-definitions.ts:1](), `app-definitions.generated.ts` [packages/shared/src/app-definitions.generated.ts:5]() | `app-definitions.test.ts` [packages/shared/src/app-definitions.test.ts:1]() |
| **Connection Setup & OAuth** | `server/src/services/tool-access/` | `connections/`, `oauth/` [server/src/services/tool-access.ts:33]() | `tool-access-service.test.ts` [server/src/__tests__/tool-access-service.test.ts:1]() |
| **Credential Management** | `server/src/services/tool-access/` | `credential-access.ts` [server/src/services/tool-access.ts:41](), `oauth/credential-store.ts` [server/src/services/tool-access.ts:43]() | `tool-access-service.test.ts` [server/src/__tests__/tool-access-service.test.ts:1]() |
| **Policy & Authorization** | `server/src/services/tool-access-policy.ts` | `tool-access-policy.ts` | `tool-access-service.test.ts` [server/src/__tests__/tool-access-service.test.ts:1]() |
| **Tool Execution Gateway** | `server/src/services/tool-gateway.ts` | `tool-gateway.ts` [server/src/services/tool-gateway.ts:1]() | `tool-gateway.test.ts` [server/src/__tests__/tool-gateway.test.ts:1]() |
| **UI for Connections** | `ui/src/pages/apps/` | `AppsConnect.tsx`, `ConnectionSetupFlow.tsx` [ui/src/features/connections/ConnectionSetupFlow.tsx:1]() | `AppsConnect.test.tsx` [ui/src/pages/apps/AppsConnect.test.tsx:1]() |

Sources: [packages/shared/src/app-definitions.ts:1](), [packages/shared/src/app-definitions.generated.ts:5](), [packages/shared/src/app-definitions.test.ts:1](), [server/src/services/tool-access.ts:33](), [server/src/services/tool-access.ts:41](), [server/src/services/tool-access.ts:43](), [server/src/services/tool-gateway.ts:1](), [server/src/__tests__/tool-gateway.test.ts:1](), [ui/src/features/connections/ConnectionSetupFlow.tsx:1](), [ui/src/pages/apps/AppsConnect.test.tsx:1](), [server/src/__tests__/tool-access-service.test.ts:1]()

---

# Page: Channels and Task-Backed Conversations

# Channels and Task-Backed Conversations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/connections/GITHUB-REVIEW-BOT.md](doc/connections/GITHUB-REVIEW-BOT.md)
- [maps/agent-access-map/chat-channels.md](maps/agent-access-map/chat-channels.md)
- [maps/feature-map/chat-channels.md](maps/feature-map/chat-channels.md)
- [packages/shared/src/agent-observability.ts](packages/shared/src/agent-observability.ts)
- [packages/shared/src/validators/chat-github.ts](packages/shared/src/validators/chat-github.ts)
- [server/src/__tests__/agent-conversations.test.ts](server/src/__tests__/agent-conversations.test.ts)
- [server/src/__tests__/agent-observability-status-guidance.test.ts](server/src/__tests__/agent-observability-status-guidance.test.ts)
- [server/src/__tests__/agent-observability.test.ts](server/src/__tests__/agent-observability.test.ts)
- [server/src/__tests__/heartbeat-task-context.test.ts](server/src/__tests__/heartbeat-task-context.test.ts)
- [server/src/__tests__/issue-execution-policy-persistence.test.ts](server/src/__tests__/issue-execution-policy-persistence.test.ts)
- [server/src/__tests__/issue-execution-policy-routes.test.ts](server/src/__tests__/issue-execution-policy-routes.test.ts)
- [server/src/__tests__/issue-execution-policy.test.ts](server/src/__tests__/issue-execution-policy.test.ts)
- [server/src/__tests__/issue-thread-interaction-routes.test.ts](server/src/__tests__/issue-thread-interaction-routes.test.ts)
- [server/src/__tests__/issue-thread-interactions-service.test.ts](server/src/__tests__/issue-thread-interactions-service.test.ts)
- [server/src/routes/agent-observability.ts](server/src/routes/agent-observability.ts)
- [server/src/services/agent-conversations.ts](server/src/services/agent-conversations.ts)
- [server/src/services/chat-channels/github/review-heading.test.ts](server/src/services/chat-channels/github/review-heading.test.ts)
- [server/src/services/chat-channels/github/review-heading.ts](server/src/services/chat-channels/github/review-heading.ts)
- [server/src/services/chat-github-client.ts](server/src/services/chat-github-client.ts)
- [server/src/services/chat-github-publication-lease.ts](server/src/services/chat-github-publication-lease.ts)
- [server/src/services/chat-github-review-policy.test.ts](server/src/services/chat-github-review-policy.test.ts)
- [server/src/services/chat-github-review-policy.ts](server/src/services/chat-github-review-policy.ts)
- [server/src/services/chat-github-reviews.ts](server/src/services/chat-github-reviews.ts)
- [server/src/services/chat-github-tools.test.ts](server/src/services/chat-github-tools.test.ts)
- [server/src/services/chat-github-tools.ts](server/src/services/chat-github-tools.ts)
- [server/src/services/heartbeat/task-context.ts](server/src/services/heartbeat/task-context.ts)
- [server/src/services/heartbeat/task-markdown.test.ts](server/src/services/heartbeat/task-markdown.test.ts)
- [server/src/services/heartbeat/task-markdown.ts](server/src/services/heartbeat/task-markdown.ts)
- [server/src/services/issue-execution-policy.ts](server/src/services/issue-execution-policy.ts)
- [server/src/services/issue-thread-interactions.ts](server/src/services/issue-thread-interactions.ts)
- [ui/src/components/AttentionInteractionResolver.test.tsx](ui/src/components/AttentionInteractionResolver.test.tsx)
- [ui/src/components/AttentionInteractionResolver.tsx](ui/src/components/AttentionInteractionResolver.tsx)
- [ui/src/components/ExecutionParticipantPicker.test.tsx](ui/src/components/ExecutionParticipantPicker.test.tsx)
- [ui/src/components/ExecutionParticipantPicker.tsx](ui/src/components/ExecutionParticipantPicker.tsx)
- [ui/src/components/InteractionPreparationNotice.tsx](ui/src/components/InteractionPreparationNotice.tsx)
- [ui/src/components/IssueThreadInteractionCard.test.tsx](ui/src/components/IssueThreadInteractionCard.test.tsx)
- [ui/src/components/IssueThreadInteractionCard.tsx](ui/src/components/IssueThreadInteractionCard.tsx)
- [ui/src/components/ToolActionAuditHashCopy.test.tsx](ui/src/components/ToolActionAuditHashCopy.test.tsx)
- [ui/src/components/ToolActionAuditHashCopy.tsx](ui/src/components/ToolActionAuditHashCopy.tsx)
- [ui/src/components/task-chat/TaskChatCompactInteractionCard.tsx](ui/src/components/task-chat/TaskChatCompactInteractionCard.tsx)
- [ui/src/components/task-chat/TaskChatInteractionCard.test.tsx](ui/src/components/task-chat/TaskChatInteractionCard.test.tsx)
- [ui/src/fixtures/issueThreadInteractionFixtures.ts](ui/src/fixtures/issueThreadInteractionFixtures.ts)
- [ui/src/hooks/useExecutionPolicy.test.tsx](ui/src/hooks/useExecutionPolicy.test.tsx)
- [ui/src/hooks/useExecutionPolicy.ts](ui/src/hooks/useExecutionPolicy.ts)
- [ui/src/lib/issue-execution-policy.test.ts](ui/src/lib/issue-execution-policy.test.ts)
- [ui/src/lib/issue-execution-policy.ts](ui/src/lib/issue-execution-policy.ts)
- [ui/src/lib/issue-thread-interactions.test.ts](ui/src/lib/issue-thread-interactions.test.ts)
- [ui/src/lib/issue-thread-interactions.ts](ui/src/lib/issue-thread-interactions.ts)

</details>



## Purpose and Scope

This page details how external messaging channels (such as Slack, Discord, GitHub, Microsoft Teams, and Telegram) and persistent agent conversations integrate with Paperclip's core control plane. Rather than maintaining isolated chat logs or ephemeral messaging sessions, Paperclip treats external channels as multi-modal ingress points that map directly onto durable task identities (`issues`), structured agent execution runs, and authorized artifact delivery.

Contributors working on chat integrations, gateway adapters, conversation routing, or thread interactions will find the architecture, adapter boundaries, and data flow patterns described below.

Sources: [maps/feature-map/chat-channels.md:5-8](), [server/src/services/agent-conversations.ts:33-52]()

## Chat Adapters and Unified Ingress

Paperclip decouples platform-specific messaging APIs from core server logic using standardized chat adapter packages and service modules. These adapters normalize incoming webhook events, direct messages, and channel mentions into unified message payloads before they reach the Paperclip server routing layer.

The system relies on several first-party features and service boundaries managed across workspaces:
- `chat-channels/providers`: Configures available Slack, Discord, Microsoft Teams, Telegram, GitHub, AgentMail, and experimental iMessage Photon and Speko paths [maps/feature-map/chat-channels.md:17-18]().
- `chat-channels/identity`: Links external senders to authorized Paperclip identities [maps/feature-map/chat-channels.md:19]().
- `chat-channels/conversation`: Routes inbound messages to selected agents and sends replies to the correct thread using `isConversation()` and `isWaitingConversation()` checks [server/src/services/agent-conversations.ts:39-52]().
- `chat-channels/attachments`: Transfers supported files with inspectable delivery and failure states [maps/feature-map/chat-channels.md:20]().
- `chat-channels/lifecycle`: Inspects endpoint activity, repairs auth, and disables delivery when required [maps/feature-map/chat-channels.md:21]().
- `chat-channels/outbound-email`: Starts task-bound AgentMail conversations, replies to exact messages, and inspects deduplicated publications [maps/feature-map/chat-channels.md:22-23]().

### Natural Language to Code Entity Space: External Ingress Mapping

The following diagram illustrates how external user communications transition from Natural Language Space into Code Entity Space across the endpoint configuration and conversation routing boundary.

```mermaid
graph TD
    ExternalUserMessage[""External User Message / Webhook""] -->|Payload Routing| ChatChannelsRoutes[""server/src/routes/chat-channels.ts""]
    ChatChannelsRoutes -->|Validates Conversation Identity| IsConversation[""server/src/services/agent-conversations.ts:39""]
    IsConversation -->|Resolves Durable Task| IssueService[""server/src/services/issues.ts""]
    IssueService -->|Persists or Updates| IssueRecord[""issues (DB Table)""]
    IssueRecord -->|Enqueues Wake Request| AgentWakeupRequests[""agentWakeupRequests (DB Table)""]
```
Sources: [server/src/services/agent-conversations.ts:33-52](), [maps/feature-map/chat-channels.md:17-23]()

## Task Identity and Conversation Continuity

When an external message arrives, Paperclip enforces strict domain invariants to ensure persistent conversation state:
1. **Task Resolution and Atomicity**: Each user and agent pair resolves to exactly one active conversation task (`issues`), which is excluded from ordinary unconstrained issue lists unless explicitly queried [server/src/__tests__/agent-conversations.test.ts:141-170]().
2. **Conversation Identity Checks**: The helper `isConversation()` inspects whether an issue possesses both `conversationAgentId` and `conversationUserId`, while `isWaitingConversation()` identifies paused threads awaiting review [server/src/services/agent-conversations.ts:33-52]().
3. **Superseded Run Protection**: `isSupersededConversationRun()` ensures that recovery for an older execution turn never overwrites a reset or an answered chat [server/src/services/agent-conversations.ts:55-72]().
4. **Execution Wake Guardrails**: `isConversationExecutionWake()` ensures that automated workflow triggers (such as blocker resolutions or child completions) never improperly drive direct conversation turns [server/src/services/agent-conversations.ts:77-87]().

### Natural Language to Code Entity Space: Execution and Reply Flow

The diagram below maps how task execution results, interaction cards, and agent outputs are translated back from Code Entity Space into external channel notifications and thread replies.

```mermaid
graph TD
    AgentExecutionRun[""heartbeatRuns (DB Table)""] -->|Generates Interaction| IssueThreadInteractions[""server/src/services/issue-thread-interactions.ts""]
    IssueThreadInteractions -->|Renders UI Card| InteractionCard[""ui/src/components/IssueThreadInteractionCard.tsx""]
    InteractionCard -->|User Response / Action| InteractionRoutes[""server/src/routes/issue-thread-interactions.ts""]
    InteractionRoutes -->|Delivers Responses| QuestionResponseDeliveries[""issueQuestionResponseDeliveries (DB Table)""]
    QuestionResponseDeliveries -->|Triggers Outbound Dispatch| ChatRunPublications[""server/src/services/chat-run-publications.ts""]
    ChatRunPublications -->|Sends Provider Payload| ExternalChatProvider[""External Chat Provider""]
```
Sources: [server/src/services/issue-thread-interactions.ts:1-61](), [ui/src/components/IssueThreadInteractionCard.tsx:1-50](), [server/src/services/agent-conversations.ts:1-25]()

## Where to Change It Map

| Responsibility | Source Location / Package | Associated Tests / Verification |
| :--- | :--- | :--- |
| Persistent Agent Conversations Service | `server/src/services/agent-conversations.ts` [server/src/services/agent-conversations.ts:1-98]() | `server/src/__tests__/agent-conversations.test.ts` [server/src/__tests__/agent-conversations.test.ts:1-65]() |
| Issue Thread Interactions Service | `server/src/services/issue-thread-interactions.ts` [server/src/services/issue-thread-interactions.ts:1-61]() | `server/src/__tests__/issue-thread-interaction-routes.test.ts` [server/src/__tests__/issue-thread-interaction-routes.test.ts:1-25]() |
| Interaction UI Cards & Components | `ui/src/components/IssueThreadInteractionCard.tsx` [ui/src/components/IssueThreadInteractionCard.tsx:1-60]() | `ui/src/components/IssueThreadInteractionCard.test.tsx` [ui/src/components/IssueThreadInteractionCard.test.tsx:1-40]() |
| Chat Channel Feature Maps & Guides | `maps/feature-map/chat-channels.md` [maps/feature-map/chat-channels.md:1-23]() | `server/src/__tests__/chat-channels.integration.test.ts` [maps/feature-map/chat-channels.md:52]() |

Sources: [server/src/services/agent-conversations.ts:1-98](), [server/src/__tests__/agent-conversations.test.ts:1-65](), [server/src/services/issue-thread-interactions.ts:1-61](), [server/src/__tests__/issue-thread-interaction-routes.test.ts:1-25](), [ui/src/components/IssueThreadInteractionCard.tsx:1-60](), [ui/src/components/IssueThreadInteractionCard.test.tsx:1-40](), [maps/feature-map/chat-channels.md:1-23]()

---

# Page: Skills, Teams, and Company Portability

# Skills, Teams, and Company Portability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/src/__tests__/company-import-export-e2e.test.ts](cli/src/__tests__/company-import-export-e2e.test.ts)
- [cli/src/__tests__/company-import-transfer.test.ts](cli/src/__tests__/company-import-transfer.test.ts)
- [cli/src/__tests__/company-import-url.test.ts](cli/src/__tests__/company-import-url.test.ts)
- [cli/src/__tests__/company.test.ts](cli/src/__tests__/company.test.ts)
- [cli/src/__tests__/http.test.ts](cli/src/__tests__/http.test.ts)
- [cli/src/client/http.ts](cli/src/client/http.ts)
- [cli/src/commands/client/company.ts](cli/src/commands/client/company.ts)
- [cli/src/commands/client/zip.ts](cli/src/commands/client/zip.ts)
- [maps/agent-access-map/skills.md](maps/agent-access-map/skills.md)
- [maps/feature-map/skills.md](maps/feature-map/skills.md)
- [packages/db/src/migrations/0213_complete_mystique.sql](packages/db/src/migrations/0213_complete_mystique.sql)
- [packages/db/src/schema/company_transfer_runs.ts](packages/db/src/schema/company_transfer_runs.ts)
- [packages/shared/src/company-import-transfer.test.ts](packages/shared/src/company-import-transfer.test.ts)
- [packages/shared/src/company-import-transfer.ts](packages/shared/src/company-import-transfer.ts)
- [packages/shared/src/types/company-portability.ts](packages/shared/src/types/company-portability.ts)
- [packages/shared/src/types/company-skill.ts](packages/shared/src/types/company-skill.ts)
- [packages/shared/src/validators/company-portability.ts](packages/shared/src/validators/company-portability.ts)
- [packages/shared/src/validators/company-skill.ts](packages/shared/src/validators/company-skill.ts)
- [server/src/__tests__/agent-live-run-routes.test.ts](server/src/__tests__/agent-live-run-routes.test.ts)
- [server/src/__tests__/agent-permissions-routes.test.ts](server/src/__tests__/agent-permissions-routes.test.ts)
- [server/src/__tests__/agent-skills-routes.test.ts](server/src/__tests__/agent-skills-routes.test.ts)
- [server/src/__tests__/company-portability-routes.test.ts](server/src/__tests__/company-portability-routes.test.ts)
- [server/src/__tests__/company-portability.test.ts](server/src/__tests__/company-portability.test.ts)
- [server/src/__tests__/company-skills-routes.test.ts](server/src/__tests__/company-skills-routes.test.ts)
- [server/src/__tests__/company-skills-service.test.ts](server/src/__tests__/company-skills-service.test.ts)
- [server/src/__tests__/company-skills.test.ts](server/src/__tests__/company-skills.test.ts)
- [server/src/__tests__/project-skill-sources.test.ts](server/src/__tests__/project-skill-sources.test.ts)
- [server/src/__tests__/skill-sources.test.ts](server/src/__tests__/skill-sources.test.ts)
- [server/src/__tests__/skill-version-cache.test.ts](server/src/__tests__/skill-version-cache.test.ts)
- [server/src/onboarding-assets/default/AGENTS.md](server/src/onboarding-assets/default/AGENTS.md)
- [server/src/routes/agents.ts](server/src/routes/agents.ts)
- [server/src/routes/companies.ts](server/src/routes/companies.ts)
- [server/src/routes/company-skills.ts](server/src/routes/company-skills.ts)
- [server/src/services/company-export-readme.ts](server/src/services/company-export-readme.ts)
- [server/src/services/company-portability.ts](server/src/services/company-portability.ts)
- [server/src/services/company-skills.ts](server/src/services/company-skills.ts)
- [server/src/services/heartbeat/run-lifecycle.test.ts](server/src/services/heartbeat/run-lifecycle.test.ts)
- [server/src/services/heartbeat/run-state.test.ts](server/src/services/heartbeat/run-state.test.ts)
- [server/src/services/heartbeat/run-state.ts](server/src/services/heartbeat/run-state.ts)
- [server/src/services/skill-source-sync-work.test.ts](server/src/services/skill-source-sync-work.test.ts)
- [server/src/services/skill-source-sync.ts](server/src/services/skill-source-sync.ts)
- [server/src/services/skill-sources.ts](server/src/services/skill-sources.ts)
- [server/src/services/skill-version-cache-lock.test.ts](server/src/services/skill-version-cache-lock.test.ts)
- [server/src/services/skill-version-cache.ts](server/src/services/skill-version-cache.ts)
- [server/src/services/skill-version-retention.ts](server/src/services/skill-version-retention.ts)
- [ui/src/api/companies.ts](ui/src/api/companies.ts)
- [ui/src/api/companySkills.ts](ui/src/api/companySkills.ts)
- [ui/src/components/PackageFileTree.tsx](ui/src/components/PackageFileTree.tsx)
- [ui/src/lib/import-preflight.ts](ui/src/lib/import-preflight.ts)
- [ui/src/pages/CompanyExport.tsx](ui/src/pages/CompanyExport.tsx)
- [ui/src/pages/CompanyImport.test.tsx](ui/src/pages/CompanyImport.test.tsx)
- [ui/src/pages/CompanyImport.tsx](ui/src/pages/CompanyImport.tsx)
- [ui/src/pages/CompanySkills.production.tsx](ui/src/pages/CompanySkills.production.tsx)
- [ui/src/pages/CompanySkills.test.tsx](ui/src/pages/CompanySkills.test.tsx)
- [ui/src/pages/CompanySkills.tsx](ui/src/pages/CompanySkills.tsx)

</details>



This page explains how reusable instructions (skills), team rosters, and full company package configurations are authored, installed, governed, exported, and imported within Paperclip. It covers the control plane mechanisms that allow organizations to package their workflows, agent configurations, and operational policies for portability across instances.

---

## 1. Reusable Instructions and Skills Architecture

Paperclip separates base model capabilities from operational instructions by housing reusable instructions in modular skill packages. Skills can exist as standalone runtime directories or be bundled inside plugins (such as `@paperclipai/plugin-llm-wiki`) which export skill definitions, agent manifests, and templates [packages/skills-catalog/catalog/bundled/product/paperclip-capsules/SKILL.md]().

When an agent run is initialized, the execution orchestrator resolves active skills assigned to the agent's role or project, loading their markdown prompts and configuration constraints into the agent's initial context window. The `companySkillService` [server/src/services/company-skills.ts:170-173]() manages the lifecycle of these skills, including creation, versioning, and file inventory.

```mermaid
graph TD
    A["CompanySkillService.create"] --> B["SkillContentPublication"]
    B --> C["SkillPackageStore"]
    C --> D["AgentRunContext"]
    D --> E["LLMExecutionEngine"]

    sub53_1["Sources: server/src/services/company-skills.ts:170-173, server/src/services/managed-skill-content.ts:4-4, server/src/services/skill-package-store.ts:7-7"]
```
Sources: `server/src/services/company-skills.ts:170-173`, `server/src/services/managed-skill-content.ts:4-4`, `server/src/services/skill-package-store.ts:7-7`, `packages/skills-catalog/catalog/bundled/product/paperclip-capsules/SKILL.md`

---

## 2. Team and Company Packages

Teams and companies in Paperclip represent structural groupings of projects, goals, agent rosters, and budget allocations. Company portability relies on serializing these organizational entities into structured export archives. The `CompanyPortabilityManifest` [packages/shared/src/types/company-portability.ts:31-45]() defines the structure of these exports, including agents, projects, issues, and skills.

The package configuration format links workspace definitions, plugin configurations, and default skill bindings, allowing rapid deployment of a standardized engineering organization topology. The `companyPortabilityService` [server/src/services/company-portability.ts:207-207]() handles the core logic for both exporting and importing these packages.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Company Template Definition"] --> B["Team Roster & Roles"]
        B --> C["Assigned Skills & Policies"]
    end
    subgraph "Code Entity Space"
        D["CompanyPortabilityService.import"] --> E["Db"]
        E --> F["ProjectService.createWorkspace"]
        E --> G["AgentService.create"]
        E --> H["CompanySkillService.importPackageFiles"]
    end
    A --> D
    B --> G
    C --> H

    sub53_2["Sources: packages/shared/src/types/company-portability.ts:31-45, server/src/services/company-portability.ts:207-207, server/src/services/projects.ts:48-50, server/src/services/agents.ts:30-34, server/src/services/company-skills.ts:93-93"]
```
Sources: `packages/shared/src/types/company-portability.ts:31-45`, `server/src/services/company-portability.ts:207-207`, `server/src/services/projects.ts:48-50`, `server/src/services/agents.ts:30-34`, `server/src/services/company-skills.ts:93-93`

---

## 3. Export and Import Workflows

Exporting a company or team package packages all associated metadata—including goals, project hierarchies, agent definitions, and custom skill references—into a deterministic archive format. The `companyPortabilityService.export` method [server/src/services/company-portability.ts:207-207]() generates a `CompanyPortabilityExport` [packages/shared/src/types/company-portability.ts:24-24]() object, which includes a manifest and all associated files.

The CLI provides `paperclipai company export` and `paperclipai company import` commands [cli/src/commands/client/company.ts:69-105]() for managing these packages. The UI also offers an import page [ui/src/pages/CompanyImport.

---

# Page: Plugins

# Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/plugins/DISTRIBUTION-PLUGINS.md](doc/plugins/DISTRIBUTION-PLUGINS.md)
- [doc/plugins/PLUGIN_AUTHORING_GUIDE.md](doc/plugins/PLUGIN_AUTHORING_GUIDE.md)
- [doc/plugins/PLUGIN_SPEC.md](doc/plugins/PLUGIN_SPEC.md)
- [doc/plugins/ideas-from-opencode.md](doc/plugins/ideas-from-opencode.md)
- [maps/feature-map/task-coordination.md](maps/feature-map/task-coordination.md)
- [packages/plugins/examples/plugin-kitchen-sink-example/src/constants.ts](packages/plugins/examples/plugin-kitchen-sink-example/src/constants.ts)
- [packages/plugins/examples/plugin-kitchen-sink-example/src/manifest.ts](packages/plugins/examples/plugin-kitchen-sink-example/src/manifest.ts)
- [packages/plugins/examples/plugin-kitchen-sink-example/src/ui/AsciiArtAnimation.tsx](packages/plugins/examples/plugin-kitchen-sink-example/src/ui/AsciiArtAnimation.tsx)
- [packages/plugins/examples/plugin-kitchen-sink-example/src/ui/index.tsx](packages/plugins/examples/plugin-kitchen-sink-example/src/ui/index.tsx)
- [packages/plugins/examples/plugin-kitchen-sink-example/src/worker.ts](packages/plugins/examples/plugin-kitchen-sink-example/src/worker.ts)
- [packages/plugins/sdk/README.md](packages/plugins/sdk/README.md)
- [packages/plugins/sdk/src/ui/hooks.ts](packages/plugins/sdk/src/ui/hooks.ts)
- [packages/plugins/sdk/src/ui/index.ts](packages/plugins/sdk/src/ui/index.ts)
- [packages/plugins/sdk/src/ui/types.ts](packages/plugins/sdk/src/ui/types.ts)
- [packages/plugins/sdk/tests/testing-actions.test.ts](packages/plugins/sdk/tests/testing-actions.test.ts)
- [packages/shared/src/environment-support.test.ts](packages/shared/src/environment-support.test.ts)
- [packages/shared/src/environment-support.ts](packages/shared/src/environment-support.ts)
- [server/src/__tests__/bundled-plugin-registration.test.ts](server/src/__tests__/bundled-plugin-registration.test.ts)
- [server/src/__tests__/distribution-plugin-catalog.test.ts](server/src/__tests__/distribution-plugin-catalog.test.ts)
- [server/src/__tests__/helpers/bundled-image-fixture.ts](server/src/__tests__/helpers/bundled-image-fixture.ts)
- [server/src/__tests__/plugin-config-startup-delivery.test.ts](server/src/__tests__/plugin-config-startup-delivery.test.ts)
- [server/src/__tests__/plugin-database.test.ts](server/src/__tests__/plugin-database.test.ts)
- [server/src/__tests__/plugin-environment-driver-selection.test.ts](server/src/__tests__/plugin-environment-driver-selection.test.ts)
- [server/src/__tests__/plugin-execution-workspace-bridge.test.ts](server/src/__tests__/plugin-execution-workspace-bridge.test.ts)
- [server/src/__tests__/plugin-install-autobuild.test.ts](server/src/__tests__/plugin-install-autobuild.test.ts)
- [server/src/__tests__/plugin-install-guard.test.ts](server/src/__tests__/plugin-install-guard.test.ts)
- [server/src/__tests__/plugin-install-route-security.test.ts](server/src/__tests__/plugin-install-route-security.test.ts)
- [server/src/__tests__/plugin-loader-error-retry.test.ts](server/src/__tests__/plugin-loader-error-retry.test.ts)
- [server/src/__tests__/plugin-organization-switcher.test.ts](server/src/__tests__/plugin-organization-switcher.test.ts)
- [server/src/__tests__/plugin-routes-authz.test.ts](server/src/__tests__/plugin-routes-authz.test.ts)
- [server/src/routes/plugins.ts](server/src/routes/plugins.ts)
- [server/src/services/bundled-plugin-package.ts](server/src/services/bundled-plugin-package.ts)
- [server/src/services/distribution-plugin-catalog-capabilities.json](server/src/services/distribution-plugin-catalog-capabilities.json)
- [server/src/services/distribution-plugin-catalog.ts](server/src/services/distribution-plugin-catalog.ts)
- [server/src/services/plugin-capability-validator.ts](server/src/services/plugin-capability-validator.ts)
- [server/src/services/plugin-environment-driver.ts](server/src/services/plugin-environment-driver.ts)
- [server/src/services/plugin-install-guard.ts](server/src/services/plugin-install-guard.ts)
- [server/src/services/plugin-loader.ts](server/src/services/plugin-loader.ts)
- [server/src/services/plugin-registry.ts](server/src/services/plugin-registry.ts)
- [ui/src/api/plugins.ts](ui/src/api/plugins.ts)
- [ui/src/components/PluginOrganizationSwitcher.test.tsx](ui/src/components/PluginOrganizationSwitcher.test.tsx)
- [ui/src/components/PluginOrganizationSwitcher.tsx](ui/src/components/PluginOrganizationSwitcher.tsx)
- [ui/src/components/task-side-panel/TaskSidePanel.test.tsx](ui/src/components/task-side-panel/TaskSidePanel.test.tsx)
- [ui/src/components/task-side-panel/TaskSidePanel.tsx](ui/src/components/task-side-panel/TaskSidePanel.tsx)
- [ui/src/hooks/useTaskPluginPanels.test.tsx](ui/src/hooks/useTaskPluginPanels.test.tsx)
- [ui/src/hooks/useTaskPluginPanels.ts](ui/src/hooks/useTaskPluginPanels.ts)
- [ui/src/pages/PluginManager.tsx](ui/src/pages/PluginManager.tsx)
- [ui/src/pages/PluginPage.tsx](ui/src/pages/PluginPage.tsx)
- [ui/src/plugins/bridge-init.ts](ui/src/plugins/bridge-init.ts)
- [ui/src/plugins/bridge.ts](ui/src/plugins/bridge.ts)
- [ui/src/plugins/slots.tsx](ui/src/plugins/slots.tsx)
- [ui/storybook/stories/documents-artifacts/html-artifacts/03-task-journey.stories.tsx](ui/storybook/stories/documents-artifacts/html-artifacts/03-task-journey.stories.tsx)

</details>



Plugins provide a modular extension mechanism for Paperclip, enabling custom UI components, workspace providers, execution workers, and domain-specific integrations (such as file browsers, LLM wikis, and diff views) without modifying core server logic.

---

## 1. Plugin Discovery and Manifest Resolution

Paperclip discovers plugins by inspecting registered packages and locating their configuration entry points. Each plugin defines its structural layout and distribution artifacts through a `paperclipPlugin` block inside its `package.json`. This block specifies paths to the compiled manifest, the worker entry point, and optional static UI directories.

The `PluginLoader` service [server/src/services/plugin-loader.ts:4-28]() is responsible for discovery, installation, and runtime activation. It scans the local plugin directory (`~/.paperclip/plugins/`) [server/src/services/plugin-loader.ts:86-90]() and `node_modules` for packages matching the `paperclip-plugin-*` naming convention [server/src/services/plugin-loader.ts:78-78](). Bundled plugins are resolved via `resolveBundledPluginRuntimeLoader` [server/src/services/plugin-loader.ts:1-1]().

```mermaid
graph TD
    subgraph "Filesystem / Workspace"
        A["package.json"] -->|"`paperclipPlugin` block"| B["PaperclipPluginManifestV1"]
        B -->|"`workerEntrypoint`"| C["Worker Script"]
        B -->|"`uiEntrypoint`"| D["UI Directory"]
    end
    subgraph "Runtime Plugin Loader"
        C --> F["PluginLoader.activatePlugin()"]
        D --> F
        F --> G["pluginRegistryService (server/src/services/plugin-registry.ts)"]
    end
```
Sources: [server/src/services/plugin-loader.ts:4-28](), [server/src/services/plugin-loader.ts:78-90](), [server/src/services/plugin-loader.ts:1-1](), [server/src/services/plugin-registry.ts:59-70]()

---

## 2. Validation and SDK Schema Contracts

Plugin configurations, communication protocols, and extension contracts are validated at load time using Zod schemas provided by the `@paperclipai/shared` package. The `pluginManifestValidator` [server/src/services/plugin-loader.ts:45-45]() and `pluginCapabilityValidator` [server/src/services/plugin-loader.ts:46-46]() ensure strict

---

# Page: Govern and Diagnose

# Govern and Diagnose

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/sentry-contract.yml](.github/workflows/sentry-contract.yml)
- [doc/LOW-TRUST-PRESETS.md](doc/LOW-TRUST-PRESETS.md)
- [doc/observability.md](doc/observability.md)
- [doc/plans/2026-10-15-retained-reader-query-batches.md](doc/plans/2026-10-15-retained-reader-query-batches.md)
- [packages/paperclip-runner/src/drivers/acpx/provider-failure.ts](packages/paperclip-runner/src/drivers/acpx/provider-failure.ts)
- [packages/paperclip-runner/src/drivers/opencode/provider-failure.ts](packages/paperclip-runner/src/drivers/opencode/provider-failure.ts)
- [packages/paperclip-runner/src/drivers/provider-failure.test.ts](packages/paperclip-runner/src/drivers/provider-failure.test.ts)
- [server/scripts/benchmark-workspace-admission.ts](server/scripts/benchmark-workspace-admission.ts)
- [server/src/__tests__/authorization-service.test.ts](server/src/__tests__/authorization-service.test.ts)
- [server/src/__tests__/issue-agent-mutation-ownership-routes.test.ts](server/src/__tests__/issue-agent-mutation-ownership-routes.test.ts)
- [server/src/__tests__/issues-goal-context-routes.test.ts](server/src/__tests__/issues-goal-context-routes.test.ts)
- [server/src/__tests__/low-trust-red-team-routes.test.ts](server/src/__tests__/low-trust-red-team-routes.test.ts)
- [server/src/__tests__/native-run-projection-work.test.ts](server/src/__tests__/native-run-projection-work.test.ts)
- [server/src/__tests__/repository-root-reader-queries.test.ts](server/src/__tests__/repository-root-reader-queries.test.ts)
- [server/src/__tests__/run-failure-sentry-real-sdk.test.ts](server/src/__tests__/run-failure-sentry-real-sdk.test.ts)
- [server/src/__tests__/run-failure-sentry.test.ts](server/src/__tests__/run-failure-sentry.test.ts)
- [server/src/__tests__/sentry-dynamic-import-provenance.test.ts](server/src/__tests__/sentry-dynamic-import-provenance.test.ts)
- [server/src/__tests__/sentry.test.ts](server/src/__tests__/sentry.test.ts)
- [server/src/__tests__/task-workspace-repositories-persistence.test.ts](server/src/__tests__/task-workspace-repositories-persistence.test.ts)
- [server/src/__tests__/task-workspace-source-copy-privacy.test.ts](server/src/__tests__/task-workspace-source-copy-privacy.test.ts)
- [server/src/sentry-dynamic-import-provenance.ts](server/src/sentry-dynamic-import-provenance.ts)
- [server/src/sentry.ts](server/src/sentry.ts)
- [server/src/services/__tests__/run-failure-diagnostics.test.ts](server/src/services/__tests__/run-failure-diagnostics.test.ts)
- [server/src/services/__tests__/run-failure-report-project-access.test.ts](server/src/services/__tests__/run-failure-report-project-access.test.ts)
- [server/src/services/__tests__/run-failure-report.test.ts](server/src/services/__tests__/run-failure-report.test.ts)
- [server/src/services/adapter-execution-control.test.ts](server/src/services/adapter-execution-control.test.ts)
- [server/src/services/adapter-execution-control.ts](server/src/services/adapter-execution-control.ts)
- [server/src/services/adapter-stop-timeout.ts](server/src/services/adapter-stop-timeout.ts)
- [server/src/services/authorization.ts](server/src/services/authorization.ts)
- [server/src/services/execution-workspace-repositories.ts](server/src/services/execution-workspace-repositories.ts)
- [server/src/services/execution-workspace-source-roots.ts](server/src/services/execution-workspace-source-roots.ts)
- [server/src/services/low-trust-runtime-containment.ts](server/src/services/low-trust-runtime-containment.ts)
- [server/src/services/native-runtime/native-provider-failure-evidence.ts](server/src/services/native-runtime/native-provider-failure-evidence.ts)
- [server/src/services/native-runtime/native-provider-failure.integration.test.ts](server/src/services/native-runtime/native-provider-failure.integration.test.ts)
- [server/src/services/native-runtime/native-provider-failure.test.ts](server/src/services/native-runtime/native-provider-failure.test.ts)
- [server/src/services/native-runtime/native-provider-failure.ts](server/src/services/native-runtime/native-provider-failure.ts)
- [server/src/services/native-runtime/native-run-failure-explanation.test.ts](server/src/services/native-runtime/native-run-failure-explanation.test.ts)
- [server/src/services/native-runtime/native-run-failure-explanation.ts](server/src/services/native-runtime/native-run-failure-explanation.ts)
- [server/src/services/native-runtime/native-run-projection.ts](server/src/services/native-runtime/native-run-projection.ts)
- [server/src/services/run-failure-diagnostics.ts](server/src/services/run-failure-diagnostics.ts)
- [server/src/services/run-failure-report.ts](server/src/services/run-failure-report.ts)
- [server/src/services/trust-preset-resolver.ts](server/src/services/trust-preset-resolver.ts)

</details>



The purpose of this page is to provide contributors with an evidence-first investigation map for authorization, spend, work state, and deliverable failures within the Paperclip control plane. Company isolation, checkout atomicity, governed approvals, budget enforcement, and mutation audit history are managed directly by the server control plane. 

As a parent page, this chapter provides a high-level overview of the control and diagnostic subsystems. For full details on each sub-topic, refer to the respective child pages linked below.

```mermaid
graph TD
    sub1["6.1 Authentication, Authorization, and Company Isolation"]
    sub2["6.2 Budgets, Costs, and Usage"]
    sub3["6.3 Documents, Artifacts, and Storage"]
    sub4["6.4 Run Logs, Observability, and Telemetry"]
    sub5["6.5 Instance Settings, Feature Gates, and Idle Sleep"]
    sub6["6.6 Activity Audit History"]

    Parent["Govern and Diagnose"] --> sub1
    Parent --> sub2
    Parent --> sub3
    Parent --> sub4
    Parent --> sub5
    Parent --> sub6

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
Sources: [server/src/services/authorization.ts:62-131](), [doc/observability.md:3-16]()

---

## 6.1 Authentication, Authorization, and Company Isolation

Incoming requests are securely mapped to an authenticated `AuthorizationActor` before any action can be executed [server/src/services/authorization.ts:62-92](). The system enforces strict multi-company isolation boundaries, ensuring that API tokens, actor keys, and session cookies cannot cross company lines or bypass resource and action permission checks [server/src/services/authorization.ts:1-25](). Provider-level permission settings do not substitute for internal Paperclip authority or access control boundaries.

For details, see [Authentication, Authorization, and Company Isolation](#6.1).

Sources: [server/src/services/authorization.ts:62-131](), [server/src/services/authorization.ts:1-25]()

---

## 6.2 Budgets, Costs, and Usage

Execution runs consume LLM tokens and incur measurable resource costs. The control plane tracks usage metrics and attributes them directly to specific agents, projects, and companies. When budgets are exhausted or usage limits are breached, execution runs are automatically gated, requiring manual operator intervention or policy adjustment to proceed. The `paperclip.budgets` OpenTelemetry tracer records budget lifecycle events such as `budget.admission.evaluate` and `budget.accounting.transaction` [doc/observability.md:46-51]().

For details, see [Budgets, Costs, and Usage](#6.2).

Sources: [doc/observability.md:46-51]()

---

## 6.3 Documents, Artifacts, and Storage

Raw files generated by agent sessions must be promoted into durable, authorized, and inspectable work products rather than relying on transient local files or unverified transcript claims. The system securely stores and indexes deliverables so they are accessible through the board UI and review workflows. Work product services handle the lifecycle of creating, updating, and querying these durable artifacts [server/src/__tests__/issue-agent-mutation-ownership-routes.test.ts:69-76]().

For details, see [Documents, Artifacts, and Storage](#6.3).

Sources: [server/src/__tests__/issue-agent-mutation-ownership-routes.test.ts:69-76]()

---

## 6.4 Run Logs, Observability, and Telemetry

Troubleshooting requires a clear understanding of where diagnostic data flows. Paperclip separates diagnostics into distinct paths: local run logs stored in durable database tables (`heartbeat_run_events`), operator-configured OpenTelemetry observability, and opt-out first-party telemetry. Each path addresses a unique operational question without intermingling sensitive work products.

### Observability Data Flow

```mermaid
graph TD
    Server[Paperclip Server] --> OTelAPI{OpenTelemetry API};
    OTelAPI --> OTelSDK{OpenTelemetry SDK};
    OTelSDK --> Exporter{OTLP Exporter};
    Exporter --> Destination[OTLP Collector/Destination];

    subgraph LocalDiagnostics
        Server --> LocalEvents[heartbeat_run_events Table];
        Server --> Timing[Server-Timing Headers];
    end

    subgraph FirstPartyTelemetry
        Server --> Telemetry[Telemetry Data Contract];
    end

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
Sources: [doc/observability.md:3-16](), [doc/observability.md:93-96]()

OpenTelemetry is opt-in and produces traces only, with no metrics or logs exported by this integration [doc/observability.md:9-10](). The `@opentelemetry/api` is a normal dependency, but the SDK and exporters are optional peer dependencies loaded dynamically when `OTEL_EXPORTER_OTLP_ENDPOINT` is set [doc/observability.md:13-24](). Run failure diagnostics are collected by `collectRunFailureDiagnostics` [server/src/services/run-failure-diagnostics.ts:5]() and reported via `reportRunFailure` [server/src/services/run-failure-report.ts:32](), which captures events to Sentry if configured [server/src/sentry.ts:130]().

For details, see [Run Logs, Observability, and Telemetry](#6.4).

Sources: [doc/observability.md:9-16](), [server/src/services/run-failure-diagnostics.ts:5](), [server/src/services/run-failure-report.ts:32](), [server/src/sentry.ts:130]()

---

## 6.5 Instance Settings, Feature Gates, and Idle Sleep

Instance-level settings and feature catalogs govern global behavior across companies and runners. Experimental gates are resolved dynamically at runtime, allowing operators to safely test new features. Additionally, idle-sleep safety logic monitors system activity to determine when an instance may safely pause or sleep without disrupting active workloads.

For details, see [Instance Settings, Feature Gates, and Idle Sleep](#6.5).

Sources: [server/src/__tests__/issues-goal-context-routes.test.ts:67-76]()

---

## 6.6 Activity Audit History

The activity audit history path captures critical mutations across the system, recording who performed an action, when it occurred, and the impacted entities. These records are queried and rendered independently for compliance and review. Audit history is strictly separated from transient run logs, diagnostic telemetry, and task deliverables.

For details, see [Activity Audit History](#6.6).

Sources: [server/src/__tests__/low-trust-red-team-routes.test.ts:10-11]()

---

# Page: Authentication, Authorization, and Company Isolation

# Authentication, Authorization, and Company Isolation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/paperclip-dev-workspace-run-verify-fix/SKILL.md](.agents/skills/paperclip-dev-workspace-run-verify-fix/SKILL.md)
- [.github/workflows/backup-checkpoint-qualification.yml](.github/workflows/backup-checkpoint-qualification.yml)
- [cli/src/__tests__/env-lab.test.ts](cli/src/__tests__/env-lab.test.ts)
- [cli/src/commands/env-lab.ts](cli/src/commands/env-lab.ts)
- [doc/CUSTOMER-SUCCESS-INSPECTION.md](doc/CUSTOMER-SUCCESS-INSPECTION.md)
- [doc/DEPLOYMENT-MODES.md](doc/DEPLOYMENT-MODES.md)
- [doc/LOW-TRUST-PRESETS.md](doc/LOW-TRUST-PRESETS.md)
- [doc/plans/2026-10-06-customer-success-inspection.md](doc/plans/2026-10-06-customer-success-inspection.md)
- [doc/plans/2026-10-15-retained-reader-query-batches.md](doc/plans/2026-10-15-retained-reader-query-batches.md)
- [packages/db/src/backup-lib-binary.test.ts](packages/db/src/backup-lib-binary.test.ts)
- [packages/db/src/better-auth-account-issuer-migration.test.ts](packages/db/src/better-auth-account-issuer-migration.test.ts)
- [packages/db/src/migrations/0230_better_auth_account_issuer.sql](packages/db/src/migrations/0230_better_auth_account_issuer.sql)
- [packages/db/src/migrations/0465_better_auth_account_identity.sql](packages/db/src/migrations/0465_better_auth_account_identity.sql)
- [packages/db/src/schema/auth.ts](packages/db/src/schema/auth.ts)
- [packages/shared/src/customer-success.ts](packages/shared/src/customer-success.ts)
- [packages/shared/src/issue-references.test.ts](packages/shared/src/issue-references.test.ts)
- [packages/shared/src/issue-references.ts](packages/shared/src/issue-references.ts)
- [server/scripts/benchmark-workspace-admission.ts](server/scripts/benchmark-workspace-admission.ts)
- [server/scripts/lib/backup-qualification.ts](server/scripts/lib/backup-qualification.ts)
- [server/scripts/qualify-idle-database-backup.ts](server/scripts/qualify-idle-database-backup.ts)
- [server/src/__tests__/agent-auth-jwt.test.ts](server/src/__tests__/agent-auth-jwt.test.ts)
- [server/src/__tests__/agent-auth-middleware.test.ts](server/src/__tests__/agent-auth-middleware.test.ts)
- [server/src/__tests__/auth-session-route.test.ts](server/src/__tests__/auth-session-route.test.ts)
- [server/src/__tests__/authorization-service.test.ts](server/src/__tests__/authorization-service.test.ts)
- [server/src/__tests__/better-auth-credential-signup.integration.test.ts](server/src/__tests__/better-auth-credential-signup.integration.test.ts)
- [server/src/__tests__/better-auth.test.ts](server/src/__tests__/better-auth.test.ts)
- [server/src/__tests__/board-mutation-guard.test.ts](server/src/__tests__/board-mutation-guard.test.ts)
- [server/src/__tests__/board-skill-ui-guidance.test.ts](server/src/__tests__/board-skill-ui-guidance.test.ts)
- [server/src/__tests__/cloud-tenant-actor-round-trips.test.ts](server/src/__tests__/cloud-tenant-actor-round-trips.test.ts)
- [server/src/__tests__/cloud-tenant-transient-db-retry.test.ts](server/src/__tests__/cloud-tenant-transient-db-retry.test.ts)
- [server/src/__tests__/customer-success-cloud.test.ts](server/src/__tests__/customer-success-cloud.test.ts)
- [server/src/__tests__/customer-success.test.ts](server/src/__tests__/customer-success.test.ts)
- [server/src/__tests__/database-backup-checkpoint-qualification.integration.ts](server/src/__tests__/database-backup-checkpoint-qualification.integration.ts)
- [server/src/__tests__/database-backup-owner.test.ts](server/src/__tests__/database-backup-owner.test.ts)
- [server/src/__tests__/database-backup-qualification-guards.test.ts](server/src/__tests__/database-backup-qualification-guards.test.ts)
- [server/src/__tests__/database-backup-restore-guard.integration.ts](server/src/__tests__/database-backup-restore-guard.integration.ts)
- [server/src/__tests__/fixtures/database-backup-worker.ts](server/src/__tests__/fixtures/database-backup-worker.ts)
- [server/src/__tests__/issue-agent-mutation-ownership-routes.test.ts](server/src/__tests__/issue-agent-mutation-ownership-routes.test.ts)
- [server/src/__tests__/issue-identifier-routes.test.ts](server/src/__tests__/issue-identifier-routes.test.ts)
- [server/src/__tests__/issues-goal-context-routes.test.ts](server/src/__tests__/issues-goal-context-routes.test.ts)
- [server/src/__tests__/local-agent-process-boundary.test.ts](server/src/__tests__/local-agent-process-boundary.test.ts)
- [server/src/__tests__/low-trust-red-team-routes.test.ts](server/src/__tests__/low-trust-red-team-routes.test.ts)
- [server/src/__tests__/multilingual-issues-routes.test.ts](server/src/__tests__/multilingual-issues-routes.test.ts)
- [server/src/__tests__/principal-access-compatibility.test.ts](server/src/__tests__/principal-access-compatibility.test.ts)
- [server/src/__tests__/repository-root-reader-queries.test.ts](server/src/__tests__/repository-root-reader-queries.test.ts)
- [server/src/__tests__/task-workspace-repositories-persistence.test.ts](server/src/__tests__/task-workspace-repositories-persistence.test.ts)
- [server/src/__tests__/task-workspace-source-copy-privacy.test.ts](server/src/__tests__/task-workspace-source-copy-privacy.test.ts)
- [server/src/agent-auth-jwt.ts](server/src/agent-auth-jwt.ts)
- [server/src/auth/better-auth.ts](server/src/auth/better-auth.ts)
- [server/src/board-claim.ts](server/src/board-claim.ts)
- [server/src/middleware/auth.ts](server/src/middleware/auth.ts)
- [server/src/middleware/board-mutation-guard.ts](server/src/middleware/board-mutation-guard.ts)
- [server/src/middleware/cloud-tenant-actor.test.ts](server/src/middleware/cloud-tenant-actor.test.ts)
- [server/src/middleware/local-agent-process-boundary.ts](server/src/middleware/local-agent-process-boundary.ts)
- [server/src/services/__tests__/run-failure-report-project-access.test.ts](server/src/services/__tests__/run-failure-report-project-access.test.ts)
- [server/src/services/authorization.ts](server/src/services/authorization.ts)
- [server/src/services/execution-workspace-repositories.ts](server/src/services/execution-workspace-repositories.ts)
- [server/src/services/execution-workspace-source-roots.ts](server/src/services/execution-workspace-source-roots.ts)
- [server/src/services/low-trust-runtime-containment.ts](server/src/services/low-trust-runtime-containment.ts)
- [server/src/services/principal-access-compatibility.ts](server/src/services/principal-access-compatibility.ts)
- [server/src/services/trust-preset-resolver.ts](server/src/services/trust-preset-resolver.ts)
- [server/src/types/express.d.ts](server/src/types/express.d.ts)
- [skills/paperclip-board/SKILL.md](skills/paperclip-board/SKILL.md)
- [ui/src/lib/websocket.test.ts](ui/src/lib/websocket.test.ts)
- [ui/src/lib/websocket.ts](ui/src/lib/websocket.ts)
- [ui/src/pages/AgentDetail.log-visibility.test.tsx](ui/src/pages/AgentDetail.log-visibility.test.tsx)
- [ui/src/pages/AgentDetail.production.tsx](ui/src/pages/AgentDetail.production.tsx)
- [ui/src/pages/BoardClaim.tsx](ui/src/pages/BoardClaim.tsx)

</details>



This page explains the control plane architecture responsible for turning incoming HTTP requests or background events into authenticated actors, isolating execution and data by company boundaries, and enforcing resource-level and action-level permissions across the `@paperclipai/server` and `@paperclipai/db` packages.

---

## 1. Purpose and Scope

The authentication and authorization subsystem ensures that:
- Every incoming request or daemon event establishes a valid execution context.
- Data access and mutations are strictly scoped to the active organization (`company_id`).
- Administrative and agent actions are verified against role and capability policies before execution.

This subsystem acts as the security perimeter for the control plane, separating multi-tenant workspaces, preventing privilege escalation between agents and human operators, and maintaining an immutable audit history of mutations.

Sources: [server/src/middleware/auth.ts:1-37](), [server/src/services/authorization.ts:62-92]()

---

## 2. Identity, Actors, and Authentication Flow

Incoming requests enter the server through HTTP endpoints or CLI/daemon channels. The authentication middleware inspects request headers, bearer tokens, or session cookies to resolve an identity into an authoritative `AuthorizationActor` structure defined in `server/src/services/authorization.ts` [server/src/services/authorization.ts:62-92]().

```mermaid
graph TD
    IncomingRequest["IncomingRequest"] --> AuthMiddleware["AuthMiddleware (server/src/middleware/auth.ts)"]
    AuthMiddleware --> TokenOrSessionValidation["TokenOrSessionValidation"]
    TokenOrSessionValidation -->|Valid| ResolveActorContext["ResolveActorContext (resolveRequestRunIdentity)"]
    TokenOrSessionValidation -->|Invalid| Unauthorized401["Unauthorized401 (unauthorized)"]
    ResolveActorContext --> AuthorizationActor["AuthorizationActor (server/src/services/authorization.ts)"]
    AuthorizationActor --> RequestHandlers["RequestHandlers (Express Routers)"]

    subgraph "Server Control Plane"
        AuthMiddleware
        TokenOrSessionValidation
        ResolveActorContext
        AuthorizationActor
        RequestHandlers
    end
```
*Figure 1: Authentication data flow from an incoming request to a resolved actor context mapping code entities.*

Sources: [server/src/middleware/auth.ts:1-37](), [server/src/services/authorization.ts:62-92]()

### Actor Resolution and Session Types
An `AuthorizationActor` can represent multiple entity types within the system [server/src/services/authorization.ts:62-92]():
1.  **Human User (`type: "board"`):** Authenticated via session cookies managed by Better Auth [server/src/auth/better-auth.ts:3-12]() or personal access tokens. Their `userId`, session ID, and active company memberships are loaded via `loadActiveUserCompanyMemberships` [server/src/middleware/auth.ts:107-122]().
2.  **Agent / Service Account (`type: "agent"`):** Authenticated via scoped API keys (`agentApiKeys` table) or internal agent JWTs verified by `verifyLocalAgentJwt` [server/src/middleware/auth.ts:25-25](). Their `agentId`, `companyId`, `keyId`, `keyScope`, and `runId` are resolved [server/src/services/authorization.ts:62-92]().
3.  **System / Daemon (`type: "none"`):** Used for internal operations where no specific user or agent context is required.

In `local_trusted` deployment mode [doc/DEPLOYMENT-MODES.md:81-87](), loopback requests receive implicit board access unless originating from inside an agent run's process tree, which must authenticate with its own credentials [doc/DEPLOYMENT-MODES.md:86-86]().

Sources: [server/src/middleware/auth.ts:25-25](), [server/src/middleware/auth.ts:107-122](), [server/src/services/authorization.ts:62-92](), [server/src/auth/better-auth.ts:3-12](), [doc/DEPLOYMENT-MODES.md:81-87]()

---

## 3. Company Isolation and Multi-Tenant Boundaries

Paperclip enforces multi-company isolation at the persistence and query builder layers. Every primary business entity—including companies, agents, issues, projects, and principal permission grants—must be anchored to a `companyId`.

```mermaid
graph TD
    subgraph "Database Layer @paperclipai/db"
        PostgreSQL["PostgreSQL DB (createDb)"]
        companiesTable["companies"]
        agentsTable["agents"]
        issuesTable["issues"]
        projectsTable["projects"]
        companyMembershipsTable["companyMemberships"]
        principalPermissionGrantsTable["principalPermissionGrants"]
        companiesTable --- agentsTable
        companiesTable --- issuesTable
        companiesTable --- projectsTable
        companiesTable --- companyMembershipsTable
        companiesTable --- principalPermissionGrantsTable
    end

    subgraph "Server Control Plane @paperclipai/server"
        AuthorizationActor["AuthorizationActor (server/src/services/authorization.ts)"] -->|companyId| DrizzleQB["Drizzle ORM QueryBuilder"]
        DrizzleQB -->|WHERE companyId = actor.companyId| PostgreSQL
        AuthorizationService["authorizationService.decide (server/src/services/authorization.ts)"] -->|Enforces Company Scope| DrizzleQB
    end
```
*Figure 2: Persistence-level company isolation enforced through query injection and authorization boundaries.*

### Isolation Invariants
-   **No Cross-Company Queries:** All repository and service methods require an active `companyId` filter. Drizzle ORM queries explicitly scope records by organization [server/src/services/authorization.ts:1-27]().
-   **Foreign Key Scoping:** Tables like `agents`, `issues`, `projects`, `companyMemberships`, and `principalPermissionGrants` all require a `companyId` foreign key reference [server/src/__tests__/authorization-service.test.ts:5-18]().
-   **Workspace Separation:** Local and remote execution environments (`executionWorkspaces`) are isolated to prevent cross-tenant workspace access [server/src/services/authorization.ts:18-18]().

Sources: [server/src/services/authorization.ts:1-27](), [server/src/__tests__/authorization-service.test.ts:5-18]()

---

## 4. Authorization and Action Enforcement

Once an actor and company context are established, authorization rules determine whether the actor can perform a requested action on a target resource. The `authorizationService.decide` function [server/src/services/authorization.ts:25-30]() is the central entry point for evaluating permissions.

```mermaid
graph TD
    Actor["AuthorizationActor"] --> Decide["authorizationService.

---

# Page: Budgets, Costs, and Usage

# Budgets, Costs, and Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/shared/src/types/cost.ts](packages/shared/src/types/cost.ts)
- [server/src/__tests__/admission-independent-of-cleanup.test.ts](server/src/__tests__/admission-independent-of-cleanup.test.ts)
- [server/src/__tests__/budget-enforcement-scoping.test.ts](server/src/__tests__/budget-enforcement-scoping.test.ts)
- [server/src/__tests__/budget-evaluation-work.test.ts](server/src/__tests__/budget-evaluation-work.test.ts)
- [server/src/__tests__/budget-policy-write-contention.test.ts](server/src/__tests__/budget-policy-write-contention.test.ts)
- [server/src/__tests__/budgets-service.test.ts](server/src/__tests__/budgets-service.test.ts)
- [server/src/__tests__/closed-native-receipt-accounting.test.ts](server/src/__tests__/closed-native-receipt-accounting.test.ts)
- [server/src/__tests__/companies-service.test.ts](server/src/__tests__/companies-service.test.ts)
- [server/src/__tests__/cost-data-quality.test.ts](server/src/__tests__/cost-data-quality.test.ts)
- [server/src/__tests__/costs-service.test.ts](server/src/__tests__/costs-service.test.ts)
- [server/src/__tests__/heartbeat-native-stop-before-admission.test.ts](server/src/__tests__/heartbeat-native-stop-before-admission.test.ts)
- [server/src/__tests__/heartbeat-refused-assignment-wake.test.ts](server/src/__tests__/heartbeat-refused-assignment-wake.test.ts)
- [server/src/__tests__/helpers/hoist-module-graph.ts](server/src/__tests__/helpers/hoist-module-graph.ts)
- [server/src/routes/costs.ts](server/src/routes/costs.ts)
- [server/src/services/accounting-integrity.ts](server/src/services/accounting-integrity.ts)
- [server/src/services/accounting-transaction.ts](server/src/services/accounting-transaction.ts)
- [server/src/services/agent-deletion.ts](server/src/services/agent-deletion.ts)
- [server/src/services/agents.ts](server/src/services/agents.ts)
- [server/src/services/budget-evaluation-work.ts](server/src/services/budget-evaluation-work.ts)
- [server/src/services/budget-exposure.ts](server/src/services/budget-exposure.ts)
- [server/src/services/budget-reservations.ts](server/src/services/budget-reservations.ts)
- [server/src/services/budgets.ts](server/src/services/budgets.ts)
- [server/src/services/companies.ts](server/src/services/companies.ts)
- [server/src/services/company-deletion.ts](server/src/services/company-deletion.ts)
- [server/src/services/costs.ts](server/src/services/costs.ts)
- [server/src/services/heartbeat/legacy-process-settlement.test.ts](server/src/services/heartbeat/legacy-process-settlement.test.ts)
- [server/src/services/heartbeat/legacy-process-settlement.ts](server/src/services/heartbeat/legacy-process-settlement.ts)
- [server/src/services/hot-restart.ts](server/src/services/hot-restart.ts)
- [server/src/services/quota-windows.ts](server/src/services/quota-windows.ts)
- [server/src/services/run-accounting-contention.test.ts](server/src/services/run-accounting-contention.test.ts)
- [server/src/services/run-cost-accounting.test.ts](server/src/services/run-cost-accounting.test.ts)
- [server/src/services/run-cost-accounting.ts](server/src/services/run-cost-accounting.ts)
- [server/src/services/usage-receipts-read.test.ts](server/src/services/usage-receipts-read.test.ts)
- [server/src/services/usage-receipts.ts](server/src/services/usage-receipts.ts)
- [ui/src/api/costs.ts](ui/src/api/costs.ts)
- [ui/src/components/ProviderQuotaCard.tsx](ui/src/components/ProviderQuotaCard.tsx)
- [ui/src/hooks/useDateRange.ts](ui/src/hooks/useDateRange.ts)
- [ui/src/pages/Companies.tsx](ui/src/pages/Companies.tsx)
- [ui/src/pages/Costs.tsx](ui/src/pages/Costs.tsx)

</details>



This page covers the control plane mechanics that track resource consumption, attribute inference costs and execution time, evaluate financial thresholds, and gate agent execution when budgets are exceeded or require operator intervention.

---

## Purpose and Scope

The budget and cost attribution subsystem owns the collection of usage metrics (such as token counts, API call latencies, and execution durations), maps them to financial costs based on configured model pricing tiers, and enforces budget policies across companies, projects, and agent rosters. It integrates directly with execution gating to prevent runaway loops or unexpected financial spend.

Sources: [server/src/services/budgets.ts:1-120](), [server/src/services/costs.ts:1-120]()

---

## Usage Tracking and Cost Attribution

During agent execution runs, telemetry and usage payloads report metrics back to the control plane. These payloads include prompt tokens, completion tokens, tool invocation counts, and wall-clock execution time. 

The system attributes these usage metrics to specific entities:
- **Run Entity**: Records raw token counts and duration for a single execution session (`heartbeatRuns`) [server/src/services/run-cost-accounting.ts:1-60]().
- **Agent Entity**: Aggregates usage across all historical runs for an assigned agent.
- **Project & Company Entity**: Rolls up total capital expenditure and token consumption across organizational boundaries for reporting and budget checks (`costEvents`) [server/src/services/costs.ts:65-119]().

The `costEvents` table stores individual cost events. The `createCostEventInTransaction` function [server/src/services/costs.ts:65-120]() handles atomic ingestion of cost receipts, deduplicating via `receiptFingerprint` [server/src/services/costs.ts:80-96]().

```mermaid
graph TD
    subgraph "Natural Language Space"
      A["Agent Execution Run"] --> B["Token Consumption & API Costs"]
      B --> C["Company Budget Ledger"]
    end
    subgraph "Code Entity Space"
      D["heartbeatRuns"] --> E["createCostEventInTransaction"]
      E --> F["costEvents"]
      F --> G["computeObservedSpend"]
      G --> H["companies.spentMonthlyCents"]
      G --> I["agents.spentMonthlyCents"]
    end
    A -.-> D
    B -.-> E
    C -.-> H
    C -.-> I
```
*Figure 1: Natural Language to Code Entity Space for Usage Attribution*

Sources: [server/src/services/costs.ts:65-120](), [server/src/services/budget-exposure.ts:1-102](), [server/src/services/run-cost-accounting.ts:1-60]()

---

## Budget Configuration and Thresholds

Budgets are hierarchical, flowing down from company-wide financial caps to project allocations and individual agent limits. Each budget configuration specifies:
- **Hard Limit**: The absolute spend threshold that triggers automatic execution gating.
- **Warning Threshold**: The percentage point where the system flags the entity in the operator inbox and emits telemetry alerts (`budgetStatusFromObserved`) [server/src/services/budgets.ts:96-105]().
- **Reset Period**: The cadence (calendar month UTC or lifetime) at which spend counters reset (`resolveWindow`) [server/src/services/budgets.ts:86-94]().

Budget policies are managed by `budgetService` [server/src/services/budgets.ts:26-176]() and stored in the `budgetPolicies` table [server/src/services/budgets.ts:14-25](). Exposure calculations sum ledger data, active reservations, and unpriced run estimates using `computeObservedSpend` [server/src/services/budget-exposure.ts:75-102]().

```mermaid
sequenceDiagram
    participant O as "Operator / UI"
    participant S as "Server Control Plane"
    participant D as "@paperclipai/db"

    O->>S: "Configure Budget Limits (Company/Project/Agent)"
    S->>S: "budgetService.upsertPolicy()"
    S->>D: "INSERT/UPDATE budgetPolicies"
    Note over S,D: "Validation checks spend limits against current ledger"
    D-->>S: "Acknowledgment"
    S-->>O: "Budget Active"
```
*Figure 2: Budget Configuration and Persistence Flow*

Sources: [server/src/services/budgets.ts:26-176](), [server/src/services/budget-exposure.ts:75-102](), [server/src/services/costs.ts:1-120]()

---

## Execution Gating and Enforcement

Before any agent run is scheduled or authorized to execute, the control plane evaluates active budget constraints. If cumulative spend for the target scope exceeds the configured hard limit, the runner rejects the execution request, transitions the task state to a governed wait or failure state, and logs an audit trail event.

The `budgetServiceInTransaction` [server/src/services/budgets.ts:1-50]() is central to budget enforcement. When a hard limit is hit, it triggers `cancelWorkForScope` via `budgetHooks` [server/src/services/budgets.ts:62-76]() which interacts with `heartbeatService` to halt pending runs and create `budgetIncidents` [server/src/services/budgets.ts:18]().

```mermaid
graph TD
    subgraph "Natural Language Space"
      G["Task Execution Request"] --> H["Check Budget Limits"]
      H -->|Within Budget| I["Authorize Run"]
      H -->|Exceeded Limit| J["Gate Execution & Notify Operator"]
    end
    subgraph "Code Entity Space"
      K["heartbeatService"] --> L["budgetServiceInTransaction"]
      L -->|Allowed| M["Run Dispatcher"]
      L -->|Blocked| N["cancelBudgetScopeWork"]
      N --> O["budgetIncidents"]
      N --> P["heartbeatRuns (Cancelled)"]
    end
    G -.-> K
    H -.-> L
    I -.-> M
    J -.-> N
```
*Figure 3: Natural Language to Code Entity Space for Execution Gating*

Sources: [server/src/services/budgets.ts:1-120](), [server/src/routes/costs.ts:70-90](), [server/src/services/run-cost-accounting.ts:1-50]()

---

## Operator Actions and Escalations

When an execution gate trips due to budget exhaustion or accounting pending states, the system ensures that work does not silently fail or continue unchecked:
1. **Inbox Notification**: Flags the budget violation in the operator's attention stream.
2. **Review Queue Hold**: Pauses dependent continuations and routines until an operator manually increases the budget cap or overrides the constraint.
3. **Audit Trail**: Records the exact trigger condition, timestamp, and actor identity for accountability and cost governance (`logActivity`) [server/src/services/budgets.ts:42]().

Budget incidents are recorded in the `budgetIncidents` table [server/src/services/budgets.ts:18](). The UI components under `ui/src/pages/Costs.tsx` (such as `BudgetIncidentCard` and `BudgetPolicyCard`) render these incidents and allow operators to inspect financial metrics and resolve incidents [ui/src/pages/Costs.tsx:28-35](). Late receipts and unpriced usage are reconciled through background tasks like `reconcileRunCosts` [server/src/services/run-cost-accounting.ts:1-21]().

Sources: [server/src/services/budgets.ts:18-46](), [ui/src/pages/Costs.tsx:1-48](), [server/src/services/run-cost-accounting.ts:1-25]()

---

# Page: Documents, Artifacts, and Storage

# Documents, Artifacts, and Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/shared/src/dot-invitations.ts](packages/shared/src/dot-invitations.ts)
- [packages/shared/src/types/work-product.ts](packages/shared/src/types/work-product.ts)
- [packages/shared/src/validators/work-product.test.ts](packages/shared/src/validators/work-product.test.ts)
- [packages/shared/src/validators/work-product.ts](packages/shared/src/validators/work-product.ts)
- [server/scripts/benchmark-workspace-snapshot-crypto.ts](server/scripts/benchmark-workspace-snapshot-crypto.ts)
- [server/src/__tests__/attachment-types.test.ts](server/src/__tests__/attachment-types.test.ts)
- [server/src/__tests__/documents-service.test.ts](server/src/__tests__/documents-service.test.ts)
- [server/src/__tests__/dot-invitations.test.ts](server/src/__tests__/dot-invitations.test.ts)
- [server/src/__tests__/issue-attachment-routes.test.ts](server/src/__tests__/issue-attachment-routes.test.ts)
- [server/src/__tests__/storage-local-provider.test.ts](server/src/__tests__/storage-local-provider.test.ts)
- [server/src/__tests__/storage-request-stats.test.ts](server/src/__tests__/storage-request-stats.test.ts)
- [server/src/__tests__/storage-s3-failure-diagnostics.test.ts](server/src/__tests__/storage-s3-failure-diagnostics.test.ts)
- [server/src/__tests__/storage-s3-multipart-backoff.test.ts](server/src/__tests__/storage-s3-multipart-backoff.test.ts)
- [server/src/__tests__/storage-s3-multipart-throttle.test.ts](server/src/__tests__/storage-s3-multipart-throttle.test.ts)
- [server/src/__tests__/storage-s3-multipart.test.ts](server/src/__tests__/storage-s3-multipart.test.ts)
- [server/src/__tests__/storage-s3-request-timeout-retry.test.ts](server/src/__tests__/storage-s3-request-timeout-retry.test.ts)
- [server/src/__tests__/storage-s3-transient-retry.test.ts](server/src/__tests__/storage-s3-transient-retry.test.ts)
- [server/src/attachment-types.ts](server/src/attachment-types.ts)
- [server/src/routes/dot-runner.ts](server/src/routes/dot-runner.ts)
- [server/src/services/documents.ts](server/src/services/documents.ts)
- [server/src/services/remote-workspace-snapshot-storage.test.ts](server/src/services/remote-workspace-snapshot-storage.test.ts)
- [server/src/services/remote-workspace-snapshot-storage.ts](server/src/services/remote-workspace-snapshot-storage.ts)
- [server/src/storage/failure-diagnostics.ts](server/src/storage/failure-diagnostics.ts)
- [server/src/storage/file-crypto-pool.test.ts](server/src/storage/file-crypto-pool.test.ts)
- [server/src/storage/file-crypto-pool.ts](server/src/storage/file-crypto-pool.ts)
- [server/src/storage/local-disk-provider.ts](server/src/storage/local-disk-provider.ts)
- [server/src/storage/request-stats.ts](server/src/storage/request-stats.ts)
- [server/src/storage/s3-failure.ts](server/src/storage/s3-failure.ts)
- [server/src/storage/s3-multipart.ts](server/src/storage/s3-multipart.ts)
- [server/src/storage/s3-provider.ts](server/src/storage/s3-provider.ts)
- [server/src/storage/s3-request-timeout-retry.ts](server/src/storage/s3-request-timeout-retry.ts)
- [server/src/storage/service.ts](server/src/storage/service.ts)
- [server/src/storage/types.ts](server/src/storage/types.ts)
- [ui/src/api/client.test.ts](ui/src/api/client.test.ts)
- [ui/src/api/client.ts](ui/src/api/client.ts)
- [ui/src/components/AgentSetupPrompt.tsx](ui/src/components/AgentSetupPrompt.tsx)
- [ui/src/components/IssueAttachmentsSection.test.tsx](ui/src/components/IssueAttachmentsSection.test.tsx)
- [ui/src/components/IssueAttachmentsSection.tsx](ui/src/components/IssueAttachmentsSection.tsx)
- [ui/src/components/IssueContinuationHandoff.test.tsx](ui/src/components/IssueContinuationHandoff.test.tsx)
- [ui/src/components/IssueContinuationHandoff.tsx](ui/src/components/IssueContinuationHandoff.tsx)
- [ui/src/components/IssueDocumentsSection.test.tsx](ui/src/components/IssueDocumentsSection.test.tsx)
- [ui/src/components/IssueDocumentsSection.tsx](ui/src/components/IssueDocumentsSection.tsx)
- [ui/src/components/artifacts/ArtifactDropzone.tsx](ui/src/components/artifacts/ArtifactDropzone.tsx)
- [ui/src/components/issue-output/IssueOutputSection.test.tsx](ui/src/components/issue-output/IssueOutputSection.test.tsx)
- [ui/src/components/issue-output/IssueOutputSection.tsx](ui/src/components/issue-output/IssueOutputSection.tsx)
- [ui/src/components/issue-output/OutputPrimaryCard.tsx](ui/src/components/issue-output/OutputPrimaryCard.tsx)
- [ui/src/components/new-agent/ExternalAgentInviteContent.tsx](ui/src/components/new-agent/ExternalAgentInviteContent.tsx)
- [ui/src/components/new-agent/ExternalAgentInviteDialog.tsx](ui/src/components/new-agent/ExternalAgentInviteDialog.tsx)
- [ui/src/components/routine-triggers/WebhookFields.tsx](ui/src/components/routine-triggers/WebhookFields.tsx)
- [ui/src/components/task-chat/ComposerFileDropTarget.test.tsx](ui/src/components/task-chat/ComposerFileDropTarget.test.tsx)
- [ui/src/components/task-chat/ComposerFileDropTarget.tsx](ui/src/components/task-chat/ComposerFileDropTarget.tsx)
- [ui/src/lib/document-revisions.test.ts](ui/src/lib/document-revisions.test.ts)
- [ui/src/lib/document-revisions.ts](ui/src/lib/document-revisions.ts)
- [ui/src/lib/file-drop-target.ts](ui/src/lib/file-drop-target.ts)
- [ui/src/lib/issue-attachments.ts](ui/src/lib/issue-attachments.ts)
- [ui/src/lib/issue-output.test.ts](ui/src/lib/issue-output.test.ts)
- [ui/src/lib/issue-output.ts](ui/src/lib/issue-output.ts)
- [ui/src/lib/tenant-session-recovery.test.ts](ui/src/lib/tenant-session-recovery.test.ts)
- [ui/src/lib/tenant-session-recovery.ts](ui/src/lib/tenant-session-recovery.ts)
- [ui/src/pages/apps/chat/GitHubSetupPrompt.test.tsx](ui/src/pages/apps/chat/GitHubSetupPrompt.test.tsx)
- [ui/src/pages/apps/chat/GitHubSetupPrompt.tsx](ui/src/pages/apps/chat/GitHubSetupPrompt.tsx)
- [ui/src/pages/apps/chat/SetupPrompt.tsx](ui/src/pages/apps/chat/SetupPrompt.tsx)
- [ui/src/pages/apps/chat/SlackSetupPrompt.test.tsx](ui/src/pages/apps/chat/SlackSetupPrompt.test.tsx)
- [ui/src/pages/apps/chat/SlackSetupPrompt.tsx](ui/src/pages/apps/chat/SlackSetupPrompt.tsx)
- [ui/storybook/stories/tasks/composer-file-drop.stories.tsx](ui/storybook/stories/tasks/composer-file-drop.stories.tsx)

</details>



## Overview and Problem Statement

Agent executions generate raw files, patches, build outputs, and diagnostic notes within transient agent sandboxes or isolated local execution workspaces. Without structural control, these outputs remain trapped as inaccessible local paths, unverified transcript claims ("I updated the codebase"), or ephemeral terminal logs.

Paperclip addresses this through the **Documents, Artifacts, and Storage** subsystem. This layer transforms raw filesystem outputs into durable, cryptographically tracked, authorized, and inspectable work products. It establishes a strict boundary between ephemeral runner execution state and permanent control-plane records.

Sources: [doc/AGENT-ARTIFACTS.md:1-6](), [server/src/storage/service.ts:1-112]()

---

## Storage and Schema Architecture

Persisted work products are governed by database schemas defined in the persistence layer. Artifact records maintain metadata separate from raw binary or text blobs, linking each deliverable directly to its parent task, execution run, and company tenant.

```mermaid
graph TD
    subgraph "Natural Language Space"
        AgentOutput["Agent Output (e.g., 'I wrote a report.pdf')"]
        WorkspaceFiles["Raw Workspace Files (e.g., /tmp/agent-run-xyz/report.pdf)"]
    end

    subgraph "Code Entity Space"
        StorageService[("StorageService (server/src/storage/service.ts)")]
        S3Provider[("S3StorageProvider (server/src/storage/s3-provider.ts)")]
        LocalDiskProvider[("LocalDiskStorageProvider (server/src/storage/local-disk-provider.ts)")]
        Db[("Database (drizzle-orm)")]
        IssueAttachments[("issueAttachments table")]
        Documents[("documents table")]
        DocumentRevisions[("documentRevisions table")]
    end

    AgentOutput -->|"Generates"| WorkspaceFiles
    WorkspaceFiles -->|"Uploaded via StorageService.putFile"| StorageService
    StorageService -->|"Uses"| S3Provider
    StorageService -->|"Uses"| LocalDiskProvider
    StorageService -->|"Persists metadata to"| Db
    Db --> IssueAttachments
    Db --> Documents
    Db --> DocumentRevisions

    style AgentOutput fill:none,stroke:#000,stroke-width:2px
    style WorkspaceFiles fill:none,stroke:#000,stroke-width:2px
    style StorageService fill:none,stroke:#000,stroke-width:2px
    style S3Provider fill:none,stroke:#000,stroke-width:2px
    style LocalDiskProvider fill:none,stroke:#000,stroke-width:2px
    style Db fill:none,stroke:#000,stroke-width:2px
    style IssueAttachments fill:none,stroke:#000,stroke-width:2px
    style Documents fill:none,stroke:#000,stroke-width:2px
    style DocumentRevisions fill:none,stroke:#000,stroke-width:2px
```
*Figure 1: Transition from natural language claims and raw filesystem outputs to structured database persistence.*

The `StorageService` [server/src/storage/types.ts:104-112]() abstracts the underlying storage provider interface (`StorageProvider`) [server/src/storage/types.ts:62-81](), which can be backed by S3 [server/src/storage/s3-provider.ts:130]() or local disk. File metadata (such as `byteSize`, `sha256`, `contentType`, and `originalFilename`) is validated against global content-type rules and size limits defined in `MAX_ATTACHMENT_BYTES` [server/src/attachment-types.ts:164-165](). Task documents and their revisions are managed via the `documentService` [server/src/services/documents.ts:114]() interfacing with the `documents` and `documentRevisions` tables.

Sources: [server/src/storage/types.ts:62-112](), [server/src/storage/s3-provider.ts:130-142](), [server/src/attachment-types.ts:150-165](), [server/src/services/documents.ts:114-174]()

---

## Artifact Capture and Ingestion Data Flow

When an agent completes a turn or task execution run, modified workspace files or snapshots are inspected, validated against storage and attachment ceilings, and registered as durable artifacts.

```mermaid
sequenceDiagram
    participant Agent as "Agent / Runner"
    participant RouteHandler as "Issue Attachment Routes (server/src/__tests__/issue-attachment-routes.test.ts)"
    participant StorageService as "StorageService (server/src/storage/service.ts)"
    participant S3Multipart as "S3Multipart (server/src/storage/s3-multipart.ts)"
    participant Db as "Database"

    Agent->>RouteHandler: "Upload attachment / deliverable"
    RouteHandler->>StorageService: "putFile(input: PutFileInput)"
    StorageService->>S3Multipart: "putS3Multipart / stream upload"
    S3Multipart-->>StorageService: "PutObjectReceipt (server_verified_md5)"
    StorageService->>Db: "Insert file/attachment metadata"
    Db-->>StorageService: "Commit record"
    StorageService-->>RouteHandler: "PutFileResult (objectKey, sha256, byteSize)"
    RouteHandler-->>Agent: "Success Response with contentPath"
```
*Figure 2: Sequence flow for artifact capture from upload request through storage service and database persistence.*

Upload flows enforce content type checking via `normalizeUploadAttachmentContentType` [server/src/attachment-types.ts:131-142]() and size constraints via `formatAttachmentSize` [server/src/attachment-types.ts:176-183](). Large or streaming payloads utilize multipart upload management in `s3-multipart.ts` [server/src/storage/s3-multipart.ts:43-132](). Workspace snapshots also rely on encrypted storage snapshots managed in `remote-workspace-snapshot-storage.ts` [server/src/services/remote-workspace-snapshot-storage.ts:78-97]().

Sources: [server/src/attachment-types.ts:131-183](), [server/src/storage/s3-multipart.ts:43-132](), [server/src/services/remote-workspace-snapshot-storage.ts:78-97]()

---

## Authorization and Company Isolation Boundaries

Storage operations enforce strict tenant isolation. Artifacts are never globally accessible; every read, write, or inspection request validates the actor's session against the owning company and project workspace.

1.  **Company Scoping**: Storage paths and database foreign keys tie artifacts to a specific company identifier. For example, `PutFileInput` mandates a `companyId` and `namespace` [server/src/storage/types.ts:83-91]().
2.  **Content Allow-listing**: Uploads are checked against `isAllowedContentType` [server/src/attachment-types.ts:155-157]() and constrained by `MAX_ATTACHMENT_BYTES` [server/src/attachment-types.ts:164-165]().
3.  **Storage Isolation**: `StorageService` methods such as `getObject`, `headObject`, and `deleteObject` take explicit `companyId` and `objectKey` parameters to prevent cross-tenant leakage [server/src/storage/types.ts:108-111]().

Sources: [server/src/storage/types.ts:83-111](), [server/src/attachment-types.ts:150-165]()

---

## Inspection and UI Integration

Authorized work products are surfaced to operators and users through integrated board UI components, markdown body renderers, and attachment management sections.

```mermaid
graph TD
    subgraph "UI and Components"
        IssueDocs["IssueDocumentsSection (ui/src/components/IssueDocumentsSection.tsx)"]
        IssueAtts["IssueAttachmentsSection (ui/src/components/IssueAttachmentsSection.tsx)"]
        MarkdownRenderer["MarkdownBody / DocumentMarkdownBody"]
    end

    subgraph "Server and API"
        ApiClient["apiFetch / requestResponse (ui/src/api/client.ts)"]
        DocumentService["documentService (server/src/services/documents.ts)"]
        StorageService["StorageService (server/src/storage/service.ts)"]
    end

    IssueDocs -->|"Fetches / Autosaves"| ApiClient
    IssueAtts -->|"Fetches Content Stream"| ApiClient
    IssueDocs -->|"Renders Markdown"| MarkdownRenderer
    IssueAtts -->|"Renders Markdown/Media"| MarkdownRenderer
    ApiClient -->|"Routes API calls"| DocumentService
    ApiClient -->|"Streams objects"| StorageService

    style IssueDocs fill:none,stroke:#000,stroke-width:2px
    style IssueAtts fill:none,stroke:#000,stroke-width:2px
    style MarkdownRenderer fill:none,stroke:#000,stroke-width:2px
    style ApiClient fill:none,stroke:#000,stroke-width:2px
    style DocumentService fill:none,stroke:#000,stroke-width:2px
    style StorageService fill:none,stroke:#000,stroke-width:2px
```
*Figure 3: Frontend inspection architecture linking document sections and attachments to backend storage and document services.*

The `IssueDocumentsSection` component manages document drafts, autosaves, and conflict handling [ui/src/components/IssueDocumentsSection.tsx:50-170](). Attachments are handled via `IssueAttachmentsSection` [ui/src/components/IssueAttachmentsSection.tsx]() which uses utility helpers like `isMarkdownAttachment` and `isTextAttachment` [ui/src/lib/issue-attachments.ts:40-58]() to determine how to render deliverable contents.

Sources: [ui/src/components/IssueDocumentsSection.tsx:50-170](), [ui/src/lib/issue-attachments.ts:40-58](), [ui/src/api/client.ts:132-152]()

---

## Where to Change It & Regression Tests

| Responsibility | Source Location / Package | Associated Tests |
| :--- | :--- | :--- |
| Document Management Service | `server/src/services/documents.ts` | `server/src/__tests__/documents-service.test.ts` |
| Document UI & Autosave | `ui/src/components/IssueDocumentsSection.tsx` | `ui/src/components/IssueDocumentsSection.test.tsx` |
| Attachment Validation & Allowlist | `server/src/attachment-types.ts` | `server/src/__tests__/attachment-types.test.ts` |
| Attachment Routes & Storage integration | `server/src/__tests__/issue-attachment-routes.test.ts` | `server/src/__tests__/issue-attachment-routes.test.ts` |
| S3 Storage Provider & Multipart Uploads | `server/src/storage/s3-provider.ts`, `server/src/storage/s3-multipart.ts` | `server/src/__tests__/storage-s3-multipart.test.ts` |
| Remote Workspace Snapshot Storage | `server/src/services/remote-workspace-snapshot-storage.ts` | `server/src/services/remote-workspace-snapshot-storage.test.ts` |

Sources: [server/src/services/documents.ts:1-174](), [ui/src/components/IssueDocumentsSection.tsx:1-170](), [server/src/attachment-types.ts:1-183](), [server/src/storage/s3-provider.ts:1-155](), [server/src/storage/s3-multipart.ts:1-40](), [server/src/services/remote-workspace-snapshot-storage.ts:1-112](), [server/src/__tests__/issue-attachment-routes.test.ts:1-201](), [server/src/services/remote-workspace-snapshot-storage.test.ts:1-93](), [ui/src/components/IssueAttachmentsSection.test.tsx:1-152]()

---

# Page: Run Logs, Observability, and Telemetry

# Run Logs, Observability, and Telemetry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/sentry-contract.yml](.github/workflows/sentry-contract.yml)
- [doc/live-transcript-delivery.md](doc/live-transcript-delivery.md)
- [doc/observability.md](doc/observability.md)
- [doc/plans/2026-10-22-hot-upgrade-qualification.md](doc/plans/2026-10-22-hot-upgrade-qualification.md)
- [doc/plans/2026-10-30-external-run-logs-and-provider-traces.md](doc/plans/2026-10-30-external-run-logs-and-provider-traces.md)
- [doc/run-evidence-storage.md](doc/run-evidence-storage.md)
- [packages/paperclip-runner/src/drivers/acpx/provider-failure.ts](packages/paperclip-runner/src/drivers/acpx/provider-failure.ts)
- [packages/paperclip-runner/src/drivers/opencode/provider-failure.ts](packages/paperclip-runner/src/drivers/opencode/provider-failure.ts)
- [packages/paperclip-runner/src/drivers/provider-failure.test.ts](packages/paperclip-runner/src/drivers/provider-failure.test.ts)
- [packages/shared/src/issue-activity-identity.test.ts](packages/shared/src/issue-activity-identity.test.ts)
- [packages/shared/src/issue-activity-identity.ts](packages/shared/src/issue-activity-identity.ts)
- [server/scripts/migrate-run-evidence.ts](server/scripts/migrate-run-evidence.ts)
- [server/scripts/qualify-native-log-recovery.ts](server/scripts/qualify-native-log-recovery.ts)
- [server/scripts/qualify-object-run-logs.ts](server/scripts/qualify-object-run-logs.ts)
- [server/src/__tests__/ephemeral-migration.test.ts](server/src/__tests__/ephemeral-migration.test.ts)
- [server/src/__tests__/heartbeat-agent-session-message.test.ts](server/src/__tests__/heartbeat-agent-session-message.test.ts)
- [server/src/__tests__/heartbeat-ephemeral-queued-migration.test.ts](server/src/__tests__/heartbeat-ephemeral-queued-migration.test.ts)
- [server/src/__tests__/heartbeat-run-status-payload.test.ts](server/src/__tests__/heartbeat-run-status-payload.test.ts)
- [server/src/__tests__/helpers/observer-replay-report.ts](server/src/__tests__/helpers/observer-replay-report.ts)
- [server/src/__tests__/idle-accounting-work.test.ts](server/src/__tests__/idle-accounting-work.test.ts)
- [server/src/__tests__/live-events-run-read.test.ts](server/src/__tests__/live-events-run-read.test.ts)
- [server/src/__tests__/live-events-toast.test.ts](server/src/__tests__/live-events-toast.test.ts)
- [server/src/__tests__/live-events-ws.test.ts](server/src/__tests__/live-events-ws.test.ts)
- [server/src/__tests__/native-observer-replay.test.ts](server/src/__tests__/native-observer-replay.test.ts)
- [server/src/__tests__/native-run-projection-work.test.ts](server/src/__tests__/native-run-projection-work.test.ts)
- [server/src/__tests__/plugin-agent-sessions.test.ts](server/src/__tests__/plugin-agent-sessions.test.ts)
- [server/src/__tests__/run-failure-sentry-real-sdk.test.ts](server/src/__tests__/run-failure-sentry-real-sdk.test.ts)
- [server/src/__tests__/run-failure-sentry.test.ts](server/src/__tests__/run-failure-sentry.test.ts)
- [server/src/__tests__/sentry-dynamic-import-provenance.test.ts](server/src/__tests__/sentry-dynamic-import-provenance.test.ts)
- [server/src/__tests__/sentry.test.ts](server/src/__tests__/sentry.test.ts)
- [server/src/maintenance/ephemeral-migration-data.ts](server/src/maintenance/ephemeral-migration-data.ts)
- [server/src/realtime/live-event-delivery.cost.test.ts](server/src/realtime/live-event-delivery.cost.test.ts)
- [server/src/realtime/live-event-delivery.test.ts](server/src/realtime/live-event-delivery.test.ts)
- [server/src/realtime/live-event-delivery.ts](server/src/realtime/live-event-delivery.ts)
- [server/src/realtime/live-events-ws.ts](server/src/realtime/live-events-ws.ts)
- [server/src/sentry-dynamic-import-provenance.ts](server/src/sentry-dynamic-import-provenance.ts)
- [server/src/sentry.ts](server/src/sentry.ts)
- [server/src/services/__tests__/run-failure-diagnostics.test.ts](server/src/services/__tests__/run-failure-diagnostics.test.ts)
- [server/src/services/__tests__/run-failure-report.test.ts](server/src/services/__tests__/run-failure-report.test.ts)
- [server/src/services/adapter-execution-control.test.ts](server/src/services/adapter-execution-control.test.ts)
- [server/src/services/adapter-execution-control.ts](server/src/services/adapter-execution-control.ts)
- [server/src/services/adapter-stop-timeout.ts](server/src/services/adapter-stop-timeout.ts)
- [server/src/services/heartbeat-run-status-payload.ts](server/src/services/heartbeat-run-status-payload.ts)
- [server/src/services/heartbeat/__tests__/object-log-fixture.ts](server/src/services/heartbeat/__tests__/object-log-fixture.ts)
- [server/src/services/live-run-event-redaction.ts](server/src/services/live-run-event-redaction.ts)
- [server/src/services/native-log-archive.integration.test.ts](server/src/services/native-log-archive.integration.test.ts)
- [server/src/services/native-runtime/native-log-archive-source.ts](server/src/services/native-runtime/native-log-archive-source.ts)
- [server/src/services/native-runtime/native-provider-failure-evidence.ts](server/src/services/native-runtime/native-provider-failure-evidence.ts)
- [server/src/services/native-runtime/native-provider-failure.integration.test.ts](server/src/services/native-runtime/native-provider-failure.integration.test.ts)
- [server/src/services/native-runtime/native-provider-failure.test.ts](server/src/services/native-runtime/native-provider-failure.test.ts)
- [server/src/services/native-runtime/native-provider-failure.ts](server/src/services/native-runtime/native-provider-failure.ts)
- [server/src/services/native-runtime/native-run-failure-explanation.test.ts](server/src/services/native-runtime/native-run-failure-explanation.test.ts)
- [server/src/services/native-runtime/native-run-failure-explanation.ts](server/src/services/native-runtime/native-run-failure-explanation.ts)
- [server/src/services/native-runtime/native-run-log-recovery.ts](server/src/services/native-runtime/native-run-log-recovery.ts)
- [server/src/services/native-runtime/native-run-projection.ts](server/src/services/native-runtime/native-run-projection.ts)
- [server/src/services/native-runtime/native-session-diagnostics.test.ts](server/src/services/native-runtime/native-session-diagnostics.test.ts)
- [server/src/services/native-runtime/native-session-diagnostics.ts](server/src/services/native-runtime/native-session-diagnostics.ts)
- [server/src/services/object-byte-journal.test.ts](server/src/services/object-byte-journal.test.ts)
- [server/src/services/object-byte-journal.ts](server/src/services/object-byte-journal.ts)
- [server/src/services/object-run-log-store-tail-read.test.ts](server/src/services/object-run-log-store-tail-read.test.ts)
- [server/src/services/object-run-log-store.test.ts](server/src/services/object-run-log-store.test.ts)
- [server/src/services/object-run-log-store.ts](server/src/services/object-run-log-store.ts)
- [server/src/services/offline-migration-execution.ts](server/src/services/offline-migration-execution.ts)
- [server/src/services/offline-workspace-operation-reconciliation.test.ts](server/src/services/offline-workspace-operation-reconciliation.test.ts)
- [server/src/services/offline-workspace-operation-reconciliation.ts](server/src/services/offline-workspace-operation-reconciliation.ts)
- [server/src/services/provider-trace-object-store.test.ts](server/src/services/provider-trace-object-store.test.ts)
- [server/src/services/provider-trace-object-store.ts](server/src/services/provider-trace-object-store.ts)
- [server/src/services/provider-trace-store.ts](server/src/services/provider-trace-store.ts)
- [server/src/services/run-evidence-migration.integration.test.ts](server/src/services/run-evidence-migration.integration.test.ts)
- [server/src/services/run-evidence-migration.ts](server/src/services/run-evidence-migration.ts)
- [server/src/services/run-failure-diagnostics.ts](server/src/services/run-failure-diagnostics.ts)
- [server/src/services/run-failure-report.ts](server/src/services/run-failure-report.ts)
- [server/src/services/run-log-store.test.ts](server/src/services/run-log-store.test.ts)
- [server/src/services/run-log-store.ts](server/src/services/run-log-store.ts)
- [server/src/services/workspace-operation-log-store.ts](server/src/services/workspace-operation-log-store.ts)
- [ui/src/context/LiveUpdatesProvider.mention-pool.test.ts](ui/src/context/LiveUpdatesProvider.mention-pool.test.ts)
- [ui/src/context/LiveUpdatesProvider.test.ts](ui/src/context/LiveUpdatesProvider.test.ts)
- [ui/src/context/LiveUpdatesProvider.tsx](ui/src/context/LiveUpdatesProvider.tsx)

</details>



This page provides an architectural map of the three distinct diagnostic data paths in Paperclip: local run logs, operator-configured OpenTelemetry (OTel) observability, and opt-out first-party telemetry [doc/observability.md:3-7](). Each path serves a different operational audience, possesses distinct persistence boundaries, and is governed by separate enablement configurations.

## The Three Diagnostic Data Paths

Paperclip separates operational diagnostics into three isolated data pipelines to balance local debugging fidelity, distributed infrastructure monitoring, and product usage insights.

| Diagnostic Path | Primary Destination | Default Enablement | Core Question Answered |
|-----------------|---------------------|--------------------|------------------------|
| **Local Run Logs** | Durable Local File System (then S3) | Always Enabled | "What did the agent attempt, output, or experience during this specific run/turn?" |
| **OpenTelemetry Observability** | Configurable OTLP Collector / Exporter | Opt-in (Environment Configured) | "What is the distributed latency, trace tree, and performance profile across microservices?" |
| **First-Party Telemetry** | Central Telemetry Ingestion Endpoint | Opt-out (Enabled by Default, Respects Privacy Flags) | "What aggregated high-level feature usage patterns occur across active instances?" |

Sources: [doc/observability.md:3-7](), [server/src/services/run-log-store.ts:1-155]()

## Path 1: Local Run Logs and Durable Execution Events

The local run log path captures execution transcripts, tool inputs and outputs, step transitions, and agent turns. These are initially written to a local file and then mirrored to S3 for durability. These records persist alongside task state so that operators and developers can inspect historical runs directly within the board UI or via database queries [server/src/services/run-log-store.ts:130-155]().

Title: "Natural Language to Code Entity Mapping for Local Run Execution"
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A["Agent Run Execution"]
    end

    subgraph "Code_Entity_Space"
        B["RunLogStore.begin()"] --> C["Local File System"]
        C --> D["RunLogStore.append()"]
        D --> E["RunLogStore.finalize()"]
        E --> F["createDurableRunLogStore"]
        F --> G["S3 Object Storage"]
        H["RunLogStore.read()"] --> C
        H --> F
    end

    A --> B
```
*Figure 1: Natural Language to Code Entity mapping for local run execution and durable log persistence.*

### Implementation and Data Flow
- **Execution & Capture:** As agents execute turns, `RunLogStore.append()` [server/src/services/run-log-store.ts:73-78]() is called to write events (stdout/stderr, system messages) to a local `.ndjson` file [server/src/services/run-log-store.ts:130-140]().
- **Durability:** The `createDurableRunLogStore()` function [server/src/services/run-log-store.ts:146-155]() manages this. It transparently mirrors completed logs to S3 on `finalize()` [server/src/services/run-log-store.ts:86-86]() and can optionally mirror in-flight logs at a throttled cadence when `inflightMirrorMs` is configured [server/src/services/run-log-store.ts:117-127]().
- **Persistence:** The `RunLogHandle` interface [server/src/services/run-log-store.ts:19-28]() identifies the log. The `logRef` is used as the storage key [server/src/services/run-log-store.ts:21-21]().
- **UI Rendering:** The frontend loads these events via server APIs, which invoke `RunLogStore.read()` [server/src/services/run-log-store.ts:87-87](). This function first attempts to read from the local file and falls back to S3 if the local file is missing [server/src/services/run-log-store.ts:134-135]().

Sources: [server/src/services/run-log-store.ts:1-155](), [doc/observability.md:3-7]()

## Path 2: Operator-Configured OpenTelemetry Observability

For production deployments requiring infrastructure-grade monitoring, Paperclip supports OpenTelemetry (OTel) tracing [doc/observability.md:3-11](). This path is entirely operator-controlled and produces **traces only** — no metrics and no logs are exported by this integration [doc/observability.md:9-11]().

Title: "Natural Language to Code Entity Mapping for Distributed Tracing"
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A["Distributed Tracing & APM"]
    end

    subgraph "Code_Entity_Space"
        B["@opentelemetry/api"] --> C["@paperclipai/server"]
        C -- "Dynamically loads" --> D["OTel SDK & Auto-instrumentation Bundle"]
        D -- "Configured by OTEL_EXPORTER_OTLP_ENDPOINT" --> E["OTLP Exporter"]
        E --> F["External OTLP Collector"]
    end

    A --> B
```
*Figure 2: Natural Language to Code Entity mapping for OpenTelemetry instrumentation and trace export.*

### Enablement and Configuration
- **Environment Variables:** OTel is activated by setting `OTEL_EXPORTER_OTLP_ENDPOINT` [doc/observability.md:24-25](). If unset, no OTel SDK packages are imported, resulting in zero SDK or exporter overhead [doc/observability.md:24-26]().
- **Peer Dependencies:** The OTel SDK, auto-instrumentation bundle, and exporters are *optional peer dependencies* [doc/observability.md:17-18](). They are not in the default lockfile and are loaded dynamically only when requested [doc/observability.md:17-20]().
- **Instrumentation Scope:**
    - **Budget Admission:** The `paperclip.budgets` tracer records spans for budget evaluation, reservation, accounting, and enforcement [doc/observability.md:46-52]().
    - **Slack Receipt Reactions:** The `paperclip.chat` tracer records `chat.slack.receipt` around Slack reaction API attempts [doc/observability.md:86-90]().
    - **Task Detail Loading:** `GET /api/issues/:id` returns `Server-Timing` headers [doc/observability.md:101-103](), and with an OTLP endpoint, the `paperclip.issue-read` tracer produces `issue.read.<phase>` child spans [doc/observability.md:106-107]().
- **Data Privacy:** Spans contain no tool content, usage receipt bodies, credentials, provider error bodies, or sensitive text [doc/observability.md:68-70](), [doc/observability.md:95-95](), [doc/observability.md:108-108]().

Sources: [doc/observability.md:1-122]()

## Path 3: Opt-Out First-Party Telemetry

Paperclip includes lightweight product telemetry to help maintainers understand general installation counts, major version adoption, and feature usage distributions. This system operates independently from OpenTelemetry [doc/observability.md:6-7]().

### Implementation and Data Flow
- **Telemetry Client:** The `TelemetryClient` handles event aggregation and dispatch [packages/shared/src/telemetry/client.ts:1-40]().
- **Event Tracking:** Dedicated tracking functions record actions such as installation lifecycle events, task completions, and integration invocations [packages/shared/src/telemetry/events.ts:1-30]().
- **Configuration:** Telemetry configuration is resolved via dedicated environment resolvers supporting opt-out flags [packages/shared/src/telemetry/config.ts:1-25]().

### Privacy and Governance Invariants
- **Opt-Out Mechanism:** Telemetry can be disabled entirely via configuration flags [packages/shared/src/telemetry/config.ts:1-25]().
- **Data Minimization:** Telemetry payloads contain only aggregated metrics and anonymous instance identifiers. Sensitive data like source code, workspace files, environment variables, credentials, and prompt transcripts are strictly excluded.
- **Retention:** Events are governed by strict retention classifications and policies [packages/shared/src/telemetry/retention.ts:1-30]().

Sources: [doc/observability.md:3-7](), [packages/shared/src/telemetry/client.ts:1-40](), [packages/shared/src/telemetry/events.ts:1-30](), [packages/shared/src/telemetry/config.ts:1-25](), [packages/shared/src/telemetry/retention.ts:1-30]()

## Distinction from Activity Audits and Work-Product Artifacts

Diagnostic logs and telemetry must not be confused with operational audit trails or final deliverables:
1.  **Activity Audit Logs:** Record security-relevant mutations, authorization decisions, permission changes, and admin actions. They are immutable and optimized for compliance inspection [server/src/services/heartbeat/run-completion.ts:1-50]().
2.  **Work-Product Artifacts:** Represent the actual deliverables produced by agents (code patches, generated documents, exported files), stored in designated workspace paths or object storage rather than transient diagnostic logs.

Sources: [server/src/services/heartbeat/run-completion.ts:1-50](), [server/src/services/run-log-store.ts:1-50]()

## Where to Change It & Investigation Map

For contributors investigating logging, tracing, or telemetry behavior, use the following mapping:

| Responsibility | Owning Code / Module | Relevant Tests & Verification |
|----------------|----------------------|-------------------------------|
| Run Event Logging & Storage | `server/src/services/run-log-store.ts` | `server/src/services/run-log-store.test.ts` |
| OpenTelemetry Instrumentation | `doc/observability.md`, `server/src/` | `server/src/__tests__/run-failure-sentry-real-sdk.test.ts` |
| First-Party Telemetry Client & Events | `packages/shared/src/telemetry/` | `packages/shared/src/telemetry/client.test.ts`, `server/src/__tests__/shared-telemetry-events.test.ts` |
| Run Failure Reporting (Sentry) | `server/src/sentry.ts`, `server/src/services/run-failure-report.ts`, `server/src/services/run-failure-diagnostics.ts` | `server/src/__tests__/run-failure-sentry-real-sdk.test.ts`, `server/src/services/__tests__/run-failure-report.test.ts`, `server/src/services/__tests__/run-failure-diagnostics.test

---

# Page: Projects, Goals, and Workspace Policy

# Projects, Goals, and Workspace Policy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/project-environment-compatibility.md](doc/project-environment-compatibility.md)
- [docs/api/goals-and-projects.md](docs/api/goals-and-projects.md)
- [packages/db/src/schema/projects.ts](packages/db/src/schema/projects.ts)
- [packages/shared/src/types/environment.ts](packages/shared/src/types/environment.ts)
- [packages/shared/src/types/project.ts](packages/shared/src/types/project.ts)
- [packages/shared/src/types/workspace-runtime.ts](packages/shared/src/types/workspace-runtime.ts)
- [packages/shared/src/validators/environment-custom-images.ts](packages/shared/src/validators/environment-custom-images.ts)
- [packages/shared/src/validators/project.ts](packages/shared/src/validators/project.ts)
- [server/src/__tests__/environment-config.test.ts](server/src/__tests__/environment-config.test.ts)
- [server/src/__tests__/environment-custom-image-routes.test.ts](server/src/__tests__/environment-custom-image-routes.test.ts)
- [server/src/__tests__/environment-custom-images-service.test.ts](server/src/__tests__/environment-custom-images-service.test.ts)
- [server/src/__tests__/environment-probe.test.ts](server/src/__tests__/environment-probe.test.ts)
- [server/src/__tests__/environment-routes.test.ts](server/src/__tests__/environment-routes.test.ts)
- [server/src/__tests__/environment-service.test.ts](server/src/__tests__/environment-service.test.ts)
- [server/src/__tests__/execution-workspace-policy.test.ts](server/src/__tests__/execution-workspace-policy.test.ts)
- [server/src/__tests__/project-environments.test.ts](server/src/__tests__/project-environments.test.ts)
- [server/src/routes/environments.ts](server/src/routes/environments.ts)
- [server/src/routes/projects.ts](server/src/routes/projects.ts)
- [server/src/services/environment-config.ts](server/src/services/environment-config.ts)
- [server/src/services/environment-custom-image-runtime.ts](server/src/services/environment-custom-image-runtime.ts)
- [server/src/services/environment-custom-images.ts](server/src/services/environment-custom-images.ts)
- [server/src/services/environment-probe.ts](server/src/services/environment-probe.ts)
- [server/src/services/environments.ts](server/src/services/environments.ts)
- [server/src/services/execution-workspace-policy.ts](server/src/services/execution-workspace-policy.ts)
- [server/src/services/project-environments.ts](server/src/services/project-environments.ts)
- [server/src/services/projects.ts](server/src/services/projects.ts)
- [ui/src/api/environments.ts](ui/src/api/environments.ts)
- [ui/src/components/NewGoalDialog.tsx](ui/src/components/NewGoalDialog.tsx)
- [ui/src/components/NewProjectDialog.test.tsx](ui/src/components/NewProjectDialog.test.tsx)
- [ui/src/components/NewProjectDialog.tsx](ui/src/components/NewProjectDialog.tsx)
- [ui/src/components/ProjectProperties.tsx](ui/src/components/ProjectProperties.tsx)
- [ui/src/pages/CompanyEnvironments.test.tsx](ui/src/pages/CompanyEnvironments.test.tsx)
- [ui/src/pages/CompanyEnvironments.tsx](ui/src/pages/CompanyEnvironments.tsx)
- [ui/src/pages/CompanySettings.test.tsx](ui/src/pages/CompanySettings.test.tsx)
- [ui/src/pages/GoalDetail.test.tsx](ui/src/pages/GoalDetail.test.tsx)
- [ui/src/pages/GoalDetail.tsx](ui/src/pages/GoalDetail.tsx)
- [ui/src/pages/Goals.tsx](ui/src/pages/Goals.tsx)

</details>



This page connects projects, business goals, and execution-workspace policies to the task execution model. It explains what durable assets a project owns, how repositories and target environments attach during creation and updates, and how `ProjectExecutionWorkspacePolicy` constrains realized run workspaces through strategies like git worktrees, shared checkouts, and cloud sandboxes.

---

## 1. Project Ownership and Durable State

A project in Paperclip is a container for codebases, tasks, team access, execution policies, and strategic alignments. Projects can be standard collaborative workspaces or per-user private parking projects managed via `ensurePersonalPrivateProject`.

Key data entities owned by a project include:
- **Core Attributes**: Name, status (`planned`, `in_progress`, `paused`, `completed`), visibility (`public`, `private`), and color theme [ui/src/components/ProjectProperties.tsx:44-60]().
- **Decision Owner**: The user responsible for resolving ownerless "Needs You" status cards for the project, enforced by `assertProjectDecisionOwner` [server/src/routes/projects.ts:116-133]().
- **Goal Bindings**: Many-to-many relationships through `projectGoals` connecting projects to high-level business goals (`goals`) [server/src/services/projects.ts:14-14]().
- **Access Members**: Explicit user or agent permissions managed via `projectAccessMembers` [server/src/services/projects.ts:90-104]().

```
Sources:
- ui/src/components/ProjectProperties.tsx:44-60
- server/src/services/projects.ts:14-14, 90-104
- server/src/routes/projects.ts:116-133
```

---

## 2. Repositories and Environment Attachment

Projects aggregate one or more source code repositories and bind to an execution environment. During creation in `NewProjectForm`, operators select source repositories via `ProjectRepositoryInput` and target execution environments through `projectsApi.environmentOptions` [ui/src/components/NewProjectDialog.tsx:34-44]().

### Repository & Environment Attachment Pipeline

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        A["Create New Project"] --> B["Select Source Repositories"]
        B --> C["Choose Target Environment"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        A --> D["NewProjectForm @ ui/src/components/NewProjectDialog.tsx:26"]
        B --> E["ProjectRepositoryInput @ ui/src/components/ProjectRepositoryInput.tsx"]
        C --> F["projectsApi.environmentOptions @ ui/src/api/projects.ts"]
        D --> G["projectsApi.create @ server/src/routes/projects.ts:21"]
        G --> H["withDefaultProjectStorage @ server/src/services/project-environments.ts:3"]
        H --> I["projectWorkspaces @ packages/db/src/schema/projects.ts"]
    end

    style NaturalLanguageSpace fill:none,stroke:#000,stroke-width:1px
    style CodeEntitySpace fill:none,stroke:#000,stroke-width:1px
```

```
Sources:
- ui/src/components/NewProjectDialog.tsx:26-44
- server/src/routes/projects.ts:21-37
- server/src/services/project-environments.ts:3-5
```

---

## 3. Execution Workspace Policy and Strategies

Execution workspace policies dictate how an agent's working files are instantiated before a run begins. Projects define a `ProjectExecutionWorkspacePolicy`, while individual tasks can override these settings using `IssueExecutionWorkspaceSettings` [server/src/services/execution-workspace-policy.ts:1-8]().

### Policy Fields and Concurrency

Projects configure default workspace behaviors through several fields:
- `enabled`: Toggles whether isolated workspace rules apply [server/src/services/execution-workspace-policy.ts:114-116]().
- `defaultMode`: Determines whether tasks run in `shared_workspace`, `isolated_workspace`, `operator_branch`, or `adapter_default` [server/src/services/execution-workspace-policy.ts:122-134]().
- `sharedWorkspaceConcurrency`: Governs concurrent access to shared folders using options `auto`, `serialize`, or `allow` [ui/src/components/ProjectProperties.tsx:62-82]().

### Execution Workspace Policy Resolution Flow

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        J["Evaluate Task Run Request"] --> K["Check Issue-Level Settings"]
        K --> L["Fallback to Project Policy"]
        L --> M["Realize Workspace Strategy"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        J --> N["parseIssueExecutionWorkspaceSettings @ server/src/services/execution-workspace-policy.ts:13"]
        K --> O["resolveExecutionWorkspaceMode @ server/src/services/execution-workspace-policy.ts:20"]
        L --> P["parseProjectExecutionWorkspacePolicy @ server/src/services/execution-workspace-policy.ts:111"]
        M --> Q["resolveEffectiveWorkspaceStrategyType @ server/src/services/execution-workspace-policy.ts:55"]
        Q --> R["git_worktree / project_primary / cloud_sandbox"]
    end

    style NaturalLanguageSpace fill:none,stroke:#000,stroke-width:1px
    style CodeEntitySpace fill:none,stroke:#000,stroke-width:1px
```

```
Sources:
- server/src/services/execution-workspace-policy.ts:1-134
- ui/src/components/ProjectProperties.tsx:62-82
```

---

## 4. Worktree Validation and Unrunnable Guards

When `workspaceStrategy` is set to `git_worktree`, Paperclip ensures that an isolated repository copy can be safely established. The helper function `isUnrunnableWorktreeCombo` detects invalid states—such as an isolated worktree task without an attached project or reusable execution workspace binding—raising configuration errors before execution starts [server/src/services/execution-workspace-policy.ts:91-109]().

```
Sources:
- server/src/services/execution-workspace-policy.ts:91-109
- server/src/__tests__/execution-workspace-policy.test.ts:1-24
```

---

## 5. Where to Change It and Verification Map

| Responsibility | Source Location | Key Functions / Classes | Regression Tests |
| :--- | :--- | :--- | :--- |
| **Project Properties UI** | `ui/src/components/ProjectProperties.tsx` | `ProjectProperties`, `ProjectConfigFieldKey` | `ui/src/components/NewProjectDialog.test.tsx` |
| **Workspace Policy Parsing** | `server/src/services/execution-workspace-policy.ts` | `parseProjectExecutionWorkspacePolicy`, `resolveEffectiveWorkspaceStrategyType` | `server/src/__tests__/execution-workspace-policy.test.ts` |
| **Environment Attachment** | `server/src/services/project-environments.ts` | `withDefaultProjectStorage`, `projectEnvironmentOptions` | `server/src/__tests__/project-environments.test.ts` |
| **Project REST Routes** | `server/src/routes/projects.ts` | `projectRoutes`, `assertProjectDecisionOwner` | `server/src/__tests__/environment-routes.test.ts` |

```
Sources:
- ui/src/components/ProjectProperties.tsx:33-61
- server/src/services/execution-workspace-policy.ts:1-139
- server/src/services/project-environments.ts:1-10
- server/src/routes/projects.ts:63-134
```

---

# Page: Command-Line Interface and Installation

# Command-Line Interface and Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/CHANGELOG.md](cli/CHANGELOG.md)
- [cli/package.json](cli/package.json)
- [cli/src/__tests__/agent-jwt-env.test.ts](cli/src/__tests__/agent-jwt-env.test.ts)
- [cli/src/__tests__/agent-lifecycle.test.ts](cli/src/__tests__/agent-lifecycle.test.ts)
- [cli/src/__tests__/allowed-hostname.test.ts](cli/src/__tests__/allowed-hostname.test.ts)
- [cli/src/__tests__/board-auth.test.ts](cli/src/__tests__/board-auth.test.ts)
- [cli/src/__tests__/common.test.ts](cli/src/__tests__/common.test.ts)
- [cli/src/__tests__/context.test.ts](cli/src/__tests__/context.test.ts)
- [cli/src/__tests__/data-dir.test.ts](cli/src/__tests__/data-dir.test.ts)
- [cli/src/__tests__/database-check.test.ts](cli/src/__tests__/database-check.test.ts)
- [cli/src/__tests__/doctor.test.ts](cli/src/__tests__/doctor.test.ts)
- [cli/src/__tests__/issue-subresources.test.ts](cli/src/__tests__/issue-subresources.test.ts)
- [cli/src/__tests__/prompt-default-accept.test.ts](cli/src/__tests__/prompt-default-accept.test.ts)
- [cli/src/checks/agent-jwt-secret-check.ts](cli/src/checks/agent-jwt-secret-check.ts)
- [cli/src/checks/database-check.ts](cli/src/checks/database-check.ts)
- [cli/src/checks/deployment-auth-check.ts](cli/src/checks/deployment-auth-check.ts)
- [cli/src/checks/index.ts](cli/src/checks/index.ts)
- [cli/src/checks/llm-check.ts](cli/src/checks/llm-check.ts)
- [cli/src/checks/log-check.ts](cli/src/checks/log-check.ts)
- [cli/src/checks/port-check.ts](cli/src/checks/port-check.ts)
- [cli/src/checks/storage-check.ts](cli/src/checks/storage-check.ts)
- [cli/src/client/board-auth.ts](cli/src/client/board-auth.ts)
- [cli/src/client/command-label.ts](cli/src/client/command-label.ts)
- [cli/src/client/context.ts](cli/src/client/context.ts)
- [cli/src/commands/auth-bootstrap-ceo.ts](cli/src/commands/auth-bootstrap-ceo.ts)
- [cli/src/commands/client/activity.ts](cli/src/commands/client/activity.ts)
- [cli/src/commands/client/agent.ts](cli/src/commands/client/agent.ts)
- [cli/src/commands/client/approval.ts](cli/src/commands/client/approval.ts)
- [cli/src/commands/client/common.ts](cli/src/commands/client/common.ts)
- [cli/src/commands/client/context.ts](cli/src/commands/client/context.ts)
- [cli/src/commands/client/dashboard.ts](cli/src/commands/client/dashboard.ts)
- [cli/src/commands/client/issue.ts](cli/src/commands/client/issue.ts)
- [cli/src/commands/configure.ts](cli/src/commands/configure.ts)
- [cli/src/commands/doctor.ts](cli/src/commands/doctor.ts)
- [cli/src/commands/env.ts](cli/src/commands/env.ts)
- [cli/src/commands/onboard.ts](cli/src/commands/onboard.ts)
- [cli/src/commands/run.ts](cli/src/commands/run.ts)
- [cli/src/config/data-dir.ts](cli/src/config/data-dir.ts)
- [cli/src/config/env.ts](cli/src/config/env.ts)
- [cli/src/config/schema.ts](cli/src/config/schema.ts)
- [cli/src/index.ts](cli/src/index.ts)
- [cli/src/prompts/database.ts](cli/src/prompts/database.ts)
- [cli/src/prompts/secrets.ts](cli/src/prompts/secrets.ts)
- [cli/src/prompts/server.ts](cli/src/prompts/server.ts)
- [cli/src/prompts/storage.ts](cli/src/prompts/storage.ts)
- [cli/src/telemetry.ts](cli/src/telemetry.ts)
- [doc/CLI.md](doc/CLI.md)
- [doc/plans/2026-09-12-fresh-runner-user-journeys.md](doc/plans/2026-09-12-fresh-runner-user-journeys.md)
- [packages/adapter-utils/CHANGELOG.md](packages/adapter-utils/CHANGELOG.md)
- [packages/adapter-utils/package.json](packages/adapter-utils/package.json)
- [packages/adapter-utils/src/execution-target-stdin-race.test.ts](packages/adapter-utils/src/execution-target-stdin-race.test.ts)
- [packages/adapters/claude-local/CHANGELOG.md](packages/adapters/claude-local/CHANGELOG.md)
- [packages/adapters/claude-local/package.json](packages/adapters/claude-local/package.json)
- [packages/adapters/codex-local/CHANGELOG.md](packages/adapters/codex-local/CHANGELOG.md)
- [packages/adapters/codex-local/package.json](packages/adapters/codex-local/package.json)
- [packages/db/CHANGELOG.md](packages/db/CHANGELOG.md)
- [packages/db/package.json](packages/db/package.json)
- [packages/db/src/client.test.ts](packages/db/src/client.test.ts)
- [packages/db/src/migrations/0044_illegal_toad.sql](packages/db/src/migrations/0044_illegal_toad.sql)
- [packages/db/src/schema/board_api_keys.ts](packages/db/src/schema/board_api_keys.ts)
- [packages/shared/CHANGELOG.md](packages/shared/CHANGELOG.md)
- [packages/shared/package.json](packages/shared/package.json)
- [packages/shared/src/config-schema.ts](packages/shared/src/config-schema.ts)
- [packages/shared/src/env-file.test.ts](packages/shared/src/env-file.test.ts)
- [packages/shared/src/env-file.ts](packages/shared/src/env-file.ts)
- [scripts/docker-onboard-smoke.sh](scripts/docker-onboard-smoke.sh)
- [server/CHANGELOG.md](server/CHANGELOG.md)
- [server/package.json](server/package.json)
- [server/src/__tests__/cli-auth-routes.test.ts](server/src/__tests__/cli-auth-routes.test.ts)
- [server/src/__tests__/composio-app-setup.test.ts](server/src/__tests__/composio-app-setup.test.ts)
- [server/src/__tests__/rerun-survival.integration.test.ts](server/src/__tests__/rerun-survival.integration.test.ts)
- [server/src/services/board-auth.test.ts](server/src/services/board-auth.test.ts)
- [server/src/services/board-auth.ts](server/src/services/board-auth.ts)
- [server/src/startup-banner.ts](server/src/startup-banner.ts)
- [tests/canary-onboarding/canary-onboarding.spec.ts](tests/canary-onboarding/canary-onboarding.spec.ts)
- [tests/release-smoke/docker-auth-onboarding.spec.ts](tests/release-smoke/docker-auth-onboarding.spec.ts)
- [ui/src/pages/CliAuth.tsx](ui/src/pages/CliAuth.tsx)

</details>



## Purpose and Scope

This section explains the architecture, command set, configuration schema, environment resolution mechanics, and client subcommands of the `paperclipai` command-line interface (CLI) located in `cli/`. The CLI serves as the primary operator control plane for installing, onboarding, diagnosing, and managing local Paperclip instances, as well as communicating with a running board via client subcommands. It contrasts local CLI orchestration workflows with the server's own standalone boot sequence.

Sources: [cli/package.json:1-69](), [cli/src/index.ts:1-73]()

---

## CLI Architecture and Command Routing

The CLI entry point [cli/src/index.ts]() initializes a Commander program instance [cli/src/index.ts:63-72] and registers dozens of subcommands spanning lifecycle management, instance diagnostics, configuration, and board client operations.

Before executing any subcommand, a global `preAction` hook intercepts execution to configure data directory overrides, load environment files, and initialize telemetry [cli/src/index.ts:104-126].

```mermaid
graph TD
    A["CLI EntryPoint<br/>cli/src/index.ts"] --> B["Commander Program<br/>Command()"]
    B --> C["PreAction Hook<br/>cli/src/index.ts:104"]
    C --> D["Data Directory Override<br/>applyDataDirOverride()"]
    C --> E["Environment File Loader<br/>loadPaperclipEnvFile()"]
    C --> F["Telemetry Initializer<br/>initTelemetryFromConfigFile()"]
    D --> G["Subcommand Dispatch"]
    E --> G
    F --> G
    G --> H["Lifecycle & Install Commands<br/>installCommand() / updateCommand()"]
    G --> I["Instance Commands<br/>onboard() / doctor() / runCommand()"]
    G --> J["Client Commands<br/>registerIssueCommands() / registerAgentCommands()"]
```

*Figure 1: CLI execution routing and pre-action hook lifecycle.*

Sources: [cli/src/index.ts:63-126]()

---

## Installation, Update, and Managed Lifecycle

The CLI supports per-user managed installations through explicit lifecycle commands:
- `install`: Materializes the CLI and its managed payload into a per-user store [cli/src/index.ts:75-82].
- `uninstall`: Cleans up the managed installation while preserving user data and instance databases [cli/src/index.ts:85-87].
- `update` (or `upgrade`): Checks for updates, switches channels (stable/canary), or rolls back to the previously retained payload [cli/src/index.ts:90-102].

### Invocation Safety

Because the CLI accepts content-bearing options (such as issue bodies, comments, and markdown payloads), invocation safety rules prevent shell injection attacks. As documented in [doc/CLI.md:45-125](), contributors and operators should use `npx paperclipai` for commands with untrusted arguments rather than `pnpm paperclipai` (which wraps execution in `/bin/sh` and expands environment variables or backticks before the CLI process starts).

Sources: [cli/src/index.ts:75-103](), [doc/CLI.md:45-125]()

---

## Configuration Schema and Environment Resolution

Paperclip instances are configured via a structured configuration file (defaulting to `~/.paperclip/config.toml` or instance-scoped paths) and environment variable overlays.

### Configuration Schema and Store

The configuration store [cli/src/config/store.ts]() handles reading, writing, validating, and backing up configuration files [cli/src/config/store.ts:21-26]. The schema is defined in [cli/src/config/schema.ts]() and shared with the server package via `@paperclipai/shared`.

```mermaid
graph TD
    A["Environment Variables<br/>ONBOARD_ENV_KEYS"] --> C["Config Resolver<br/>quickstartDefaultsFromEnv()"]
    B["Config File Store<br/>readConfig() / writeConfig()"] --> C
    C --> D["PaperclipConfig Schema Validation<br/>cli/src/config/schema.ts"]
    D --> E["Resolved Instance State<br/>Database / Server / Auth / Storage"]
```

*Figure 2: Configuration schema and environment resolution flow.*

### Environment Resolution

During onboarding and quickstart routines, environment variables (`ONBOARD_ENV_KEYS`) are parsed and mapped into configuration defaults. These include:
- `PAPERCLIP_PUBLIC_URL`, `DATABASE_URL`, `PAPERCLIP_BIND` [cli/src/onboard.ts:78-108]()
- Secret providers, storage backend configurations, and auth base URL modes.

Sources: [cli/src/config/store.ts:1-30](), [cli/src/config/schema.ts:1-35](), [cli/src/onboard.ts:78-108]()

---

## Core Instance Management Commands

The CLI provides core commands for setting up and maintaining local instances:

1. **`onboard`**: An interactive wizard (`clack/prompts`) or automated quickstart that provisions the database, configures LLM providers, sets up storage, and bootstraps administrative credentials [cli/src/commands/onboard.ts:1-73].
2. **`doctor`**: Runs diagnostic checks against database connectivity, log health, migrations, and file permissions, with automated repair capabilities (`--repair`) [cli/src/commands/doctor.ts:1-50].
3. **`configure`**: Edits specific configuration sections or keys non-interactively [cli/src/commands/configure.ts:1-40].
4. **`service`**: Manages background system services (e.g., systemd or launchd integration) for unattended background execution [cli/src/commands/service.js:1-50].

Sources: [cli/src/commands/onboard.ts:1-73](), [cli/src/commands/doctor.ts:1-50](), [cli/src/commands/configure.ts:1-40]()

---

## Board-Connected Client Subcommands

Beyond local instance management, the CLI includes client subcommands that communicate with a running Paperclip board over HTTP/API. These commands include:
- `issue`: Create, list, inspect, and update issues/tasks [cli/src/index.ts:19]
- `agent`: Manage agent rosters and configurations [cli/src/index.ts:20]
- `company`: Company and workspace administration [cli/src/index.ts:18]
- `approval`: Inspect and resolve pending governance approvals [cli/src/index.ts:23]
- `auth login`: Browser-approved authentication flows that mint and securely store API tokens [doc/CLI.md:9-25], interacting with the server-side authentication router [server/src/services/board-auth.ts] and CLI auth helper [cli/src/client/board-auth.ts].

Sources: [cli/src/index.ts:18-45](), [doc/CLI.md:9-44](), [cli/src/client/board-auth.ts]()

---

## CLI Flows versus Server Bootstrap

The CLI management flow differs fundamentally from the server's own direct bootstrap sequence:

| Dimension | CLI Managed Run (`paperclipai run`) | Standalone Server Bootstrap (`node dist/index.js`) |
| :--- | :--- | :--- |
| **Initialization** | Loads env files, runs `doctor`, checks worktree seeds, and launches server [cli/src/commands/run.ts:62-104]. | Starts Express app and attaches listeners directly using existing process environment. |
| **Process Tracking** | Writes runtime metadata (`runtime-info.ts`) with PID, host, and port [cli/src/commands/run.ts:114-123]. | Relies entirely on external process supervisors (systemd, docker, etc.). |
| **Bootstrap Actions** | Conditionally invokes bootstrap CEO invite generation if the instance is uninitialized [cli/src/commands/run.ts:125-132]. | Assumes database schema and admin records are already provisioned or handled via startup middleware. |

Sources: [cli/src/commands/run.ts:49-142]()

---

# Page: HTTP API Layer: Routing, Validation, and Error Handling

# HTTP API Layer: Routing, Validation, and Error Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/src/__tests__/company-delete.test.ts](cli/src/__tests__/company-delete.test.ts)
- [doc/DATABASE.md](doc/DATABASE.md)
- [doc/plans/2026-10-24-recurring-server-sleep-stack.md](doc/plans/2026-10-24-recurring-server-sleep-stack.md)
- [docs/api/companies.md](docs/api/companies.md)
- [packages/adapters/hermes/src/gateway/index.ts](packages/adapters/hermes/src/gateway/index.ts)
- [packages/adapters/hermes/src/gateway/server/config-schema.ts](packages/adapters/hermes/src/gateway/server/config-schema.ts)
- [packages/adapters/hermes/src/gateway/server/test.ts](packages/adapters/hermes/src/gateway/server/test.ts)
- [packages/adapters/hermes/src/gateway/shared/constants.ts](packages/adapters/hermes/src/gateway/shared/constants.ts)
- [packages/db/src/client.ts](packages/db/src/client.ts)
- [packages/db/src/migrations/meta/_journal.json](packages/db/src/migrations/meta/_journal.json)
- [packages/db/src/schema/chat_channels.ts](packages/db/src/schema/chat_channels.ts)
- [packages/db/src/schema/companies.ts](packages/db/src/schema/companies.ts)
- [packages/db/src/schema/heartbeat_runs.ts](packages/db/src/schema/heartbeat_runs.ts)
- [packages/db/src/schema/index.ts](packages/db/src/schema/index.ts)
- [packages/shared/src/constants.ts](packages/shared/src/constants.ts)
- [packages/shared/src/index.ts](packages/shared/src/index.ts)
- [packages/shared/src/types/company.ts](packages/shared/src/types/company.ts)
- [packages/shared/src/types/index.ts](packages/shared/src/types/index.ts)
- [packages/shared/src/types/issue.ts](packages/shared/src/types/issue.ts)
- [packages/shared/src/validators/access.test.ts](packages/shared/src/validators/access.test.ts)
- [packages/shared/src/validators/access.ts](packages/shared/src/validators/access.ts)
- [packages/shared/src/validators/asset.test.ts](packages/shared/src/validators/asset.test.ts)
- [packages/shared/src/validators/asset.ts](packages/shared/src/validators/asset.ts)
- [packages/shared/src/validators/company.ts](packages/shared/src/validators/company.ts)
- [packages/shared/src/validators/index.ts](packages/shared/src/validators/index.ts)
- [packages/shared/src/validators/issue.test.ts](packages/shared/src/validators/issue.test.ts)
- [packages/shared/src/validators/issue.ts](packages/shared/src/validators/issue.ts)
- [server/src/__tests__/app-private-hostname-gate.test.ts](server/src/__tests__/app-private-hostname-gate.test.ts)
- [server/src/__tests__/assets.test.ts](server/src/__tests__/assets.test.ts)
- [server/src/__tests__/auth-routes.test.ts](server/src/__tests__/auth-routes.test.ts)
- [server/src/__tests__/chat-channels.integration.test.ts](server/src/__tests__/chat-channels.integration.test.ts)
- [server/src/__tests__/companies-route-cross-company-authz.test.ts](server/src/__tests__/companies-route-cross-company-authz.test.ts)
- [server/src/__tests__/companies-route-path-guard.test.ts](server/src/__tests__/companies-route-path-guard.test.ts)
- [server/src/__tests__/company-branding-route.test.ts](server/src/__tests__/company-branding-route.test.ts)
- [server/src/__tests__/error-handler.test.ts](server/src/__tests__/error-handler.test.ts)
- [server/src/__tests__/http-log-aborted-response.test.ts](server/src/__tests__/http-log-aborted-response.test.ts)
- [server/src/__tests__/http-log-redaction.test.ts](server/src/__tests__/http-log-redaction.test.ts)
- [server/src/__tests__/invite-accept-gateway-defaults.test.ts](server/src/__tests__/invite-accept-gateway-defaults.test.ts)
- [server/src/__tests__/invite-onboarding-text.test.ts](server/src/__tests__/invite-onboarding-text.test.ts)
- [server/src/__tests__/issue-update-lock-contention-postgres.test.ts](server/src/__tests__/issue-update-lock-contention-postgres.test.ts)
- [server/src/__tests__/issues-service.test.ts](server/src/__tests__/issues-service.test.ts)
- [server/src/__tests__/logger-invitation-redaction.test.ts](server/src/__tests__/logger-invitation-redaction.test.ts)
- [server/src/__tests__/openapi-routes.test.ts](server/src/__tests__/openapi-routes.test.ts)
- [server/src/__tests__/openclaw-invite-prompt-route.test.ts](server/src/__tests__/openclaw-invite-prompt-route.test.ts)
- [server/src/__tests__/openrouter-catalog-error-handler.test.ts](server/src/__tests__/openrouter-catalog-error-handler.test.ts)
- [server/src/__tests__/redact-sensitive.test.ts](server/src/__tests__/redact-sensitive.test.ts)
- [server/src/__tests__/server-startup-feedback-export.test.ts](server/src/__tests__/server-startup-feedback-export.test.ts)
- [server/src/adapters/hermes-gateway-doc.ts](server/src/adapters/hermes-gateway-doc.ts)
- [server/src/app.ts](server/src/app.ts)
- [server/src/index.ts](server/src/index.ts)
- [server/src/middleware/error-handler.ts](server/src/middleware/error-handler.ts)
- [server/src/middleware/http-log-redaction.ts](server/src/middleware/http-log-redaction.ts)
- [server/src/middleware/logger.ts](server/src/middleware/logger.ts)
- [server/src/middleware/redact-sensitive.ts](server/src/middleware/redact-sensitive.ts)
- [server/src/routes/access.ts](server/src/routes/access.ts)
- [server/src/routes/assets.ts](server/src/routes/assets.ts)
- [server/src/routes/auth.ts](server/src/routes/auth.ts)
- [server/src/routes/issues.ts](server/src/routes/issues.ts)
- [server/src/routes/openapi.ts](server/src/routes/openapi.ts)
- [server/src/services/chat-channels.ts](server/src/services/chat-channels.ts)
- [server/src/services/chat-channels/interactions/confirmation-actions.ts](server/src/services/chat-channels/interactions/confirmation-actions.ts)
- [server/src/services/delivery-work-notifications.ts](server/src/services/delivery-work-notifications.ts)
- [server/src/services/issues.ts](server/src/services/issues.ts)
- [server/src/services/openrouter-models.test.ts](server/src/services/openrouter-models.test.ts)
- [server/src/services/openrouter-models.ts](server/src/services/openrouter-models.ts)
- [server/src/services/public-mcp/dot-runner.ts](server/src/services/public-mcp/dot-runner.ts)
- [ui/src/api/access.ts](ui/src/api/access.ts)
- [ui/src/api/assets.ts](ui/src/api/assets.ts)
- [ui/src/api/issues.ts](ui/src/api/issues.ts)
- [ui/src/components/CompanyPatternIcon.tsx](ui/src/components/CompanyPatternIcon.tsx)
- [ui/src/components/SentryGate.test.tsx](ui/src/components/SentryGate.test.tsx)
- [ui/src/components/SentryGate.tsx](ui/src/components/SentryGate.tsx)
- [ui/src/lib/agent-onboarding-prompt.ts](ui/src/lib/agent-onboarding-prompt.ts)
- [ui/src/lib/queryKeys.ts](ui/src/lib/queryKeys.ts)
- [ui/src/pages/CompanySettings.tsx](ui/src/pages/CompanySettings.tsx)
- [ui/src/pages/ProfileSettings.test.tsx](ui/src/pages/ProfileSettings.test.tsx)
- [ui/src/pages/ProfileSettings.tsx](ui/src/pages/ProfileSettings.tsx)

</details>



The HTTP API layer serves as the primary synchronous control plane for Paperclip. It exposes the REST and operational endpoints used by the board user interface, command-line interface, external agents, and runners. This page describes how the Express application is composed, how validation schemas are shared across packages via Zod, how OpenAPI specifications are compiled, how sensitive payload values are redacted from request logs, and the standardized error-handling contract enforced across all routes.

---

## 1. Express App Composition and Middleware Pipeline

The Express application is assembled in `server/src/app.ts` [server/src/app.ts:1-113] and booted via `server/src/index.ts`. The pipeline applies security guards, runtime context injection, parsing middleware, request logging, database operations binding, and endpoint routers in a precise sequence.

```mermaid
title "Request Pipeline and Express App Composition"
graph TD
    IncomingRequest["Client Request"] --> TrustProxy["applyTrustProxy() server/src/middleware/trust-proxy.ts"]
    TrustProxy --> HostnameGuard["privateHostnameGuard() server/src/middleware/private-hostname-guard.ts"]
    HostnameGuard --> HttpLogger["httpLogger() server/src/middleware/logger.ts"]
    HttpLogger --> Redaction["httpLogRedaction() server/src/middleware/http-log-redaction.ts"]
    Redaction --> AuthMiddleware["actorMiddleware() server/src/middleware/auth.ts"]
    AuthMiddleware --> DbMiddleware["databaseOperationMiddleware() server/src/middleware/database-operation.ts"]
    DbMiddleware --> Routers["Express Routers server/src/app.ts"]
    Routers --> ErrorHandler["errorHandler() server/src/middleware/error-handler.ts"]
    
    classDef process fill:#f9f,stroke:#333,stroke-width:2px;
```

### Key Composition Steps
1. **Trust Proxy & Hostname Filtering**: `applyTrustProxy` configures header parsing behind reverse proxies, while `privateHostnameGuard` restricts access based on configured allowed hostnames [server/src/app.ts:84-90].
2. **Logging and Redaction**: `httpLogger` records request timings, coupled with `httpLogRedaction` to scrub bearer tokens, cookies, and sensitive body attributes [server/src/middleware/logger.ts:1-50].
3. **Authentication & Authorization**: `actorMiddleware` resolves the incoming request header or session into an authoritative `AuthorizationActor` context attached to the request object [server/src/app.ts:81-81].
4. **Database Operations**: `databaseOperationMiddleware` binds a transactional or pooled database handle (`Db`) to the request lifecycle [server/src/app.ts:22-22].
5. **Domain Routers**: Specific domain routers (e.g., `companyRoutes`, `agentRoutes`, `issueRoutes`) handle routed endpoints.
6. **Centralized Error Handling**: `errorHandler` catches unhandled exceptions and validation rejections, translating them into standardized JSON error responses [server/src/app.ts:79-79].

Sources: `server/src/app.ts:1-113`, `server/src/middleware/trust-proxy.ts`, `server/src/middleware/private-hostname-guard.ts`, `server/src/middleware/logger.ts`, `server/src/middleware/auth.ts`, `server/src/middleware/database-operation.ts`, `server/src/middleware/error-handler.ts`

---

## 2. Shared Zod Validators and Schema Architecture

Input validation across the entire stack relies on **Zod** schemas defined centrally in `packages/shared/src/validators/` and exported via `packages/shared/src/index.ts`. 

```mermaid
title "Shared Zod Validation Data Flow"
graph LR
    SharedValidators["packages/shared/src/validators/"] --> SharedExport["packages/shared/src/index.ts"]
    SharedExport --> ServerRoutes["server/src/routes/"]
    SharedExport --> OpenApiGen["server/src/routes/openapi.ts"]
    SharedExport --> UIClient

---

# Page: Repository Maps, Rules, and Authoring Skills

# Repository Maps, Rules, and Authoring Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/honeycomb-tracing/SKILL.md](.agents/skills/honeycomb-tracing/SKILL.md)
- [.agents/skills/honeycomb-tracing/agents/openai.yaml](.agents/skills/honeycomb-tracing/agents/openai.yaml)
- [.agents/skills/honeycomb-tracing/references/ci.md](.agents/skills/honeycomb-tracing/references/ci.md)
- [.agents/skills/honeycomb-tracing/references/runtime.md](.agents/skills/honeycomb-tracing/references/runtime.md)
- [.agents/skills/honeycomb-tracing/references/trace-design.md](.agents/skills/honeycomb-tracing/references/trace-design.md)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/scripts/check-pr-coauthors.mjs](.github/scripts/check-pr-coauthors.mjs)
- [.github/scripts/check-pr-dedup-search.mjs](.github/scripts/check-pr-dedup-search.mjs)
- [.github/scripts/check-pr-linked-issue.mjs](.github/scripts/check-pr-linked-issue.mjs)
- [.github/scripts/check-pr-release-bootstrap.mjs](.github/scripts/check-pr-release-bootstrap.mjs)
- [.github/scripts/run-quality-gates.mjs](.github/scripts/run-quality-gates.mjs)
- [.github/scripts/tests/check-pr-coauthors.test.mjs](.github/scripts/tests/check-pr-coauthors.test.mjs)
- [.github/scripts/tests/check-pr-dedup-search.test.mjs](.github/scripts/tests/check-pr-dedup-search.test.mjs)
- [.github/scripts/tests/check-pr-linked-issue.test.mjs](.github/scripts/tests/check-pr-linked-issue.test.mjs)
- [.github/scripts/tests/check-pr-release-bootstrap.test.mjs](.github/scripts/tests/check-pr-release-bootstrap.test.mjs)
- [.greptile/files.json](.greptile/files.json)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [doc/spec/agents-runtime.md](doc/spec/agents-runtime.md)
- [docs/agents-runtime.md](docs/agents-runtime.md)
- [docs/specs/agent-config-ui.md](docs/specs/agent-config-ui.md)
- [maps/agent-access-map/tasks.md](maps/agent-access-map/tasks.md)
- [maps/feature-map/tasks.md](maps/feature-map/tasks.md)
- [packages/shared/src/telemetry/readme-contract.test.ts](packages/shared/src/telemetry/readme-contract.test.ts)
- [rules/README.md](rules/README.md)
- [rules/api-route-expectations.mdc](rules/api-route-expectations.mdc)
- [rules/company-scope-exceptions.mdc](rules/company-scope-exceptions.mdc)
- [rules/data-paths.mdc](rules/data-paths.mdc)
- [rules/product-harness-responsibility.mdc](rules/product-harness-responsibility.mdc)
- [rules/pull-request-review.mdc](rules/pull-request-review.mdc)
- [rules/sleep-aware-background-work.mdc](rules/sleep-aware-background-work.mdc)
- [rules/ui-render-cost.mdc](rules/ui-render-cost.mdc)
- [scripts/bootstrap-npm-package.mjs](scripts/bootstrap-npm-package.mjs)
- [scripts/bootstrap-npm-package.test.mjs](scripts/bootstrap-npm-package.test.mjs)
- [scripts/check-release-package-bootstrap.mjs](scripts/check-release-package-bootstrap.mjs)
- [scripts/check-release-package-bootstrap.test.mjs](scripts/check-release-package-bootstrap.test.mjs)
- [scripts/paperclip-issue-update.sh](scripts/paperclip-issue-update.sh)
- [server/src/__tests__/file-delivery-bridges.test.ts](server/src/__tests__/file-delivery-bridges.test.ts)
- [server/src/__tests__/heartbeat-auto-checkout.test.ts](server/src/__tests__/heartbeat-auto-checkout.test.ts)
- [server/src/__tests__/issue-monitor-scheduler.test.ts](server/src/__tests__/issue-monitor-scheduler.test.ts)
- [server/src/__tests__/paperclip-issue-update-helper.test.ts](server/src/__tests__/paperclip-issue-update-helper.test.ts)
- [server/src/__tests__/paperclip-skill-utils.test.ts](server/src/__tests__/paperclip-skill-utils.test.ts)
- [server/src/services/heartbeat/scheduling.test.ts](server/src/services/heartbeat/scheduling.test.ts)
- [server/src/services/heartbeat/scheduling.ts](server/src/services/heartbeat/scheduling.ts)
- [skills/paperclip/SKILL.md](skills/paperclip/SKILL.md)
- [skills/paperclip/references/api-reference.md](skills/paperclip/references/api-reference.md)
- [skills/paperclip/references/artifacts.md](skills/paperclip/references/artifacts.md)
- [skills/paperclip/scripts/paperclip-issue-update.sh](skills/paperclip/scripts/paperclip-issue-update.sh)
- [skills/paperclip/scripts/paperclip-upload-artifact.sh](skills/paperclip/scripts/paperclip-upload-artifact.sh)
- [tests/runner-e2e/STOCK-HARNESS.md](tests/runner-e2e/STOCK-HARNESS.md)
- [tests/runner-e2e/checkout-activity.test.ts](tests/runner-e2e/checkout-activity.test.ts)
- [tests/runner-e2e/checkout-activity.ts](tests/runner-e2e/checkout-activity.ts)
- [tests/runner-e2e/context-integrity-flow.ts](tests/runner-e2e/context-integrity-flow.ts)
- [tests/runner-e2e/stock-harness-checks.d.mts](tests/runner-e2e/stock-harness-checks.d.mts)
- [tests/runner-e2e/stock-harness-checks.mjs](tests/runner-e2e/stock-harness-checks.mjs)
- [tests/runner-e2e/stock-harness-digest.test.ts](tests/runner-e2e/stock-harness-digest.test.ts)
- [tests/runner-e2e/stock-harness.ts](tests/runner-e2e/stock-harness.ts)
- [ui/src/components/IssueMonitorBanner.test.tsx](ui/src/components/IssueMonitorBanner.test.tsx)
- [ui/src/components/IssueMonitorBanner.tsx](ui/src/components/IssueMonitorBanner.tsx)
- [ui/src/lib/issue-monitor.test.tsx](ui/src/lib/issue-monitor.test.tsx)
- [ui/src/lib/issue-monitor.ts](ui/src/lib/issue-monitor.ts)

</details>



This page explains the non-code guidance surfaces that contributors, reviewers, and coding agents must navigate and maintain in the Paperclip repository. These surfaces include feature and access maps (`maps/`), scoped architecture rules (`rules/`), contributor workflows (`.agents/skills/`), and runtime agent coordination skills (`skills/`).

---

## 1. Feature Maps and Agent Access Maps (`maps/`)

The repository maintains explicit tracking maps under the `maps/` directory to bridge user-facing capabilities and agent-accessible tool boundaries with concrete source paths, routes, and validation checks. 

The two primary categories are:
- **Feature Maps (`maps/feature-map/`)**: Document user-facing capabilities, their UI entry points, sub-features, and verification procedures. For example, task creation, listing, and lifecycle behaviors are cataloged in `maps/feature-map/tasks.md`.
- **Agent Access Maps (`maps/agent-access-map/`)**: Document whether and how an AI agent can invoke specific capabilities via REST APIs, legacy CLI tools, or native runner tool calls, including policy constraints and validation requirements.

The following diagram bridges natural language feature requirements and agent access expectations to their governing code entities across routes and service modules:

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_Create[""Task Creation Request""]
        NL_AgentAccess[""Agent Tool Permission Check""]
    end

    subgraph "MappingSurface"
        FM[""maps/feature-map/tasks.md""]
        AM[""maps/agent-access-map/tasks.md""]
    end

    subgraph "CodeEntitySpace"
        IssueRoute[""server/src/routes/issues.ts""]
        ToolAuth[""server/src/services/native-runtime/paperclip-runner-tool-authority.ts""]
        IssueValidator[""packages/shared/src/validators/issue.ts""]
    end

    NL_Create --> FM
    NL_AgentAccess --> AM
    FM --> IssueRoute
    FM --> IssueValidator
    AM --> ToolAuth
    AM --> IssueRoute

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```

**Sources:** [maps/feature-map/tasks.md:1-24](), [maps/agent-access-map/tasks.md:1-18](), [server/src/routes/issues.ts:1-50](), [server/src/services/native-runtime/paperclip-runner-tool-authority.ts:1-40]()

---

## 2. Scoped Architecture Rules (`rules/*.mdc`)

Scoped rules stored in `rules/*.mdc` define architectural invariants, module boundaries, and review criteria enforced during pull request evaluations and automated quality checks. 

Each rule file begins with YAML frontmatter specifying a short `description`, applicable file paths (`globs`), and whether it applies repository-wide (`alwaysApply: true`). Reviewers and automated bots consult these declarations to evaluate pull requests against established engineering contracts.

Key rule categories include:
- **Global Invariants**: `AGENTS.md` outlines high-level rules such as company-scope isolation, contract synchronization across packages, and preservation of control-plane invariants [AGENTS.md:80-101]().
- **Scoped Module Rules**: Files like `rules/data-paths.mdc` govern telemetry and log stream separation, while `rules/api-route-expectations.mdc` mandates consistent access checks and activity logging on Express route handlers [.greptile/files.json:125-146]().

The architectural relationship between rule definitions, source files, and CI enforcement is structured as follows:

```mermaid
graph TD
    subgraph "RuleAuthoringSpace"
        RuleFile[""rules/*.mdc (Frontmatter + Policy)""]
        AgentsGuide[""AGENTS.md (Core Engineering Rules)""]
    end

    subgraph "EnforcementEngine"
        QualityGateScript[".github/scripts/run-quality-gates.mjs"]
        GreptileFiles[".greptile/files.json"]
    end

    subgraph "CodebaseScope"
        ServerRoutes[""server/src/routes/**""]
        DbSchema[""packages/db/src/schema/**""]
        SharedValidators[""packages/shared/src/**""]
    end

    AgentsGuide --> RuleFile
    GreptileFiles --> RuleFile
    RuleFile --> QualityGateScript
    QualityGateScript --> ServerRoutes
    QualityGateScript --> DbSchema
    QualityGateScript --> SharedValidators

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```

**Sources:** [AGENTS.md:26-51](), [.github/scripts/run-quality-gates.mjs:1-50](), [.greptile/files.json:1-140]()

---

## 3. Contributor Workflows vs. Runtime Coordination Skills (`.agents/skills/` vs. `skills/`)

The repository distinguishes sharply between guidance intended for human and AI *developers* modifying the codebase, and operational scripts/skills executed by agents during *runtime heartbeats*:

- **Contributor Workflows (`.agents/skills/`)**: House specialized guides and tooling for developers and coding agents working inside the repository (e.g., `.agents/skills/honeycomb-tracing/` for configuring observability traces during development).
- **Runtime Coordination Skills (`skills/`)**: Shipped runtime skills (such as `skills/paperclip/SKILL.md`) that execute inside agent heartbeats. These govern how an active agent reads task context, interacts with the control plane API, delivers work products, and updates completion status.

The boundary between repository authoring workflows and runtime coordination is defined below:

| Guidance Surface | Path Prefix | Primary Target | Authoritative Context |
| --- | --- | --- | --- |
| **Repository Rules** | `rules/*.mdc` | PR Reviewers & Coders | Architecture constraints and scope globs |
| **Feature / Access Maps** | `maps/` | System Navigators | Feature parity and API access matrix |
| **Contributor Workflows** | `.agents/skills/` | Repository Contributors | Local development tasks, tracing, and workflow automation |
| **Runtime Coordination** | `skills/` | Active Agent Runtimes | Heartbeat protocols, control-plane REST operations, artifact uploads |

**Sources:** [skills/paperclip/SKILL.md:1-25](), [AGENTS.md:52-68](), [.agents/skills/honeycomb-tracing/SKILL.md:1-10]()

---

## 4. Keeping Guidance Accurate and Synchronized

Documentation and mapping surfaces must remain synchronized with the underlying implementation. When modifying routes, database schemas, or agent capabilities, contributors are required to update all impacted layers simultaneously [AGENTS.md:85-91]().

### Verification Procedures
- **Local Verification**: Run `pnpm verify` to execute affected tests based on dependency graphs [AGENTS.md:109-120]().
- **Quality Gates**: Automated checks in `.github/scripts/run-quality-gates.mjs` validate PR structure, linked issues, and dependency configurations [.github/scripts/run-quality-gates.mjs:85-138]().
- **Test Coverage & Artifacts**: Integration tests such as `server/src/__tests__/paperclip-skill-utils.test.ts` verify artifact upload helpers and skill tool execution flows against expected API schemas [server/src/__tests__/paperclip-skill-utils.test.ts:1-45]().

**Sources:** [AGENTS.md:80-120](), [.github/scripts/run-quality-gates.mjs:85-163](), [server/src/__tests__/paperclip-skill-utils.test.ts:1-50]()

---

# Page: Agent Roster, Configuration, and Onboarding

# Agent Roster, Configuration, and Onboarding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [maps/agent-access-map/agents.md](maps/agent-access-map/agents.md)
- [maps/feature-map/agents.md](maps/feature-map/agents.md)
- [packages/adapters/claude-local/src/server/model-order.test.ts](packages/adapters/claude-local/src/server/model-order.test.ts)
- [packages/adapters/claude-local/src/server/model-order.ts](packages/adapters/claude-local/src/server/model-order.ts)
- [packages/shared/src/types/agent.ts](packages/shared/src/types/agent.ts)
- [packages/shared/src/validators/agent.ts](packages/shared/src/validators/agent.ts)
- [scripts/dev-runner-native-binary.mjs](scripts/dev-runner-native-binary.mjs)
- [server/src/__tests__/agent-adapter-validation-routes.test.ts](server/src/__tests__/agent-adapter-validation-routes.test.ts)
- [server/src/__tests__/agent-runner-platform.test.ts](server/src/__tests__/agent-runner-platform.test.ts)
- [server/src/__tests__/agent-runner-qualification-routes.test.ts](server/src/__tests__/agent-runner-qualification-routes.test.ts)
- [server/src/__tests__/agent-test-environment-routes.test.ts](server/src/__tests__/agent-test-environment-routes.test.ts)
- [server/src/__tests__/dev-runner-native-binary.test.ts](server/src/__tests__/dev-runner-native-binary.test.ts)
- [server/src/adapters/builtin-adapter-types.ts](server/src/adapters/builtin-adapter-types.ts)
- [server/src/lib/agent-runner-platform.ts](server/src/lib/agent-runner-platform.ts)
- [server/src/services/agent-environment-test-status.test.ts](server/src/services/agent-environment-test-status.test.ts)
- [server/src/services/agent-environment-test.ts](server/src/services/agent-environment-test.ts)
- [server/src/services/agent-runner-qualification.ts](server/src/services/agent-runner-qualification.ts)
- [server/src/services/agent-runner-selection.test.ts](server/src/services/agent-runner-selection.test.ts)
- [server/src/services/agent-runner-selection.ts](server/src/services/agent-runner-selection.ts)
- [tests/e2e/conference-room-typing-intro.spec.ts](tests/e2e/conference-room-typing-intro.spec.ts)
- [tests/e2e/nux-phase4-screenshots.spec.ts](tests/e2e/nux-phase4-screenshots.spec.ts)
- [tests/e2e/onboarding.spec.ts](tests/e2e/onboarding.spec.ts)
- [tests/e2e/planning-mode-visual-verification.spec.ts](tests/e2e/planning-mode-visual-verification.spec.ts)
- [ui/src/adapters/adapter-display-registry.ts](ui/src/adapters/adapter-display-registry.ts)
- [ui/src/adapters/hermes-local/index.ts](ui/src/adapters/hermes-local/index.ts)
- [ui/src/adapters/use-disabled-adapters.ts](ui/src/adapters/use-disabled-adapters.ts)
- [ui/src/api/agents.ts](ui/src/api/agents.ts)
- [ui/src/components/AdapterLoginChrome.test.tsx](ui/src/components/AdapterLoginChrome.test.tsx)
- [ui/src/components/AdapterLoginChrome.tsx](ui/src/components/AdapterLoginChrome.tsx)
- [ui/src/components/AgentConfigForm.render.test.tsx](ui/src/components/AgentConfigForm.render.test.tsx)
- [ui/src/components/AgentConfigForm.tsx](ui/src/components/AgentConfigForm.tsx)
- [ui/src/components/AgentProperties.tsx](ui/src/components/AgentProperties.tsx)
- [ui/src/components/ConfigureBuiltInAgentModal.tsx](ui/src/components/ConfigureBuiltInAgentModal.tsx)
- [ui/src/components/EntityRow.test.tsx](ui/src/components/EntityRow.test.tsx)
- [ui/src/components/EntityRow.tsx](ui/src/components/EntityRow.tsx)
- [ui/src/components/GoalProperties.tsx](ui/src/components/GoalProperties.tsx)
- [ui/src/components/ModelDropdown.test.tsx](ui/src/components/ModelDropdown.test.tsx)
- [ui/src/components/NewAgentDialog.test.tsx](ui/src/components/NewAgentDialog.test.tsx)
- [ui/src/components/NewAgentDialog.tsx](ui/src/components/NewAgentDialog.tsx)
- [ui/src/components/OnboardingWizard.adapters.test.tsx](ui/src/components/OnboardingWizard.adapters.test.tsx)
- [ui/src/components/OnboardingWizard.step.test.tsx](ui/src/components/OnboardingWizard.step.test.tsx)
- [ui/src/components/OnboardingWizard.test.tsx](ui/src/components/OnboardingWizard.test.tsx)
- [ui/src/components/OnboardingWizard.tsx](ui/src/components/OnboardingWizard.tsx)
- [ui/src/components/agent-config-primitives.tsx](ui/src/components/agent-config-primitives.tsx)
- [ui/src/components/agents/AgentBulkRoster.test.tsx](ui/src/components/agents/AgentBulkRoster.test.tsx)
- [ui/src/components/agents/AgentBulkRoster.tsx](ui/src/components/agents/AgentBulkRoster.tsx)
- [ui/src/components/agents/AgentBulkSettingsSheet.tsx](ui/src/components/agents/AgentBulkSettingsSheet.tsx)
- [ui/src/components/agents/AgentRosterFilters.tsx](ui/src/components/agents/AgentRosterFilters.tsx)
- [ui/src/components/artifacts/v1/ArtifactEmptyGraphic.tsx](ui/src/components/artifacts/v1/ArtifactEmptyGraphic.tsx)
- [ui/src/components/new-agent/AgentBasicsDialog.tsx](ui/src/components/new-agent/AgentBasicsDialog.tsx)
- [ui/src/components/new-agent/AgentProviderConnection.test.tsx](ui/src/components/new-agent/AgentProviderConnection.test.tsx)
- [ui/src/components/new-agent/AgentProviderConnection.tsx](ui/src/components/new-agent/AgentProviderConnection.tsx)
- [ui/src/components/new-agent/NewAgentSetup.tsx](ui/src/components/new-agent/NewAgentSetup.tsx)
- [ui/src/components/onboarding/OnboardingPrimitives.tsx](ui/src/components/onboarding/OnboardingPrimitives.tsx)
- [ui/src/components/onboarding/PillGuy.tsx](ui/src/components/onboarding/PillGuy.tsx)
- [ui/src/components/onboarding/Stepper.tsx](ui/src/components/onboarding/Stepper.tsx)
- [ui/src/connect-flow-preview-main.tsx](ui/src/connect-flow-preview-main.tsx)
- [ui/src/lib/agent-roster-filters.test.ts](ui/src/lib/agent-roster-filters.test.ts)
- [ui/src/lib/agent-roster-filters.ts](ui/src/lib/agent-roster-filters.ts)
- [ui/src/lib/model-utils.test.ts](ui/src/lib/model-utils.test.ts)
- [ui/src/lib/model-utils.ts](ui/src/lib/model-utils.ts)
- [ui/src/lib/new-agent-adapters.ts](ui/src/lib/new-agent-adapters.ts)
- [ui/src/lib/onboarding-agent-role.ts](ui/src/lib/onboarding-agent-role.ts)
- [ui/src/lib/onboarding-route.test.ts](ui/src/lib/onboarding-route.test.ts)
- [ui/src/lib/onboarding-route.ts](ui/src/lib/onboarding-route.ts)
- [ui/src/pages/AgentDetail.tsx](ui/src/pages/AgentDetail.tsx)
- [ui/src/pages/Agents.production.tsx](ui/src/pages/Agents.production.tsx)
- [ui/src/pages/Agents.test.tsx](ui/src/pages/Agents.test.tsx)
- [ui/src/pages/Agents.tsx](ui/src/pages/Agents.tsx)
- [ui/src/pages/NewAgent.test.tsx](ui/src/pages/NewAgent.test.tsx)
- [ui/src/pages/NewAgent.tsx](ui/src/pages/NewAgent.tsx)
- [ui/storybook/stories/agents/bulk-settings.stories.tsx](ui/storybook/stories/agents/bulk-settings.stories.tsx)
- [ui/storybook/stories/agents/codex-runner/upgrade.stories.tsx](ui/storybook/stories/agents/codex-runner/upgrade.stories.tsx)
- [ui/vite.flow-preview.config.mjs](ui/vite.flow-preview.config.mjs)

</details>



This page documents the subsystem responsible for agent provisioning, the onboarding wizard, configuration forms, Zod validators, runner selection and qualification, and environment test probes. It defines how agents are created, validated, and assigned to execution runners and environments.

---

## 1. Onboarding and Agent Creation Flow

The agent creation process spans the onboarding wizard and the agent roster creation flow. Creating an agent begins by posting an initial draft record (often name-only) to the company agents endpoint, holding the draft in a setup-pending state (`pauseReason: "setup"`, `metadata.setupAdapterPending: true`) until configuration and adapter selection are completed.

The primary entry points are `ui/src/pages/NewAgent.tsx` and `ui/src/components/OnboardingWizard.tsx`. These components guide the operator through naming the agent, picking an adapter type, configuring runtime settings, and verifying setup before finalizing the hire via `agentsApi.hire` or `agentsApi.create`.

```mermaid
graph TD
    UserAction["User Action: ui/src/pages/NewAgent.tsx"] --> Wizard["Onboarding Wizard: ui/src/components/OnboardingWizard.tsx"]
    Wizard --> PostDraft["POST Request: api/agents.ts:agentsApi.create"]
    PostDraft --> ServerCreate["Server Endpoint: companies/:companyId/agents"]
    ServerCreate --> ZodValidate["Validation Schema: packages/shared/src/validators/agent.ts:createAgentSchema"]
    ZodValidate --> PersistedDraft["Persisted Agent Draft: AgentEntity"]

    sub5["Sources: ui/src/pages/NewAgent.tsx, ui/src/components/OnboardingWizard.tsx, packages/shared/src/validators/agent.ts, ui/src/api/agents.ts"]
    click UserAction ""
    click Wizard ""
    click PostDraft ""
    click ServerCreate ""
    click ZodValidate ""
    click PersistedDraft ""
```

Sources: `ui/src/pages/NewAgent.tsx`, `ui/src/components/OnboardingWizard.tsx`, `packages/shared/src/validators/agent.ts`, `ui/src/api/agents.ts`

---

## 2. Configuration Forms and Zod Validators

Agent configuration is managed through `ui/src/components/AgentConfigForm.tsx`, which renders fields dynamically based on the selected adapter's capabilities and schema requirements. Data integrity is enforced at both the client and server boundaries using Zod validators defined in `packages/shared/src/validators/agent.ts`.

The `createAgentSchema` enforces required properties such as `name`, `adapterType`, and optional fields including `runner`, `adapterConfig`, `runtimeConfig`, `permissions`, and `budgetMonthlyCents`. Adapter-specific configurations are validated via nested refinements like `adapterConfigSchema` and `agentRuntimeConfigSchema`.

```mermaid
graph TD
    FormInput["Form Input: ui/src/components/AgentConfigForm.tsx"] --> ConfigPatch["Agent Config Overlay: ui/src/lib/agent-config-patch.ts"]
    ConfigPatch --> ZodSchema["Zod Schema Validation: packages/shared/src/validators/agent.ts:createAgentSchema"]
    ZodSchema --> EnvRefine["Environment Refinement: adapterConfigSchema"]
    EnvRefine --> RuntimeRefine["Runtime Config Check: agentRuntimeConfigSchema"]

    sub6["Sources: ui/src/components/AgentConfigForm.tsx, packages/shared/src/validators/agent.ts"]
    click FormInput ""
    click ConfigPatch ""
    click ZodSchema ""
    click EnvRefine ""
    click RuntimeRefine ""
```

Sources: `ui/src/components/AgentConfigForm.tsx`, `packages/shared/src/validators/agent.ts`

---

## 3. Runner Selection and Qualification

Paperclip supports multiple execution runners, including legacy direct adapters, paperclip runner, and automatic selection (`auto`). Runner selection logic is implemented in `server/src/services/agent-runner-selection.ts`.

When an agent is configured or qualified, the server or UI invokes validation routines to determine compatibility. The `qualifyRunner` function (`ui/src/api/agents.ts`) sends a request to check whether the target environment satisfies the runner's requirements, producing an `EnvironmentProbeResult`.

```mermaid
graph TD
    AgentConfig["Agent Configuration Record"] --> RunnerChoice["Runner Selection: server/src/services/agent-runner-selection.ts"]
    RunnerChoice --> QualifyAPI["API Call: agentsApi.qualifyRunner"]
    QualifyAPI --> ProbeResult["Environment Probe Result: EnvironmentProbeResult"]

    sub7["Sources: server/src/services/agent-runner-selection.ts, ui/src/api/agents.ts, packages/shared/src/types/agent.ts"]
    click AgentConfig ""
    click RunnerChoice ""
    click QualifyAPI ""
    click ProbeResult ""
```

Sources: `server/src/services/agent-runner-selection.ts`, `ui/src/api/agents.ts`, `packages/shared/src/types/agent.ts`

---

## 4. Environment Test Probes

Before an agent can execute runs within a specific environment, environment test probes evaluate connectivity, authentication, and execution capabilities. This is handled by `server/src/services/agent-environment-test.ts` and exposed via the `agentsApi.testEnvironment` method.

Probes test whether local or sandbox environments satisfy adapter prerequisites (such as binary availability, valid credentials, and PTY support). The result returns an `AdapterEnvironmentTestResult` detailing check statuses and error messages if any component fails.

```mermaid
graph TD
    TestTrigger["Test Invocation: ui/src/components/AgentConfigForm.tsx"] --> ProbeService["Probe Service: server/src/services/agent-environment-test.ts"]
    ProbeService --> DriverCheck["Driver Capability Check: getEnvironmentCapabilities"]
    DriverCheck --> TestResult["Probe Outcome: AdapterEnvironmentTestResult"]

    sub8["Sources: server/src/services/agent-environment-test.ts, ui/src/components/AgentConfigForm.tsx, ui/src/api/agents.ts"]
    click TestTrigger ""
    click ProbeService ""
    click DriverCheck ""
    click TestResult ""
```

Sources: `server/src/services/agent-environment-test.ts`, `ui/src/components/AgentConfigForm.tsx`, `ui/src/api/agents.ts`

---

## 5. Agent Roster and Lifecycle Management

The agent roster (`ui/src/pages/Agents.tsx`) lists non-terminated agents, filtering them by status (active, paused, error, built-in) and search queries. Detailed agent properties, configuration revisions, and runtime permissions are managed through `ui/src/pages/AgentDetail.tsx`.

Agents can be paused, resumed, or terminated. Status transitions are governed by lifecycle states, ensuring that historical records and audit logs remain intact even when an agent is retired or suspended.

```mermaid
graph TD
    RosterPage["Agent Roster: ui/src/pages/Agents.tsx"] --> FilterLogic["Filter & Search: filterAgents"]
    RosterPage --> DetailPage["Agent Detail View: ui/src/pages/AgentDetail.tsx"]
    DetailPage --> LifecycleOps["Lifecycle Controls: agentsApi.updateRuntimeSettings"]

    sub9["Sources: ui/src/pages/Agents.tsx, ui/src/pages/AgentDetail.tsx, ui/src/api/agents.ts"]
    click RosterPage ""
    click FilterLogic ""
    click DetailPage ""
    click LifecycleOps ""
```

Sources: `ui/src/pages/Agents.tsx`, `ui/src/pages/AgentDetail.tsx`, `ui/src/api/agents.ts`

---

# Page: Assistant and IDE Plugin Integrations

# Assistant and IDE Plugin Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/plugins/DISTRIBUTION-PLUGINS.md](doc/plugins/DISTRIBUTION-PLUGINS.md)
- [doc/plugins/PLUGIN_AUTHORING_GUIDE.md](doc/plugins/PLUGIN_AUTHORING_GUIDE.md)
- [doc/plugins/PLUGIN_SPEC.md](doc/plugins/PLUGIN_SPEC.md)
- [doc/plugins/ideas-from-opencode.md](doc/plugins/ideas-from-opencode.md)
- [maps/feature-map/task-coordination.md](maps/feature-map/task-coordination.md)
- [packages/plugins/sdk/README.md](packages/plugins/sdk/README.md)
- [packages/plugins/sdk/src/ui/hooks.ts](packages/plugins/sdk/src/ui/hooks.ts)
- [packages/plugins/sdk/src/ui/index.ts](packages/plugins/sdk/src/ui/index.ts)
- [packages/plugins/sdk/src/ui/types.ts](packages/plugins/sdk/src/ui/types.ts)
- [packages/shared/src/environment-support.test.ts](packages/shared/src/environment-support.test.ts)
- [packages/shared/src/environment-support.ts](packages/shared/src/environment-support.ts)
- [server/src/__tests__/bundled-plugin-registration.test.ts](server/src/__tests__/bundled-plugin-registration.test.ts)
- [server/src/__tests__/distribution-plugin-catalog.test.ts](server/src/__tests__/distribution-plugin-catalog.test.ts)
- [server/src/__tests__/helpers/bundled-image-fixture.ts](server/src/__tests__/helpers/bundled-image-fixture.ts)
- [server/src/__tests__/plugin-config-startup-delivery.test.ts](server/src/__tests__/plugin-config-startup-delivery.test.ts)
- [server/src/__tests__/plugin-database.test.ts](server/src/__tests__/plugin-database.test.ts)
- [server/src/__tests__/plugin-environment-driver-selection.test.ts](server/src/__tests__/plugin-environment-driver-selection.test.ts)
- [server/src/__tests__/plugin-loader-error-retry.test.ts](server/src/__tests__/plugin-loader-error-retry.test.ts)
- [server/src/__tests__/plugin-organization-switcher.test.ts](server/src/__tests__/plugin-organization-switcher.test.ts)
- [server/src/services/bundled-plugin-package.ts](server/src/services/bundled-plugin-package.ts)
- [server/src/services/distribution-plugin-catalog-capabilities.json](server/src/services/distribution-plugin-catalog-capabilities.json)
- [server/src/services/distribution-plugin-catalog.ts](server/src/services/distribution-plugin-catalog.ts)
- [server/src/services/plugin-capability-validator.ts](server/src/services/plugin-capability-validator.ts)
- [server/src/services/plugin-environment-driver.ts](server/src/services/plugin-environment-driver.ts)
- [server/src/services/plugin-loader.ts](server/src/services/plugin-loader.ts)
- [server/src/services/plugin-registry.ts](server/src/services/plugin-registry.ts)
- [ui/src/components/PluginOrganizationSwitcher.test.tsx](ui/src/components/PluginOrganizationSwitcher.test.tsx)
- [ui/src/components/PluginOrganizationSwitcher.tsx](ui/src/components/PluginOrganizationSwitcher.tsx)
- [ui/src/components/task-side-panel/TaskSidePanel.test.tsx](ui/src/components/task-side-panel/TaskSidePanel.test.tsx)
- [ui/src/components/task-side-panel/TaskSidePanel.tsx](ui/src/components/task-side-panel/TaskSidePanel.tsx)
- [ui/src/hooks/useTaskPluginPanels.test.tsx](ui/src/hooks/useTaskPluginPanels.test.tsx)
- [ui/src/hooks/useTaskPluginPanels.ts](ui/src/hooks/useTaskPluginPanels.ts)
- [ui/src/pages/PluginPage.tsx](ui/src/pages/PluginPage.tsx)
- [ui/src/plugins/bridge-init.ts](ui/src/plugins/bridge-init.ts)
- [ui/src/plugins/bridge.ts](ui/src/plugins/bridge.ts)
- [ui/src/plugins/slots.tsx](ui/src/plugins/slots.tsx)
- [ui/storybook/stories/documents-artifacts/html-artifacts/03-task-journey.stories.tsx](ui/storybook/stories/documents-artifacts/html-artifacts/03-task-journey.stories.tsx)

</details>



## Purpose and Scope

This page covers the architecture, package boundaries, and operational integration of assistant and IDE plugin packages (including Claude, OpenAI, and shared utility packages) within the Paperclip ecosystem. These packages provide the connective tissue between external developer environments, AI coding assistants, IDE extensions, and the core Paperclip control plane. 

Assistant and IDE integrations leverage Paperclip's plugin runtime, agent tool dispatchers, and capability systems to expose task context, file resources, and tool definitions without compromising instance security or core task invariants [doc/plugins/PLUGIN_SPEC.md:100-110]().

```
+-------------------------------------------------------------------------------+
                 Natural Language & IDE Space to Code Entity Space              
+-------------------------------------------------------------------------------+

  User / IDE Prompt                  Core Service Layer                 Persistence
  [IDE/Assistant Client] --------> [pluginLoader]                  [plugins Table]
         |                                |                               |
         | (Tools/RPC)                    | (Capability Validation)       | (State Sync)
         v                                v                               v
  [pluginToolDispatcher] --------> [pluginCapabilityValidator] ---> [pluginState]
```

Sources: 
- `[doc/plugins/PLUGIN_SPEC.md:100-110]()`
- `[server/src/services/plugin-loader.ts:1-30]()`

---

## Architecture and Package Composition

Assistant and IDE integrations are structured around modular TypeScript packages that wrap the official plugin SDK (`@paperclipai/plugin-sdk`). They share core protocol definitions, capability validators, and worker management utilities while providing specialized adapters for distinct AI runtimes (e.g., Claude, OpenAI) and IDE extension surfaces.

### Key Architectural Layers

1. **Shared Protocol & SDK Layer**: Establishes JSON-RPC communication between host processes and plugin workers, standardizing context injection, tool registration, and event subscriptions [packages/plugins/sdk/README.md:1-25]().
2. **Runtime Loader & Lifecycle Management**: Dynamically discovers, validates, and activates plugin packages via `pluginLoader` and `pluginRegistryService` [server/src/services/plugin-loader.ts:1-28](), [server/src/services/plugin-registry.ts:71-90]().
3. **Capability Gating & Security**: Enforces least-privilege execution through `pluginCapabilityValidator`, ensuring assistant-driven tools can only access authorized endpoints and data scopes [server/src/services/plugin-capability-validator.ts:1-21]().

```
+-----------------------------------------------------------------------+
                  Assistant Plugin Execution Pipeline                   
+-----------------------------------------------------------------------+

  [External Assistant / IDE]
             |
             | (JSON-RPC over Worker Process)
             v
  [pluginWorkerManager.spawnProcess]
             |
             v
  [pluginCapabilityValidator.checkOperation]
             |
             v
  [pluginRegistryService] ---> Persisted State & Plugin Records
```

Sources:
- `[server/src/services/plugin-loader.ts:1-28]()`
- `[server/src/services/plugin-registry.ts:71-90]()`
- `[server/src/services/plugin-capability-validator.ts:1-21]()`
- `[packages/plugins/sdk/README.md:1-25]()`

---

## Relationship to the In-Product Plugin System

Assistant and IDE plugins are treated as first-class citizens within Paperclip's broader plugin architecture. Rather than operating as isolated external scripts, they integrate directly with the core plugin lifecycle:

- **Manifest Declaration**: Assistant plugins define their required capabilities (such as `agent.tools.register`, `events.subscribe`, and `http.outbound`) in their manifest, which is validated at install time by `pluginManifestValidator` [server/src/services/plugin-loader.ts:40-46]().
- **Tool Registration**: Assistant-driven tools are registered via `ctx.tools.register()` in the worker setup hook, making them immediately available to agent execution loops and IDE chat interfaces [packages/plugins/sdk/README.md:85-115]().
- **UI and Panel Slots**: IDE and assistant plugins can contribute panels, sidebars, and custom tab views to the main Paperclip board UI via `PluginSlotOutlet` and dynamic ESM loading [ui/src/plugins/slots.tsx:1-20]().

```
+-----------------------------------------------------------------------+
                 Plugin UI and Tool Integration Flow                    
+-----------------------------------------------------------------------+

  [pluginLoader] ---> Discovers & Instantiates Worker Process
                            |
                            v
  [pluginCapabilityValidator] ---> Validates Declared Capabilities
                            |
                            v
  [pluginRegistryService] ---> Records Installation & Configuration
                            |
                            v
  [PluginSlotOutlet] -------> Renders Contributed UI Extensions in Board
```

Sources:
- `[server/src/services/plugin-loader.ts:40-46]()`
- `[server/src/services/plugin-registry.ts:71-90]()`
- `[server/src/services/plugin-capability-validator.ts:1-21]()`
- `[packages/plugins/sdk/README.md:85-115]()`
- `[ui/src/plugins/slots.tsx:1-20]()`

---

## Investigation and Where to Change It

When debugging assistant integrations, tool execution failures, or capability violations, contributors should inspect specific modules depending on the failure mode:

| Responsibility | Owning Source File / Path | Key Symbols & Functions |
| :--- | :--- | :--- |
| **Plugin Discovery & Activation** | `server/src/services/plugin-loader.ts` | `pluginLoader`, `installPlugin()`, `activatePlugin()` |
| **Capability Enforcement** | `server/src/services/plugin-capability-validator.ts` | `OPERATION_CAPABILITIES`, `validateManifestCapabilities()` |
| **Persistence & CRUD** | `server/src/services/plugin-registry.ts` | `pluginRegistryService()`, `getByKey()`, `install()` |
| **UI Slot Rendering** | `ui/src/plugins/slots.tsx` | `usePluginSlots()`, `PluginSlotOutlet`, `resolveRegisteredComponent()` |
| **Worker SDK & Tool Registration** | `packages/plugins/sdk/README.md` | `definePlugin()`, `runWorker()`, `ctx.tools.register()` |

Sources:
- `[server/src/services/plugin-loader.ts:1-50]()`
- `[server/src/services/plugin-capability-validator.ts:1-45]()`
- `[server/src/services/plugin-registry.ts:71-125]()`
- `[ui/src/plugins/slots.tsx:1-50]()`
- `[packages/plugins/sdk/README.md:1-50]()`

---

# Page: Instance Settings, Feature Gates, and Idle Sleep

# Instance Settings, Feature Gates, and Idle Sleep

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/idle-sleep-safety.md](doc/idle-sleep-safety.md)
- [doc/plans/2026-11-02-sleep-blocker-inventory.md](doc/plans/2026-11-02-sleep-blocker-inventory.md)
- [docs/deploy/environment-variables.md](docs/deploy/environment-variables.md)
- [packages/shared/src/feature-catalog.ts](packages/shared/src/feature-catalog.ts)
- [packages/shared/src/settings-visibility.test.ts](packages/shared/src/settings-visibility.test.ts)
- [packages/shared/src/settings-visibility.ts](packages/shared/src/settings-visibility.ts)
- [packages/shared/src/types/instance.ts](packages/shared/src/types/instance.ts)
- [packages/shared/src/validators/instance.test.ts](packages/shared/src/validators/instance.test.ts)
- [packages/shared/src/validators/instance.ts](packages/shared/src/validators/instance.ts)
- [server/src/__tests__/access-service.test.ts](server/src/__tests__/access-service.test.ts)
- [server/src/__tests__/environment-runtime-driver-contract.test.ts](server/src/__tests__/environment-runtime-driver-contract.test.ts)
- [server/src/__tests__/idle-issue-schedule.test.ts](server/src/__tests__/idle-issue-schedule.test.ts)
- [server/src/__tests__/idle-local-work.test.ts](server/src/__tests__/idle-local-work.test.ts)
- [server/src/__tests__/idle-scheduled-work.test.ts](server/src/__tests__/idle-scheduled-work.test.ts)
- [server/src/__tests__/idle-sleep-diagnostics-postgres.test.ts](server/src/__tests__/idle-sleep-diagnostics-postgres.test.ts)
- [server/src/__tests__/idle-sleep-diagnostics.test.ts](server/src/__tests__/idle-sleep-diagnostics.test.ts)
- [server/src/__tests__/idle-sleep-safety.test.ts](server/src/__tests__/idle-sleep-safety.test.ts)
- [server/src/__tests__/instance-settings-routes.test.ts](server/src/__tests__/instance-settings-routes.test.ts)
- [server/src/__tests__/instance-settings-service.test.ts](server/src/__tests__/instance-settings-service.test.ts)
- [server/src/__tests__/invite-create-route.test.ts](server/src/__tests__/invite-create-route.test.ts)
- [server/src/__tests__/invite-join-grants.test.ts](server/src/__tests__/invite-join-grants.test.ts)
- [server/src/routes/instance-settings.ts](server/src/routes/instance-settings.ts)
- [server/src/services/company-member-roles.ts](server/src/services/company-member-roles.ts)
- [server/src/services/idle-issue-schedule.ts](server/src/services/idle-issue-schedule.ts)
- [server/src/services/idle-local-work.ts](server/src/services/idle-local-work.ts)
- [server/src/services/idle-scheduled-work.ts](server/src/services/idle-scheduled-work.ts)
- [server/src/services/idle-sleep-safety.ts](server/src/services/idle-sleep-safety.ts)
- [server/src/services/instance-settings.ts](server/src/services/instance-settings.ts)
- [server/src/services/invite-grants.ts](server/src/services/invite-grants.ts)
- [ui/src/components/CompanySettingsSidebar.test.tsx](ui/src/components/CompanySettingsSidebar.test.tsx)
- [ui/src/components/CompanySettingsSidebar.tsx](ui/src/components/CompanySettingsSidebar.tsx)
- [ui/src/components/SidebarAccountMenu.production.tsx](ui/src/components/SidebarAccountMenu.production.tsx)
- [ui/src/components/SidebarAccountMenu.test.tsx](ui/src/components/SidebarAccountMenu.test.tsx)
- [ui/src/components/SidebarAccountMenu.tsx](ui/src/components/SidebarAccountMenu.tsx)
- [ui/src/components/SidebarCompanyMenu.production.tsx](ui/src/components/SidebarCompanyMenu.production.tsx)
- [ui/src/components/SidebarCompanyMenu.test.tsx](ui/src/components/SidebarCompanyMenu.test.tsx)
- [ui/src/components/SidebarCompanyMenu.tsx](ui/src/components/SidebarCompanyMenu.tsx)
- [ui/src/components/access/CompanySettingsNav.test.tsx](ui/src/components/access/CompanySettingsNav.test.tsx)
- [ui/src/components/access/CompanySettingsNav.tsx](ui/src/components/access/CompanySettingsNav.tsx)
- [ui/src/hooks/useCompanyInviteAccess.test.ts](ui/src/hooks/useCompanyInviteAccess.test.ts)
- [ui/src/hooks/useCompanyInviteAccess.ts](ui/src/hooks/useCompanyInviteAccess.ts)
- [ui/src/lib/instance-settings.test.ts](ui/src/lib/instance-settings.test.ts)
- [ui/src/lib/instance-settings.ts](ui/src/lib/instance-settings.ts)
- [ui/src/pages/InstanceExperimentalSettings.test.tsx](ui/src/pages/InstanceExperimentalSettings.test.tsx)
- [ui/src/pages/InstanceExperimentalSettings.tsx](ui/src/pages/InstanceExperimentalSettings.tsx)
- [ui/src/pages/InstanceGeneralSettings.tsx](ui/src/pages/InstanceGeneralSettings.tsx)
- [ui/src/pages/InviteUxLab.tsx](ui/src/pages/InviteUxLab.tsx)

</details>



## Purpose and Scope

This chapter explains the instance-level configuration subsystem, the runtime feature gate catalog, and the automatic idle-sleep safety logic that determines when an instance can safely suspend background processing or terminate execution. 

Paperclip maintains a dual-tier configuration store (`instance_settings` and general/experimental options) managed via administration routes [server/src/routes/instance-settings.ts:136-151] and validated through Zod schemas [packages/shared/src/validators/instance.ts:25-105]. Experimental feature flags and managed overrides control runtime behavior across self-hosted and cloud-managed topologies [server/src/services/instance-settings.ts:115-157]. Concurrently, the idle-sleep safety framework evaluates active database operations, running tasks, scheduled retries, and background plugins to guard against premature shutdowns [server/src/services/idle-sleep-safety.ts:79-110, doc/idle-sleep-safety.md:1-55].

Sources:
- [server/src/routes/instance-settings.ts:136-151]()
- [packages/shared/src/validators/instance.ts:25-105]()
- [server/src/services/instance-settings.ts:115-157]()
- [server/src/services/idle-sleep-safety.ts:79-110]()
- [doc/idle-sleep-safety.md:1-55]()

---

## Instance Settings and Feature Catalog Architecture

Instance configuration is split into two primary domains: **General Settings** (such as backup retention policies, username censoring, and execution mode constraints) and **Experimental Settings** (feature flags controlling UI layouts, adapter routing, and advanced capabilities). 

Persisted as singleton rows (`default`) in the database, these configurations are loaded and modified through `instanceSettingsService` [server/src/services/instance-settings.ts:58-63]. The feature catalog defines default values for both self-hosted and cloud-managed deployments, allowing operators or cloud control planes to apply overlays.

```mermaid
graph TD
    subgraph "Storage & Validation Space"
    D["db.instanceSettings"] -->|Parsed by| V["instanceExperimentalSettingsSchema"]
    V -->|Normalized by| N["normalizeExperimentalSettings"]
    end

    subgraph "Resolution Space"
    N -->|Merged with Managed Config| O["applyManagedExperimentalOverlay"]
    O -->|Filtered by Visibility| F["getHiddenSettings"]
    end

    subgraph "API & UI Space"
    F -->|Served via| R["instanceSettingsRoutes"]
    R -->|Rendered in| U["InstanceExperimentalSettings"]
    end
```

Sources:
- [server/src/services/instance-settings.ts:58-63]()
- [packages/shared/src/validators/instance.ts:25-105]()
- [server/src/routes/instance-settings.ts:136-151]()
- [ui/src/pages/InstanceExperimentalSettings.tsx:125-143]()

---

## Runtime Resolution of Feature Gates and Managed Overlays

When a request evaluates an experimental feature flag, the server normalizes stored JSON settings against `instanceExperimentalSettingsSchema` [packages/shared/src/validators/instance.ts:41-105]. For cloud-managed instances, managed configuration overrides (`ManagedInstanceConfig`) overlay specific feature flags, tagging them with metadata (`managedBy: "paperclip-cloud"`) [packages/shared/src/validators/instance.ts:121-124].

```mermaid
sequenceDiagram
    participant Client as "Client UI / API"
    participant Route as "instanceSettingsRoutes"
    participant Svc as "instanceSettingsService"
    participant Managed as "getManagedInstanceConfig"

    Client->>Route: GET /api/instance/settings/experimental
    Route->>Svc: getExperimental()
    Svc->>Managed: getManagedInstanceConfig()
    Managed-->>Svc: ManagedInstanceConfig (features)
    Svc->>Svc: applyManagedExperimentalOverlay()
    Svc-->>Route: InstanceExperimentalSettingsWithManaged
    Route-->>Client: JSON Response (with managedKeys)
```

Operators are prevented from mutating cloud-managed flags via `assertNoHiddenSettingChanges` in the routing layer [server/src/routes/instance-settings.ts:60-74]. If a patch attempts to modify an operator-hidden setting whose value differs from current storage, the server rejects the request with a `settings_operator_managed` error [server/src/routes/instance-settings.ts:68-73].

Sources:
- [packages/shared/src/validators/instance.ts:41-124]()
- [server/src/routes/instance-settings.ts:60-74]()
- [server/src/services/instance-settings.ts:115-157]()

---

## Idle-Sleep Safety Logic and Task Drains

To prevent instances from terminating while active work is underway, the idle-sleep safety subsystem (`readIdleSleepSafety`) inspects a rigorous set of database queries and runtime states [server/src/services/idle-sleep-safety.ts:49-58, server/src/services/idle-sleep-safety.ts:79-110]. 

The safety evaluation inspects `WORK_CHECKS`, checking conditions such as running agent processes, uncommitted cost accounting, pending retries in `heartbeat_runs`, unfinalized instruction working copies, sandbox creation operations, and budget enforcement discrepancies [server/src/services/idle-sleep-safety.ts:79-110].

```mermaid
graph TD
    subgraph "Control Plane & Ingress"
    H["Host Ingress / Cloud Controller"] -->|POST /api/instance/task-drain| R["instanceSettingsRoutes"]
    R -->|Enqueues via| Q["withTaskDrainTransition"]
    end

    subgraph "Idle Sleep Verification Space"
    Q -->|Calls| S["readIdleSleepSafety"]
    S -->|Queries Work Inventory| W["WORK_CHECKS"]
    W -->|Agents / Runs / Budgets / MCP| DB["Database Snapshot"]
    end

    subgraph "Decision Output"
    DB -->|No Active Work Found| OUT1["backgroundWork: none (Safe to Sleep)"]
    DB -->|Active Runs / Work Detected| OUT2["backgroundWork: present (Keep Awake)"]
    end
```

### Hosting Protocol and Task Drains
1. **Admission Holding**: External admission is held at the hosting layer [doc/idle-sleep-safety.md:36-38].
2. **Drain Initiation**: The host sends `POST /api/instance/task-drain` with `{ "purpose": "idle", "ttlMs": 120000 }` (requiring a TTL between 5 and 300 seconds) [doc/idle-sleep-safety.md:39-42].
3. **Safety Polling**: The host polls `GET /api/instance/task-drain?idleSleepSafety=1&ownerId=<owner>`. Only when `{ "version": 1, "backgroundWork": "none" }` is returned does the instance permit ordinary idle sleep [doc/idle-sleep-safety.md:3-7, doc/idle-sleep-safety.md:43-48].
4. **HTTP Gate**: Once an idle hold is active, new tenant HTTP requests and WebSocket upgrades receive `503` with `Retry-After: 1` [doc/idle-sleep-safety.md:56-59].

Sources:
- [server/src/services/idle-sleep-safety.ts:49-110]()
- [doc/idle-sleep-safety.md:1-59]()
- [server/src/routes/instance-settings.ts:115-134]()

---

## Where to Change It & Investigation Playbook

| Responsibility | Source Location | Key Functions / Classes | Regression Tests |
| :--- | :--- | :--- | :--- |
| **Experimental Settings Schemas** | `packages/shared/src/validators/instance.ts` | `instanceExperimentalSettingsSchema`, `patchInstanceExperimentalSettingsSchema` | `packages/shared/src/validators/instance.test.ts` |
| **Settings Service & Normalization** | `server/src/services/instance-settings.ts` | `applyExperimentalSettingsPatch`, `normalizeExperimentalSettings` | `server/src/__tests__/instance-settings-service.test.ts` |
| **Instance Settings Routes & Guards** | `server/src/routes/instance-settings.ts` | `instanceSettingsRoutes`, `assertNoHiddenSettingChanges` | `server/src/__tests__/instance-settings-routes.test.ts` |
| **Idle Sleep Safety & Work Checks** | `server/src/services/idle-sleep-safety.ts` | `readIdleSleepSafety`, `WORK_CHECKS` | `server/src/__tests__/idle-sleep-safety.test.ts` |

### Investigation Steps for Characteristic Failures
- **Instance refusing to sleep**: Query `GET /api/instance/task-drain?idleSleepSafety=1&idleSleepDiagnostics=1&ownerId=<owner>` with administrative credentials to inspect fixed-key blocker diagnostics and identify which query in `WORK_CHECKS` returned positive rows [doc/idle-sleep-safety.md:18-24].
- **Operator-managed setting rejected**: Check if the hosting configuration (`ManagedInstanceConfig`) overrides the key. The routing layer prohibits modifications to managed flags unless the value matches the operator-provided default [server/src/routes/instance-settings.ts:60-74].

Sources:
- [packages/shared/src/validators/instance.ts:25-120]()
- [server/src/services/instance-settings.ts:115-157]()
- [server/src/routes/instance-settings.ts:60-151]()
- [server/src/services/idle-sleep-safety.ts:49-110]()
- [doc/idle-sleep-safety.md:18-32]()

---

# Page: Activity Audit History

# Activity Audit History

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/src/__tests__/company-delete.test.ts](cli/src/__tests__/company-delete.test.ts)
- [docs/api/companies.md](docs/api/companies.md)
- [packages/adapters/hermes/src/gateway/index.ts](packages/adapters/hermes/src/gateway/index.ts)
- [packages/adapters/hermes/src/gateway/server/config-schema.ts](packages/adapters/hermes/src/gateway/server/config-schema.ts)
- [packages/adapters/hermes/src/gateway/server/test.ts](packages/adapters/hermes/src/gateway/server/test.ts)
- [packages/adapters/hermes/src/gateway/shared/constants.ts](packages/adapters/hermes/src/gateway/shared/constants.ts)
- [packages/db/src/schema/companies.ts](packages/db/src/schema/companies.ts)
- [packages/shared/src/types/activity.ts](packages/shared/src/types/activity.ts)
- [packages/shared/src/types/company.ts](packages/shared/src/types/company.ts)
- [packages/shared/src/validators/access.test.ts](packages/shared/src/validators/access.test.ts)
- [packages/shared/src/validators/access.ts](packages/shared/src/validators/access.ts)
- [packages/shared/src/validators/asset.test.ts](packages/shared/src/validators/asset.test.ts)
- [packages/shared/src/validators/asset.ts](packages/shared/src/validators/asset.ts)
- [packages/shared/src/validators/company.ts](packages/shared/src/validators/company.ts)
- [server/src/__tests__/activity-routes.test.ts](server/src/__tests__/activity-routes.test.ts)
- [server/src/__tests__/activity-service.test.ts](server/src/__tests__/activity-service.test.ts)
- [server/src/__tests__/assets.test.ts](server/src/__tests__/assets.test.ts)
- [server/src/__tests__/auth-routes.test.ts](server/src/__tests__/auth-routes.test.ts)
- [server/src/__tests__/companies-route-cross-company-authz.test.ts](server/src/__tests__/companies-route-cross-company-authz.test.ts)
- [server/src/__tests__/companies-route-path-guard.test.ts](server/src/__tests__/companies-route-path-guard.test.ts)
- [server/src/__tests__/company-branding-route.test.ts](server/src/__tests__/company-branding-route.test.ts)
- [server/src/__tests__/heartbeat-paused-assignee-new-task.test.ts](server/src/__tests__/heartbeat-paused-assignee-new-task.test.ts)
- [server/src/__tests__/invite-accept-gateway-defaults.test.ts](server/src/__tests__/invite-accept-gateway-defaults.test.ts)
- [server/src/__tests__/invite-onboarding-text.test.ts](server/src/__tests__/invite-onboarding-text.test.ts)
- [server/src/__tests__/openclaw-invite-prompt-route.test.ts](server/src/__tests__/openclaw-invite-prompt-route.test.ts)
- [server/src/adapters/hermes-gateway-doc.ts](server/src/adapters/hermes-gateway-doc.ts)
- [server/src/routes/access.ts](server/src/routes/access.ts)
- [server/src/routes/activity.ts](server/src/routes/activity.ts)
- [server/src/routes/assets.ts](server/src/routes/assets.ts)
- [server/src/routes/auth.ts](server/src/routes/auth.ts)
- [server/src/services/activity-log.ts](server/src/services/activity-log.ts)
- [server/src/services/activity.ts](server/src/services/activity.ts)
- [server/src/services/public-mcp/dot-runner.ts](server/src/services/public-mcp/dot-runner.ts)
- [ui/src/api/access.ts](ui/src/api/access.ts)
- [ui/src/api/activity.ts](ui/src/api/activity.ts)
- [ui/src/api/assets.ts](ui/src/api/assets.ts)
- [ui/src/components/CompanyPatternIcon.tsx](ui/src/components/CompanyPatternIcon.tsx)
- [ui/src/components/SentryGate.test.tsx](ui/src/components/SentryGate.test.tsx)
- [ui/src/components/SentryGate.tsx](ui/src/components/SentryGate.tsx)
- [ui/src/lib/agent-onboarding-prompt.ts](ui/src/lib/agent-onboarding-prompt.ts)
- [ui/src/pages/CompanySettings.tsx](ui/src/pages/CompanySettings.tsx)
- [ui/src/pages/ProfileSettings.test.tsx](ui/src/pages/ProfileSettings.test.tsx)
- [ui/src/pages/ProfileSettings.tsx](ui/src/pages/ProfileSettings.tsx)

</details>



This page could not be generated properly.

---

# Page: CI Pipelines and Test Selection

# CI Pipelines and Test Selection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ci-task-matrix.json](.github/ci-task-matrix.json)
- [.github/scripts/tests/ci-plan.test.mjs](.github/scripts/tests/ci-plan.test.mjs)
- [.github/scripts/tests/ci-routing.test.mjs](.github/scripts/tests/ci-routing.test.mjs)
- [.github/scripts/tests/pr-dependency-cache.test.mjs](.github/scripts/tests/pr-dependency-cache.test.mjs)
- [.github/workflows/ci-incremental-qualification.yml](.github/workflows/ci-incremental-qualification.yml)
- [.github/workflows/ci-routing.yml](.github/workflows/ci-routing.yml)
- [.github/workflows/commitperclip-review.yml](.github/workflows/commitperclip-review.yml)
- [.github/workflows/e2e.yml](.github/workflows/e2e.yml)
- [.github/workflows/pr-trusted.yml](.github/workflows/pr-trusted.yml)
- [.github/workflows/pr.yml](.github/workflows/pr.yml)
- [.github/workflows/refresh-lockfile.yml](.github/workflows/refresh-lockfile.yml)
- [.github/workflows/release-smoke.yml](.github/workflows/release-smoke.yml)
- [doc/plans/chat-adapters/2026-09-04-chat-adapters-browser-e2e-runbook.md](doc/plans/chat-adapters/2026-09-04-chat-adapters-browser-e2e-runbook.md)
- [package.json](package.json)
- [packages/paperclip-runner/scripts/run-pr-vitest-lane.mjs](packages/paperclip-runner/scripts/run-pr-vitest-lane.mjs)
- [packages/plugins/examples/plugin-authoring-smoke-example/package.json](packages/plugins/examples/plugin-authoring-smoke-example/package.json)
- [packages/plugins/examples/plugin-file-browser-example/package.json](packages/plugins/examples/plugin-file-browser-example/package.json)
- [packages/plugins/examples/plugin-hello-world-example/package.json](packages/plugins/examples/plugin-hello-world-example/package.json)
- [packages/plugins/examples/plugin-kitchen-sink-example/package.json](packages/plugins/examples/plugin-kitchen-sink-example/package.json)
- [packages/plugins/examples/plugin-orchestration-smoke-example/package.json](packages/plugins/examples/plugin-orchestration-smoke-example/package.json)
- [packages/plugins/plugin-llm-wiki/package.json](packages/plugins/plugin-llm-wiki/package.json)
- [packages/plugins/plugin-workspace-diff/package.json](packages/plugins/plugin-workspace-diff/package.json)
- [packages/plugins/sandbox-providers/daytona/pnpm-lock.yaml](packages/plugins/sandbox-providers/daytona/pnpm-lock.yaml)
- [packages/plugins/sdk/package.json](packages/plugins/sdk/package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [scripts/__tests__/ci-typecheck-lane.test.mjs](scripts/__tests__/ci-typecheck-lane.test.mjs)
- [scripts/__tests__/e2e-shard.test.mjs](scripts/__tests__/e2e-shard.test.mjs)
- [scripts/__tests__/run-vitest-stable-shard.test.mjs](scripts/__tests__/run-vitest-stable-shard.test.mjs)
- [scripts/__tests__/runner-debug-crate-cache.test.mjs](scripts/__tests__/runner-debug-crate-cache.test.mjs)
- [scripts/__tests__/runner-release-crate-cache.test.mjs](scripts/__tests__/runner-release-crate-cache.test.mjs)
- [scripts/chat-shard-durations.json](scripts/chat-shard-durations.json)
- [scripts/ci-typecheck-lane.mjs](scripts/ci-typecheck-lane.mjs)
- [scripts/ci/pr-run-durations.mjs](scripts/ci/pr-run-durations.mjs)
- [scripts/ci/refresh-chat-shard-durations.mjs](scripts/ci/refresh-chat-shard-durations.mjs)
- [scripts/ci/refresh-test-durations.mjs](scripts/ci/refresh-test-durations.mjs)
- [scripts/ci/select-tests.mjs](scripts/ci/select-tests.mjs)
- [scripts/ci/test-selection-pr-timings.test.mjs](scripts/ci/test-selection-pr-timings.test.mjs)
- [scripts/ci/test-selection-regression.integration.test.mjs](scripts/ci/test-selection-regression.integration.test.mjs)
- [scripts/ci/test-selection.integration.test.mjs](scripts/ci/test-selection.integration.test.mjs)
- [scripts/ci/vitest-selection-graph.mjs](scripts/ci/vitest-selection-graph.mjs)
- [scripts/general-server-shard-durations.json](scripts/general-server-shard-durations.json)
- [scripts/run-typecheck-build-gaps.mjs](scripts/run-typecheck-build-gaps.mjs)
- [scripts/run-vitest-stable.mjs](scripts/run-vitest-stable.mjs)
- [scripts/runner-debug-crate-cache.mjs](scripts/runner-debug-crate-cache.mjs)
- [scripts/runner-release-crate-cache.mjs](scripts/runner-release-crate-cache.mjs)
- [scripts/test-line-shard.mjs](scripts/test-line-shard.mjs)
- [scripts/typecheck-sandbox-providers/pnpm-lock.yaml](scripts/typecheck-sandbox-providers/pnpm-lock.yaml)
- [scripts/typecheck-test-programs.mjs](scripts/typecheck-test-programs.mjs)
- [scripts/typecheck-test-programs.test.mjs](scripts/typecheck-test-programs.test.mjs)
- [server/scripts/reporting-lock-policy.test.mjs](server/scripts/reporting-lock-policy.test.mjs)
- [server/scripts/typecheck-layers.mjs](server/scripts/typecheck-layers.mjs)
- [server/scripts/typecheck-layers.test.mjs](server/scripts/typecheck-layers.test.mjs)
- [server/src/__tests__/vitest-chat-shards.test.ts](server/src/__tests__/vitest-chat-shards.test.ts)
- [tests/runner-e2e/prepare-report-lock.d.mts](tests/runner-e2e/prepare-report-lock.d.mts)
- [tests/runner-e2e/prepare-report-lock.mjs](tests/runner-e2e/prepare-report-lock.mjs)
- [tests/runner-e2e/prepare-report-lock.test.ts](tests/runner-e2e/prepare-report-lock.test.ts)
- [tests/runner-e2e/report-lock.json](tests/runner-e2e/report-lock.json)
- [tests/runner-e2e/report-lock.patch](tests/runner-e2e/report-lock.patch)
- [tests/runner-e2e/source-sdk-public-inputs.json](tests/runner-e2e/source-sdk-public-inputs.json)
- [turbo.json](turbo.json)
- [ui/package.json](ui/package.json)

</details>



This leaf page documents Paperclip's continuous integration (CI) architecture, workflow routing, test selection heuristics, sharding mechanisms, typecheck validation layers, and lockfile/report-lock security policies that govern paid and trusted pipeline runs.

---

## 1. CI Workflow Architecture and Routing

Paperclip uses a decoupled two-step GitHub Actions workflow pattern to prevent untrusted pull requests from altering execution definitions or gaining unauthorized credentials. 

The entry point is [/.github/workflows/pr.yml:1-19]() which listens to pull request events, checks label criteria (`profile-ci`, `full-ci`), and delegates execution to the immutable CODEOWNERS-protected reusable workflow [/.github/workflows/pr-trusted.yml:1-46](). Routing decisions, runner selections, and scope checks are pre-calculated by [/.github/workflows/ci-routing.yml]().

```mermaid
graph TD
    A["PR_Event"] -->|Trigger| B[".github/workflows/pr.yml"]
    B -->|Delegates| C[".github/workflows/ci-routing.yml"]
    C -->|Outputs Plan & Runner| D[".github/workflows/pr-trusted.yml"]
    D -->|Executes Job| E["gate"]
    D -->|Executes Job| F["test_selection"]
    D -->|Executes Job| G["policy"]
    
    subgraph "Execution Pipeline"
        E
        F
        G
    end

    classDef default fill:none,stroke:#000,stroke-width:1px;
```

**Sources:** [/.github/workflows/pr.yml:1-19](), [/.github/workflows/pr-trusted.yml:1-46]()

---

## 2. Test Selection, Sharding, and Timing

To optimize feedback loops on pull requests, Paperclip analyzes the source code diff to determine test eligibility, avoiding unnecessary full-matrix executions when changes are isolated.

### Source-Diff Eligibility and Selection
The script `[scripts/ci/select-tests.mjs]()` performs graph analysis on the PR diff. If eligible, it generates `.ci-test-selection/plan.json` and `.ci-test-selection/audit.json` [/.github/workflows/pr-trusted.yml:84-99](). 

### Vitest Sharding Mechanics
Test execution is managed centrally by `[scripts/run-vitest-stable.mjs]()`, which coordinates test groups, serial execution overrides, and distributed shards using pre-computed duration manifests:
- `[scripts/general-server-shard-durations.json]()`
- `[scripts/serialized-shard-durations.json]()`
- `[scripts/chat-shard-durations.json]()`

```mermaid
graph TD
    A["scripts/ci/select-tests.mjs"] -->|Generates Plan| B[".ci-test-selection/plan.json"]
    B -->|Consumed by| C["scripts/run-vitest-stable.mjs"]
    C -->|Loads Durations| D["general-server-shard-durations.json"]
    C -->|Partitions Suites| E["Serialized Lane"]
    C -->|Partitions Suites| F["General Shards"]
    C -->|Partitions Suites| G["Workspace Lanes"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```

As defined in `[scripts/run-vitest-stable.mjs:49-76]`, route, routes, and authz test patterns (`routeTestPattern`) are isolated to the serialized execution lane to prevent database race conditions during concurrent HTTP assertions:
```typescript
const routeTestPattern = /[^/]*(?:route|routes|authz)[^/]*\.test\.ts$/;
```

**Sources:** [/.github/workflows/pr-trusted.yml:30-119](), [/scripts/run-vitest-stable.mjs:1-128]()

---

## 3. Quality Gates and Typecheck Lanes

Typecheck validation and static analysis occur across dedicated workflow steps and script wrappers to enforce strict workspace modularity:
- Workspace-level typechecking is driven by `[package.json:24]()` executing `pnpm -r typecheck`.
- Layer isolation checks are enforced via `[server/scripts/typecheck-layers.mjs]()`.
- CI typecheck verification lanes are managed by `[scripts/ci-typecheck-lane.mjs]()`.

```mermaid
graph TD
    A["pnpm_run_typecheck"] -->|Delegates to Workspace| B["server/scripts/typecheck-layers.mjs"]
    A -->|Delegates to CLI| C["scripts/ci-typecheck-lane.mjs"]
    B -->|Validates Imports| D["Layer Boundaries"]
    C -->|Verifies Programs| E["TypeScript Compiler API"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```

**Sources:** [/package.json:22-25](), [/scripts/ci-typecheck-lane.mjs](), [/server/scripts/typecheck-layers.mjs]()

---

## 4. Lockfile and Report-Lock Policies

To guard paid pipeline runs, dependency integrity and lockfile modifications are heavily restricted. Untrusted pull requests cannot modify lockfile structures or mint unverified dependency hashes.

The background synchronization process is governed by [/.github/workflows/refresh-lockfile.yml:1-50](), which relies on strict environment gating (`lockfile-refresh`) restricted to the `master` branch. Dependency changes must align with the verification proofs recorded in `[tests/runner-e2e/report-lock.json:1-6]()` and patch files such as `[tests/runner-e2e/report-lock.patch:1-5]`.

```mermaid
graph TD
    A["Refresh_Lockfile_Workflow"] -->|Checks Environment| B["lockfile-refresh"]
    B -->|Validates Trusted Lock| C[".github/scripts/lockfile-trust.mjs"]
    C -->|Verifies Hashes| D["tests/runner-e2e/report-lock.json"]
    D -->|Gates Paid Runs| E["Pipeline Execution"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```

**Sources:** [/.github/workflows/refresh-lockfile.yml:1-50](), [/tests/runner-e2e/report-lock.json:1-6](), [/tests/runner-e2e/report-lock.patch:1-5]()

---

## 5. Where to Change It (Contribution Map)

| Responsibility | Owning Source File / Script | Key Regression Tests | Investigation Steps |
| :--- | :--- | :--- | :--- |
| **Workflow Routing** | [/.github/workflows/ci-routing.yml]() | [/.github/scripts/tests/ci-routing.test.mjs]() | Validate job outputs and matrix expressions against GitHub Actions syntax rules. |
| **Test Selection Rules** | [/scripts/ci/select-tests.mjs]() | [/scripts/ci/test-selection.integration.test.mjs]() | Inspect `.ci-test-selection/audit.json` to see why a test file was included or excluded. |
| **Shard Distribution** | [/scripts/run-vitest-stable.mjs]() | [/scripts/__tests__/run-vitest-stable-shard.test.mjs]() | Run with `--dry-run` flag to check file assignment across active shard indexes. |
| **Lockfile Policies** | [/.github/workflows/refresh-lockfile.yml]() | [/tests/runner-e2e/prepare-report-lock.mjs]() | Check git diff for unauthorized package changes outside permitted `LOCKFILES`. |

**Sources:** [/.github/workflows/ci-routing.yml](), [/scripts/ci/select-tests.mjs](), [/scripts/run-vitest-stable.mjs](), [/.github/workflows/refresh-lockfile.yml]()

---

# Page: Restart Chaos and Resilience Harness

# Restart Chaos and Resilience Harness

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/plans/2026-11-07-durable-ownership-and-reconciliation.md](doc/plans/2026-11-07-durable-ownership-and-reconciliation.md)
- [doc/plans/2026-11-07-ttft-baseline.md](doc/plans/2026-11-07-ttft-baseline.md)
- [doc/plans/2026-11-11-staging-failures-vs-chaos-coverage.md](doc/plans/2026-11-11-staging-failures-vs-chaos-coverage.md)
- [packages/paperclip-runner/src/live/runnerd-bootstrap-ticket-refresh.test.ts](packages/paperclip-runner/src/live/runnerd-bootstrap-ticket-refresh.test.ts)
- [packages/paperclip-runner/src/live/runnerd-codex-transport-startup-steps.test.ts](packages/paperclip-runner/src/live/runnerd-codex-transport-startup-steps.test.ts)
- [server/src/services/native-runtime/native-run-trace.test.ts](server/src/services/native-runtime/native-run-trace.test.ts)
- [server/src/services/native-runtime/native-run-trace.ts](server/src/services/native-runtime/native-run-trace.ts)
- [server/src/services/native-runtime/native-speed-budgets.test.ts](server/src/services/native-runtime/native-speed-budgets.test.ts)
- [server/src/services/native-runtime/native-speed-budgets.ts](server/src/services/native-runtime/native-speed-budgets.ts)
- [tests/restart-chaos/README.md](tests/restart-chaos/README.md)
- [tests/restart-chaos/class-r.test.ts](tests/restart-chaos/class-r.test.ts)
- [tests/restart-chaos/class-r.ts](tests/restart-chaos/class-r.ts)
- [tests/restart-chaos/config.ts](tests/restart-chaos/config.ts)
- [tests/restart-chaos/daytona-runner-logs.ts](tests/restart-chaos/daytona-runner-logs.ts)
- [tests/restart-chaos/grader.test.ts](tests/restart-chaos/grader.test.ts)
- [tests/restart-chaos/grader.ts](tests/restart-chaos/grader.ts)
- [tests/restart-chaos/journey-matrix.ts](tests/restart-chaos/journey-matrix.ts)
- [tests/restart-chaos/journeys.ts](tests/restart-chaos/journeys.ts)
- [tests/restart-chaos/main.ts](tests/restart-chaos/main.ts)
- [tests/restart-chaos/observer.test.ts](tests/restart-chaos/observer.test.ts)
- [tests/restart-chaos/observer.ts](tests/restart-chaos/observer.ts)
- [tests/restart-chaos/redeploy.ts](tests/restart-chaos/redeploy.ts)
- [tests/restart-chaos/scheduler.test.ts](tests/restart-chaos/scheduler.test.ts)
- [tests/restart-chaos/scheduler.ts](tests/restart-chaos/scheduler.ts)
- [tests/restart-chaos/seed.test.ts](tests/restart-chaos/seed.test.ts)
- [tests/restart-chaos/seed.ts](tests/restart-chaos/seed.ts)
- [tests/restart-chaos/supervisor.ts](tests/restart-chaos/supervisor.ts)
- [tests/restart-chaos/ttft-baseline-stats.test.ts](tests/restart-chaos/ttft-baseline-stats.test.ts)
- [tests/restart-chaos/ttft-baseline-stats.ts](tests/restart-chaos/ttft-baseline-stats.ts)
- [tests/restart-chaos/ttft-baseline.ts](tests/restart-chaos/ttft-baseline.ts)
- [tests/restart-chaos/types.ts](tests/restart-chaos/types.ts)
- [tests/restart-chaos/wave-speed.test.ts](tests/restart-chaos/wave-speed.test.ts)
- [tests/restart-chaos/wave-speed.ts](tests/restart-chaos/wave-speed.ts)
- [tests/restart-chaos/workloads.ts](tests/restart-chaos/workloads.ts)

</details>



The `tests/restart-chaos` harness is an automated control-plane resilience testing system designed to prove that Paperclip can survive sudden process death, network partitions, configuration reloads, and database or storage disruptions without corrupting state, losing durable ownership, or stalling tasks indefinitely [tests/restart-chaos/README.md:1-10](). Unlike mock-heavy unit tests, it spins up an isolated, fully functional Paperclip control plane backed by an embedded Postgres instance, seeds a realistic "Chaos Lab" company, launches real agent tasks via supported adapters (`codex`, `claude`, `opencode`), injects catastrophic faults mid-execution, and grades every task using deterministic T-oracles and rule sets [tests/restart-chaos/README.md:5-10]().

---

## Harness Architecture and Workload Seeding

The chaos harness operates by creating an isolated control-plane instance with its own temporary `PAPERCLIP_HOME`, a dedicated embedded Postgres database, and an assigned loopback port [tests/restart-chaos/README.md:5-10](). 

### Workload Seeding and Task Planning
Workloads represent distinct behavioral profiles for agents, ranging from simple file creation (`A1`) to long-running benchmark tools (`B5`), interactive chat turns (`C1`), governance approvals (`G1`), budget limits (`H1`), and multi-agent contention (`L1`) [tests/restart-chaos/types.ts:33-42]().

The task planning layer (`tests/restart-chaos/scheduler.ts`) combines selected adapters, workloads, triggers, and fault kinds into a deterministic schedule using a seeded pseudo-random number generator [tests/restart-chaos/scheduler.ts:72-118]().

```mermaid
graph TD
    subcode ["Code Entity Space"]
        A["tests/restart-chaos/main.ts"] --> B["tests/restart-chaos/config.ts"]
        B --> C["tests/restart-chaos/scheduler.ts::planTasks"]
        C --> D["tests/restart-chaos/seed.ts::seedChaosLab"]
        D --> E["tests/restart-chaos/supervisor.ts::ChaosSupervisor"]
    end

    subnl ["Natural Language Space"]
        L1["CLI Invocation &

---

# Page: Product Journeys and Chat Feature Catalog Testing

# Product Journeys and Chat Feature Catalog Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/chat-catalog-testops.yml](.github/workflows/chat-catalog-testops.yml)
- [.github/workflows/chat-feature-testops-retained-verification.yml](.github/workflows/chat-feature-testops-retained-verification.yml)
- [server/src/__tests__/managed-skill-content.test.ts](server/src/__tests__/managed-skill-content.test.ts)
- [server/src/services/native-runtime/model-rejected-retry.test.ts](server/src/services/native-runtime/model-rejected-retry.test.ts)
- [server/src/services/native-runtime/model-rejected-retry.ts](server/src/services/native-runtime/model-rejected-retry.ts)
- [tests/e2e/board-attachment-receipts.spec.ts](tests/e2e/board-attachment-receipts.spec.ts)
- [tests/e2e/cloud-auth.spec.ts](tests/e2e/cloud-auth.spec.ts)
- [tests/runner-e2e/CHAT-FEATURES.md](tests/runner-e2e/CHAT-FEATURES.md)
- [tests/runner-e2e/PRODUCT-JOURNEYS.md](tests/runner-e2e/PRODUCT-JOURNEYS.md)
- [tests/runner-e2e/case-outcome.ts](tests/runner-e2e/case-outcome.ts)
- [tests/runner-e2e/chat-catalog-consistency.test.ts](tests/runner-e2e/chat-catalog-consistency.test.ts)
- [tests/runner-e2e/chat-catalog-contract.test.ts](tests/runner-e2e/chat-catalog-contract.test.ts)
- [tests/runner-e2e/chat-catalog-contract.ts](tests/runner-e2e/chat-catalog-contract.ts)
- [tests/runner-e2e/chat-catalog-descriptors.json](tests/runner-e2e/chat-catalog-descriptors.json)
- [tests/runner-e2e/chat-catalog-domains/external-assistant-revoke.test.ts](tests/runner-e2e/chat-catalog-domains/external-assistant-revoke.test.ts)
- [tests/runner-e2e/chat-catalog-domains/external-assistant-revoke.ts](tests/runner-e2e/chat-catalog-domains/external-assistant-revoke.ts)
- [tests/runner-e2e/chat-catalog-domains/external-company-secret-create-dialog.test.ts](tests/runner-e2e/chat-catalog-domains/external-company-secret-create-dialog.test.ts)
- [tests/runner-e2e/chat-catalog-domains/external-company-secret-link.test.ts](tests/runner-e2e/chat-catalog-domains/external-company-secret-link.test.ts)
- [tests/runner-e2e/chat-catalog-domains/external-company-secret-link.ts](tests/runner-e2e/chat-catalog-domains/external-company-secret-link.ts)
- [tests/runner-e2e/chat-catalog-domains/external-company-secret.test.ts](tests/runner-e2e/chat-catalog-domains/external-company-secret.test.ts)
- [tests/runner-e2e/chat-catalog-domains/external-company-secret.ts](tests/runner-e2e/chat-catalog-domains/external-company-secret.ts)
- [tests/runner-e2e/chat-catalog-domains/external-personal-secret-entry-dialog.test.ts](tests/runner-e2e/chat-catalog-domains/external-personal-secret-entry-dialog.test.ts)
- [tests/runner-e2e/chat-catalog-domains/external-personal-secret-link.test.ts](tests/runner-e2e/chat-catalog-domains/external-personal-secret-link.test.ts)
- [tests/runner-e2e/chat-catalog-domains/external-personal-secret-link.ts](tests/runner-e2e/chat-catalog-domains/external-personal-secret-link.ts)
- [tests/runner-e2e/chat-catalog-domains/external-personal-secret-original-deadline.test.ts](tests/runner-e2e/chat-catalog-domains/external-personal-secret-original-deadline.test.ts)
- [tests/runner-e2e/chat-catalog-domains/external-personal-secret.test.ts](tests/runner-e2e/chat-catalog-domains/external-personal-secret.test.ts)
- [tests/runner-e2e/chat-catalog-domains/external-personal-secret.ts](tests/runner-e2e/chat-catalog-domains/external-personal-secret.ts)
- [tests/runner-e2e/chat-catalog-domains/external-private-browser-worker.ts](tests/runner-e2e/chat-catalog-domains/external-private-browser-worker.ts)
- [tests/runner-e2e/chat-catalog-domains/external-secret-setup-link.ts](tests/runner-e2e/chat-catalog-domains/external-secret-setup-link.ts)
- [tests/runner-e2e/chat-catalog-domains/identity-budget-incidents.test.ts](tests/runner-e2e/chat-catalog-domains/identity-budget-incidents.test.ts)
- [tests/runner-e2e/chat-catalog-domains/internal-private-delegation.test.ts](tests/runner-e2e/chat-catalog-domains/internal-private-delegation.test.ts)
- [tests/runner-e2e/chat-catalog-domains/internal-private-delegation.ts](tests/runner-e2e/chat-catalog-domains/internal-private-delegation.ts)
- [tests/runner-e2e/chat-catalog-domains/internal-tasks.ts](tests/runner-e2e/chat-catalog-domains/internal-tasks.ts)
- [tests/runner-e2e/chat-catalog-domains/runtime-active-steering.test.ts](tests/runner-e2e/chat-catalog-domains/runtime-active-steering.test.ts)
- [tests/runner-e2e/chat-catalog-domains/runtime-active-steering.ts](tests/runner-e2e/chat-catalog-domains/runtime-active-steering.ts)
- [tests/runner-e2e/chat-catalog-domains/runtime-discard.test.ts](tests/runner-e2e/chat-catalog-domains/runtime-discard.test.ts)
- [tests/runner-e2e/chat-catalog-domains/runtime-discard.ts](tests/runner-e2e/chat-catalog-domains/runtime-discard.ts)
- [tests/runner-e2e/chat-catalog-domains/runtime-infrastructure-retry.test.ts](tests/runner-e2e/chat-catalog-domains/runtime-infrastructure-retry.test.ts)
- [tests/runner-e2e/chat-catalog-domains/runtime-infrastructure-retry.ts](tests/runner-e2e/chat-catalog-domains/runtime-infrastructure-retry.ts)
- [tests/runner-e2e/chat-catalog-domains/runtime-multiple-handoffs.test.ts](tests/runner-e2e/chat-catalog-domains/runtime-multiple-handoffs.test.ts)
- [tests/runner-e2e/chat-catalog-domains/runtime-multiple-handoffs.ts](tests/runner-e2e/chat-catalog-domains/runtime-multiple-handoffs.ts)
- [tests/runner-e2e/chat-catalog-domains/runtime-primary.test.ts](tests/runner-e2e/chat-catalog-domains/runtime-primary.test.ts)
- [tests/runner-e2e/chat-catalog-domains/runtime-primary.ts](tests/runner-e2e/chat-catalog-domains/runtime-primary.ts)
- [tests/runner-e2e/chat-catalog-domains/runtime-queue-controls.test.ts](tests/runner-e2e/chat-catalog-domains/runtime-queue-controls.test.ts)
- [tests/runner-e2e/chat-catalog-domains/runtime-queue-controls.ts](tests/runner-e2e/chat-catalog-domains/runtime-queue-controls.ts)
- [tests/runner-e2e/chat-catalog-domains/runtime-queue.test.ts](tests/runner-e2e/chat-catalog-domains/runtime-queue.test.ts)
- [tests/runner-e2e/chat-catalog-domains/runtime-queue.ts](tests/runner-e2e/chat-catalog-domains/runtime-queue.ts)
- [tests/runner-e2e/chat-catalog-testops-streaming.mjs](tests/runner-e2e/chat-catalog-testops-streaming.mjs)
- [tests/runner-e2e/chat-catalog-testops-streaming.test.mjs](tests/runner-e2e/chat-catalog-testops-streaming.test.mjs)
- [tests/runner-e2e/chat-completion-testops-api.mjs](tests/runner-e2e/chat-completion-testops-api.mjs)
- [tests/runner-e2e/chat-completion-testops-api.test.mjs](tests/runner-e2e/chat-completion-testops-api.test.mjs)
- [tests/runner-e2e/chat-completion-testops-cli.mjs](tests/runner-e2e/chat-completion-testops-cli.mjs)
- [tests/runner-e2e/chat-completion-testops-contract.d.mts](tests/runner-e2e/chat-completion-testops-contract.d.mts)
- [tests/runner-e2e/chat-completion-testops-contract.mjs](tests/runner-e2e/chat-completion-testops-contract.mjs)
- [tests/runner-e2e/chat-completion-testops-contract.test.mjs](tests/runner-e2e/chat-completion-testops-contract.test.mjs)
- [tests/runner-e2e/chat-completion-testops-host-control.mjs](tests/runner-e2e/chat-completion-testops-host-control.mjs)
- [tests/runner-e2e/chat-feature-testops-api.mjs](tests/runner-e2e/chat-feature-testops-api.mjs)
- [tests/runner-e2e/chat-feature-testops-api.test.mjs](tests/runner-e2e/chat-feature-testops-api.test.mjs)
- [tests/runner-e2e/chat-feature-testops-cli.test.mjs](tests/runner-e2e/chat-feature-testops-cli.test.mjs)
- [tests/runner-e2e/chat-feature-testops-retained-verification.node-test.mjs](tests/runner-e2e/chat-feature-testops-retained-verification.node-test.mjs)
- [tests/runner-e2e/chat-full-catalog-testops-adapter.test.mjs](tests/runner-e2e/chat-full-catalog-testops-adapter.test.mjs)
- [tests/runner-e2e/chat-full-catalog-testops-manifest.d.mts](tests/runner-e2e/chat-full-catalog-testops-manifest.d.mts)
- [tests/runner-e2e/chat-full-catalog-testops-manifest.json](tests/runner-e2e/chat-full-catalog-testops-manifest.json)
- [tests/runner-e2e/chat-full-catalog-testops-manifest.mjs](tests/runner-e2e/chat-full-catalog-testops-manifest.mjs)
- [tests/runner-e2e/chat-full-catalog-testops-manifest.test.mjs](tests/runner-e2e/chat-full-catalog-testops-manifest.test.mjs)
- [tests/runner-e2e/chat-full-catalog-testops-reconcile.mjs](tests/runner-e2e/chat-full-catalog-testops-reconcile.mjs)
- [tests/runner-e2e/chat-linked-question.test.ts](tests/runner-e2e/chat-linked-question.test.ts)
- [tests/runner-e2e/chat-linked-question.ts](tests/runner-e2e/chat-linked-question.ts)
- [tests/runner-e2e/chat-scenarios/recovery.yaml](tests/runner-e2e/chat-scenarios/recovery.yaml)
- [tests/runner-e2e/feedback.test.ts](tests/runner-e2e/feedback.test.ts)
- [tests/runner-e2e/feedback.ts](tests/runner-e2e/feedback.ts)
- [tests/runner-e2e/fixtures/chat-repair-candidate-descriptors.json](tests/runner-e2e/fixtures/chat-repair-candidate-descriptors.json)
- [tests/runner-e2e/journey-features.ts](tests/runner-e2e/journey-features.ts)
- [tests/runner-e2e/playwright-support.config.ts](tests/runner-e2e/playwright-support.config.ts)
- [tests/runner-e2e/product-journeys/agent-flows.ts](tests/runner-e2e/product-journeys/agent-flows.ts)
- [tests/runner-e2e/product-journeys/campaign.test.ts](tests/runner-e2e/product-journeys/campaign.test.ts)
- [tests/runner-e2e/product-journeys/catalog.ts](tests/runner-e2e/product-journeys/catalog.ts)
- [tests/runner-e2e/product-journeys/cloud-onboarding.test.ts](tests/runner-e2e/product-journeys/cloud-onboarding.test.ts)
- [tests/runner-e2e/product-journeys/cloud-onboarding.ts](tests/runner-e2e/product-journeys/cloud-onboarding.ts)
- [tests/runner-e2e/product-journeys/contracts.test.ts](tests/runner-e2e/product-journeys/contracts.test.ts)
- [tests/runner-e2e/product-journeys/launch.ts](tests/runner-e2e/product-journeys/launch.ts)
- [tests/runner-e2e/product-journeys/onboarding-connect.test.ts](tests/runner-e2e/product-journeys/onboarding-connect.test.ts)
- [tests/runner-e2e/product-journeys/onboarding-connect.ts](tests/runner-e2e/product-journeys/onboarding-connect.ts)
- [tests/runner-e2e/product-journeys/onboarding-first-task.test.ts](tests/runner-e2e/product-journeys/onboarding-first-task.test.ts)
- [tests/runner-e2e/product-journeys/onboarding-first-task.ts](tests/runner-e2e/product-journeys/onboarding-first-task.ts)
- [tests/runner-e2e/product-journeys/success-contract.ts](tests/runner-e2e/product-journeys/success-contract.ts)
- [tests/runner-e2e/product-journeys/types.ts](tests/runner-e2e/product-journeys/types.ts)
- [tests/runner-e2e/product-journeys/workspace-deferral.ts](tests/runner-e2e/product-journeys/workspace-deferral.ts)
- [tests/runner-e2e/result-validation.ts](tests/runner-e2e/result-validation.ts)
- [tests/runner-e2e/testops-chat-reporter.mjs](tests/runner-e2e/testops-chat-reporter.mjs)
- [tests/runner-e2e/testops-chat-reporter.test.mjs](tests/runner-e2e/testops-chat-reporter.test.mjs)
- [tests/runner-e2e/testops-chat-retained-verification.mjs](tests/runner-e2e/testops-chat-retained-verification.mjs)

</details>



The product-journey launcher and the chat feature catalog test harness (`tests/runner-e2e/`) provide end-to-end validation for Paperclip. They execute scripted browser journeys and structured chat scenarios against a live running stack, verifying that agent executions, UI controls, API endpoints, and persisted records work correctly under realistic conditions.

---

## 1. The Product-Journey Launcher Architecture

The product-journey launcher orchestrates high-level user workflows (such as creating tasks, running agent loops, handling reviews, and maintaining session continuity) by combining a Playwright browser context with API-driven setup and assertions.

The launcher entry point is `launchProductJourneys` defined in `tests/runner-e2e/product-journeys/launch.ts` [tests/runner-e2e/product-journeys/launch.ts:82-120](). It parses target configurations (`TargetConfig`), establishes an isolated campaign directory, manages lifecycle deadlines, and executes targeted journeys through the `TargetSession` interface [tests/runner-e2e/product-journeys/types.ts:86-150]().

```mermaid
graph TD
    title "Product Journey Launch Flow to Code Entity Mapping"
    NL_Request[""User Journey Command Line Input"" --> Code_Launch["""launchProductJourneys()"" in tests/runner-e2e/product-journeys/launch.ts"]]
    Code_Launch --> Code_Config["""parseTargetConfig()"" in tests/runner-e2e/product-journeys/catalog.ts"]
    Code_Config --> Code_Session["""TargetSession.acquire()"" in tests/runner-e2e/product-journeys/types.ts"]
    Code_Session --> Code_Agent["""runAgentJourney()"" in tests/runner-e2e/product-journeys/agent-flows.ts"]
```

### Key Components and Data Flow
- **Target Configuration (`TargetConfig`)**: Specifies the test mode (`managed-self-hosted`, `existing-cloud`, `new-cloud`), execution environment (`local` or `daytona`), limits, feature baselines, and selected journeys [tests/runner-e2e/product-journeys/types.ts:86-98]().
- **Session Provisioning (`TargetSession`)**: Manages authentication, setup recipes, resource ownership (`own`), evidence collection, and safe teardown [tests/runner-e2e/product-journeys/types.ts:125-143]().
- **Journey Execution**: Dispatches specialized flows such as `runAgentJourney` [tests/runner-e2e/product-journeys/agent-flows.ts:94-95]() or `onboardingFirstTask` [tests/runner-e2e/product-journeys/onboarding-first-task.ts:65](), ensuring assertions run against isolated company and task scopes.

Sources: [tests/runner-e2e/product-journeys/launch.ts:82-120](), [tests/runner-e2e/product-journeys/types.ts:86-150](), [tests/runner-e2e/product-journeys/agent-flows.ts:94-95]()

---

## 2. Chat Feature Catalog and TestOps Manifests

The chat feature catalog scales evaluation coverage across hundreds of scenarios defined in human-readable YAML files [tests/runner-e2e/CHAT-FEATURES.md:3-9](). These scenarios verify how agent chat interactions, routing, permissions, and tool calls behave under test.

Scenarios are organized into domain files under `tests/runner-e2e/chat-scenarios/` [tests/runner-e2e/chat-full-catalog-testops-manifest.test.mjs:13-19](). Their metadata, provenance, and execution expectations are compiled into descriptors (`tests/runner-e2e/chat-catalog-descriptors.json`) and aggregated into the TestOps manifest (`tests/runner-e2e/chat-full-catalog-testops-manifest.json`) [tests/runner-e2e/chat-full-catalog-testops-manifest.test.mjs:9-10]().

```mermaid
graph TD
    title "Chat Scenario YAML to TestOps Manifest Validation"
    NL_Yaml[""Author YAML Scenario Definition"" --> Code_Yaml["""chat-scenarios/*.yaml"" in tests/runner-e2e/chat-scenarios/"]]
    Code_Yaml --> Code_Desc["""chat-catalog-descriptors.json"" in tests/runner-e2e/chat-catalog-descriptors.json"]
    Code_Desc --> Code_Manifest["""chat-full-catalog-testops-manifest.json"" in tests/runner-e2e/chat-full-catalog-testops-manifest.json"]
    Code_Manifest --> Code_Test["""validateFullCatalogManifest()"" in tests/runner-e2e/chat-full-catalog-testops-manifest.test.mjs"]
```

### Scenario Declaration and Validation
- **Source YAML Scenarios**: Each scenario defines an `id`, `query`, `context`, and `expected_outcome` [tests/runner-e2e/chat-full-catalog-testops-manifest.test.mjs:23-33]().
- **Descriptor Provenance**: `chat-catalog-descriptors.json` maps scenario IDs to specific domain modules, expected run counts, timeouts, and required credentials [tests/runner-e2e/chat-catalog-descriptors.json:1-23]().
- **Manifest Integrity**: `chat-full-catalog-testops-manifest.test.mjs` runs structural assertions over the full catalog, verifying that scenario counts match, source hashes are valid, and malformed identities or duplicate keys are strictly rejected [tests/runner-e2e/chat-full-catalog-testops-manifest.test.mjs:13-100]().

Sources: [tests/runner-e2e/CHAT-FEATURES.md:3-9](), [tests/runner-e2e/chat-full-catalog-testops-manifest.test.mjs:13-100](), [tests/runner-e2e/chat-catalog-descriptors.json:1-23]()

---

## 3. Execution against a Live Stack and Validation

When executed, the chat catalog and product journey harnesses interact with a fully running Paperclip server, real database instances, and provider mock adapters or live LLM runtimes.

1. **Stack Bootstrap**: The harness spins up or connects to an isolated instance with ephemeral database state.
2. **Fixture Seeding**: Required companies, users, projects, and initial tasks are created via public or internal API helpers [tests/runner-e2e/CHAT-FEATURES.md:66-67]().
3. **Driver Interaction**: The Playwright browser driver or API client inputs the catalog query into Agent Chat or the target UI surface [tests/runner-e2e/CHAT-FEATURES.md:68-69]().
4. **Observation & Grading**: The test runner collects run events, inspects task transition states (e.g., `agentTaskSettled` [tests/runner-e2e/product-journeys/agent-flows.ts:63-66]()), verifies document persistence, and rechecks results after browser reloads [tests/runner-e2e/CHAT-FEATURES.md:11-14]().

Sources: [tests/runner-e2e/CHAT-FEATURES.

---

# Page: Board, Inbox, and Task Authoring UI

# Board, Inbox, and Task Authoring UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [maps/feature-map/agent-chat.md](maps/feature-map/agent-chat.md)
- [packages/shared/src/project-mentions.test.ts](packages/shared/src/project-mentions.test.ts)
- [packages/shared/src/project-mentions.ts](packages/shared/src/project-mentions.ts)
- [tests/perf/collections/README.md](tests/perf/collections/README.md)
- [tests/perf/collections/mine-returning-visit.spec.ts](tests/perf/collections/mine-returning-visit.spec.ts)
- [ui/src/components/ActivityRow.tsx](ui/src/components/ActivityRow.tsx)
- [ui/src/components/BreadcrumbBar.test.tsx](ui/src/components/BreadcrumbBar.test.tsx)
- [ui/src/components/BreadcrumbBar.tsx](ui/src/components/BreadcrumbBar.tsx)
- [ui/src/components/CommandPalette.test.tsx](ui/src/components/CommandPalette.test.tsx)
- [ui/src/components/CommandPalette.tsx](ui/src/components/CommandPalette.tsx)
- [ui/src/components/CommentThread.test.tsx](ui/src/components/CommentThread.test.tsx)
- [ui/src/components/CommentThread.tsx](ui/src/components/CommentThread.tsx)
- [ui/src/components/Identity.tsx](ui/src/components/Identity.tsx)
- [ui/src/components/InlineEditor.test.tsx](ui/src/components/InlineEditor.test.tsx)
- [ui/src/components/InlineEditor.tsx](ui/src/components/InlineEditor.tsx)
- [ui/src/components/IssueProperties.test.tsx](ui/src/components/IssueProperties.test.tsx)
- [ui/src/components/IssueProperties.tsx](ui/src/components/IssueProperties.tsx)
- [ui/src/components/IssueRow.test.tsx](ui/src/components/IssueRow.test.tsx)
- [ui/src/components/IssueRow.tsx](ui/src/components/IssueRow.tsx)
- [ui/src/components/IssuesList.test.tsx](ui/src/components/IssuesList.test.tsx)
- [ui/src/components/IssuesList.tsx](ui/src/components/IssuesList.tsx)
- [ui/src/components/MarkdownBody.test.tsx](ui/src/components/MarkdownBody.test.tsx)
- [ui/src/components/MarkdownBody.tsx](ui/src/components/MarkdownBody.tsx)
- [ui/src/components/MarkdownEditor.test.tsx](ui/src/components/MarkdownEditor.test.tsx)
- [ui/src/components/MarkdownEditor.tsx](ui/src/components/MarkdownEditor.tsx)
- [ui/src/components/MarkdownExternalLink.test.tsx](ui/src/components/MarkdownExternalLink.test.tsx)
- [ui/src/components/NewIssueDialog.test.tsx](ui/src/components/NewIssueDialog.test.tsx)
- [ui/src/components/NewIssueDialog.tsx](ui/src/components/NewIssueDialog.tsx)
- [ui/src/components/PageTabBar.tsx](ui/src/components/PageTabBar.tsx)
- [ui/src/components/RoutineResponsibleUser.test.tsx](ui/src/components/RoutineResponsibleUser.test.tsx)
- [ui/src/components/Sidebar.production.tsx](ui/src/components/Sidebar.production.tsx)
- [ui/src/components/SwipeToArchive.test.tsx](ui/src/components/SwipeToArchive.test.tsx)
- [ui/src/components/SwipeToArchive.tsx](ui/src/components/SwipeToArchive.tsx)
- [ui/src/components/environment-variables-editor/SecretPicker.tsx](ui/src/components/environment-variables-editor/SecretPicker.tsx)
- [ui/src/components/issue-properties/IssueProperties.tsx](ui/src/components/issue-properties/IssueProperties.tsx)
- [ui/src/components/issue-properties/relation-controls.tsx](ui/src/components/issue-properties/relation-controls.tsx)
- [ui/src/components/task-chat/QuestionForm.tsx](ui/src/components/task-chat/QuestionForm.tsx)
- [ui/src/components/task-chat/RichWorkProductCard.tsx](ui/src/components/task-chat/RichWorkProductCard.tsx)
- [ui/src/components/task-chat/TaskChatBubble.test.tsx](ui/src/components/task-chat/TaskChatBubble.test.tsx)
- [ui/src/components/task-chat/TaskChatBubble.tsx](ui/src/components/task-chat/TaskChatBubble.tsx)
- [ui/src/components/task-chat/TaskChatDescriptionBubble.test.tsx](ui/src/components/task-chat/TaskChatDescriptionBubble.test.tsx)
- [ui/src/components/task-chat/TaskChatDescriptionBubble.tsx](ui/src/components/task-chat/TaskChatDescriptionBubble.tsx)
- [ui/src/components/task-chat/TaskChatProtocolCard.test.tsx](ui/src/components/task-chat/TaskChatProtocolCard.test.tsx)
- [ui/src/components/task-chat/TaskChatStatusPill.test.tsx](ui/src/components/task-chat/TaskChatStatusPill.test.tsx)
- [ui/src/components/task-chat/TaskChatStatusPill.tsx](ui/src/components/task-chat/TaskChatStatusPill.tsx)
- [ui/src/components/task-chat/TaskChatTurn.test.tsx](ui/src/components/task-chat/TaskChatTurn.test.tsx)
- [ui/src/components/task-chat/TaskChatTurn.tsx](ui/src/components/task-chat/TaskChatTurn.tsx)
- [ui/src/components/task-chat/motion-tokens.ts](ui/src/components/task-chat/motion-tokens.ts)
- [ui/src/components/task-chat/task-chat-adapter.test.ts](ui/src/components/task-chat/task-chat-adapter.test.ts)
- [ui/src/components/task-chat/task-chat-adapter.ts](ui/src/components/task-chat/task-chat-adapter.ts)
- [ui/src/context/BreadcrumbContext.test.tsx](ui/src/context/BreadcrumbContext.test.tsx)
- [ui/src/context/BreadcrumbContext.tsx](ui/src/context/BreadcrumbContext.tsx)
- [ui/src/hooks/useInboxBadge.ts](ui/src/hooks/useInboxBadge.ts)
- [ui/src/hooks/useInboxDismissals.test.tsx](ui/src/hooks/useInboxDismissals.test.tsx)
- [ui/src/index.css](ui/src/index.css)
- [ui/src/lib/equals-markdown.test.ts](ui/src/lib/equals-markdown.test.ts)
- [ui/src/lib/equals-markdown.ts](ui/src/lib/equals-markdown.ts)
- [ui/src/lib/inbox-mine-reveal-sources.test.ts](ui/src/lib/inbox-mine-reveal-sources.test.ts)
- [ui/src/lib/inbox-mine-reveal-sources.ts](ui/src/lib/inbox-mine-reveal-sources.ts)
- [ui/src/lib/inbox.test.ts](ui/src/lib/inbox.test.ts)
- [ui/src/lib/inbox.ts](ui/src/lib/inbox.ts)
- [ui/src/lib/issue-reference.test.ts](ui/src/lib/issue-reference.test.ts)
- [ui/src/lib/issue-reference.ts](ui/src/lib/issue-reference.ts)
- [ui/src/lib/issue-tree.test.ts](ui/src/lib/issue-tree.test.ts)
- [ui/src/lib/issue-tree.ts](ui/src/lib/issue-tree.ts)
- [ui/src/lib/mention-chips.ts](ui/src/lib/mention-chips.ts)
- [ui/src/lib/normalize-markdown.test.ts](ui/src/lib/normalize-markdown.test.ts)
- [ui/src/lib/normalize-markdown.ts](ui/src/lib/normalize-markdown.ts)
- [ui/src/lib/optimistic-issue-comments.test.ts](ui/src/lib/optimistic-issue-comments.test.ts)
- [ui/src/lib/optimistic-issue-comments.ts](ui/src/lib/optimistic-issue-comments.ts)
- [ui/src/lib/paste-normalization.ts](ui/src/lib/paste-normalization.ts)
- [ui/src/lib/persisted-query-cache.test.ts](ui/src/lib/persisted-query-cache.test.ts)
- [ui/src/lib/persisted-query-cache.ts](ui/src/lib/persisted-query-cache.ts)
- [ui/src/lib/query-cancellation.test.ts](ui/src/lib/query-cancellation.test.ts)
- [ui/src/lib/router.company-task-link.test.tsx](ui/src/lib/router.company-task-link.test.tsx)
- [ui/src/lib/underscore-markdown.test.ts](ui/src/lib/underscore-markdown.test.ts)
- [ui/src/lib/underscore-markdown.ts](ui/src/lib/underscore-markdown.ts)
- [ui/src/pages/AgentDetail.progress.test.ts](ui/src/pages/AgentDetail.progress.test.ts)
- [ui/src/pages/Dashboard.tsx](ui/src/pages/Dashboard.tsx)
- [ui/src/pages/Inbox.test.tsx](ui/src/pages/Inbox.test.tsx)
- [ui/src/pages/Inbox.tsx](ui/src/pages/Inbox.tsx)
- [ui/src/pages/Issues.tsx](ui/src/pages/Issues.tsx)
- [ui/src/plugins/launchers.tsx](ui/src/plugins/launchers.tsx)
- [ui/src/plugins/outlet-errors.test.tsx](ui/src/plugins/outlet-errors.test.tsx)
- [ui/storybook/stories/task-coordination/task-breadcrumbs.stories.tsx](ui/storybook/stories/task-coordination/task-breadcrumbs.stories.tsx)

</details>



This page traces the board surfaces outside the primary task thread: inbox aggregation and tabs, issue lists and kanban boards, task trees, the command palette, the persisted query cache, and the markdown editor, mention, and comment authoring stack (`ui/src/` modules).

---

## 1. Problem and Mental Model

Paperclip’s frontend UI acts as a rich control plane client for operators, developers, and autonomous agents. Outside the individual task detail thread, users navigate large graphs of issues, inspect aggregated alerts, execute swift searches, and author markdown content with cross-entity mentions.

The frontend solves several core distribution and state challenges:
1. **Inbox Aggregation**: Merging disparate entities (issues, pending approvals, failed heartbeat runs, and team join requests) into tabbed and filterable streams (`Inbox.tsx`, `inbox.ts`).
2. **Collection Flexibility**: Switching seamlessly between flat issue tables, grouping views, nested task trees, and Kanban columns (`IssuesList.tsx`, `KanbanBoard.tsx`).
3. **Rapid Global Navigation**: Instant access via keyboard shortcuts and command palette overlays (`CommandPalette.tsx`).
4. **Rich Text Authoring**: A robust markdown-to-rich-text editing stack leveraging `@mdxeditor/editor`, custom mention chip plugins, and slash-command completion (`MarkdownEditor.tsx`, `CommentThread.tsx`).

---

## 2. Inbox Aggregation, Tabs, and Caching

The inbox surfaces items needing attention through tabbed views (`mine`, `recent`, `unread`, `blocked`, `all`) and categorical filters (`everything`, `issues_i_touched`, `join_requests`, `approvals`, `failed_runs`, `alerts`) [ui/src/pages/Inbox.tsx:1-173, ui/src/lib/inbox.ts:28-37].

### Inbox Data Pipeline

```
+-----------------------------------------------------------------+
| Server API Endpoints (/api/issues, /api/approvals, /api/hearts) |
+-----------------------------------------------------------------+
                                 |
                                 v
+-----------------------------------------------------------------+
| Shared Polling & Query Hooks (useSharedPolling, TanStack Query) |
+-----------------------------------------------------------------+
                                 |
                                 v
+-----------------------------------------------------------------+
| Inbox Aggregation & Work Item Normalization (ui/src/lib/inbox.ts)|
+-----------------------------------------------------------------+
                                 |
        +------------------------+------------------------+
        |                                                 |
        v                                                 v
+-------------------------------+               +---------------------------------+
| Tab / Category Filtering      |               | Grouping / Collapsed State Sync |
| (mine, recent, unread, etc.)  |               | (localStorage cache & trees)    |
+-------------------------------+               +---------------------------------+
        |                                                 |
        +------------------------+------------------------+
                                 |
                                 v
+-----------------------------------------------------------------+
| Inbox.tsx / IssueRow.tsx Rendering Layer                        |
+-----------------------------------------------------------------+
```

Sources: [ui/src/pages/Inbox.tsx:1-173](), [ui/src/lib/inbox.ts:1-1256]()

---

## 3. Issue Lists, Kanban, and Task Trees

The collection layout supports three modes governed by user preferences and URL query parameters:
* **Table / List View**: Renders customizable column selections (`status`, `id`, `assignee`, `kickedOffBy`, `project`, `workspace`, `parent`, `labels`, `updated`) with virtualized batch rendering (`IssuesList.tsx`) [ui/src/components/IssuesList.tsx:1-146].
* **Kanban Board**: Groups issues by display status or custom criteria, featuring column pagination and high-volume threshold management (`KanbanBoard.tsx`) [ui/src/components/IssuesList.tsx:88-95].
* **Task Trees**: Builds hierarchical parent-child relationships using `buildIssueTree` and subtree live counters [ui/src/components/IssuesList.tsx:96-98].

### Collection Layout Data Flow

```mermaid
graph TD
    "QueryState" [("TanStack Query Cache")] -->|"Issues & Filters"| "ApplyFilters" ["applyIssueFilters()"]
    "ApplyFilters" --> "ModeSelector" {"View Mode?"}
    
    "ModeSelector" -->|"list"| "IssuesList" ["IssuesList.tsx Virtualized Table"]
    "ModeSelector" -->|"kanban"| "KanbanBoard" ["KanbanBoard.tsx Status Columns"]
    "ModeSelector" -->|"tree"| "IssueTree" ["buildIssueTree() Hierarchical View"]

    subgraph "Legend"
      P["Persistence / Data Store"]
      F["Functional Transform"]
      U["UI Surface"]
    end

    classDef store fill:#f9f9f9,stroke:#333,stroke-width:2px;
    classDef function fill:#fefefe,stroke:#666,stroke-width:1px;
    classDef ui fill:#f5f5f5,stroke:#000,stroke-width:1px;
    class QueryState store;
    class ApplyFilters,buildIssueTree function;
    class IssuesList,KanbanBoard ui;
```

Sources: [ui/src/components/IssuesList.tsx:1-146](), [ui/src/lib/issue-tree.ts](), [ui/src/lib/issue-filters.ts]()

---

## 4. Command Palette and Persisted Query Cache

### Command Palette (`CommandPalette.tsx`)
Provides modal search and navigation across tasks, projects, agents, and settings. It listens for global keydown events (e.g., `Cmd+K` or `Ctrl+K`), filters entries using fuzzy matching, and handles keyboard selection indices.

### Persisted Query Cache (`persisted-query-cache.ts`)
Caches collection queries, filter settings, and UI preferences to `localStorage` ensuring that navigating away and back preserves filter state, column visibility, and scroll positions without incurring full round-trip layout shift.

Sources: [ui/src/components/CommandPalette.tsx](), [ui/src/lib/persisted-query-cache.ts]()

---

## 5. Markdown Editor, Mentions, and Comment Authoring Stack

The markdown editing and comment authoring stack combines `@mdxeditor/editor`, custom remark plugins, and mention chips (`MarkdownEditor.tsx`, `CommentThread.tsx`) [ui/src/components/MarkdownEditor.tsx:1-118, ui/src/components/CommentThread.tsx:1-142].

### Mention & Authoring Architecture

```mermaid
graph TD
    "UserInput" ["User Input (@, /, markdown)"] --> "MarkdownEditor" ["MarkdownEditor.tsx (MDXEditor wrapper)"]
    
    "MarkdownEditor" --> "Plugins" ["remarkGfm, mentionPlugin, pasteNormalizationPlugin"]
    
    "Plugins" --> "Mentions" ["Parse @agent, @user, @project, @issue"]
    "Plugins" --> "SlashCommands" ["EditorAutocompleteContext / Action Commands"]
    
    "Mentions" --> "Renderer" ["MarkdownBody.tsx React-Markdown Pipeline"]
    "Renderer" --> "Sanitizer" ["Angle bracket escaper & workspace link resolver"]

    subgraph "Legend"
      P["Process Component"]
      U["UI Surface"]
    end

    classDef process fill:#fefefe,stroke:#333,stroke-width:1px;
    classDef ui fill:#f5f5f5,stroke:#000,stroke-width:1px;
    class MarkdownEditor,Plugins,Mentions,SlashCommands,Sanitizer process;
    class UserInput,Renderer ui;
```

Sources: [ui/src/components/MarkdownEditor.tsx:1-118](), [ui/src/components/CommentThread.tsx:1-142](), [ui/src/components/MarkdownBody.tsx:1-60]()

---

## 6. Where to Change It

| Responsibility | Owning Source File(s) | Key Functions / Classes | Regression Tests |
| :--- | :--- | :--- | :--- |
| **Inbox Aggregation & Filtering** | `ui/src/lib/inbox.ts`, `ui/src/pages/Inbox.tsx` | `getInboxWorkItems()`, `Inbox` | `ui/src/lib/inbox.test.ts`, `ui/src/pages/Inbox.test.tsx` |
| **Issue Lists & Virtualization** | `ui/src/components/IssuesList.tsx` | `IssuesList`, `findIssuesScrollContainer()` | `ui/src/components/IssuesList.test.tsx` |
| **Markdown Editing & Mentions** | `ui/src/components/MarkdownEditor.tsx`, `ui/src/lib/mention-chips.ts` | `MarkdownEditor`, `parseMentionChipHref()` | `ui/src/components/MarkdownEditor.test.tsx` |
| **Comment Thread & Reassignment** | `ui/src/components/CommentThread.tsx` | `CommentThread`, `parseReassignment()` | `ui/src/components/CommentThread.test.tsx` |

Sources: [ui/src/lib/inbox.ts:1-25](), [ui/src/components/IssuesList.tsx:1-100](), [ui/src/components/MarkdownEditor.tsx:1-85](), [ui/src/components/CommentThread.tsx:1-112]()

---

# Page: Task Detail and Transcript Rendering

# Task Detail and Transcript Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DESIGN.md](DESIGN.md)
- [packages/adapter-utils/src/log-redaction.ts](packages/adapter-utils/src/log-redaction.ts)
- [packages/adapters/codex-local/src/ui/parse-stdout.test.ts](packages/adapters/codex-local/src/ui/parse-stdout.test.ts)
- [packages/adapters/codex-local/src/ui/parse-stdout.ts](packages/adapters/codex-local/src/ui/parse-stdout.ts)
- [packages/adapters/cursor-local/src/cli/format-event.ts](packages/adapters/cursor-local/src/cli/format-event.ts)
- [packages/adapters/cursor-local/src/cli/index.ts](packages/adapters/cursor-local/src/cli/index.ts)
- [packages/adapters/cursor-local/src/server/parse.ts](packages/adapters/cursor-local/src/server/parse.ts)
- [packages/adapters/cursor-local/src/shared/stream.ts](packages/adapters/cursor-local/src/shared/stream.ts)
- [packages/adapters/cursor-local/src/ui/parse-stdout.ts](packages/adapters/cursor-local/src/ui/parse-stdout.ts)
- [packages/paperclip-runner/runner/crates/runner-core/src/provider_events.rs](packages/paperclip-runner/runner/crates/runner-core/src/provider_events.rs)
- [packages/paperclip-runner/src/provider-events.test.ts](packages/paperclip-runner/src/provider-events.test.ts)
- [packages/paperclip-runner/src/provider-events.ts](packages/paperclip-runner/src/provider-events.ts)
- [server/src/__tests__/codex-local-adapter.test.ts](server/src/__tests__/codex-local-adapter.test.ts)
- [server/src/__tests__/cursor-local-adapter.test.ts](server/src/__tests__/cursor-local-adapter.test.ts)
- [server/src/adapters/plugin-loader.ts](server/src/adapters/plugin-loader.ts)
- [server/src/services/chat-channels/task-retry-input.ts](server/src/services/chat-channels/task-retry-input.ts)
- [server/src/services/execution-projection-agent-queue.test.ts](server/src/services/execution-projection-agent-queue.test.ts)
- [server/src/services/execution-projection.test.ts](server/src/services/execution-projection.test.ts)
- [server/src/services/execution-projection.ts](server/src/services/execution-projection.ts)
- [ui/src/adapters/cursor-coalescing.test.ts](ui/src/adapters/cursor-coalescing.test.ts)
- [ui/src/adapters/index.ts](ui/src/adapters/index.ts)
- [ui/src/adapters/metadata.ts](ui/src/adapters/metadata.ts)
- [ui/src/adapters/registry.test.ts](ui/src/adapters/registry.test.ts)
- [ui/src/adapters/transcript.test.ts](ui/src/adapters/transcript.test.ts)
- [ui/src/adapters/transcript.ts](ui/src/adapters/transcript.ts)
- [ui/src/components/ActiveAgentsPanel.tsx](ui/src/components/ActiveAgentsPanel.tsx)
- [ui/src/components/IssueChatThread.test.tsx](ui/src/components/IssueChatThread.test.tsx)
- [ui/src/components/IssueChatThread.tsx](ui/src/components/IssueChatThread.tsx)
- [ui/src/components/LiveRunWidget.tsx](ui/src/components/LiveRunWidget.tsx)
- [ui/src/components/TaskChatThread.test.tsx](ui/src/components/TaskChatThread.test.tsx)
- [ui/src/components/TaskChatThread.tsx](ui/src/components/TaskChatThread.tsx)
- [ui/src/components/task-chat/TaskChatComposer.test.tsx](ui/src/components/task-chat/TaskChatComposer.test.tsx)
- [ui/src/components/task-chat/TaskChatComposer.tsx](ui/src/components/task-chat/TaskChatComposer.tsx)
- [ui/src/components/task-chat/TaskChatLiveRunPill.test.tsx](ui/src/components/task-chat/TaskChatLiveRunPill.test.tsx)
- [ui/src/components/task-chat/TaskChatLiveRunPill.tsx](ui/src/components/task-chat/TaskChatLiveRunPill.tsx)
- [ui/src/components/task-chat/TaskChatRunnerTurn.test.tsx](ui/src/components/task-chat/TaskChatRunnerTurn.test.tsx)
- [ui/src/components/task-chat/TaskChatRunnerTurn.tsx](ui/src/components/task-chat/TaskChatRunnerTurn.tsx)
- [ui/src/components/task-chat/TaskChatThreadView.tsx](ui/src/components/task-chat/TaskChatThreadView.tsx)
- [ui/src/components/task-chat/adjacent-errors.ts](ui/src/components/task-chat/adjacent-errors.ts)
- [ui/src/components/task-chat/task-chat-model.ts](ui/src/components/task-chat/task-chat-model.ts)
- [ui/src/components/task-chat/transcript-adapter.test.ts](ui/src/components/task-chat/transcript-adapter.test.ts)
- [ui/src/components/task-chat/transcript-adapter.ts](ui/src/components/task-chat/transcript-adapter.ts)
- [ui/src/components/task-chat/useWaitingToStart.ts](ui/src/components/task-chat/useWaitingToStart.ts)
- [ui/src/components/transcript/RunTranscriptView.test.tsx](ui/src/components/transcript/RunTranscriptView.test.tsx)
- [ui/src/components/transcript/RunTranscriptView.tsx](ui/src/components/transcript/RunTranscriptView.tsx)
- [ui/src/components/transcript/native-run-events.test.ts](ui/src/components/transcript/native-run-events.test.ts)
- [ui/src/components/transcript/native-run-events.ts](ui/src/components/transcript/native-run-events.ts)
- [ui/src/components/transcript/useLiveRunTranscripts.test.tsx](ui/src/components/transcript/useLiveRunTranscripts.test.tsx)
- [ui/src/components/transcript/useLiveRunTranscripts.ts](ui/src/components/transcript/useLiveRunTranscripts.ts)
- [ui/src/fixtures/runTranscriptFixtures.ts](ui/src/fixtures/runTranscriptFixtures.ts)
- [ui/src/lib/issue-chat-messages.test.ts](ui/src/lib/issue-chat-messages.test.ts)
- [ui/src/lib/issue-chat-messages.ts](ui/src/lib/issue-chat-messages.ts)
- [ui/src/pages/IssueDetail.test.tsx](ui/src/pages/IssueDetail.test.tsx)
- [ui/src/pages/IssueDetail.tsx](ui/src/pages/IssueDetail.tsx)
- [ui/src/pages/RunTranscriptUxLab.tsx](ui/src/pages/RunTranscriptUxLab.tsx)
- [ui/storybook/stories/runs-adapters/agent-queue-wait.stories.tsx](ui/storybook/stories/runs-adapters/agent-queue-wait.stories.tsx)

</details>



This page details the frontend architecture and data pipelines that transform low-level runtime execution logs, heartbeat events, and server projections into the unified, interactive task timeline (`IssueDetail` and `TaskChatThread`) inside Paperclip's control plane.

---

## Purpose and Scope

The task timeline is the primary operator surface for inspecting what an agent is doing, reviewing its artifacts, and providing human steering or approval. The rendering pipeline must handle multiple concurrent states:
1. **Durable historical records** (comments, past run outcomes, workspace checkpoints).
2. **Real-time streaming transcripts** (live runner turns, tool calls, stdout/stderr streams).
3. **Execution projections** (interrupted states, handoff previews, blockages).

This page explains how `IssueDetail`, chat components, transcript adapters, and live widgets collaborate to construct this view.

Sources: [ui/src/pages/IssueDetail.tsx:1-160](), [ui/src/components/TaskChatThread.tsx:1-100]()

---

## Data Flow: From Run Events to Timeline Items

The frontend consumes normalized stream chunks from the database (`heartbeat_run_events`) and API endpoints (`/api/heartbeats/...`) and translates them into high-level React UI items via dedicated parsing adapters.

```mermaid
graph TD
    DB["heartbeat_run_events"] -->|"poll/stream"| LiveHook["useLiveRunTranscripts.ts"]
    LiveHook -->|"TranscriptEntry[]"| Adapter["transcript-adapter.ts"]
    Adapter -->|"assembleThreadItems()"| Thread["TaskChatThread.tsx"]
    Thread -->|"render turns"| RunnerTurn["TaskChatRunnerTurn.tsx"]
    Thread -->|"render pills"| LivePill["TaskChatLiveRunPill.tsx"]
```
*Sources: [ui/src/components/TaskChatThread.tsx:40-88](), [ui/src/components/transcript/useLiveRunTranscripts.ts:1-130]()*

1. **Event Ingestion**: The backend writes run progress events to `heartbeat_run_events`.
2. **Hook Polling & Streaming**: `useLiveRunTranscripts` polls or streams chunks associated with active or recent runs [ui/src/components/transcript/useLiveRunTranscripts.ts:1-60]().
3. **Transcript Adaptation**: Raw logs pass through `transcript-adapter.ts` to convert adapter-specific stdout or structured provider events into universal `TaskChatItem` models (`TaskChatTurnItem`, `TaskChatRuntimeRequestItem`, etc.) [ui/src/components/task-chat/transcript-adapter.ts:1-90]().
4. **Assembly**: `TaskChatThread` gathers comments, system notifications, and adapted transcript items into a single interleaved timeline order [ui/src/components/TaskChatThread.tsx:60-80]().

---

## Core UI Components

### `IssueDetail` (`ui/src/pages/IssueDetail.tsx`)
`IssueDetail` acts as the root orchestrator view for an individual task. It manages:
- Layout containment, breadcrumbs, and panel states (side panels, task plug-ins).
- Polling initialization for issue data, comments, attachments, and work products.
- Active run tracking via `resolveIssueActiveRun` [ui/pages/IssueDetail.tsx:150-160]().

### `TaskChatThread` and `IssueChatThread`
These components handle the rendering of the chronological message list, comment composition, and active interaction cards.
- **`TaskChatThread.tsx`**: High-level wrapper that incorporates live runs, plan document pinning, blockers, and coordinator UI integrations [ui/src/components/TaskChatThread.tsx:1-125]().
- **`IssueChatThread.tsx`**: Renders individual chat items, handles markdown parsing, draft storage, and inline action dialogs [ui/src/components/IssueChatThread.tsx:1-100]().

```mermaid
graph TD
    IssueDetail["IssueDetail.tsx"] --> TaskChatThread["TaskChatThread.tsx"]
    TaskChatThread --> IssueChatThread["IssueChatThread.tsx"]
    IssueChatThread --> MarkdownBody["MarkdownBody.tsx"]
    IssueChatThread --> RunnerTurn["TaskChatRunnerTurn.tsx"]
    IssueChatThread --> InteractionCard["TaskChatInteractionCard.tsx"]
```
*Sources: [ui/src/pages/IssueDetail.tsx:30-40](), [ui/src/components/TaskChatThread.tsx:120-130](), [ui/src/components/IssueChatThread.tsx:160-180]()*

---

## Transcript Parsing and Adapters

Adapters isolate core UI logic from provider-specific log formats (e.g., Claude local, Codex local, custom process runners). 

- **`transcript-adapter.ts`**: Contains functions like `transcriptToTaskChatItems`, `assembleThreadItems`, and `attachSettledTurns` to turn flat lists of log entries into structured assistant turns with collapsible reasoning and tool use blocks [ui/src/components/task-chat/transcript-adapter.ts:50-85]().
- **`useLiveRunTranscripts.ts`**: Manages windowed log fetching, buffer parsing limits, and debounced polling intervals for active execution loops [ui/src/components/transcript/useLiveRunTranscripts.ts:20-80]().

---

## Live Run Pills and Runner Turns

When a run is actively executing, the UI surfaces live state indicators:
- **`TaskChatLiveRunPill.tsx`**: Renders concise pill components displaying run duration, active tool counts, and current status badges inside the thread or header [ui/src/components/task-chat/TaskChatLiveRunPill.tsx:1-90]().
- **`TaskChatRunnerTurn.tsx`**: Renders an agent's active execution block, grouping tool calls, thinking outputs, and terminal response states into an expandable container [ui/src/components/task-chat/TaskChatRunnerTurn.tsx:1-60]().

---

## Where to Change It & Investigation Map

| Responsibility | Owning Source File | Key Functions / Classes |
| :--- | :--- | :--- |
| **Page Orchestration & Data Loading** | `ui/src/pages/IssueDetail.tsx` | `IssueDetail`, `getIssueDetailQueryOptions` [ui/src/pages/IssueDetail.tsx:150-160]() |
| **Timeline Assembly & Thread logic** | `ui/src/components/TaskChatThread.tsx` | `TaskChatThread`, `assembleThreadItems` [ui/src/components/TaskChatThread.tsx:60-80]() |
| **Transcript Parsing & Structuring** | `ui/src/components/task-chat/transcript-adapter.ts` | `transcriptToTaskChatItems`, `attachSettledTurns` [ui/src/components/task-chat/transcript-adapter.ts:50-85]() |
| **Live Run Polling** | `ui/src/components/transcript/useLiveRunTranscripts.ts` | `useLiveRunTranscripts` [ui/src/components/transcript/useLiveRunTranscripts.ts:20-60]() |
| **Runner Turn UI** | `ui/src/components/task-chat/TaskChatRunnerTurn.tsx` | `TaskChatRunnerTurn`, `TaskChatRunnerHeader` [ui/src/components/task-chat/TaskChatRunnerTurn.tsx:1-55]() |

### Investigation Steps for Characteristic Failures
1. **Missing Live Log Updates**: Check `useLiveRunTranscripts` polling interval and verify that the run record status is still marked as `running` in the backend API response [ui/src/components/transcript/useLiveRunTranscripts.ts:40-70]().
2. **Malformed Transcript Blocks**: Inspect `transcript-adapter.ts` to ensure raw event kinds (`assistant`, `tool_call`, `stderr`) map correctly to expected `TaskChatItem` discriminators [ui/src/components/task-chat/transcript-adapter.ts:60-80]().
3. **Scroll Jumps During Streaming**: Verify that `captureComposerViewportSnapshot` and `shouldPreserveComposerViewport` correctly lock the view position when new deltas stream in [ui/src/components/IssueChatThread.tsx:190-200]().

---

# Page: Public Access and the Tailscale HTTPS Broker

# Public Access and the Tailscale HTTPS Broker

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/tests/lockfile-refresh-workflows.test.mjs](.github/scripts/tests/lockfile-refresh-workflows.test.mjs)
- [.github/workflows/docker-app-check.yml](.github/workflows/docker-app-check.yml)
- [.github/workflows/docker-merge-group.yml](.github/workflows/docker-merge-group.yml)
- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [.github/workflows/merge-queue-checks.yml](.github/workflows/merge-queue-checks.yml)
- [.github/workflows/runner-image.yml](.github/workflows/runner-image.yml)
- [Dockerfile](Dockerfile)
- [cli/src/__tests__/agent-jwt-env.test.ts](cli/src/__tests__/agent-jwt-env.test.ts)
- [cli/src/__tests__/allowed-hostname.test.ts](cli/src/__tests__/allowed-hostname.test.ts)
- [cli/src/__tests__/database-check.test.ts](cli/src/__tests__/database-check.test.ts)
- [cli/src/__tests__/doctor.test.ts](cli/src/__tests__/doctor.test.ts)
- [cli/src/__tests__/prompt-default-accept.test.ts](cli/src/__tests__/prompt-default-accept.test.ts)
- [cli/src/checks/agent-jwt-secret-check.ts](cli/src/checks/agent-jwt-secret-check.ts)
- [cli/src/checks/database-check.ts](cli/src/checks/database-check.ts)
- [cli/src/checks/deployment-auth-check.ts](cli/src/checks/deployment-auth-check.ts)
- [cli/src/checks/index.ts](cli/src/checks/index.ts)
- [cli/src/checks/llm-check.ts](cli/src/checks/llm-check.ts)
- [cli/src/checks/log-check.ts](cli/src/checks/log-check.ts)
- [cli/src/checks/port-check.ts](cli/src/checks/port-check.ts)
- [cli/src/checks/storage-check.ts](cli/src/checks/storage-check.ts)
- [cli/src/commands/auth-bootstrap-ceo.ts](cli/src/commands/auth-bootstrap-ceo.ts)
- [cli/src/commands/configure.ts](cli/src/commands/configure.ts)
- [cli/src/commands/doctor.ts](cli/src/commands/doctor.ts)
- [cli/src/commands/env.ts](cli/src/commands/env.ts)
- [cli/src/commands/onboard.ts](cli/src/commands/onboard.ts)
- [cli/src/commands/run.ts](cli/src/commands/run.ts)
- [cli/src/config/env.ts](cli/src/config/env.ts)
- [cli/src/config/schema.ts](cli/src/config/schema.ts)
- [cli/src/index.ts](cli/src/index.ts)
- [cli/src/prompts/database.ts](cli/src/prompts/database.ts)
- [cli/src/prompts/secrets.ts](cli/src/prompts/secrets.ts)
- [cli/src/prompts/server.ts](cli/src/prompts/server.ts)
- [cli/src/prompts/storage.ts](cli/src/prompts/storage.ts)
- [cli/src/telemetry.ts](cli/src/telemetry.ts)
- [doc/DOCKER.md](doc/DOCKER.md)
- [doc/plans/2026-09-12-fresh-runner-user-journeys.md](doc/plans/2026-09-12-fresh-runner-user-journeys.md)
- [doc/runner-image-contract.md](doc/runner-image-contract.md)
- [packages/paperclip-runner/scripts/build-inputs.mjs](packages/paperclip-runner/scripts/build-inputs.mjs)
- [packages/paperclip-runner/scripts/build-provider-pack.mjs](packages/paperclip-runner/scripts/build-provider-pack.mjs)
- [packages/shared/src/config-schema.ts](packages/shared/src/config-schema.ts)
- [packages/shared/src/env-file.test.ts](packages/shared/src/env-file.test.ts)
- [packages/shared/src/env-file.ts](packages/shared/src/env-file.ts)
- [scripts/__tests__/merge-queue-checks-workflow.test.mjs](scripts/__tests__/merge-queue-checks-workflow.test.mjs)
- [scripts/check-runner-image-expectation.mjs](scripts/check-runner-image-expectation.mjs)
- [scripts/create-provider-pack-archive.mjs](scripts/create-provider-pack-archive.mjs)
- [scripts/docker-onboard-smoke.sh](scripts/docker-onboard-smoke.sh)
- [scripts/merge-group-image.mjs](scripts/merge-group-image.mjs)
- [scripts/merge-group-image.test.mjs](scripts/merge-group-image.test.mjs)
- [scripts/reuse-canary-image.test.mjs](scripts/reuse-canary-image.test.mjs)
- [scripts/runner-image-layout.mjs](scripts/runner-image-layout.mjs)
- [scripts/runner-image-oci.mjs](scripts/runner-image-oci.mjs)
- [scripts/runner-image-publish.mjs](scripts/runner-image-publish.mjs)
- [scripts/runner-image-resolve.mjs](scripts/runner-image-resolve.mjs)
- [server/scripts/prepare-runner-vendor.mjs](server/scripts/prepare-runner-vendor.mjs)
- [server/scripts/prepare-runner-vendor.test.mjs](server/scripts/prepare-runner-vendor.test.mjs)
- [server/src/__tests__/cloud-image-bundled-plugins.test.ts](server/src/__tests__/cloud-image-bundled-plugins.test.ts)
- [server/src/__tests__/cloud-image-sentry.test.ts](server/src/__tests__/cloud-image-sentry.test.ts)
- [server/src/__tests__/docker-build-stamp.test.ts](server/src/__tests__/docker-build-stamp.test.ts)
- [server/src/__tests__/docker-image-layer-reuse.test.ts](server/src/__tests__/docker-image-layer-reuse.test.ts)
- [server/src/__tests__/docker-runner-workflows.test.ts](server/src/__tests__/docker-runner-workflows.test.ts)
- [server/src/__tests__/rerun-survival.integration.test.ts](server/src/__tests__/rerun-survival.integration.test.ts)
- [server/src/__tests__/runner-image-identity.test.ts](server/src/__tests__/runner-image-identity.test.ts)
- [server/src/__tests__/runner-image-layout.test.ts](server/src/__tests__/runner-image-layout.test.ts)
- [server/src/__tests__/runner-image-publish.test.ts](server/src/__tests__/runner-image-publish.test.ts)
- [server/src/__tests__/runner-image-resolve.test.ts](server/src/__tests__/runner-image-resolve.test.ts)
- [server/src/__tests__/runner-image-workflow.test.ts](server/src/__tests__/runner-image-workflow.test.ts)
- [server/src/services/native-runtime/remote-provider-pack-authority.test.ts](server/src/services/native-runtime/remote-provider-pack-authority.test.ts)
- [server/src/services/native-runtime/remote-provider-pack-authority.ts](server/src/services/native-runtime/remote-provider-pack-authority.ts)
- [server/src/services/native-runtime/remote-provider-pack-verification.test.ts](server/src/services/native-runtime/remote-provider-pack-verification.test.ts)
- [server/src/services/native-runtime/remote-provider-pack-verification.ts](server/src/services/native-runtime/remote-provider-pack-verification.ts)
- [server/src/services/native-runtime/remote-provider-pack.test.ts](server/src/services/native-runtime/remote-provider-pack.test.ts)
- [server/src/services/native-runtime/remote-provider-pack.ts](server/src/services/native-runtime/remote-provider-pack.ts)
- [server/src/startup-banner.ts](server/src/startup-banner.ts)
- [tests/canary-onboarding/canary-onboarding.spec.ts](tests/canary-onboarding/canary-onboarding.spec.ts)
- [tests/release-smoke/docker-auth-onboarding.spec.ts](tests/release-smoke/docker-auth-onboarding.spec.ts)

</details>



## Purpose and Scope

This page documents the `tailscale-https-broker` package (`packages/tailscale-https-broker/`) and its integration with Paperclip's networking model, deployment topologies, and server hostname gating checks. It covers how secure public access is provisioned via Tailscale, the deployment assumptions required for tailnet-bound instances, and how the core server enforces allowed-hostname security policies to prevent unauthorized host header injections or split-horizon DNS exploits.

---

## The Tailscale HTTPS Broker Architecture

The `tailscale-https-broker` package provides automated HTTPS termination and local port proxying by interacting with an active Tailscale node daemon (`tailscaled`). Rather than requiring manual certificate generation or external reverse proxies like Nginx or Caddy for basic deployments, Paperclip can bind directly to a Tailnet interface and provision ephemeral or persistent TLS certificates via Tailscale's built-in HTTPS certificate management (`tailscale cert`).

```mermaid
graph TD
    Client["User / Agent Client"] -->|HTTPS / TLS| TailscaleProxy["Tailscale Local Daemon (tailscaled)"]
    TailscaleProxy -->|Plain TCP / Local Loopback| Broker["Tailscale HTTPS Broker (packages/tailscale-https-broker)"]
    Broker -->|HTTP / Internal Proxy| Server["Paperclip Core Server (server/src/index.ts)"]

    subgraph "Control & Code Entity Space"
        TailscaleProxy --- TSClient["tailscale-client (Dockerfile:15-32)"]
        Broker --- BrokerPkg["packages/tailscale-https-broker"]
        Server --- ConfigSchema["cli/src/config/schema.ts"]
    end
```

**Sources:** `Dockerfile:15-32` [Dockerfile:15-32](), `cli/src/commands/onboard.ts:75-77` [cli/src/commands/onboard.ts:75-77]()

---

## Deployment Assumptions and Network Topology

When deploying Paperclip with Tailscale HTTPS brokering, several network and runtime invariants must be satisfied:

1. **Daemon Availability**: The host or container environment must run an accessible `tailscaled` socket or control binary, typically initialized via sidecar containers or embedded client installations (as seen in `Dockerfile:15-32`) [Dockerfile:15-32]().
2. **Tailnet Bind Mode**: Instances configured for tailnet exposure use the `tailnet` bind mode. During setup (`cli/src/commands/onboard.ts`), the CLI checks for an active Tailscale IP address [cli/src/commands/onboard.ts:75-77](). If absent, it falls back to loopback and logs `TAILNET_BIND_WARNING`:
   ```ts
   const TAILNET_BIND_WARNING =
     "No Tailscale address was detected during setup. The saved config will stay on loopback until Tailscale is available or PAPERCLIP_TAILNET_BIND_HOST is set.";
   ```
   *Source: [cli/src/commands/onboard.ts:75-77]*
3. **Environment Resolution**: The runtime resolves binding parameters through environment variables such as `PAPERCLIP_TAILNET_BIND_HOST`, `PAPERCLIP_BIND`, and `PAPERCLIP_ALLOWED_HOSTNAMES` [cli/src/commands/onboard.ts:78-108] [cli/src/commands/onboard.ts:78-108]().

**Sources:** `Dockerfile:15-32` [Dockerfile:15-32](), `cli/src/commands/onboard.ts:75-108` [cli/src/commands/onboard.ts:78-108]()

---

## Hostname Gating and Server Security Validation

To protect against DNS rebinding and Host-header spoofing attacks, Paperclip enforces strict hostname validation on incoming HTTP requests. When an instance is exposed via a public broker or Tailscale HTTPS URL, the configured hostnames must match the allowlist stored in server configuration (`allowedHostnames`).

```mermaid
graph TD
    IncomingReq["Incoming HTTP Request"] --> CheckHeader["Extract 'Host' Header"]
    CheckHeader --> MatchList{"Matches PAPERCLIP_ALLOWED_HOSTNAMES?"}
    MatchList -->|Yes| RouteRequest["Dispatch to Express Router (server/src/index.ts)"]
    MatchList -->|No| RejectReq["Reject with 403 Forbidden / Invalid Hostname"]

    subgraph "Code Entity Space"
        MatchList --- HostCheck["allowed-hostname.ts (cli/src/commands/allowed-hostname.ts)"]
        RouteRequest --- ServerEntry["server/src/index.ts"]
        CheckList --- ConfigSchema["packages/shared/src/config-schema.ts"]
    end
```

**Sources:** `cli/src/commands/allowed-hostname.ts` [cli/src/commands/allowed-hostname.ts](), `cli/src/__tests__/allowed-hostname.test.ts` [cli/src/__tests__/allowed-hostname.test.ts]()

---

## CLI Integration and Configuration Management

Administrators manage allowed hostnames and Tailscale bindings via dedicated CLI subcommands and configuration stores:

- **Adding Allowed Hostnames**: The `allowed-hostname` command appends domains to the instance configuration [cli/src/index.ts:11]() [cli/src/index.ts:11]().
- **Onboarding Wizard**: The interactive setup (`cli/src/commands/onboard.ts`) prompts operators for deployment exposure (`private` vs. `public`) and bind modes (`loopback`, `lan`, `tailnet`) [cli/src/commands/onboard.ts:4-19]() [cli/src/commands/onboard.ts:4-19]().
- **Configuration Schema**: Server networking defaults are structured in configuration validators (`cli/src/config/schema.ts`), ensuring `allowedHostnames` defaults to an empty array for strict isolation unless explicitly overridden:
  ```ts
  server: {
    deploymentMode: "local_trusted",
    exposure: "private",
    bind: "loopback",
    host: "127.0.0.1",
    port: 3100,
    allowedHostnames: [],
    serveUi: true,
  }
  ```
  *Source: [cli/src/commands/configure.ts:63-71]*

**Sources:** `cli/src/commands/allowed-hostname.ts` [cli/src/commands/allowed-hostname.ts](), `cli/src/commands/configure.ts:63-71` [cli/src/commands/configure.ts:63-71]()

---

## Where to Change It & Investigation Steps

### Where to Change It
- **Tailscale Broker Logic & Certificate Provisioning**: Modify `packages/tailscale-https-broker/` for changes to TLS handshaking, local proxy forwarding, or `tailscaled` integration.
- **Allowed Hostname Rules**: Update hostname validation routines and CLI commands in `cli/src/commands/allowed-hostname.ts` [cli/src/commands/allowed-hostname.ts]() and associated unit tests in `cli/src/__tests__/allowed-hostname.test.ts` [cli/src/__tests__/allowed-hostname.test.ts]().
- **Server Bind Defaults**: Adjust networking reachability presets and environment variable mappings in `cli/src/commands/onboard.ts` [cli/src/commands/onboard.ts:78-108]() and `cli/src/commands/configure.ts` [cli/src/commands/configure.ts:63-71]().

### Investigation Steps for Characteristic Failures
1. **"Invalid Hostname" or 403 Errors on Tailscale URL**:
   - Verify that the target FQDN assigned by Tailscale is present in the server's allowed hostnames list.
   - Run `paperclipai allowed-hostname add <your-tailnet-hostname>` to register the domain.
2. **Tailnet Bind Failure / Loopback Fallback**:
   - Check if `tailscaled` is running and the socket/CLI is accessible.
   - Inspect instance logs for `TAILNET_BIND_WARNING` indicating that no Tailscale IP was detected during `onboard` execution [cli/src/commands/onboard.ts:75-77] [cli/src/commands/onboard.ts:75-77]().

**Sources:** `cli/src/commands/allowed-hostname.ts` [cli/src/commands/allowed-hostname.ts](), `cli/src/__tests__/allowed-hostname.test.ts` [cli/src/__tests__/allowed-hostname.test.ts](), `cli/src/commands/onboard.ts:75-108` [cli/src/commands/onboard.ts:78-108]()

---

# Page: Secrets Storage and AI Model Connections

# Secrets Storage and AI Model Connections

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/connections/AI-CONNECTIONS.md](doc/connections/AI-CONNECTIONS.md)
- [packages/db/src/company-secret-proposals-migration.test.ts](packages/db/src/company-secret-proposals-migration.test.ts)
- [packages/db/src/migrations/0452_secret_proposal_secret_cascade.sql](packages/db/src/migrations/0452_secret_proposal_secret_cascade.sql)
- [packages/db/src/schema/company_secret_proposals.ts](packages/db/src/schema/company_secret_proposals.ts)
- [packages/db/src/status-card-migrations.test.ts](packages/db/src/status-card-migrations.test.ts)
- [server/src/__tests__/agent-hire-ai-connections.test.ts](server/src/__tests__/agent-hire-ai-connections.test.ts)
- [server/src/__tests__/ai-connections.test.ts](server/src/__tests__/ai-connections.test.ts)
- [server/src/__tests__/antigravity-ai-connections.integration.test.ts](server/src/__tests__/antigravity-ai-connections.integration.test.ts)
- [server/src/__tests__/antigravity-ai-runtime.test.ts](server/src/__tests__/antigravity-ai-runtime.test.ts)
- [server/src/__tests__/antigravity-connection-models.test.ts](server/src/__tests__/antigravity-connection-models.test.ts)
- [server/src/__tests__/antigravity-managed-subscription.test.ts](server/src/__tests__/antigravity-managed-subscription.test.ts)
- [server/src/__tests__/aws-secrets-manager-provider.test.ts](server/src/__tests__/aws-secrets-manager-provider.test.ts)
- [server/src/__tests__/connection-intents-service.test.ts](server/src/__tests__/connection-intents-service.test.ts)
- [server/src/__tests__/connection-management.integration.test.ts](server/src/__tests__/connection-management.integration.test.ts)
- [server/src/__tests__/decision-models.test.ts](server/src/__tests__/decision-models.test.ts)
- [server/src/__tests__/invite-rate-limit-route.test.ts](server/src/__tests__/invite-rate-limit-route.test.ts)
- [server/src/__tests__/invite-rate-limit.test.ts](server/src/__tests__/invite-rate-limit.test.ts)
- [server/src/__tests__/invite-token-entropy.test.ts](server/src/__tests__/invite-token-entropy.test.ts)
- [server/src/__tests__/secret-proposals-routes.test.ts](server/src/__tests__/secret-proposals-routes.test.ts)
- [server/src/__tests__/secrets-routes.test.ts](server/src/__tests__/secrets-routes.test.ts)
- [server/src/__tests__/secrets-service.test.ts](server/src/__tests__/secrets-service.test.ts)
- [server/src/errors.ts](server/src/errors.ts)
- [server/src/routes/secrets.ts](server/src/routes/secrets.ts)
- [server/src/secrets/aws-secrets-manager-provider.ts](server/src/secrets/aws-secrets-manager-provider.ts)
- [server/src/secrets/types.ts](server/src/secrets/types.ts)
- [server/src/services/ai-connection-runtime.ts](server/src/services/ai-connection-runtime.ts)
- [server/src/services/ai-connections.ts](server/src/services/ai-connections.ts)
- [server/src/services/antigravity-connection-models.ts](server/src/services/antigravity-connection-models.ts)
- [server/src/services/chat-github-management.ts](server/src/services/chat-github-management.ts)
- [server/src/services/chat-github-sponsor.test.ts](server/src/services/chat-github-sponsor.test.ts)
- [server/src/services/connection-intents.ts](server/src/services/connection-intents.ts)
- [server/src/services/invite-rate-limit.ts](server/src/services/invite-rate-limit.ts)
- [server/src/services/native-runtime/antigravity-runner-credentials.test.ts](server/src/services/native-runtime/antigravity-runner-credentials.test.ts)
- [server/src/services/retained-ai-credential-cleanup.ts](server/src/services/retained-ai-credential-cleanup.ts)
- [server/src/services/retained-google-credential-cleanup.test.ts](server/src/services/retained-google-credential-cleanup.test.ts)
- [server/src/services/secret-proposals.ts](server/src/services/secret-proposals.ts)
- [server/src/services/secrets.ts](server/src/services/secrets.ts)
- [server/src/services/tool-access/actor.ts](server/src/services/tool-access/actor.ts)
- [server/src/services/tool-access/applications/projection.ts](server/src/services/tool-access/applications/projection.ts)
- [server/src/services/tool-access/catalog/action-summary.ts](server/src/services/tool-access/catalog/action-summary.ts)
- [server/src/services/tool-access/catalog/contracts.ts](server/src/services/tool-access/catalog/contracts.ts)
- [server/src/services/tool-access/connections/organization-grant.ts](server/src/services/tool-access/connections/organization-grant.ts)
- [server/src/services/tool-access/connections/personal-identity.ts](server/src/services/tool-access/connections/personal-identity.ts)
- [server/src/services/tool-access/connections/setup-policy.ts](server/src/services/tool-access/connections/setup-policy.ts)
- [server/src/services/tool-access/oauth/access-finalization.ts](server/src/services/tool-access/oauth/access-finalization.ts)
- [server/src/services/tool-access/oauth/authorization-constraints.ts](server/src/services/tool-access/oauth/authorization-constraints.ts)
- [server/src/services/tool-access/oauth/authorization-start.ts](server/src/services/tool-access/oauth/authorization-start.ts)
- [server/src/services/tool-access/oauth/catalog-completion.ts](server/src/services/tool-access/oauth/catalog-completion.ts)
- [server/src/services/tool-access/oauth/cloud-callback.ts](server/src/services/tool-access/oauth/cloud-callback.ts)
- [server/src/services/tool-access/oauth/direct-callback.ts](server/src/services/tool-access/oauth/direct-callback.ts)
- [server/src/services/tool-access/oauth/state.ts](server/src/services/tool-access/oauth/state.ts)
- [server/src/services/tool-access/oauth/vercel-callback.ts](server/src/services/tool-access/oauth/vercel-callback.ts)
- [ui/src/pages/apps/chat/GitHubBotConfiguration.tsx](ui/src/pages/apps/chat/GitHubBotConfiguration.tsx)
- [ui/src/pages/apps/chat/GitHubBotManagement.test.tsx](ui/src/pages/apps/chat/GitHubBotManagement.test.tsx)
- [ui/src/pages/apps/chat/GitHubSponsorSelect.test.tsx](ui/src/pages/apps/chat/GitHubSponsorSelect.test.tsx)
- [ui/src/pages/apps/chat/GitHubSponsorSelect.tsx](ui/src/pages/apps/chat/GitHubSponsorSelect.tsx)

</details>



This page explains how Paperclip stores and manages secure credentials, how secret proposals coordinate human-in-the-loop secret provisioning, and how AI model connections are configured and resolved at runtime. This subsystem is architecturally distinct from generic tool connections, ensuring that model provider keys and subscription tokens are securely isolated from standard tool integrations and never leak into logs or transcripts.

---

## Secret Storage Architecture and Backing Providers

The secret storage engine is owned by `secretService` in `server/src/services/secrets.ts` [server/src/services/secrets.ts:38-68] and backed by encrypted persistence models in the database (`companySecrets`, `companySecretVersions`, and `companySecretProviderConfigs`) [server/src/services/secrets.ts:4-20]. 

Paperclip supports pluggable secret provider modules. The default provider is `local_encrypted`, which encrypts payloads using a configured master key file (such as `PAPERCLIP_SECRETS_MASTER_KEY_FILE`). Alternative provider integrations include AWS Secrets Manager (`server/src/secrets/aws-secrets-manager-provider.ts`) and HashiCorp Vault.

Every secret mutation enforces strict concurrency controls and version selectors. For example, secret rotation checks version consistency against `COMPANY_SECRET_VERSION_UNIQUE_CONSTRAINT` to prevent race conditions during concurrent updates [server/src/services/secrets.ts:121-125].

```mermaid
graph TD
    sub5["SecretRoutesAPI"] -->|Calls| secServ["SecretService"]
    secServ -->|Reads/Writes| dbSecrets["CompanySecretsTable"]
    secServ -->|Delegates Encryption| prov["SecretProviderModule"]
    prov -->|Persists Securely| localProv["LocalEncryptedProvider"]
    prov -->|Persists Securely| awsProv["AwsSecretsManagerProvider"]

    classDef default stroke:#000,fill:none;
```
*Diagram 1: Secret Storage Control Architecture mapping API endpoints to persistence layers and pluggable providers.*

Sources: `server/src/services/secrets.ts`, `server/src/secrets/local-encrypted-provider.ts`, `server/src/secrets/aws-secrets-manager-provider.ts`

---

## Secret Proposals and Agent Boundaries

Agents frequently require credentials during task execution but are strictly prohibited from directly committing raw secret values [server/src/__tests__/secrets-routes.test.ts:158-170]. When an agent encounters a missing credential, it triggers a secret proposal flow (`server/src/services/secret-proposals.ts`) and requests human input via status cards or confirmation interactions [server/src/__tests__/secrets-routes.test.ts:172-185].

If an agent attempts to POST a raw secret value directly to `/api/companies/:companyId/secrets`, the server rejects the request with a `403 Forbidden` error, instructing the agent to direct the human user to **Settings → Secrets** [server/src/__tests__/secrets-routes.test.ts:158-170]. This guarantees that credentials originate solely from authenticated human actors.

Sources: `server/src/services/secret-proposals.ts`, `server/src/routes/secrets.ts`, `server/src/__tests__/secrets-routes.test.ts`

---

## AI Model Connections vs. Tool Connections

AI model connections are managed by `aiConnectionService` in `server/src/services/ai-connections.ts` [server/src/services/ai-connections.ts:67]. While they share the underlying `toolConnections` table schema, they are explicitly distinguished by setting `connectionPurpose = "ai"` [server/src/services/ai-connections.ts:102].

### Resolution Modes
The resolver examines `runtimeConfig.aiConnection` to determine how provider credentials are bound to an execution run:
1. **`responsible_user`**: Resolves the responsible user's personal provider default (either a subscription token or an API key) [doc/connections/AI-CONNECTIONS.md:100-102].
2. **`shared`**: Uses a named organization-level `connectionId` and `grantId` subject to role and agent access checks [doc/connections/AI-CONNECTIONS.md:103-105].
3. **`delegated`**: An explicit personal account selection bound to the task or agent profile.

Supported providers include Anthropic (Claude), OpenAI (Codex), Google (Gemini), OpenRouter, and xAI (Grok) [doc/connections/AI-CONNECTIONS.md:60-69].

```mermaid
graph TD
    taskRun["HeartbeatRunInvocation"] -->|Inspects RuntimeConfig| aiRouter["AiConnectionRouterService"]
    aiRouter -->|Evaluates Mode| modeCheck{BindingMode}
    modeCheck -->|responsible_user| userDef["AiProviderDefaultsTable"]
    modeCheck -->|shared| sharedGrant["ConnectionGrantsTable"]
    modeCheck -->|delegated| personalAcct["ToolConnectionsTable"]
    userDef --> resolvedCred["ResolvedCredentialBuffer"]
    sharedGrant --> resolvedCred
    personalAcct --> resolvedCred

    classDef default stroke:#000,fill:none;
```
*Diagram 2: AI Model Connection Resolution Routing Flow mapping execution configuration to credential sources.*

Sources: `server/src/services/ai-connections.ts`, `server/src/services/ai-connection-router.ts`, `doc/connections/AI-CONNECTIONS.md`

---

## Runtime Resolution and Credential Delivery

When a heartbeat run starts, `prepareManagedAiRuntime` in `server/src/services/ai-connection-runtime.ts` securely provisions the environment [server/src/services/ai-connection-runtime.ts:1-33]. 

To prevent credentials from leaking into logs or telemetry:
- Sensitive environment variables (defined in `AI_AUTH_ENV_KEYS`, such as `ANTHROPIC_API_KEY`, `OPENAI_API_KEY`, `CLAUDE_CODE_OAUTH_TOKEN`) are filtered and injected dynamically into the isolated child process or runner container [server/src/services/ai-connection-runtime.ts:53-84].
- Command payloads and audit logs pass through scrubbers like `redactRunnerApiPayloads` (`server/src/__tests__/connection-management.integration.test.ts:13`), substituting sensitive tokens with redaction sentinels before writing to `heartbeat_run_events` or activity logs.

Sources: `server/src/services/ai-connection-runtime.ts`, `server/src/services/native-runtime/runner-api-log-redaction.ts`

---

## Where to Change It & Investigation Map

| Responsibility | Source Location | Key Functions / Classes | Regression Test Suite |
| :--- | :--- | :--- | :--- |
| **Secret Storage & Encryption** | `server/src/services/secrets.ts` [server/src/services/secrets.ts:1-68] | `secretService`, `localEncryptedProvider` | `server/src/__tests__/secrets-service.test.ts` [server/src/__tests__/secrets-service.test.ts:148-150] |
| **Secret Proposals & Gating** | `server/src/services/secret-proposals.ts` | `secretProposalService` | `server/src/__tests__/secrets-routes.test.ts` [server/src/__tests__/secrets-routes.test.ts:133-185] |
| **AI Connection Resolution** | `server/src/services/ai-connections.ts` [server/src/services/ai-connections.ts:67-110] | `aiConnectionService`, `list`, `setDefault` | `server/src/__tests__/ai-connections.test.ts` [server/src/__tests__/ai-connections.test.ts:80-90] |
| **Runtime Credential Injection** | `server/src/services/ai-connection-runtime.ts` [server/src/services/ai-connection-runtime.ts:1-33] | `prepareManagedAiRuntime`, `AI_AUTH_ENV_KEYS` | `server/src/__tests__/connection-management.integration.test.ts` [server/src/__tests__/connection-management.integration.test.ts:44-65] |

### Investigation Steps for Characteristic Failures
1. **Agent Credential Rejection**: If an agent fails with a `403 Forbidden` when attempting to store a key, verify that the request originated from an authenticated board session rather than an agent JWT [server/src/__tests__/secrets-routes.test.ts:158-170].
2. **AI Connection Incompatibility**: If `isAiConnectionIncompatible` throws a `422` during agent startup, check project-level configuration files (e.g., `.claude/settings.json` or `.codex/config.toml`) for conflicting inline API keys or `apiKeyHelper` declarations [server/src/services/ai-connection-runtime.ts:39-50].
3. **Missing Provider Defaults**: If a `responsible_user` binding fails to resolve, confirm that the user has established a personal provider default via `/:company/apps` [doc/connections/AI-CONNECTIONS.md:3-4, 100-102].

Sources: `server/src/services/secrets.ts`, `server/src/services/ai-connections.ts`, `server/src/services/ai-connection-runtime.ts`, `doc/connections/AI-CONNECTIONS.md`

---

# Page: First-Party MCP Servers and the Paperclip Skill API

# First-Party MCP Servers and the Paperclip Skill API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/connections/CONNECTOR-PLAYBOOK.md](doc/connections/CONNECTOR-PLAYBOOK.md)
- [scripts/paperclip-issue-update.sh](scripts/paperclip-issue-update.sh)
- [server/src/__tests__/agent-connection-catalog.integration.test.ts](server/src/__tests__/agent-connection-catalog.integration.test.ts)
- [server/src/__tests__/agent-refusal-finality.test.ts](server/src/__tests__/agent-refusal-finality.test.ts)
- [server/src/__tests__/file-delivery-bridges.test.ts](server/src/__tests__/file-delivery-bridges.test.ts)
- [server/src/__tests__/github-health-recovery.test.ts](server/src/__tests__/github-health-recovery.test.ts)
- [server/src/__tests__/heartbeat-auto-checkout.test.ts](server/src/__tests__/heartbeat-auto-checkout.test.ts)
- [server/src/__tests__/issue-access-grants-routes.test.ts](server/src/__tests__/issue-access-grants-routes.test.ts)
- [server/src/__tests__/mcp-tasks-demo-server.test.ts](server/src/__tests__/mcp-tasks-demo-server.test.ts)
- [server/src/__tests__/paperclip-issue-update-helper.test.ts](server/src/__tests__/paperclip-issue-update-helper.test.ts)
- [server/src/__tests__/paperclip-skill-utils.test.ts](server/src/__tests__/paperclip-skill-utils.test.ts)
- [server/src/services/mcp-connection-failure.ts](server/src/services/mcp-connection-failure.ts)
- [server/src/services/tool-access/catalog/discovery.ts](server/src/services/tool-access/catalog/discovery.ts)
- [server/src/services/tool-access/catalog/failures.ts](server/src/services/tool-access/catalog/failures.ts)
- [server/src/services/tool-access/catalog/health.ts](server/src/services/tool-access/catalog/health.ts)
- [server/src/services/tool-access/catalog/publication.ts](server/src/services/tool-access/catalog/publication.ts)
- [server/src/services/tool-access/credential-access.ts](server/src/services/tool-access/credential-access.ts)
- [skills/paperclip/SKILL.md](skills/paperclip/SKILL.md)
- [skills/paperclip/references/api-reference.md](skills/paperclip/references/api-reference.md)
- [skills/paperclip/references/artifacts.md](skills/paperclip/references/artifacts.md)
- [skills/paperclip/scripts/paperclip-issue-update.sh](skills/paperclip/scripts/paperclip-issue-update.sh)
- [skills/paperclip/scripts/paperclip-upload-artifact.sh](skills/paperclip/scripts/paperclip-upload-artifact.sh)
- [tests/runner-e2e/STOCK-HARNESS.md](tests/runner-e2e/STOCK-HARNESS.md)
- [tests/runner-e2e/checkout-activity.test.ts](tests/runner-e2e/checkout-activity.test.ts)
- [tests/runner-e2e/checkout-activity.ts](tests/runner-e2e/checkout-activity.ts)
- [tests/runner-e2e/context-integrity-flow.ts](tests/runner-e2e/context-integrity-flow.ts)
- [tests/runner-e2e/stock-harness-checks.d.mts](tests/runner-e2e/stock-harness-checks.d.mts)
- [tests/runner-e2e/stock-harness-checks.mjs](tests/runner-e2e/stock-harness-checks.mjs)
- [tests/runner-e2e/stock-harness-digest.test.ts](tests/runner-e2e/stock-harness-digest.test.ts)
- [tests/runner-e2e/stock-harness.ts](tests/runner-e2e/stock-harness.ts)

</details>



This page documents the Model Context Protocol (MCP) servers and runtime integrations shipped within the Paperclip repository, alongside the control-plane API surface—known as the Paperclip Skill API—that agents use during heartbeats to inspect task context, update issues, upload generated artifacts, and coordinate work.

---

## 1. The Paperclip Skill API Surface and Agent Heartbeats

Paperclip agents execute within short-lived, discrete execution windows termed **heartbeats** [skills/paperclip/SKILL.md:10-13()]. When an agent wakes up, the runtime injects essential environment variables that configure its connection back to the control plane.

### Runtime Environment Variables
* `PAPERCLIP_AGENT_ID`: The unique identifier of the executing agent [skills/paperclip/SKILL.md:20-23()].
* `PAPERCLIP_COMPANY_ID`: The tenant company isolation boundary [skills/paperclip/SKILL.md:20-23()].
* `PAPERCLIP_API_URL`: The base URL of the local API or bridge endpoint [skills/paperclip/SKILL.md:20-23()].
* `PAPERCLIP_RUN_ID`: The unique identifier for the current heartbeat invocation run [skills/paperclip/SKILL.md:20-23()].
* `PAPERCLIP_API_KEY`: A short-lived, run-scoped JSON Web Token (JWT) used for authentication [skills/paperclip/SKILL.md:20-23()].

### The Run Audit Trail Invariant
All API requests that mutate issues (such as checkouts, status updates, comments, subtask creation, or releases) **must** include the run correlation header to link actions back to the active heartbeat for traceability [skills/paperclip/SKILL.md:30-31()]:

```http
X-Paperclip-Run-Id: $PAPERCLIP_RUN_ID
```

### CLI Safety Rules
When executing command-line helpers that process untrusted content (such as issue descriptions, comment bodies, or model outputs), agents must use `npx paperclipai` rather than `pnpm paperclipai` [skills/paperclip/SKILL.md:28-29()]. Using `npx` invokes the CLI binary directly with inert `argv` parameters, avoiding shell interpretation vulnerabilities (`/bin/sh`) present in package manager script expansions [skills/paperclip/SKILL.md:28-29()].

### Diagram: Agent Heartbeat to Control Plane
The following diagram bridges natural-language agent instructions (Natural Language Space) to the concrete backend services and database entities (Code Entity Space) handling runtime communications.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        Agent[("Agent Heartbeat Execution")]
        TaskUpdate["Update Task & Deliver Artifacts"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        SkillScript["skills/paperclip/scripts/paperclip-issue-update.sh"]
        GatewayService["server/src/services/tool-gateway.js"]
        McpHandler["server/src/services/mcp-http.js"]
        RunsTable["heartbeatRuns"]
        TasksTable["issues"]
    end

    Agent -->|"Invokes CLI script"| SkillScript
    SkillScript -->|"HTTP PATCH with X-Paperclip-Run-Id"| GatewayService
    GatewayService -->|"Persists state"| TasksTable
    GatewayService -->|"Audits run"| RunsTable
    Agent -->|"Executes MCP Tool"| McpHandler
```
*Sources: [skills/paperclip/SKILL.md:20-31](), [server/src/__tests__/mcp-tasks-demo-server.test.ts:70-100]()*

---

## 2. First-Party MCP Servers and Transport Infrastructure

Paperclip supports connecting remote and local MCP servers via standard transports (`mcp_remote`, `local_stdio`) [server/src/services/tool-access/catalog/publication.ts:40-70()]. First-party demonstration servers—such as the tasks demo server (`packages/kv-demo-mcp-server/src/index.js`)—validate protocol compliance, long-running asynchronous polling, and tool execution security [server/src/__tests__/mcp-tasks-demo-server.test.ts:32-60()].

### Gateway and Session Management
* **Tool Gateway Service (`toolGatewayService`)**: Initialized via `createToolGatewayService` in `server/src/services/tool-gateway.js`, this service issues session tokens for runs and multiplexes tool invocations across registered MCP servers [server/src/__tests__/mcp-tasks-demo-server.test.ts:80-90()].
* **Asynchronous MCP Tasks (`toolMcpTasks`)**: For long-running operations (e.g., `slow_report`), servers can return asynchronous task handles. Paperclip's background polling mechanism (`pollDueMcpTasks`) queries due tasks and updates their status in the `toolMcpTasks` table without blocking the main agent heartbeat [server/src/__tests__/mcp-tasks-demo-server.test.ts:95-120()].
* **MCP Skill Reconciliation**: Servers can publish discoverable skills alongside tools. The `mcpSkillsService` reconciles incoming skill listings during catalog refreshes [server/src/services/tool-access/catalog/publication.ts:50-70()].

*Sources: [server/src/__tests__/mcp-tasks-demo-server.test.ts:32-120](), [server/src/services/tool-access/catalog/publication.ts:50-70]*

---

## 3. Artifact Uploads and Task Document Management

Task outputs and generated work products must be durably stored and linked to issues rather than left as transient file references or transcript claims [skills/paperclip/SKILL.md:18-19()].

### Task Documents API
When instructed to save a task document, agents invoke `PUT /api/issues/{issueId}/documents/{key}` to persist structured markdown documents or specifications with revision-safe verification [skills/paperclip/SKILL.md:18-19()].

### Artifact Upload Helper Script
Binary downloads and downloadable files are managed via `skills/paperclip/scripts/paperclip-upload-artifact.sh` [skills/paperclip/SKILL.md:18-19(), server/src/__tests__/paperclip-skill-utils.test.ts:18-25()]. This helper script calculates SHA-256 checksums, posts payloads to the attachment and work-product endpoints, and handles idempotent retries and error recovery.

### Diagram: Artifact and Document Pipeline
The diagram below maps the natural language instruction for delivering files to the concrete scripts and persistence tables.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        DeliverWork["Deliver Task Document & Artifacts"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        UploadScript["skills/paperclip/scripts/paperclip-upload-artifact.sh"]
        TestHarness["server/src/__tests__/paperclip-skill-utils.test.ts"]
        AttachmentsTable["attachments"]
        WorkProductsTable["workProducts"]
        IssueDocsRoute["server/src/routes/issue-documents.ts"]
    end

    DeliverWork -->|"Executes shell helper"| UploadScript
    UploadScript -->|"POST multipart payload"| AttachmentsTable
    UploadScript -->|"POST work product record"| WorkProductsTable
    DeliverWork -->|"PUT /api/issues/{id}/documents/{key}"| IssueDocsRoute
    TestHarness -->|"Validates curl/SHA256 retry semantics"| UploadScript
```
*Sources: [skills/paperclip/SKILL.md:18-19](), [server/src/__tests__/paperclip-skill-utils.test.ts:18-180]*

---

## 4. Where to Change It Map

| Responsibility | Source Location | Key Regression Tests |
| :--- | :--- | :--- |
| **Agent Skill Definitions & Rules** | `skills/paperclip/SKILL.md` [skills/paperclip/SKILL.md:1-10()] | `server/src/__tests__/paperclip-skill-utils.test.ts` [server/src/__tests__/paperclip-skill-utils.test.ts:1-12()] |
| **Artifact Upload Script** | `skills/paperclip/scripts/paperclip-upload-artifact.sh` [server/src/__tests__/paperclip-skill-utils.test.ts:18-25()] | `server/src/__tests__/paperclip-skill-utils.test.ts` [server/src/__tests__/paperclip-skill-utils.test.ts:100-199()] |
| **MCP Tool Gateway & Polling** | `server/src/services/tool-gateway.js` [server/src/__tests__/mcp-tasks-demo-server.test.ts:20-25()] | `server/src/__tests__/mcp-tasks-demo-server.test.ts` [server/src/__tests__/mcp-tasks-demo-server.test.ts:104-120()] |
| **Catalog & Skill Publication** | `server/src/services/tool-access/catalog/publication.ts` [server/src/services/tool-access/catalog/publication.ts:50-70()] | `server/src/__tests__/agent-connection-catalog.integration.test.ts` |

*Sources: [skills/paperclip/SKILL.md:1-10](), [server/src/__tests__/paperclip-skill-utils.test.ts:1-25](), [server/src/__tests__/mcp-tasks-demo-server.test.ts:20-120](), [server/src/services/tool-access/catalog/publication.ts:50-70]*