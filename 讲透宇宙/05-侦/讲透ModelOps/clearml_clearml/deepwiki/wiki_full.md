# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [clearml/__init__.py](clearml/__init__.py)
- [clearml/backend_api/__init__.py](clearml/backend_api/__init__.py)
- [clearml/backend_api/session/__init__.py](clearml/backend_api/session/__init__.py)
- [clearml/backend_interface/datasets/hyper_dataset.py](clearml/backend_interface/datasets/hyper_dataset.py)
- [clearml/cli/debug/__init__.py](clearml/cli/debug/__init__.py)
- [clearml/cli/debug/__main__.py](clearml/cli/debug/__main__.py)
- [clearml/hyperdatasets/core.py](clearml/hyperdatasets/core.py)
- [clearml/hyperdatasets/management.py](clearml/hyperdatasets/management.py)
- [clearml/py.typed](clearml/py.typed)
- [clearml/storage/__init__.py](clearml/storage/__init__.py)
- [clearml/version.py](clearml/version.py)
- [docs/clearml-task.md](docs/clearml-task.md)
- [docs/datasets.md](docs/datasets.md)
- [docs/logger.md](docs/logger.md)
- [docs/webapp_screenshots.gif](docs/webapp_screenshots.gif)
- [setup.py](setup.py)

</details>



ClearML is an open-source MLOps platform designed to streamline machine learning workflows through experiment tracking, automation, and orchestration. This document provides a technical overview of the ClearML codebase, its architecture, and core components.

## What is ClearML?

ClearML is an auto-magical suite of tools that helps data scientists, ML engineers, and DevOps teams track, manage, orchestrate, and automate their ML workflows. It combines experiment management, MLOps/LLMOps capabilities, data management, and model serving into a unified platform [README.md:7-37]().

The platform operates with minimal code changes to existing ML projects - typically requiring just 2 lines of code to begin tracking experiments [README.md:101-102]().

```python
from clearml import Task
task = Task.init(project_name='examples', task_name='hello world')
```

Sources: [README.md:98-151](), [clearml/__init__.py:3-27]()

## Key Components

ClearML consists of several integrated modules:

1.  **Experiment Manager** - Automatically logs experiments including code, parameters, outputs, and resources [README.md:23]().
2.  **MLOps / LLMOps** - Orchestration, Automation & Pipelines solution for jobs on Kubernetes, Cloud, or bare-metal [README.md:24]().
3.  **Data-Management** - Fully differentiable data management & version control solution on top of object-storage [README.md:25]().
4.  **Model-Serving** - Scalable model serving solution with optimized GPU support [README.md:27-30]().
5.  **Reports** - Creation of rich MarkDown documents with embeddable content [README.md:31]().

Sources: [README.md:19-37](), [setup.py:42-45]()

## ClearML Architecture

The following diagram shows the high-level architecture of ClearML and how its components interact:

```mermaid
graph TD
    subgraph "Client Side"
        UserCode["User Code"]
        CMLPackage["clearml SDK"]
        UserCode --> CMLPackage
    end

    subgraph "Server Side"
        CMLServer["ClearML Server"]
        FileServer["File Server (S3/GS/Azure)"]
        Database[(Database)]
        CMLServer --- FileServer
        CMLServer --- Database
    end

    subgraph "Execution Environment"
        CMLAgent["clearml-agent"]
        Worker1["Worker 1"]
        WorkerN["Worker N"]
        CMLAgent --> Worker1
        CMLAgent --> WorkerN
    end

    CMLPackage <--> CMLServer
    CMLServer <--> CMLAgent
```

The architecture consists of three main components:
*   **SDK**: The `clearml` Python package integrated into user code [clearml/__init__.py:1-53]().
*   **Server**: The backend service (self-hosted or managed) for storing metadata [README.md:36]().
*   **Agent**: The execution service that runs tasks on remote resources [README.md:56-60]().

