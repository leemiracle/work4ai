<!-- source: DeepWiki mcp.deepwiki.com · repo clearml/clearml · page 1 Overview · fetched 2026-11-28 -->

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

