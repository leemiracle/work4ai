<!-- source: DeepWiki mcp.deepwiki.com · repo inliver233/Ai-Novel · page 9 Task Center & Observability · fetched 2026-11-12 -->

# Task Center & Observability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/api/routes/auth.py
- backend/app/services/project_task_runtime_view_service.py
- backend/app/services/user_activity_service.py
- backend/tests/test_admin_user_stats.py
- frontend/src/pages/TaskCenterPage.tsx
- frontend/src/pages/WorldBookPage.tsx
- frontend/src/pages/taskCenter/ProjectTaskRuntimePanel.tsx
- frontend/src/pages/taskCenter/TaskCenterPageSections.tsx
- frontend/src/pages/taskCenter/taskCenterCopy.ts
- frontend/src/pages/taskCenter/taskCenterModels.ts
- frontend/src/pages/taskCenter/useTaskCenterPageState.ts
- frontend/src/pages/worldbook/WorldBookPageSections.tsx
- frontend/src/pages/worldbook/useWorldBookPageState.ts
- frontend/src/pages/worldbook/worldbookCopy.test.ts

</details>



The **Task Center** is the central diagnostic and monitoring hub for the Ai-Novel system. It provides real-time visibility into background operations, including memory updates, project-level batch jobs, and system health. It bridges the gap between high-level user actions (like "Generate 50 Chapters") and the underlying execution state.

## Overview of Observability Components

The system's observability is split into three primary layers:
1.  **System Health & Infrastructure**: Monitoring the task queue backends (RQ vs. Inline) and Redis connectivity [frontend/src/pages/taskCenter/TaskCenterPageSections.tsx:49-96]().
2.  **Task & Runtime Tracking**: Granular tracking of `ProjectTask` execution, including step-by-step timelines, checkpoints, and artifact links [frontend/src/pages/taskCenter/ProjectTaskRuntimePanel.tsx:14-67]().
3.  **User Activity & Analytics**: Admin-level insights into user engagement, generation usage, and online status [backend/app/services/user_activity_service.py:76-128]().

### Task Center Architecture

The `TaskCenterPage` organizes tasks into three distinct categories to simplify debugging:

| Category | Description | Source Entities |
| :--- | :--- | :--- |
| **Change Sets** | Proposals for updating the Story or Structured Memory. | `MemoryChangeSet` |
| **Memory Tasks** | Background jobs specifically for memory maintenance. | `MemoryTask` |
| **Project Tasks** | Long-running workflow tasks (Batch Gen, World Book Auto-Update). | `ProjectTask` |

**Sources:** [frontend/src/pages/TaskCenterPage.tsx:38-42](), [frontend/src/pages/taskCenter/taskCenterModels.ts:63-67]()

---

## Project Task Runtime & Monitoring

For long-running operations like batch chapter generation, the system maintains a `ProjectTaskRuntime` object. This provides a "flight recorder" view of the task's lifecycle, allowing users to inspect exactly where a process stalled or failed.

### Runtime Data Structure
The runtime object tracks four key dimensions of a task:
*   **Timeline**: A chronological log of events and state transitions [frontend/src/pages/taskCenter/taskCenterModels.ts:162-166]().
*   **Checkpoints**: Snapshots of progress (completed/failed/skipped counts) used for recovery [frontend/src/pages/taskCenter/taskCenterModels.ts:128-135]().
*   **Steps**: Granular status of individual sub-tasks (e.g., specific chapter numbers) [frontend/src/pages/taskCenter/taskCenterModels.ts:168-172]().
*   **Artifacts**: Links to generated outputs, such as `generation_run` records [frontend/src/pages/taskCenter/ProjectTaskRuntimePanel.tsx:160-165]().

### Interactive Controls
The `ProjectTaskRuntimePanel` provides administrative controls to manage active batch jobs:
*   **Pause/Resume**: Stop execution at the next checkpoint or resume from a paused state [frontend/src/pages/taskCenter/ProjectTaskRuntimePanel.tsx:81-102]().
*   **Retry/Skip**: Selectively handle failed batch items (chapters) without restarting the entire task [frontend/src/pages/taskCenter/ProjectTaskRuntimePanel.tsx:103-124]().
*   **Cancel**: Hard stop of the task and cleanup [frontend/src/pages/taskCenter/ProjectTaskRuntimePanel.tsx:125-135]().

For details on the data model and reconciliation logic, see **[Project Task Runtime & Monitoring](#9.1)**.

**Sources:** [frontend/src/pages/taskCenter/ProjectTaskRuntimePanel.tsx:1-165](), [frontend/src/pages/taskCenter/taskCenterModels.ts:128-172]()

---

## User Activity & Usage Statistics

The system tracks user engagement and resource consumption through a throttled activity service. This data is aggregated in the Admin Dashboard to provide a global view of system utilization.

### Activity Tracking Lifecycle
To prevent database bottlenecks, the `touch_user_activity` service utilizes an in-memory `_TOUCH_CACHE` [backend/app/services/user_activity_service.py:12-15](). Activity is only persisted to the `UserActivityStat` table if a minimum interval (default 30s) has passed since the last update [backend/app/services/user_activity_service.py:48-57]().

### System Observability Flow

The following diagram illustrates how user requests translate into observability data and task records.

Title: User Activity and Task Monitoring Flow
```mermaid
graph TD
    User["User Client"] -- "API Request" --> FastAPI["FastAPI App"]
    
    subgraph "Observability Tier"
        FastAPI -- "touch_user_activity()" --> Cache["_TOUCH_CACHE (In-Memory)"]
        Cache -- "Interval > 30s" --> DB_Stat["UserActivityStat (DB)"]
        FastAPI -- "bump_usage()" --> DB_Usage["UserUsageStat (DB)"]
    end
    
    subgraph "Task Execution Tier"
        FastAPI -- "Trigger Task" --> PT["ProjectTask (DB)"]
        PT -- "Runtime Updates" --> PTR["ProjectTaskRuntime (JSON)"]
        PTR -- "Artifacts" --> GR["GenerationRun (DB)"]
    end
    
    Admin["Admin Dashboard"] -- "Query Stats" --> DB_Stat
    Admin -- "Query Stats" --> DB_Usage
    TaskCenter["Task Center UI"] -- "Watch SSE/Poll" --> PTR
```

For details on the admin dashboard and usage aggregation, see **[User Activity & Usage Statistics](#9.2)**.

**Sources:** [backend/app/services/user_activity_service.py:60-128](), [backend/tests/test_admin_user_stats.py:133-159]()

---

## Observability in Specific Modules

### World Book Auto-Update Monitoring
The World Book system includes a dedicated observability section to track the status of its auto-update tasks. It displays the `kind`, `status`, and `request_id` of the latest maintenance task, with direct links to the Task Center for deep inspection [frontend/src/pages/worldbook/WorldBookPageSections.tsx:156-189]().

### Memory Change Set Auditing
Every change proposed to the story's structured memory is tracked as a `MemoryChangeSet`. The Task Center allows developers to view the `summary_md` and current status (`proposed`, `applied`, `failed`) of these changes to audit the AI's reasoning [frontend/src/pages/taskCenter/taskCenterModels.ts:3-13](), [frontend/src/pages/taskCenter/TaskCenterPageSections.tsx:144-185]().

**Sources:** [frontend/src/pages/worldbook/WorldBookPageSections.tsx:106-149](), [frontend/src/pages/taskCenter/TaskCenterPageSections.tsx:144-185]()

---

