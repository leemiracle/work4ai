<!-- source: DeepWiki mcp.deepwiki.com · repo Drakkar-Software/OctoBot · page 11 OctoBot Node (Distributed Mode) · fetched 2026-11-12 -->

# OctoBot Node (Distributed Mode)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/content/developers/packages/node.md](docs/content/developers/packages/node.md)
- [packages/node/octobot_node/constants.py](packages/node/octobot_node/constants.py)
- [packages/node/octobot_node/scheduler/__init__.py](packages/node/octobot_node/scheduler/__init__.py)
- [packages/node/octobot_node/scheduler/scheduler.py](packages/node/octobot_node/scheduler/scheduler.py)
- [packages/node/octobot_node/scheduler/schedules.py](packages/node/octobot_node/scheduler/schedules.py)
- [packages/node/octobot_node/scheduler/workflows/dbos_cleanup_workflow.py](packages/node/octobot_node/scheduler/workflows/dbos_cleanup_workflow.py)
- [packages/node/octobot_node/scheduler/workflows_retention.py](packages/node/octobot_node/scheduler/workflows_retention.py)
- [packages/node/octobot_node/scheduler/workflows_version_migration.py](packages/node/octobot_node/scheduler/workflows_version_migration.py)
- [packages/node/tests/functional_tests/test_schedule_startup_backfill_workflow.py](packages/node/tests/functional_tests/test_schedule_startup_backfill_workflow.py)
- [packages/node/tests/scheduler/test_scheduler.py](packages/node/tests/scheduler/test_scheduler.py)
- [packages/node/tests/scheduler/test_schedules.py](packages/node/tests/scheduler/test_schedules.py)
- [packages/node/tests/scheduler/test_shutdown.py](packages/node/tests/scheduler/test_shutdown.py)
- [packages/node/tests/scheduler/test_workflows_retention.py](packages/node/tests/scheduler/test_workflows_retention.py)
- [packages/node/tests/scheduler/test_workflows_version_migration.py](packages/node/tests/scheduler/test_workflows_version_migration.py)
- [packages/node/tests/scheduler/workflows/test_dbos_cleanup_workflow.py](packages/node/tests/scheduler/workflows/test_dbos_cleanup_workflow.py)
- [packages/tentacles/Services/Interfaces/node_web_interface/src/components/Tasks/ExportResultsContent.tsx](packages/tentacles/Services/Interfaces/node_web_interface/src/components/Tasks/ExportResultsContent.tsx)
- [packages/tentacles/Services/Interfaces/node_web_interface/src/lib/__tests__/client-encryption.test.ts](packages/tentacles/Services/Interfaces/node_web_interface/src/lib/__tests__/client-encryption.test.ts)
- [packages/tentacles/Services/Interfaces/node_web_interface/src/lib/client-encryption.ts](packages/tentacles/Services/Interfaces/node_web_interface/src/lib/client-encryption.ts)
- [packages/tentacles/Services/Interfaces/node_web_interface/src/lib/device-key.ts](packages/tentacles/Services/Interfaces/node_web_interface/src/lib/device-key.ts)

</details>



The OctoBot Node is a distributed execution layer designed to run OctoBot instances across multiple environments. It moves away from the monolithic runtime to a scalable architecture where tasks (like strategy execution or order placement) are decoupled from the management interface. This system allows OctoBot to operate in a high-availability environment using a master/consumer model.

## System Architecture

OctoBot Node operates using two primary roles: **Master** and **Consumer**. These roles coordinate via a shared database backend (PostgreSQL or SQLite) and a durable workflow engine based on DBOS.

### Node Role Interaction Diagram

The following diagram illustrates the relationship between the Node roles and the underlying code entities:

```mermaid
graph TD
    subgraph "Master Node"
        [FastAPI_App] --> |"octobot_node.scheduler.api"| [Scheduler_API]
        [Scheduler_API] --> |"trigger_task()"| [Scheduler_Instance]
    end

    subgraph "Shared Backend"
        [Scheduler_Instance] --> |"DBOS Persistence"| [PostgreSQL_SQLite]
        [PostgreSQL_SQLite] <--> ["octobot_node.enums.SchedulerQueues.AUTOMATION_WORKFLOW_QUEUE"]
        [PostgreSQL_SQLite] <--> ["octobot_node.enums.SchedulerQueues.USER_ACTION_QUEUE"]
        [PostgreSQL_SQLite] <--> ["octobot_node.enums.SchedulerQueues.DBOS_CLEANUP_QUEUE"]
    end

    subgraph "Consumer Node(s)"
        [Worker_Thread] --> |"Polls"| ["octobot_node.enums.SchedulerQueues.AUTOMATION_WORKFLOW_QUEUE"]
        [Worker_Thread] --> |"Executes"| [AutomationWorkflow]
        [AutomationWorkflow] --> |"Uses"| [OctoBotActionsJob]
    end

    style [PostgreSQL_SQLite] stroke-dasharray: 5 5
```
Sources: [packages/node/octobot_node/scheduler/scheduler.py:89-105](), [packages/node/octobot_node/scheduler/scheduler.py:154-161](), [packages/node/octobot_node/enums.py:22-25](), [docs/content/developers/packages/node.md:15-16]()

### Key Components

