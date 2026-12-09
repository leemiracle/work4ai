<!-- source: DeepWiki mcp.deepwiki.com · repo aimhubio/aim · page 3 SDK · fetched 2026-11-28 -->

# SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [aim/__about__.py](aim/__about__.py)
- [aim/cli/runs/commands.py](aim/cli/runs/commands.py)
- [aim/cli/runs/utils.py](aim/cli/runs/utils.py)
- [aim/cli/storage/commands.py](aim/cli/storage/commands.py)
- [aim/cli/up/commands.py](aim/cli/up/commands.py)
- [aim/ext/transport/remote_resource.py](aim/ext/transport/remote_resource.py)
- [aim/sdk/index_manager.py](aim/sdk/index_manager.py)
- [aim/sdk/repo.py](aim/sdk/repo.py)
- [aim/sdk/run.py](aim/sdk/run.py)
- [aim/storage/locking.py](aim/storage/locking.py)
- [aim/storage/rockscontainer.pyx](aim/storage/rockscontainer.pyx)
- [aim/storage/structured/sql_engine/utils.py](aim/storage/structured/sql_engine/utils.py)
- [aim/web/api/projects/project.py](aim/web/api/projects/project.py)
- [aim/web/api/utils.py](aim/web/api/utils.py)
- [aim/web/configs.py](aim/web/configs.py)
- [docs/source/_static/images/logo.svg](docs/source/_static/images/logo.svg)

</details>



The Aim SDK provides a Python interface for tracking machine learning experiments, metrics, and artifacts. It serves as the primary way for developers to log and query ML experiment data with Aim. This page details the core components of the SDK, the tracking functionality, and how developers can use it to manage their ML workflows.