For details, see [Key Concepts](#1.2).

Sources: [README.md:19-68](), [clearml/__init__.py:1-53]()

## Core System Components and Data Flow

This diagram illustrates how data flows through the ClearML system, associating high-level actions with code entities:

```mermaid
flowchart TD
    subgraph "User Environment"
        Task["Task Class"]
        Logger["Logger Class"]
        Model["OutputModel / InputModel"]
        Dataset["Dataset / HyperDataset"]
        
        Task -->|"get_logger()"| Logger
        Task -->|"connect()"| Model
        Dataset -->|"add_files()"| Task
    end
    
    subgraph "Backend Interface"
        Session["Session"]
        API["backend_api.services"]
        
        Task -->|"send_request"| Session
        Session --> API
    end
    
    subgraph "Storage Management"
        StorageManager["StorageManager"]
        StorageHelper["StorageHelper"]
        
        Model -->|"upload_model"| StorageManager
        Dataset -->|"upload"| StorageManager
        StorageManager --> StorageHelper
    end

    API -->|"metadata"| DB[(Backend DB)]
    StorageHelper -->|"blobs"| Cloud[(S3/GS/Azure)]
```

Sources: [clearml/__init__.py:3-18](), [clearml/storage/manager.py:13-13](), [clearml/backend_api/session/__init__.py:9-9](), [clearml/hyperdatasets/core.py:26-26]()

## Framework Integration

ClearML automatically integrates with popular ML frameworks by patching their functionality to track experiments. Supported frameworks include PyTorch, TensorFlow, Keras, XGBoost, and Scikit-Learn [README.md:121-125]().

Sources: [README.md:120-125]()

## Installation and Setup

ClearML is installed via `pip` and requires configuration of API credentials to connect to the server.

```bash
pip install clearml
```

For details, see [Installation and Setup](#1.1).

Sources: [setup.py:41-94](), [README.md:136-145]()

## CLI Tools

ClearML includes several command-line interface tools defined as entry points in `setup.py`:

| CLI Tool | Purpose | Source |
|----------|---------|--------|
| `clearml-init` | Configuration wizard for environment setup | [clearml/cli/config/__main__.py]() |
| `clearml-data` | CLI for versioned dataset management | [clearml/cli/data/__main__.py]() |
| `clearml-task` | Remote execution of scripts without code changes | [clearml/cli/task/__main__.py]() |
| `clearml-param-search` | Hyperparameter optimization CLI | [clearml/cli/hpo/__main__.py]() |
| `clearml-debug` | Debugging configuration and connectivity | [clearml/cli/debug/__main__.py]() |

Sources: [setup.py:106-114]()

## HyperDatasets

For advanced data management, ClearML provides the `HyperDataset` system, allowing for frame-level annotations and complex data views [clearml/hyperdatasets/core.py:26-157]().

Sources: [clearml/hyperdatasets/core.py:26-157](), [clearml/backend_interface/datasets/hyper_dataset.py:12-180]()

## Licensing

ClearML is open-source software distributed under the Apache License 2.0 [LICENSE:1-201]().

Sources: [LICENSE:1-201](), [README.md:10]()

## Related Documentation

- For setup instructions, see [Installation and Setup](#1.1).
- For core terminology, see [Key Concepts](#1.2).
- For experiment tracking details, see [Experiment Tracking](#3).
- For dataset versioning, see [Storage System](#4).
- For workflow automation, see [Automation and Orchestration](#6).

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.flake8](.flake8)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [LICENSE](LICENSE)
- [clearml/backend_api/config/default/api.conf](clearml/backend_api/config/default/api.conf)
- [clearml/backend_api/session/defs.py](clearml/backend_api/session/defs.py)
- [clearml/backend_api/session/session.py](clearml/backend_api/session/session.py)
- [clearml/backend_config/bucket_config.py](clearml/backend_config/bucket_config.py)
- [clearml/backend_config/config.py](clearml/backend_config/config.py)
- [clearml/backend_config/environment.py](clearml/backend_config/environment.py)
- [clearml/backend_config/utils.py](clearml/backend_config/utils.py)
- [clearml/backend_interface/setupuploadmixin.py](clearml/backend_interface/setupuploadmixin.py)
- [clearml/cli/debug/__init__.py](clearml/cli/debug/__init__.py)
- [clearml/cli/debug/__main__.py](clearml/cli/debug/__main__.py)
- [clearml/config/default/sdk.conf](clearml/config/default/sdk.conf)
- [clearml/debugging/timer.py](clearml/debugging/timer.py)
- [clearml/py.typed](clearml/py.typed)
- [docs/clearml.conf](docs/clearml.conf)
- [docs/trains.conf](docs/trains.conf)
- [lint-requirements.txt](lint-requirements.txt)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This document provides detailed technical instructions for installing and configuring ClearML. It covers system requirements, the internal configuration system, credential management, and environment variables used by the SDK to communicate with the ClearML backend.

## System Requirements

ClearML supports a wide range of Python environments and operating systems. The SDK is designed to be cross-platform, with specific logic for handling pathing and environment differences.

| Requirement | Details |
|-------------|---------|
| Python Version | 3.6, 3.7, 3.8, 3.9, 3.10, 3.11, 3.12, 3.13, 3.14 |
| Operating Systems | Linux, macOS, Windows |
| Core Dependencies | `requests`, `pyjwt`, `pyhocon`, `pathlib2`, `six`, `numpy` |

Sources: [setup.py:64-72](), [requirements.txt:1-20]()

## Installation Methods

### Installing with pip

The standard installation provides the core SDK. Additional storage backends or specialized features (like the HTTP router) require extra dependencies.

```bash
# Core installation
pip install clearml

# Extended installation for storage backends
pip install "clearml[s3]"      # Amazon S3 (boto3)
pip install "clearml[azure]"   # Azure Blob Storage
pip install "clearml[gs]"      # Google Cloud Storage
pip install "clearml[router]"  # FastAPI/Uvicorn for routing
```

Sources: [setup.py:78-94]()

## Configuration System

ClearML uses a hierarchical configuration system based on the HOCON (Human-Optimized Config Object Notation) format, implemented via the `pyhocon` library.

### Configuration Discovery Logic
The `Config` class in `clearml/backend_config/config.py` manages the loading and merging of configuration files. It follows a specific precedence order:
1.  **Default Configs**: Shipped with the package (e.g., `sdk.conf`, `api.conf`).
2.  **Environment Config Paths**: Defined by `CLEARML_CONFIG_FILE` or `TRAINS_CONFIG_FILE` environment variables.
3.  **Local Paths**: Standard locations like `~/clearml.conf` or `C:\Users\<user>\clearml.conf`.
4.  **Overrides**: Programmatic overrides passed during initialization.

### Entity Relationship: Configuration Loading
The following diagram illustrates how the `Config` class and `Session` interact to resolve settings.

```mermaid
graph TD
    subgraph "Config Discovery [clearml/backend_config/config.py]"
        C["Config Class"]
        LP["LOCAL_CONFIG_FILES"]
        EV["ENV_CONFIG_PATH_OVERRIDE_VAR"]
        C -- "1. Loads" --> LP
        C -- "2. Checks" --> EV
    end

    subgraph "Session Initialization [clearml/backend_api/session/session.py]"
        S["Session"]
        CW["ConfigWrapper"]
        S -- "Calls" --> CW
        CW -- "Initializes" --> C
        S -- "Reads" --> API_H["api.api_server"]
        S -- "Reads" --> CRED["api.credentials"]
    end

    LP --- F1["~/clearml.conf"]
    EV --- F2["CLEARML_CONFIG_FILE"]
```
Sources: [clearml/backend_config/config.py:59-181](), [clearml/backend_api/session/session.py:141-177](), [clearml/backend_config/defs.py:27-32]()

## Configuration File Structure

The configuration file (typically `clearml.conf`) is divided into two primary sections: `api` for server communication and `sdk` for client behavior.

### The `api` Section
This section defines the connection parameters for the ClearML backend components.

| Key | Description | Default (Local) |
|-----|-------------|-----------------|
| `web_server` | URL for the Web UI | `http://localhost:8080` |
| `api_server` | URL for the REST API | `http://localhost:8008` |
| `files_server` | URL for artifact storage | `http://localhost:8081` |
| `credentials` | Dictionary containing `access_key` and `secret_key` | N/A |

Sources: [docs/clearml.conf:2-17](), [clearml/backend_api/session/session.py:103-108]()

### The `sdk` Section
This section controls local SDK behavior, such as storage caching and resource monitoring.
*   **Storage**: Configures `path_substitution` and `cache` settings.
*   **AWS/GCP/Azure**: Provides credentials for direct object storage access.
*   **Development**: Controls VCS detection and code diff capturing.

Sources: [docs/clearml.conf:18-180](), [clearml/config/default/sdk.conf:4-65]()

## Environment Variables

Environment variables can override any setting in the configuration file. They are frequently used in CI/CD pipelines or containerized environments.

| Variable | Config Equivalent | Role |
|----------|-------------------|------|
| `CLEARML_API_HOST` | `api.api_server` | The API server endpoint |
| `CLEARML_API_ACCESS_KEY` | `api.credentials.access_key` | API access key |
| `CLEARML_API_SECRET_KEY` | `api.credentials.secret_key` | API secret key |
| `CLEARML_OFFLINE_MODE` | N/A | Disables all network communication |
| `CLEARML_CONFIG_FILE` | N/A | Path to a custom `.conf` file |

Sources: [clearml/backend_api/session/defs.py:6-25](), [clearml/backend_config/defs.py:28-29]()

## Initializing a Session

The `Session` class is the primary interface for API communication. It manages authentication tokens via a `TokenManager` and handles request retries.

### Session Data Flow
```mermaid
sequenceDiagram
    participant U as User Code
    participant S as Session (session.py)
    participant T as TokenManager (token_manager.py)
    participant B as Backend API

    U->>S: Task.init() / Session()
    S->>S: _connect()
    S->>T: login(access_key, secret_key)
    T->>B: POST /auth.login
    B-->>T: JWT Token
    T-->>S: Auth Header
    S->>B: API Request (with Bearer Token)
```
Sources: [clearml/backend_api/session/session.py:141-215](), [clearml/backend_api/session/token_manager.py:12-45]()

## Storage Backend Setup

For artifact management, ClearML supports multiple storage providers. These are configured in the `sdk.aws.s3`, `sdk.google.storage`, and `sdk.azure.storage` sections of the configuration file.

### Programmatic Setup
While the configuration file is the standard method, users can also configure storage programmatically using the `SetupUploadMixin` (often accessed via `Task.setup_aws_upload`, etc.).

```python
# Example programmatic S3 setup
task.setup_aws_upload(
    bucket="my-bucket",
    key="my-access-key",
    secret="my-secret-key",
    region="us-east-1"
)
```
Sources: [clearml/backend_interface/setupuploadmixin.py:62-108](), [clearml/backend_config/bucket_config.py:28-69]()

## Verification and CLI Tools

ClearML provides several CLI entry points for managing the environment:
*   `clearml-init`: Interactive wizard to generate `clearml.conf`.
*   `clearml-debug config dump`: Prints the active configuration after all merges and environment overrides.
*   `clearml-data`: CLI for managing versioned datasets.

Sources: [setup.py:106-114](), [clearml/cli/debug/__main__.py:86-103]()

---

# Page: Key Concepts

# Key Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [clearml/automation/controller.py](clearml/automation/controller.py)
- [clearml/automation/job.py](clearml/automation/job.py)
- [clearml/backend_interface/model.py](clearml/backend_interface/model.py)
- [clearml/backend_interface/task/populate.py](clearml/backend_interface/task/populate.py)
- [clearml/backend_interface/task/task.py](clearml/backend_interface/task/task.py)
- [clearml/binding/artifacts.py](clearml/binding/artifacts.py)
- [clearml/datasets/dataset.py](clearml/datasets/dataset.py)
- [clearml/model.py](clearml/model.py)
- [clearml/storage/hashing.py](clearml/storage/hashing.py)
- [clearml/task.py](clearml/task.py)
- [clearml/utilities/hashing.py](clearml/utilities/hashing.py)
- [docs/clearml-task.md](docs/clearml-task.md)
- [docs/datasets.md](docs/datasets.md)
- [docs/logger.md](docs/logger.md)
- [docs/webapp_screenshots.gif](docs/webapp_screenshots.gif)

</details>



This page explains the core concepts and terminology used throughout ClearML. Understanding these concepts is essential for effectively using ClearML for experiment tracking, model management, and MLOps automation.

## ClearML Architecture Overview

ClearML is built around a three-component architecture:
1.  **ClearML SDK**: The Python library integrated into your code to track and control experiments.
2.  **ClearML Server**: The backend infrastructure (API server, web UI, and file server) that stores metadata, metrics, and logs.
3.  **ClearML Agent**: The execution engine that pulls tasks from queues and runs them in reproducible environments.

The diagram below shows the high-level architecture and relationships between the main components.

```mermaid
graph TD
    User[["User Code"]] --> Task["Task (SDK)"]

    subgraph "SDK Core Entities"
        Task --> Logger["Logger"]
        Task --> Model["Model"]
        Task --> Artifacts["Artifacts"]
    end

    subgraph "Backend Services (Server)"
        Task <--> BackendAPI["ClearML Server API"]
        BackendAPI --> DB[("SQL/NoSQL DB")]
        BackendAPI --> FileServer["File Server"]
    end

    subgraph "Execution & Storage"
        Task --> Storage["StorageHelper"]
        Storage --> CloudStorage["Cloud Storage\n(S3/GS/Azure/NAS)"]
        BackendAPI <--> Agent["ClearML Agent"]
        Agent --> Worker["Worker Process"]
    end
```

Sources: [clearml/task.py:152-161](), [README.md:21-36](), [clearml/backend_interface/task/task.py:82-85]()

## Task: The Central Unit of Work

The `Task` class is the primary code template for an experiment. It represents the current running process and acts as a container for all associated metadata: hyperparameters, loggers, configuration, models, and artifacts.

### Code Entity Space: Task
The following diagram maps the logical concept of an experiment to the specific classes and methods in the codebase.

```mermaid
classDiagram
    class Task {
        <<clearml.task.Task>>
        +id: str
        +init(project_name, task_name, task_type)
        +create(project_name, task_name, task_type)
        +get_task(task_id)
        +connect(obj)
        +get_logger()
        +enqueue(queue_name)
    }

    class TaskTypes {
        <<clearml.backend_interface.task.task.Task.TaskTypes>>
        +training
        +testing
        +inference
        +data_processing
        +controller
        +optimizer
    }

    class TaskStatusEnum {
        <<clearml.backend_interface.task.task.Task.TaskStatusEnum>>
        +created
        +queued
        +in_progress
        +completed
        +failed
        +stopped
    }

    Task "1" --> "1" TaskTypes : has type
    Task "1" --> "1" TaskStatusEnum : has status
```

Sources: [clearml/task.py:152-184](), [clearml/backend_interface/task/task.py:112-132](), [clearml/backend_interface/task/task.py:134-154]()

### Task Lifecycle
Tasks transition through statuses based on their execution state. When running locally, a task moves directly from `created` to `in_progress`. When executed via an Agent, it passes through the `queued` state.

Sources: [clearml/backend_interface/task/task.py:134-154](), [clearml/automation/job.py:144-160]()

## Model Management

ClearML tracks models as distinct entities associated with Tasks. A `Task` can have **Input Models** (weights loaded at the start) and **Output Models** (snapshots saved during training).

```mermaid
classDiagram
    class BaseModel {
        <<clearml.model.BaseModel>>
        +id: str
        +name: str
        +tags: List[str]
        +comment: str
    }

    class InputModel {
        <<clearml.model.InputModel>>
        +update_weights(weights_path)
    }

    class OutputModel {
        <<clearml.model.OutputModel>>
        +update_weights(weights_path)
        +publish()
    }

    class Framework {
        <<clearml.model.Framework>>
        +pytorch
        +tensorflow
        +keras
        +scikitlearn
    }

    BaseModel <|-- InputModel
    BaseModel <|-- OutputModel
    BaseModel --> Framework : uses
```

Sources: [clearml/model.py:59-86](), [clearml/model.py:172-250](), [clearml/model.py:441-450](), [clearml/model.py:537-545]()

## Dataset Management

Datasets in ClearML are versioned snapshots of data. They are "differentiable," meaning each version stores the changes relative to its parent.

| Feature | Implementation |
| :--- | :--- |
| **Versioning** | Managed via `Dataset.create()` and `Dataset.finalize()` [clearml/datasets/dataset.py:125-138]() |
| **Storage** | Abstracted via `StorageHelper` to support S3, GS, Azure, and local paths [clearml/datasets/dataset.py:37-38]() |
| **Tracking** | Files are tracked using SHA256 hashes in `FileEntry` objects [clearml/datasets/dataset.py:85-94]() |
| **Lineage** | Maintained through a `_dependency_graph` of parent dataset IDs [clearml/datasets/dataset.py:190-191]() |

Sources: [clearml/datasets/dataset.py:125-154](), [clearml/datasets/dataset.py:85-105]()

## Pipelines and Automation

Automation in ClearML is handled by controllers that manage the execution of multiple tasks.

### PipelineController
A `PipelineController` defines a Directed Acyclic Graph (DAG) of steps. Each step is a `Node` representing a `Task` to be executed.

```mermaid
graph LR
    subgraph "PipelineController Space"
        PC["PipelineController"] --> NodeA["Node (Step A)"]
        PC --> NodeB["Node (Step B)"]
        NodeA --> NodeB["Dependency Link"]
    end

    subgraph "Execution Space"
        NodeA --> JobA["ClearmlJob (Clone of Task A)"]
        NodeB --> JobB["ClearmlJob (Clone of Task B)"]
    end
```

Sources: [clearml/automation/controller.py:43-62](), [clearml/automation/controller.py:92-160](), [clearml/automation/job.py:25-31]()

## Storage and Caching

The `StorageManager` and `StorageHelper` classes provide a unified interface for interacting with different storage protocols.

*   **Drivers**: Specific implementations for `s3://`, `gs://`, `azure://`, `https://`, and local file paths [clearml/storage/helper.py:37-38](), [clearml/binding/artifacts.py:28-29]().
*   **Caching**: The `CacheManager` handles local copies of remote resources to prevent redundant downloads [clearml/datasets/dataset.py:36](), [clearml/model.py:45]().

Sources: [clearml/task.py:65-73](), [clearml/backend_interface/model.py:12-13]()

## Summary Table of Key Classes

| Concept | Primary Class | Role |
| :--- | :--- | :--- |
| **Experiment** | `Task` [clearml/task.py:152]() | Tracks code, metrics, and configuration. |
| **Metrics** | `Logger` [clearml/logger.py:42]() | Interface for reporting scalars, plots, and media. |
| **Data** | `Dataset` [clearml/datasets/dataset.py:125]() | Versioned file collections. |
| **Model** | `OutputModel` [clearml/model.py:537]() | Tracks weights and framework metadata. |
| **Workflow** | `PipelineController` [clearml/automation/controller.py:43]() | Orchestrates multiple tasks in a DAG. |
| **Execution** | `ClearmlJob` [clearml/automation/job.py]() | Represents a task instance being managed by a controller. |

Sources: [clearml/task.py:152-197](), [clearml/logger.py:42-65](), [clearml/datasets/dataset.py:125-138](), [clearml/model.py:537-545](), [clearml/automation/controller.py:43-62]()

---

# Page: Task Management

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

# Page: Task Lifecycle

# Task Lifecycle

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
- [clearml/binding/absl_bind.py](clearml/binding/absl_bind.py)
- [clearml/binding/args.py](clearml/binding/args.py)
- [clearml/binding/environ_bind.py](clearml/binding/environ_bind.py)
- [clearml/binding/import_bind.py](clearml/binding/import_bind.py)
- [clearml/config/cache.py](clearml/config/cache.py)
- [clearml/datasets/dataset.py](clearml/datasets/dataset.py)
- [clearml/model.py](clearml/model.py)
- [clearml/task.py](clearml/task.py)
- [clearml/utilities/async_manager.py](clearml/utilities/async_manager.py)
- [clearml/utilities/process/exit_hooks.py](clearml/utilities/process/exit_hooks.py)

</details>



This document details the lifecycle of a ClearML `Task`, from creation and initialization to execution, monitoring, and completion. A `Task` is the central entity in ClearML, representing an experiment, a data processing job, or any computational workload.

## Task States and Status Transitions

A Task moves through several states managed by the backend. These states are defined in the `TaskStatusEnum`.

```mermaid
stateDiagram-v2
    [*] --> created: Task.init() / Task.create()
    created --> queued: Task.enqueue()
    queued --> in_progress: Agent picks up Task
    in_progress --> completed: Successful exit
    in_progress --> failed: Exception / Non-zero exit
    in_progress --> stopped: User abort / task.close()
    
    completed --> [*]
    failed --> [*]
    stopped --> [*]
    
    state "Terminal States" as Terminal {
        completed
        failed
        stopped
        published
    }
```

### Status Definitions
*   **`created`**: The initial state. The Task exists on the server but has no execution history.
*   **`queued`**: The Task is waiting in a `queues.Queue` for a `clearml-agent` to pull it.
*   **`in_progress`**: The Task is currently running (either locally or on a remote worker).
*   **`stopped`**: The Task was manually terminated by a user or via `Task.close()`.
*   **`failed`**: The Task execution crashed or was aborted due to an error.
*   **`completed`**: The Task finished execution successfully.
*   **`published`**: The Task is read-only and its results (models/artifacts) are finalized for sharing.

Sources: [clearml/backend_interface/task/task.py:134-154](), [clearml/task.py:2640-2747]()

## Task Creation and Initialization

There are three primary ways to instantiate a Task object, each serving a different architectural purpose.

### 1. Task.init()
The most common method. it automatically detects the environment, connects to git repositories, and patches frameworks for auto-logging.
*   **Reuse Logic**: If a Task with the same project and name exists and is not "Terminal", `Task.init` may reuse it unless `reuse_last_task_id=False` is passed.
*   **Automatic Capturing**: Captures `sys.argv`, installed packages (pip freeze), and git state.

### 2. Task.create()
A manual creation method. It creates a Task on the server without starting the auto-logging or environment detection mechanisms. This is typically used by controllers or orchestration scripts to "provision" a Task before enqueuing it.

### 3. Task.get_task()
Retrieves an existing Task from the server by its UUID.

```mermaid
flowchart TD
    subgraph "Entry Points"
        A["Task.init()"]
        B["Task.create()"]
        C["Task.get_task()"]
    end

    subgraph "Logic: _resolve_task_id"
        D{"Running Remotely?"}
        E["Use CLEARML_TASK_ID"]
        F{"Reuse Last?"}
        G["Search by Project/Name"]
        H["Create New Task ID"]
    end

    A --> D
    D -- Yes --> E
    D -- No --> F
    F -- Yes --> G
    F -- No --> H
    B --> H
    C --> I["Fetch from API"]
```

Sources: [clearml/task.py:172-184](), [clearml/task.py:278-497](), [clearml/backend_interface/task/task.py:158-194]()

## Execution and Monitoring

Once a Task is `in_progress`, several background services are started to monitor the process and report data to the ClearML Server.

### Background Services
*   **`DevWorker`**: A background thread that sends heartbeats (pings) to the server to indicate the Task is still alive. It also listens for "Stop" signals from the Web UI.
*   **`ResourceMonitor`**: Collects CPU, GPU, and Memory usage statistics at regular intervals.
*   **`BackgroundLogService`**: Captures `stdout`/`stderr` and redirects them to the ClearML backend.

### Stop Signal Detection
The `DevWorker` uses `TaskStopSignal` to poll the server. If a user clicks "Abort" in the UI, the `TaskStopSignal.test()` method detects the status change, triggers any registered abort callbacks, and terminates the process.

```mermaid
flowchart LR
    subgraph "User Process"
        Main["Main Execution Thread"]
        DW["DevWorker Thread"]
    end

    subgraph "ClearML Server"
        API["Backend API"]
    end

    DW -- "PingRequest" --> API
    API -- "Status: stopped" --> DW
    DW -- "Kill Signal" --> Main
```

Sources: [clearml/backend_interface/task/development/worker.py:15-43](), [clearml/backend_interface/task/development/stop_signal.py:15-34](), [clearml/utilities/resource_monitor.py:125-138]()

## Exit Hooks and Termination

ClearML uses `atexit` and custom exception handlers to ensure that a Task's status is correctly updated when the script finishes.

### The Exit Process
1.  **Status Update**: If the script exits normally, the status is set to `completed`. If an unhandled exception occurs, `ExitHooks` catches it and sets the status to `failed`.
2.  **Artifact Upload**: Final models and artifacts are uploaded to the `output_uri`.
3.  **Flush**: The `BackgroundReportService` and `Logger` flush all remaining metrics and logs to the server.
4.  **DevWorker Shutdown**: The heartbeat thread is stopped.

### Fork Safety
ClearML patches `os.fork` via `PatchOsFork` to ensure that child processes do not accidentally report metrics as the parent Task or close the Task prematurely.

Sources: [clearml/utilities/process/exit_hooks.py:1-50](), [clearml/binding/environ_bind.py:97-139](), [clearml/task.py:2740-2760]()

## Code Entity Mapping

| System Name | Code Entity | Role |
| :--- | :--- | :--- |
| **Task Controller** | `clearml.Task` | Public API for managing experiments. |
| **Task Interface** | `clearml.backend_interface.task.Task` | Backend logic for API communication. |
| **Heartbeat Daemon** | `clearml.backend_interface.task.development.worker.DevWorker` | Handles pings and remote stop signals. |
| **Argument Binder** | `clearml.binding.args.PatchArgumentParser` | Intercepts `argparse` to sync parameters. |
| **Environment Binder** | `clearml.binding.environ_bind.EnvironmentBind` | Syncs OS environment variables to Task parameters. |
| **Status Monitor** | `clearml.backend_interface.task.development.stop_signal.TaskStopSignal` | Logic for detecting remote status changes. |

Sources: [clearml/task.py:152-168](), [clearml/backend_interface/task/task.py:82-110](), [clearml/binding/args.py:15-25](), [clearml/binding/environ_bind.py:13-20]()

---

# Page: Task Configuration

# Task Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clearml/backend_api/utils.py](clearml/backend_api/utils.py)
- [clearml/backend_interface/task/args.py](clearml/backend_interface/task/args.py)
- [clearml/backend_interface/task/development/stop_signal.py](clearml/backend_interface/task/development/stop_signal.py)
- [clearml/backend_interface/task/development/worker.py](clearml/backend_interface/task/development/worker.py)
- [clearml/backend_interface/task/hyperparams.py](clearml/backend_interface/task/hyperparams.py)
- [clearml/backend_interface/task/models.py](clearml/backend_interface/task/models.py)
- [clearml/binding/absl_bind.py](clearml/binding/absl_bind.py)
- [clearml/binding/args.py](clearml/binding/args.py)
- [clearml/binding/click_bind.py](clearml/binding/click_bind.py)
- [clearml/binding/environ_bind.py](clearml/binding/environ_bind.py)
- [clearml/binding/fire_bind.py](clearml/binding/fire_bind.py)
- [clearml/binding/frameworks/__init__.py](clearml/binding/frameworks/__init__.py)
- [clearml/binding/frameworks/catboost_bind.py](clearml/binding/frameworks/catboost_bind.py)
- [clearml/binding/frameworks/lightgbm_bind.py](clearml/binding/frameworks/lightgbm_bind.py)
- [clearml/binding/frameworks/pytorch_bind.py](clearml/binding/frameworks/pytorch_bind.py)
- [clearml/binding/frameworks/xgboost_bind.py](clearml/binding/frameworks/xgboost_bind.py)
- [clearml/binding/gradio_bind.py](clearml/binding/gradio_bind.py)
- [clearml/binding/hydra_bind.py](clearml/binding/hydra_bind.py)
- [clearml/binding/import_bind.py](clearml/binding/import_bind.py)
- [clearml/binding/joblib_bind.py](clearml/binding/joblib_bind.py)
- [clearml/binding/jsonargs_bind.py](clearml/binding/jsonargs_bind.py)
- [clearml/config/cache.py](clearml/config/cache.py)
- [clearml/utilities/async_manager.py](clearml/utilities/async_manager.py)
- [clearml/utilities/networking.py](clearml/utilities/networking.py)
- [clearml/utilities/process/exit_hooks.py](clearml/utilities/process/exit_hooks.py)
- [examples/frameworks/jsonargparse/jsonargparse_nested_namespaces.py](examples/frameworks/jsonargparse/jsonargparse_nested_namespaces.py)
- [examples/frameworks/jsonargparse/pytorch_lightning_cli.py](examples/frameworks/jsonargparse/pytorch_lightning_cli.py)
- [examples/frameworks/jsonargparse/pytorch_lightning_cli.yml](examples/frameworks/jsonargparse/pytorch_lightning_cli.yml)
- [examples/frameworks/jsonargparse/pytorch_lightning_cli_old.py](examples/frameworks/jsonargparse/pytorch_lightning_cli_old.py)
- [examples/frameworks/jsonargparse/pytorch_lightning_cli_old.yml](examples/frameworks/jsonargparse/pytorch_lightning_cli_old.yml)
- [examples/frameworks/jsonargparse/requirements.txt](examples/frameworks/jsonargparse/requirements.txt)

</details>



Task Configuration in ClearML provides mechanisms to define, store, and track parameters, hyperparameters, and other configuration settings for machine learning experiments. This page explains how to configure Tasks with various types of parameters, connect them to your code, and access or modify them during execution. For information about the task lifecycle, see [Task Lifecycle](2.1).

## Overview

ClearML tasks can be configured with various types of parameters, which are stored as part of the task's metadata and can be tracked, compared, and modified through the ClearML interface. The core logic for handling these configurations resides in the `_Arguments` class and various framework-specific binding classes.

Title: Parameter Flow and Storage
```mermaid
flowchart TD
    subgraph "Parameter Sources"
        ArgParser["argparse.ArgumentParser"]
        Dict["Python Dictionary"]
        EnvVar["Environment Variables"]
        Hydra["Hydra / OmegaConf"]
        ClickFire["Click / Fire / jsonargparse"]
    end

    subgraph "Binding Logic"
        Connect["task.connect()"]
        ArgBind["_Arguments.connect()"]
        EnvironBind["EnvironmentBind"]
        PatchHydra["PatchHydra"]
    end

    subgraph "Storage & Retrieval"
        TaskStore["Task.Parameters"]
        WebUI["Web UI / API"]
        GetParams["task.get_parameters()"]
    end

    ArgParser --> ArgBind
    Dict --> Connect
    EnvVar --> EnvironBind
    Hydra --> PatchHydra
    ClickFire --> Connect
    
    ArgBind --> TaskStore
    Connect --> TaskStore
    EnvironBind --> TaskStore
    PatchHydra --> TaskStore
    
    TaskStore --> WebUI
    TaskStore --> GetParams
```
Sources: [clearml/backend_interface/task/args.py:25-74](), [clearml/binding/environ_bind.py:13-28](), [clearml/binding/hydra_bind.py:29-52]()

## Argument Binding

The `_Arguments` class in `clearml/backend_interface/task/args.py` handles the connection between Python script arguments and the ClearML Task. It supports `argparse`, manual dictionary injection, and parameter defaults.

### Argparse Integration
ClearML intercepts `argparse` calls to automatically log parameters. The `connect` method [clearml/backend_interface/task/args.py:109-110]() links a parser to the Task. The system uses `copy_defaults_from_argparse` [clearml/backend_interface/task/args.py:176-182]() to extract initial values, descriptions, and types from the parser's actions.

Key features include:
*   **Exclusion**: Specific arguments can be hidden from the UI using `exclude_parser_args` [clearml/backend_interface/task/args.py:79-89]().
*   **Prefixing**: By default, arguments are prefixed with `Args/` (or `TF_DEFINE/` for legacy TensorFlow defines) [clearml/backend_interface/task/args.py:28-29]().
*   **Subparsers**: Recursive parsing support for complex CLI tools [clearml/backend_interface/task/args.py:160-174]().

### Dictionary Proxies
When a dictionary is connected via `task.connect()`, ClearML wraps it in `_ProxyDictWrite` [clearml/backend_interface/task/args.py:31-50]() or `_ProxyDictReadOnly` [clearml/backend_interface/task/args.py:52-66](). This ensures that any runtime modifications to the dictionary are synchronized with the backend.

Sources: [clearml/backend_interface/task/args.py:31-74](), [clearml/backend_interface/task/args.py:109-110](), [clearml/backend_interface/task/args.py:176-182]()

## Environment Variable Binding

The `EnvironmentBind` class manages the synchronization of OS environment variables with the Task parameters.

*   **Tracking**: Users can specify which environment variables to log using the `development.log_os_environments` configuration or the `CLEARML_LOG_ENVIRONMENT` env var [clearml/binding/environ_bind.py:42-47]().
*   **Remote Execution**: When running remotely, `_bind_environment` [clearml/binding/environ_bind.py:30-40]() retrieves parameters from the Task and updates `os.environ` in the remote process, ensuring the execution environment matches the original run.

Sources: [clearml/binding/environ_bind.py:13-70]()

## Framework Integrations

ClearML provides specialized bindings for popular configuration frameworks, typically using monkey-patching to intercept parameter definitions and values.

### Hydra and OmegaConf
The `PatchHydra` class intercepts `hydra.core.utils.run_job` and `internal_hydra.Hydra.run` [clearml/binding/hydra_bind.py:43-49]().
*   **Config Capture**: It captures the `OmegaConf` object and stores it in the `OmegaConf` parameter section [clearml/binding/hydra_bind.py:19]().
*   **Remote Overrides**: In remote mode, it reconstructs the CLI overrides from the Task parameters to ensure the remote run uses the UI-modified values [clearml/binding/hydra_bind.py:118-132]().

### Click
`PatchClick` monkey-patches `click.core.Command` and `click.core.Context` [clearml/binding/click_bind.py:39-42](). It captures parameters from Click options and arguments, including default values and help strings [clearml/binding/click_bind.py:89-107]().

### Fire
`PatchFire` intercepts `fire.core._Fire` and `fire.core._CallAndUpdateTrace` [clearml/binding/fire_bind.py:74-79](). It maps Fire's dynamic command structure to the `Args/` namespace in ClearML [clearml/binding/fire_bind.py:87-110]().

### jsonargparse
`PatchJsonArgParse` integrates with the `jsonargparse` library, handling complex nested namespaces and configuration files [clearml/binding/jsonargs_bind.py:72-85](). It supports a special parameter `_ignore_ui_overrides_` to control whether the UI or the local config file takes priority [clearml/binding/jsonargs_bind.py:116-122]().

Sources: [clearml/binding/hydra_bind.py:13-52](), [clearml/binding/click_bind.py:17-43](), [clearml/binding/fire_bind.py:37-80](), [clearml/binding/jsonargs_bind.py:46-85]()

## Hyperparameter Sections

ClearML organizes parameters into sections. The default section is `Args`, but users can define custom sections.

Title: Configuration Logic Classes
```mermaid
classDiagram
    class Task {
        +connect(obj)
        +set_parameters(params)
        +connect_configuration(config)
        +get_parameters()
    }
    
    class _Arguments {
        -_task: Task
        +connect(parser)
        +copy_defaults_from_argparse()
        +set_defaults()
    }
    
    class PatchHydra {
        -_current_task: Task
        +patch_hydra()
        +_patched_hydra_run()
    }

    class EnvironmentBind {
        -_current_task: Task
        +update_current_task()
        -_bind_environment()
    }
    
    Task *-- _Arguments : manages
    PatchHydra ..> Task : patches
    EnvironmentBind ..> Task : binds
```
Sources: [clearml/backend_interface/task/args.py:25-76](), [clearml/binding/hydra_bind.py:13-28](), [clearml/binding/environ_bind.py:13-20]()

### Parameter Types and Validation
ClearML performs basic type verification during parameter setting using utilities like `verify_basic_type` [clearml/binding/jsonargs_bind.py:39](). When parameters are retrieved or updated via the UI, the system attempts to cast strings back to their original types (e.g., `cast_str_to_bool`) [clearml/binding/fire_bind.py:14]().

### Remote Execution Synchronization
A critical function of Task Configuration is enabling remote execution.
1.  **Capture**: During the initial run, all parameters are captured and stored in the backend.
2.  **Bootstrap**: When an agent executes the Task, it calls the `Task.init()` equivalent.
3.  **Injection**: Framework-specific patches (like `PatchHydra._patched_hydra_run`) detect the remote state and inject the stored parameters back into the framework's configuration objects [clearml/binding/hydra_bind.py:102-136]().

Sources: [clearml/binding/hydra_bind.py:102-136](), [clearml/binding/environ_bind.py:35-40](), [clearml/binding/jsonargs_bind.py:148-168]()

## Model Configuration

While distinct from hyperparameters, model configuration is tracked via the `TaskModels` class. It manages `input` and `output` models associated with the task [clearml/backend_interface/task/models.py:45-62](). ClearML automatically detects model saving/loading in frameworks like PyTorch [clearml/binding/frameworks/pytorch_bind.py:53-80]() and connects these models to the Task metadata.

Sources: [clearml/backend_interface/task/models.py:45-62](), [clearml/binding/frameworks/pytorch_bind.py:20-84]()

---

# Page: Remote Execution

# Remote Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clearml/backend_api/session/client/client.py](clearml/backend_api/session/client/client.py)
- [clearml/backend_api/session/token_manager.py](clearml/backend_api/session/token_manager.py)
- [clearml/backend_config/converters.py](clearml/backend_config/converters.py)
- [clearml/backend_config/entry.py](clearml/backend_config/entry.py)
- [clearml/backend_interface/session.py](clearml/backend_interface/session.py)
- [clearml/backend_interface/task/repo/detectors.py](clearml/backend_interface/task/repo/detectors.py)
- [clearml/backend_interface/task/repo/scriptinfo.py](clearml/backend_interface/task/repo/scriptinfo.py)
- [clearml/binding/frameworks/base_bind.py](clearml/binding/frameworks/base_bind.py)
- [clearml/config/defs.py](clearml/config/defs.py)
- [clearml/config/remote.py](clearml/config/remote.py)
- [clearml/task_parameters.py](clearml/task_parameters.py)
- [clearml/utilities/pigar/__main__.py](clearml/utilities/pigar/__main__.py)
- [clearml/utilities/pigar/reqs.py](clearml/utilities/pigar/reqs.py)
- [docs/tutorials/Getting_Started_1_Experiment_Management.ipynb](docs/tutorials/Getting_Started_1_Experiment_Management.ipynb)
- [docs/tutorials/Getting_Started_2_Setting_Up_Agent.ipynb](docs/tutorials/Getting_Started_2_Setting_Up_Agent.ipynb)
- [docs/tutorials/Getting_Started_3_Remote_Execution.ipynb](docs/tutorials/Getting_Started_3_Remote_Execution.ipynb)
- [examples/frameworks/tensorflow/absl_flags.py](examples/frameworks/tensorflow/absl_flags.py)
- [examples/reporting/hyper_parameters.py](examples/reporting/hyper_parameters.py)

</details>



Remote Execution in ClearML allows for the execution of Tasks on remote machines (agents) rather than the local environment. This process involves capturing the execution state—including source code, version control information, installed packages, and environment variables—so it can be faithfully reproduced by a **ClearML Agent** pulling from an **Execution Queue**.

## Environment Capture and Detection

When a Task is initialized via `Task.init()`, ClearML automatically captures the environment state to ensure reproducibility. This is primarily handled by the `ScriptInfo` class.

### ScriptInfo and Repository Detection
The `ScriptInfo` class is responsible for detecting the source code's origin. It uses various detectors to identify if the code is running from a Git or Mercurial repository, or if it is a standalone script or Jupyter Notebook.

*   **Detectors**: Classes like `GitDetector` and `GitEnvDetector` [clearml/backend_interface/task/repo/scriptinfo.py:22-28]() query the local environment to find the repository URL, branch, and specific commit ID.
*   **Diff Capture**: If there are uncommitted changes, ClearML captures a `git diff` and stores it in the Task's `script.diff` property [clearml/config/defs.py:51-60](). This allows the agent to apply local changes to the cloned repository before execution.
*   **Jupyter Support**: For notebooks, ClearML captures the notebook content and converts it into an executable script format for the agent.

### Requirements Generation
The `ScriptRequirements` class handles the automatic discovery of Python package dependencies [clearml/backend_interface/task/repo/scriptinfo.py:36-46]().
1.  **Analysis**: It uses a modified version of `pigar` to analyze the AST (Abstract Syntax Tree) of the project's source code to identify imported modules [clearml/utilities/pigar/reqs.py:23-84]().
2.  **Versioning**: It cross-references discovered modules with currently installed packages to generate a `requirements.txt` file [clearml/backend_interface/task/repo/scriptinfo.py:49-83]().
3.  **Framework Integration**: It includes specialized logic to force-add specific packages like `boto3`, `google-cloud-storage`, or `azure-storage-blob` if storage backends are used, ensuring the remote agent has the necessary drivers [clearml/backend_interface/task/repo/scriptinfo.py:89-164]().

**Sources:** [clearml/backend_interface/task/repo/scriptinfo.py:36-164](), [clearml/utilities/pigar/reqs.py:23-107](), [clearml/backend_interface/task/repo/detectors.py:43-187]()

## Remote Execution Data Flow

The following diagram bridges the SDK entities to the remote execution lifecycle:

```mermaid
graph TD
    subgraph "Local Execution (Code Entity Space)"
        Init["Task.init()"]
        Connect["Task.connect()"]
        Enqueue["Task.enqueue()"]
    end

    subgraph "Capture & Detection (ScriptInfo)"
        Detector["GitDetector / HgDetector"]
        Pigar["pigar.reqs.project_import_modules"]
        Requirements["ScriptRequirements.get_requirements"]
    end

    subgraph "ClearML Backend"
        Queue["Execution Queue"]
        TaskEntry["Task Object (API)"]
    end

    subgraph "ClearML Agent (Remote)"
        Agent["clearml-agent"]
        VCS["VCS Clone & Patch (Diff)"]
        Pip["Pip/Conda Install"]
        Exec["Python Entry Point"]
    end

    Init --> Detector
    Init --> Pigar
    Pigar --> Requirements
    Requirements --> TaskEntry
    Detector --> TaskEntry
    Connect --> TaskEntry
    Enqueue --> Queue
    Queue --> Agent
    Agent --> VCS
    Agent --> Pip
    Pip --> Exec
    Exec -->|"Report Metrics"| TaskEntry
```

**Sources:** [clearml/backend_interface/task/repo/scriptinfo.py:49-83](), [clearml/backend_interface/task/repo/detectors.py:112-167](), [clearml/config/defs.py:43-51]()

## Parameter Binding and Overrides

Remote execution relies on the ability to modify Task behavior without changing code. This is achieved through parameter binding.

*   **Argparse/Click/Hydra**: ClearML intercepts these frameworks to log parameters. When executed remotely, the agent injects the values stored in the Task's configuration back into these objects [examples/reporting/hyper_parameters.py:110-122]().
*   **TaskParameters Class**: Users can define classes inheriting from `TaskParameters` using `attr`-based validation [clearml/task_parameters.py:125-142]().
*   **Manual Connection**: Using `task.connect(dict)` allows tracking and remote overriding of arbitrary dictionaries [examples/reporting/hyper_parameters.py:47-58]().

### Configuration Logic

| Code Entity | Purpose | Implementation Detail |
| :--- | :--- | :--- |
| `TaskParameters` | Structured parameters | Uses `attr.s` for metadata and validation [clearml/task_parameters.py:119-125]() |
| `param` | Individual parameter | Supports `type`, `range`, and `desc` [clearml/task_parameters.py:62-109]() |
| `absl_flags` | Abseil integration | Automatically logs `FLAGS` [examples/frameworks/tensorflow/absl_flags.py:11-22]() |

**Sources:** [clearml/task_parameters.py:20-177](), [examples/reporting/hyper_parameters.py:68-90](), [examples/frameworks/tensorflow/absl_flags.py:1-32]()

## Execution Environment Configuration

Remote execution is configured via environment variables and configuration entries.

### Environment Variables for Remote Control
The system uses specific environment variables to communicate task identity and environment setup to the agent:
*   `CLEARML_TASK_ID`: The ID of the task the agent is currently executing [clearml/config/defs.py:11]().
*   `CLEARML_DOCKER_IMAGE`: The specific container image the agent should use for this task [clearml/config/defs.py:12]().
*   `CLEARML_VCS_DIFF`: Base64 encoded string of uncommitted changes to be applied [clearml/config/defs.py:51-60]().

### Session and Authentication
The `StrictSession` and `TokenManager` ensure that the remote agent can securely communicate with the backend [clearml/backend_api/session/client/client.py:100-142](). The agent uses short-lived JWT tokens, which are refreshed automatically by the `TokenManager` [clearml/backend_api/session/token_manager.py:100-111]().

```mermaid
sequenceDiagram
    participant Agent as "ClearML Agent"
    participant TM as "TokenManager"
    participant API as "ClearML API"

    Agent->>TM: get_token()
    alt Token Expired
        TM->>API: refresh_token()
        API-->>TM: New JWT Token
    end
    TM-->>Agent: Valid Token
    Agent->>API: Send Task Heartbeat / Metrics
```

**Sources:** [clearml/backend_api/session/token_manager.py:89-111](), [clearml/backend_api/session/client/client.py:100-142](), [clearml/config/defs.py:11-51]()

## Jupyter Notebook Support

ClearML provides specialized support for remote execution of Jupyter Notebooks.
1.  **Capture**: When `Task.init()` is called inside a notebook, the `ScriptInfo` detector identifies the environment.
2.  **Password Protection**: If the agent needs to spawn a remote Jupyter instance, it uses `CLEARML_JUPYTER_PASSWORD` for security [clearml/config/defs.py:40]().
3.  **Conversion**: The notebook is typically converted to a script or the `.ipynb` is transferred such that the agent can run it using `papermill` or similar execution engines.

**Sources:** [docs/tutorials/Getting_Started_3_Remote_Execution.ipynb:1-161](), [clearml/config/defs.py:40]()

---

# Page: Experiment Tracking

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

# Page: Logging

# Logging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clearml/backend_api/session/jsonmodels/utilities.py](clearml/backend_api/session/jsonmodels/utilities.py)
- [clearml/backend_interface/logger.py](clearml/backend_interface/logger.py)
- [clearml/backend_interface/metrics/interface.py](clearml/backend_interface/metrics/interface.py)
- [clearml/backend_interface/metrics/reporter.py](clearml/backend_interface/metrics/reporter.py)
- [clearml/backend_interface/task/log.py](clearml/backend_interface/task/log.py)
- [clearml/debugging/trace.py](clearml/debugging/trace.py)
- [clearml/logger.py](clearml/logger.py)
- [clearml/utilities/gpu/gpustat.py](clearml/utilities/gpu/gpustat.py)
- [clearml/utilities/gpu/pynvml.py](clearml/utilities/gpu/pynvml.py)
- [clearml/utilities/gpu/pyrsmi.py](clearml/utilities/gpu/pyrsmi.py)
- [clearml/utilities/plotly_reporter.py](clearml/utilities/plotly_reporter.py)
- [clearml/utilities/process/mp.py](clearml/utilities/process/mp.py)
- [clearml/utilities/resource_monitor.py](clearml/utilities/resource_monitor.py)
- [clearml/utilities/version.py](clearml/utilities/version.py)
- [examples/frameworks/keras/jupyter.ipynb](examples/frameworks/keras/jupyter.ipynb)
- [examples/frameworks/keras/jupyter_keras_TB_example.ipynb](examples/frameworks/keras/jupyter_keras_TB_example.ipynb)
- [examples/frameworks/keras/legacy/jupyter.ipynb](examples/frameworks/keras/legacy/jupyter.ipynb)
- [examples/frameworks/matplotlib/jupyter_matplotlib_example.ipynb](examples/frameworks/matplotlib/jupyter_matplotlib_example.ipynb)
- [examples/frameworks/matplotlib/matplotlib_example.py](examples/frameworks/matplotlib/matplotlib_example.py)
- [examples/reporting/html_reporting.py](examples/reporting/html_reporting.py)
- [examples/reporting/image_reporting.py](examples/reporting/image_reporting.py)
- [examples/reporting/jupyter_logging_example.ipynb](examples/reporting/jupyter_logging_example.ipynb)
- [examples/reporting/scalar_reporting.py](examples/reporting/scalar_reporting.py)

</details>



The Logging system in ClearML provides comprehensive capabilities for tracking experiment metrics, visualizations, and outputs. This page details the internal architecture, data flow, and implementation of the `Logger` API, `Reporter`, and background services.

## Logging Architecture

The logging system is built on a decoupled architecture where the user-facing `Logger` class interfaces with specialized background services to ensure non-blocking execution and efficient data transmission.

### Natural Language to Code Entity Space: Logging Components

```mermaid
graph TD
    subgraph "Public API"
        Logger["Logger (clearml.logger.Logger)"]
    end

    subgraph "Data Transport & Batching"
        Reporter["Reporter (clearml.backend_interface.metrics.reporter.Reporter)"]
        BackReport["BackgroundReportService"]
        BackLog["BackgroundLogService"]
    end

    subgraph "Stream Handling"
        StreamPatch["StdStreamPatch (clearml.backend_interface.logger.StdStreamPatch)"]
        PrintPatch["PrintPatchLogger"]
    end

    subgraph "Event Adapters"
        MetricEvent["MetricsEventAdapter"]
        TaskLogEvent["events.TaskLogEvent"]
    end

    Logger -- "metrics/plots" --> Reporter
    Reporter -- "batching" --> BackReport
    Logger -- "text/console" --> BackLog
    StreamPatch -- "intercepts stdout/stderr" --> PrintPatch
    PrintPatch -- "redirects" --> Logger
    BackReport -- "API Request" --> MetricEvent
    BackLog -- "API Request" --> TaskLogEvent
```
Sources:
- `clearml/logger.py:42-106` []()
- `clearml/backend_interface/metrics/reporter.py:64-96` []()
- `clearml/backend_interface/task/log.py:27-48` []()
- `clearml/backend_interface/logger.py:11-48` []()

### Logging Data Flow

ClearML utilizes background processes and threads to manage high-throughput logging without impacting the main training loop's performance.

```mermaid
sequenceDiagram
    participant App as "User Application"
    participant Logger as "Logger Instance"
    participant Queue as "ForkQueue / SafeQueue"
    participant Service as "BackgroundReportService"
    participant Backend as "ClearML Backend (API)"

    App->>Logger: report_scalar(title, series, value, iteration)
    Logger->>Logger: _start_task_if_needed()
    Logger->>Queue: put(ScalarEvent)
    Note over Queue,Service: Async processing in background
    Service->>Queue: get()
    Service->>Service: _write() (Batching)
    Service->>Backend: events.add_batch(events_list)
```
Sources:
- `clearml/logger.py:157-190` []()
- `clearml/backend_interface/metrics/reporter.py:172-200` []()
- `clearml/backend_interface/metrics/interface.py:85-121` []()

## Core Logging Components

### The Logger API
The `Logger` class is the primary interface for explicit reporting. It is a singleton per `Task` and should not be instantiated manually [clearml/logger.py:55-58](). It supports scalars, plots, histograms, confusion matrices, tables, and images.

Key methods include:
- `report_scalar`: Plots numeric time-series [clearml/logger.py:157-183]().
- `report_text`: Logs console output with specific levels [clearml/logger.py:127-155]().
- `report_table`: Visualizes tabular data via Plotly [clearml/logger.py:641-667]().
- `report_image`: Uploads and logs images to the Debug Samples tab [clearml/logger.py:504-540]().

### Background Services
To maintain performance, ClearML offloads the heavy lifting to two primary background services:

1.  **`BackgroundReportService`**: Handles metrics, plots, and media. It uses a `ForkQueue` to communicate between the main process and the reporting daemon [clearml/backend_interface/metrics/reporter.py:64-81](). It supports an "async" mode where events are batched based on a `flush_frequency` and `flush_threshold` [clearml/backend_interface/metrics/reporter.py:72-73]().
2.  **`BackgroundLogService`**: Specifically handles console output and `logging` module redirection. It ensures that logs are not lost during process crashes by using a `SafeQueue` in subprocess mode [clearml/backend_interface/task/log.py:27-48]().

Sources:
- `clearml/backend_interface/metrics/reporter.py:64-96` []()
- `clearml/backend_interface/task/log.py:27-48` []()

## Stream Redirection and Interception

ClearML can automatically capture `stdout`, `stderr`, and Python's standard `logging` output. This is managed by the `StdStreamPatch` class [clearml/backend_interface/logger.py:11-178]().

### Interception Logic
- **Standard Streams**: ClearML replaces `sys.stdout` and `sys.stderr` with `PrintPatchLogger` proxies [clearml/backend_interface/logger.py:29-48]().
- **Logging Formatter**: It patches `logging.Handler.format` to intercept logs from the standard library `logging` module [clearml/backend_interface/logger.py:117-123]().
- **Loguru Support**: The system explicitly detects `loguru` and re-registers handlers to capture its output [clearml/backend_interface/logger.py:91-108]().

Sources:
- `clearml/backend_interface/logger.py:18-87` []()
- `clearml/backend_interface/logger.py:117-123` []()

## Resource Monitoring

The `ResourceMonitor` is a specialized background monitor that tracks hardware utilization (CPU, GPU, Memory, Network) [clearml/utilities/resource_monitor.py:23-41]().

### GPU Monitoring Implementation
GPU stats are collected using `gpustat`, which wraps `pynvml` (NVIDIA) and `pyrsmi` (AMD/ROCm) [clearml/utilities/gpu/gpustat.py:26-28](). The monitor reports:
- GPU Utilization (%)
- GPU Memory Usage (MB)
- GPU Temperature (C)
- Per-process GPU memory allocation [clearml/utilities/resource_monitor.py:87-90]().

Sources:
- `clearml/utilities/resource_monitor.py:23-126` []()
- `clearml/utilities/gpu/gpustat.py:1-30` []()

## Plotly and Visualizations

ClearML uses Plotly as the underlying engine for complex visualizations like histograms, scatter plots, and tables. The `clearml.utilities.plotly_reporter` module provides helper functions to convert raw data (NumPy arrays, lists) into Plotly-compatible JSON dictionaries.

| Function | Data Source | Output |
| :--- | :--- | :--- |
| `create_2d_histogram_plot` | 2D NumPy array [clearml/utilities/plotly_reporter.py:17-29]() | Plotly Histogram Dict |
| `create_line_plot` | `SeriesInfo` objects [clearml/utilities/plotly_reporter.py:109-119]() | Plotly Scatter/Line Dict |
| `create_plotly_table` | Pandas DataFrame or List [clearml/utilities/plotly_reporter.py:47]() | Plotly Table Dict |

### Downsampling
For large datasets, the `create_line_plot` function includes an automatic downsampling mechanism using a low-pass average filter to keep plot sizes under a configurable `MAX_SIZE` (default 800,000 points) [clearml/utilities/plotly_reporter.py:130-152]().

Sources:
- `clearml/utilities/plotly_reporter.py:17-80` []()
- `clearml/utilities/plotly_reporter.py:109-176` []()

## Batching and API Communication

Metrics are sent to the backend via the `Metrics` interface class [clearml/backend_interface/metrics/interface.py:26-79]().

1.  **Event Adaptation**: Raw events (e.g., `ScalarEvent`) are wrapped in a `MetricsEventAdapter` [clearml/backend_interface/metrics/interface.py:87]().
2.  **File Uploads**: For images or plots containing files, the `Metrics` class uses a `StorageHelper` to upload the media to the configured `storage_uri` before reporting the event to the API [clearml/backend_interface/metrics/interface.py:44-59]().
3.  **Batch Request**: Events are grouped into an `AddBatchRequest` to minimize network overhead [clearml/backend_interface/task/log.py:192-193]().

Sources:
- `clearml/backend_interface/metrics/interface.py:85-121` []()
- `clearml/backend_interface/metrics/interface.py:153-187` []()
- `clearml/backend_interface/task/log.py:188-200` []()

---

# Page: Artifacts Management

# Artifacts Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clearml/automation/controller.py](clearml/automation/controller.py)
- [clearml/automation/job.py](clearml/automation/job.py)
- [clearml/backend_interface/model.py](clearml/backend_interface/model.py)
- [clearml/backend_interface/task/populate.py](clearml/backend_interface/task/populate.py)
- [clearml/backend_interface/task/task.py](clearml/backend_interface/task/task.py)
- [clearml/binding/artifacts.py](clearml/binding/artifacts.py)
- [clearml/datasets/dataset.py](clearml/datasets/dataset.py)
- [clearml/model.py](clearml/model.py)
- [clearml/storage/hashing.py](clearml/storage/hashing.py)
- [clearml/task.py](clearml/task.py)
- [clearml/utilities/hashing.py](clearml/utilities/hashing.py)
- [examples/frameworks/ignite/cifar_ignite.py](examples/frameworks/ignite/cifar_ignite.py)
- [examples/reporting/artifacts.py](examples/reporting/artifacts.py)
- [examples/reporting/artifacts_retrieval.py](examples/reporting/artifacts_retrieval.py)
- [examples/reporting/using_artifacts_example.py](examples/reporting/using_artifacts_example.py)
- [examples/services/monitoring/requirements.txt](examples/services/monitoring/requirements.txt)
- [examples/services/monitoring/slack_alerts.py](examples/services/monitoring/slack_alerts.py)

</details>



The ClearML artifact management system provides a mechanism for tracking, versioning, and retrieving data assets used in machine learning workflows. Artifacts can be input data (such as datasets), intermediate results, or outputs (like trained models or evaluation results). This system allows you to manage files, datasets, models, and other objects across your ML projects with built-in serialization and integrity checks.

## Artifact System Overview

ClearML's artifact management revolves around the `Artifacts` class (the manager) and the `Artifact` class (the individual object). The system handles the flow from natural language data objects (DataFrames, dictionaries) to code entities and eventually to remote storage.

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        UserObj["'My Dataset' (Pandas DF)"]
        UserFile["'Raw Images' (Folder)"]
    end

    subgraph "Code Entity Space (clearml/binding/artifacts.py)"
        TaskEntity["Task.init()"] -- "has" --> Manager["Artifacts Manager Class"]
        Manager -- "upload_artifact()" --> Serializer["Artifact._serialize_object()"]
        Manager -- "register_artifact()" --> Proxy["ProxyDictPreWrite"]
        Serializer -- "creates" --> ArtObj["Artifact Class Instance"]
    end

    subgraph "System / Storage Space"
        ArtObj -- "uses" --> SH["StorageHelper"]
        SH -- "uploads to" --> Remote["S3 / GS / Azure / Local"]
        Remote -- "audit" --> Hash["sha256sum"]
    end

    UserObj --> Manager
    UserFile --> Manager
```
Sources: [clearml/binding/artifacts.py:80-81](), [clearml/binding/artifacts.py:108-203](), [clearml/binding/artifacts.py:384-400]()

### Key Classes and Roles

| Class | File Path | Role |
| :--- | :--- | :--- |
| `Artifacts` | [clearml/binding/artifacts.py:270]() | Manages the collection of artifacts for a `Task`. Handles registration and upload orchestration. |
| `Artifact` | [clearml/binding/artifacts.py:108]() | A read-only interface to an uploaded artifact. Provides `get()` for deserialization and `get_local_copy()`. |
| `StorageHelper` | [clearml/storage/helper.py:65]() | Abstract driver for interacting with different storage backends (S3, GS, Azure, File). |
| `Dataset` | [clearml/datasets/dataset.py:125]() | Specialized high-level artifact management for versioned file collections with lineage. |

Sources: [clearml/binding/artifacts.py:108-270](), [clearml/datasets/dataset.py:125-138]()

## Working with Artifacts

### Uploading vs. Registering

There are two primary ways to track data:
1.  **`upload_artifact`**: A one-time snapshot. The object is serialized and uploaded immediately [clearml/binding/artifacts.py:384-400]().
2.  **`register_artifact`**: Used for objects like Pandas DataFrames that are updated during execution. ClearML tracks the object and syncs changes [clearml/binding/artifacts.py:354-377]().

### Automatic Serialization
ClearML inspects the `artifact_object` type and applies specific serialization logic:

| Object Type | Serialization Method | Extension | Source |
| :--- | :--- | :--- | :--- |
| `pandas.DataFrame` | `to_csv`, `to_parquet`, etc. | `.csv.gz`, `.parquet` | [clearml/binding/artifacts.py:510-545]() |
| `numpy.ndarray` | `numpy.savez_compressed` | `.npz` | [clearml/binding/artifacts.py:561-578]() |
| `PIL.Image` | `Image.save` | `.png` | [clearml/binding/artifacts.py:596-613]() |
| `dict` | `json.dumps` or `yaml.dump` | `.json`, `.yaml` | [clearml/binding/artifacts.py:615-642]() |
| `folder` | `ZipFile` compression | `.zip` | [clearml/binding/artifacts.py:644-697]() |

## Implementation Data Flow

The following diagram illustrates the internal call stack when a user calls `task.upload_artifact`.

```mermaid
sequenceDiagram
    participant User as User Script
    participant Task as clearml.Task
    participant AM as Artifacts Manager
    participant AS as Artifact (Internal)
    participant SM as StorageManager
    participant API as Backend API

    User->>Task: upload_artifact(name, obj)
    Task->>AM: upload_artifact(name, obj)
    AM->>AS: _serialize_object(obj)
    Note over AS: Detects type (e.g., Pandas)<br/>Writes to temp file
    AS->>SM: upload(temp_file, uri)
    SM->>API: tasks.Artifact(key, uri, hash)
    API-->>User: Artifact Registered
```
Sources: [clearml/binding/artifacts.py:384-470](), [clearml/binding/artifacts.py:510-825](), [clearml/task.py:2700-2720]()

## Integrity and Hashing
ClearML ensures data integrity by calculating hashes during upload and verifying them during download.

- **Hashing**: The system primarily uses SHA-256. The function `sha256sum` in `clearml/storage/hashing.py` computes the hex digest of the file body [clearml/storage/hashing.py:17-63]().
- **Verification**: When `Artifact.get()` is called, if `block_unsafe_artifacts` is enabled or specific integrity checks are required, the system compares the local file hash against the hash stored in the backend metadata [clearml/binding/artifacts.py:204-222]().
- **Safety**: ClearML can block pickled artifacts to prevent arbitrary code execution via the `storage.block_pickled_artifacts` configuration [clearml/binding/artifacts.py:114-120]().

Sources: [clearml/storage/hashing.py:17-63](), [clearml/binding/artifacts.py:54-106]()

## Data Audit Tables
For registered Pandas DataFrames, ClearML supports a "data-audit-table" feature. This allows the UI to display the differences between versions of a DataFrame.
- **Uniqueness**: The `uniqueness_columns` argument in `register_artifact` defines which columns identify a row [clearml/binding/artifacts.py:357-360]().
- **Change Tracking**: The `Artifacts` manager uses `ProxyDictPreWrite` to intercept modifications to the registered dictionary of artifacts, triggering a re-sync when the task flushes its state [clearml/binding/artifacts.py:274-290]().

Sources: [clearml/binding/artifacts.py:270-352](), [clearml/task.py:2722-2740]()

## Dataset Management
The `Dataset` class builds on top of artifacts to provide a versioned, immutable snapshot system.

- **Lineage**: Each dataset can have a parent, forming a dependency graph [clearml/datasets/dataset.py:188-191]().
- **State**: Datasets are mutable until `finalize()` is called, at which point they become read-only and their state is uploaded as a `.json` artifact named "state" [clearml/datasets/dataset.py:136-140]().
- **Storage**: Files are uploaded in chunks (default 512MB) to the configured `output_uri` [clearml/datasets/dataset.py:168]().

Sources: [clearml/datasets/dataset.py:125-170](), [clearml/datasets/dataset.py:188-200]()

---

# Page: Resource Monitoring

# Resource Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clearml/backend_api/session/jsonmodels/utilities.py](clearml/backend_api/session/jsonmodels/utilities.py)
- [clearml/backend_interface/logger.py](clearml/backend_interface/logger.py)
- [clearml/backend_interface/metrics/interface.py](clearml/backend_interface/metrics/interface.py)
- [clearml/backend_interface/metrics/reporter.py](clearml/backend_interface/metrics/reporter.py)
- [clearml/backend_interface/task/log.py](clearml/backend_interface/task/log.py)
- [clearml/debugging/trace.py](clearml/debugging/trace.py)
- [clearml/logger.py](clearml/logger.py)
- [clearml/utilities/gpu/gpustat.py](clearml/utilities/gpu/gpustat.py)
- [clearml/utilities/gpu/pynvml.py](clearml/utilities/gpu/pynvml.py)
- [clearml/utilities/gpu/pyrsmi.py](clearml/utilities/gpu/pyrsmi.py)
- [clearml/utilities/plotly_reporter.py](clearml/utilities/plotly_reporter.py)
- [clearml/utilities/process/mp.py](clearml/utilities/process/mp.py)
- [clearml/utilities/resource_monitor.py](clearml/utilities/resource_monitor.py)
- [clearml/utilities/version.py](clearml/utilities/version.py)

</details>



Resource Monitoring in ClearML provides automated tracking of machine resources (CPU, memory, GPU) during task execution. This page describes how resource monitoring works, what metrics are captured, and how to configure the monitoring behavior. For information about metrics and logging, see [Logging](3.1).

## Overview

ClearML automatically monitors system resources when tasks are executed, collecting and reporting metrics such as CPU utilization, memory usage, and GPU statistics. This data is displayed in the ClearML Web UI under the **RESULTS** tab, **SCALARS** sub-tab, with metrics grouped under titles like `:monitor:machine` and `:monitor:gpu` [clearml/utilities/resource_monitor.py:24-25]().

Resource monitoring operates as a background process, periodically sampling system metrics and reporting them at configurable intervals. By default, it reports metrics based on task iterations (when available) or falls back to time-based reporting if no iterations are detected.

```mermaid
flowchart TD
    subgraph "Task Execution Space"
        Task["Task.init()"]
        ResourceMonitor["ResourceMonitor Class"]
        Task -- "instantiates" --> ResourceMonitor
        ResourceMonitor -- "monitors" --> Resources["System Resources"]
        ResourceMonitor -- "reports via" --> Logger["Logger.report_scalar()"]
    end

    subgraph "Code Entity Space"
        psutil["psutil library"]
        gpustat["gpustat.py / pynvml / pyrsmi"]
        Resources -- "queried by" --> psutil
        Resources -- "queried by" --> gpustat
    end

    subgraph "Reporting Backend"
        Logger -- "queues to" --> BackgroundReportService["BackgroundReportService"]
        BackgroundReportService -- "sends to" --> WebUI["ClearML Server"]
    end
```

Sources: 
- [clearml/utilities/resource_monitor.py:24-446]()
- [clearml/backend_interface/metrics/reporter.py:64-76]()
- [clearml/logger.py:157-182]()

## Resource Monitoring Architecture

The `ResourceMonitor` class [clearml/utilities/resource_monitor.py:23]() inherits from `BackgroundMonitor` [clearml/utilities/process/mp.py:281](), which provides a thread-based or process-based daemon loop. It periodically samples system metrics using `psutil` for CPU/memory and GPU-specific libraries (`pynvml` for NVIDIA, `pyrsmi` for AMD).

```mermaid
classDiagram
    class BackgroundMonitor {
        +daemon()*
        +start()
        +stop()
        -_wait_timeout: float
    }
    class ResourceMonitor {
        -_sample_frequency: float
        -_report_frequency: float
        -_readouts: dict
        +daemon()
        -_update_readouts()
        -_get_average_readouts()
    }
    class GPUStatCollection {
        +gpus: List~GPUStat~
        +new_query()
    }
    class GPUStat {
        +utilization: int
        +memory_used: int
    }

    BackgroundMonitor <|-- ResourceMonitor
    ResourceMonitor ..> GPUStatCollection : uses
    GPUStatCollection "1" *-- "many" GPUStat
```

Sources:
- [clearml/utilities/resource_monitor.py:23-42]()
- [clearml/utilities/process/mp.py:281-290]()
- [clearml/utilities/gpu/gpustat.py:33-176]()

## Initialization and Configuration

Resource monitoring is automatically enabled during `Task.init()`. It can be customized or disabled using the `auto_resource_monitoring` parameter.

### Advanced Configuration Options

The `ResourceMonitor` constructor [clearml/utilities/resource_monitor.py:32-41]() accepts several timing parameters that define its behavior:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `sample_frequency_per_sec` | How often resources are sampled (Hz). | 2.0 |
| `report_frequency_sec` | Frequency of reporting averaged samples to the backend. | 30.0 |
| `first_report_sec` | Delay before the very first report is sent. | 30.0 |
| `report_mem_used_per_process` | If True, uses `psutil.Process()` to track only the current process memory. | True |

Sources:
- [clearml/utilities/resource_monitor.py:26-41]()
- [clearml/utilities/resource_monitor.py:87-89]()

## Monitored Resources

### CPU and Memory Metrics
The monitor uses `psutil` to capture system-wide or process-specific data [clearml/utilities/resource_monitor.py:87]().
- **CPU Usage**: Captured via `psutil.cpu_percent()` [clearml/utilities/resource_monitor.py:9]().
- **Memory**: Tracks `memory_used` and `memory_free` [clearml/utilities/resource_monitor.py:244]().

### GPU Metrics
ClearML abstracts GPU collection through `gpustat.py` [clearml/utilities/gpu/gpustat.py:11](), which handles:
- **NVIDIA**: Interface via `pynvml` [clearml/utilities/gpu/gpustat.py:26]().
- **AMD**: Interface via `pyrsmi` [clearml/utilities/gpu/gpustat.py:27]().

Monitored GPU stats include `utilization`, `memory_used`, `temperature`, and `power_draw` [clearml/utilities/gpu/gpustat.py:86-158]().

Sources:
- [clearml/utilities/resource_monitor.py:84-87]()
- [clearml/utilities/gpu/gpustat.py:176-208]()

## Resource Reporting Process

The reporting logic resides in the `daemon()` method [clearml/utilities/resource_monitor.py:127](). It runs in a loop, sleeping for `_wait_timeout` between samples.

```mermaid
sequenceDiagram
    participant RM as ResourceMonitor Daemon
    participant Sys as System (psutil/NVML)
    participant Log as Logger
    participant BRS as BackgroundReportService

    loop Every sample_frequency
        RM->>Sys: _update_readouts()
        Sys-->>RM: raw metrics (CPU, GPU, Mem)
        RM->>RM: Accumulate samples in _readouts
    end

    loop Every report_frequency
        RM->>RM: _get_average_readouts()
        RM->>Log: report_scalar(title=":monitor:...", value=avg)
        Log->>BRS: add_event(ScalarEvent)
        BRS->>BRS: _write() to backend
    end
```

Sources:
- [clearml/utilities/resource_monitor.py:127-130]()
- [clearml/backend_interface/metrics/reporter.py:172-192]()
- [clearml/logger.py:185-188]()

## Multi-Node Support

ClearML supports monitoring distributed tasks where multiple nodes report to a single Task ID. This is managed via `ENV_MULTI_NODE_SINGLE_TASK` [clearml/utilities/resource_monitor.py:15]().

- **Mode 1**: Each machine reports its own unique graph titles (per-machine graphs).
- **Mode 2**: Machines report as different series within the same graph (merged graphs) [clearml/utilities/resource_monitor.py:145-150]().
- **Rank Detection**: The monitor attempts to detect node rank using environment variables like `NODE_RANK`, `GROUP_RANK`, `SLURM_NODEID`, or `RANK` [clearml/utilities/resource_monitor.py:154-165]().

Sources:
- [clearml/utilities/resource_monitor.py:132-173]()

## Background Threading Primitives

Resource monitoring relies on `BackgroundMonitor` [clearml/utilities/process/mp.py:281](), which utilizes fork-safe synchronization objects to ensure stability across multiprocess training (e.g., PyTorch DDP):
- **ForkSafeRLock**: A reentrant lock that handles PID changes [clearml/utilities/process/mp.py:89]().
- **ForkQueue**: A queue that re-instantiates itself if the process ID changes after a fork [clearml/utilities/process/mp.py:184]().

Sources:
- [clearml/utilities/process/mp.py:42-213]()
- [clearml/utilities/process/mp.py:281-320]()

---

# Page: Storage System

# Storage System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clearml/backend_config/bucket_config.py](clearml/backend_config/bucket_config.py)
- [clearml/backend_config/utils.py](clearml/backend_config/utils.py)
- [clearml/backend_interface/metrics/events.py](clearml/backend_interface/metrics/events.py)
- [clearml/backend_interface/setupuploadmixin.py](clearml/backend_interface/setupuploadmixin.py)
- [clearml/config/__init__.py](clearml/config/__init__.py)
- [clearml/config/default/sdk.conf](clearml/config/default/sdk.conf)
- [clearml/storage/archive.py](clearml/storage/archive.py)
- [clearml/storage/cache.py](clearml/storage/cache.py)
- [clearml/storage/callbacks.py](clearml/storage/callbacks.py)
- [clearml/storage/helper.py](clearml/storage/helper.py)
- [clearml/storage/manager.py](clearml/storage/manager.py)
- [clearml/storage/util.py](clearml/storage/util.py)
- [dev-requirements.txt](dev-requirements.txt)
- [docs/clearml.conf](docs/clearml.conf)
- [docs/trains.conf](docs/trains.conf)

</details>



The ClearML Storage System provides a unified abstraction layer for handling file operations across various storage backends. It enables seamless interaction with remote storage services, local file systems, and web servers while handling authentication, caching, transfer resumption, and progress reporting automatically.

This is a **parent page**. For detailed technical information, please refer to the following child pages:
- **[Storage Backends](#4.1)**: Details on supported drivers (S3, GS, Azure, HTTP, File), `StorageHelper` dispatching, and credential management.
- **[Caching](#4.2)**: Deep dive into `CacheManager`, LRU eviction strategies, file locking, and archive extraction.

## Storage System Architecture

The storage system is designed with multiple abstraction layers to provide a simple interface for users while supporting complex behaviors behind the scenes.

### Component Relationship Diagram
This diagram bridges the Natural Language concepts to the specific classes in the codebase.

```mermaid
graph TD
    subgraph "User Interface Space"
        Task["Task"]
        StorageManager["StorageManager"]
    end
    
    subgraph "Logic & Caching Space"
        StorageHelper["StorageHelper"]
        CacheManager["CacheManager"]
        CacheContext["CacheManager.CacheContext"]
    end
    
    subgraph "Driver Space (Code Entities)"
        HttpDriver["_HttpDriver"]
        Boto3Driver["_Boto3Driver"]
        GCSDriver["_GoogleCloudStorageDriver"]
        AzureDriver["_AzureBlobServiceStorageDriver"]
        FileDriver["_FileStorageDriver"]
    end
    
    subgraph "Physical Storage"
        HTTP["HTTP/HTTPS Servers"]
        S3["Amazon S3 / MinIO"]
        GCS["Google Cloud Storage"]
        Azure["Azure Blob Storage"]
        FileSystem["Local File System"]
    end
    
    Task -->|"Artifacts/Models"| StorageManager
    StorageManager -->|"get_local_copy / upload_file"| CacheManager
    CacheManager -->|"contextual caching"| CacheContext
    CacheContext -->|"backend access"| StorageHelper
    
    StorageHelper -->|"dispatch"| HttpDriver
    StorageHelper -->|"dispatch"| Boto3Driver
    StorageHelper -->|"dispatch"| GCSDriver
    StorageHelper -->|"dispatch"| AzureDriver
    StorageHelper -->|"dispatch"| FileDriver
    
    HttpDriver --> HTTP
    Boto3Driver --> S3
    GCSDriver --> GCS
    AzureDriver --> Azure
    FileDriver --> FileSystem
```

**Sources:**
- `StorageHelper` definition: [clearml/storage/helper.py:447-447]()
- `StorageManager` definition: [clearml/storage/manager.py:20-20]()
- `CacheManager` and `CacheContext` definitions: [clearml/storage/cache.py:21-33]()

---

## Core Components

### StorageManager
`StorageManager` is the primary high-level API. It simplifies remote file interactions by automatically detecting the required backend and applying caching logic.

*   **`get_local_copy()`**: The most common method; it checks the local cache, downloads if necessary, and returns a local path [clearml/storage/manager.py:34-89]().
*   **`upload_file()`**: Uploads local files to a target URL, supporting background execution [clearml/storage/manager.py:91-121]().

### StorageHelper
`StorageHelper` acts as a factory and router. It parses URLs (e.g., `s3://`, `gs://`, `https://`) and selects the appropriate `_Driver` implementation [clearml/storage/helper.py:447-542]().

### CacheManager & CacheContext
`CacheManager` manages local storage for remote files. It uses `CacheContext` to separate different types of cached data (e.g., "global", "certs", or task-specific contexts) [clearml/storage/cache.py:21-42](). It implements an LRU policy based on file count or disk space [clearml/storage/cache.py:204-288]().

---

## Data Flow: Remote File Retrieval
The following diagram illustrates the internal call sequence when a user requests a remote file.

```mermaid
sequenceDiagram
    participant U as User Code
    participant SM as StorageManager
    participant CM as CacheManager
    participant SH as StorageHelper
    participant D as _Driver (e.g. _Boto3Driver)

    U->>SM: get_local_copy(remote_url)
    SM->>CM: get_cache_manager(cache_context)
    CM->>CM: get_local_copy(remote_url)
    Note right of CM: Checks local disk for hashed URL
    alt File Cached
        CM-->>U: return local_path
    else Cache Miss
        CM->>SH: get(remote_url)
        SH->>D: download_to_file(remote_url, local_path)
        D->>D: auth & transfer
        D-->>CM: success
        CM->>CM: clean_cache() (LRU eviction)
        CM-->>U: return local_path
    end
```

**Sources:**
- Retrieval logic: [clearml/storage/manager.py:34-89]()
- Cache management logic: [clearml/storage/cache.py:47-90]()
- Driver download interface: [clearml/storage/helper.py:155-164]()

---

## Caching Strategies
ClearML supports two primary caching modes, configured via `clearml.conf`:

1.  **File Count Strategy**: The default mode, limiting the number of files per context (e.g., 100 files) [clearml/storage/cache.py:23-23]().
2.  **Disk Space Strategy**: A size-aware mode that monitors actual disk usage (`max_used_bytes`) and ensures a minimum amount of free space (`min_free_bytes`) [clearml/config/default/sdk.conf:10-20]().

For details, see **[Caching](#4.2)**.

---

## Configuration & Credentials
Storage behavior is primarily controlled through the `sdk.storage` section of the configuration [clearml/config/default/sdk.conf:4-65]().

Credentials for cloud backends can be provided in three ways:
1.  **Configuration File**: In the `aws.s3`, `google.storage`, or `azure.storage` sections [docs/clearml.conf:129-190]().
2.  **Environment Variables**: Standard variables like `AWS_ACCESS_KEY_ID` or `GOOGLE_APPLICATION_CREDENTIALS` [clearml/backend_config/bucket_config.py:159-174]().
3.  **Programmatic Setup**: Using `Task.setup_aws_upload`, `Task.setup_gcp_upload`, or `Task.setup_azure_upload` [clearml/backend_interface/setupuploadmixin.py:62-160]().

For details, see **[Storage Backends](#4.1)**.

---

## Utility Features
*   **Archive Extraction**: `StorageManager` can automatically extract `.zip` and `.tar.gz` files into the cache upon download [clearml/storage/manager.py:138-192]().
*   **Progress Reporting**: The system provides visual progress bars via `tqdm` for both uploads and downloads [clearml/storage/callbacks.py:14-90]().
*   **Path Substitution**: Allows remapping remote prefixes to local paths to handle different mount points across machines [docs/clearml.conf:22-34]().

**Sources:**
- Archive extraction: [clearml/storage/archive.py:1-40]()
- Progress callbacks: [clearml/storage/callbacks.py:135-218]()
- Config mapping: [clearml/storage/helper.py:202-205]()

---

# Page: Storage Backends

# Storage Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clearml/backend_config/bucket_config.py](clearml/backend_config/bucket_config.py)
- [clearml/backend_config/utils.py](clearml/backend_config/utils.py)
- [clearml/backend_interface/metrics/events.py](clearml/backend_interface/metrics/events.py)
- [clearml/backend_interface/setupuploadmixin.py](clearml/backend_interface/setupuploadmixin.py)
- [clearml/config/__init__.py](clearml/config/__init__.py)
- [clearml/config/default/sdk.conf](clearml/config/default/sdk.conf)
- [clearml/storage/archive.py](clearml/storage/archive.py)
- [clearml/storage/cache.py](clearml/storage/cache.py)
- [clearml/storage/callbacks.py](clearml/storage/callbacks.py)
- [clearml/storage/filepaths.py](clearml/storage/filepaths.py)
- [clearml/storage/helper.py](clearml/storage/helper.py)
- [clearml/storage/manager.py](clearml/storage/manager.py)
- [clearml/storage/url.py](clearml/storage/url.py)
- [clearml/storage/util.py](clearml/storage/util.py)
- [dev-requirements.txt](dev-requirements.txt)
- [docs/clearml.conf](docs/clearml.conf)
- [docs/trains.conf](docs/trains.conf)

</details>



This document details the storage backend architecture in ClearML, covering the abstraction layer that enables seamless interaction with S3, Google Cloud Storage (GCS), Azure Blob Storage, local filesystems, and HTTP servers.

## Overview

ClearML uses a multi-layered storage abstraction to decouple the SDK from specific storage protocols. The system is built around three main components:
1.  **StorageManager**: The public API for high-level operations (upload, download, listing) with integrated caching.
2.  **StorageHelper**: The internal dispatcher that selects and configures the appropriate driver based on URL schemes.
3.  **Drivers**: Concrete implementations of the `_Driver` abstract base class for specific protocols.

### System Architecture Diagram

The following diagram maps the Natural Language concepts of storage to the specific Code Entities responsible for them.

```mermaid
graph TD
    subgraph "Public API (Natural Language: User Interface)"
        SM["StorageManager [clearml/storage/manager.py]"]
    end

    subgraph "Abstraction Layer (Natural Language: Dispatcher)"
        SH["StorageHelper [clearml/storage/helper.py]"]
        CM["CacheManager [clearml/storage/cache.py]"]
    end

    subgraph "Code Entity Space: Drivers"
        HD["_HttpDriver"]
        BD["_Boto3Driver (S3)"]
        GD["_GoogleCloudStorageDriver"]
        AD["_AzureBlobServiceStorageDriver"]
        FD["_FileStorageDriver"]
    end

    SM -->|"uses"| CM
    SM -->|"uses"| SH
    SH -->|"dispatches to"| HD
    SH -->|"dispatches to"| BD
    SH -->|"dispatches to"| GD
    SH -->|"dispatches to"| AD
    SH -->|"dispatches to"| FD

    HD -.->|"Protocol"| P1["HTTP/HTTPS"]
    BD -.->|"Protocol"| P2["s3://"]
    GD -.->|"Protocol"| P3["gs://"]
    AD -.->|"Protocol"| P4["azure://"]
    FD -.->|"Protocol"| P5["file://"]
```

Sources: [clearml/storage/manager.py:20-32](), [clearml/storage/helper.py:109-188](), [clearml/storage/cache.py:21-32]().

## Storage Drivers Implementation

All backends inherit from the abstract `_Driver` class [clearml/storage/helper.py:109-192](), which defines the required interface for container management, object lifecycle, and stream handling.

### Common Driver Interface
| Method | Description |
| :--- | :--- |
| `get_container` | Retrieves or initializes a reference to a storage bucket/container [clearml/storage/helper.py:118-124](). |
| `upload_object` | Uploads a local file to the remote storage [clearml/storage/helper.py:175-183](). |
| `download_object` | Downloads a remote object to a local path with progress callbacks [clearml/storage/helper.py:155-164](). |
| `exists_file` | Checks for the existence of a specific object [clearml/storage/helper.py:190-191](). |
| `get_direct_access` | Returns a local path if the remote URL is directly accessible (e.g., shared drive) [clearml/storage/helper.py:151-152](). |

### Supported Backends

#### 1. AWS S3 (_Boto3Driver)
Interacts with Amazon S3 and S3-compatible services (MinIO, Ceph). It supports multipart uploads and complex credential chaining via `boto3`.
*   **Configuration**: Defined in `sdk.conf` under `aws.s3` [clearml/config/default/sdk.conf:119-148]().
*   **Credentials**: Managed via `S3BucketConfig` [clearml/backend_config/bucket_config.py:28-44]().

#### 2. Google Cloud Storage (_GoogleCloudStorageDriver)
Provides access to GCS buckets using service account JSONs or environment-based auth.
*   **Configuration**: Managed via `GSBucketConfigurations` [clearml/backend_config/bucket_config.py:71-72]().

#### 3. Azure Blob Storage (_AzureBlobServiceStorageDriver)
Supports Azure Blob containers using account keys, SAS tokens, or `DefaultAzureCredential` [clearml/storage/helper.py:89-98]().
*   **Configuration**: Defined via `AzureContainerConfig` [clearml/backend_config/bucket_config.py:72-74]().

#### 4. HTTP/HTTPS Driver (_HttpDriver)
A specialized driver for web-based resources. Unlike object stores, it focuses on robust downloading with retries and authentication [clearml/storage/helper.py:239-245]().

Sources: [clearml/storage/helper.py:109-245](), [clearml/backend_config/bucket_config.py:28-110](), [clearml/config/default/sdk.conf:119-160]().

## Data Flow: Upload and Download

The `StorageManager` coordinates between the `CacheManager` and the `StorageHelper` to optimize file access.

### Download Logic (get_local_copy)
When a user requests a file via `StorageManager.get_local_copy()` [clearml/storage/manager.py:34-41]():
1.  **Direct Access Check**: The driver checks if the URL is a local file or a mounted network drive [clearml/storage/cache.py:64-70]().
2.  **Cache Lookup**: `CacheManager` checks if the file exists in the local cache directory [clearml/storage/cache.py:73-77]().
3.  **Driver Dispatch**: If not cached, `StorageHelper.get()` identifies the driver [clearml/storage/cache.py:53-56]().
4.  **Download**: The driver executes the transfer, often using `DownloadProgressReport` for UI feedback [clearml/storage/callbacks.py:191-200]().

### Upload Logic (upload_file)
When `StorageManager.upload_file()` is called [clearml/storage/manager.py:91-115]():
1.  **Helper Resolution**: `StorageHelper` creates a driver instance for the destination URL [clearml/storage/cache.py:99]().
2.  **Execution**: The driver performs the upload (synchronously or via a `ThreadPool` if `wait_for_upload=False`) [clearml/storage/cache.py:100-105]().

```mermaid
sequenceDiagram
    participant User as User Code
    participant SM as StorageManager
    participant CM as CacheManager
    participant SH as StorageHelper
    participant DR as _Driver (e.g. _Boto3Driver)

    User->>SM: get_local_copy(remote_url)
    SM->>CM: get_local_copy(remote_url)
    CM->>SH: get(remote_url)
    SH-->>CM: returns Driver Instance
    CM->>DR: get_direct_access(remote_url)
    alt is direct access
        DR-->>User: return local path
    else is not cached
        CM->>DR: download_to_file(local_cache_path)
        DR->>DR: perform transfer
        DR-->>CM: success
        CM-->>User: return local_cache_path
    end
```

Sources: [clearml/storage/manager.py:34-121](), [clearml/storage/cache.py:47-90](), [clearml/storage/helper.py:151-164]().

## Configuration and Credentials

ClearML uses a hierarchical configuration for storage backends. Credentials can be provided in `clearml.conf` or dynamically via code.

### Configuration Structure
*   **Global Defaults**: Set in the `sdk.conf` or `clearml.conf` under `sdk.aws.s3`, `sdk.google.storage`, etc. [clearml/config/default/sdk.conf:119-160]().
*   **Bucket-Specific Overrides**: Users can define specific credentials for individual buckets in the `credentials` list [clearml/backend_config/bucket_config.py:139-152]().
*   **Runtime Setup**: The `SetupUploadMixin` allows tasks to configure upload destinations programmatically via `setup_aws_upload`, `setup_gcp_upload`, or `setup_azure_upload` [clearml/backend_interface/setupuploadmixin.py:62-162]().

### Path Substitution
The system supports `path_substitution` in the configuration [docs/clearml.conf:22-34](). This allows replacing remote prefixes (e.g., `s3://`) with local ones (e.g., `file:///mnt/`) to bypass network transfers if data is already synchronized locally.

Sources: [clearml/backend_config/bucket_config.py:128-186](), [clearml/backend_interface/setupuploadmixin.py:13-162](), [docs/clearml.conf:22-78]().

## Progress Reporting

Transfer operations utilize the `ProgressReport` class [clearml/storage/callbacks.py:14-43]() and its specialized subclasses `UploadProgressReport` and `DownloadProgressReport`.
*   **Tqdm Integration**: If `tqdm` is installed, it is used to render progress bars in the console [clearml/storage/callbacks.py:74-90]().
*   **Chunking**: Reports are triggered based on configurable chunk sizes (default 5MB for uploads) [clearml/storage/callbacks.py:145-150]().

Sources: [clearml/storage/callbacks.py:14-172]().

---

# Page: Caching

# Caching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clearml/backend_interface/metrics/events.py](clearml/backend_interface/metrics/events.py)
- [clearml/config/__init__.py](clearml/config/__init__.py)
- [clearml/storage/archive.py](clearml/storage/archive.py)
- [clearml/storage/cache.py](clearml/storage/cache.py)
- [clearml/storage/callbacks.py](clearml/storage/callbacks.py)
- [clearml/storage/helper.py](clearml/storage/helper.py)
- [clearml/storage/manager.py](clearml/storage/manager.py)
- [clearml/storage/util.py](clearml/storage/util.py)
- [clearml/utilities/locks/constants.py](clearml/utilities/locks/constants.py)
- [clearml/utilities/locks/exceptions.py](clearml/utilities/locks/exceptions.py)
- [clearml/utilities/locks/portalocker.py](clearml/utilities/locks/portalocker.py)
- [clearml/utilities/locks/utils.py](clearml/utilities/locks/utils.py)
- [dev-requirements.txt](dev-requirements.txt)

</details>



This page documents the caching system in ClearML, which optimizes performance by storing local copies of remote files to avoid repeated downloads. The cache handles files from various storage backends including S3, Google Cloud Storage, Azure, and HTTP servers.

For information about the storage backends themselves, see [Storage Backends](#4.1).

## Caching System Architecture

The caching system in ClearML provides transparent access to remote files while maintaining a local cache to improve performance and reduce bandwidth usage. It is built around three main components: `StorageManager`, `CacheManager`, and `StorageHelper`.

### System Entity Map
The following diagram bridges the high-level concepts to the specific classes and functions in the codebase.

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        User["User Application"]
        Request["Download Request"]
        Logic["Cache Logic"]
        Disk["Local Storage"]
    end

    subgraph "Code Entity Space"
        SM["StorageManager (manager.py)"]
        CM["CacheManager (cache.py)"]
        CC["CacheContext (cache.py)"]
        SH["StorageHelper (helper.py)"]
        CL["Cache Cleanup (clean_cache)"]
    end

    User -->|"calls"| SM
    Request -->|"handled by"| SM
    SM -->|"delegates to"| CM
    CM -->|"manages"| CC
    CC -->|"interacts with"| SH
    CC -->|"triggers"| CL
    CL -->|"modifies"| Disk
```

Sources:
- [clearml/storage/manager.py:20-32]()
- [clearml/storage/cache.py:21-35]()
- [clearml/storage/helper.py:109-150]()

## Cache Organization

ClearML organizes its cache using **contexts**, which are essentially separate cache folders with independent size limits. Each context manages its own set of cached files.

### Directory Structure and Hashing
The cache system uses MD5 hashing of remote URLs to create unique filenames in the cache folder, preserving the original filename as a suffix to maintain readability and avoid collisions.

```mermaid
flowchart TD
    subgraph "Cache Directory Structure"
        CacheDir["Cache Directory (get_cache_dir)"] -->|"contains"| SMFolder["storage_manager/"]
        SMFolder -->|"contains contexts"| GlobalContext["global/"]
        SMFolder -->|"contains contexts"| CustomContext["custom_context/"]
        
        GlobalContext -->|"contains"| RemoteHashes["hashed_remote_urls"]
        GlobalContext -->|"contains"| ExtractedFolders["extracted_archive_folders"]
    end
    
    subgraph "Naming Logic (get_hashed_url_file)"
        URL["Remote URL"] -->|"md5_safe_hash"| Hash["32-char MD5"]
        URL -->|"split('/')[-1]"| OrigName["Original Filename"]
        Hash -->|"concat"| Result["{hash}.{quoted_name}"]
    end
```

Sources:
- [clearml/storage/cache.py:110-113]()
- [clearml/storage/cache.py:158-163]()
- [clearml/config/__init__.py:112-122]()

## Cache Management

### Cache Size Control (LRU Eviction)
ClearML manages the cache size by enforcing a maximum number of files per cache context (default is 100). When the limit is reached, the system performs a cleanup by deleting the least recently accessed files.

1.  **Check Limit**: Before downloading, `CacheContext.clean_cache()` is called if the file count exceeds `self._file_limit` [clearml/storage/cache.py:194-200]().
2.  **Sort by Access**: Files are sorted by their last access time (atime) [clearml/storage/cache.py:228-232]().
3.  **Filter Protected Files**: Files with active locks (prefixed with `.lock.`) are excluded from deletion [clearml/storage/cache.py:236-241]().
4.  **Eviction**: The oldest files are unlinked until the count is within limits [clearml/storage/cache.py:255-265]().

Sources:
- [clearml/storage/cache.py:23-27]()
- [clearml/storage/cache.py:194-288]()
- [clearml/storage/manager.py:124-135]()

### File Locking
The cache implements a file locking mechanism using the `portalocker` utility to prevent deletion of files currently being read or written by other processes.

-   **Lock Creation**: `CacheContext.lock_cache_folder` creates a lock file with the prefix `.lock.` and suffix `.clearml` [clearml/storage/cache.py:30-31]().
-   **Atomic Operations**: The system uses `open_atomic` for writing to ensure files aren't corrupted if a process crashes [clearml/utilities/locks/utils.py:27-69]()
-   **Platform Support**: `portalocker.py` provides cross-platform support using `msvcrt` for Windows and `fcntl` for POSIX systems [clearml/utilities/locks/portalocker.py:7-141]().

Sources:
- [clearml/storage/cache.py:290-350]()
- [clearml/utilities/locks/utils.py:71-117]()

## Core Caching Operations

### Getting a Local Copy
The primary function of the cache is providing local copies of remote files.

```mermaid
sequenceDiagram
    participant SM as StorageManager
    participant CC as CacheContext
    participant SH as StorageHelper
    participant Driver as StorageDriver

    SM->>CC: get_local_copy(remote_url)
    CC->>SH: get(remote_url)
    SH->>Driver: get_driver_direct_access()
    
    alt Direct Access (e.g. file://)
        Driver-->>CC: return local path
    else Needs Download
        CC->>CC: get_cache_file(remote_url)
        alt Cache Hit
            CC-->>SM: return cached_file
        else Cache Miss
            CC->>CC: clean_cache()
            CC->>SH: download_to_file(cached_file)
            SH->>Driver: download_object()
            Driver-->>CC: download complete
        end
    end
    CC-->>SM: return local_path
```

Sources:
- [clearml/storage/manager.py:34-88]()
- [clearml/storage/cache.py:47-90]()

### Archive Extraction
`StorageManager` supports automatic extraction of `.zip`, `.tar.gz`, and `.tgz` archives.

-   **Logic**: If `extract_archive=True`, the manager calls `_extract_to_cache` [clearml/storage/manager.py:71-87]().
-   **Security**: Extraction functions `extract_zip_archive` and `extract_tar_archive` include checks for path traversal and symlink escape vulnerabilities (CVE-2007-4559) [clearml/storage/archive.py:10-67]().
-   **Sanitization**: `flag_path_traversal_vulnerability` ensures files are extracted strictly within the target folder [clearml/storage/archive.py:70-91]().

Sources:
- [clearml/storage/manager.py:138-218]()
- [clearml/storage/archive.py:1-116]()

## Implementation Details

### Cache Path Substitution
ClearML supports URL substitutions for file server hosts, allowing the cache to resolve different aliases for the same physical server. This is handled by `_StorageHelper._apply_url_substitutions` during host resolution [clearml/storage/helper.py:202-206]().

### Filename Conformation
To support filesystems with strict filename length limits, `CacheContext._conform_filename` automatically truncates very long filenames while attempting to preserve the file extension [clearml/storage/cache.py:115-156]().

### Progress Reporting
Downloads and uploads utilize `ProgressReport` and its subclasses to provide feedback (optionally via `tqdm`).

-   **Uploads**: `UploadProgressReport` tracks byte chunks and calculates speed [clearml/storage/callbacks.py:135-190]().
-   **Downloads**: `DownloadProgressReport` tracks incoming stream data [clearml/storage/callbacks.py:191-219]().

Sources:
- [clearml/storage/callbacks.py:14-134]()

## Configuration Options

| Configuration Key | Default | Description |
|-------------------|---------|-------------|
| `storage.cache.default_cache_manager_size` | 100 | Default file limit per context [clearml/storage/cache.py:23]() |
| `CLEARML_CACHE_DIR` | (Env Var) | Base directory for all cached files [clearml/config/__init__.py:116]() |
| `network.file_upload_retries` | 3 | Retries for failed uploads [clearml/storage/manager.py:26]() |

Sources:
- [clearml/config/__init__.py:112-122]()
- [clearml/storage/manager.py:26]()

---

# Page: ML Framework Integration

# ML Framework Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clearml/binding/click_bind.py](clearml/binding/click_bind.py)
- [clearml/binding/fire_bind.py](clearml/binding/fire_bind.py)
- [clearml/binding/frameworks/__init__.py](clearml/binding/frameworks/__init__.py)
- [clearml/binding/frameworks/catboost_bind.py](clearml/binding/frameworks/catboost_bind.py)
- [clearml/binding/frameworks/fastai_bind.py](clearml/binding/frameworks/fastai_bind.py)
- [clearml/binding/frameworks/lightgbm_bind.py](clearml/binding/frameworks/lightgbm_bind.py)
- [clearml/binding/frameworks/pytorch_bind.py](clearml/binding/frameworks/pytorch_bind.py)
- [clearml/binding/frameworks/tensorflow_bind.py](clearml/binding/frameworks/tensorflow_bind.py)
- [clearml/binding/frameworks/xgboost_bind.py](clearml/binding/frameworks/xgboost_bind.py)
- [clearml/binding/gradio_bind.py](clearml/binding/gradio_bind.py)
- [clearml/binding/hydra_bind.py](clearml/binding/hydra_bind.py)
- [clearml/binding/joblib_bind.py](clearml/binding/joblib_bind.py)
- [clearml/binding/matplotlib_bind.py](clearml/binding/matplotlib_bind.py)
- [clearml/utilities/networking.py](clearml/utilities/networking.py)
- [clearml/utilities/plotlympl/mplexporter/exporter.py](clearml/utilities/plotlympl/mplexporter/exporter.py)
- [clearml/utilities/plotlympl/mpltools.py](clearml/utilities/plotlympl/mpltools.py)
- [clearml/utilities/plotlympl/renderer.py](clearml/utilities/plotlympl/renderer.py)

</details>



ClearML integrates with a wide variety of machine learning frameworks to provide automatic experiment tracking, model logging, and parameter capturing. This is achieved through a sophisticated system of **import hooks** and **monkey-patching** that intercepts framework-specific calls without requiring users to modify their original training code.

For information about storage backends used for model artifacts, see [Storage System](#4).

## Core Architecture: The Patching Mechanism

ClearML uses a non-intrusive monkey-patching approach to intercept framework operations. The central utility for this is `_patched_call`, which wraps original framework functions while maintaining a recursion guard to prevent infinite loops during tracking.

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        UserCode["User Code calls framework save/load"]
        AutoTrack["ClearML automatically tracks model"]
    end

    subgraph "Code Entity Space"
        FrameworkFn["Original Framework Function\n(e.g. torch.save)"]
        PatchedCall["_patched_call()\n[clearml/binding/frameworks/__init__.py]"]
        RecursionGuard["_recursion_guard\n[clearml/binding/frameworks/__init__.py]"]
        WeightsHandler["WeightsFileHandler\n[clearml/binding/frameworks/__init__.py]"]
        FrameworkBinding["Framework Binding Implementation\n(e.g. PatchPyTorchModelIO._save)"]
    end

    UserCode --> PatchedCall
    PatchedCall --> RecursionGuard
    RecursionGuard -- "First Entry" --> FrameworkBinding
    RecursionGuard -- "Recursive Call" --> FrameworkFn
    FrameworkBinding --> FrameworkFn
    FrameworkBinding --> WeightsHandler
    WeightsHandler --> AutoTrack
```

Sources: [clearml/binding/frameworks/__init__.py:21-43](), [clearml/binding/frameworks/__init__.py:58-65]()

## WeightsFileHandler

The `WeightsFileHandler` class is the primary interface between framework-specific bindings and ClearML's model management system. It handles the creation of `OutputModel` objects during saves and the restoration of `InputModel` files during loads.

*   **Pre/Post Callbacks**: Allows users to inject custom logic before or after a model is saved or loaded using `add_pre_callback` and `add_post_callback`.
*   **Model Information**: Encapsulates metadata in the `ModelInfo` class, including framework type, local paths, and task associations.

Sources: [clearml/binding/frameworks/__init__.py:76-103](), [clearml/binding/frameworks/__init__.py:125-171]()

## Framework Specific Bindings

ClearML provides specialized bindings for various frameworks, each handling unique aspects of that framework's execution model.

### 1. Deep Learning Frameworks
*   **PyTorch**: Intercepts `torch.save`, `torch.load`, and specialized runners like `mmcv` or `pytorch-lightning`. For details, see [PyTorch Integration](#5.1).
*   **TensorFlow/Keras**: Managed by `TensorflowBinding`. It captures Keras model saves, HParams, and redirects TensorBoard events to ClearML scalars. For details, see [TensorFlow Integration](#5.2).

Sources: [clearml/binding/frameworks/pytorch_bind.py:20-40](), [clearml/binding/frameworks/tensorflow_bind.py:36-58]()

### 2. Gradient Boosting & Scikit-Learn
*   **XGBoost/LightGBM/CatBoost**: Patches the `train` and `Booster.save_model` methods. It also injects a custom `ClearMLCallback` to report evaluation metrics during training iterations.
*   **Scikit-Learn**: Primarily tracked via `PatchedJoblib`, which intercepts `joblib.dump` and `joblib.load` to identify and log Scikit-Learn estimators.

Sources: [clearml/binding/frameworks/xgboost_bind.py:16-56](), [clearml/binding/joblib_bind.py:20-55]()

### 3. Argument & UI Frameworks
*   **Hydra/Click/Fire**: These bindings capture command-line arguments and configuration objects (like `OmegaConf`), mapping them to the Task's hyperparameter sections.
*   **Gradio**: The `PatchGradio` binding automatically handles external endpoint registration and root path configuration when running Gradio apps remotely.
*   **Matplotlib**: `PatchedMatplotlib` intercepts `plt.show()` and `figure.savefig()` to convert plots into interactive Plotly charts or static images in the ClearML UI.

Sources: [clearml/binding/hydra_bind.py:13-50](), [clearml/binding/click_bind.py:17-42](), [clearml/binding/fire_bind.py:37-80](), [clearml/binding/gradio_bind.py:12-62](), [clearml/binding/matplotlib_bind.py:20-113]()

## Framework Initialization Logic

When `Task.init()` is called, ClearML uses `PostImportHookPatching` to delay patching until the specific framework is actually imported by the user script. This ensures that ClearML does not introduce unnecessary overhead or dependencies.

```mermaid
flowchart LR
    subgraph "System Names"
        TaskInit["Task.init()"]
        ImportHook["Import Hook Registry"]
        FrameworkLoad["Framework Imported\n(e.g. import torch)"]
    end

    subgraph "Code Entities"
        PostImportHook["PostImportHookPatching\n[clearml/binding/import_bind.py]"]
        UpdateTask["update_current_task()\n(Framework Specific)"]
    end

    TaskInit --> PostImportHook
    PostImportHook --> ImportHook
    FrameworkLoad --> ImportHook
    ImportHook --> UpdateTask
```

Sources: [clearml/binding/frameworks/pytorch_bind.py:29-40](), [clearml/binding/frameworks/tensorflow_bind.py:38-58](), [clearml/binding/gradio_bind.py:41-49]()

## Child Pages

For deep technical details on specific framework implementations, refer to the following sub-pages:

*   [PyTorch Integration](#5.1) — Explains `pytorch_bind`, model save/load interception, and distributed training support.
*   [TensorFlow Integration](#5.2) — Covers `TensorflowBinding`, Keras callbacks, and TensorBoard-to-ClearML scalar conversion.
*   [Other Frameworks](#5.3) — Documentation for XGBoost, LightGBM, CatBoost, Scikit-learn (via Joblib), Hydra, Click, Fire, and Gradio.

---

# Page: PyTorch Integration

# PyTorch Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clearml/binding/click_bind.py](clearml/binding/click_bind.py)
- [clearml/binding/fire_bind.py](clearml/binding/fire_bind.py)
- [clearml/binding/frameworks/__init__.py](clearml/binding/frameworks/__init__.py)
- [clearml/binding/frameworks/catboost_bind.py](clearml/binding/frameworks/catboost_bind.py)
- [clearml/binding/frameworks/fastai_bind.py](clearml/binding/frameworks/fastai_bind.py)
- [clearml/binding/frameworks/lightgbm_bind.py](clearml/binding/frameworks/lightgbm_bind.py)
- [clearml/binding/frameworks/pytorch_bind.py](clearml/binding/frameworks/pytorch_bind.py)
- [clearml/binding/frameworks/tensorflow_bind.py](clearml/binding/frameworks/tensorflow_bind.py)
- [clearml/binding/frameworks/xgboost_bind.py](clearml/binding/frameworks/xgboost_bind.py)
- [clearml/binding/gradio_bind.py](clearml/binding/gradio_bind.py)
- [clearml/binding/hydra_bind.py](clearml/binding/hydra_bind.py)
- [clearml/binding/joblib_bind.py](clearml/binding/joblib_bind.py)
- [clearml/binding/matplotlib_bind.py](clearml/binding/matplotlib_bind.py)
- [clearml/utilities/networking.py](clearml/utilities/networking.py)
- [clearml/utilities/plotlympl/mplexporter/exporter.py](clearml/utilities/plotlympl/mplexporter/exporter.py)
- [clearml/utilities/plotlympl/mpltools.py](clearml/utilities/plotlympl/mpltools.py)
- [clearml/utilities/plotlympl/renderer.py](clearml/utilities/plotlympl/renderer.py)
- [examples/frameworks/pytorch-lightning/pytorch_lightning_example.py](examples/frameworks/pytorch-lightning/pytorch_lightning_example.py)
- [examples/frameworks/pytorch-lightning/requirements.txt](examples/frameworks/pytorch-lightning/requirements.txt)
- [examples/frameworks/pytorch/pytorch_matplotlib.py](examples/frameworks/pytorch/pytorch_matplotlib.py)
- [examples/frameworks/pytorch/pytorch_tensorboard.py](examples/frameworks/pytorch/pytorch_tensorboard.py)
- [examples/frameworks/pytorch/tensorboard_toy_pytorch.py](examples/frameworks/pytorch/tensorboard_toy_pytorch.py)
- [examples/frameworks/tensorflow/legacy/tensorboard_pr_curve.py](examples/frameworks/tensorflow/legacy/tensorboard_pr_curve.py)
- [examples/frameworks/tensorflow/legacy/tensorboard_toy.py](examples/frameworks/tensorflow/legacy/tensorboard_toy.py)
- [examples/frameworks/tensorflow/legacy/tensorflow_eager.py](examples/frameworks/tensorflow/legacy/tensorflow_eager.py)
- [examples/frameworks/tensorflow/legacy/tensorflow_mnist_with_summaries.py](examples/frameworks/tensorflow/legacy/tensorflow_mnist_with_summaries.py)
- [examples/frameworks/tensorflow/tensorboard_pr_curve.py](examples/frameworks/tensorflow/tensorboard_pr_curve.py)

</details>



This page documents ClearML's integration with PyTorch, explaining how it automatically tracks PyTorch models, weights, training metrics, and manages model versioning with minimal code changes.

## Overview

ClearML's PyTorch integration works by patching core PyTorch functions to automatically track models when they're saved or loaded. This patching is transparent to users, requiring no code changes to existing PyTorch projects while providing robust tracking capabilities.

```mermaid
flowchart TD
    subgraph "PyTorch Code"
        PyCode["User Code"] --> TorchSave["torch.save()"]
        PyCode --> TorchLoad["torch.load()"] 
        PyCode --> PyLightning["PyTorch Lightning"]
        PyLightning --> LightningSave["trainer.save_checkpoint()"]
    end

    subgraph "ClearML Patching Layer"
        TorchSave --> PatchedSave["PatchPyTorchModelIO._save()"]
        TorchLoad --> PatchedLoad["PatchPyTorchModelIO._load()"]
        LightningSave --> PatchedLightningSave["Patched save_checkpoint"]
    end

    subgraph "ClearML Core"
        PatchedSave --> WeightsHandler["WeightsFileHandler"]
        PatchedLoad --> WeightsHandler
        PatchedLightningSave --> WeightsHandler
        WeightsHandler --> Task["ClearML Task"]
        WeightsHandler --> Storage["StorageManager"]
    end
```

Sources: [clearml/binding/frameworks/pytorch_bind.py:21-352](), [clearml/binding/frameworks/__init__.py:59-101]()

## Integration Mechanism

### How Patching Works

ClearML uses a mechanism called "function patching" to intercept calls to PyTorch's save and load functions. This patching occurs automatically when a ClearML task is initialized.

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant PyTorch as "PyTorch"
    participant ClearML as "ClearML Patching Layer"
    participant Task as "ClearML Task"
    participant Storage as "ClearML Storage"
    
    User->>Task: Task.init()
    Task->>ClearML: update_current_task()
    ClearML->>PyTorch: Patch torch.save/load
    User->>PyTorch: torch.save(model, path)
    PyTorch->>ClearML: Call patched function
    ClearML->>PyTorch: Execute original save
    PyTorch-->>User: Return result
    ClearML->>Storage: Upload/register model
    ClearML->>Task: Log model information
```

Sources: [clearml/binding/frameworks/pytorch_bind.py:29-37](), [clearml/binding/frameworks/pytorch_bind.py:42-84]()

### Initialization

The PyTorch integration is initialized when a `Task` is created and the framework binding system is activated via `PatchPyTorchModelIO.update_current_task` [clearml/binding/frameworks/pytorch_bind.py:29-40](). The patching occurs once per session and covers basic PyTorch functionality, framework extensions like PyTorch Lightning, and third-party libraries like MMCV.

## Model Saving Tracking

When you save a PyTorch model using `torch.save()`, ClearML automatically intercepts the call via `PatchPyTorchModelIO._save` [clearml/binding/frameworks/pytorch_bind.py:210-264]().

1. It allows the original save operation to complete.
2. It extracts the filename from the save operation.
3. It uses `WeightsFileHandler.create_output_model` to register the saved model with ClearML's model registry [clearml/binding/frameworks/__init__.py:346-547]().
4. Optionally uploads the model file to the configured storage location based on task settings.

Sources: [clearml/binding/frameworks/pytorch_bind.py:210-264](), [clearml/binding/frameworks/__init__.py:346-547]()

## Model Loading Tracking

When you load a PyTorch model using `torch.load()`, ClearML intercepts this via `PatchPyTorchModelIO._load` [clearml/binding/frameworks/pytorch_bind.py:266-307]().

1. Loads the model using the original PyTorch function.
2. Registers the loaded model as an input to the current task.
3. Connects the model metadata to the current experiment.

If running remotely, ClearML uses `WeightsFileHandler.restore_weights_file` to ensure the correct version of the model is downloaded and made available to the code [clearml/binding/frameworks/__init__.py:196-345]().

Sources: [clearml/binding/frameworks/pytorch_bind.py:266-307](), [clearml/binding/frameworks/__init__.py:196-345]()

## PyTorch Lightning Support

ClearML provides specialized integration with PyTorch Lightning through `_patch_lightning_io_internal` [clearml/binding/frameworks/pytorch_bind.py:123-181](). It handles both the `lightning` and `pytorch_lightning` packages.

### What's Captured

- **Trainer Methods**: Patches `Trainer.save_checkpoint` and `Trainer.restore` [clearml/binding/frameworks/pytorch_bind.py:150-160]().
- **Checkpoint Connector**: Patches `CheckpointConnector.save_checkpoint` and `CheckpointConnector.restore_training_state` to ensure all state transitions are logged [clearml/binding/frameworks/pytorch_bind.py:181-208]().
- **Distributed Training**: The integration respects process ranks to avoid duplicate logging in multi-GPU setups.

```mermaid
flowchart TD
    subgraph "PyTorch Lightning Code"
        UserCode["User Code"] --> Trainer["lightning.Trainer()"]
        Trainer --> Save["trainer.save_checkpoint()"]
        Trainer --> Restore["trainer.restore()"]
    end

    subgraph "ClearML Patching"
        LightningCheck["_patch_lightning_io_internal()"] --> PatchTrainer["Patch trainer methods"]
        PatchTrainer --> PatchSave["Patch save_checkpoint"]
        PatchTrainer --> PatchRestore["Patch restore"]
        PatchTrainer --> PatchConnector["Patch CheckpointConnector"]
    end

    Save --> PatchSave
    Restore --> PatchRestore
    PatchSave --> Handler["WeightsFileHandler"]
    PatchRestore --> Handler
```

Sources: [clearml/binding/frameworks/pytorch_bind.py:123-208]()

## MMCV Support

ClearML extends its patching to support MMCV, a computer vision library commonly used with PyTorch. It patches `epoch_based_runner.save_checkpoint` and `iter_based_runner.save_checkpoint` [clearml/binding/frameworks/pytorch_bind.py:95-107](). This ensures that models saved via the MMCV runner system are correctly captured as Task output models.

Sources: [clearml/binding/frameworks/pytorch_bind.py:86-121]()

## Weights File Handler

The `WeightsFileHandler` class is a central component that manages model registration, storage, and retrieval across all framework integrations.

| Feature | Description |
| :--- | :--- |
| **Pre/Post Callbacks** | Allows users to hook into save/load events to modify filenames or metadata [clearml/binding/frameworks/__init__.py:126-172](). |
| **Model Registration** | Creates `OutputModel` or `InputModel` objects and associates them with the `Task` [clearml/binding/frameworks/__init__.py:346-430](). |
| **Storage Dispatch** | Works with `StorageManager` to handle physical file transfers to S3, GS, Azure, or local paths. |

```mermaid
flowchart LR
    subgraph "Framework Bindings"
        PyTorch["PatchPyTorchModelIO"]
        TF["TensorflowBinding"]
        XGB["PatchXGBoostModelIO"]
    end

    subgraph "WeightsFileHandler"
        Create["create_output_model()"]
        Restore["restore_weights_file()"]
        Callbacks["Callbacks System"]
    end

    subgraph "ClearML Core"
        ModelRegistry["Model Registry"]
        Storage["StorageManager"]
        Task["Task"]
    end

    PyTorch --> Create
    TF --> Create
    XGB --> Create

    Create --> ModelRegistry
    Create --> Storage
    Create --> Task
    Restore --> Task
```

Sources: [clearml/binding/frameworks/__init__.py:59-548](), [clearml/binding/frameworks/tensorflow_bind.py:36-58](), [clearml/binding/frameworks/xgboost_bind.py:16-100]()

## TensorBoard Integration

While PyTorch provides its own `SummaryWriter`, ClearML intercepts these logs through the `TensorflowBinding` (which handles the underlying TensorBoard event format). If a PyTorch project uses TensorBoard for logging scalars or histograms, ClearML automatically captures these and displays them in the Results tab of the Task [clearml/binding/frameworks/tensorflow_bind.py:48-52]().

## Advanced Features

### Pre/Post Save/Load Callbacks

You can register custom callbacks that run before or after model saving or loading operations. This is useful for dynamically renaming models or injecting metadata:

```python
from clearml.binding.frameworks import WeightsFileHandler

def my_callback(action_type, model_info):
    # action_type is CallbackType.save or CallbackType.load
    print(f"Intercepted {action_type} for {model_info.local_model_path}")
    return model_info

WeightsFileHandler.add_pre_callback(my_callback)
```

Sources: [clearml/binding/frameworks/__init__.py:126-150](), [clearml/binding/frameworks/__init__.py:152-172]()

### Model Management Logic

The system distinguishes between `InputModel` (for `torch.load`) and `OutputModel` (for `torch.save`). For output models, ClearML tracks the framework as `Framework.pytorch` [clearml/binding/frameworks/pytorch_bind.py:255]() and automatically extracts model architecture details where possible.

Sources: [clearml/binding/frameworks/pytorch_bind.py:15-17](), [clearml/binding/frameworks/pytorch_bind.py:250-264]()

---

# Page: TensorFlow Integration

# TensorFlow Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clearml/binding/frameworks/fastai_bind.py](clearml/binding/frameworks/fastai_bind.py)
- [clearml/binding/frameworks/tensorflow_bind.py](clearml/binding/frameworks/tensorflow_bind.py)
- [clearml/binding/matplotlib_bind.py](clearml/binding/matplotlib_bind.py)
- [clearml/external/kerastuner.py](clearml/external/kerastuner.py)
- [clearml/utilities/plotlympl/mplexporter/exporter.py](clearml/utilities/plotlympl/mplexporter/exporter.py)
- [clearml/utilities/plotlympl/mpltools.py](clearml/utilities/plotlympl/mpltools.py)
- [clearml/utilities/plotlympl/renderer.py](clearml/utilities/plotlympl/renderer.py)
- [examples/frameworks/autokeras/requirements.txt](examples/frameworks/autokeras/requirements.txt)
- [examples/frameworks/fastai/requirements.txt](examples/frameworks/fastai/requirements.txt)
- [examples/frameworks/keras/requirements.txt](examples/frameworks/keras/requirements.txt)
- [examples/frameworks/kerastuner/keras_tuner_cifar.py](examples/frameworks/kerastuner/keras_tuner_cifar.py)
- [examples/frameworks/kerastuner/keras_tuner_cifar_legacy.py](examples/frameworks/kerastuner/keras_tuner_cifar_legacy.py)
- [examples/frameworks/kerastuner/requirements.txt](examples/frameworks/kerastuner/requirements.txt)

</details>



ClearML provides deep, automatic integration with TensorFlow and Keras, enabling experiment tracking, model management, and visualization capture with minimal code changes. The integration is primarily handled via runtime monkey-patching of TensorFlow's internal APIs and IO functions.

## TensorFlow Binding Mechanism

The `TensorflowBinding` class is the central coordinator for all TensorFlow-related interceptions. It manages the lifecycle of patches for reporting (metrics/scalars) and model IO (saving/loading).

```mermaid
flowchart TD
    subgraph "TensorflowBinding [clearml/binding/frameworks/tensorflow_bind.py]"
        Start["update_current_task()"]
        
        subgraph "Reporting Patches"
            P1["PatchSummaryToEventTransformer"]
            P2["PatchTensorFlowEager"]
            P3["EventTrainsWriter"]
        end
        
        subgraph "Model IO Patches"
            M1["PatchKerasModelIO"]
            M2["PatchTensorflowModelIO"]
            M3["PatchTensorflow2ModelIO"]
        end
    end

    Start --> P1 & P2 & P3
    Start --> M1 & M2 & M3
    
    P3 -->|"Intercepts"| TFE["tf.summary / TensorBoard Events"]
    M1 -->|"Intercepts"| KSM["model.save() / model.load_model()"]
    M2 -->|"Intercepts"| TFO["tf.train.Saver / tf.saved_model"]
```

The binding process is triggered during `Task.init()` and can be fine-tuned using the `auto_connect_frameworks` parameter [clearml/binding/frameworks/tensorflow_bind.py:36-58]().

### Key Binding Classes
*   **`TensorflowBinding`**: Orchestrates the patching of model IO and reporting [clearml/binding/frameworks/tensorflow_bind.py:36-44]().
*   **`EventTrainsWriter`**: A specialized writer that intercepts TensorBoard events and redirects them to the ClearML `Logger` [clearml/binding/frameworks/tensorflow_bind.py:284-300]().
*   **`WeightsGradientHistHelper`**: Manages the sampling and reporting of weight/gradient histograms to ensure UI performance while maintaining data fidelity [clearml/binding/frameworks/tensorflow_bind.py:82-96]().

Sources: [clearml/binding/frameworks/tensorflow_bind.py:36-96]()

## Automatic Metrics and TensorBoard Integration

ClearML intercepts TensorFlow summary writers to capture scalars, histograms, and images. This is achieved by patching the underlying event writing mechanism, ensuring that even if a user doesn't use the ClearML `Logger` directly, their `tf.summary` calls are recorded.

### Data Flow for Metrics
```mermaid
sequenceDiagram
    participant TF as TensorFlow/Keras
    participant EW as EventTrainsWriter
    participant WGH as WeightsGradientHistHelper
    participant CL as ClearML Logger
    
    TF->>EW: add_event(event)
    EW->>EW: _parse_summary(value)
    alt is Scalar
        EW->>CL: report_scalar()
    else is Histogram
        EW->>WGH: add_histogram()
        WGH->>CL: report_histogram()
    else is Image
        EW->>CL: report_image()
    end
```

The `EventTrainsWriter` handles the conversion of Protobuf messages (via `MessageToDict`) into ClearML-compatible formats [clearml/binding/frameworks/tensorflow_bind.py:284-350]().

Sources: [clearml/binding/frameworks/tensorflow_bind.py:284-400]()

## Keras and Keras Tuner Support

ClearML provides specific integration for Keras through `PatchKerasModelIO` and specialized callbacks for `keras-tuner`.

### Keras Tuner Integration
For hyperparameter optimization using Keras Tuner, ClearML offers the `ClearmlTunerCallback` and `ClearmlTunerLogger`. These classes ensure that every trial in a search is tracked as a sub-task or reported in a summary table [clearml/external/kerastuner.py:20-47]().

*   **`ClearmlTunerLogger`**: Inherits from `kerastuner.Logger` to report trial states and hyperparameter configurations directly to the ClearML Task [clearml/external/kerastuner.py:20-30]().
*   **`ClearmlTunerCallback`**: A standard Keras callback that reports a summary table of the best trials to the ClearML web UI after training ends [clearml/external/kerastuner.py:91-106]().

Sources: [clearml/external/kerastuner.py:20-124](), [examples/frameworks/kerastuner/keras_tuner_cifar.py:7-74]()

## Matplotlib to Plotly Conversion

A unique feature of the ClearML integration is the automatic conversion of Matplotlib plots (often used with TensorFlow for visualization) into interactive Plotly charts.

### Conversion Logic
When `PatchedMatplotlib` is active, it intercepts `plt.show()` and `figure.savefig()`. Instead of just saving a static image, it attempts to use the internal `plotlympl` engine to render the figure as a Plotly JSON object [clearml/binding/matplotlib_bind.py:66-118]().

```mermaid
flowchart LR
    subgraph "Matplotlib Patching [clearml/binding/matplotlib_bind.py]"
        MS["patched_show()"]
        MF["patched_figure_show()"]
    end

    subgraph "Renderer [clearml/utilities/plotlympl/]"
        PR["PlotlyRenderer"]
        MT["mpltools"]
    end

    MS & MF --> PR
    PR -->|"Uses"| MT
    PR -->|"Output"| PJSON["Plotly JSON"]
    PJSON -->|"Report"| Task["ClearML Task"]
```

*   **`PlotlyRenderer`**: Inherits from the `mplexporter` base class to translate Matplotlib primitives (lines, text, patches) into Plotly layout and data dictionaries [clearml/utilities/plotlympl/renderer.py:35-63]().
*   **`mpltools`**: Provides utility functions for coordinate transformation, color mapping (hex to RGB), and symbol conversion [clearml/utilities/plotlympl/mpltools.py:1-163]().

Sources: [clearml/binding/matplotlib_bind.py:66-147](), [clearml/utilities/plotlympl/renderer.py:35-108](), [clearml/utilities/plotlympl/mpltools.py:76-163]()

## Fastai Integration

ClearML also supports Fastai (which can run on top of different backends) by patching the `Recorder` class to capture losses and metrics [clearml/binding/frameworks/fastai_bind.py:23-40]().

*   **`PatchFastaiV1` / `PatchFastaiV2`**: Depending on the version, these classes hook into `Recorder.on_epoch_end` and `Recorder.on_batch_end` to report training progress [clearml/binding/frameworks/fastai_bind.py:41-72]().
*   **Gradient Tracking**: Fastai integration includes automatic gradient statistics reporting (norms, means, medians) during the backward pass [clearml/binding/frameworks/fastai_bind.py:89-139]().

Sources: [clearml/binding/frameworks/fastai_bind.py:23-180]()

---

# Page: Other Frameworks

# Other Frameworks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clearml/binding/click_bind.py](clearml/binding/click_bind.py)
- [clearml/binding/fire_bind.py](clearml/binding/fire_bind.py)
- [clearml/binding/frameworks/__init__.py](clearml/binding/frameworks/__init__.py)
- [clearml/binding/frameworks/catboost_bind.py](clearml/binding/frameworks/catboost_bind.py)
- [clearml/binding/frameworks/lightgbm_bind.py](clearml/binding/frameworks/lightgbm_bind.py)
- [clearml/binding/frameworks/megengine_bind.py](clearml/binding/frameworks/megengine_bind.py)
- [clearml/binding/frameworks/pytorch_bind.py](clearml/binding/frameworks/pytorch_bind.py)
- [clearml/binding/frameworks/xgboost_bind.py](clearml/binding/frameworks/xgboost_bind.py)
- [clearml/binding/gradio_bind.py](clearml/binding/gradio_bind.py)
- [clearml/binding/hydra_bind.py](clearml/binding/hydra_bind.py)
- [clearml/binding/joblib_bind.py](clearml/binding/joblib_bind.py)
- [clearml/binding/jsonargs_bind.py](clearml/binding/jsonargs_bind.py)
- [clearml/utilities/networking.py](clearml/utilities/networking.py)
- [examples/frameworks/hydra/config_files/config.yaml](examples/frameworks/hydra/config_files/config.yaml)
- [examples/frameworks/hydra/hydra_example.py](examples/frameworks/hydra/hydra_example.py)
- [examples/frameworks/hydra/requirements.txt](examples/frameworks/hydra/requirements.txt)
- [examples/frameworks/jsonargparse/jsonargparse_nested_namespaces.py](examples/frameworks/jsonargparse/jsonargparse_nested_namespaces.py)
- [examples/frameworks/jsonargparse/pytorch_lightning_cli.py](examples/frameworks/jsonargparse/pytorch_lightning_cli.py)
- [examples/frameworks/jsonargparse/pytorch_lightning_cli.yml](examples/frameworks/jsonargparse/pytorch_lightning_cli.yml)
- [examples/frameworks/jsonargparse/pytorch_lightning_cli_old.py](examples/frameworks/jsonargparse/pytorch_lightning_cli_old.py)
- [examples/frameworks/jsonargparse/pytorch_lightning_cli_old.yml](examples/frameworks/jsonargparse/pytorch_lightning_cli_old.yml)
- [examples/frameworks/jsonargparse/requirements.txt](examples/frameworks/jsonargparse/requirements.txt)
- [examples/frameworks/lightgbm/lightgbm_example.py](examples/frameworks/lightgbm/lightgbm_example.py)
- [examples/frameworks/lightgbm/requirements.txt](examples/frameworks/lightgbm/requirements.txt)
- [examples/frameworks/megengine/megengine_mnist.py](examples/frameworks/megengine/megengine_mnist.py)
- [examples/frameworks/megengine/requirements.txt](examples/frameworks/megengine/requirements.txt)
- [examples/frameworks/openmmlab/openmmlab_cifar10.py](examples/frameworks/openmmlab/openmmlab_cifar10.py)
- [examples/frameworks/openmmlab/requirements.txt](examples/frameworks/openmmlab/requirements.txt)
- [examples/frameworks/pytorch/pytorch_model_update.py](examples/frameworks/pytorch/pytorch_model_update.py)
- [examples/frameworks/scikit-learn/sklearn_joblib_example.py](examples/frameworks/scikit-learn/sklearn_joblib_example.py)
- [examples/frameworks/scikit-learn/sklearn_matplotlib_example.py](examples/frameworks/scikit-learn/sklearn_matplotlib_example.py)
- [examples/frameworks/xgboost/xgboost_metrics.py](examples/frameworks/xgboost/xgboost_metrics.py)
- [examples/frameworks/xgboost/xgboost_sample.py](examples/frameworks/xgboost/xgboost_sample.py)

</details>



This page documents ClearML's integration with various machine learning frameworks beyond PyTorch and TensorFlow. While ClearML has dedicated integrations for PyTorch ([PyTorch Integration]()) and TensorFlow ([TensorFlow Integration]()), it also supports many other popular frameworks through similar mechanisms. These integrations enable automatic logging of models, hyperparameters, and metrics with minimal code changes.

## Integration Architecture

ClearML uses a patching mechanism to automatically track models and metrics from different ML frameworks. This approach allows for seamless integration without requiring users to modify their existing code extensively.

```mermaid
flowchart TD
    subgraph "User Code"
        UserCode["ML Model Training"]
    end
    
    subgraph "Framework Calls"
        SaveModel["framework.save_model()"]
        LoadModel["framework.load_model()"]
        Train["framework.train()"]
    end
    
    subgraph "ClearML Framework Binding"
        Patching["Patched Functions"]
        WeightsHandler["WeightsFileHandler"]
        Callbacks["Callbacks System"]
    end
    
    subgraph "ClearML Core"
        Task["Task"]
        Logger["Logger"]
        Models["Model Repository"]
    end
    
    UserCode --> SaveModel
    UserCode --> LoadModel
    UserCode --> Train
    
    SaveModel --> Patching
    LoadModel --> Patching
    Train --> Patching
    
    Patching --> WeightsHandler
    Patching --> Callbacks
    
    WeightsHandler --> Models
    Callbacks --> Logger
    
    Models --> Task
    Logger --> Task
```

Sources:
- [clearml/binding/frameworks/__init__.py:59-173]()
- [clearml/binding/frameworks/__init__.py:196-548]()

### Patching Mechanism

ClearML employs a technique called "monkey patching" to intercept calls to framework functions. This allows it to track models and metrics without requiring explicit logging code. The `_patched_call` utility ensures that recursive calls within a framework do not trigger multiple tracking events by using a thread-local recursion guard.

```mermaid
flowchart LR
    Original["Original Function"] --> Patched["_patched_call()"]
    Patched --> GuardCheck["Check _recursion_guard"]
    GuardCheck -->|"Already in patched function"| Original
    GuardCheck -->|"First call"| SetGuard["Set _recursion_guard[ident]"]
    SetGuard --> PatchedImpl["Call patched_fn"]
    PatchedImpl --> ClearGuard["Pop _recursion_guard[ident]"]
    PatchedImpl --> Original
    PatchedImpl --> ClearMLFunc["ClearML Tracking Functions"]
    ClearMLFunc --> Task["Task"]
```

Sources:
- [clearml/binding/frameworks/__init__.py:21-43]()
- [clearml/binding/frameworks/xgboost_bind.py:42-51]()
- [clearml/binding/frameworks/catboost_bind.py:41-47]()

### WeightsFileHandler

The central component that manages model file tracking is the `WeightsFileHandler` class. This class:

1. Intercepts model saving/loading operations.
2. Creates entries in the model repository via `create_output_model`.
3. Provides hooks for pre and post processing via `add_pre_callback` and `add_post_callback`.
4. Restores weights files for remote execution using `restore_weights_file`.

Sources:
- [clearml/binding/frameworks/__init__.py:59-173]()
- [clearml/binding/frameworks/__init__.py:196-204]()

## Boosting Frameworks

### XGBoost Integration

ClearML automatically tracks XGBoost models and metrics by patching the `xgboost.Booster` class and the `xgboost.train` function.

Key features:
- Tracks model files via `bst.save_model` and `bst.load_model`.
- Logs evaluation metrics during training using a generated `ClearMLCallback` (inheriting from `xgboost.callback.TrainingCallback`).
- Supports multi-metric tracking by reporting scalars to the ClearML `Logger`.

Sources:
- [clearml/binding/frameworks/xgboost_bind.py:16-60]()
- [clearml/binding/frameworks/xgboost_bind.py:151-203]()

### CatBoost Integration

ClearML's CatBoost integration provides automatic tracking for `CatBoost`, `CatBoostClassifier`, `CatBoostRegressor`, and `CatBoostRanker`.

Key features:
- Supports model saving and loading by patching `CatBoost.save_model` and `CatBoost.load_model`.
- Tracks training metrics via a generated `ClearMLCallback` that implements `after_iteration`.
- Handles GPU training scenarios with fallback logic if metrics logging is not supported.

Sources:
- [clearml/binding/frameworks/catboost_bind.py:12-51]()
- [clearml/binding/frameworks/catboost_bind.py:128-153]()

## Deep Learning and Specialized Frameworks

### PyTorch Lightning Integration

ClearML tightly integrates with PyTorch Lightning, tracking experiment metrics, callbacks, and model checkpoints. It handles both the legacy `pytorch_lightning` and the modern `lightning` package names.

Key features:
- Tracks model save/load operations via `Trainer.save_checkpoint` and `Trainer.restore`.
- Works with Lightning's `CheckpointConnector` (both public and protected versions).
- Automatically patches `save_checkpoint` and `load_checkpoint` within the connector to ensure all checkpoints are captured in the ClearML Model Repository.

Sources:
- [clearml/binding/frameworks/pytorch_bind.py:123-180]()

### MegEngine Integration

ClearML provides integration for MegEngine, patching model save and load operations.

Key features:
- Patches `megengine.save` and `megengine.load` via `PatchMegEngineModelIO`.
- Automatically associates saved `.pkl` files with the ClearML Task.

Sources:
- [clearml/binding/frameworks/megengine_bind.py:12-32]()
- [examples/frameworks/megengine/megengine_mnist.py:95-101]()

## Command-Line and Parameter Handling

### Hydra, Click, and Fire Integration

ClearML intercepts various CLI frameworks to capture hyperparameters and enable remote execution overrides.

| Framework | Implementation Class | Key Patch Points |
| :--- | :--- | :--- |
| **Hydra** | `PatchHydra` | `internal_hydra.Hydra.run`, `utils_hydra.run_job` |
| **Click** | `PatchClick` | `Command.__init__`, `Command.parse_args`, `Context.__init__` |
| **Fire** | `PatchFire` | `fire.core._Fire`, `fire.core._CallAndUpdateTrace` |

Sources:
- [clearml/binding/hydra_bind.py:13-52]()
- [clearml/binding/click_bind.py:30-43]()
- [clearml/binding/fire_bind.py:64-80]()

### JsonArgParse Integration

`PatchJsonArgParse` supports sophisticated command-line argument handling, particularly popular in PyTorch Lightning applications. It flattens nested namespaces into ClearML Task parameters and handles `jsonargparse.Namespace` and `jsonargparse.Path` types.

Sources:
- [clearml/binding/jsonargs_bind.py:46-123]()
- [clearml/binding/jsonargs_bind.py:142-168]()

## Machine Learning Libraries

### Scikit-learn (via Joblib)

ClearML tracks scikit-learn models by patching Joblib's serialization mechanisms. It specifically targets `joblib.numpy_pickle` to intercept `_write_fileobject` and `_read_fileobject`.

Key features:
- Intercepts `joblib.dump` and `load` operations.
- Detects model framework (scikit-learn, XGBoost, etc.) via `PatchedJoblib.get_model_framework`.
- Supports the `sklearn.externals.joblib` variant for older scikit-learn versions.

Sources:
- [clearml/binding/joblib_bind.py:20-88]()
- [clearml/binding/joblib_bind.py:147-166]()

## UI and Serving Frameworks

### Gradio Integration

ClearML integrates with Gradio to facilitate the serving of models and interactive demos during remote execution.

Key features:
- Patches `gradio.blocks.Blocks.launch` to automatically configure `server_name`, `server_port`, and `root_path`.
- Uses `Task.request_external_endpoint` to obtain a valid URL for the Gradio interface when running on a ClearML Agent.
- Overrides `root_path` to match the ClearML proxy service format: `/service/{task_id}/`.

Sources:
- [clearml/binding/gradio_bind.py:12-49]()
- [clearml/binding/gradio_bind.py:74-93]()

## Summary of Framework Bindings

The following diagram maps the Natural Language framework names to their corresponding internal ClearML binding classes.

```mermaid
classDiagram
    class PatchBaseModelIO {
        <<abstract>>
        +update_current_task(task)
    }
    PatchBaseModelIO <|-- PatchXGBoostModelIO
    PatchBaseModelIO <|-- PatchCatBoostModelIO
    PatchBaseModelIO <|-- PatchMegEngineModelIO
    PatchBaseModelIO <|-- PatchLightGBMModelIO

    class CLI_Bindings {
        +PatchHydra
        +PatchClick
        +PatchFire
        +PatchJsonArgParse
    }

    class Serialization_Bindings {
        +PatchedJoblib
    }

    class UI_Bindings {
        +PatchGradio
    }

    PatchXGBoostModelIO : _patch_model_io()
    PatchCatBoostModelIO : _patch_model_io()
    PatchHydra : patch_hydra()
    PatchClick : patch()
    PatchedJoblib : patch_joblib()
    PatchGradio : patch_gradio()
```

Sources:
- [clearml/binding/frameworks/xgboost_bind.py:16-21]()
- [clearml/binding/frameworks/catboost_bind.py:12-15]()
- [clearml/binding/hydra_bind.py:13-29]()
- [clearml/binding/click_bind.py:17-30]()
- [clearml/binding/joblib_bind.py:20-32]()
- [clearml/binding/gradio_bind.py:12-23]()

---

# Page: Automation and Orchestration

# Automation and Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clearml/automation/__init__.py](clearml/automation/__init__.py)
- [clearml/automation/controller.py](clearml/automation/controller.py)
- [clearml/automation/hpbandster/bandster.py](clearml/automation/hpbandster/bandster.py)
- [clearml/automation/job.py](clearml/automation/job.py)
- [clearml/automation/optimization.py](clearml/automation/optimization.py)
- [clearml/automation/optuna/optuna.py](clearml/automation/optuna/optuna.py)
- [clearml/automation/parameters.py](clearml/automation/parameters.py)
- [clearml/automation/scheduler.py](clearml/automation/scheduler.py)
- [clearml/automation/trigger.py](clearml/automation/trigger.py)
- [clearml/backend_interface/task/populate.py](clearml/backend_interface/task/populate.py)
- [clearml/backend_interface/util.py](clearml/backend_interface/util.py)
- [clearml/binding/artifacts.py](clearml/binding/artifacts.py)
- [clearml/storage/hashing.py](clearml/storage/hashing.py)
- [clearml/utilities/hashing.py](clearml/utilities/hashing.py)
- [examples/scheduler/cron_example.py](examples/scheduler/cron_example.py)

</details>



ClearML's Automation and Orchestration capabilities provide a comprehensive framework for building, executing, and managing complex ML workflows. This page covers the core components that enable pipeline definition, task scheduling, hyperparameter optimization, and resource auto-scaling.

For information about Task management and execution, see [Task Management](#2).

## Overview of Automation Components

ClearML offers several automation components that work together to provide a complete MLOps automation solution:

```mermaid
graph TD
    subgraph "Pipelines"
        PC["PipelineController"] --> PCNode["PipelineController.Node"]
        PC --> PD["PipelineDecorator"]
    end
    
    subgraph "Scheduling"
        TS["TaskScheduler"] 
        TG["TriggerScheduler"]
    end
    
    subgraph "Optimization"
        HPO["HyperParameterOptimizer"] --> |uses| Obj["Objective"]
        HPO --> |strategies| GS["GridSearch"]
        HPO --> |strategies| RS["RandomSearch"]
        HPO --> |strategies| OO["OptimizerOptuna"]
        HPO --> |strategies| BOHB["OptimizerBOHB"]
        PAR["Parameters"] --> |types| UPR["UniformParameterRange"]
        PAR --> |types| DPR["DiscreteParameterRange"]
        PAR --> |types| UIPR["UniformIntegerParameterRange"]
        PAR --> |types| LUPR["LogUniformParameterRange"]
    end
    
    subgraph "Execution"
        CJ["ClearmlJob"]
        LCJ["LocalClearmlJob"]
    end
    
    subgraph "Scaling"
        AS["AutoScaler"] --> |uses| CD["CloudDriver"]
        CD --> |implementation| AWSD["AWSDriver"]
    end
    
    PC --> |executes via| CJ
    TS --> |executes via| CJ
    TG --> |executes via| CJ
    HPO --> |executes via| CJ
```

Sources: 
- [clearml/automation/__init__.py:1-29]()
- [clearml/automation/controller.py:43-124]()
- [clearml/automation/optimization.py:40-340]()
- [clearml/automation/job.py:25-106]()
- [clearml/automation/scheduler.py:21-104]()

## Pipeline Controller

The `PipelineController` is the centerpiece of ClearML's orchestration capabilities, allowing you to define, execute, and monitor complex DAG (Directed Acyclic Graph) workflows. It manages `Node` objects which represent individual steps in the pipeline [clearml/automation/controller.py:93-160]().

```mermaid
classDiagram
    class PipelineController {
        +__init__(name, project, ...)
        +set_default_execution_queue()
        +add_step(name, base_task_id, ...)
        +add_function_step(name, function, ...)
        +start()
        +stop()
        +wait()
    }
    
    class Node {
        +name: str
        +base_task_id: str
        +task_factory_func: Callable
        +queue: str
        +parents: list
        +parameters: dict
        +status: str
        +job: ClearmlJob
    }
    
    PipelineController *-- Node
    
    class ClearmlJob {
        +task: Task
        +launch(queue_name)
        +abort()
        +status()
        +wait()
    }
    
    Node --> ClearmlJob
```

Sources:
- [clearml/automation/controller.py:43-62]()
- [clearml/automation/controller.py:93-160]() 
- [clearml/automation/job.py:25-128]()

### Pipeline Execution Flow

The pipeline execution follows the dependency graph of nodes, where each node is typically cloned from a base task and enqueued for execution [clearml/automation/controller.py:44-49]().

```mermaid
graph TD
    subgraph "Pipeline Execution"
        A["Start Pipeline"] --> B["Initialize Controller"]
        B --> C["Define Pipeline Steps"]
        C --> D["Execute Pipeline"]
        D --> E["Monitor Execution"]
        E --> |Step Succeeded| F["Execute Dependent Steps"]
        E --> |Step Failed| G["Retry or Abort"]
        F --> E
        G --> E
        E --> |Pipeline Completed| H["End Pipeline"]
    end
```

Sources:
- [clearml/automation/controller.py:43-90]()

### Creating and Running a Pipeline

To create and run a pipeline, you define steps using `add_step` or `add_function_step`. Function steps utilize `CreateFromFunction` to automatically generate a Task from a Python function [clearml/automation/controller.py:77-77]().

For details, see [Pipelines](#6.1).

Sources:
- [clearml/automation/controller.py:43-160]()
- [clearml/backend_interface/task/populate.py:20-107]()

## Hyperparameter Optimization

ClearML provides a powerful framework for hyperparameter optimization through the `HyperParameterOptimizer` class, supporting various search strategies and objective definitions [clearml/automation/optimization.py:73-80]().

```mermaid
classDiagram
    class HyperParameterOptimizer {
        +__init__(base_task_id, hyper_parameters, objective_metric, ...)
        +start()
        +stop()
        +wait()
    }
    
    class SearchStrategy {
        +__init__(objective_metric)
    }
    
    class OptimizerOptuna {
        +objective(trial)
    }
    
    class OptimizerBOHB {
        +__init__(...)
    }
    
    HyperParameterOptimizer --> SearchStrategy
    SearchStrategy <|-- OptimizerOptuna
    SearchStrategy <|-- OptimizerBOHB
    
    class Objective {
        +__init__(title, series, order, extremum)
        +get_objective(task_id)
        +get_objective_sign()
    }
    
    HyperParameterOptimizer --> Objective
```

Sources:
- [clearml/automation/optimization.py:73-119]()
- [clearml/automation/optuna/optuna.py:128-163]()
- [clearml/automation/hpbandster/bandster.py:164-180]()

### Parameter Types

ClearML supports various parameter types for optimization, managed through the `Parameter` base class [clearml/automation/parameters.py:35-49]().

| Parameter Type | Description |
|----------------|-------------|
| `UniformParameterRange` | Continuous values in a range [clearml/automation/parameters.py:110-142]() |
| `DiscreteParameterRange` | Specific discrete values [clearml/automation/parameters.py:255-274]() |
| `UniformIntegerParameterRange` | Integer values in a range [clearml/automation/parameters.py:218-243]() |
| `LogUniformParameterRange` | Values sampled on a logarithmic scale [clearml/automation/parameters.py:169-206]() |

For details, see [Hyperparameter Optimization](#6.3).

Sources:
- [clearml/automation/parameters.py:35-274]()

## Task Scheduling

ClearML provides mechanisms for time-based and event-driven automation.

### Time-based Scheduling

The `TaskScheduler` allows you to schedule tasks using cron-like logic or recurring intervals [clearml/automation/scheduler.py:94-155]().

```mermaid
classDiagram
    class TaskScheduler {
        +add_task(name, base_task_id, queue, ...)
        +add_function(name, function, queue, ...)
    }
    
    class ScheduleJob {
        +recurring: bool
        +minute: float
        +hour: float
        +day: float
        +weekdays: list
    }
    
    TaskScheduler --> "many" ScheduleJob
```

Sources:
- [clearml/automation/scheduler.py:94-155]()
- [clearml/automation/__init__.py:11-11]()

### Event-based Scheduling

The `TriggerScheduler` allows tasks to be triggered based on events like model publication or dataset updates [clearml/automation/trigger.py:100-210]().

| Trigger Type | Description |
|--------------|-------------|
| `ModelTrigger` | Fires on model publish or archive [clearml/automation/trigger.py:100-108]() |
| `DatasetTrigger` | Fires on dataset completion or publish [clearml/automation/trigger.py:140-147]() |
| `TaskTrigger` | Fires on task status changes or metric thresholds [clearml/automation/trigger.py:198-210]() |

For details, see [Scheduling](#6.2).

Sources:
- [clearml/automation/trigger.py:16-210]()

## Auto Scaling

ClearML can automatically scale compute resources based on queue demand. The `AutoScaler` works with cloud drivers to provision and decommission workers [clearml/automation/job.py:77-92]().

For details, see [Auto Scaling](#6.4).

Sources:
- [clearml/automation/job.py:77-92]()
- [clearml/backend_interface/util.py:161-177]()

## Summary

ClearML's automation and orchestration suite enables the transformation of static experiments into dynamic, self-scaling production workflows. By combining `PipelineController` for DAGs, `HyperParameterOptimizer` for tuning, and `TaskScheduler`/`TriggerScheduler` for execution management, ClearML provides a unified interface for MLOps automation.

Sources:
- [clearml/automation/controller.py:43-49]()
- [clearml/automation/optimization.py:73-80]()
- [clearml/automation/scheduler.py:94-104]()

---

# Page: Pipelines

# Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clearml/automation/controller.py](clearml/automation/controller.py)
- [clearml/automation/job.py](clearml/automation/job.py)
- [clearml/backend_interface/task/populate.py](clearml/backend_interface/task/populate.py)
- [clearml/binding/artifacts.py](clearml/binding/artifacts.py)
- [clearml/storage/hashing.py](clearml/storage/hashing.py)
- [clearml/utilities/hashing.py](clearml/utilities/hashing.py)
- [examples/advanced/execute_remotely_example.py](examples/advanced/execute_remotely_example.py)
- [examples/advanced/multiple_tasks_single_process.py](examples/advanced/multiple_tasks_single_process.py)
- [examples/automation/manual_random_param_search_example.py](examples/automation/manual_random_param_search_example.py)
- [examples/automation/programmatic_orchestration.py](examples/automation/programmatic_orchestration.py)
- [examples/automation/toy_base_task.py](examples/automation/toy_base_task.py)
- [examples/distributed/subprocess_example.py](examples/distributed/subprocess_example.py)
- [examples/pipeline/decorated_pipeline_step_decorators.py](examples/pipeline/decorated_pipeline_step_decorators.py)
- [examples/pipeline/decorated_pipeline_step_functions.py](examples/pipeline/decorated_pipeline_step_functions.py)
- [examples/pipeline/full_tabular_data_process_pipeline_example.py](examples/pipeline/full_tabular_data_process_pipeline_example.py)
- [examples/pipeline/pipeline_from_decorator.py](examples/pipeline/pipeline_from_decorator.py)
- [examples/pipeline/pipeline_from_tasks.py](examples/pipeline/pipeline_from_tasks.py)
- [examples/pipeline/step2_data_processing.py](examples/pipeline/step2_data_processing.py)

</details>



Pipelines in ClearML are a powerful way to orchestrate machine learning workflows. A pipeline is a directed acyclic graph (DAG) of tasks, where each task represents a distinct step in your ML workflow. This guide explains how to build, configure, and manage pipelines in ClearML.

For information about task scheduling outside of pipelines, see [Scheduling](#6.2). For hyperparameter optimization, see [Hyperparameter Optimization](#6.3).

## Introduction to Pipelines

ClearML pipelines allow you to:
- Define complex workflows as directed acyclic graphs (DAGs) [clearml/automation/controller.py:46-47]().
- Connect tasks together with dependencies [clearml/automation/controller.py:102-103]().
- Pass data (artifacts, models, parameters) between pipeline steps [clearml/automation/controller.py:54-59]().
- Monitor execution flow and execution details [clearml/automation/controller.py:69-70]().
- Cache steps for faster re-execution [clearml/automation/controller.py:130-131]().
- Handle failures gracefully with retries and continuation policies [clearml/automation/controller.py:73-76]().

```mermaid
graph TD
    subgraph "ClearML Pipeline Structure"
        PC["PipelineController"] --> N1["Node (Pipeline Step)"]
        PC --> N2["Node (Pipeline Step)"]
        PC --> N3["Node (Pipeline Step)"]
        
        N1 --> J1["ClearmlJob"]
        N2 --> J2["ClearmlJob"]
        N3 --> J3["ClearmlJob"]
        
        J1 --> T1["Task"]
        J2 --> T2["Task"] 
        J3 --> T3["Task"]
    end
```

Sources: [clearml/automation/controller.py:43-160]()

## Pipeline Creation Methods

ClearML provides two primary ways to build pipelines: the **PipelineController** (imperative) and the **PipelineDecorator** (declarative).

### 1. PipelineController (Imperative)
Used for building pipelines by connecting existing Tasks or functions. This method is ideal for orchestrating complex DAGs where steps are already defined as ClearML Tasks.

```python
from clearml.automation import PipelineController

pipe = PipelineController(
    name="My Pipeline",
    project="My Project",
    version="1.0.0"
)
```
Sources: [clearml/automation/controller.py:219-347](), [examples/pipeline/pipeline_from_tasks.py:24-26]()

### 2. PipelineDecorator (Declarative)
Allows you to define a pipeline by decorating standard Python functions. ClearML automatically converts these functions into independent Tasks.

```python
from clearml import PipelineDecorator

@PipelineDecorator.component(return_values=["data"], cache=True)
def step_one(url):
    # logic here
    return "processed_data"

@PipelineDecorator.pipeline(name="my_pipeline", project="examples")
def my_pipeline_logic(url):
    data = step_one(url)
```
Sources: [examples/pipeline/pipeline_from_decorator.py:8-111](), [examples/pipeline/full_tabular_data_process_pipeline_example.py:4-174]()

## Pipeline Architecture

```mermaid
flowchart TD
    subgraph "Pipeline Components"
        PC["PipelineController"] --> DSS["add_step() / @component"]
        DSS --> PCR["Pipeline State Artifact"]
        PCR --> SE["Job Execution"]
        
        subgraph "Data Flow Entities"
            DF["${step_name.artifacts.name.url}"]
            PO["parameter_override"]
            AI["Artifact.get()"]
        end
        
        subgraph "Execution Logic"
            EM["PipelineController.start()"]
            CJ["ClearmlJob / LocalClearmlJob"]
            RF["retry_on_failure"]
            CF["continue_on_fail"]
        end
    end
```

Sources: [clearml/automation/controller.py:43-160](), [clearml/automation/job.py:25-123](), [clearml/binding/artifacts.py:204-210]()

## Adding Steps and Data Flow

Steps are represented by the `PipelineController.Node` class [clearml/automation/controller.py:93-160]().

### Referencing Step Outputs
ClearML uses a specific syntax to resolve dependencies and pass data between steps:
- `${step_name.artifacts.artifact_name.url}`: URL of a step's artifact [clearml/automation/controller.py:54-59]().
- `${step_name.id}`: The Task ID of the executed step.
- `${step_name.parameters.Args/param}`: Value of a specific hyperparameter.

### Step Configuration
The `add_step` method (or `@component` decorator) supports several execution parameters:

| Parameter | Description |
|-----------|-------------|
| `base_task_id` | The Task ID to clone for this step [clearml/automation/controller.py:97](). |
| `parents` | List of parent step names for DAG resolution [clearml/automation/controller.py:102-103](). |
| `execution_queue` | The queue where the cloned Task will be sent [clearml/automation/controller.py:100-101](). |
| `cache_executed_step`| If enabled, uses an existing Task if inputs match [clearml/automation/controller.py:130-131](). |
| `continue_on_fail` | If True, failures don't stop the whole pipeline [clearml/automation/controller.py:151](). |

Sources: [clearml/automation/controller.py:93-160](), [clearml/automation/controller.py:480-583]()

## Execution and Monitoring

### Local vs. Remote Execution
- **Local Execution**: Steps run as subprocesses or threads on the current machine using `LocalClearmlJob` [clearml/automation/job.py:251-255]().
- **Remote Execution**: The pipeline controller Task itself is enqueued. A ClearML Agent picks it up and manages the orchestration of other Tasks on the cluster [clearml/automation/controller.py:48-49]().

### Step Status Lifecycle
The `PipelineController` monitors the `valid_job_status` [clearml/automation/controller.py:81-90]():
- `pending`: Waiting for parents.
- `queued`: Sent to a ClearML Queue.
- `running`: Currently executing.
- `completed`: Finished successfully.
- `cached`: Skipped because a matching Task was found.
- `failed` / `aborted`: Execution stopped with error or manual intervention.

```mermaid
stateDiagram-v2
    [*] --> pending
    pending --> queued : Parents finished
    queued --> running : Agent picked up
    running --> completed : Success
    running --> failed : Error
    running --> aborted : Manual Stop
    pending --> cached : Match found in cache
    failed --> queued : retry_on_failure
```

Sources: [clearml/automation/controller.py:81-90](), [clearml/automation/job.py:144-160]()

## Implementation Details

### Task Cloning
When a step is ready, `PipelineController` clones the `base_task_id` [clearml/automation/controller.py:96-97](). It then applies `parameter_override` and `task_overrides` before enqueuing the new Task [clearml/automation/controller.py:106-111]().

### Step Caching
Caching is implemented by hashing the step's input parameters, configuration, and source code [clearml/automation/controller.py:60](). If a Task with the same hash and `completed` status is found in the project, the pipeline reuses its results [clearml/automation/job.py:366-401]().

### CreateFromFunction
When using the `PipelineDecorator` or `add_function_step`, ClearML uses `CreateFromFunction` to wrap Python code into a Task template [clearml/backend_interface/task/populate.py:26](). This includes capturing the function signature, default arguments, and required packages [clearml/backend_interface/task/populate.py:246-260]().

Sources: [clearml/automation/controller.py:43-160](), [clearml/automation/job.py:366-401](), [clearml/backend_interface/task/populate.py:20-62]()

## Advanced Configuration

### Retries and Callbacks
- **Retries**: Can be an integer or a callable `(PipelineController, Node, retries) -> bool` to determine if a step should restart [clearml/automation/controller.py:73-74]().
- **Status Callbacks**: `status_change_callbacks` allows executing logic when a node changes state [clearml/automation/controller.py:75]().

### Resource Management
You can set a global time limit for the entire pipeline using `set_pipeline_execution_time_limit` [clearml/automation/controller.py:471-477](), or per-step limits via the `timeout` parameter in the `Node` [clearml/automation/controller.py:104-105]().

Sources: [clearml/automation/controller.py:73-76](), [clearml/automation/controller.py:471-477]()

---

# Page: Scheduling

# Scheduling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clearml/automation/__init__.py](clearml/automation/__init__.py)
- [clearml/automation/scheduler.py](clearml/automation/scheduler.py)
- [clearml/automation/trigger.py](clearml/automation/trigger.py)
- [clearml/backend_interface/util.py](clearml/backend_interface/util.py)
- [examples/scheduler/cron_example.py](examples/scheduler/cron_example.py)
- [examples/scheduler/trigger_example.py](examples/scheduler/trigger_example.py)

</details>



This page explains ClearML's scheduling functionality, which allows users to run tasks based on time intervals (cron-like scheduling) or in response to events (event-based triggering). For information about hyperparameter optimization scheduling, see [Hyperparameter Optimization](6.3).

## Overview

ClearML provides two primary scheduling mechanisms:

1.  **`TaskScheduler`**: A time-based scheduler that executes tasks at specified intervals or on specific dates (similar to cron jobs) [[clearml/automation/scheduler.py:517-518]]().
2.  **`TriggerScheduler`**: An event-based scheduler that executes tasks in response to system events like model publishing, dataset updates, or metric thresholds [[clearml/automation/trigger.py:440-442]]().

Both schedulers inherit from `BaseScheduler` [[clearml/automation/scheduler.py:297-298]]() and operate as long-running services that can be executed locally or remotely on a ClearML agent.

## Scheduling System Architecture

The diagram below shows how the scheduling components associate with code entities and interact with the ClearML backend.

**Scheduling Code Entity Mapping**
```mermaid
graph TD
    User["User Script"] -->|"init"| TS["TaskScheduler (clearml.automation.TaskScheduler)"]
    User -->|"init"| TrS["TriggerScheduler (clearml.automation.TriggerScheduler)"]
    
    subgraph "Scheduling Logic"
        TS -->|"manages"| SJ["ScheduleJob (clearml.automation.scheduler.ScheduleJob)"]
        TrS -->|"manages"| BT["BaseTrigger (clearml.automation.trigger.BaseTrigger)"]
        SJ -->|"calls"| LJ["_launch_job()"]
        BT -->|"calls"| LJ
    end
    
    subgraph "Execution Pipeline"
        LJ -->|"clones"| TaskAPI["Task.clone()"]
        TaskAPI -->|"enqueues"| QAPI["Task.enqueue()"]
        QAPI -->|"Backend"| Server["ClearML Server (API)"]
    end
    
    Server -->|"pulls"| Agent["ClearML Agent"]
```
Sources: [clearml/automation/scheduler.py:517-520](), [clearml/automation/trigger.py:440-445](), [clearml/automation/scheduler.py:383-390]()

## TaskScheduler: Time-based Scheduling

The `TaskScheduler` allows you to schedule tasks to run at specific times, with support for intervals similar to cron jobs.

### Adding Tasks to the Schedule
The primary interface is `add_task()` [[clearml/automation/scheduler.py:539-540]](). It creates a `ScheduleJob` instance which stores the timing logic.

```python
from clearml.automation import TaskScheduler

scheduler = TaskScheduler()

# Run a task every day at 10:30am
scheduler.add_task(
    name='daily_training',
    schedule_task_id='<base_task_id>',
    queue='default',
    minute=30,
    hour=10,
    day=1,
    recurring=True,
)
```
Sources: [examples/scheduler/cron_example.py:13-24](), [clearml/automation/scheduler.py:539-618]()

### Scheduling Patterns
The `ScheduleJob.next()` method calculates the next execution time based on the following parameters [[clearml/automation/scheduler.py:162-260]]():

| Parameter | Type | Description |
| :--- | :--- | :--- |
| `minute` | `float` | Run every X minutes (if other fields are None) or at specific minute. |
| `hour` | `float` | Run every X hours or at specific hour. |
| `day` | `int` | Day of month or interval of days. |
| `weekdays` | `list` | List of strings (e.g., `['monday', 'friday']`). |
| `recurring` | `bool` | Whether to repeat the task after execution. |

### Starting the Scheduler
Schedulers can run locally or be offloaded to a queue:
*   **`start()`**: Runs the scheduler in the current process [[clearml/automation/scheduler.py:340-341]]().
*   **`start_remotely()`**: Creates a ClearML Task to run the scheduler itself on a remote agent [[clearml/automation/scheduler.py:313-314]]().

## TriggerScheduler: Event-based Scheduling

The `TriggerScheduler` monitors the ClearML backend for specific state changes and reacts by launching jobs.

### Trigger Types
The scheduler supports three specialized trigger classes:
1.  **`ModelTrigger`**: Monitors model objects for changes in `ready` (published) status or tags [[clearml/automation/trigger.py:100-105]]().
2.  **`DatasetTrigger`**: Monitors tasks with the `dataset` system tag and `data_processing` type [[clearml/automation/trigger.py:140-144]]().
3.  **`TaskTrigger`**: Monitors tasks for status changes (e.g., `completed`, `failed`) or metric values crossing thresholds [[clearml/automation/trigger.py:198-209]]().

### Configuration Example
```python
from clearml.automation import TriggerScheduler

trigger = TriggerScheduler(pooling_frequency_minutes=1.0)

# Trigger when a task's accuracy exceeds 0.95
trigger.add_task_trigger(
    name='high_accuracy_alert',
    schedule_task_id='<task_id>',
    trigger_project='examples',
    trigger_on_metric='accuracy',
    trigger_on_variant='total',
    trigger_on_threshold=0.95,
    trigger_on_sign='max'
)
```
Sources: [examples/scheduler/trigger_example.py:22-61](), [clearml/automation/trigger.py:488-538]()

## Internal Implementation and Data Flow

Both schedulers utilize a background thread to execute a `_step()` loop [[clearml/automation/scheduler.py:340-360]]().

**Internal Step Logic**
```mermaid
sequenceDiagram
    participant S as Scheduler Thread
    participant B as ClearML Backend
    participant J as ClearmlJob/Task
    
    loop Every sync_frequency
        S->>B: Query state (get_tasks/get_models)
        B-->>S: Return matching entities
        Note over S: Filter entities by _triggered_instances
        loop For each new match
            S->>S: _launch_job(job_config)
            S->>B: Task.clone(base_task_id)
            S->>B: Task.enqueue(queue_id)
            B-->>J: New Task Created
        end
        S->>B: Update Scheduler Task plots/stats
    end
```
Sources: [clearml/automation/scheduler.py:696-732](), [clearml/automation/trigger.py:540-608]()

### Key Classes
*   **`BaseScheduleJob`**: Base class for all scheduled entities, providing `to_dict()` and `verify()` logic [[clearml/automation/scheduler.py:35-44]]().
*   **`ExecutedJob`**: A helper class that wraps a `ClearmlJob` to monitor its execution status and enforce timeouts (`execution_limit_hours`) [[clearml/automation/scheduler.py:433-445]]().
*   **`BaseTrigger`**: Implements `build_query()`, which translates trigger parameters into backend API filters [[clearml/automation/trigger.py:17-33]]().

### Parameter Overrides
When a job is launched, the scheduler can inject dynamic values into the cloned task using `task_parameters` or `task_overrides` [[clearml/automation/scheduler.py:42-43]](). 
For triggers, special macros like `${model.id}`, `${dataset.id}`, or `${task.id}` are automatically resolved to the ID of the entity that tripped the trigger [[clearml/automation/trigger.py:101, 141, 199]]().

Sources: [clearml/automation/scheduler.py:35-118](), [clearml/automation/trigger.py:16-210](), [clearml/automation/scheduler.py:383-429]()

---

# Page: Hyperparameter Optimization

# Hyperparameter Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clearml/automation/hpbandster/bandster.py](clearml/automation/hpbandster/bandster.py)
- [clearml/automation/optimization.py](clearml/automation/optimization.py)
- [clearml/automation/optuna/optuna.py](clearml/automation/optuna/optuna.py)
- [clearml/automation/parameters.py](clearml/automation/parameters.py)
- [clearml/cli/data/__main__.py](clearml/cli/data/__main__.py)
- [clearml/cli/hpo/__init__.py](clearml/cli/hpo/__init__.py)
- [clearml/cli/hpo/__main__.py](clearml/cli/hpo/__main__.py)
- [clearml/cli/task/__main__.py](clearml/cli/task/__main__.py)
- [examples/frameworks/keras/keras_tensorboard.py](examples/frameworks/keras/keras_tensorboard.py)
- [examples/frameworks/keras/legacy/keras_tensorboard.py](examples/frameworks/keras/legacy/keras_tensorboard.py)
- [examples/frameworks/pytorch/pytorch_distributed_example.py](examples/frameworks/pytorch/pytorch_distributed_example.py)
- [examples/optimization/hyper-parameter-optimization/base_template_keras_simple.py](examples/optimization/hyper-parameter-optimization/base_template_keras_simple.py)
- [examples/optimization/hyper-parameter-optimization/hyper_parameter_optimizer.py](examples/optimization/hyper-parameter-optimization/hyper_parameter_optimizer.py)
- [examples/optimization/hyper-parameter-optimization/requirements.txt](examples/optimization/hyper-parameter-optimization/requirements.txt)

</details>



This document provides a technical overview of ClearML's hyperparameter optimization (HPO) capabilities. Hyperparameter optimization is the process of automatically tuning a model's hyperparameters to achieve optimal performance. ClearML offers a robust framework for defining, executing, and tracking hyperparameter optimization experiments via the `HyperParameterOptimizer` class and various search strategies.

## Overview

ClearML's HPO system operates by cloning a "template" Task and modifying its configuration (Args, Hyperparameters, or Configuration objects) before execution. It supports internal strategies like Grid and Random search, as well as external integrations with Optuna and HpBandSter.

### Code-to-System Mapping
The following diagram associates natural language concepts with specific code entities in the `clearml.automation` package.

```mermaid
graph TD
    subgraph "clearml.automation"
        HPO["HyperParameterOptimizer"] -- "uses" --> Strat["SearchStrategy"]
        HPO -- "monitors" --> Obj["Objective"]
        HPO -- "launches" --> Job["ClearmlJob"]
        
        Strat -- "samples" --> Param["Parameter"]
        
        subgraph "Strategies (SearchStrategy subclasses)"
            Grid["GridSearch"]
            Rand["RandomSearch"]
            Optuna["OptimizerOptuna"]
            BOHB["OptimizerBOHB"]
        end
        
        subgraph "Parameter Types (Parameter subclasses)"
            Discrete["DiscreteParameterRange"]
            Uniform["UniformParameterRange"]
            IntUniform["UniformIntegerParameterRange"]
            LogUniform["LogUniformParameterRange"]
        end
    end

    UserCode["User Script"] -- "instantiates" --> HPO
    Obj -- "queries" --> Backend["ClearML Server API"]
    Job -- "clones" --> Task["Task (Template)"]
```

Sources:
- [clearml/automation/optimization.py:58-79]()
- [clearml/automation/optimization.py:381-420]()
- [clearml/automation/parameters.py:35-42]()

## Key Components

### Objective Definition
The `Objective` class is responsible for sampling metrics from generated Tasks. It interfaces with the backend to retrieve scalar values reported by training jobs.

*   **Implementation**: It uses `Task._query_tasks` to fetch `last_metrics` for efficiency [clearml/automation/optimization.py:138-141]().
*   **Metric Selection**: Users specify a `title` and `series`. The `extremum` flag determines if the optimizer looks at the last reported value or the global min/max recorded during the Task's lifecycle [clearml/automation/optimization.py:100-107]().

### Parameter Ranges
Parameters are defined using the `Parameter` base class [clearml/automation/parameters.py:35](). Each range type implements `get_value()` for sampling and `to_list()` for exhaustive search (GridSearch).

| Class | Functionality | Source |
| :--- | :--- | :--- |
| `DiscreteParameterRange` | Samples from a provided list of values. | [clearml/automation/parameters.py:255-259]() |
| `UniformParameterRange` | Uniform random sampling between `min_value` and `max_value`. | [clearml/automation/parameters.py:110-122]() |
| `UniformIntegerParameterRange` | Samples integers; uses `round()` on steps. | [clearml/automation/parameters.py:216-221]() |
| `LogUniformParameterRange` | Samples in log space using a configurable `base` (default 10). | [clearml/automation/parameters.py:169-179]() |

### Search Strategies
All strategies inherit from `SearchStrategy` [clearml/automation/optimization.py:381]().

1.  **GridSearch**: Uses `itertools.product` on the results of `Parameter.to_list()` to generate every possible combination [clearml/automation/optimization.py:734-745]().
2.  **RandomSearch**: Repeatedly calls `Parameter.get_value()` to sample points [clearml/automation/optimization.py:804-811]().
3.  **OptimizerOptuna**: Wraps the `optuna` library. It translates ClearML `Parameter` ranges into Optuna `suggest_*` calls [clearml/automation/optuna/optuna.py:49-52](). It supports trial pruning via `trial.should_prune()` [clearml/automation/optuna/optuna.py:90-94]().
4.  **OptimizerBOHB**: Implements Bayesian Optimization and HyperBand. It maps ClearML parameters to `ConfigSpace` objects required by the `hpbandster` package [clearml/automation/hpbandster/bandster.py:212-225]().

Sources:
- [clearml/automation/optimization.py:721-725]()
- [clearml/automation/optuna/optuna.py:128-146]()
- [clearml/automation/hpbandster/bandster.py:164-180]()

## Implementation Details

### Data Flow and Task Lifecycle
The `HyperParameterOptimizer` runs a control loop in a background thread [clearml/automation/optimization.py:1153-1162]().

```mermaid
sequenceDiagram
    participant HPO as HyperParameterOptimizer
    participant SS as SearchStrategy
    participant CJ as ClearmlJob
    participant API as Backend API

    HPO->>SS: create_pool()
    SS->>SS: Generate next parameter set
    SS->>HPO: helper_create_job(base_task_id, overrides)
    HPO->>API: task.clone()
    API-->>HPO: new_task_id
    HPO->>API: task.edit_parameters(overrides)
    HPO->>CJ: launch(queue_name)
    CJ->>API: task.enqueue()
    
    loop Monitoring
        HPO->>CJ: is_stopped() / is_pending()
        HPO->>API: events.ScalarMetricsIterHistogramRequest
        API-->>HPO: Current Objective Value
        HPO->>SS: monitor_job(job)
    end
```

Sources:
- [clearml/automation/optimization.py:1255-1270]()
- [clearml/automation/optimization.py:539-555]()
- [clearml/automation/optimization.py:182-184]()

### Resource Management
*   **Concurrency**: Controlled by `max_number_of_concurrent_tasks`. The optimizer waits for slots to open before launching new jobs [clearml/automation/optimization.py:1020-1025]().
*   **Time Limits**: 
    *   `optimization_time_limit`: Total duration for the HPO Task [clearml/automation/optimization.py:1016]().
    *   `time_limit_per_job`: Limits individual Task execution time [clearml/automation/optimization.py:1034]().
*   **Cleanup**: `save_top_k_tasks_only` ensures that only high-performing Tasks remain active; others are automatically archived to save storage/clutter [clearml/automation/optimization.py:1029]().

## Usage

### Programmatic HPO
The primary interface is the `HyperParameterOptimizer` class.

```python
from clearml.automation import HyperParameterOptimizer, RandomSearch, DiscreteParameterRange

optimizer = HyperParameterOptimizer(
    base_task_id='template_id',
    hyper_parameters=[
        DiscreteParameterRange('Args/batch_size', values=[32, 64, 128])
    ],
    objective_metric_title='accuracy',
    objective_metric_series='total',
    objective_metric_sign='max',
    optimizer_class=RandomSearch,
    execution_queue='compute_queue',
    total_max_jobs=10
)
optimizer.start()
optimizer.wait()
```

Sources:
- [examples/optimization/hyper-parameter-optimization/hyper_parameter_optimizer.py:58-108]()

### CLI Interface
ClearML provides the `clearml-hpo` utility (aliased to `clearml.cli.hpo`) to run optimization without writing a control script.

```bash
clearml-param-search --task-id <template_id> \
  --params-search '{"name": "Args/lr", "type": "UniformParameterRange", "min_value": 0.001, "max_value": 0.1}' \
  --objective-metric-title "loss" --objective-metric-series "loss" \
  --objective-metric-sign "min" --optimizer-class "OptimizerOptuna"
```

Sources:
- [clearml/cli/hpo/__main__.py:33-132]()

## Advanced Strategies

### Optuna Integration
The `OptimizerOptuna` class [clearml/automation/optuna/optuna.py:128]() allows passing a custom `optuna_sampler` (e.g., `TPESampler`) and `optuna_pruner` (e.g., `MedianPruner`). It handles the conversion between ClearML's asynchronous Task execution and Optuna's trial-based functional interface [clearml/automation/optuna/optuna.py:42-125]().

### BOHB (Bayesian Optimization HyperBand)
`OptimizerBOHB` [clearml/automation/hpbandster/bandster.py:164]() uses a `_TrainsBandsterWorker` to manage the lifecycle of Tasks. It maps the `budget` concept in BOHB to Task iterations [clearml/automation/hpbandster/bandster.py:126-128]().

Sources:
- [clearml/automation/optuna/optuna.py:142-143]()
- [clearml/automation/hpbandster/bandster.py:69-83]()

---

# Page: Auto Scaling

# Auto Scaling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clearml/automation/auto_scaler.py](clearml/automation/auto_scaler.py)
- [clearml/automation/aws_driver.py](clearml/automation/aws_driver.py)
- [clearml/automation/cloud_driver.py](clearml/automation/cloud_driver.py)
- [clearml/automation/monitor.py](clearml/automation/monitor.py)
- [clearml/cli/config/__main__.py](clearml/cli/config/__main__.py)
- [examples/services/aws-autoscaler/aws_autoscaler.py](examples/services/aws-autoscaler/aws_autoscaler.py)
- [examples/services/aws-autoscaler/requirements.txt](examples/services/aws-autoscaler/requirements.txt)

</details>



Auto Scaling in ClearML provides dynamic provisioning and management of compute resources based on task queue workloads. This system automatically spins up new worker instances when tasks are waiting to be executed and terminates idle instances to optimize resource utilization and costs.

For information about task queues and how they integrate with the auto scaling system, see [Task Management]() and [Remote Execution]().

## Architecture

The Auto Scaling system consists of several core components that work together to provide dynamic resource management:

```mermaid
graph TD
    subgraph "ClearML Core"
        Tasks["Tasks"] --> Queues["Task Queues"]
    end
    
    subgraph "Auto Scaling System"
        AutoScaler["clearml.automation.auto_scaler.AutoScaler"] --> CloudDriver["clearml.automation.cloud_driver.CloudDriver"]
        AutoScaler --> Queues
        CloudDriver --> AWSDriver["clearml.automation.aws_driver.AWSDriver"]
        AutoScaler -- "uses" --> ScalerConfig["clearml.automation.auto_scaler.ScalerConfig"]
    end
    
    subgraph "Cloud Infrastructure"
        AWSDriver --> EC2["AWS EC2 Instances"]
    end
    
    subgraph "Worker Nodes"
        EC2 --> ClearMLAgent["clearml-agent daemon"]
        ClearMLAgent -- "polls" --> Queues
    end
```

Sources: [clearml/automation/auto_scaler.py:79-105](), [clearml/automation/cloud_driver.py:63-82](), [clearml/automation/aws_driver.py:24-49]()

### Key Components

1.  **AutoScaler**: The central component that monitors queues and manages worker instances [clearml/automation/auto_scaler.py:79-85]().
2.  **CloudDriver**: An abstract interface for cloud provider operations [clearml/automation/cloud_driver.py:63-82]().
3.  **AWSDriver**: AWS-specific implementation of the `CloudDriver` interface [clearml/automation/aws_driver.py:25-36]().
4.  **ScalerConfig**: Configuration for the auto scaler, including resource configurations and queue mappings [clearml/automation/auto_scaler.py:59-76]().

## Scaling Process

The auto scaling process follows a cyclical pattern of monitoring and resource adjustment:

```mermaid
flowchart TD
    Start["AutoScaler.start()"] --> Loop["AutoScaler.supervisor() loop"]
    Loop --> EnsureQueues["AutoScaler.ensure_queues()"]
    EnsureQueues --> GetWorkers["AutoScaler.get_workers()"]
    GetWorkers --> CheckQueues["Check queues for waiting tasks"]
    
    CheckQueues --> HasTasks{"Has waiting tasks?"}
    HasTasks -->|"Yes"| IdleWorkers{"Sufficient idle workers?"}
    HasTasks -->|"No"| CheckIdleTime["Check idle workers time"]
    
    IdleWorkers -->|"Yes"| MarkRequired["Mark workers as required"]
    IdleWorkers -->|"No"| DetermineResources["Determine required resources"]
    
    DetermineResources --> SpinUp["AWSDriver.spin_up_worker()"]
    SpinUp --> CheckIdleTime
    MarkRequired --> CheckIdleTime
    
    CheckIdleTime --> IdleTimeout{"Workers idle > threshold?"}
    IdleTimeout -->|"Yes"| SpinDown["AWSDriver.spin_down_worker()"]
    IdleTimeout -->|"No"| Sleep["Sleep polling_interval_time_min"]
    
    SpinDown --> Sleep
    Sleep --> Loop
```

Sources: [clearml/automation/auto_scaler.py:147-160](), [clearml/automation/auto_scaler.py:214-362]()

The `supervisor` method in the `AutoScaler` class implements this loop, periodically checking queues for waiting tasks and managing worker instances accordingly [clearml/automation/auto_scaler.py:214-220]().

### Worker Provisioning Process

When a new worker needs to be provisioned, the system follows this sequence:

```mermaid
sequenceDiagram
    participant AS as AutoScaler
    participant CD as CloudDriver
    participant AWS as AWSDriver
    participant EC2 as AWS EC2
    participant VM as Virtual Machine
    
    AS->>CD: spin_up_worker(resource_conf, worker_prefix, queue, task_id)
    CD->>AWS: spin_up_worker(...)
    AWS->>AWS: gen_user_data(worker_prefix, queue, task_id)
    AWS->>EC2: boto3.client('ec2').run_instances()
    EC2-->>AWS: instance_id
    AWS->>VM: Configure with bash_script_template
    VM->>VM: pip install clearml-agent
    VM->>VM: clearml-agent daemon --queue {queue}
    VM->>AS: Register via clearml.backend_api.workers
```

Sources: [clearml/automation/auto_scaler.py:304-337](), [clearml/automation/aws_driver.py:54-151](), [clearml/automation/cloud_driver.py:14-53](), [clearml/automation/cloud_driver.py:131-160]()

## Configuration

The auto scaler is configured through a `ScalerConfig` object [clearml/automation/auto_scaler.py:59-66]():

| Parameter | Description | Default |
| :--- | :--- | :--- |
| `max_idle_time_min` | Maximum idle time before termination (minutes) | 15 |
| `polling_interval_time_min` | Interval between queue checks (minutes) | 5 |
| `max_spin_up_time_min` | Maximum time to wait for worker to start (minutes) | 30 |
| `workers_prefix` | Prefix for worker names | "dynamic_worker" |
| `resource_configurations` | Resource name to configuration mapping | None |
| `queues` | Queue name to resource types and limits mapping | None |

Sources: [clearml/automation/auto_scaler.py:59-66]()

### Resource Configuration

For AWS, each resource configuration includes parameters used by `boto3` [clearml/automation/aws_driver.py:71-123]():

| Parameter | Description | Required |
| :--- | :--- | :--- |
| `instance_type` | EC2 instance type (e.g., "p3.2xlarge") | Yes |
| `ami_id` | AMI ID for the instance | Yes |
| `is_spot` | Whether to use spot instances | Yes |
| `subnet_id` | Subnet ID | Yes* |
| `availability_zone` | Availability zone | Yes* |
| `security_group_ids` | List of security group IDs | No |
| `key_name` | SSH key name | No |
| `ebs_device_name` | EBS device name | No |
| `ebs_snapshot_id` | EBS snapshot ID | No |
| `ebs_volume_size` | EBS volume size | No |
| `ebs_volume_type` | EBS volume type | No |
| `cpu_only` | Force CPU-only mode (disable GPU) | No |

\* Either `subnet_id` or `availability_zone` must be specified [clearml/automation/aws_driver.py:104-111]().

### Queue to Resource Mapping

The `queues` configuration maps queue names to resource types with maximum instance limits [clearml/automation/auto_scaler.py:95-97]():

```python
queues = {
    "gpu_queue": [("gpu_worker", 5)],  # Up to 5 gpu_worker instances for gpu_queue
    "cpu_queue": [("cpu_worker", 10)]  # Up to 10 cpu_worker instances for cpu_queue
}
```

The system prevents resource name duplication across queues via `sanity_check()` - each resource type can only appear in one queue definition [clearml/automation/auto_scaler.py:135-145]().

## AWS Integration

ClearML's auto scaling system includes built-in support for AWS through the `AWSDriver` class [clearml/automation/aws_driver.py:25-36]().

### AWS Driver Configuration

The driver handles credentials via standard AWS environment variables or IAM roles [clearml/automation/aws_driver.py:40-48]():

| Parameter | Description |
| :--- | :--- |
| `aws_access_key_id` | AWS access key ID |
| `aws_secret_access_key` | AWS secret access key |
| `aws_region` | AWS region |
| `use_iam_instance_profile` | Use IAM instance profile |
| `iam_arn` | IAM role ARN |

Sources: [clearml/automation/aws_driver.py:28-36]()

## Worker Lifecycle

### Worker ID Format

Workers in ClearML follow a specific naming format parsed by the `WorkerId` class [clearml/automation/auto_scaler.py:38-49]():

```
{prefix}:{name}:{instance_type}:{cloud_id}
```

Example: `dynamic_worker:gpu_worker:p3.2xlarge:i-1234567890abcdef0`

Sources: [clearml/automation/auto_scaler.py:20-33]()

### Worker State Management

The `AutoScaler` tracks worker states using the `State` enum [clearml/automation/auto_scaler.py:51-56]():
*   `STARTING`: Initial state while being provisioned.
*   `READY`: Worker is ready but not yet connected to the server.
*   `RUNNING`: Worker is active and connected.
*   `STOPPED`: Worker has been terminated.

### Idle Worker Detection and Termination

The system identifies idle workers by checking their status via `api_client.workers.get_all()` [clearml/automation/auto_scaler.py:181-188](). When a worker has been idle for longer than `max_idle_time_min`, it is terminated using `driver.spin_down_worker()` [clearml/automation/auto_scaler.py:340-356]().

## Implementation Details

### Instance Provisioning

The `spin_up_worker` method in `AWSDriver` handles instance creation [clearml/automation/aws_driver.py:54-60]():

1.  Generates a user data script via `gen_user_data()` [clearml/automation/aws_driver.py:64-69]().
2.  Creates an EC2 instance using `boto3.client("ec2")` [clearml/automation/aws_driver.py:71]().
    *   Uses `request_spot_instances` if `is_spot` is True [clearml/automation/aws_driver.py:133]().
    *   Uses `run_instances` otherwise [clearml/automation/aws_driver.py:156]().
3.  Attaches tags to the instance via `instance.create_tags()` [clearml/automation/aws_driver.py:163-167]().

### User Data Script

The `bash_script_template` defines the startup sequence [clearml/automation/cloud_driver.py:14-53]():
1.  Installs system dependencies (gcc, git, python3-pip) [clearml/automation/cloud_driver.py:19-25]().
2.  Creates a virtual environment and installs `clearml-agent` [clearml/automation/cloud_driver.py:27-30]().
3.  Writes `clearml.conf` using credentials from the `AutoScaler` session [clearml/automation/cloud_driver.py:31-41]().
4.  Starts `clearml-agent daemon` [clearml/automation/cloud_driver.py:45]().

## Usage Example

The `aws_autoscaler.py` service example demonstrates how to initialize the system [examples/services/aws-autoscaler/aws_autoscaler.py:102-120]():

```python
from clearml.automation.auto_scaler import AutoScaler, ScalerConfig
from clearml.automation.aws_driver import AWSDriver

# Load configuration from dict or file
conf = { ... }

# Initialize AWS driver and config
driver = AWSDriver.from_config(conf)
scaler_config = ScalerConfig.from_config(conf)

# Start the AutoScaler
autoscaler = AutoScaler(scaler_config, driver)
autoscaler.start()
```

Sources: [examples/services/aws-autoscaler/aws_autoscaler.py:116-120]()

## Extending for Other Cloud Providers

To support additional cloud providers, implement the `CloudDriver` abstract class [clearml/automation/cloud_driver.py:63-82]():

```python
class MyCloudDriver(CloudDriver):
    def spin_up_worker(self, resource, worker_prefix, queue_name, task_id):
        # Implementation for provisioning
        pass

    def spin_down_worker(self, instance_id):
        # Implementation for termination
        pass

    def kind(self):
        return "MyCloud"
```

Sources: [clearml/automation/cloud_driver.py:87-126]()

---

# Page: Backend and API

# Backend and API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clearml/backend_api/api_proxy.py](clearml/backend_api/api_proxy.py)
- [clearml/backend_api/config/default/api.conf](clearml/backend_api/config/default/api.conf)
- [clearml/backend_api/schema/service.py](clearml/backend_api/schema/service.py)
- [clearml/backend_api/session/callresult.py](clearml/backend_api/session/callresult.py)
- [clearml/backend_api/session/datamodel.py](clearml/backend_api/session/datamodel.py)
- [clearml/backend_api/session/defs.py](clearml/backend_api/session/defs.py)
- [clearml/backend_api/session/jsonmodels/builders.py](clearml/backend_api/session/jsonmodels/builders.py)
- [clearml/backend_api/session/jsonmodels/parsers.py](clearml/backend_api/session/jsonmodels/parsers.py)
- [clearml/backend_api/session/request.py](clearml/backend_api/session/request.py)
- [clearml/backend_api/session/response.py](clearml/backend_api/session/response.py)
- [clearml/backend_api/session/session.py](clearml/backend_api/session/session.py)
- [clearml/backend_config/config.py](clearml/backend_config/config.py)
- [clearml/backend_config/environment.py](clearml/backend_config/environment.py)
- [clearml/debugging/timer.py](clearml/debugging/timer.py)

</details>



This document provides a comprehensive overview of the ClearML Backend and API system, which forms the communication layer between ClearML clients and the ClearML server. It covers the core components responsible for API communication, authentication, request/response handling, background processing, and event reporting.

For detailed information on specific subsystems, see:
- [API Communication](#7.1) — Detailed session lifecycle, JWT authentication, and retry logic.
- [Background Processing](#7.2) — Mechanics of the `BackgroundMonitor`, metrics batching, and fork-safe primitives.

## Core Backend Architecture

The ClearML backend architecture is built around a client-server model. The client SDK communicates with the server via HTTP requests, with authentication provided through API keys or tokens.

```mermaid
flowchart TD
    Client["ClearML Client SDK"]
    
    subgraph "Backend Communication Layer"
        Session["clearml.backend_api.session.Session"] 
        TokenManager["clearml.backend_api.session.TokenManager"]
        Request["clearml.backend_api.session.Request"]
        CallResult["clearml.backend_api.session.CallResult"]
    end
    
    subgraph "Background Processing"
        BackgroundMonitor["clearml.utilities.process.mp.BackgroundMonitor"]
        BackgroundReportService["clearml.backend_interface.metrics.reporter.BackgroundReportService"]
        BackgroundLogService["clearml.backend_interface.task.log.BackgroundLogService"]
    end
    
    subgraph "API Server"
        APIEndpoints["API Endpoints"]
        Auth["Authentication"]
        DB["Database"]
        Storage["Storage Service"]
    end
    
    Client --> |"Creates"| Request
    Client --> |"Initializes"| Session
    
    Session --> |"Manages"| TokenManager
    Session --> |"Sends"| Request
    Session --> |"Receives"| CallResult
    
    Session --> |"Communicates with"| APIEndpoints
    APIEndpoints --> |"Validate"| Auth
    APIEndpoints --> |"Store/Retrieve"| DB
    APIEndpoints --> |"Upload/Download"| Storage
    
    Client --> |"Initializes"| BackgroundMonitor
    BackgroundMonitor --> |"Powers"| BackgroundReportService
    BackgroundMonitor --> |"Powers"| BackgroundLogService
    BackgroundReportService --> |"Reports to"| APIEndpoints
    BackgroundLogService --> |"Reports to"| APIEndpoints
```

Sources:
- [clearml/backend_api/session/session.py:67-110]()
- [clearml/backend_api/session/request.py:23-47]()
- [clearml/backend_api/session/callresult.py:14-64]()

## Session Management

The `Session` class in `clearml/backend_api/session/session.py` is the primary entry point for backend communication. It inherits from `TokenManager` to handle authentication tokens and manages the underlying `requests.Session` with specific retry and timeout configurations.

```mermaid
classDiagram
    class Session {
        +access_key: str
        +secret_key: str
        +auth_token: Optional[str]
        +host: str
        +api_version: str
        +__init__(worker, api_key, secret_key, host)
        +send(req_obj, async_enable)
        +send_request(service, action, json)
    }
    
    class TokenManager {
        +token: str
        +refresh_token()
    }
    
    class Request {
        +method: str
        +to_dict()
        +validate()
    }
    
    class CallResult {
        +meta: ResponseMeta
        +response: Response
        +ok() bool
        +wait(timeout)
    }
    
    TokenManager <|-- Session
    Session --> Request : validates and sends
    Session --> CallResult : returns
```

For details on how the session handles JWT tokens and secure handshakes, see [API Communication](#7.1).

Sources:
- [clearml/backend_api/session/session.py:67-176]()
- [clearml/backend_api/session/request.py:23-45]()
- [clearml/backend_api/session/callresult.py:14-64]()

## API Service Proxies and Versioning

ClearML uses a proxy mechanism to handle multiple API versions. The `ApiServiceProxy` dynamically imports the correct service version based on the `Session.api_version`.

- **Versioned Stubs**: Service definitions are located in `clearml.backend_api.services.vX_Y`.
- **Dynamic Loading**: `ApiServiceProxy.__getattr__` resolves calls to the appropriate versioned module [clearml/backend_api/api_proxy.py:22-41]().
- **Schema Validation**: Data models utilize `jsonschema` for validation via the `DataModel` class [clearml/backend_api/session/datamodel.py:49-106]().

Sources:
- [clearml/backend_api/api_proxy.py:10-41]()
- [clearml/backend_api/schema/service.py:11-48]()

## Background Processing and Synchronization

To prevent experiment code from blocking on network I/O, ClearML offloads logging and metric reporting to background services.

- **BackgroundMonitor**: A base class that manages a background thread or process for non-blocking tasks [clearml/utilities/process/mp.py:515-866]().
- **Reporting Services**: `BackgroundReportService` and `BackgroundLogService` batch data locally before flushing to the API server.
- **Concurrency**: The SDK uses `ForkQueue` and `SafeEvent` to ensure communication remains stable even when the user script forks [clearml/utilities/process/mp.py:42-287]().

For details on the batching pipeline and heartbeat mechanism, see [Background Processing](#7.2).

Sources:
- [clearml/backend_interface/metrics/reporter.py:64-274]()
- [clearml/backend_interface/task/log.py:27-208]()

## API Configuration and Settings

API behavior is governed by `api.conf` and environment variables defined in `defs.py`.

| Setting | Environment Variable | Purpose |
|---------|----------------------|---------|
| `api_server` | `CLEARML_API_HOST` | Target API URL [clearml/backend_api/session/defs.py:6-6]() |
| `credentials` | `CLEARML_API_ACCESS_KEY` | Authentication access key [clearml/backend_api/session/defs.py:9-9]() |
| `retries` | `CLEARML_API_EXTRA_RETRY_CODES` | HTTP retry behavior [clearml/backend_api/session/defs.py:54-54]() |

The `Config` class in `clearml/backend_config/config.py` merges these settings from local files, environment variables, and defaults [clearml/backend_config/config.py:119-181]().

Sources:
- [clearml/backend_api/session/defs.py:6-56]()
- [clearml/backend_api/config/default/api.conf:1-62]()
- [clearml/backend_config/config.py:59-181]()

---

# Page: API Communication

# API Communication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clearml/backend_api/api_proxy.py](clearml/backend_api/api_proxy.py)
- [clearml/backend_api/config/default/api.conf](clearml/backend_api/config/default/api.conf)
- [clearml/backend_api/schema/service.py](clearml/backend_api/schema/service.py)
- [clearml/backend_api/services/v2_13/tasks.py](clearml/backend_api/services/v2_13/tasks.py)
- [clearml/backend_api/services/v2_20/auth.py](clearml/backend_api/services/v2_20/auth.py)
- [clearml/backend_api/services/v2_20/events.py](clearml/backend_api/services/v2_20/events.py)
- [clearml/backend_api/services/v2_20/models.py](clearml/backend_api/services/v2_20/models.py)
- [clearml/backend_api/services/v2_20/organization.py](clearml/backend_api/services/v2_20/organization.py)
- [clearml/backend_api/services/v2_20/pipelines.py](clearml/backend_api/services/v2_20/pipelines.py)
- [clearml/backend_api/services/v2_20/projects.py](clearml/backend_api/services/v2_20/projects.py)
- [clearml/backend_api/services/v2_20/queues.py](clearml/backend_api/services/v2_20/queues.py)
- [clearml/backend_api/services/v2_20/tasks.py](clearml/backend_api/services/v2_20/tasks.py)
- [clearml/backend_api/services/v2_20/workers.py](clearml/backend_api/services/v2_20/workers.py)
- [clearml/backend_api/services/v2_23/__init__.py](clearml/backend_api/services/v2_23/__init__.py)
- [clearml/backend_api/services/v2_23/auth.py](clearml/backend_api/services/v2_23/auth.py)
- [clearml/backend_api/services/v2_23/events.py](clearml/backend_api/services/v2_23/events.py)
- [clearml/backend_api/services/v2_23/models.py](clearml/backend_api/services/v2_23/models.py)
- [clearml/backend_api/services/v2_23/organization.py](clearml/backend_api/services/v2_23/organization.py)
- [clearml/backend_api/services/v2_23/pipelines.py](clearml/backend_api/services/v2_23/pipelines.py)
- [clearml/backend_api/services/v2_23/projects.py](clearml/backend_api/services/v2_23/projects.py)
- [clearml/backend_api/services/v2_23/queues.py](clearml/backend_api/services/v2_23/queues.py)
- [clearml/backend_api/services/v2_23/tasks.py](clearml/backend_api/services/v2_23/tasks.py)
- [clearml/backend_api/services/v2_23/workers.py](clearml/backend_api/services/v2_23/workers.py)
- [clearml/backend_api/services/v2_9/tasks.py](clearml/backend_api/services/v2_9/tasks.py)
- [clearml/backend_api/session/callresult.py](clearml/backend_api/session/callresult.py)
- [clearml/backend_api/session/client/client.py](clearml/backend_api/session/client/client.py)
- [clearml/backend_api/session/datamodel.py](clearml/backend_api/session/datamodel.py)
- [clearml/backend_api/session/defs.py](clearml/backend_api/session/defs.py)
- [clearml/backend_api/session/jsonmodels/builders.py](clearml/backend_api/session/jsonmodels/builders.py)
- [clearml/backend_api/session/jsonmodels/parsers.py](clearml/backend_api/session/jsonmodels/parsers.py)
- [clearml/backend_api/session/request.py](clearml/backend_api/session/request.py)
- [clearml/backend_api/session/response.py](clearml/backend_api/session/response.py)
- [clearml/backend_api/session/session.py](clearml/backend_api/session/session.py)
- [clearml/backend_api/session/token_manager.py](clearml/backend_api/session/token_manager.py)
- [clearml/backend_config/config.py](clearml/backend_config/config.py)
- [clearml/backend_config/converters.py](clearml/backend_config/converters.py)
- [clearml/backend_config/entry.py](clearml/backend_config/entry.py)
- [clearml/backend_config/environment.py](clearml/backend_config/environment.py)
- [clearml/backend_interface/session.py](clearml/backend_interface/session.py)
- [clearml/backend_interface/task/repo/detectors.py](clearml/backend_interface/task/repo/detectors.py)
- [clearml/binding/frameworks/base_bind.py](clearml/binding/frameworks/base_bind.py)
- [clearml/debugging/timer.py](clearml/debugging/timer.py)
- [clearml/task_parameters.py](clearml/task_parameters.py)

</details>



This document details how the ClearML client communicates with the ClearML server backend. It covers the API communication layer responsible for authentication, request/response handling, retry mechanisms, and versioned service stubs.

## Overview

The ClearML API communication system establishes the connection between client code and the ClearML server. This layer handles maintaining connections, authenticating users via JWT tokens, implementing retry logic, and managing versioned service stubs for backward compatibility.

```mermaid
graph TD
    User["User Code"] --> Session["Session"]
    
    subgraph "API Communication Layer"
        Session --> TokenManager["TokenManager"]
        Session --> Request["Request Objects"]
        Session --> HTTPSession["HTTP Session with Retry"]
        
        Request --> StandardRequest["Request"]
        Request --> BatchRequest["BatchRequest"]
        
        TokenManager --> JWT["JWT Token"]
    end
    
    HTTPSession -->|"HTTP Requests"| Server["ClearML Server API"]
    Server -->|"HTTP Responses"| HTTPSession
    
    subgraph "Configuration"
        EnvVars["Environment Variables"] --> Session
        ConfigFile["Configuration File"] --> Session
    end
```

Sources: [clearml/backend_api/session/session.py:68-90](), [clearml/backend_api/session/request.py:24-46]()

## Core Components

### Session Class

The `Session` class is the central component of the API communication system, managing the connection lifecycle and serving as the primary interface for sending requests. It inherits from `TokenManager` to handle JWT authentication seamlessly.

```mermaid
classDiagram
    class Session {
        +access_key: str
        +secret_key: str
        +auth_token: Optional[str]
        +host: str
        +worker: str
        +send(req_obj: Request) -> CallResult
        +send_async(req_obj: Request) -> CallResult
        +send_request(service, action, ...) -> Response
        +refresh_token() -> str
    }
    
    class TokenManager {
        +token: str
        +refresh_token() -> str
        +_get_token_exp(token) int
    }
    
    class Request {
        +_service: str
        +_action: str
        +_version: str
        +_method: str
        +validate()
        +to_dict() -> dict
    }
    
    TokenManager <|-- Session
    Session --> Request
```

The `Session` class handles:
1. **Credential Loading**: Loads API keys from environment variables like `CLEARML_API_ACCESS_KEY` or `clearml.conf` [clearml/backend_api/session/defs.py:9-10]().
2. **HTTP Setup**: Initializes a `requests.Session` with custom retry logic via `get_http_session_with_retry` [clearml/backend_api/session/session.py:209-212]().
3. **Token Management**: Decodes JWT tokens to monitor expiration using `jwt.decode` [clearml/backend_api/session/token_manager.py:69-82]().

Sources: [clearml/backend_api/session/session.py:68-151](), [clearml/backend_api/session/token_manager.py:10-40]()

### Versioned Service Stubs

ClearML uses a proxy system to handle multiple versions of API services (e.g., `tasks`, `models`, `events`). The `ApiServiceProxy` dynamically imports the correct service version based on the `Session.api_version` [clearml/backend_api/api_proxy.py:10-41]().

| Entity | Code Implementation | Purpose |
| :--- | :--- | :--- |
| **Proxy** | `ApiServiceProxy` | Resolves module paths like `clearml.backend_api.services.v2_13.tasks` [clearml/backend_api/api_proxy.py:38-39]() |
| **Service Definition** | `clearml.backend_api.services` | Contains sub-packages for different API versions (v2.9, v2.13, v2.23, etc.) [clearml/backend_api/services/v2_13/tasks.py:1-5]() |
| **Data Models** | `NonStrictDataModel` | Base for versioned API structures like `Script` or `TaskModelItem` [clearml/backend_api/services/v2_13/tasks.py:80-127]() |

Sources: [clearml/backend_api/api_proxy.py:10-50](), [clearml/backend_api/services/v2_13/tasks.py:127-191]()

## Authentication Flow

ClearML uses a token-based authentication system. The `TokenManager` ensures that a valid JWT is always present in the `Authorization` header.

```mermaid
graph TD
    subgraph "Authentication Methods"
        APIKey["API Key + Secret Key"]
        Token["Auth Token"]
    end
    
    APIKey -->|"HTTPBasicAuth"| AuthRequest["Auth Login Request"]
    Token -->|"Bearer Token"| AuthRequest
    
    AuthRequest --> Server["ClearML Server /auth.login"]
    Server -->|"New JWT Token"| TokenStorage["TokenManager.__token"]
    
    TokenStorage --> Headers["Request Headers"]
    Headers -->|"Authorization: Bearer {token}"| APIRequests["API Requests"]
```

- **Login**: If no token is present, `Session` performs a login using `HTTPBasicAuth` with the access/secret keys [clearml/backend_api/session/session.py:876-936]().
- **Token Expiration**: The client checks if the token is within a threshold (default 360s) of expiring and refreshes it automatically [clearml/backend_api/config/default/api.conf:54-56]().
- **JWT Decoding**: Uses the `jwt` library to extract the `exp` claim from the token [clearml/backend_api/session/token_manager.py:85-87]().

Sources: [clearml/backend_api/session/token_manager.py:55-66](), [clearml/backend_api/session/session.py:876-936]()

## HTTP Request Pipeline

All requests pass through a centralized pipeline that handles serialization, header injection, and retry logic.

### Request Headers
The `Session` injects metadata into every request to help the server identify the source:
- `X-ClearML-Worker`: The hostname or unique ID of the worker [clearml/backend_api/session/session.py:71-74]().
- `X-ClearML-Client`: The SDK version (e.g., `clearml-1.10.0`) [clearml/backend_api/session/session.py:79-82]().
- `Authorization`: The `Bearer` JWT token [clearml/backend_api/session/session.py:70]().

### Retry Logic
ClearML implements an exponential backoff retry strategy for transient network errors and specific HTTP status codes:
- **Default Retry Codes**: 429 (Too Many Requests), 502 (Bad Gateway), 503 (Service Unavailable), 509 (Bandwidth Limit Exceeded) [clearml/backend_api/session/session.py:114-119]().
- **Backoff**: Configured via `backoff_factor` (default 1.0) and `backoff_max` (default 120s) [clearml/backend_api/config/default/api.conf:41-42]().
- **Connection Pooling**: The underlying session uses a pool size of 512 to handle high-frequency logging [clearml/backend_api/config/default/api.conf:47-48]().

Sources: [clearml/backend_api/session/session.py:114-121](), [clearml/backend_api/config/default/api.conf:31-43]()

## Data Transfer Formats

### Standard Requests
Most API calls are standard JSON requests. The `Request` class converts Python objects into dictionaries using `to_dict()` before sending [clearml/backend_api/session/request.py:36-40]().

### Batch Requests
For high-throughput data (like metric logging), ClearML uses `BatchRequest`.
- **JSON Lines**: Batched requests are often sent using the `application/json-lines` format to reduce overhead [clearml/backend_api/session/session.py:555-560]().
- **Chunking**: Large batches are automatically split into chunks defined by `_write_session_data_size` (default 15,000 bytes) [clearml/backend_api/session/session.py:88]().

Sources: [clearml/backend_api/session/request.py:47-95](), [clearml/backend_api/session/session.py:546-624]()

## Offline Mode

ClearML provides an offline mode for environments without backend access. When `CLEARML_OFFLINE_MODE` is set to `True`:
1. The `Session._connect()` method returns early without establishing network connections [clearml/backend_api/session/session.py:192-193]().
2. The `Session.send()` method detects the offline state and returns a dummy `CallResult` or `None` [clearml/backend_api/session/session.py:663-664]().
3. A default API version (e.g., "2.9") is used for local compatibility [clearml/backend_api/session/session.py:93]().

Sources: [clearml/backend_api/session/session.py:92-93](), [clearml/backend_api/session/defs.py:20-25]()

## Browser-Based Login

For interactive environments, ClearML supports a browser-based configuration flow.
- **clearml-init**: The CLI tool uses `clearml.backend_api.session.Session` to validate credentials provided by the user during the setup wizard.
- **Web UI Integration**: Users can generate API keys directly from the ClearML Web UI, which are then parsed by the `Config` class and stored in `clearml.conf` [clearml/backend_config/config.py:156-171]().

Sources: [clearml/backend_config/config.py:119-181](), [clearml/backend_api/session/defs.py:59-69]()

---

# Page: Background Processing

# Background Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clearml/backend_api/session/jsonmodels/models.py](clearml/backend_api/session/jsonmodels/models.py)
- [clearml/backend_api/utils.py](clearml/backend_api/utils.py)
- [clearml/backend_interface/logger.py](clearml/backend_interface/logger.py)
- [clearml/backend_interface/metrics/interface.py](clearml/backend_interface/metrics/interface.py)
- [clearml/backend_interface/metrics/reporter.py](clearml/backend_interface/metrics/reporter.py)
- [clearml/backend_interface/task/args.py](clearml/backend_interface/task/args.py)
- [clearml/backend_interface/task/development/stop_signal.py](clearml/backend_interface/task/development/stop_signal.py)
- [clearml/backend_interface/task/development/worker.py](clearml/backend_interface/task/development/worker.py)
- [clearml/backend_interface/task/log.py](clearml/backend_interface/task/log.py)
- [clearml/backend_interface/task/models.py](clearml/backend_interface/task/models.py)
- [clearml/binding/args.py](clearml/binding/args.py)
- [clearml/logger.py](clearml/logger.py)
- [clearml/utilities/config.py](clearml/utilities/config.py)
- [clearml/utilities/dicts.py](clearml/utilities/dicts.py)
- [clearml/utilities/lowlevel/distributed.py](clearml/utilities/lowlevel/distributed.py)
- [clearml/utilities/lowlevel/file_access.py](clearml/utilities/lowlevel/file_access.py)
- [clearml/utilities/parallel.py](clearml/utilities/parallel.py)
- [clearml/utilities/plotly_reporter.py](clearml/utilities/plotly_reporter.py)
- [clearml/utilities/process/mp.py](clearml/utilities/process/mp.py)
- [clearml/utilities/proxy_object.py](clearml/utilities/proxy_object.py)

</details>



This page explains how ClearML handles background processing to enable non-blocking operations such as metrics reporting, log handling, and file uploads. Background processing ensures that the main execution flow of ML tasks remains efficient while ClearML seamlessly handles communication with the backend server in the background.

For information about API communication with the backend server, see [API Communication](#7.1).

## 1. Purpose and Design Goals

ClearML's background processing system serves several key purposes:

1.  **Non-blocking operations**: Ensure ML training/inference isn't slowed down by reporting tasks.
2.  **Efficient resource usage**: Batch operations to reduce overhead and minimize API calls.
3.  **Reliability**: Recover from failures and ensure data isn't lost during network interruptions or process crashes.
4.  **Fork-safety**: Work correctly in environments that use multi-processing (e.g., PyTorch `DataLoader` workers).

The system supports two operational modes:
*   **Thread mode**: Background services run in separate threads within the main process.
*   **Subprocess mode**: Background services run in separate processes for better isolation.

Sources: [clearml/utilities/process/mp.py:515-554](), [clearml/backend_interface/metrics/reporter.py:64-274]()

## 2. Architecture Overview

```mermaid
graph TD
    subgraph "Main Process"
        Task["Task"] --> Logger["Logger"]
        Task --> Reporter["Metrics/Reporter"]
        Logger --> TaskHandler["TaskHandler"]
        Reporter --> BGReportService["BackgroundReportService"]
        TaskHandler --> BGLogService["BackgroundLogService"]
    end

    subgraph "Background Processing (BackgroundMonitor)"
        BGReportService --> |"Inherits"|BackgroundMonitor["BackgroundMonitor"]
        BGLogService --> |"Inherits"|BackgroundMonitor
        BackgroundMonitor --> |"Uses"|EventQueue["ForkQueue / SafeQueue"]
        BackgroundMonitor --> |"Uses"|Synchronization["ForkEvent / SafeEvent"]
    end

    subgraph "Communication Layer"
        EventQueue --> BackendAPI["Session.send()"]
        BackendAPI --> Storage["Object Storage (S3/GS/Azure)"]
    end
```

The above diagram shows the main components involved in ClearML's background processing system. Each component has a specific role:

*   **BackgroundMonitor**: Base class providing infrastructure for background execution, handling the `daemon` loop [clearml/utilities/process/mp.py:515-538]().
*   **BackgroundReportService**: Specialized monitor for metrics, managing a `ForkQueue` of `MetricsEventAdapter` objects [clearml/backend_interface/metrics/reporter.py:64-86]().
*   **BackgroundLogService**: Specialized monitor for console logs, batching `LogRecord` objects into `events.TaskLogEvent` [clearml/backend_interface/task/log.py:27-48]().
*   **Queues and Events**: Custom primitives that handle the transition between the main process and the background worker.

Sources: [clearml/utilities/process/mp.py:214-286](), [clearml/utilities/process/mp.py:515-668](), [clearml/backend_interface/metrics/reporter.py:64-163](), [clearml/backend_interface/task/log.py:27-212]()

## 3. Core Components

### 3.1 BackgroundMonitor

The `BackgroundMonitor` class is the foundation of all background services in ClearML. It provides:

*   Thread/process lifecycle management.
*   Periodic execution of tasks via the `daemon()` method [clearml/utilities/process/mp.py:560-575]().
*   Safe communication between processes using `ForkEvent` and `ForkQueue`.
*   Proper cleanup during shutdown via `atexit` registration [clearml/utilities/process/mp.py:553-554]().

### 3.2 Threading and Multiprocessing Primitives

ClearML implements custom synchronization primitives in `clearml/utilities/process/mp.py` to ensure safety across process forks:

| Primitive | Purpose | Implementation Detail |
| :--- | :--- | :--- |
| `ForkSafeRLock` | Thread lock that works across forks | Detects PID change and creates new lock [clearml/utilities/process/mp.py:89-101]() |
| `ForkEvent` | Event for thread synchronization | Wraps `threading.Event` with fork-detection [clearml/utilities/process/mp.py:161-182]() |
| `ForkQueue` | Thread-safe queue | Wraps `six.moves.queue.Queue` with fork-detection [clearml/utilities/process/mp.py:184-213]() |
| `SafeQueue` | Process-safe queue | Uses `multiprocessing.SimpleQueue` for IPC [clearml/utilities/process/mp.py:307-330]() |
| `SafeEvent` | Process-safe event | Uses `multiprocessing.Event` for IPC [clearml/utilities/process/mp.py:288-305]() |

Sources: [clearml/utilities/process/mp.py:42-213](), [clearml/utilities/process/mp.py:288-383](), [clearml/utilities/process/mp.py:453-513]()

## 4. Background Processing Modes

### 4.1 Subprocess Mode and Recovery

ClearML can run background services in a separate subprocess for better isolation. If the reporting subprocess is lost (e.g., due to an OOM or crash), the system automatically switches back to thread-based reporting to prevent data loss.

```mermaid
flowchart TD
    A["add_event()"] --> B{"is_subprocess_mode()?"}
    B -- "Yes" --> C{"fast_is_subprocess_alive()?"}
    C -- "No (Subprocess Lost)" --> D["send_all_records() (Local Flush)"]
    D --> E["Switch to Thread Mode"]
    E --> F["Start Background Thread"]
    F --> G["Queue Event in ForkQueue"]
    C -- "Yes" --> G
    B -- "No" --> G
```

Sources: [clearml/backend_interface/metrics/reporter.py:176-197](), [clearml/backend_interface/task/log.py:108-128]()

## 5. Implementation Details

### 5.1 Metrics Reporting (BackgroundReportService)

The `BackgroundReportService` manages the flow of metric events (scalars, plots, images).
*   **Batching**: It accumulates events and flushes them when the `_flush_threshold` is reached or the `flush_frequency` timer expires [clearml/backend_interface/metrics/reporter.py:71-73]().
*   **Event Handling**: `add_event` puts events into a `ForkQueue` [clearml/backend_interface/metrics/reporter.py:172-202]().
*   **Processing**: The `_write()` method drains the queue, batches events into `MetricsEventAdapter`, and sends them via the API session [clearml/backend_interface/metrics/reporter.py:204-259]().

### 5.2 Log Handling (BackgroundLogService)

The `BackgroundLogService` handles `LogRecord` objects from the Python logging system.
*   **Timestamping**: It ensures unique timestamps for logs within the same millisecond by using a counter [clearml/backend_interface/task/log.py:147-153]().
*   **Size Limits**: Events exceeding `__max_event_size` (1MB) are split into multiple chunks [clearml/backend_interface/task/log.py:159-161]().
*   **Offline Support**: If `offline_log_filename` is set, logs are written to a local JSONL file instead of the API [clearml/backend_interface/task/log.py:71-74]().

### 5.3 DevWorker Heartbeat

The `DevWorker` class (found in `clearml/backend_interface/task/development/worker.py`) runs a background thread to maintain a heartbeat with the ClearML server. This ensures the server knows the Task is still active even if the main training loop is busy.

Sources: [clearml/backend_interface/task/development/worker.py:27-60]()

## 6. Program Exit Handling

ClearML uses `atexit` and custom `stop()` methods to ensure all pending data is flushed before the process terminates.

1.  **Stop Signal**: The `stop()` method sets an internal event to break the daemon loop [clearml/utilities/process/mp.py:539-551]().
2.  **Final Flush**: Both `BackgroundReportService` and `BackgroundLogService` perform a final `send_all_records()` or `_write()` call to clear their queues [clearml/backend_interface/task/log.py:64-65](), [clearml/backend_interface/metrics/reporter.py:254-259]().
3.  **Wait Mechanism**: The `wait_for_events()` method allows the main process to block until the background worker has finished processing the current queue [clearml/backend_interface/metrics/reporter.py:135-170]().

Sources: [clearml/backend_interface/metrics/reporter.py:326-366](), [clearml/backend_interface/task/log.py:49-54](), [clearml/utilities/process/mp.py:539-551]()

---

# Page: CLI Tools

# CLI Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [LICENSE](LICENSE)
- [clearml/cli/data/__main__.py](clearml/cli/data/__main__.py)
- [clearml/cli/debug/__init__.py](clearml/cli/debug/__init__.py)
- [clearml/cli/debug/__main__.py](clearml/cli/debug/__main__.py)
- [clearml/cli/hpo/__init__.py](clearml/cli/hpo/__init__.py)
- [clearml/cli/hpo/__main__.py](clearml/cli/hpo/__main__.py)
- [clearml/cli/task/__main__.py](clearml/cli/task/__main__.py)
- [clearml/py.typed](clearml/py.typed)
- [setup.py](setup.py)

</details>



ClearML provides a set of command-line interface (CLI) tools that enable users to interact with the platform directly from the terminal. These tools serve as essential components for task execution, dataset management, hyperparameter optimization, and system configuration without requiring the use of Python code or the web interface.

For information about the backend and API communication, see [API Communication](#7.1).

## Overview of ClearML CLI Tools

ClearML includes several command-line utilities, each with specialized functionality:

```mermaid
graph TD
    subgraph "ClearML CLI Tools"
        Init["clearml-init
        (Configuration tool)"]
        Task["clearml-task
        (Remote execution)"]
        Data["clearml-data
        (Dataset management)"]
        ParamSearch["clearml-param-search
        (Hyperparameter optimization)"]
        Debug["clearml-debug
        (Debugging utilities)"]
    end
    
    User["User"] --> Init
    User --> Task
    User --> Data
    User --> ParamSearch
    User --> Debug
    
    Init --> ServerConfig["Server connection 
    configuration"]
    
    Task --> CreateAndPopulate["CreateAndPopulate
    (Task creation)"]
    CreateAndPopulate --> BackendAPI
    
    Data --> Dataset["Dataset
    Management"]
    Dataset --> BackendAPI
    
    ParamSearch --> HPO["HyperParameterOptimizer"]
    HPO --> BackendAPI
    
    Debug --> ConfigDump["Configuration
    inspection"]
    
    BackendAPI["ClearML Server API"] --> Server["ClearML Server"]
```

Sources: [setup.py:106-114](), [clearml/cli/task/__main__.py:11](), [clearml/cli/data/__main__.py:14](), [clearml/cli/hpo/__main__.py:21](), [clearml/cli/debug/__main__.py:7]()

## Installation

The CLI tools are automatically installed when you install the ClearML package. Each CLI tool is registered through the `entry_points` mechanism in the `setup.py` file:

```python
entry_points={
    'console_scripts': [
        'clearml-init = clearml.cli.config.__main__:main',
        'clearml-data = clearml.cli.data.__main__:main',
        'clearml-task = clearml.cli.task.__main__:main',
        'clearml-param-search = clearml.cli.hpo.__main__:main',
        'clearml-debug = clearml.cli.debug.__main__:main'
    ],
}
```

Sources: [setup.py:106-114]()

## clearml-task - Remote Execution CLI

The `clearml-task` utility enables launching tasks remotely on machines running `clearml-agent`. It packages your code, configuration, and requirements, then sends them to a queue for execution. For detailed usage, see [clearml-task](#8.1).

### Usage Flow

```mermaid
flowchart LR
    subgraph "Local Environment"
        CLI["clearml-task"]
        Script["Local script or repository"]
    end

    subgraph "ClearML System"
        TaskDB["Task object in database"]
        Queue["Execution queue"]
        Agent["clearml-agent"]
        Execution["Remote execution"]
    end

    Script --> CLI
    CLI --> |"CreateAndPopulate"| TaskDB
    CLI --> |"Task.enqueue()"| Queue
    Queue --> |"Pulls task"| Agent
    Agent --> Execution
    Execution --> |"Reports results"| TaskDB
```

Sources: [clearml/cli/task/__main__.py:14-198](), [clearml/backend_interface/task/populate.py:8-18]()

### Key Parameters

The `clearml-task` command accepts numerous parameters to configure the remote execution environment:

| Parameter | Description |
|-----------|-------------|
| `--project` | Set the project name for the task [clearml/cli/task/__main__.py:22]() |
| `--name` | Set the name of the remote task [clearml/cli/task/__main__.py:28]() |
| `--repo` | Remote URL for the repository to use [clearml/cli/task/__main__.py:40]() |
| `--script` | Specify the entry point script (.py, .ipynb, .sh) [clearml/cli/task/__main__.py:68]() |
| `--queue` | Select the queue to launch the task [clearml/cli/task/__main__.py:111]() |
| `--args` | Arguments to pass to the remote execution [clearml/cli/task/__main__.py:103]() |
| `--docker` | Select the docker image to be executed in [clearml/cli/task/__main__.py:131]() |
| `--requirements` | Specify requirements.txt file to install [clearml/cli/task/__main__.py:118]() |

Sources: [clearml/cli/task/__main__.py:14-198]()

## clearml-data - Dataset Management CLI

The `clearml-data` command provides comprehensive dataset management capabilities, including creating, versioning, and distributing datasets. For detailed command references, see [clearml-data](#8.2).

### Command Structure

```mermaid
flowchart TD
    DataCLI["clearml-data CLI"]
    
    subgraph "Dataset Creation"
        Create["create - New dataset"]
        Add["add - Add files/folders"]
        Sync["sync - Sync local folder"]
        Upload["upload - Upload changes"]
        Close["close - Finalize dataset"]
    end
    
    subgraph "Dataset Management"
        Publish["publish - Make available"]
        Delete["delete - Remove dataset"]
        Compare["compare - Compare datasets"]
    end
    
    subgraph "Dataset Access"
        List["list - Show contents"]
        Get["get - Get local copy"]
        Verify["verify - Validate contents"]
    end
    
    DataCLI --> Create
    DataCLI --> Add
    DataCLI --> Sync
    DataCLI --> Upload
    DataCLI --> Close
    DataCLI --> Publish
    DataCLI --> Delete
    DataCLI --> List
    DataCLI --> Get
    DataCLI --> Verify
```

Sources: [clearml/cli/data/__main__.py:63-566]()

### Dataset Creation Flow

A typical dataset creation workflow consists of these steps:

1. Create a new dataset with `clearml-data create` [clearml/cli/data/__main__.py:73]()
2. Add files with `clearml-data add` [clearml/cli/data/__main__.py:102]() or sync a directory with `clearml-data sync` [clearml/cli/data/__main__.py:161]()
3. Upload changes with `clearml-data upload` [clearml/cli/data/__main__.py:296]()
4. Finalize with `clearml-data close` [clearml/cli/data/__main__.py:333]()

Sources: [clearml/cli/data/__main__.py:72-337]()

## clearml-param-search - Hyperparameter Optimization CLI

The `clearml-param-search` tool automates the search for optimal model hyperparameters. It bridges the `HyperParameterOptimizer` class to the command line. For detailed HPO documentation, see [Other CLI Tools](#8.3) and [Hyperparameter Optimization](#6.3).

### Core Components and Workflow

```mermaid
flowchart TD
    CLI["clearml-param-search"]
    
    subgraph "Parameter Definition"
        Uniform["UniformParameterRange"]
        LogUniform["LogUniformParameterRange"]
        Integer["UniformIntegerParameterRange"]
        Discrete["DiscreteParameterRange"]
    end
    
    subgraph "Optimization Strategies"
        Optuna["OptimizerOptuna"]
        BOHB["OptimizerBOHB"]
        Grid["GridSearch"]
        Random["RandomSearch"]
    end
    
    CLI --> ParameterRanges["Parameter ranges"]
    CLI --> OptimizerClass["Optimizer selection"]
    CLI --> ObjectiveMetric["Objective definition"]
    
    ParameterRanges --> Uniform
    ParameterRanges --> LogUniform
    ParameterRanges --> Integer
    ParameterRanges --> Discrete
    
    OptimizerClass --> Optuna
    OptimizerClass --> BOHB
    OptimizerClass --> Grid
    OptimizerClass --> Random
    
    ObjectiveMetric --> HPO["HyperParameterOptimizer"]
    HPO --> Tasks["Cloned Tasks"]
```

Sources: [clearml/cli/hpo/__main__.py:9-17](), [clearml/cli/hpo/__main__.py:63-132]()

## clearml-debug - Diagnostic Tool

The `clearml-debug` utility provides functionality for inspecting ClearML configurations and troubleshooting session issues. For details, see [Other CLI Tools](#8.3).

### Usage

```bash
# Dump the entire configuration in HOCON format
clearml-debug config dump

# Show decoded JWT token details
clearml-debug token
```

Sources: [clearml/cli/debug/__main__.py:68-92](), [clearml/cli/debug/__main__.py:59-62]()

## Summary

ClearML's CLI tools provide a comprehensive set of capabilities for managing ML workflows directly from the command line:

- `clearml-task`: Remote code execution and environment packaging.
- `clearml-data`: Dataset creation, versioning, and distribution.
- `clearml-param-search`: Automated hyperparameter optimization.
- `clearml-debug`: Configuration inspection and troubleshooting.
- `clearml-init`: Initial setup and configuration wizard.

Sources: [setup.py:106-114]()

---

# Page: clearml-task

# clearml-task

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [clearml/cli/data/__main__.py](clearml/cli/data/__main__.py)
- [clearml/cli/hpo/__init__.py](clearml/cli/hpo/__init__.py)
- [clearml/cli/hpo/__main__.py](clearml/cli/hpo/__main__.py)
- [clearml/cli/task/__main__.py](clearml/cli/task/__main__.py)
- [docs/clearml-task.md](docs/clearml-task.md)
- [docs/datasets.md](docs/datasets.md)
- [docs/logger.md](docs/logger.md)
- [docs/webapp_screenshots.gif](docs/webapp_screenshots.gif)

</details>



`clearml-task` is a command-line interface (CLI) tool that allows you to execute any Python code on a remote machine without modifying your codebase. It enables seamless integration of ClearML's experiment tracking and remote execution capabilities into existing projects with zero code changes.

For information about other CLI tools like dataset management, see [clearml-data](#8.2).

## Overview

The `clearml-task` CLI tool creates a Task in the ClearML system that can be executed remotely by a ClearML agent. It automatically captures code repositories, script parameters, execution environment, and other metadata needed for reproducible execution.

### Logic Flow and Data Flow
The CLI acts as a bridge between the local development environment and the ClearML Server. It uses the `CreateAndPopulate` class to transform CLI arguments into a structured `Task` object.

```mermaid
flowchart TD
    User[Developer] -->|"clearml-task --project ... --script ..."| CLI["clearml-task CLI (__main__.py)"]
    CLI -->|"Instantiates"| CAP["CreateAndPopulate (populate.py)"]
    CAP -->|"Analyzes"| Repo["Git Repository / Local Folder"]
    CAP -->|"Creates/Populates"| Task["Task object (task.py)"]
    Task -->|"API Call"| Backend["ClearML Server (backend_api)"]
    CLI -->|"Enqueue"| Queue["Execution Queue"]
    Queue -.->|"Picked up by"| Agent["clearml-agent"]
    Agent -->|"Executes"| Code["User Code"]
    Code -->|"Reports results"| Backend
```

Sources: [clearml/cli/task/__main__.py:1-326](), [clearml/backend_interface/task/populate.py:19-673]()

## Command-Line Usage

The CLI offers extensive configuration options for task creation and execution. It is initialized in `clearml/cli/task/__main__.py` [clearml/cli/task/__main__.py:14-199]().

```bash
clearml-task --project "MyProject" --name "MyExperiment" \
  --repo "https://github.com/user/repo.git" \
  --branch "main" \
  --script "train.py" \
  --args learning_rate=0.01 batch_size=64 \
  --queue "gpu_queue"
```

### Common Arguments

| Argument | Description | File Reference |
|----------|-------------|----------------|
| `--project` | The project name for the task | [clearml/cli/task/__main__.py:22-26]() |
| `--name` | Name for the remote task | [clearml/cli/task/__main__.py:28-32]() |
| `--repo` | Repository URL or local folder path | [clearml/cli/task/__main__.py:40-44]() |
| `--script` | Entry point script for execution (.py, .ipynb, .sh) | [clearml/cli/task/__main__.py:68-79]() |
| `--module` | Python module to execute (e.g., `torch.distributed.launch`) | [clearml/cli/task/__main__.py:88-94]() |
| `--args` | Argparse arguments to pass (key=value format) | [clearml/cli/task/__main__.py:103-109]() |
| `--queue` | Queue name for execution; if omitted, task is created as draft | [clearml/cli/task/__main__.py:111-116]() |
| `--docker` | Docker image to use for execution | [clearml/cli/task/__main__.py:131-135]() |
| `--requirements` | Requirements file to install | [clearml/cli/task/__main__.py:118-123]() |
| `--base-task-id` | Clone an existing task instead of creating new | [clearml/cli/task/__main__.py:171-176]() |

Sources: [clearml/cli/task/__main__.py:14-199]()

## System Architecture

The tool is built on top of the `clearml.backend_interface.task.populate.CreateAndPopulate` class, which handles the heavy lifting of environment capture.

```mermaid
graph TD
    subgraph "CLI Layer [clearml/cli/task/]"
        CLI["__main__.py:cli()"]
        Parser["__main__.py:setup_parser()"]
    end
    
    subgraph "Population Logic [clearml/backend_interface/task/]"
        CAP["CreateAndPopulate class"]
        CAP_Create["CAP.create_task()"]
    end
    
    subgraph "Core SDK Entities [clearml/]"
        TaskEntity["Task Class"]
        TaskInit["Task.init()"]
        TaskClone["Task.clone()"]
    end
    
    CLI --> Parser
    CLI --> CAP
    CAP --> CAP_Create
    CAP_Create -->|"If --base-task-id"| TaskClone
    CAP_Create -->|"Else"| TaskEntity
    CAP_Create -->|"Auto-patching"| TaskInit
```

Sources: [clearml/cli/task/__main__.py:200-312](), [clearml/backend_interface/task/populate.py:19-673]()

## Task Creation and Population

The `CreateAndPopulate` class [clearml/backend_interface/task/populate.py:19]() implements the logic to convert a script/repo into a `Task`.

### Workflow Steps:
1. **Task Initialization**: If `--base-task-id` is provided, it calls `Task.clone()` [clearml/backend_interface/task/populate.py:539](). Otherwise, it creates a new task using `Task._create()` [clearml/backend_interface/task/populate.py:545]().
2. **Repository Analysis**: It uses `ScriptInfo` to detect the repository URL, branch, and commit [clearml/backend_interface/task/populate.py:144-224]().
3. **Environment Capture**: Requirements are either provided via `--requirements` or `--packages`, or detected from the local environment [clearml/backend_interface/task/populate.py:348-443]().
4. **Code Patching**: If `--skip-task-init` is not set, `clearml-task` automatically injects a `Task.init()` call into the script entry point [clearml/backend_interface/task/populate.py:444-523]().
5. **Configuration**: Sets the task type (e.g., training, testing) [clearml/cli/task/__main__.py:156-162]() and tags [clearml/cli/task/__main__.py:34-38]().

### Automatic Task.init Injection
A critical feature is the ability to run unmodified code. `CreateAndPopulate` handles this by creating a git diff or modifying the script content to include the ClearML initialization [clearml/backend_interface/task/populate.py:444-523]().

```mermaid
sequenceDiagram
    participant CLI as __main__.py
    participant CAP as CreateAndPopulate
    participant Task as Task Entity
    
    CLI->>CAP: create_task(repo, script, ...)
    CAP->>CAP: Detect Repository & Commit
    CAP->>CAP: Detect Python Requirements
    CAP->>Task: Create/Clone Task
    Note over CAP, Task: If no Task.init() in script
    CAP->>CAP: Generate Diff with Task.init() call
    CAP->>Task: update_task(script_info, requirements)
    CLI->>Task: update_task_args(args)
    CLI->>Task: enqueue(queue)
```

Sources: [clearml/cli/task/__main__.py:201-312](), [clearml/backend_interface/task/populate.py:144-571]()

## Remote Execution Process

Once the task is populated and enqueued [clearml/cli/task/__main__.py:302-312](), it moves from `draft` status to `pending`.

1. **Enqueue**: The CLI calls `task.enqueue(queue_name)` [clearml/cli/task/__main__.py:304]().
2. **Agent Pickup**: A `clearml-agent` listening on that queue pulls the task.
3. **Reconstruction**: The agent uses the `script_info` (repo, commit, diff) and `requirements` captured by `clearml-task` to reconstruct the environment.
4. **Execution**: The agent runs the script (with the injected `Task.init()`), which then starts reporting metrics and artifacts back to the server.

Sources: [clearml/cli/task/__main__.py:302-312](), [clearml/backend_interface/task/populate.py:144-224]()

## Relationship with other CLI Tools

`clearml-task` is the primary tool for ad-hoc remote execution. It shares infrastructure with `clearml-data` and `clearml-hpo`.

| CLI Tool | Purpose | Code Entry Point |
|----------|---------|------------------|
| `clearml-task` | Remote execution of scripts | `clearml.cli.task.__main__.cli` [clearml/cli/task/__main__.py:201]() |
| `clearml-data` | Dataset versioning/management | `clearml.cli.data.__main__.cli` [clearml/cli/data/__main__.py:63]() |
| `clearml-hpo` | Hyperparameter optimization | `clearml.cli.hpo.__main__.main` [clearml/cli/hpo/__main__.py:1-365]() |

Sources: [clearml/cli/task/__main__.py:1-326](), [clearml/cli/data/__main__.py:1-916](), [clearml/cli/hpo/__main__.py:1-365]()

---

# Page: clearml-data

# clearml-data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clearml/backend_interface/model.py](clearml/backend_interface/model.py)
- [clearml/backend_interface/task/task.py](clearml/backend_interface/task/task.py)
- [clearml/cli/data/__main__.py](clearml/cli/data/__main__.py)
- [clearml/cli/hpo/__init__.py](clearml/cli/hpo/__init__.py)
- [clearml/cli/hpo/__main__.py](clearml/cli/hpo/__main__.py)
- [clearml/cli/task/__main__.py](clearml/cli/task/__main__.py)
- [clearml/datasets/dataset.py](clearml/datasets/dataset.py)
- [clearml/model.py](clearml/model.py)
- [clearml/task.py](clearml/task.py)
- [examples/datasets/README.md](examples/datasets/README.md)
- [examples/datasets/csv_dataset_creation.py](examples/datasets/csv_dataset_creation.py)
- [examples/datasets/data_ingestion.py](examples/datasets/data_ingestion.py)
- [examples/datasets/dataset_creation.py](examples/datasets/dataset_creation.py)
- [examples/datasets/dataset_folder_syncing.py](examples/datasets/dataset_folder_syncing.py)
- [examples/datasets/multi_parent_child_dataset.py](examples/datasets/multi_parent_child_dataset.py)
- [examples/datasets/single_parent_child_dataset.py](examples/datasets/single_parent_child_dataset.py)
- [examples/datasets/urbansounds_dataset_preprocessing.py](examples/datasets/urbansounds_dataset_preprocessing.py)
- [examples/datasets/urbansounds_get_data.py](examples/datasets/urbansounds_get_data.py)

</details>



`clearml-data` is a command-line interface (CLI) tool for dataset management and versioning within the ClearML MLOps platform. It provides capabilities for creating, tracking, and versioning datasets used in machine learning workflows, ensuring reproducibility and efficient data handling across the ML lifecycle.

For information about other CLI tools in the ClearML ecosystem, see [clearml-task](8.1) and [Other CLI Tools](8.3).

## Architecture Overview

`clearml-data` interfaces with the `clearml.Dataset` class and provides commands to manage datasets through the command line. The tool operates by creating and manipulating `Dataset` objects, which are represented as special `Task` objects (typically of type `data_processing`) in the ClearML system [clearml/backend_interface/task/task.py:125]().

### Data Flow and Code Entity Association
The following diagram maps CLI commands to the underlying SDK entities and backend services.

```mermaid
graph TD
    User["User CLI"] -- "clearml-data create" --> CLI["clearml/cli/data/__main__.py"]
    CLI -- "Dataset.create()" --> DS_Class["clearml/datasets/dataset.py:Dataset"]
    DS_Class -- "Task.create()" --> Task_Class["clearml/task.py:Task"]
    Task_Class -- "API: tasks.create" --> Backend["ClearML Server API"]
    
    CLI -- "clearml-data add" --> DS_Class
    DS_Class -- "add_files()" --> FileEntry["clearml/datasets/dataset.py:FileEntry"]
    FileEntry -- "Hashing" --> HashFunc["clearml/storage/hashing.py:sha256sum"]
    
    CLI -- "clearml-data upload" --> DS_Class
    DS_Class -- "upload()" --> StorageHelper["clearml/storage/helper.py:StorageHelper"]
    StorageHelper -- "Multipart Upload" --> RemoteStorage["S3 / GS / Azure / Local"]
```
Sources: [clearml/cli/data/__main__.py:73-101](), [clearml/datasets/dataset.py:125-180](), [clearml/task.py:152-190]()

## Dataset Object Model

Datasets in ClearML are versioned snapshots of file collections. They are mutable until finalized, after which they become immutable and can serve as parents for new versions [clearml/datasets/dataset.py:127-130]().

### Core Components
*   **`FileEntry`**: Represents a physical file, tracking its `relative_path`, `hash`, `size`, and `parent_dataset_id` [clearml/datasets/dataset.py:85-94]().
*   **`LinkEntry`**: Represents a reference to an external resource (e.g., an S3 URI) without downloading it into ClearML storage [clearml/datasets/dataset.py:108-114]().
*   **`Dataset Struct`**: An internal artifact stored in the underlying Task that maintains the `_dataset_file_entries` and `_dependency_graph` [clearml/datasets/dataset.py:188-191]().

```mermaid
classDiagram
    class Dataset {
        +dict _dataset_file_entries
        +dict _dataset_link_entries
        +dict _dependency_graph
        +Task _task
        +create(dataset_name, dataset_project)
        +add_files(path)
        +upload()
        +finalize()
    }
    class FileEntry {
        +str relative_path
        +str hash
        +int size
        +str artifact_name
    }
    class LinkEntry {
        +str link
        +str relative_path
    }
    Dataset "1" *-- "many" FileEntry
    Dataset "1" *-- "many" LinkEntry
```
Sources: [clearml/datasets/dataset.py:85-123](), [clearml/datasets/dataset.py:188-191]()

## CLI Command Implementation

The CLI entry point is located in `clearml/cli/data/__main__.py`. It uses `argparse` to dispatch to specific handler functions.

| Command | Handler Function | Logic Summary |
|---------|------------------|---------------|
| `create` | `ds_create` | Initializes a new `Dataset` object and optionally sets parent IDs [clearml/cli/data/__main__.py:73-100](). |
| `add` | `ds_add` | Calls `dataset.add_files` or `dataset.add_external_files` [clearml/cli/data/__main__.py:102-144](). |
| `sync` | `ds_sync` | Uses `dataset.sync_folder` to align local directory state with the dataset [clearml/cli/data/__main__.py:161-218](). |
| `upload` | `ds_upload` | Triggers `dataset.upload` to push local changes to `output_uri` [clearml/cli/data/__main__.py:239-253](). |
| `close` | `ds_close` | Calls `dataset.finalize()` to make the version immutable [clearml/cli/data/__main__.py:268-280](). |
| `get` | `ds_get` | Downloads dataset to local cache via `dataset.get_local_copy` [clearml/cli/data/__main__.py:347-406](). |
| `compare` | `ds_compare` | Computes diff between two dataset versions [clearml/cli/data/__main__.py:408-422](). |

Sources: [clearml/cli/data/__main__.py:63-500]()

## Key Technical Features

### 1. Differential Versioning
ClearML datasets use a dependency graph. When a dataset is created with `--parents`, it inherits all `FileEntry` objects from its parents [clearml/datasets/dataset.py:191](). The `clearml-data` CLI manages this via the `_dependency_graph` which tracks lineage across Task IDs.

### 2. Storage Abstraction
`clearml-data` leverages `StorageHelper` to support various backends. The `--storage` argument in `create` defines the base URI where data chunks are uploaded [clearml/cli/data/__main__.py:92-98]().
*   **Chunking**: Large datasets are split into ZIP chunks (default 512MB) before upload [clearml/datasets/dataset.py:168]().
*   **Hashing**: Integrity is maintained using `sha256` hashes for every file entry [clearml/datasets/dataset.py:22]().

### 3. Session State Management
The CLI maintains a local state file at `~/.clearml_data.json`. This file stores the `id` of the last accessed dataset, allowing users to run `add`, `upload`, and `close` without repeatedly providing the `--id` argument [clearml/cli/data/__main__.py:32-50]().

## Usage Examples

### Synchronizing a Local Folder
The `sync` command is a high-level wrapper that automates the `add` and `remove` logic:
```bash
clearml-data sync --folder ./my_data --name "My Dataset" --project "Data Project"
```
This maps to `Dataset.sync_folder` which compares local file hashes against the current dataset state and stages changes [clearml/cli/data/__main__.py:866-907]().

### Dataset Squashing
To flatten a deep lineage into a single version:
```bash
clearml-data squash --name "Flattened Dataset" --ids dataset_id_1 dataset_id_2
```
This implementation creates a new dataset and merges all file entries from the provided IDs, effectively "forgetting" the parent history for the new version [clearml/cli/data/__main__.py:718-724]().

## Code Pointers
*   **Dataset Class**: `clearml/datasets/dataset.py:Dataset` [clearml/datasets/dataset.py:125]()
*   **CLI Logic**: `clearml/cli/data/__main__.py` [clearml/cli/data/__main__.py:1]()
*   **Storage Drivers**: `clearml/storage/helper.py:StorageHelper` [clearml/storage/helper.py:13]()
*   **Task Binding**: `clearml/task.py:Task` [clearml/task.py:152]()

Sources: [clearml/datasets/dataset.py:1-200](), [clearml/cli/data/__main__.py:1-500](), [clearml/task.py:1-200]()

---

# Page: Other CLI Tools

# Other CLI Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [LICENSE](LICENSE)
- [clearml/automation/auto_scaler.py](clearml/automation/auto_scaler.py)
- [clearml/automation/aws_driver.py](clearml/automation/aws_driver.py)
- [clearml/automation/cloud_driver.py](clearml/automation/cloud_driver.py)
- [clearml/automation/monitor.py](clearml/automation/monitor.py)
- [clearml/cli/config/__main__.py](clearml/cli/config/__main__.py)
- [clearml/cli/data/__main__.py](clearml/cli/data/__main__.py)
- [clearml/cli/debug/__init__.py](clearml/cli/debug/__init__.py)
- [clearml/cli/debug/__main__.py](clearml/cli/debug/__main__.py)
- [clearml/cli/hpo/__init__.py](clearml/cli/hpo/__init__.py)
- [clearml/cli/hpo/__main__.py](clearml/cli/hpo/__main__.py)
- [clearml/cli/task/__main__.py](clearml/cli/task/__main__.py)
- [clearml/py.typed](clearml/py.typed)
- [setup.py](setup.py)

</details>



This page documents additional command-line interface (CLI) tools provided by ClearML beyond the main `clearml-task` and `clearml-data` utilities. These supplementary tools help with hyperparameter optimization, debugging, and configuration initialization. For information about the main task execution tool, see [clearml-task](#8.1), and for dataset management, see [clearml-data](#8.2).

## Overview

ClearML provides several specialized CLI tools for different aspects of the machine learning workflow, defined as entry points in the package configuration [setup.py:106-114]():

| CLI Tool | Entry Point Function | Purpose |
|----------|----------------------|---------|
| `clearml-param-search` | `clearml.cli.hpo.__main__:main` | Hyperparameter optimization for machine learning models |
| `clearml-debug` | `clearml.cli.debug.__main__:main` | Debugging and configuration inspection tools |
| `clearml-init` | `clearml.cli.config.__main__:main` | Initial configuration setup for ClearML |

These tools complement the main ClearML functionality and provide specialized interfaces for specific tasks within the MLOps workflow.

```mermaid
graph TD
    User(["User"])
    
    subgraph "ClearML CLI Tools"
        Task["clearml-task"]
        Data["clearml-data"]
        ParamSearch["clearml-param-search"]
        Debug["clearml-debug"]
        Init["clearml-init"]
    end
    
    subgraph "Code Entity Space"
        HPO["clearml.automation.HyperParameterOptimizer"]
        Config["clearml.backend_config.Config"]
        TaskMgmt["clearml.Task"]
        DataMgmt["clearml.Dataset"]
    end
    
    User --> Task
    User --> Data
    User --> ParamSearch
    User --> Debug
    User --> Init
    
    Task --> TaskMgmt
    Data --> DataMgmt
    ParamSearch --> HPO
    Debug --> Config
    Init --> Config
```
Sources: [setup.py:107-113](), [clearml/cli/hpo/__main__.py:14](), [clearml/cli/debug/__main__.py:6-8]()

## clearml-param-search

The `clearml-param-search` tool provides a command-line interface for hyperparameter optimization. It allows you to search for optimal hyperparameters by running multiple experiments with different parameter combinations.

### Command Structure
The tool is initialized by calling `Session.add_client("clearml-param-search", __version__)` to identify itself to the backend [clearml/cli/hpo/__main__.py:21]().

### Key Parameters
The CLI supports several search strategies and metric configurations [clearml/cli/hpo/__main__.py:33-205]():

| Parameter | Type | Description |
|-----------|------|-------------|
| `--task-id` | `str` | ID of an existing task to optimize [clearml/cli/hpo/__main__.py:50-54]() |
| `--script` | `str` | Script to run the parameter search on [clearml/cli/hpo/__main__.py:56-60]() |
| `--optimizer-class` | `choice` | `OptimizerOptuna`, `OptimizerBOHB`, `GridSearch`, `RandomSearch` [clearml/cli/hpo/__main__.py:128-132]() |
| `--objective-metric-title` | `str` | Metric title to optimize (e.g. 'validation') [clearml/cli/hpo/__main__.py:106-110]() |
| `--objective-metric-series` | `str` | Metric series to optimize (e.g. 'loss') [clearml/cli/hpo/__main__.py:112-116]() |
| `--objective-metric-sign` | `choice` | `min`, `max`, `min_global`, `max_global` [clearml/cli/hpo/__main__.py:118-126]() |

### Parameter Range Specification
Hyperparameters are defined via JSON objects passed to `--params-search` [clearml/cli/hpo/__main__.py:63-92](). These map directly to internal ClearML automation classes:
* `LogUniformParameterRange` [clearml/cli/hpo/__main__.py:74-79]()
* `UniformParameterRange` [clearml/cli/hpo/__main__.py:80-84]()
* `UniformIntegerParameterRange` [clearml/cli/hpo/__main__.py:85-89]()
* `DiscreteParameterRange` [clearml/cli/hpo/__main__.py:90-91]()

### Data Flow for HPO CLI
```mermaid
flowchart TD
    CLI["clearml-param-search"] -- "parses JSON" --> Params["ParameterRange Objects"]
    CLI -- "identifies" --> Target["Base Task / Script"]
    
    subgraph "clearml.automation"
        Params --> HPO["HyperParameterOptimizer"]
        Target --> HPO
        HPO -- "instantiates" --> Opt["Optimizer Class<br/>(Optuna/BOHB/Search)"]
    end
    
    Opt -- "controls" --> Execution["Task Cloning & Execution"]
```
Sources: [clearml/cli/hpo/__main__.py:14-17](), [clearml/cli/hpo/__main__.py:208-270]()

## clearml-debug

The `clearml-debug` tool provides utility functions for inspecting the SDK's internal state and configuration.

### Available Commands
* `token`: Decodes and prints the current session JWT token details using `session.get_decoded_token` [clearml/cli/debug/__main__.py:59-62]().
* `config dump`: Prints the active HOCON configuration. It supports filtering by path (e.g., `api` or `sdk.aws.s3`) and outputting in `json`, `yaml`, `dict`, or `hocon` formats [clearml/cli/debug/__main__.py:73-92]().

### Implementation Details
The `do_dump` function retrieves the configuration from the active session [clearml/cli/debug/__main__.py:24-27](). It uses `HOCONConverter` to transform the internal `Config` object into the requested format [clearml/cli/debug/__main__.py:51-56]().

```mermaid
graph LR
    subgraph "clearml.cli.debug"
        CLI["debug CLI"] --> Token["do_token()"]
        CLI --> Dump["do_dump()"]
    end
    
    subgraph "Core Utilities"
        Token --> Session["Session.get_decoded_token()"]
        Dump --> Wrapper["ConfigWrapper"]
        Dump --> Conv["HOCONConverter"]
    end
```
Sources: [clearml/cli/debug/__main__.py:24-62](), [clearml/cli/debug/__main__.py:8-9]()

## clearml-init

`clearml-init` is the interactive configuration wizard for the SDK. It is mapped to `clearml.cli.config.__main__:main` [setup.py:108]().

### Configuration Logic
1. **Target Detection**: It identifies the target configuration file, prioritizing `LOCAL_CONFIG_FILE_OVERRIDE_VAR` then `LOCAL_CONFIG_FILES` (usually `~/clearml.conf`) [clearml/cli/config/__main__.py:54-59]().
2. **Credential Parsing**: It accepts a pasted configuration block from the Web UI and parses it using `ConfigFactory.parse_string` [clearml/cli/config/__main__.py:92-103]().
3. **URL Verification**: It prompts for and verifies the three primary service URLs: `api_server`, `web_server`, and `files_server` [clearml/cli/config/__main__.py:143-170]().
4. **Validation**: It attempts to `verify_credentials` by performing a test connection to the `api_host` [clearml/cli/config/__main__.py:178-182]().
5. **Persistence**: Upon success, it writes a new `clearml.conf` using a template [clearml/cli/config/__main__.py:197-205]().

Sources: [clearml/cli/config/__main__.py:53-205]()

## Summary of CLI Entry Points

| Tool | Module | Key Function |
|------|--------|--------------|
| `clearml-init` | `clearml.cli.config.__main__` | `main()` |
| `clearml-param-search` | `clearml.cli.hpo.__main__` | `main()` |
| `clearml-debug` | `clearml.cli.debug.__main__` | `main()` |
| `clearml-task` | `clearml.cli.task.__main__` | `main()` |
| `clearml-data` | `clearml.cli.data.__main__` | `main()` |

Sources: [setup.py:107-113]()

---

# Page: Extensions and Utilities

# Extensions and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clearml/__init__.py](clearml/__init__.py)
- [clearml/backend_api/__init__.py](clearml/backend_api/__init__.py)
- [clearml/backend_api/session/__init__.py](clearml/backend_api/session/__init__.py)
- [clearml/backend_interface/datasets/hyper_dataset.py](clearml/backend_interface/datasets/hyper_dataset.py)
- [clearml/binding/absl_bind.py](clearml/binding/absl_bind.py)
- [clearml/binding/environ_bind.py](clearml/binding/environ_bind.py)
- [clearml/binding/import_bind.py](clearml/binding/import_bind.py)
- [clearml/config/cache.py](clearml/config/cache.py)
- [clearml/hyperdatasets/core.py](clearml/hyperdatasets/core.py)
- [clearml/hyperdatasets/management.py](clearml/hyperdatasets/management.py)
- [clearml/router/__init__.py](clearml/router/__init__.py)
- [clearml/router/endpoint_telemetry.py](clearml/router/endpoint_telemetry.py)
- [clearml/router/fastapi_proxy.py](clearml/router/fastapi_proxy.py)
- [clearml/router/proxy.py](clearml/router/proxy.py)
- [clearml/router/route.py](clearml/router/route.py)
- [clearml/router/router.py](clearml/router/router.py)
- [clearml/storage/__init__.py](clearml/storage/__init__.py)
- [clearml/utilities/async_manager.py](clearml/utilities/async_manager.py)
- [clearml/utilities/process/exit_hooks.py](clearml/utilities/process/exit_hooks.py)
- [examples/router/http_router.py](examples/router/http_router.py)
- [examples/router/requirements.txt](examples/router/requirements.txt)
- [examples/router/simple_webserver.py](examples/router/simple_webserver.py)

</details>



This document covers the various extension mechanisms and utility components that enhance the ClearML framework's core functionality. These modules provide additional capabilities for developers working with ClearML, including environment management, HTTP routing, HyperDatasets, and internal utility libraries.

## HTTP Routing

ClearML provides a comprehensive HTTP routing system for creating, managing, and monitoring HTTP endpoints. This system is designed around several key components that work together to provide flexible request handling, typically accessed via `Task.get_http_router()` [clearml/router/router.py:29-38]().

### Router Architecture

The routing system uses a proxy-based architecture to intercept and forward traffic, allowing for telemetry collection and request transformation.

| Class | Responsibility |
| :--- | :--- |
| `HttpRouter` | High-level API for creating routes and deploying proxies. [clearml/router/router.py:8-44]() |
| `HttpProxy` | Manages the lifecycle of the underlying proxy implementation (currently FastAPI). [clearml/router/proxy.py:8-28]() |
| `FastAPIProxy` | The core engine that handles async request forwarding and streaming. [clearml/router/fastapi_proxy.py:18-42]() |
| `EndpointTelemetry` | Collects metrics such as latency, request counts, and machine stats. [clearml/router/endpoint_telemetry.py:11-47]() |

### Code-to-System Mapping: HTTP Routing

The following diagram bridges the high-level routing concepts to the specific classes and methods in the codebase.

```mermaid
graph TD
    subgraph "Public API"
        TR["Task.get_http_router()"] --> HR["HttpRouter"]
    end

    subgraph "Routing Logic [clearml/router/]"
        HR -->|"create_local_route()"| HP["HttpProxy"]
        HP -->|"add_route()"| FAP["FastAPIProxy"]
        FAP -->|"_send_request()"| Target["Target URL"]
    end

    subgraph "Telemetry [clearml/router/endpoint_telemetry.py]"
        FAP -->|"on_request/on_response"| ET["EndpointTelemetry"]
        ET -->|"register_container()"| ServingAPI["Serving API"]
        ET -->|"container_status_report_daemon()"| RM["ResourceMonitor"]
    end
```

For details, see [HTTP Routing](#9.1).

**Sources:** [clearml/router/router.py:8-152](), [clearml/router/proxy.py:8-64](), [clearml/router/fastapi_proxy.py:18-124](), [clearml/router/endpoint_telemetry.py:11-90]()

## Environment Binding

ClearML provides utilities for managing environment variables and handling process creation to ensure consistent behavior across different execution environments, especially when moving from local to remote execution.

### Environment and Fork Management

The `EnvironmentBind` class captures local environment variables based on configurable patterns (e.g., wildcards like `*` or prefixes) and stores them in the Task [clearml/binding/environ_bind.py:13-70](). When running remotely, it automatically updates the OS environment with these stored values [clearml/binding/environ_bind.py:35-40]().

Additionally, the `PatchOsFork` utility ensures that ClearML's state—such as background reporting threads and exit hooks—is properly handled when processes are forked via `os.fork` or `multiprocessing` [clearml/binding/environ_bind.py:97-138]().

### Process Lifecycle and Exit Hooks

The `ExitHooks` class manages the transition of Task statuses by intercepting system signals and unhandled exceptions.

```mermaid
graph LR
    subgraph "Lifecycle Management [clearml/utilities/process/exit_hooks.py]"
        EH["ExitHooks"] -->|"hook()"| AE["atexit.register()"]
        EH -->|"exc_handler()"| SE["sys.excepthook"]
        EH -->|"signal_handler()"| SIG["signal.signal (SIGINT, SIGTERM)"]
    end
    
    SIG -->|"_exit_callback()"| TaskFlush["Task.flush()"]
    SE -->|"exception = value"| TaskStatus["Set Task Status: Failed"]
```

For details, see [Environment Binding](#9.2).

**Sources:** [clearml/binding/environ_bind.py:13-138](), [clearml/utilities/process/exit_hooks.py:11-105]()

## HyperDatasets

HyperDatasets represent an advanced dataset management system within ClearML, focusing on frame-level annotations, data views, and metadata-rich entries. Unlike standard `Dataset` objects, `HyperDataset` is built for high-performance querying and granular data manipulation.

### Core Components

The system utilizes a specialized backend interface to manage collections and versions.

| Component | File Path | Role |
| :--- | :--- | :--- |
| `HyperDataset` | [clearml/hyperdatasets/core.py:26]() | Main user interface for creating and committing dataset versions. |
| `HyperDatasetManagement` | [clearml/hyperdatasets/management.py:19]() | Utilities for listing, deleting, and fetching existing datasets. |
| `DataEntry` | [clearml/hyperdatasets/data_entry.py:15]() | Represents a single data point (frame) with metadata. |
| `HyperDatasetManagementBackend` | [clearml/backend_interface/datasets/hyper_dataset.py:12]() | Direct communication with the `datasets` service API. |

### Frame Ingestion and Committing

When data entries are added via `add_data_entries`, the system can upload local files to a destination URI, hash them for deduplication, and register them with the backend [clearml/hyperdatasets/core.py:99-158](). A commit operation then refreshes version statistics [clearml/backend_interface/datasets/hyper_dataset.py:151-179]().

For details, see [HyperDatasets](#9.3).

**Sources:** [clearml/hyperdatasets/core.py:26-158](), [clearml/hyperdatasets/management.py:19-179](), [clearml/backend_interface/datasets/hyper_dataset.py:12-179]()

## Internal Utilities

ClearML includes several internal libraries to support its infrastructure:

*   **Session Caching:** `SessionCache` handles the storage of SDK session data in `~/.clearml` to avoid repeated authentication during local development [clearml/config/cache.py:10-54]().
*   **Storage Abstraction:** `StorageManager` provides a unified interface for interacting with local and remote storage backends [clearml/storage/manager.py:3-5]().
*   **Async Management:** Utilities for handling background threads and asynchronous operations within the SDK [clearml/utilities/async_manager.py]().

**Sources:** [clearml/config/cache.py:10-54](), [clearml/storage/__init__.py:1-6]()

---

# Page: HTTP Routing

# HTTP Routing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clearml/router/__init__.py](clearml/router/__init__.py)
- [clearml/router/endpoint_telemetry.py](clearml/router/endpoint_telemetry.py)
- [clearml/router/fastapi_proxy.py](clearml/router/fastapi_proxy.py)
- [clearml/router/proxy.py](clearml/router/proxy.py)
- [clearml/router/route.py](clearml/router/route.py)
- [clearml/router/router.py](clearml/router/router.py)
- [examples/router/http_router.py](examples/router/http_router.py)
- [examples/router/multi_endpoints.py](examples/router/multi_endpoints.py)
- [examples/router/requirements.txt](examples/router/requirements.txt)
- [examples/router/simple_webserver.py](examples/router/simple_webserver.py)

</details>



## Purpose and Scope

The HTTP Routing system in ClearML provides a mechanism for creating, deploying, and managing HTTP endpoints and routes. It enables users to intercept, modify, and monitor HTTP traffic between clients and servers. This system is particularly useful for serving tasks, where a local service needs to be exposed externally or monitored for performance metrics.

## Architecture Overview

The HTTP Routing system consists of a layered architecture that bridges the ClearML SDK to a FastAPI-based proxy service.

### Component Hierarchy

The following diagram maps the high-level system components to their respective classes in the codebase.

**Component to Code Entity Map**
```mermaid
graph TD
    subgraph "User Interface (SDK)"
        HttpRouter["HttpRouter [clearml/router/router.py]"]
    end
    
    subgraph "Proxy Layer"
        HttpProxy["HttpProxy [clearml/router/proxy.py]"]
    end
    
    subgraph "Implementation & Data"
        FastAPIProxy["FastAPIProxy [clearml/router/fastapi_proxy.py]"]
        Route["Route [clearml/router/route.py]"]
        EndpointTelemetry["EndpointTelemetry [clearml/router/endpoint_telemetry.py]"]
    end
    
    HttpRouter -- "manages" --> HttpProxy
    HttpProxy -- "wraps" --> FastAPIProxy
    FastAPIProxy -- "contains" --> Route
    Route -- "triggers" --> EndpointTelemetry
```
Sources: [clearml/router/router.py:8-48](), [clearml/router/proxy.py:8-28](), [clearml/router/fastapi_proxy.py:18-31](), [clearml/router/route.py:7-22](), [clearml/router/endpoint_telemetry.py:11-47]()

### Request/Response Flow

The flow of an HTTP request through the system involves intercepting the call, applying callbacks, and recording telemetry.

**Execution Flow and Callbacks**
```mermaid
sequenceDiagram
    participant Client
    participant FAP as "FastAPIProxy"
    participant R as "Route"
    participant T as "Target Server"
    participant ET as "EndpointTelemetry"
    
    Client->>FAP: HTTP Request
    FAP->>R: on_request(request)
    R->>ET: on_request()
    Note over R: Executes request_callback
    R->>T: Forwarded Request (httpx)
    T->>R: Response
    R->>ET: on_response()
    Note over R: Executes response_callback
    R->>FAP: on_response(response, request)
    FAP->>Client: Final HTTP Response
```
Sources: [clearml/router/fastapi_proxy.py:77-98](), [clearml/router/route.py:76-94](), [clearml/router/endpoint_telemetry.py:201-206]()

## Core Components

### HttpRouter
The `HttpRouter` is the primary entry point for users, typically accessed via `Task.get_http_router()`. It manages the lifecycle of the local proxy and handles the registration of routes [clearml/router/router.py:8-40]().

- **Proxy Configuration**: `set_local_proxy_parameters` allows defining the port (default 9000), default targets, and streaming capabilities [clearml/router/router.py:53-77]().
- **Route Creation**: `create_local_route` defines how a source path (e.g., `/`) maps to a target URL (e.g., `http://localhost:8000`) [clearml/router/router.py:85-151]().

### FastAPIProxy
`FastAPIProxy` implements the underlying routing logic using `FastAPI` and `uvicorn` [clearml/router/fastapi_proxy.py:18-29]().
- **Process Isolation**: The proxy can be started in a separate subprocess via `uvicorn` [clearml/router/fastapi_proxy.py:34-41]().
- **Streaming Support**: It uses `httpx.AsyncClient` to support both standard and chunked transfer encoding, converting `httpx` responses back to `FastAPI` responses [clearml/router/fastapi_proxy.py:100-156]().
- **Default Routing**: Implements `DefaultRouteMiddleware` to handle traffic that does not match any explicitly defined route [clearml/router/fastapi_proxy.py:43-75]().

### Route
The `Route` class stores the state and logic for a specific path mapping [clearml/router/route.py:7-23]().
- **Persistent State**: Provides a `persistent_state` dictionary shared between `request_callback`, `response_callback`, and `error_callback` to track data across the request lifecycle (e.g., calculating latency) [clearml/router/route.py:21](), [clearml/router/route.py:79-89]().
- **Callback Execution**: Handles both synchronous and asynchronous callbacks using `inspect.isawaitable` [clearml/router/route.py:80-91]().

### EndpointTelemetry
`EndpointTelemetry` monitors the health and performance of the endpoint [clearml/router/endpoint_telemetry.py:11-47]().
- **Registration**: Registers the serving container with the ClearML backend using the `serving.register_container` API [clearml/router/endpoint_telemetry.py:142-146]().
- **Metric Collection**: Aggregates machine statistics (CPU, GPU, Network) via `ResourceMonitor` and maps them to backend-compatible keys [clearml/router/endpoint_telemetry.py:12-26](), [clearml/router/endpoint_telemetry.py:157-178]().
- **Reporting**: Runs a background daemon thread `container_status_report_daemon` to report statistics every 30 seconds [clearml/router/endpoint_telemetry.py:48-89]().

## Usage Patterns

### Local Route with Callbacks
Users can intercept traffic to log latency or modify payloads.

```python
def request_callback(request, persistent_state):
    persistent_state["start"] = time.time()

def response_callback(response, request, persistent_state):
    latency = time.time() - persistent_state["start"]
    print(f"Latency: {latency}")

router = task.get_http_router()
router.create_local_route(
    source="/v1/predict",
    target="http://localhost:8000/predict",
    request_callback=request_callback,
    response_callback=response_callback
)
router.deploy(wait=True)
```
Sources: [clearml/router/router.py:18-38](), [examples/router/http_router.py:22-41]()

### Multi-Endpoint Requests
A single Task can request multiple external endpoints, which is useful for tasks serving both an API and a monitoring dashboard.

```python
# Primary endpoint
task.request_external_endpoint(port=8000, protocol="http", wait=True)
# Secondary named endpoint
task.request_external_endpoint(port=8001, protocol="http", endpoint_name="debug")
```
Sources: [examples/router/multi_endpoints.py:12-24]()

## Summary of Capabilities

| Feature | Implementation Detail |
| :--- | :--- |
| **Proxy Engine** | `FastAPI` + `uvicorn` with `httpx` backend [clearml/router/fastapi_proxy.py:6-9]() |
| **Telemetry** | Automated reporting of latency, request counts, and resource usage [clearml/router/endpoint_telemetry.py:201-237]() |
| **Interception** | Request/Response/Error callbacks with shared persistent state [clearml/router/route.py:11-21]() |
| **Streaming** | Support for `transfer-encoding: chunked` [clearml/router/fastapi_proxy.py:127-137]() |
| **External Serving** | Integration with ClearML Server to request and list external URLs [examples/router/multi_endpoints.py:19-24]() |

Sources: [clearml/router/fastapi_proxy.py](), [clearml/router/endpoint_telemetry.py](), [clearml/router/route.py]()

---

# Page: Environment Binding

# Environment Binding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clearml/backend_interface/task/repo/scriptinfo.py](clearml/backend_interface/task/repo/scriptinfo.py)
- [clearml/binding/absl_bind.py](clearml/binding/absl_bind.py)
- [clearml/binding/environ_bind.py](clearml/binding/environ_bind.py)
- [clearml/binding/import_bind.py](clearml/binding/import_bind.py)
- [clearml/config/cache.py](clearml/config/cache.py)
- [clearml/config/defs.py](clearml/config/defs.py)
- [clearml/config/remote.py](clearml/config/remote.py)
- [clearml/utilities/async_manager.py](clearml/utilities/async_manager.py)
- [clearml/utilities/process/exit_hooks.py](clearml/utilities/process/exit_hooks.py)
- [examples/frameworks/tensorflow/absl_flags.py](examples/frameworks/tensorflow/absl_flags.py)
- [examples/reporting/hyper_parameters.py](examples/reporting/hyper_parameters.py)

</details>



## Purpose and Scope

Environment Binding in ClearML is a specialized subsystem designed to ensure experiment reproducibility by capturing, storing, and restoring execution context parameters. This includes OS environment variables, command-line arguments (argparse, absl-py, Click, Fire, Hydra), and process-level contexts (forks and exit codes). The system operates transparently, hooking into standard libraries to capture configuration during `Task.init()` and injecting it back into the process when running remotely via a ClearML Agent.

Sources: [clearml/binding/environ_bind.py:13-28](), [clearml/config/defs.py:11-20]()

## Environment Binding Architecture

The architecture relies on a series of specialized binding classes that are activated during Task initialization. These classes use monkey-patching and import hooks to intercept configuration data.

### Code-to-System Mapping
The following diagram bridges the high-level environment concepts to the specific classes and functions implemented in the codebase.

```mermaid
graph TD
    subgraph "Execution Context"
        TaskInit["Task.init()"]
    end

    subgraph "Binding Logic (Code Entities)"
        EnvBind["EnvironmentBind"]
        AbslBind["PatchAbsl"]
        ExitHooks["ExitHooks"]
        ForkPatch["PatchOsFork"]
    end

    subgraph "Environment Data Flow"
        OS_Env["os.environ"]
        ABSL_Flags["absl.flags.FLAGS"]
        Sys_Exit["sys.exit / signals"]
        Proc_Fork["os.fork / multiprocessing"]
    end

    TaskInit --> EnvBind
    TaskInit --> AbslBind
    TaskInit --> ForkPatch
    TaskInit --> ExitHooks

    EnvBind -.-> OS_Env
    AbslBind -.-> ABSL_Flags
    ForkPatch -.-> Proc_Fork
    ExitHooks -.-> Sys_Exit
```

Sources: [clearml/binding/environ_bind.py:18-28](), [clearml/binding/absl_bind.py:14-20](), [clearml/utilities/process/exit_hooks.py:16-56]()

## Environment Variables Binding

The `EnvironmentBind` class manages the synchronization between the local process `os.environ` and the ClearML Task's "Environment" parameter section.

### Data Flow for Environment Variables
When a Task is initialized, ClearML checks if it is running locally or remotely via `running_remotely()` [clearml/config/remote.py:5]().

| Direction | Logic | Code Reference |
| :--- | :--- | :--- |
| **Capture (Local)** | Filters `os.environ` based on `TASK_LOG_ENVIRONMENT` patterns and calls `task.connect()`. | [clearml/binding/environ_bind.py:42-69]() |
| **Restore (Remote)** | Retrieves the "Environment" section from Task parameters and calls `os.environ.update()`. | [clearml/binding/environ_bind.py:35-40]() |

The capture mechanism supports wildcards (`*`, `PREFIX*`, `*SUFFIX`). It explicitly ignores variables starting with `CLEARML_` or `TRAINS_` to avoid circular configuration issues [clearml/binding/environ_bind.py:52-59]().

Sources: [clearml/binding/environ_bind.py:30-71](), [clearml/config/defs.py:20-20]()

## Command-Line Arguments: absl-py Integration

ClearML provides deep integration for `absl-py` flags via the `PatchAbsl` class. This ensures that flags defined using `DEFINE_string`, `DEFINE_integer`, etc., are tracked as Task hyperparameters.

### absl-py Patching Sequence
The system patches both the flag definition and the parsing call to ensure dynamic updates are captured.

```mermaid
sequenceDiagram
    participant UserScript as User Script
    participant PatchAbsl as PatchAbsl (ClearML)
    participant AbslFlags as absl.flags

    UserScript->>PatchAbsl: Task.init()
    PatchAbsl->>AbslFlags: _patch_absl()
    Note over PatchAbsl, AbslFlags: Patches _defines.DEFINE_flag<br/>and FlagValues.__call__
    
    UserScript->>AbslFlags: DEFINE_string("echo", ...)
    AbslFlags->>PatchAbsl: _patched_define_flag()
    PatchAbsl->>PatchAbsl: update_parameters()
    
    UserScript->>AbslFlags: FLAGS(sys.argv)
    AbslFlags->>PatchAbsl: _patched_FLAGS_parse_call()
    PatchAbsl->>PatchAbsl: _update_current_flags()
```

When running remotely, `PatchAbsl` intercepts the `DEFINE_flag` calls and injects values from the Task's `_Arguments` section, effectively overriding the script's defaults with values provided via the ClearML UI or API [clearml/binding/absl_bind.py:72-82]().

Sources: [clearml/binding/absl_bind.py:8-53](), [clearml/binding/absl_bind.py:93-143](), [examples/frameworks/tensorflow/absl_flags.py:11-22]()

## Process Status and Exit Hooks

To accurately reflect the Task status (Completed, Failed, or Aborted) in the ClearML Backend, the SDK uses `ExitHooks` to intercept process termination.

### Exit Management
The `ExitHooks` class [clearml/utilities/process/exit_hooks.py:11]() wraps several termination vectors:
1.  **Standard Exit**: Patches `sys.exit` to capture the exit code [clearml/utilities/process/exit_hooks.py:105-107]().
2.  **Exceptions**: Patches `sys.excepthook` to capture traceback and exception details [clearml/utilities/process/exit_hooks.py:109-146]().
3.  **Signals**: Registers handlers for `SIGINT`, `SIGTERM`, `SIGSEGV`, etc. [clearml/utilities/process/exit_hooks.py:63-82]().

### Process Forking Support
The `PatchOsFork` class ensures that forked processes (common in `multiprocessing`) do not prematurely trigger "Task Completed" status or cause deadlocks. It patches `os.fork` and `multiprocessing.process.BaseProcess.run` [clearml/binding/environ_bind.py:104-138](). 

A key implementation detail is the `SimpleQueueWrapper`, which ensures that `multiprocessing.Pool` workers flush their logs and uploads to the ClearML backend before the main process terminates them [clearml/binding/environ_bind.py:72-95]().

Sources: [clearml/utilities/process/exit_hooks.py:11-146](), [clearml/binding/environ_bind.py:97-155]()

## Import Hooks for Lazy Binding

ClearML uses a post-import hook system to apply patches only when the relevant library is actually imported by the user script. This is managed by `PostImportHookPatching`.

- **Functionality**: It patches the built-in `__import__` function [clearml/binding/import_bind.py:18-19]().
- **Trigger**: When a module name matching a registered hook is imported, the corresponding patching function is executed [clearml/binding/import_bind.py:38-57]().
- **Error Handling**: `ExitHooks` includes logic to strip ClearML-specific frames from `ImportError` tracebacks to keep user logs clean [clearml/utilities/process/exit_hooks.py:120-136]().

Sources: [clearml/binding/import_bind.py:8-75](), [clearml/utilities/process/exit_hooks.py:120-136]()

## Summary of Environment Configuration Keys

The following environment variables (defined in `clearml/config/defs.py`) are critical for controlling the binding behavior:

| Variable | Role |
| :--- | :--- |
| `CLEARML_TASK_ID` | Signals remote execution mode if set. |
| `CLEARML_LOG_ENVIRONMENT` | Comma-separated list of patterns for `os.environ` capture. |
| `CLEARML_VCS_DIFF` | Stores uncommitted changes (base64) to recreate the exact code state. |
| `CLEARML_MULTI_NODE_SINGLE_TASK` | Controls reporting behavior in distributed environments (e.g., rank 0 only). |

Sources: [clearml/config/defs.py:11-51](), [clearml/config/remote.py:5-5]()

---

# Page: HyperDatasets

# HyperDatasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clearml/__init__.py](clearml/__init__.py)
- [clearml/backend_api/__init__.py](clearml/backend_api/__init__.py)
- [clearml/backend_api/services/__init__.py](clearml/backend_api/services/__init__.py)
- [clearml/backend_api/services/v2_23/datasets.py](clearml/backend_api/services/v2_23/datasets.py)
- [clearml/backend_api/services/v2_23/dataviews.py](clearml/backend_api/services/v2_23/dataviews.py)
- [clearml/backend_api/services/v2_23/frames.py](clearml/backend_api/services/v2_23/frames.py)
- [clearml/backend_api/session/__init__.py](clearml/backend_api/session/__init__.py)
- [clearml/backend_interface/datasets/hyper_dataset.py](clearml/backend_interface/datasets/hyper_dataset.py)
- [clearml/backend_interface/datasets/hyper_dataset_data_view.py](clearml/backend_interface/datasets/hyper_dataset_data_view.py)
- [clearml/hyperdatasets/__init__.py](clearml/hyperdatasets/__init__.py)
- [clearml/hyperdatasets/core.py](clearml/hyperdatasets/core.py)
- [clearml/hyperdatasets/data_entry.py](clearml/hyperdatasets/data_entry.py)
- [clearml/hyperdatasets/data_entry_image.py](clearml/hyperdatasets/data_entry_image.py)
- [clearml/hyperdatasets/data_view.py](clearml/hyperdatasets/data_view.py)
- [clearml/hyperdatasets/management.py](clearml/hyperdatasets/management.py)
- [clearml/hyperdatasets/util.py](clearml/hyperdatasets/util.py)
- [clearml/storage/__init__.py](clearml/storage/__init__.py)
- [examples/hyperdatasets/create_doc_entries.py](examples/hyperdatasets/create_doc_entries.py)
- [examples/hyperdatasets/create_image_entries.py](examples/hyperdatasets/create_image_entries.py)
- [examples/hyperdatasets/create_qa_entries.py](examples/hyperdatasets/create_qa_entries.py)
- [examples/hyperdatasets/legacy/data-ingestion/pytorch_dataset_example.py](examples/hyperdatasets/legacy/data-ingestion/pytorch_dataset_example.py)
- [examples/hyperdatasets/legacy/data-ingestion/pytorch_dataset_example_with_masks.py](examples/hyperdatasets/legacy/data-ingestion/pytorch_dataset_example_with_masks.py)
- [examples/hyperdatasets/legacy/data-registration/register_dataset_masks.py](examples/hyperdatasets/legacy/data-registration/register_dataset_masks.py)
- [examples/hyperdatasets/legacy/data-registration/register_dataset_with_roi.py](examples/hyperdatasets/legacy/data-registration/register_dataset_with_roi.py)

</details>



ClearML HyperDatasets provide an advanced system for managing versioned datasets with support for frame-level annotations, Regions of Interest (ROI), and multi-source data entries. Unlike standard file-based datasets, HyperDatasets allow for granular metadata querying and dynamic data view creation for complex ML workflows.

## Architecture and Data Flow

The HyperDataset system is built on a hierarchical structure:
1.  **HyperDataset (Collection):** A top-level container (project-scoped) for dataset versions [clearml/hyperdatasets/core.py:43-46]().
2.  **Version:** An immutable snapshot containing a collection of **DataEntries** [clearml/hyperdatasets/core.py:92-96]().
3.  **DataEntry:** A logical "frame" (e.g., a single time-step or multi-sensor capture) containing one or more **DataSubEntries** [clearml/hyperdatasets/data_entry.py:93-108]().
4.  **DataSubEntry:** The actual data reference (URI) with specific types like `DataEntryImage` for visual data [clearml/hyperdatasets/data_entry_image.py:28-40]().

### System Entity Mapping
The following diagram bridges the natural language concepts to the specific classes and backend services.

**HyperDataset Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Collection["Dataset Collection"]
        Snapshot["Dataset Version"]
        Frame["Logical Frame"]
        Blob["Data Source/Blob"]
    end

    subgraph "Code Entity Space"
        HyperDataset["class HyperDataset"]
        HyperDatasetBackend["class HyperDatasetManagementBackend"]
        DataEntry["class DataEntry"]
        DataSubEntry["class DataSubEntry"]
        DatasetService["service datasets"]
    end

    Collection --- HyperDataset
    Snapshot --- HyperDataset
    Frame --- DataEntry
    Blob --- DataSubEntry
    
    HyperDataset -- "calls" --> HyperDatasetBackend
    HyperDatasetBackend -- "API Request" --> DatasetService
    DataEntry -- "contains" --> DataSubEntry
```
**Sources:** [clearml/hyperdatasets/core.py:26-31](), [clearml/backend_interface/datasets/hyper_dataset.py:12-15](), [clearml/hyperdatasets/data_entry.py:93-108]().

## Core Classes

### HyperDataset
The primary interface for creating and managing dataset versions. It inherits from `HyperDatasetManagement` to provide lifecycle methods like `get`, `list`, and `delete` [clearml/hyperdatasets/management.py:19-29]().

*   **Initialization:** Requires `project_name`, `dataset_name`, and `version_name`. It uses `HyperDatasetManagementBackend` to interface with the `datasets` API service [clearml/hyperdatasets/core.py:31-96]().
*   **Data Ingestion:** The `add_data_entries` method handles batching, uploading local files via `StorageManager`, and registering entries with the backend [clearml/hyperdatasets/core.py:99-157]().
*   **Vector Support:** Supports `field_mappings` for dense vector types (e.g., embeddings for semantic search), requiring ClearML Server >= 3.25 [clearml/hyperdatasets/core.py:52-66]().

### DataEntry and DataSubEntry
These classes represent the metadata and data references.
*   **DataEntry:** Acts as a container for multiple sub-entries. It supports attaching annotations and vector embeddings [clearml/hyperdatasets/data_entry.py:118-136]().
*   **DataSubEntryImage:** A specialized sub-entry for images, supporting `width`, `height`, `masks_source`, and ROI-based annotations [clearml/hyperdatasets/data_entry_image.py:28-70]().

**Sources:** [clearml/hyperdatasets/core.py:26-96](), [clearml/hyperdatasets/data_entry.py:93-116](), [clearml/hyperdatasets/data_entry_image.py:28-70]().

## DataViews and Querying

A `DataView` is a dynamic, searchable view over one or more HyperDataset versions. It allows users to filter data using Lucene queries and define iteration behavior (random, sequential, infinite) [clearml/hyperdatasets/data_view.py:212-230]().

### HyperDatasetQuery
Used to define the filters for a `DataView`. It supports:
*   **Source Query:** Lucene query applied to the frame source metadata [clearml/hyperdatasets/data_view.py:98]().
*   **Frame Query:** Lucene query applied to the frame-level metadata [clearml/hyperdatasets/data_view.py:99]().
*   **ROI Filtering:** Strategy for filtering based on Regions of Interest [clearml/hyperdatasets/data_view.py:101]().

**DataView Interaction Flow**
```mermaid
sequenceDiagram
    participant User
    participant DV as DataView
    participant HQ as HyperDatasetQuery
    participant BE as DataViewManagementBackend
    participant API as Dataviews Service

    User->>HQ: Define filters (Lucene, ROI)
    User->>DV: add_query(HQ)
    User->>DV: set_iteration(order, infinite)
    DV->>BE: create/update(filters, versions)
    BE->>API: CreateRequest / UpdateRequest
    API-->>BE: dataview_id
    BE-->>DV: dataview_id
```
**Sources:** [clearml/hyperdatasets/data_view.py:49-117](), [clearml/backend_interface/datasets/hyper_dataset_data_view.py:17-50](), [clearml/hyperdatasets/util.py:10-22]().

## Implementation Details

### Data Registration
Registration involves mapping local files to remote storage and informing the backend of the metadata.

| Function | Description | File Reference |
| :--- | :--- | :--- |
| `add_data_entries` | Orchestrates upload and registration in batches. | [clearml/hyperdatasets/core.py:99]() |
| `_upload_data_entries` | Uses `StorageManager` to move local files to `upload_destination`. | [clearml/hyperdatasets/core.py:133]() |
| `_register_data_entries` | Sends metadata frames to the backend via `save_data_entries`. | [clearml/hyperdatasets/core.py:146]() |
| `commit_version` | Finalizes a draft version and triggers statistics calculation. | [clearml/backend_interface/datasets/hyper_dataset.py:151]() |

### Metadata and Vector Mapping
When creating a HyperDataset, `field_mappings` can be defined to allow the backend to index metadata fields as dense vectors for high-performance similarity searches [clearml/hyperdatasets/core.py:57-63]().

```python
field_mappings = {
    "meta.qa_vector": {
        "type": "dense_vector",
        "element_type": "float",
        "dims": 768,
    }
}
```
**Sources:** [clearml/hyperdatasets/core.py:52-66](), [clearml/backend_interface/datasets/hyper_dataset.py:39-50]().

### Task Integration
Tasks can be bound to DataViews using `set_dataview`. This serializes the DataView definition into the Task's `input` section, allowing the ClearML UI to display the dataset configuration used for a specific experiment [clearml/hyperdatasets/util.py:10-22]().

**Sources:** [clearml/hyperdatasets/util.py:10-88]().

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clearml/automation/controller.py](clearml/automation/controller.py)
- [clearml/automation/job.py](clearml/automation/job.py)
- [clearml/backend_api/config/default/api.conf](clearml/backend_api/config/default/api.conf)
- [clearml/backend_api/session/defs.py](clearml/backend_api/session/defs.py)
- [clearml/backend_api/session/session.py](clearml/backend_api/session/session.py)
- [clearml/backend_config/config.py](clearml/backend_config/config.py)
- [clearml/backend_config/environment.py](clearml/backend_config/environment.py)
- [clearml/backend_interface/logger.py](clearml/backend_interface/logger.py)
- [clearml/backend_interface/metrics/events.py](clearml/backend_interface/metrics/events.py)
- [clearml/backend_interface/metrics/interface.py](clearml/backend_interface/metrics/interface.py)
- [clearml/backend_interface/metrics/reporter.py](clearml/backend_interface/metrics/reporter.py)
- [clearml/backend_interface/model.py](clearml/backend_interface/model.py)
- [clearml/backend_interface/task/log.py](clearml/backend_interface/task/log.py)
- [clearml/backend_interface/task/populate.py](clearml/backend_interface/task/populate.py)
- [clearml/backend_interface/task/repo/scriptinfo.py](clearml/backend_interface/task/repo/scriptinfo.py)
- [clearml/backend_interface/task/task.py](clearml/backend_interface/task/task.py)
- [clearml/binding/artifacts.py](clearml/binding/artifacts.py)
- [clearml/binding/frameworks/fastai_bind.py](clearml/binding/frameworks/fastai_bind.py)
- [clearml/binding/frameworks/tensorflow_bind.py](clearml/binding/frameworks/tensorflow_bind.py)
- [clearml/binding/matplotlib_bind.py](clearml/binding/matplotlib_bind.py)
- [clearml/config/__init__.py](clearml/config/__init__.py)
- [clearml/config/defs.py](clearml/config/defs.py)
- [clearml/config/remote.py](clearml/config/remote.py)
- [clearml/datasets/dataset.py](clearml/datasets/dataset.py)
- [clearml/debugging/timer.py](clearml/debugging/timer.py)
- [clearml/logger.py](clearml/logger.py)
- [clearml/model.py](clearml/model.py)
- [clearml/storage/archive.py](clearml/storage/archive.py)
- [clearml/storage/cache.py](clearml/storage/cache.py)
- [clearml/storage/callbacks.py](clearml/storage/callbacks.py)
- [clearml/storage/hashing.py](clearml/storage/hashing.py)
- [clearml/storage/helper.py](clearml/storage/helper.py)
- [clearml/storage/manager.py](clearml/storage/manager.py)
- [clearml/storage/util.py](clearml/storage/util.py)
- [clearml/task.py](clearml/task.py)
- [clearml/utilities/hashing.py](clearml/utilities/hashing.py)
- [clearml/utilities/plotly_reporter.py](clearml/utilities/plotly_reporter.py)
- [clearml/utilities/plotlympl/mplexporter/exporter.py](clearml/utilities/plotlympl/mplexporter/exporter.py)
- [clearml/utilities/plotlympl/mpltools.py](clearml/utilities/plotlympl/mpltools.py)
- [clearml/utilities/plotlympl/renderer.py](clearml/utilities/plotlympl/renderer.py)
- [clearml/utilities/process/mp.py](clearml/utilities/process/mp.py)
- [dev-requirements.txt](dev-requirements.txt)
- [examples/frameworks/tensorflow/absl_flags.py](examples/frameworks/tensorflow/absl_flags.py)
- [examples/reporting/hyper_parameters.py](examples/reporting/hyper_parameters.py)

</details>



This page provides definitions for codebase-specific terminology, jargon, and domain concepts used within the ClearML repository. It is intended for onboarding engineers to bridge the gap between high-level MLOps concepts and their specific implementations in the code.

## Core System Entities

### Task
The central unit of work in ClearML. A `Task` represents a single execution of a script or a process. It acts as a container for hyperparameters, logs, artifacts, and metadata [clearml/task.py:152-161](). 
*   **Implementation**: Inherits from `_Task` in `clearml/backend_interface/task/task.py` [clearml/task.py:152]().
*   **Main Execution Task**: The specific Task context associated with the currently running Python script, typically initialized via `Task.init()` [clearml/task.py:158-161]().

### Model
A representation of a machine learning model, including its weights (stored as files), framework (e.g., PyTorch, TensorFlow), and configuration [clearml/model.py:59-86]().
*   **InputModel**: A model used as an input to a Task (e.g., for fine-tuning) [clearml/model.py:112]().
*   **OutputModel**: A model generated by a Task [clearml/model.py:112]().

### Dataset
A versioned, immutable snapshot of a collection of files [clearml/datasets/dataset.py:125-138](). Datasets support incremental updates by tracking changes relative to a parent dataset [clearml/datasets/dataset.py:188-191]().

### Pipeline
A Directed Acyclic Graph (DAG) of Tasks where each node represents a step in a workflow [clearml/automation/controller.py:43-49]().
*   **PipelineController**: Manages the execution, cloning, and monitoring of individual steps (Nodes) [clearml/automation/controller.py:43-50]().

---

## Technical Jargon & Domain Terms

### Artifact
Any data object (files, DataFrames, dictionaries, etc.) produced by a Task that needs to be persisted [clearml/binding/artifacts.py:108-111]().
*   **Data Flow**: Objects are serialized, uploaded to remote storage via `StorageManager`, and registered in the Task's metadata [clearml/binding/artifacts.py:204-222]().

### Storage Backend / Driver
Abstraction layer for interacting with different storage protocols (S3, GS, Azure, Local, Http) [clearml/storage/helper.py:109-112]().
*   **_Driver**: Base abstract class defining `upload_object`, `download_object`, and `list_container_objects` [clearml/storage/helper.py:109-192]().

### ScriptInfo
A structure that captures the environment of a Task, including the Git repository URL, commit ID, local uncommitted changes (diff), and the entry point script [clearml/backend_interface/task/repo/scriptinfo.py:32-35](). This ensures reproducibility by allowing a `clearml-agent` to reconstruct the exact code state [clearml/backend_interface/task/populate.py:20-37]().

### Monkey-Patching / Binding
The technique ClearML uses to automatically intercept calls to ML frameworks (like `torch.save` or `tf.summary`) to log data without user code changes [clearml/task.py:74-95]().
*   **Example**: `PatchPyTorchModelIO` intercepts PyTorch model saving to automatically register an `OutputModel` [clearml/task.py:84]().

---

## Code Entity Mapping Diagrams

### Task Initialization and Data Flow
The following diagram illustrates how a user's script interacts with the `Task` class and how data flows into the backend services.

**Title: Task Initialization Space**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Script"]
        B["Experiment Tracking"]
        C["Remote Backend"]
    end

    subgraph "Code Entity Space"
        A -->|calls| D["Task.init()"]
        D -->|instantiates| E["clearml.task.Task"]
        E -->|manages| F["DevWorker"]
        E -->|uses| G["Session"]
        G -->|API Request| H["backend_api.services.tasks"]
        F -->|Heartbeat| H
        E -->|Logs via| I["Logger"]
        I -->|Events| J["backend_api.services.events"]
    end
```
**Sources:** [clearml/task.py:152-183](), [clearml/backend_interface/task/task.py:169-194](), [clearml/backend_api/session/session.py:67-152]()

### Storage and Artifact Management
This diagram bridges the concept of "Saving a File" to the underlying storage drivers and caching mechanisms.

**Title: Artifact Storage Pipeline**
```mermaid
graph LR
    subgraph "Natural Language Space"
        User["User saves CSV"]
        Remote["Remote S3 Bucket"]
    end

    subgraph "Code Entity Space"
        User -->|Task.upload_artifact| Art["binding.artifacts.Artifacts"]
        Art -->|uses| SM["storage.manager.StorageManager"]
        SM -->|checks| Cache["storage.cache.CacheManager"]
        SM -->|dispatches| SH["storage.helper.StorageHelper"]
        SH -->|instantiates| Driver["storage.helper._Driver"]
        Driver -->|S3 Protocol| Remote
    end
```
**Sources:** [clearml/binding/artifacts.py:108-140](), [clearml/storage/manager.py:20-58](), [clearml/storage/helper.py:109-150]()

---

## Common Abbreviations

| Abbreviation | Full Term | Context / Code Pointer |
| :--- | :--- | :--- |
| **VCS** | Version Control System | Used in `ScriptInfo` to detect Git/Hg [clearml/backend_interface/task/repo/scriptinfo.py:23-28](). |
| **HPO** | Hyperparameter Optimization | Managed by `HyperParameterOptimizer` [clearml/task.py:164](). |
| **SDK** | Software Development Kit | Refers to the `clearml` Python package itself. |
| **CWD** | Current Working Directory | Used during Task population to set script execution path [clearml/backend_interface/task/populate.py:138](). |
| **JWT** | JSON Web Token | Used for authentication in `Session` [clearml/backend_api/session/session.py:12](). |

---

## Implementation Details: Task Lifecycle

A Task transitions through several statuses defined in `TaskStatusEnum` [clearml/backend_interface/task/task.py:134-154]().

1.  **Created**: Task object exists in the database but hasn't run.
2.  **Queued**: Task is waiting for a `clearml-agent` to pull it from a `Queue`.
3.  **In Progress**: Task is currently executing.
4.  **Completed / Failed / Stopped**: Terminal states based on exit code or manual intervention.

**Lifecycle Management Logic:**
*   `Task.init()`: Entry point that handles identity resolution and backend registration [clearml/task.py:174]().
*   `DevWorker`: A background thread that handles heartbeats and console output synchronization while the Task is "In Progress" [clearml/backend_interface/task/development/worker.py]().
*   `ExitHooks`: Registered during `Task.init()` to ensure the Task status is updated to `Completed` or `Failed` when the Python process exits [clearml/task.py:134]().

**Sources:** [clearml/task.py:152-194](), [clearml/backend_interface/task/task.py:112-154](), [clearml/backend_interface/task/populate.py:20-62]()