| Component | Code Entity | Responsibility |
| :--- | :--- | :--- |
| **Scheduler** | `Scheduler` [packages/node/octobot_node/scheduler/scheduler.py:64]() | Manages the `dbos.DBOS` instance, creates task queues, and handles lifecycle. |
| **Workflow Engine** | `dbos.DBOS` [packages/node/octobot_node/scheduler/scheduler.py:89]() | Provides durable execution, ensuring tasks resume if a node fails. |
| **Automation Workflow** | `AutomationWorkflow` [packages/node/octobot_node/scheduler/workflows/automation_workflow.py:66]() | The logic for executing specific OctoBot actions (e.g., `execute_automation`). |
| **Cleanup Workflow** | `DbosCleanupWorkflow` [packages/node/octobot_node/scheduler/workflows/dbos_cleanup_workflow.py:33]() | Daily maintenance task to purge outdated workflow history and vacuum the database. |
| **API Interface** | `octobot_node.scheduler.api` [packages/node/octobot_node/scheduler/api.py:35]() | Provides status, metrics, and task management functions for the node. |
| **Flow Client** | `OctoBotActionsJob` [packages/node/octobot_node/scheduler/octobot_flow_client.py:112]() | Bridges the scheduler to the `octobot_flow` DAG execution engine. |

## Distributed Operations

OctoBot Node leverages **DBOS** (Durable Binding Operating System) to manage task state and execution. This allows for reliable distributed processing where a task can be enqueued by a Master and picked up by any available Consumer.

### Task Execution Workflow

When a task is triggered, it follows a specific path through the scheduler and workers:

**Task Lifecycle Diagram**
```mermaid
sequenceDiagram
    participant API as "tentacles.Services.Interfaces.node_api_interface.api.routes.tasks"
    participant Tasks as "octobot_node.scheduler.tasks"
    participant Queue as "AUTOMATION_WORKFLOW_QUEUE"
    participant Worker as "AutomationWorkflow"
    participant Context as "task_context.encrypted_task"
    participant Job as "OctoBotActionsJob"

    API->>Tasks: trigger_task(task)
    Tasks->>Queue: enqueue_async(execute_automation)
    Note over Queue: Task persisted in DB
    Queue-->>Worker: Dispatch Task
    Worker->>Context: Decrypt task.content
    Worker->>Worker: execute_iteration()
    Worker->>Job: run()
    Job-->>Worker: iteration_result
    Worker->>Queue: Mark SUCCESS/ERROR
```
Sources: [packages/node/octobot_node/scheduler/scheduler.py:155](), [packages/node/octobot_node/scheduler/task_context.py:30-51](), [docs/content/developers/packages/node.md:17-21]()

### Master vs. Consumer Mode
*   **Master Mode**: Enabled via the `IS_MASTER_MODE` setting. It schedules tasks and provides the management API. [packages/node/octobot_node/scheduler/scheduler.py:128](), [docs/content/developers/packages/node.md:15-16]().
*   **Consumer Mode**: Enabled by setting `CONSUMER_ONLY`. Consumers poll the queues and execute the actual trading logic. [packages/node/octobot_node/scheduler/scheduler.py:129](), [packages/node/octobot_node/scheduler/workflows_retention.py:48-49]().

For details on how tasks are managed and coordinated, see [Node Scheduler & Task Management](#11.1).

## Configuration and Deployment

The node is configured primarily through environment variables and a `.env` file via the `Settings` class. It supports different database backends:
*   **SQLite**: Default for local development (`tasks.db`). [packages/node/octobot_node/scheduler/scheduler.py:97-105]().
*   **PostgreSQL**: Recommended for production distributed modes to allow multiple nodes to share state. [packages/node/octobot_node/scheduler/scheduler.py:84-94]().

### Security and Encryption
Tasks often contain sensitive credentials. The node includes a hybrid RSA/AES-GCM/ECDSA encryption layer.
*   **Server Keys**: The server uses `TASKS_SERVER_RSA_PRIVATE_KEY` for decryption and `TASKS_SERVER_ECDSA_PRIVATE_KEY` for signing results. [packages/node/octobot_node/constants.py:54-57](), [docs/content/developers/packages/node.md:43-49]().
*   **Context Management**: The `encrypted_task` context manager transparently handles decryption and signature verification during execution. [packages/node/octobot_node/scheduler/task_context.py:30-51](), [docs/content/developers/packages/node.md:65-68]().

For details on environment variables and deployment strategies, see [Node Configuration & Deployment](#11.2).

## Node API Service

The Node provides a comprehensive REST API and WebSocket interface for monitoring and control.
*   **Status & Metrics**: The API provides endpoints to check node health, backend type, and task counts. [packages/node/octobot_node/scheduler/api.py:35-116]().
*   **Web UI**: A React-based interface allows users to manage OctoBots (tasks) and their executions, including exporting results. [packages/tentacles/Services/Interfaces/node_web_interface/src/components/Tasks/ExportResultsContent.tsx:149-152]().
*   **Workflow Monitoring**: The scheduler provides methods to list pending and completed workflows, including per-workflow log isolation under `logs/automations/`. [packages/node/octobot_node/scheduler/scheduler.py:109-115](), [packages/node/octobot_node/scheduler/scheduler.py:167-185]().
*   **Maintenance**: A `DbosCleanupWorkflow` runs daily to remove terminal workflows older than the retention period (default 2 days) and vacuum the system database. [packages/node/octobot_node/scheduler/workflows_retention.py:32-34](), [packages/node/octobot_node/scheduler/workflows/dbos_cleanup_workflow.py:27-30]().

Sources: [packages/node/octobot_node/scheduler/scheduler.py:64-156](), [packages/node/octobot_node/scheduler/api.py:35-185](), [packages/node/octobot_node/scheduler/workflows_retention.py:157-193](), [docs/content/developers/packages/node.md:39-68]()

---

