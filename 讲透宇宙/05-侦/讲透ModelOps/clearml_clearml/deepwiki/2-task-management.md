<!-- source: DeepWiki mcp.deepwiki.com · repo clearml/clearml · page 2 Task Management · fetched 2026-11-28 -->

# Task Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clearml/backend_api/utils.py](clearml/backend_api/utils.py)
- [clearml/backend_interface/model.py](clearml/backend_interface/model.py)
- [clearml/backend_interface/task/args.py](clearml/backend_interface/task/args.py)
- [clearml/backend_interface/task/development/stop_signal.py](clearml/backend_interface/task/development/stop_signal.py)
- [clearml/backend_interface/task/development/worker.py](clearml/backend_interface/task/development/worker.py)
- [clearml/backend_interface/task/models.py](clearml/backend_interface/task/models.py)
- [clearml/backend_interface/task/task.py](clearml/backend_interface/task/task.py)
- [clearml/binding/args.py](clearml/binding/args.py)
- [clearml/datasets/dataset.py](clearml/datasets/dataset.py)
- [clearml/model.py](clearml/model.py)
- [clearml/task.py](clearml/task.py)

</details>



The Task Management system is the cornerstone of ClearML's experiment tracking and orchestration capabilities. This page explains the core `Task` system, which serves as the central component for tracking, managing, and executing machine learning experiments.

## Overview

The `Task` class in ClearML represents an ML experiment or computational job. It captures metadata about the execution environment, code, parameters, and results, allowing for reproducibility, collaboration, and remote execution. In the codebase, `Task` (defined in `clearml/task.py`) inherits from the backend interface `_Task` (defined in `clearml/backend_interface/task/task.py`).

```mermaid
graph TD
    User["User Code"] --> Task["Task (clearml/task.py)"]
    
    Task -- "metrics, logs" --> Logger["Logger (clearml/logger.py)"]
    Task -- "stores models" --> Model["Model (clearml/model.py)"]
    Task -- "stores files" --> Artifacts["Artifacts (clearml/binding/artifacts.py)"]
    Task -- "configuration" --> TaskParameters["TaskParameters (clearml/task_parameters.py)"]
    
    Task --> BackendAPI["Session (clearml/backend_api/session/session.py)"]
    Task --> Reporter["Reporter (clearml/backend_interface/metrics.py)"]
    
    BackendAPI --> Server["ClearML Server"]
```

Sources: [clearml/task.py:152-192](), [clearml/backend_interface/task/task.py:82-110]()

## Task Lifecycle

Tasks follow a specific lifecycle from creation to completion, tracked via the `TaskStatusEnum`. For a deep dive into status transitions and exit hooks, see **[Task Lifecycle](#2.1)**.

```mermaid
stateDiagram-v2
    direction LR
    [*] --> Created: Task.init() / Task.create()
    Created --> Queued: Task.enqueue()
    Queued --> InProgress: DevWorker / Agent
    InProgress --> Completed: task.mark_completed()
    InProgress --> Failed: task.mark_failed()
    InProgress --> Stopped: task.close() / task.stop()
    
    Completed --> [*]
    Failed --> [*]
    Stopped --> [*]
```

Sources: [clearml/backend_interface/task/task.py:134-154](), [clearml/backend_interface/task/development/worker.py:151-176]()

## Creating Tasks

There are two primary methods for initializing the Task context:

### Task.init()
The standard method for experiment tracking. It creates a reproducible Task, captures the environment, and starts automatic logging. It may return an existing Task if the environment suggests a resume or retry.
Sources: [clearml/task.py:174-180]()

### Task.create()
A manual creation method that does not apply automatic logging or environment capture. It is primarily used for programmatic task generation where the current process is not the experiment itself.
Sources: [clearml/task.py:181-181]()

## Task Configuration

Tasks are configured through parameters, hyperparameter sections, and configuration objects. ClearML provides extensive bindings for common argument parsers and configuration frameworks. For details on Hydra, Click, or Fire integration, see **[Task Configuration](#2.2)**.

| Component | Code Entity | Role |
|-----------|-------------|------|
| **Arguments** | `_Arguments` | Handles `argparse` and `set_defaults` [clearml/backend_interface/task/args.py:25-74]() |
| **Hyperparams** | `HyperParams` | Manages dictionary-based parameters [clearml/backend_interface/task/hyperparams.py]() |
| **Frameworks** | `WeightsFileHandler` | Intercepts model saving/loading [clearml/task.py:96-96]() |

## Remote Execution

ClearML allows a Task to be defined locally and executed on a remote worker via `Task.execute_remotely()`. This process involves capturing the current `ScriptInfo` (VCS, diffs, and requirements). For details on how ClearML generates requirements and handles Jupyter notebooks, see **[Remote Execution](#2.3)**.

```mermaid
graph LR
    subgraph "Local Environment"
        T1["Task.init()"] --> SI["ScriptInfo (clearml/backend_interface/task/repo.py)"]
        SI --> Capture["Capture VCS/Diff/Pip"]
    end
    
    Capture --> Queue["Queues (clearml/backend_api/services/queues.py)"]
    
    subgraph "Remote Agent"
        Queue --> Agent["ClearML Agent"]
        Agent --> Restore["Restore Environment"]
        Restore --> Exec["Execute Script"]
    end
```

Sources: [clearml/backend_interface/task/repo.py:63-67](), [clearml/task.py:62-63]()

## Framework Integrations

ClearML's Task system automatically integrates with popular ML frameworks through monkey-patching and import hooks defined in `clearml/binding/`.

| Integration | Binding Class | File Path |
|-------------|---------------|-----------|
| **PyTorch** | `PatchPyTorchModelIO` | [clearml/binding/frameworks/pytorch_bind.py]() |
| **TensorFlow** | `TensorflowBinding` | [clearml/binding/frameworks/tensorflow_bind.py]() |
| **Scikit-Learn** | `PatchedJoblib` | [clearml/binding/joblib_bind.py]() |
| **Matplotlib** | `PatchedMatplotlib` | [clearml/binding/matplotlib_bind.py]() |

Sources: [clearml/task.py:82-95]()

## Task Interfaces and Entities

The `Task` object acts as a gateway to other core ClearML entities:

*   **Models**: Managed via `TaskModels`, which tracks `input` and `output` models associated with the Task. [clearml/backend_interface/task/models.py:45-61]()
*   **Artifacts**: Handled by the `Artifacts` class, allowing for uploading and downloading of diverse data types. [clearml/binding/artifacts.py:80-80]()
*   **Monitoring**: The `DevWorker` runs a background thread to send heartbeats (`PingRequest`) and check for stop signals from the server. [clearml/backend_interface/task/development/worker.py:15-44]()

```mermaid
graph TD
    Task["Task Class (clearml/task.py)"] 
    Task --> Models["TaskModels (clearml/backend_interface/task/models.py)"]
    Task --> Worker["DevWorker (clearml/backend_interface/task/development/worker.py)"]
    Task --> StopSig["TaskStopSignal (clearml/backend_interface/task/development/stop_signal.py)"]
    
    Models --> InputM["Input Model"]
    Models --> OutputM["Output Model"]
    
    Worker --> Ping["PingRequest (tasks.PingRequest)"]
    StopSig --> Status["_get_status() call"]
```

Sources: [clearml/backend_interface/task/models.py:45-61](), [clearml/backend_interface/task/development/worker.py:15-44](), [clearml/backend_interface/task/development/stop_signal.py:15-34]()

---

