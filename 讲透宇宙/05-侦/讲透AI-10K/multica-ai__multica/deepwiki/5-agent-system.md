<!-- source: DeepWiki mcp.deepwiki.com · repo multica-ai/multica · page 5 Agent System · fetched 2026-11-19 -->

# Agent System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/platform/navigation.tsx](apps/web/platform/navigation.tsx)
- [packages/core/agents/stores/view-store.test.ts](packages/core/agents/stores/view-store.test.ts)
- [packages/core/agents/stores/view-store.ts](packages/core/agents/stores/view-store.ts)
- [packages/core/squads/index.ts](packages/core/squads/index.ts)
- [packages/core/squads/stores/index.ts](packages/core/squads/stores/index.ts)
- [packages/core/squads/stores/view-store.test.ts](packages/core/squads/stores/view-store.test.ts)
- [packages/core/squads/stores/view-store.ts](packages/core/squads/stores/view-store.ts)
- [packages/views/agents/components/agents-page.test.tsx](packages/views/agents/components/agents-page.test.tsx)
- [packages/views/agents/components/agents-page.tsx](packages/views/agents/components/agents-page.tsx)
- [packages/views/autopilots/components/autopilots-page.tsx](packages/views/autopilots/components/autopilots-page.tsx)
- [packages/views/layout/global-shortcuts.history.test.tsx](packages/views/layout/global-shortcuts.history.test.tsx)
- [packages/views/navigation/app-link.test.tsx](packages/views/navigation/app-link.test.tsx)
- [packages/views/navigation/app-link.tsx](packages/views/navigation/app-link.tsx)
- [packages/views/navigation/context.tsx](packages/views/navigation/context.tsx)
- [packages/views/navigation/index.ts](packages/views/navigation/index.ts)
- [packages/views/navigation/types.ts](packages/views/navigation/types.ts)
- [packages/views/skills/components/skills-page.tsx](packages/views/skills/components/skills-page.tsx)
- [packages/views/squads/components/squads-page.tsx](packages/views/squads/components/squads-page.tsx)
- [server/cmd/multica/cmd_comment_receipt_test.go](server/cmd/multica/cmd_comment_receipt_test.go)
- [server/internal/daemon/client.go](server/internal/daemon/client.go)
- [server/internal/daemon/daemon.go](server/internal/daemon/daemon.go)
- [server/internal/daemon/daemon_test.go](server/internal/daemon/daemon_test.go)
- [server/internal/daemon/execenv/context.go](server/internal/daemon/execenv/context.go)
- [server/internal/daemon/execenv/execenv.go](server/internal/daemon/execenv/execenv.go)
- [server/internal/daemon/execenv/execenv_test.go](server/internal/daemon/execenv/execenv_test.go)
- [server/internal/daemon/execenv/reply_instructions.go](server/internal/daemon/execenv/reply_instructions.go)
- [server/internal/daemon/execenv/reply_instructions_shell_test.go](server/internal/daemon/execenv/reply_instructions_shell_test.go)
- [server/internal/daemon/execenv/reply_instructions_test.go](server/internal/daemon/execenv/reply_instructions_test.go)
- [server/internal/daemon/execenv/runtime_config.go](server/internal/daemon/execenv/runtime_config.go)
- [server/internal/daemon/execenv/runtime_config_kind.go](server/internal/daemon/execenv/runtime_config_kind.go)
- [server/internal/daemon/execenv/runtime_config_kind_test.go](server/internal/daemon/execenv/runtime_config_kind_test.go)
- [server/internal/daemon/execenv/runtime_config_sections.go](server/internal/daemon/execenv/runtime_config_sections.go)
- [server/internal/daemon/execenv/runtime_config_test.go](server/internal/daemon/execenv/runtime_config_test.go)
- [server/internal/daemon/prompt.go](server/internal/daemon/prompt.go)
- [server/internal/daemon/prompt_test.go](server/internal/daemon/prompt_test.go)
- [server/internal/daemon/types.go](server/internal/daemon/types.go)
- [server/internal/handler/agent.go](server/internal/handler/agent.go)
- [server/internal/handler/chat.go](server/internal/handler/chat.go)
- [server/internal/handler/daemon.go](server/internal/handler/daemon.go)
- [server/internal/handler/daemon_test.go](server/internal/handler/daemon_test.go)
- [server/internal/service/task.go](server/internal/service/task.go)
- [server/pkg/db/generated/agent.sql.go](server/pkg/db/generated/agent.sql.go)
- [server/pkg/db/generated/chat.sql.go](server/pkg/db/generated/chat.sql.go)
- [server/pkg/db/generated/models.go](server/pkg/db/generated/models.go)
- [server/pkg/db/queries/agent.sql](server/pkg/db/queries/agent.sql)
- [server/pkg/db/queries/chat.sql](server/pkg/db/queries/chat.sql)