For information on the overall architecture of Aim, see [Architecture](#2). For UI-specific details, see [UI System](#4).

## SDK Overview

Aim's SDK is designed to provide an easy-to-use interface for tracking machine learning experiments while offering the flexibility to capture diverse types of data. At its core, the SDK consists of two main components:

1. **Run** - The central class for tracking experiment data
2. **Repo** - The class that manages the underlying storage and access patterns

```mermaid
flowchart LR
    subgraph "SDK Core Components"
        Run["Run Class"] 
        Repo["Repo Class"]
        Sequence["Sequence Classes"]
        RunTracker["RunTracker"]
    end
    
    subgraph "Tracking Objects"
        Metric["Metric"]
        Images["Images"]
        Audios["Audios"]
        Texts["Texts"]
        Figures["Figures"]
        Distribution["Distribution"]
    end
    
    subgraph "Storage & Context"
        Context["Context"]
        Storage["Storage System"]
    end
    
    Run --> RunTracker
    RunTracker --> Sequence
    Sequence --> |"Specializations"| Metric
    Sequence --> |"Specializations"| Images
    Sequence --> |"Specializations"| Audios
    Sequence --> |"Specializations"| Texts
    Sequence --> |"Specializations"| Figures
    Sequence --> |"Specializations"| Distribution
    
    Run --> Repo
    Repo --> Storage
    RunTracker --> Context
```

Sources:
- [aim/sdk/__init__.py:1-14]()
- [aim/sdk/run.py:42-55]()
- [aim/sdk/repo.py:1-10]()

## Run Class - Core Tracking Interface

The `Run` class serves as the main interface for tracking ML experiments. It's responsible for:

1. Creating and managing experiment runs
2. Tracking metrics, parameters, and artifacts
3. Managing run metadata (name, description, tags, etc.)
4. Providing access to tracked data

```mermaid
classDiagram
    class Run {
        +hash: str
        +repo: Repo
        +props
        +name: str
        +description: str
        +experiment: str
        +tags: list
        +track(value, name, step, epoch, context)
        +get_metric(name, context)
        +get_image_sequence(name, context)
        +metrics()
        +__setitem__(key, val)
        +__getitem__(key)
        +log_artifact(path, name)
    }
    
    class RunTracker {
        -sequence_infos
        +__call__(value, name, step, epoch, context)
        -_track(value, track_time, name, step, epoch, context)
        -_update_sequence_info(ctx_id, name, val, step)
    }
    
    class Repo {
        +path: str
        +query_runs(query)
        +query_metrics(query)
        +request_tree(name, sub, read_only)
    }
    
    Run --> RunTracker: uses
    Run --> Repo: references
```

Key capabilities of the `Run` class include:

### 1. Basic Run Creation and Configuration
```python
# Create a new run
run = Run()  

# Set run properties
run.name = "experiment_1"
run.description = "Testing learning rate impact"
run.experiment = "learning_rate_study"

# Add tags
run.add_tag("best_run")
```

### 2. Tracking Metrics and Objects
```python
# Track a single value
run.track(0.95, name="accuracy", step=10, context={"subset": "validation"})

# Track multiple values at once
run.track({
    "loss": 0.25,
    "accuracy": 0.92
}, step=10, context={"subset": "validation"})
```

### 3. Storing Run Parameters
```python
# Set parameters
run["hparams"] = {
    "learning_rate": 0.001,
    "batch_size": 32,
    "model_type": "resnet50"
}

# Access parameters
learning_rate = run["hparams"]["learning_rate"]
```

### 4. Artifact Management
```python
# Set artifacts URI
run.set_artifacts_uri("s3://my-bucket/artifacts/")

# Log an artifact
run.log_artifact("./model_weights.h5", "final_model")
```

Sources:
- [aim/sdk/run.py:259-727]()
- [README.md:212-226]()

## Repo Class - Repository Management

The `Repo` class manages the underlying storage and provides interfaces for:

1. Creating and accessing repositories
2. Managing runs
3. Querying runs and metrics
4. Managing the repository structure

```mermaid
classDiagram
    class Repo {
        +path: str
        +root_path: str
        +read_only: bool
        +from_path(path, read_only, init)
        +default_repo()
        +iter_runs()
        +get_run(run_hash)
        +query_runs(query)
        +query_metrics(query)
        +delete_run(run_hash)
        +request_tree(name, sub, read_only)
    }
    
    class Container {
        +path
        +items()
        +tree()
        +set(key, value)
        +delete(key)
    }
    
    class DB {
        +find_run(hash)
        +create_run(hash)
    }
    
    Repo --> Container: uses
    Repo --> DB: uses for structured data
```

Key capabilities of the `Repo` class include:

### 1. Repository Creation and Access
```python
# Create/access default repository
repo = Repo.default_repo()

# Access specific repository
repo = Repo.from_path("/path/to/repo")

# Initialize a new repository
repo = Repo.from_path("/path/to/repo", init=True)
```

### 2. Run Management
```python
# Get all runs
runs = list(repo.iter_runs())

# Get a specific run
run = repo.get_run("3df703c")

# Delete a run
repo.delete_run("3df703c")
```

### 3. Querying
```python
# Query runs
for run in repo.query_runs("run.hparams.learning_rate > 0.001").iter_runs():
    print(run.hash)

# Query metrics
for metric in repo.query_metrics("run.hparams.batch_size == 32 and metric.name == 'loss'").iter():
    steps, values = metric.values.sparse_numpy()
```

Sources:
- [aim/sdk/repo.py:92-607]()
- [README.md:289-305]()

## Tracking Capabilities

The SDK provides support for tracking various types of data:

| Data Type | Tracking Method | Description |
|-----------|----------------|-------------|
| Metrics (numbers) | `run.track(1.0, name="loss")` | Numeric values for metrics |
| Images | `run.track(Image(...), name="samples")` | Visual outputs |
| Audio | `run.track(Audio(...), name="audio_samples")` | Audio data |
| Text | `run.track(Text(...), name="predictions")` | Text data |
| Distributions | `run.track(Distribution(...), name="weights_dist")` | Statistical distributions |
| Figures | `run.track(Figure(...), name="plots")` | Custom plots and figures |
| Parameters | `run["hparams"] = {...}` | Run configurations and hyperparameters |
| Artifacts | `run.log_artifact("model.h5")` | File attachments for a run |

```mermaid
flowchart TD
    subgraph "Tracking Data Flow"
        User["ML Training Code"]
        RunTrack["run.track()"]
        RunParam["run[param_name]"]
        RunLog["run.log_artifact()"]
        
        RunTracker["RunTracker"]
        Meta["Meta Tree Storage"]
        Series["Series Tree Storage"]
        SequenceSystem["Sequence System"]
        ArtifactSystem["Artifact Storage"]
        
        User --> RunTrack
        User --> RunParam
        User --> RunLog
        
        RunTrack --> RunTracker
        RunTracker --> SequenceSystem
        SequenceSystem --> Meta
        SequenceSystem --> Series
        
        RunParam --> Meta
        RunLog --> ArtifactSystem
    end
```

The tracking system uses a context-based approach to organize metrics:

1. **Name**: Identifies the tracked sequence (e.g., "loss", "accuracy")
2. **Context**: Additional metadata to categorize the value (e.g., `{"subset": "validation"}`)
3. **Step/Epoch**: Records when in the training process the value was captured

Sources:
- [aim/sdk/tracker.py:48-289]()
- [aim/sdk/run.py:394-456]()

## Integration with ML Frameworks

Aim provides built-in integration with popular machine learning frameworks:

```mermaid
flowchart TB
    subgraph "SDK Adapters & Integration"
        SDK["Aim SDK"]
        Run["Run"]
        
        PyTorchLightning["PyTorch Lightning"]
        PyTorchIgnite["PyTorch Ignite"]
        HuggingFace["Hugging Face"]
        Keras["Keras/TF"]
        XGBoost["XGBoost"]
        CatBoost["CatBoost"]
        LightGBM["LightGBM"]
        FastAI["fastai"]
        MXNet["MXNet"]
        Optuna["Optuna"]
        
        PyTorchLightning --> |"Callback"| SDK
        PyTorchIgnite --> |"Callback"| SDK
        HuggingFace --> |"Callback"| SDK
        Keras --> |"Callback"| SDK
        XGBoost --> |"Callback"| SDK
        CatBoost --> |"Callback"| SDK
        LightGBM --> |"Callback"| SDK
        FastAI --> |"Callback"| SDK
        MXNet --> |"Callback"| SDK
        Optuna --> |"Callback"| SDK
        
        SDK --> Run
    end
```

Framework integrations are typically implemented as callbacks that connect to the framework's training loop and automatically track metrics.

Sources:
- [README.md:262-279]()

## Storage System

The Aim SDK uses a layered storage approach to efficiently store and query experiment data:

```mermaid
flowchart TD
    subgraph "SDK Storage Architecture"
        Run["Run"]
        Repo["Repo"]
        
        MetaTree["Meta Tree"]
        SeriesTree["Series Tree"]
        
        RocksDB["RocksDB Container"]
        SQLite["SQLite (Structured DB)"]
        
        Run --> Repo
        Repo --> MetaTree
        Repo --> SeriesTree
        Repo --> SQLite
        
        MetaTree --> RocksDB
        SeriesTree --> RocksDB
        
        subgraph "Data Types"
            RunProps["Run Properties"]
            Metrics["Metrics"]
            Objects["Objects (Images, etc.)"]
            Params["Parameters"]
        end
        
        RunProps --> SQLite
        Metrics --> SeriesTree
        Objects --> SeriesTree
        Params --> MetaTree
    end
```

The storage system consists of:

1. **RocksDB Containers**: Fast key-value storage for time-series data and metadata
2. **SQLite Database**: Structured storage for run properties and structured data
3. **Tree Views**: Hierarchical views of the data for organized access
4. **Series Storage**: Specialized storage for sequence data like metrics and objects

Sources:
- [aim/storage/rockscontainer.pyx:59-175]()
- [aim/sdk/repo.py:272-368]()

## Remote Tracking

Aim supports remote tracking to allow distributed training processes to log data to a central repository:

```mermaid
sequenceDiagram
    participant Client as "Training Client"
    participant RemoteRun as "Remote Run"
    participant Server as "Remote Tracking Server"
    participant Repo as "Aim Repository"
    
    Client->>RemoteRun: run = Run()
    RemoteRun->>Server: Connect & authenticate
    
    Client->>RemoteRun: run.track(value, name)
    RemoteRun->>Server: Send data
    Server->>Repo: Store data
    
    Client->>RemoteRun: run["hparams"] = {...}
    RemoteRun->>Server: Send params
    Server->>Repo: Store params
    
    Client->>RemoteRun: run.log_artifact(path)
    RemoteRun->>Server: Upload artifact
    Server->>Repo: Store artifact
    
    loop Heartbeat
        RemoteRun->>Server: Send heartbeat
        Server->>Repo: Update run status
    end
```

Remote tracking allows:
1. Distributed training processes to report to a central Aim repository
2. Teams to share a common experiment tracking server
3. Cloud training jobs to log to a persistent repository

Sources:
- [aim/sdk/run.py:312-321]()
- [aim/sdk/repo.py:123-125]()
- [aim/ext/transport/remote_resource.py:1-17]()

## Command Line Interface

The SDK integrates with the Aim CLI for repository and run management:

```mermaid
flowchart LR
    subgraph "CLI Tools"
        AimUp["aim up"]
        AimRuns["aim runs"]
        AimStorage["aim storage"]
    end
    
    subgraph "SDK"
        Repo["Repo"]
        Run["Run"]
        RepoIndexManager["RepoIndexManager"]
        RunStatusManager["RunStatusManager"]
    end
    
    AimUp --> Repo
    AimUp --> RepoIndexManager
    AimUp --> RunStatusManager
    
    AimRuns --> Repo
    AimRuns --> Run
    
    AimStorage --> Repo
```

Key CLI commands include:

1. **`aim up`**: Start the Aim UI server to visualize experiment data
2. **`aim runs`**: Manage runs (list, remove, copy, move)
3. **`aim storage`**: Manage repository storage and optimize data format

Sources:
- [aim/cli/up/commands.py:31-144]()
- [aim/cli/runs/commands.py:15-148]()
- [aim/cli/storage/commands.py:13-147]()

## Run Status Tracking

The SDK includes functionality to track the status of runs, detect stalled runs, and generate notifications:

```mermaid
flowchart TD
    subgraph "Run Status Tracking"
        Run["Run"]
        RunStatusReporter["RunStatusReporter"]
        FileManager["FileManager"]
        HeartbeatReporter["HeartbeatReporter"]
        RunStatusWatcher["RunStatusWatcher"]
        NotificationQueue["NotificationQueue"]
        
        Run --> RunStatusReporter
        Run --> HeartbeatReporter
        RunStatusReporter --> FileManager
        RunStatusWatcher --> FileManager
        RunStatusWatcher --> NotificationQueue
    end
```

This system enables:
1. Detecting when runs are active or completed
2. Identifying stalled or failed runs
3. Sending notifications for important run events

Sources:
- [aim/sdk/run_status_watcher.py:22-234]()
- [aim/sdk/reporter/file_manager.py:11-59]()

## SDK Usage Examples

Here are common usage patterns for the Aim SDK:

### Basic Experiment Tracking

```python
from aim import Run

# Initialize a new run
run = Run()

# Set run parameters
run["hparams"] = {
    "learning_rate": 0.001,
    "batch_size": 32,
    "model": "resnet50"
}

# Track metrics
for epoch in range(10):
    for step in range(100):
        # Track training metrics
        run.track(0.9 - 0.01 * epoch, name="accuracy", step=step, epoch=epoch, 
                 context={"subset": "train"})
        run.track(0.2 + 0.01 * epoch, name="loss", step=step, epoch=epoch, 
                 context={"subset": "train"})
        
        # Track validation metrics
        if step % 10 == 0:
            run.track(0.85 - 0.01 * epoch, name="accuracy", step=step, epoch=epoch, 
                     context={"subset": "val"})
            run.track(0.25 + 0.01 * epoch, name="loss", step=step, epoch=epoch, 
                     context={"subset": "val"})
```

### Querying Experiment Data

```python
from aim import Repo

# Access repository
repo = Repo.from_path("/path/to/repo")

# Query runs with specific criteria
runs = repo.query_runs("run.hparams.learning_rate > 0.001 and run.tags.contains('best_model')")

# Query metrics for comparison
metrics = repo.query_metrics(
    "run.hparams.batch_size == 32 and metric.name == 'accuracy' and metric.context.subset == 'val'"
)

# Process metrics
for metric in metrics:
    run_hash = metric.run.hash
    steps, values = metric.values.numpy()
    max_val = values.max()
    print(f"Run {run_hash}: Max accuracy {max_val}")
```

Sources:
- [README.md:210-226]()
- [README.md:289-305]()

## Conclusion

The Aim SDK provides a powerful interface for tracking and managing machine learning experiments. It enables seamless integration with ML workflows through:

1. A simple yet flexible tracking API
2. Support for a wide range of data types
3. Integration with popular ML frameworks
4. Efficient storage and querying mechanisms
5. Support for remote tracking in distributed environments

This combination makes it a comprehensive solution for ML experiment tracking, enabling reproducibility, comparison, and systematic experimentation in machine learning research and development.

---

