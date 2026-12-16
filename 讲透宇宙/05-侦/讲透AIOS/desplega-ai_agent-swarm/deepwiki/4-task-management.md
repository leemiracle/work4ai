<!-- source: DeepWiki mcp.deepwiki.com · repo desplega-ai/agent-swarm · page 4 Task Management · fetched 2026-11-16 -->

# Task Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/be/db.ts](src/be/db.ts)
- [src/be/migrations/103_schedule_target_type.sql](src/be/migrations/103_schedule_target_type.sql)
- [src/commands/runner.ts](src/commands/runner.ts)
- [src/http.ts](src/http.ts)
- [src/http/schedules.ts](src/http/schedules.ts)
- [src/http/tasks.ts](src/http/tasks.ts)
- [src/scheduler/index.ts](src/scheduler/index.ts)
- [src/scheduler/scheduler.test.ts](src/scheduler/scheduler.test.ts)
- [src/scheduler/scheduler.ts](src/scheduler/scheduler.ts)
- [src/server-user.ts](src/server-user.ts)
- [src/tests/model-control.test.ts](src/tests/model-control.test.ts)
- [src/tests/schedule-target-type.test.ts](src/tests/schedule-target-type.test.ts)
- [src/tests/workflow-agent-task.test.ts](src/tests/workflow-agent-task.test.ts)
- [src/tools/schedules/create-schedule.ts](src/tools/schedules/create-schedule.ts)
- [src/tools/schedules/update-schedule.ts](src/tools/schedules/update-schedule.ts)
- [src/tools/send-task.ts](src/tools/send-task.ts)
- [src/tools/task-action.ts](src/tools/task-action.ts)
- [src/types.ts](src/types.ts)
- [src/workflows/executors/agent-task.ts](src/workflows/executors/agent-task.ts)
- [ui/src/api/client.ts](ui/src/api/client.ts)
- [ui/src/api/types.ts](ui/src/api/types.ts)

</details>



## Purpose and Scope

This document provides a comprehensive overview of task management in the `agent-swarm` system. It explains how tasks are created, assigned, executed, and completed by agents in the swarm. Task management is the core orchestration mechanism that distributes work to agents and tracks execution progress.

