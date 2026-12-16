<!-- source: DeepWiki mcp.deepwiki.com · repo MISP/MISP · page 6 Automation and Background Processing · fetched 2026-11-19 -->

# Automation and Background Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [INSTALL/setup/config.php](INSTALL/setup/config.php)
- [app/Console/Command/AdminShell.php](app/Console/Command/AdminShell.php)
- [app/Console/Command/StartWorkerShell.php](app/Console/Command/StartWorkerShell.php)
- [app/Console/Command/WorkerShell.php](app/Console/Command/WorkerShell.php)
- [app/Lib/Tools/BackgroundJobs/BackgroundJob.php](app/Lib/Tools/BackgroundJobs/BackgroundJob.php)
- [app/Lib/Tools/BackgroundJobs/Worker.php](app/Lib/Tools/BackgroundJobs/Worker.php)
- [app/Lib/Tools/BackgroundJobsTool.php](app/Lib/Tools/BackgroundJobsTool.php)
- [app/files/feed-metadata/defaults.json](app/files/feed-metadata/defaults.json)
- [app/files/feed-metadata/schema.json](app/files/feed-metadata/schema.json)
- [build/github-action-ci-apache](build/github-action-ci-apache)
- [debian/patches/Add-CakeResque-Config.patch](debian/patches/Add-CakeResque-Config.patch)
- [requirements-dev.txt](requirements-dev.txt)
- [requirements.txt](requirements.txt)
- [tests/build-test.sh](tests/build-test.sh)
- [tests/check_requirements.py](tests/check_requirements.py)
- [tests/curl_tests_GH.sh](tests/curl_tests_GH.sh)
- [tests/modify_config.php](tests/modify_config.php)
- [tests/testlive_comprehensive_local.py](tests/testlive_comprehensive_local.py)

</details>



MISP provides robust automation capabilities and background processing to handle resource-intensive tasks, execute scheduled operations, and automate threat intelligence workflows. This page covers the core components that enable automation in MISP: the background jobs system, workflow engine, and scheduled tasks.

