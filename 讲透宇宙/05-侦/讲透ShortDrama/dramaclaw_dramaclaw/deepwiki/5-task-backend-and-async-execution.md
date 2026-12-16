<!-- source: DeepWiki mcp.deepwiki.com · repo dramaclaw/dramaclaw · page 5 Task Backend and Async Execution · fetched 2026-11-12 -->

# Task Backend and Async Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontend/src/__tests__/task-center/provider.test.tsx
- frontend/src/components/task-center/task-detail.tsx
- frontend/src/features/superchat/superchat-panel.tsx
- frontend/src/task-center/provider.tsx
- frontend/src/task-center/types.ts
- src/novelvideo/task_backend/run_core.py

</details>



DramaClaw utilizes an asynchronous task system to handle long-running AI operations such as script generation, image rendering, and video composition. The system supports multiple execution environments, ranging from a local in-process runner in the Community Edition (CE) to a distributed Celery-based architecture in the Enterprise Edition (EE).

## High-Level Task Lifecycle

When a user triggers an AI operation (e.g., clicking "Generate Sketch"), the system creates a task record in the database and schedules it for execution. The frontend monitors these tasks via Server-Sent Events (SSE) and updates the UI in real-time.

```mermaid
graph TD
    subgraph "Frontend Space"
        [UI_Action] --> |"POST /api/v1/projects/{id}/tasks"| [API_Endpoint]
        [TaskCenterProvider] --> |"SSE Subscribe"| [Stream_Client]
    end

    subgraph "Backend Space (run_core.py)"
        [API_Endpoint] --> [Task_Registry]
        [Task_Registry] --> [Runner_Execution]
        [Runner_Execution] --> |"Update Progress/Logs"| [Task_State]
        [Task_State] --> |"Broadcast"| [SSE_Stream]
    end

    [SSE_Stream] -.-> |"Event: task_updated"| [Stream_Client]
    [Stream_Client] --> |"Dispatch"| [EventBus]
    [EventBus] --> |"Invalidate Cache"| [React_Query]
```

**Sources:**
- [src/novelvideo/task_backend/run_core.py:1-61]() (Task resource mapping)
- [frontend/src/task-center/provider.tsx:174-204]() (Frontend provider and event handling)
- [frontend/src/task-center/types.ts:3-37]() (Task state definitions)

---

## 5.1 Task Backend Architecture
The backend architecture is centered around a **Runner Registry** pattern. Every long-running operation is registered as a "task type" (e.g., `script_writer`, `sketch_generation`) associated with a specific runner function.

### Key Components
*   **Execution Modes**: The system detects the environment via `ST_EDITION`. In CE, tasks run in-process using `asyncio`. In EE, they are dispatched to Celery workers.
*   **Cancellation Watch**: The backend continuously monitors for cancellation requests. If a user cancels a task in the UI, the backend raises a `TaskCancelled` exception to halt execution safely [[src/novelvideo/task_backend/run_core.py:17-17]()] .
*   **Billing & Credits**: Before execution, the system reserves credits via the `usage_meter`. Upon success, reservations are confirmed; on failure or cancellation, they are refunded [[src/novelvideo/task_backend/run_core.py:216-224]()] .

For internal implementation details, including the envelope/payload contract and concurrency limits, see [Task Backend Architecture](#5.1).

**Sources:**
- [src/novelvideo/task_backend/run_core.py:183-202]() (Metrics and billing context)
- [src/novelvideo/task_backend/registry.py:18-18]() (Task runner registry)

---

## 5.2 Task Center UI and SSE Streaming
The **Task Center** is the primary interface for monitoring background activity. It is accessible via the global keyboard shortcut `⌘J` [[frontend/src/task-center/provider.tsx:194-204]()] .

### Features
*   **SSE Streaming**: The `StreamClient` maintains a persistent connection to `/api/v1/tasks/events`, receiving real-time updates for all tasks in the current project.
*   **Automatic Cache Invalidation**: When a task moves to a `completed` status, the `TaskCenterProvider` automatically invalidates relevant React Query keys (e.g., `beats`, `characters`, `scripts`) to ensure the UI reflects the new data [[frontend/src/task-center/provider.tsx:47-158]()] .
*   **Task Detail & Logs**: Users can inspect specific tasks to view real-time logs, error messages, and technical metadata like `provider_task_id` or `celery_task_id` [[frontend/src/components/task-center/task-detail.tsx:161-170]()] .

For details on the frontend implementation and state management, see [Task Center UI and SSE Streaming](#5.2).

**Sources:**
- [frontend/src/task-center/provider.tsx:15-16]() (Stream client and store usage)
- [frontend/src/components/task-center/task-detail.tsx:136-185]() (Task detail view logic)
- [frontend/src/task-center/types.ts:41-45]() (Event types)

---

## Task Registry Reference (Partial)

The following table maps common task types to their resource categories used for billing and execution prioritization.

| Task Type | Resource Kind | Code Entity Reference |
| :--- | :--- | :--- |
| `script_writer` | `script` | `TASK_TYPES.SCRIPT_WRITER` |
| `sketch_generation` | `sketch` | `_PROJECT_TASK_RESOURCE_KINDS` |
| `audio_generation` | `tts` | `indextts2_audio_generation` |
| `single_video` | `video` | `freezone_video_gen` |

**Sources:**
- [src/novelvideo/task_backend/run_core.py:24-61]()
- [frontend/src/task-center/provider.tsx:55-56]()

---

