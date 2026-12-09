<!-- source: DeepWiki mcp.deepwiki.com · repo clearml/clearml · page 8 CLI Tools · fetched 2026-11-28 -->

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