For information about REST API automation, see [Data Sharing and Integration](#4).

## Background Jobs System

MISP uses a background jobs system to offload time-consuming operations from web requests, improving responsiveness and user experience. The system has evolved from legacy `CakeResque` implementations to a more integrated `SimpleBackgroundJobs` approach managed by the `BackgroundJobsTool`.

### Job Architecture

```mermaid
flowchart TD
    subgraph "Job Entry Points"
        UserAction["User Action (Controller)"]
        APICall["REST API (RestResponseComponent)"]
        CLI["Shell Command (AdminShell/ServerShell)"]
    end

    subgraph "Job Orchestration"
        BJT["BackgroundJobsTool"]
        Redis["Redis (Key-Value Store)"]
    end

    subgraph "Worker Layer"
        SW["StartWorkerShell"]
        WorkerObj["Worker Class"]
        JobObj["BackgroundJob Class"]
    end

    UserAction --> BJT
    APICall --> BJT
    CLI --> BJT

    BJT -->|"enqueue()"| Redis
    SW -->|"dequeue()"| Redis
    SW --> WorkerObj
    WorkerObj -->|"run()"| JobObj
    JobObj -->|"proc_open()"| CLI
```
Sources: [app/Lib/Tools/BackgroundJobsTool.php:39-162](), [app/Console/Command/StartWorkerShell.php:45-67](), [app/Lib/Tools/BackgroundJobs/BackgroundJob.php:71-90]()

The background jobs system consists of three main components:
1.  **Job Creation**: Managed via `BackgroundJobsTool::enqueue()`, which serializes command arguments and pushes them to Redis [app/Lib/Tools/BackgroundJobsTool.php:206-220]().
2.  **Job Queue**: Jobs are stored in Redis using a namespace (default: `background_jobs`) with unique UUIDs [app/Lib/Tools/BackgroundJobsTool.php:111-112]().
3.  **Worker Processes**: `StartWorkerShell` instances run as long-lived CLI processes, often managed by `Supervisor` [app/Lib/Tools/BackgroundJobsTool.php:13-38]().

### Job Types and Queues

MISP defines several specialized queues to ensure that critical tasks (like emails) are not delayed by heavy tasks (like cache generation).

| Queue Name | Constant | Purpose |
| :--- | :--- | :--- |
| `default` | `DEFAULT_QUEUE` | General-purpose tasks |
| `email` | `EMAIL_QUEUE` | Outbound notifications |
| `cache` | `CACHE_QUEUE` | Export and correlation caching |
| `prio` | `PRIO_QUEUE` | High-priority interactive tasks |
| `update` | `UPDATE_QUEUE` | Metadata and system updates |
| `scheduler` | `SCHEDULER_QUEUE` | Tasks triggered by the internal scheduler |

Sources: [app/Lib/Tools/BackgroundJobsTool.php:57-71]()

Jobs progress through the following lifecycle statuses:
-   **Waiting (1)**: Queued in Redis, awaiting a free worker [app/Lib/Tools/BackgroundJobs/BackgroundJob.php:8-8]().
-   **Running (2)**: Picked up by `StartWorkerShell` and executed via `proc_open` [app/Lib/Tools/BackgroundJobs/BackgroundJob.php:9-9]().
-   **Failed (3)**: The underlying shell command returned a non-zero exit code or threw an exception [app/Lib/Tools/BackgroundJobs/BackgroundJob.php:10-10]().
-   **Completed (4)**: Task finished successfully [app/Lib/Tools/BackgroundJobs/BackgroundJob.php:11-11]().

For more details on worker management and queue configuration, see [Background Jobs and CLI Tools](#6.3).

## Workflow Engine

The Workflow engine allows users to define logic-based automation triggered by system events (e.g., event creation, attribute saving).

### Workflow Execution Flow

```mermaid
flowchart LR
    subgraph "Trigger Event"
        T["Event/Attribute Trigger"]
    end

    subgraph "Execution"
        WM["Workflow Model"]
        WGT["WorkflowGraphTool"]
        WBM["WorkflowBaseModule"]
    end

    T -->|"executeWorkflowForTrigger()"| WM
    WM -->|"walkGraph()"| WGT
    WGT -->|"exec()"| WBM
```
Sources: [app/Lib/Tools/BackgroundJobsTool.php:77-84](), [app/Console/Command/AdminShell.php:20-43]()

Workflows are composed of:
-   **Triggers**: Hooks into the MISP lifecycle.
-   **Logic**: Conditionals (if/else) that evaluate data in the "Roaming Data" payload.
-   **Actions**: Operations such as tagging, sending to ZMQ, or calling external modules.

For details on building and executing these graphs, see [Workflows](#6.1).

## Correlation Engine

The correlation engine automatically links attributes across events based on shared values. It supports different modes to balance performance and security:
-   **Default**: Standard ACL-aware correlation.
-   **NoAcl**: Faster correlation for large datasets where strict ACL checks are deferred.
-   **OnDemand**: Correlations calculated only when requested in the UI.

The engine handles value normalization (e.g., domain defanging) and manages "over-correlation" for common values (like `8.8.8.8`) using `OverCorrelatingValue` and `CorrelationExclusion` rules.

For detailed implementation of the engine, see [Correlation Engine](#6.2).

## Command Line Interface (CLI)

MISP's CLI is the primary interface for system-level automation and background task execution.

### Core Admin Shells

| Shell | File Path | Primary Purpose |
| :--- | :--- | :--- |
| `AdminShell` | `app/Console/Command/AdminShell.php` | System maintenance, updates, and schema management. |
| `ServerShell` | `app/Console/Command/ServerShell.php` | Managing sync, push/pull operations, and server metadata. |
| `EventShell` | `app/Console/Command/EventShell.php` | Bulk event operations and caching. |
| `StartWorkerShell` | `app/Console/Command/StartWorkerShell.php` | The entry point for background job workers. |

Sources: [app/Console/Command/AdminShell.php:19-43](), [app/Console/Command/StartWorkerShell.php:7-16]()

### Common CLI Tasks
-   **Updates**: `cake Admin updateJSON` [app/Console/Command/AdminShell.php:48-50]().
-   **Database**: `cake Admin runDBScript [script]` [app/Console/Command/AdminShell.php:158-165]().
-   **Cleanup**: `cake Admin removeOrphanedCorrelations` [app/Console/Command/AdminShell.php:123-125]().

For a full list of commands and syntax, see [Command Line Interface](#6.4).

## Integration and External Processing

MISP facilitates integration with external automation tools via:
-   **ZeroMQ (ZMQ)**: Real-time publishing of MISP events to a message bus.
-   **PyMISP**: The official Python library used extensively in testing and external scripts [tests/testlive_comprehensive_local.py:16-18]().
-   **STIX/TAXII**: Automation of standardized threat intel exchange [tests/build-test.sh:14-32]().

Sources: [app/Console/Command/AdminShell.php:144-146](), [requirements.txt:6-10]()

---