</details>



The Agent System is a core component of Multica, enabling AI agents to function as first-class team members within a workspace. Agents are configured with specific instructions and skills, assigned to issues, and execute tasks via a local or remote daemon.

The system bridges the **Natural Language Space** (instructions, issue descriptions, comments) and the **Code Entity Space** (git repositories, file systems, execution environments) by providing agents with the tools and context necessary to perform technical work.

## System Overview

The lifecycle of an agent task involves the web frontend for configuration, the Go backend for orchestration and queue management via `service.TaskService` [server/internal/service/task.go:40-99](), and the `multica` daemon for secure execution, runtime registration, and task claim [server/internal/daemon/daemon.go:1-38]().

### High-Level Task Flow

1. **Trigger**: An event occurs such as issue assignment, a new comment, or an explicit agent/squad @mention.
2. **Enqueue**: The `service.TaskService` creates or enqueues a task to represent the assigned work [server/internal/service/task.go:40-99]().
3. **Poll and Claim**: The registered daemon runtime continuously polls for tasks using `handler.Handler.ClaimAgentTask` that match its capabilities and workspace [server/internal/handler/daemon.go:1-114]().
4. **Prepare Execution Environment**: The daemon prepares an isolated worktree directory, resolves the root, injects runtime configuration files and skill bundles for the agent [server/internal/daemon/execenv/execenv.go:1-127]() and [server/internal/daemon/execenv/runtime_config.go:1-167]().
5. **Execute**: The daemon invokes the agent process using the prepared environment and manages lifecycle and output streaming [server/internal/daemon/daemon.go:1-38]().
6. **Report and Update**: Task progress and results are streamed back to the server and published via the realtime hub for frontend display [server/internal/service/task.go:40-99]().

### Core Entities

| Entity       | Code Identifier           | Description                                                                                               |
|--------------|--------------------------|-----------------------------------------------------------------------------------------------------------|
| **Agent**    | `db.Agent`               | Represents configured AI agents with instructions, model settings, runtime assignments, and skills [server/pkg/db/generated/agent.sql.go:116-162]()            |
| **Runtime**  | `db.AgentRuntime`        | Represents daemon runtimes registered as execution hosts for agents within a workspace [server/internal/handler/daemon.go:1-166]()                             |
| **Task**     | `db.AgentTaskQueue`      | Database queue rows representing tasks assigned to agents, tracking status from queued to completion [server/pkg/db/generated/agent.sql.go:14-114]()              |
| **Skill**    | `db.AgentSkill`          | Reusable instruction sets bound to agents as skills or capabilities [server/pkg/db/queries/agent.sql:1-5]()                                                  |

Sources: [server/internal/service/task.go:40-99](), [server/internal/handler/daemon.go:1-166](), [server/pkg/db/generated/agent.sql.go:14-162](), [server/internal/daemon/daemon.go:1-38]()

---

## Agent Configuration and Management

Agents are created and managed via the web dashboard Agents Page. Configuration includes setting persona instructions, defining tools and modeling parameters, selecting runtime bindings, and specifying triggers and permissions.

