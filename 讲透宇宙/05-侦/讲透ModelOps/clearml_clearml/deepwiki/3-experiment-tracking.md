<!-- source: DeepWiki mcp.deepwiki.com · repo clearml/clearml · page 3 Experiment Tracking · fetched 2026-11-28 -->

# Experiment Tracking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clearml/automation/controller.py](clearml/automation/controller.py)
- [clearml/automation/job.py](clearml/automation/job.py)
- [clearml/backend_interface/logger.py](clearml/backend_interface/logger.py)
- [clearml/backend_interface/metrics/interface.py](clearml/backend_interface/metrics/interface.py)
- [clearml/backend_interface/metrics/reporter.py](clearml/backend_interface/metrics/reporter.py)
- [clearml/backend_interface/task/log.py](clearml/backend_interface/task/log.py)
- [clearml/backend_interface/task/populate.py](clearml/backend_interface/task/populate.py)
- [clearml/binding/artifacts.py](clearml/binding/artifacts.py)
- [clearml/logger.py](clearml/logger.py)
- [clearml/storage/hashing.py](clearml/storage/hashing.py)
- [clearml/utilities/hashing.py](clearml/utilities/hashing.py)
- [clearml/utilities/plotly_reporter.py](clearml/utilities/plotly_reporter.py)
- [clearml/utilities/process/mp.py](clearml/utilities/process/mp.py)

</details>



Experiment Tracking in ClearML provides comprehensive capabilities for monitoring, managing, and visualizing machine learning experiments. This component allows you to log metrics, store artifacts, track model changes, and compare experiment results. For managing Task workflows and automation, see [Task Management](#2) and [Automation and Orchestration](#6).

## Core Components and Architecture

Experiment tracking in ClearML revolves around several key components that work together to capture experiment data. The `Task` object acts as the central coordinator, delegating specific tracking responsibilities to the `Logger` for metrics and the `Artifacts` system for data files.

```mermaid
graph TD
    subgraph "ClearML Experiment Tracking System"
        Task["Task (clearml.task:Task)"] --> Logger["Logger (clearml.logger:Logger)"]
        Task --> Artifacts["Artifacts (clearml.binding.artifacts:Artifact)"]
        
        Logger --> BRS["BackgroundReportService (clearml.backend_interface.metrics.reporter)"]
        Logger --> BLS["BackgroundLogService (clearml.backend_interface.task.log)"]
        
        BRS --> MetricsAPI["Metrics API (clearml.backend_interface.metrics.interface:Metrics)"]
        BLS --> EventsAPI["Events API"]
        
        MetricsAPI --> Server["ClearML Server"]
        Artifacts --> Storage["StorageHelper (clearml.storage.helper)"]
        Storage --> Cloud["Cloud Storage (S3/GCS/Azure/Local)"]
    end
    
    UserCode["User Code"] --> Task
```

Sources:
- [clearml/task.py:149-197]()
- [clearml/logger.py:42-106]()
- [clearml/binding/artifacts.py:108-203]()
- [clearml/backend_interface/metrics/reporter.py:64-96]()

## Task Initialization

The `Task` is the fundamental unit for experiment tracking. When you initialize a Task via `Task.init()`, ClearML creates a record in the backend and begins capturing the environment.

The initialization process involves:
- **Environment Capture**: Detecting Git repository info or local script paths via `ScriptInfo` [clearml/backend_interface/task/repo.py]().
- **Dependency Tracking**: Identifying installed Python packages.
- **Configuration Binding**: Connecting `argparse`, `Click`, or `Hydra` parameters to the Task [clearml/backend_interface/task/populate.py:63-107]().

For details on the Task lifecycle and configuration, see [Task Lifecycle](#2.1) and [Task Configuration](#2.2).

Sources:
- [clearml/task.py:278-497]()
- [clearml/backend_interface/task/populate.py:20-61]()

## Logging Metrics and Results

The `Logger` class is the primary interface for explicit reporting of metrics, plots, and text logs. It uses a background architecture to ensure that logging does not block the main execution thread.

- **Metrics Batching**: Metrics are queued in `BackgroundReportService` [clearml/backend_interface/metrics/reporter.py:64-96]() and sent in batches to minimize API overhead.
- **Stream Redirection**: ClearML patches `sys.stdout` and `sys.stderr` using `StdStreamPatch` [clearml/backend_interface/logger.py:11-48]() to automatically capture console output.
- **Visualizations**: Supports complex types like Plotly charts, confusion matrices, and 2D/3D scatter plots via the `plotly_reporter` utility [clearml/utilities/plotly_reporter.py:109-176]().

For detailed information on the Logger API and background services, see [Logging](#3.1).

Sources:
- [clearml/logger.py:42-106]()
- [clearml/backend_interface/metrics/reporter.py:172-200]()
- [clearml/backend_interface/logger.py:11-48]()

## Artifacts Management

Artifacts represent the data inputs and outputs of an experiment. The `Artifact` class [clearml/binding/artifacts.py:108-203]() manages the serialization and transfer of these objects.

- **Serialization**: Automatic support for `pandas.DataFrame`, `numpy.ndarray`, and `PIL.Image`.
- **Integrity**: Files are hashed using SHA-256 [clearml/storage/hashing.py:17-63]() to ensure data integrity during upload and download.
- **Storage Abstraction**: Uses the `StorageHelper` to interact with various backends like S3, GS, or Azure.

For details on artifact serialization, hashing, and the data-audit-table, see [Artifacts Management](#3.2).

Sources:
- [clearml/binding/artifacts.py:108-203]()
- [clearml/binding/artifacts.py:204-222]()
- [clearml/storage/hashing.py:17-63]()

## Resource Monitoring

ClearML includes a `ResourceMonitor` [clearml/utilities/resource_monitor.py]() that runs in a background thread to track system utilization.

- **Metrics Tracked**: CPU usage, GPU utilization (via `pynvml` or `pyrsmi`), memory consumption, and disk I/O.
- **Reporting**: Statistics are reported as scalar metrics under the "machine" title, allowing users to correlate resource spikes with model performance.

For details on GPU stat collection and monitoring intervals, see [Resource Monitoring](#3.3).

Sources:
- [clearml/task.py:460-464]()
- [clearml/backend_interface/metrics/reporter.py:50-54]()

## Experiment Tracking Flow

The following diagram bridges the high-level logging concepts to the internal SDK classes that handle the data pipeline.

```mermaid
sequenceDiagram
    participant UC as User Code
    participant L as Logger (clearml.logger)
    participant BRS as BackgroundReportService (clearml.backend_interface.metrics.reporter)
    participant M as Metrics (clearml.backend_interface.metrics.interface)
    participant S as Backend Server

    UC->>L: report_scalar(title, series, value)
    L->>BRS: add_event(ScalarEvent)
    Note over BRS: Events queued in ForkQueue
    BRS->>M: write_events(event_list)
    M->>S: API: events.add_batch
```

Sources:
- [clearml/logger.py:157-188]()
- [clearml/backend_interface/metrics/reporter.py:172-200]()
- [clearml/backend_interface/metrics/interface.py:85-121]()

---