For details on the data structures and database schema, see [Task Data Model](#4.1). For in-depth coverage of assignment strategies, see [Task Assignment Patterns](#4.2). For execution mechanics, see [Task Execution Flow](#4.3). For project-level organization, see [Epics and Project Management](#4.4).

## Overview

Tasks in `agent-swarm` are units of work that agents execute. The system implements a sophisticated task lifecycle with multiple assignment patterns optimized for different workflows. Tasks can originate from various sources (MCP tools, Slack messages, GitHub webhooks, REST API), progress through distinct status states, and be organized into hierarchical project structures called epics.

The task management system is designed to support:

- **Autonomous work distribution** - Agents poll for tasks and claim work from shared pools.
- **Negotiated assignment** - Lead agents offer tasks to workers who can accept or reject.
- **Direct assignment** - Tasks can be assigned immediately to specific agents.
- **Dependency management** - Tasks can depend on other tasks completing first.
- **Graceful interruption** - Tasks can be paused and resumed across container restarts.
- **Multi-source creation** - Tasks originate from tools, Slack, GitHub, or API calls.

Sources: [src/types.ts:162-200](), [src/be/db.ts:1784-1846](), [src/tools/send-task.ts:28-106]()

## Task Lifecycle

### Status States

Tasks transition through a set of well-defined states during their lifecycle:

| Status | Description | Visible To | Next States |
|--------|-------------|------------|-------------|
| `backlog` | Deferred for future work | Creators | `unassigned` |
| `unassigned` | Available in task pool | Lead agents | `offered`, `pending` |
| `offered` | Offered to agent, awaiting accept/reject | Offered agent | `reviewing`, `unassigned` |
| `reviewing` | Agent is deciding whether to accept | Offered agent | `pending`, `unassigned` |
| `pending` | Assigned and ready to execute | Assigned agent | `in_progress` |
| `in_progress` | Currently executing | Assigned agent | `completed`, `failed`, `paused`, `cancelled` |
| `paused` | Interrupted by graceful shutdown, can resume | Assigned agent | `in_progress` |
| `completed` | Successfully finished | All | Terminal state |
| `failed` | Execution failed | All | Terminal state |
| `cancelled` | Externally cancelled | All | Terminal state |
| `superseded` | Replaced by a follow-up "resume" task | All | Terminal state |

Sources: [src/types.ts:163-176](), [src/types.ts:193-195](), [ui/src/api/types.ts:3-14]()

### Task Lifecycle Diagram

```mermaid
stateDiagram-v2
    [*] --> backlog: "createTaskExtended(status=backlog)"
    [*] --> unassigned: "createTaskExtended()"
    [*] --> offered: "createTaskExtended(offeredTo)"
    [*] --> pending: "createTaskExtended(agentId)"
    
    backlog --> unassigned: "moveTaskFromBacklog()"
    
    unassigned --> offered: "Lead offers via send-task"
    unassigned --> pending: "claimTask()"
    
    offered --> reviewing: "claimOfferedTask()<br/>(atomic)"
    reviewing --> pending: "acceptTask()"
    reviewing --> unassigned: "rejectTask()<br/>or 30min timeout"
    
    pending --> in_progress: "startTask()"
    
    in_progress --> completed: "completeTask()"
    in_progress --> failed: "failTask()"
    in_progress --> cancelled: "cancelTask()"
    in_progress --> paused: "pauseTask()<br/>(shutdown)"
    
    paused --> in_progress: "resumeTask()"
    
    completed --> [*]
    failed --> [*]
    cancelled --> [*]
    superseded --> [*]
```

Sources: [src/be/db.ts:1784-1846](), [src/be/db.ts:1849-1874](), [src/be/db.ts:1906-1932](), [src/be/db.ts:1935-1965](), [src/types.ts:163-176]()

## Task Sources and Metadata

Tasks can be created from multiple external sources, each with source-specific metadata:

| Source | Created By | Source-Specific Fields |
|--------|------------|------------------------|
| `mcp` | Agent tools | `creatorAgentId` |
| `slack` | Slack integration | `slackChannelId`, `slackThreadTs`, `slackUserId` |
| `github` | GitHub webhooks | `vcsRepo`, `vcsEventType`, `vcsAuthor` |
| `api` | REST API | `requestedByUserId` |
| `workflow` | Workflow engine | `workflowRunId`, `workflowRunStepId` |

The `createTaskExtended()` function in `src/be/db.ts` accepts a comprehensive `CreateTaskOptions` interface that includes all source-specific fields, allowing tasks to maintain bidirectional integration context.

Sources: [src/types.ts:200-220](), [ui/src/api/types.ts:15-27](), [src/be/db.ts:1784-1846]()

## Assignment Patterns

The system supports three distinct assignment patterns, detailed in [Task Assignment Patterns](#4.2):

### 1. Pool-Based Claiming
Unassigned tasks are visible to lead agents. Workers can claim tasks atomically using `claimTask()`. The `task-action` tool allows workers to manually claim from the pool.
Sources: [src/be/db.ts:1849-1874](), [src/tools/task-action.ts:40-41]()

### 2. Offer-and-Acceptance
Lead agents offer tasks to specific workers via `send-task` with `offerMode: true`. Workers review and either `acceptTask()` or `rejectTask()`.
Sources: [src/tools/send-task.ts:34-37](), [src/be/db.ts:1906-1965]()

### 3. Direct Assignment
Tasks created with a specific `agentId` skip negotiation and go straight to `pending`.
Sources: [src/be/db.ts:1784-1846](), [src/tools/send-task.ts:29-32]()

## Task Polling and Distribution

Agents discover work through the polling API endpoint. The system bridges the "Natural Language Space" (instructions) to the "Code Entity Space" (database rows and tool calls) via the `AgentTask` entity.

### Polling Sequence Diagram

```mermaid
sequenceDiagram
    participant A as "Agent Runner (src/commands/runner.ts)"
    participant HTTP as "GET /api/poll (src/http/poll.ts)"
    participant DB as "Database (src/be/db.ts)"
    
    A->>HTTP: "Poll with X-Agent-ID header"
    HTTP->>DB: "transaction() - consistent reads"
    
    alt "Offered task available"
        DB->>DB: "getOfferedTasksForAgent()"
        DB->>DB: "claimOfferedTask() atomic"
        HTTP-->>A: "{ type: task_offered, task: AgentTask }"
    else "Pending task ready"
        DB->>DB: "hasCapacity() check"
        DB->>DB: "getPendingTaskForAgent()"
        DB->>DB: "checkDependencies()"
        DB->>DB: "startTask() → in_progress"
        HTTP-->>A: "{ type: task_assigned, task: AgentTask }"
    else "Lead: inbox messages"
        DB->>DB: "claimInboxMessages() atomic"
        HTTP-->>A: "{ type: slack_inbox_message }"
    else "Worker: pool tasks"
        DB->>DB: "getUnassignedTasksCount()"
        HTTP-->>A: "{ type: pool_tasks_available }"
    else "No work"
        HTTP-->>A: "{ trigger: null }"
    end
```

Sources: [src/be/db.ts:2120-2365](), [src/commands/runner.ts:199-250](), [src/http/tasks.ts:207-220]()

## Dependency Management

Tasks can declare dependencies via the `dependsOn` array. The `checkDependencies()` function verifies all dependency tasks are in terminal states (specifically `completed`) before allowing execution.

```typescript
// From src/be/db.ts
export function checkDependencies(taskId: string): {
  ready: boolean;
  blocking: string[];
  failed: string[];
}
```

Sources: [src/be/db.ts:2050-2089](), [src/tools/send-task.ts:44]()

## Graceful Shutdown and Task Pausing

The system supports graceful interruption of `in_progress` tasks:
1. Agent runner receives a shutdown signal.
2. Incomplete tasks are transitioned to `paused` via `pauseTask()`.
3. On restart, the runner calls `getPausedTasksForAgent()` and resumes via `resumeTask()`.

Sources: [src/be/db.ts:1494-1561](), [src/http/tasks.ts:18-20]()

## Model and Reasoning Control

Tasks support portable model selection via `modelTier` (`smol`, `regular`, `smart`, `ultra`) and reasoning effort levels (`off`, `low`, `medium`, `high`, `xhigh`). These are resolved at execution time based on the assignee's provider.

### Task Control Diagram

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Instruction"]
        Intent["'Use a smart model with high reasoning'"]
    end

    subgraph "Code Entity Space"
        T["AgentTask (src/types.ts)"]
        MT["ModelTier: 'smart'"]
        RE["ReasoningEffort: 'high'"]
        PA["ProviderAdapter (src/providers/index.ts)"]
        RM["resolveTaskModelSelection()"]
    end

    User --> Intent
    Intent --> T
    T --> MT
    T --> RE
    MT --> RM
    RM --> PA
    RE --> PA
```

Sources: [src/types.ts:12-26](), [src/types.ts:142-159](), [src/tools/send-task.ts:72-78]()

## REST API Endpoints

The system exposes a full suite of endpoints for task lifecycle management in `src/http/tasks.ts`.

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/api/tasks` | `GET` | List tasks with filters (`status`, `agentId`, `source`) |
| `/api/tasks` | `POST` | Create a new task |
| `/api/tasks/{id}` | `GET` | Get task details, logs, and attachments |
| `/api/tasks/{id}/progress` | `POST` | Update task progress text |
| `/api/tasks/{id}/finish` | `POST` | Mark task as `completed` or `failed` |
| `/api/tasks/{id}/cancel` | `POST` | Cancel a pending or in-progress task |
| `/api/paused-tasks` | `GET` | Get paused tasks for the authenticated agent |

Sources: [src/http/tasks.ts:46-220](), [ui/src/api/client.ts:180-234]()

---