- Instructions define the agent's persona and behavior for the workspace [server/internal/handler/agent.go:1-136]().
- Agents are linked to runtime hosts by runtime IDs and managed for availability [server/internal/handler/agent.go:1-136]().
- Triggers such as mention or squad events cause task enqueues [server/internal/service/task.go:40-99]().
- Visibility and permission modes control who can invoke each agent.

For full details on UI and management, see [Agent Configuration and Management UI](#5.1).

Sources: [server/internal/handler/agent.go:1-136](), [server/internal/service/task.go:40-99]()

---

## Task Lifecycle and Agent Triggers

Task lifecycle is managed through `service.TaskService`, handling state transitions of tasks from `queued` to `dispatched`, `running`, and finally `completed` or `failed`. Tasks may be canceled or retried based on trigger conditions and failure diagnostics.

- Tasks are enqueued by triggers (comments, mentions, autopilot schedules) and managed in the DB [server/internal/service/task.go:40-99]().
- Transition and retry logic support coalescing multiple similar triggers and failure reason classification [server/pkg/db/generated/agent.sql.go:14-114]().
- Task messages and transcripts are stored and available for streaming UI updates.
- Delegated failure recovery is supported with acknowledgment semantics [server/pkg/db/generated/agent.sql.go:14-114]().

For comprehensive task management details, see [Task Lifecycle and Agent Triggers](#5.3).

Sources: [server/internal/service/task.go:40-99](), [server/pkg/db/generated/agent.sql.go:14-114]()

---

## Daemon and Task Execution

The `daemon.Daemon` is the local or cloud-resident agent host process responsible for task execution.

- It periodically polls the backend for queued tasks matching its registered runtime profile, using the claim API [server/internal/daemon/daemon.go:1-38]() and [server/internal/handler/daemon.go:1-166]().
- Once claimed, the daemon prepares the agent's execution environment including repository worktree checkout, local filesystem layout, and injected runtime config files [server/internal/daemon/execenv/execenv.go:1-127]() and [server/internal/daemon/execenv/runtime_config.go:1-167]().
- The runtime config injection populates files such as `CLAUDE.md` or `AGENTS.md` with meta skills and contextual instructions, enabling native skill discovery by the runtime provider [server/internal/daemon/execenv/runtime_config.go:1-167]().
- Daemon handles heartbeat, idle task cleanup, and poisoned task recovery to ensure robust execution [server/internal/daemon/daemon.go:1-38]().

For full daemon and execution environment implementation, see:

- [Daemon and Task Execution](#5.2)
- [Execution Environment (execenv)](#5.2.1)

Sources: [server/internal/daemon/daemon.go:1-38](), [server/internal/handler/daemon.go:1-166](), [server/internal/daemon/execenv/runtime_config.go:1-167]()

---

## Skills System

Skills are modular, reusable instruction sets and files that agents load at runtime to extend their capabilities.

- Skills are managed at workspace level and attached to agents [server/pkg/db/queries/agent.sql:1-25]().
- They support built-in platform skill bundles and user-imported local skill sets.
- Skills are injected by the daemon execution environment for native runtime discovery [server/internal/daemon/execenv/runtime_config.go:1-167]().

For the full skills workflow and UI, see [Skills System](#5.4).

Sources: [server/pkg/db/queries/agent.sql:1-25](), [server/internal/daemon/execenv/runtime_config.go:1-167]()

---

## Chat Sessions with Agents

Multica supports interactive chat sessions with agents, enabling real-time conversational workflows.

- Chat sessions are created and managed by the backend chat handler, linking chat inputs to agent task execution [server/internal/handler/chat.go:1-50]().
- Frontend components provide session lifecycle, message list, and message autoscroll functionality.
- Chat task enqueue and execution are integrated into the main task lifecycle [server/internal/service/task.go:40-99]().

Details can be found in [Chat Sessions with Agents](#5.5).

Sources: [server/internal/handler/chat.go:1-50](), [server/internal/service/task.go:40-99]()

---

## Autopilots

Autopilots are scheduled or webhook-triggered automated agent runs that perform recurring or event-based workflows.

- Managed via `service.TaskService` enqueueing with autopilot context [server/internal/service/task.go:40-99]().
- Designed for automation use cases like issue triage or periodic reporting.
- Supports run history, CLI commands, and webhook rate limits.

See [Autopilots](#5.6) for details.

Sources: [server/internal/service/task.go:40-99]()

---

## Squads

Squads are collaborative team entities grouping agents and humans to coordinate on issues.

- Incorporate a Leader Agent role that manages squad briefings and member status.
- Squad comments trigger routing to member agents.
- Detailed user interfaces exist for squad management and evaluation outcomes.

For a full description, see [Squads](#5.7).

Sources: [server/internal/service/task.go:40-99]()

---

## Bridging Natural Language Space and Code Entity Space

The Agent System maps high-level natural language workflows and triggers to concrete code entities and process execution. The following diagrams illustrate these mappings between system names and precise code symbols.

### Diagram 1: Agent Task Flow and Backend Orchestration

```mermaid
graph LR
  NL["Natural Language Space"]
  NL -->|Trigger| TS["service.TaskService.EnqueueTaskForIssue"]
  TS -->|Insert task row| DB["db.AgentTaskQueue"]
  DB -->|Claim task| H["handler.Handler.ClaimAgentTask"]
  H -->|Task payload| D["daemon.Daemon"]
  D -->|Prepare environment| EE["execenv.Prepare"]

  subgraph BackendSpace ["Backend / Database Space"]
    TS
    DB
    H
  end
  subgraph DaemonSpace ["Daemon / Execution Space"]
    D
    EE
  end
```

This diagram shows the flow from user or system-triggered events in natural language space to agent task creation in the backend and subsequent claim and execution by the daemon in the agent runtime environment.

Sources: [server/internal/service/task.go:40-99](), [server/internal/handler/daemon.go:1-166](), [server/internal/daemon/daemon.go:1-38]()

---

### Diagram 2: Agent, Runtime, and Skill Configuration Architecture

```mermaid
graph TD
  Agent["db.Agent"]
  Runtime["db.AgentRuntime"]
  Skill["db.AgentSkill"]

  Agent -->|assigned to| Runtime
  Agent -->|binds| Skill
  Daemon["daemon.Daemon"] -->|injects skills via| ExecEnv["execenv.InjectRuntimeConfig"]
  ExecEnv -->|writes config files to| AgentProcess["Agent CLI Process"]

  subgraph DatabaseEntities ["Database Entities"]
    Agent
    Runtime
    Skill
  end
  subgraph DaemonEngine ["Daemon and Execution Engine"]
    Daemon
    ExecEnv
    AgentProcess
  end
```

This diagram illustrates how agents in the database associate with runtime hosts and skills, and how the daemon injects this configuration into the execution environment for agent processes to run with.

Sources: [server/pkg/db/generated/agent.sql.go:116-162](), [server/internal/handler/daemon.go:1-166](), [server/internal/daemon/daemon.go:1-38]()

---

## Summary

The Agent System integrates agent configuration, backend task orchestration, and runtime execution through a secure local or cloud daemon. It transforms natural language operational triggers into executable agent tasks with rich environments and skill injections, enabling AI-powered collaboration on software projects.

For implementation details, see the child pages:

- [Agent Configuration and Management UI](#5.1)
- [Daemon and Task Execution](#5.2)
- [Task Lifecycle and Agent Triggers](#5.3)
- [Skills System](#5.4)
- [Chat Sessions with Agents](#5.5)
- [Autopilots](#5.6)
- [Squads](#5.7)

Sources: [server/internal/service/task.go:40-99](), [server/internal/handler/daemon.go:1-166](), [server/internal/daemon/daemon.go:1-38]()

---

