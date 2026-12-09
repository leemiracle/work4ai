<!-- source: DeepWiki mcp.deepwiki.com · repo aimhubio/aim · page 1 Overview · fetched 2026-11-28 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [aim/VERSION](aim/VERSION)
- [aim/__about__.py](aim/__about__.py)
- [aim/web/ui/package-lock.json](aim/web/ui/package-lock.json)
- [aim/web/ui/package.json](aim/web/ui/package.json)
- [docs/source/_static/images/logo.svg](docs/source/_static/images/logo.svg)

</details>



This document provides a high-level introduction to Aim, an open-source experiment tracking tool designed for machine learning workflows. It explains the system's purpose, core components, architecture, and how data flows through the system. For more detailed information about specific components, refer to their dedicated wiki pages.

## Purpose and Scope

Aim is designed to track, visualize, and compare ML experiments at scale, handling tens of thousands of training runs efficiently. The system enables ML practitioners to:

- Log training metrics, parameters, and artifacts (images, audio, text, etc.)
- Visualize and compare experiments through an interactive UI
- Query tracked data programmatically via the Python SDK
- Integrate seamlessly with popular ML frameworks

For detailed information about the SDK implementation, see [SDK](#3). For information about the UI system, see [UI System](#4). For information about tracking server functionality, see [Remote Tracking](#9).

Sources:
- README.md
- aim/VERSION
- aim/__version__.py

## High-Level Architecture

### Aim System Architecture

```mermaid
graph TB
    subgraph "User Interface"
        UI["Aim UI"]
        Explorers["Explorers/Visualizations"]
        RunDetail["Run Detail Pages"]
    end
    
    subgraph "SDK & API"
        SDK["Aim SDK"]
        CLI["Aim CLI"]
        API["Aim API"]
        RemoteTracking["Remote Tracking"]
    end
    
    subgraph "Storage & Data Management"
        Repo["AimRepo"]
        RunObj["Run Objects"]
        Storage["Storage System"]
        SQLite["Structured DB (SQLite)"]
    end
    
    subgraph "ML Framework Integrations"
        Adapters["Framework Adapters"]
        Callbacks["AimCallbacks"]
    end
    
    UI --> API
    Explorers --> API
    RunDetail --> API
    
    SDK --> RunObj
    SDK --> Storage
    CLI --> Repo
    API --> Repo
    RemoteTracking --> Repo
    
    RunObj --> Storage
    Storage --> Repo
    
    Adapters --> SDK
    Callbacks --> SDK
    
    Repo --> SQLite
```

Sources:
- Architecture diagrams provided
- CHANGELOG.md
- README.md

## Core Data Flow

### Data Flow Through Aim System

```mermaid
flowchart TD
    A["ML Training Script"] --> |"Run.track()"| B["Aim SDK"]
    B --> |"Logs Data"| C["Run Object"]
    C --> |"Writes to"| D["Storage Engine"]
    D --> |"Persists in"| E["Aim Repository"]
    
    F["Aim CLI"] --> |"Manages"| E
    F --> |"Starts"| G["Aim Web Server"]
    
    G --> |"Serves"| H["Aim UI"]
    H --> |"Requests data"| G
    G --> |"Queries"| E
    
    I["Framework Adapters"] --> |"Use"| B
    
    J["Remote Tracking Server"] --> |"Receives data from"| K["Remote Client"]
    K --> |"Sends data to"| J
    J --> |"Writes to"| E
    
    subgraph "Storage Details"
        D --> D1["RocksDB"]
        D --> D2["SQLite"]
        D --> D3["File Storage"]
    end
```

Sources:
- Architecture diagrams provided
- README.md
- CHANGELOG.md (references to storage components and remote tracking)

## Core Components

### 1. SDK and Run Objects

The Aim SDK is the primary interface for users to track experiment metadata. At its core is the `Run` class, which provides methods to track various types of data.

```mermaid
classDiagram
    class Run {
        +hash: str
        +name: str
        +description: str
        +repo: Repo
        +track(value, name, step, context)
        +get_metrics()
        +get_params()
        +close()
    }
    
    class Repo {
        +path: str
        +get_run(run_hash)
        +list_runs()
        +query_runs(query)
        +query_metrics(query)
    }
    
    Run --> Repo: uses
```

Sample usage:

```python
from aim import Run

# Initialize a new run
run = Run()

# Log parameters
run["hparams"] = {"learning_rate": 0.001, "batch_size": 32}

# Track metrics
for i in range(10):
    run.track(i, name='loss', step=i, context={"subset": "train"})
```

Sources:
- README.md
- CHANGELOG.md (mentions of Run class features)

### 2. Storage System

Aim uses a sophisticated storage system built around RocksDB for time-series data (metrics) and SQLite for structured metadata.

```mermaid
flowchart TD
    RunObject["Run Object"] --> Storage["Storage System"]
    
    subgraph "Storage Components"
        Storage --> RocksDB["RocksDB (Time-Series)"]
        Storage --> SQLite["SQLite (Structured Metadata)"]
        Storage --> FileSystem["File System (Artifacts)"]
    end
    
    subgraph "Abstractions"
        Container["Container"]
        TreeView["TreeView"]
        PrefixView["PrefixView"]
        Container --> TreeView
        TreeView --> PrefixView
    end
    
    Storage --> Container
```

Sources:
- Architecture diagrams provided
- CHANGELOG.md (references to storage components)

### 3. UI System

Aim's UI consists of specialized explorers for visualizing different types of tracked data, along with detailed run pages.

```mermaid
graph TB
    subgraph "UI Components"
        UI["Aim UI"]
        BaseExplorer["BaseExplorer"]
        RunDetail["Run Detail Page"]
        
        BaseExplorer --> MetricsExplorer["Metrics Explorer"]
        BaseExplorer --> ImagesExplorer["Images Explorer"]
        BaseExplorer --> ParamsExplorer["Params Explorer"]
        BaseExplorer --> ScattersExplorer["Scatters Explorer"]
        BaseExplorer --> RunsExplorer["Runs Explorer"]
        BaseExplorer --> TextsExplorer["Texts Explorer"]
        BaseExplorer --> FiguresExplorer["Figures Explorer"]
        
        RunDetail --> Tabs["Run Tabs"]
        Tabs --> OverviewTab["Overview Tab"]
        Tabs --> MetricsTab["Metrics Tab"]
        Tabs --> ParamsTab["Params Tab"]
        Tabs --> LogsTab["Logs Tab"]
        Tabs --> NotesTab["Notes Tab"]
    end
    
    subgraph "Visualization Components"
        LineChart["LineChart"]
        ScatterPlot["ScatterPlot"]
        HighPlot["HighPlot"]
        D3Utils["D3.js Utils"]
        
        MetricsExplorer --> LineChart
        ScattersExplorer --> ScatterPlot
        ParamsExplorer --> HighPlot
        
        LineChart --> D3Utils
        ScatterPlot --> D3Utils
        HighPlot --> D3Utils
    end
```

Sources:
- aim/web/ui/package.json
- CHANGELOG.md (UI component additions and changes)
- Architecture diagrams provided

### 4. Framework Integrations

Aim provides adapters for popular ML frameworks, making it easy to integrate with existing ML workflows.

```mermaid
graph LR
    subgraph "Aim Core"
        SDK["Aim SDK"]
    end
    
    subgraph "Framework Adapters"
        PTL["PyTorch Lightning"]
        PTI["PyTorch Ignite"]
        HF["Hugging Face"]
        Keras["Keras/TensorFlow"]
        XGBoost["XGBoost"]
        CatBoost["CatBoost"]
        LightGBM["LightGBM"]
        Fastai["fastai"]
        MXNet["MXNet"]
        PaddlePaddle["PaddlePaddle"]
        OptunaSB3["Optuna & SB3"]
    end
    
    PTL --> SDK
    PTI --> SDK
    HF --> SDK
    Keras --> SDK
    XGBoost --> SDK
    CatBoost --> SDK
    LightGBM --> SDK
    Fastai --> SDK
    MXNet --> SDK
    PaddlePaddle --> SDK
    OptunaSB3 --> SDK
```

Sources:
- README.md (Framework integrations section)
- CHANGELOG.md (adapter implementations)

### 5. Remote Tracking

Aim supports remote tracking for distributed training environments, allowing experiments run on multiple machines to log to a central repository.

```mermaid
sequenceDiagram
    participant Client as "Remote Client"
    participant Server as "Remote Tracking Server"
    participant Repo as "Aim Repository"
    
    Client->>Server: Initialize Run
    Server->>Repo: Create Run
    Server->>Client: Return Run Hash
    
    loop Tracking Loop
        Client->>Server: Track Metrics/Params
        Server->>Repo: Store Data
    end
    
    Client->>Server: Heartbeat
    Client->>Server: Close Run
    Server->>Repo: Finalize Run
```

Sources:
- CHANGELOG.md (Remote tracking server updates)
- Architecture diagrams provided

## Current Version and Development

The current version of Aim is 3.28.0 as indicated in the source files. The project is actively maintained with regular releases that add new features and fix bugs. The development focuses on:

1. Improved performance for large-scale experiment tracking
2. Enhanced visualization capabilities
3. Better integration with ML frameworks
4. Remote tracking functionality

Aim has a strong community focus and is trusted by ML teams at organizations including companies like Microsoft, Intel, and NVIDIA, as mentioned in the README.

Sources:
- aim/VERSION
- CHANGELOG.md
- README.md

## Conclusion

Aim provides a comprehensive solution for ML experiment tracking with a focus on scalability, usability, and framework integration. Its architecture is designed to handle large volumes of experiments efficiently while providing powerful visualization and comparison capabilities. The system's modular design allows for easy extension and integration with existing ML workflows.

---

