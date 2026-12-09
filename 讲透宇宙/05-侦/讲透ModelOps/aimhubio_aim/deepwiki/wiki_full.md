# Page: Overview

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

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/override-version.sh](.github/scripts/override-version.sh)
- [.github/workflows/create-docker-image.yml](.github/workflows/create-docker-image.yml)
- [.github/workflows/nightly-release.yml](.github/workflows/nightly-release.yml)
- [.github/workflows/python-package.yml](.github/workflows/python-package.yml)
- [.readthedocs.yaml](.readthedocs.yaml)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [aim/__about__.py](aim/__about__.py)
- [aim/cli/runs/commands.py](aim/cli/runs/commands.py)
- [aim/cli/runs/utils.py](aim/cli/runs/utils.py)
- [aim/cli/storage/commands.py](aim/cli/storage/commands.py)
- [aim/cli/up/commands.py](aim/cli/up/commands.py)
- [aim/ext/transport/remote_resource.py](aim/ext/transport/remote_resource.py)
- [aim/pytorch_ignite.py](aim/pytorch_ignite.py)
- [aim/sdk/index_manager.py](aim/sdk/index_manager.py)
- [aim/sdk/repo.py](aim/sdk/repo.py)
- [aim/sdk/run.py](aim/sdk/run.py)
- [aim/storage/locking.py](aim/storage/locking.py)
- [aim/storage/proxy.py](aim/storage/proxy.py)
- [aim/storage/rockscontainer.pyx](aim/storage/rockscontainer.pyx)
- [aim/storage/structured/sql_engine/utils.py](aim/storage/structured/sql_engine/utils.py)
- [aim/web/api/projects/project.py](aim/web/api/projects/project.py)
- [aim/web/api/utils.py](aim/web/api/utils.py)
- [aim/web/configs.py](aim/web/configs.py)
- [aim/web/ui/src/utils/app/alignMetricData.ts](aim/web/ui/src/utils/app/alignMetricData.ts)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/build-wheels.sh](docker/build-wheels.sh)
- [docker/create-docker-image.sh](docker/create-docker-image.sh)
- [docs/requirements.txt](docs/requirements.txt)
- [docs/source/_static/images/logo.svg](docs/source/_static/images/logo.svg)
- [docs/source/quick_start/setup.md](docs/source/quick_start/setup.md)
- [pyproject.toml](pyproject.toml)
- [requirements.dev.txt](requirements.dev.txt)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This document describes the high-level architecture of Aim. It covers the major subsystems, the concrete classes that implement them, and the three primary data flows: the local write path, the read/query path, and the remote tracking path.

## Subsystem Map

The table below lists each major subsystem, its location in the repository, and the primary entry-point class or module.

| Subsystem | Location | Primary Entry Point |
|---|---|---|
| Python SDK | `aim/sdk/` | `Run`, `Repo` |
| Storage (time-series) | `aim/storage/` | `RocksContainer`, `RocksUnionContainer` |
| Storage (structured) | `aim/storage/structured/` | `DB` (SQLAlchemy + SQLite) |
| Index manager | `aim/sdk/index_manager.py` | `RepoIndexManager` |
| Web API | `aim/web/api/` | FastAPI routers |
| Web UI | `aim/web/ui/` | React application |
| CLI | `aim/cli/` | `cli_entry_point` (Click) |
| Remote transport | `aim/ext/transport/` | `Client`, server FastAPI app |
| Framework adapters | `aim/sdk/adapters/` | `AimCallback`, `AimLogger` variants |
| Log converters | `aim/cli/convert/` | `aim convert` subcommands |

**Overall architecture diagram (subsystems and dependencies):**

```mermaid
graph TD
    subgraph "Data Ingestion"
        SDK["\"aim SDK\n(Run / Repo)\naim/sdk/\""]
        ADAPTERS["\"Framework Adapters\naim/sdk/adapters/\""]
        CONVERTERS["\"Log Converters\naim/cli/convert/\""]
    end

    subgraph "Storage Layer"
        ROCKS["\"RocksContainer\naim/storage/rockscontainer.pyx\""]
        SQLDB["\"DB (SQLite/SQLAlchemy)\naim/storage/structured/db.py\""]
        IDXMGR["\"RepoIndexManager\naim/sdk/index_manager.py\""]
    end

    subgraph "Remote Transport"
        CLIENT["\"Client\naim/ext/transport/client.py\""]
        SERVER["\"Tracking Server\naim/ext/transport/server.py\""]
    end

    subgraph "Web Stack"
        API["\"FastAPI Web API\naim/web/api/\""]
        UI["\"React Web UI\naim/web/ui/\""]
    end

    subgraph "CLI"
        CLICMDS["\"cli_entry_point\naim/cli/cli.py\""]
    end

    ADAPTERS -->|"wraps"| SDK
    CONVERTERS -->|"writes directly to"| ROCKS
    SDK -->|"local — writes"| ROCKS
    SDK -->|"local — metadata"| SQLDB
    SDK -->|"remote mode"| CLIENT
    CLIENT -->|"HTTP + WebSocket"| SERVER
    SERVER -->|"writes to"| ROCKS
    SERVER -->|"writes to"| SQLDB
    IDXMGR -->|"indexes"| ROCKS
    ROCKS --> API
    SQLDB --> API
    API -->|"HTTP JSON / streaming"| UI
    CLICMDS -->|"starts"| SERVER
    CLICMDS -->|"starts"| UI
    CLICMDS -->|"maintains"| ROCKS
```

Sources:
- [aim/sdk/run.py]()
- [aim/sdk/repo.py]()
- [aim/storage/rockscontainer.pyx]()
- [aim/ext/transport/client.py]()
- [aim/cli/cli.py]()

## Data Flows

There are three distinct data paths through the system.

### Write Path (local)

The local write path is the most common path. A user creates a `Run` object and calls `run.track()`. All writes go through `RunTracker` and end up in `RocksContainer` (time-series data) and the SQLite `DB` (structured metadata).

**Local write path:**

```mermaid
sequenceDiagram
    participant "user script" as Script
    participant "Run\n(aim/sdk/run.py)" as Run
    participant "RunTracker\n(aim/sdk/tracker.py)" as Tracker
    participant "RocksContainer\n(aim/storage/rockscontainer.pyx)" as Rocks
    participant "DB (SQLite)\n(aim/storage/structured/db.py)" as SQL

    Script->>Run: "run.track(value, name, step)"
    Run->>Tracker: "_tracker(value, name, step, epoch, context)"
    Tracker->>Rocks: "write to series tree"
    Run->>Rocks: "write to meta tree (attrs, traces)"
    Run->>SQL: "create_run / update props via request_props()"
```

Sources:
- [aim/sdk/run.py:394-417]()
- [aim/sdk/tracker.py]()
- [aim/sdk/repo.py:323-343]()

### Read / Query Path

The read path is used by the Web API and the SDK's query methods. `Repo` opens containers (preferring the pre-built index), evaluates an AimQL expression, and streams results back.

**Read path (API-driven):**

```mermaid
graph LR
    WebUI["\"React UI\naim/web/ui/\""] -->|"HTTP GET"| Router["\"FastAPI router\naim/web/api/runs/\""]
    Router -->|"Repo.query_metrics() /\nRepo.query_runs()"| Repo["\"Repo\naim/sdk/repo.py\""]
    Repo -->|"request_container()"| RocksUnion["\"RocksUnionContainer\naim/storage/union.pyx\""]
    RocksUnion -->|"reads index"| IndexDB["\"meta/index RocksDB\""]
    RocksUnion -->|"reads chunks"| ChunkDBs["\"meta/chunks/* RocksDB\""]
    Repo -->|"structured queries"| SQL["\"DB (SQLite)\naim/storage/structured/db.py\""]
    Router -->|"StreamingResponse"| WebUI
```

Sources:
- [aim/sdk/repo.py:298-321]()
- [aim/sdk/repo.py:582-597]()
- [aim/storage/union.pyx]()
- [aim/web/api/]()

### Remote Tracking Path

When `Run` is initialized with an `aim://` URI, the `Repo` constructor creates a `Client` and a `RemoteRepoProxy`. All storage calls are forwarded over HTTP and WebSocket to the remote tracking server, which performs the actual writes.

**Remote write path:**

```mermaid
graph LR
    Script["\"user script\""] -->|"Run(repo='aim://host:port')"| Run["\"Run\naim/sdk/run.py\""]
    Run -->|"request_tree()"| ProxyTree["\"ProxyTree\naim/storage/treeviewproxy.py\""]
    Run -->|"request_props()"| StructProxy["\"StructuredRunProxy\naim/storage/structured/proxy.py\""]
    ProxyTree -->|"WebSocket instructions"| Client["\"Client\naim/ext/transport/client.py\""]
    StructProxy -->|"HTTP POST"| Client
    Client -->|"HTTP/WS"| Server["\"Tracking Server\naim/ext/transport/server.py\""]
    Server -->|"ResourceTypeRegistry"| Handler["\"resource handlers\""]
    Handler -->|"writes"| Rocks["\"RocksContainer\""]
    Handler -->|"writes"| SQL["\"DB (SQLite)\""]
```

Sources:
- [aim/sdk/repo.py:121-128]()
- [aim/storage/treeviewproxy.py]()
- [aim/storage/structured/proxy.py]()
- [aim/ext/transport/client.py]()
- [aim/ext/transport/server.py]()

## Core Components

### `Repo` and `Run`

`Repo` ([aim/sdk/repo.py]()) is the entry point for all storage access. It holds a pool of open `RocksContainer` instances (`container_pool`), a reference to the SQLite `DB` (`structured_db`), and — when operating in remote mode — a `Client` instance and a `RemoteRepoProxy`.

`Run` / `BasicRun` ([aim/sdk/run.py]()) represents a single experiment. On construction it opens two `TreeView` handles into `RocksContainer` (`meta_tree`, `meta_run_tree`) and creates a `RunTracker`. Structured properties (name, experiment, tags) are read and written through the SQLAlchemy `DB` via `request_props()`.

**`Repo` and `Run` class relationships:**

```mermaid
graph TD
    Repo["\"Repo\naim/sdk/repo.py\""] -->|"from_path() pool"| RepoPool["\"_pool: WeakValueDictionary\""]
    Repo -->|"structured_db"| DB["\"DB\naim/storage/structured/db.py\""]
    Repo -->|"container_pool"| RocksContainer["\"RocksContainer\naim/storage/rockscontainer.pyx\""]
    Repo -->|"remote: _client"| Client["\"Client\naim/ext/transport/client.py\""]
    Repo -->|"request_tree()"| TreeView["\"TreeView / ProxyTree\""]

    BasicRun["\"BasicRun\naim/sdk/run.py\""] -->|"repo"| Repo
    BasicRun -->|"_tracker"| RunTracker["\"RunTracker\naim/sdk/tracker.py\""]
    BasicRun -->|"meta_run_tree"| TreeView
    BasicRun -->|"props = request_props()"| ModelMappedRun["\"ModelMappedRun\naim/storage/structured/sql_engine/models.py\""]
    BasicRun -->|"_checkins"| RunStatusReporter["\"RunStatusReporter\naim/sdk/reporter/\""]
```

Sources:
- [aim/sdk/repo.py:94-165]()
- [aim/sdk/run.py:259-334]()
- [aim/storage/structured/db.py]()

### Storage Layer

Aim's storage uses two separate engines.

**RocksDB (time-series and blob data):** Managed through `RocksContainer` ([aim/storage/rockscontainer.pyx]()), which wraps the `aimrocks` (Python bindings for RocksDB) `DB`. Large binary values (images, audio) are stored in a separate `BLOB_DOMAIN` key prefix. `RocksContainer.tree()` returns a `ContainerTreeView` that provides hierarchical dict-like access. `RocksUnionContainer` ([aim/storage/union.pyx]()) merges the per-run chunk DBs with the consolidated index DB for read operations.

**SQLite (structured metadata):** Managed through `DB` in [aim/storage/structured/db.py](). Runs, tags, and experiments are stored as SQLAlchemy models (`Run`, `Tag`, `Experiment`). Access from the SDK is gated through model-mapped wrapper classes (`ModelMappedRun`, `ModelMappedTag`, `ModelMappedExperiment`).

**Storage class hierarchy:**

```mermaid
graph TD
    Container["\"Container\naim/storage/container.py\""] -->|"subclass"| RocksContainer["\"RocksContainer\naim/storage/rockscontainer.pyx\""]
    Container -->|"subclass"| RocksUnionContainer["\"RocksUnionContainer\naim/storage/union.pyx\""]
    RocksContainer -->|".tree()"| ContainerTreeView["\"ContainerTreeView\naim/storage/containertreeview.py\""]
    ContainerTreeView -->|"implements"| TreeView["\"TreeView\naim/storage/treeview.py\""]
    TreeView -->|"subtree()"| PrefixView["\"PrefixView\naim/storage/prefixview.py\""]
    TreeView -->|"array access"| ArrayView["\"ArrayView\naim/storage/arrayview.py\""]

    DB["\"DB\naim/storage/structured/db.py\""] -->|"SQLAlchemy session"| RunModel["\"Run model (SQLAlchemy)\""]
    DB -->|"wraps"| ModelMappedRun["\"ModelMappedRun\naim/storage/structured/sql_engine/\""]
```

| Engine | Files | Stores |
|---|---|---|
| RocksDB | `meta/chunks/<hash>/` | Per-run metadata tree, sequence values |
| RocksDB index | `meta/index/` | Merged view across all runs (built by `RepoIndexManager`) |
| RocksDB series | `series/chunks/<hash>/` | Sequence step/value arrays |
| SQLite | `aim.db` | Runs, Tags, Experiments, Notes |

Sources:
- [aim/storage/rockscontainer.pyx:59-198]()
- [aim/storage/union.pyx]()
- [aim/storage/treeview.py]()
- [aim/storage/containertreeview.py]()
- [aim/storage/structured/db.py]()

### `RepoIndexManager`

`RepoIndexManager` ([aim/sdk/index_manager.py]()) runs as a background service (started by `aim up` via `aim/cli/up/commands.py`). It watches `meta/chunks/` with two `watchdog` observers:

- `NewChunkCreatedHandler` — detects when a new run directory appears.
- `ChunkChangedHandler` — debounces file-change events inside existing chunk directories.

When a change is detected, the run hash is placed in a priority queue (ordered by `mtime`). A worker thread calls `RepoIndexManager.index(run_hash)`, which copies the run's key-value pairs into the `meta/index` RocksDB via `RocksContainer.finalize()`.

**Index manager flow:**

```mermaid
graph TD
    AimUp["\"aim up\naim/cli/up/commands.py\""] -->|"RepoIndexManager.get_index_manager(repo)"| IndexMgr["\"RepoIndexManager\naim/sdk/index_manager.py\""]
    IndexMgr -->|"schedules"| NewChunkHandler["\"NewChunkCreatedHandler\""]
    IndexMgr -->|"schedules"| ChunkChangeHandler["\"ChunkChangedHandler\""]
    ChunkChangeHandler -->|"debounce 0.5s → add_run_to_queue()"| Queue["\"indexing_queue (PriorityQueue)\""]
    Queue -->|"_process_indexing_queue()"| IndexFn["\"index(run_hash)\""]
    IndexFn -->|"RocksContainer.finalize(index=...)"| IndexDB["\"meta/index RocksDB\""]
```

Sources:
- [aim/sdk/index_manager.py:79-200]()
- [aim/cli/up/commands.py:127-128]()
- [aim/storage/rockscontainer.pyx:161-168]()

### Web API and UI

The FastAPI application ([aim/web/run.py]()) mounts routers for runs, projects, tags, experiments, and tracked objects. Each router uses the `Project` helper ([aim/web/api/projects/project.py]()) to obtain a `Repo` instance. Large result sets use `StreamingResponse` to avoid buffering all data in memory. The `ResourceCleanupMiddleware` ([aim/web/api/utils.py:59-71]()) clears `container_pool` and SQL caches after each request.

The React UI is served as a static build from `aim-ui` (a separately published npm/PyPI package) and communicates with the API exclusively over HTTP.

**Web stack component map:**

```mermaid
graph LR
    Browser["\"Browser\""] -->|"HTTP"| Uvicorn["\"uvicorn\naim/web/run.py: app\""]
    Uvicorn -->|"router"| RunsRouter["\"runs_router\naim/web/api/runs/\""]
    Uvicorn -->|"router"| ProjectsRouter["\"projects_router\naim/web/api/projects/\""]
    Uvicorn -->|"router"| TagsRouter["\"tags_router\naim/web/api/tags/\""]
    Uvicorn -->|"router"| ObjectsRouter["\"objects routers\naim/web/api/*/\""]
    RunsRouter -->|"Project().repo"| Repo["\"Repo\naim/sdk/repo.py\""]
    Repo -->|"query_metrics() etc."| Storage["\"RocksContainer / DB\""]
    Uvicorn -->|"static files"| AimUI["\"aim-ui dist\naim/web/ui/build/\""]
```

Sources:
- [aim/web/api/projects/project.py]()
- [aim/web/api/utils.py:59-71]()
- [aim/cli/up/commands.py:132-144]()

### CLI

The CLI is built with Click and registered as the `aim` console script in `setup.py`. The main entry point is `cli_entry_point` in [aim/cli/cli.py](). Sub-commands delegate to `Repo`, `RepoIndexManager`, and (for `aim up` / `aim server`) launch a `uvicorn` process.

| Command | Module | Action |
|---|---|---|
| `aim init` | `aim/cli/init/` | Creates `.aim/` directory and index DB |
| `aim up` | `aim/cli/up/commands.py` | Starts `RepoIndexManager`, `RunStatusManager`, uvicorn |
| `aim server` | `aim/cli/server/` | Starts remote tracking FastAPI server |
| `aim runs ls/rm/cp/mv` | `aim/cli/runs/commands.py` | Calls `Repo` CRUD methods |
| `aim storage reindex/upgrade/restore` | `aim/cli/storage/commands.py` | Calls `RepoIndexManager`, backup/restore utilities |
| `aim convert tensorboard/mlflow/wandb` | `aim/cli/convert/` | Writes to `RocksContainer` directly |

Sources:
- [aim/cli/up/commands.py]()
- [aim/cli/runs/commands.py]()
- [aim/cli/storage/commands.py]()
- [setup.py:205-210]()

## Framework Adapters

Each supported ML framework has an adapter class in `aim/sdk/adapters/`. All adapters wrap a `Run` instance internally and call `run.track()` from framework-specific callback hooks. The naming pattern is `AimCallback` (Keras, HuggingFace, XGBoost, …) or `AimLogger` (PyTorch Lightning, PyTorch Ignite).

| Framework | Adapter class | Module |
|---|---|---|
| Hugging Face | `AimCallback` | `aim/sdk/adapters/hugging_face.py` |
| Keras / tf.Keras | `AimCallback` | `aim/sdk/adapters/keras.py` |
| PyTorch Lightning | `AimLogger` | `aim/sdk/adapters/pytorch_lightning.py` |
| PyTorch Ignite | `AimLogger` | `aim/sdk/adapters/pytorch_ignite.py` |
| XGBoost | `AimCallback` | `aim/sdk/adapters/xgboost.py` |
| LightGBM | `AimCallback` | `aim/sdk/adapters/lightgbm_aim.py` |
| CatBoost | `AimLogger` | `aim/sdk/adapters/catboost.py` |
| fastai | `AimCallback` | `aim/sdk/adapters/fastai.py` |

Sources:
- [aim/sdk/adapters/]()

## API Flow for Common Operations

### Tracking Flow

When tracking data using the Aim SDK:

```mermaid
graph TD
    UserScript["User Script"] --> |"Run.track(value, name, step)"| RunTrack["Run.track()"]
    RunTrack --> |"calls"| Tracker["RunTracker.__call__()"]
    Tracker --> |"processes data"| TrackImpl["RunTracker._track()"]
    TrackImpl --> |"normalizes values"| NormalizedValues["_normalized_values()"]
    TrackImpl --> |"updates sequence info"| UpdateSequence["_update_sequence_info()"]
    TrackImpl --> |"adds value"| AddValue["_add_value()"]
    AddValue --> |"stores in"| Storage["Storage Container"]
```

Sources:
- [aim/sdk/run.py:394-417]()
- [aim/sdk/tracker.py:88-134]()

### Query Flow

When querying data through the Aim API:

```mermaid
graph TD
    Client["Web Client"] --> |"HTTP Request"| API["API Endpoint"]
    API --> |"parses query"| Validate["Validate Query"]
    Validate --> |"executes"| RepoQuery["Repo.query_runs()/query_metrics()"]
    RepoQuery --> |"creates"| QueryCollection["QueryCollection"]
    QueryCollection --> |"iterates"| QueryIterator["Result Iterator"]
    QueryIterator --> |"retrieves from"| Storage["Storage Container"]
    Storage --> |"returns"| API
    API --> |"sends"| Client
```

Sources:
- [aim/sdk/repo.py:466-500]()
- [tests/api/test_run_images_api.py]()

## Data Storage Patterns

Aim uses a sophisticated storage pattern for efficiently tracking and retrieving heterogeneous data:

| Data Type | Storage Mechanism | Query Method | Container |
|-----------|-------------------|--------------|-----------|
| Run Metadata | TreeView in RocksDB | Direct access | Meta Container |
| Metrics | Sequence in Series Container | Query API | Series Container |
| Parameters | Tree structure in Meta | Direct access | Meta Container |
| Images/Audio/Text | Sequence in Series Container | Query API | Series Container |
| Run Properties | SQLite tables | SQL queries | Structured DB |
| Tags & Experiments | SQLite tables | SQL queries | Structured DB |

Sources:
- [aim/storage/rockscontainer.pyx:59-175]()
- [aim/sdk/repo.py:242-267]()
- [aim/sdk/sequences/sequence_type_map.py]()

## System Initialization and Configuration

When starting Aim with the `aim up` command:

```mermaid
graph TD
    CLICommand["aim up"] --> |"initializes"| RepoPath["Determine Repo Path"]
    RepoPath --> |"creates"| RepoInstance["Repo Instance"]
    RepoInstance --> |"prepares"| DBUpgrade["Database Upgrades"]
    DBUpgrade --> |"starts"| IndexManager["Index Manager"]
    IndexManager --> |"starts"| RunStatusMng["Run Status Manager"]
    RunStatusMng --> |"executes"| UvicornCmd["Uvicorn Command"]
    UvicornCmd --> |"serves"| WebApp["Web Application"]
```

Sources:
- [aim/cli/up/commands.py:31-144]()
- [troubleshooting/base_project_statistics.py]()

## Remote Tracking Architecture

Aim supports remote tracking for distributed environments:

```mermaid
graph TD
    RemoteClient["Remote Client"] --> |"connects to"| RemoteServer["Remote Tracking Server"]
    RemoteClient --> |"authenticates"| RemoteServer
    RemoteClient --> |"sends data"| RemoteServer
    
    RemoteServer --> |"stores in"| Repository["Aim Repository"]
    
    RemoteClient --> |"sends"| Heartbeat["Heartbeat"]
    Heartbeat --> |"maintains"| Connection["Connection Status"]
    
    RemoteClient --> |"manages"| Resources["Remote Resources"]
    Resources --> |"cleaned up by"| ResourceCleaner["Resource Auto Clean"]
```

Sources:
- [aim/ext/transport/remote_resource.py]()
- [aim/sdk/run_status_watcher.py]()
- [aim/sdk/reporter/file_manager.py]()

## Conclusion

Aim's architecture is designed for scalability, flexibility, and performance when handling large volumes of machine learning experiment data. The separation of concerns between different components allows for extensibility and the ability to add new features or integrations without major architectural changes.

The key strengths of Aim's architecture include:
1. Efficient storage for time-series data using RocksDB
2. Structured metadata storage with SQLite
3. Modular UI with specialized explorers for different data types
4. Comprehensive SDK with framework integrations
5. Remote tracking capabilities for distributed environments

This architecture enables Aim to provide a robust platform for tracking, comparing, and visualizing machine learning experiments while maintaining high performance even with thousands of runs.

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aim/cli/init/__init__.py](aim/cli/init/__init__.py)
- [aim/cli/runs/commands.py](aim/cli/runs/commands.py)
- [aim/cli/runs/utils.py](aim/cli/runs/utils.py)
- [aim/cli/storage/commands.py](aim/cli/storage/commands.py)
- [aim/cli/up/commands.py](aim/cli/up/commands.py)
- [aim/ext/transport/remote_resource.py](aim/ext/transport/remote_resource.py)
- [aim/sdk/__init__.py](aim/sdk/__init__.py)
- [aim/sdk/index_manager.py](aim/sdk/index_manager.py)
- [aim/sdk/objects/__init__.py](aim/sdk/objects/__init__.py)
- [aim/sdk/repo.py](aim/sdk/repo.py)
- [aim/sdk/reporter/file_manager.py](aim/sdk/reporter/file_manager.py)
- [aim/sdk/run.py](aim/sdk/run.py)
- [aim/sdk/run_status_manager.py](aim/sdk/run_status_manager.py)
- [aim/sdk/run_status_watcher.py](aim/sdk/run_status_watcher.py)
- [aim/sdk/sequences/sequence_type_map.py](aim/sdk/sequences/sequence_type_map.py)
- [aim/sdk/tracker.py](aim/sdk/tracker.py)
- [aim/storage/arrayview.py](aim/storage/arrayview.py)
- [aim/storage/artifacts/artifact_storage.py](aim/storage/artifacts/artifact_storage.py)
- [aim/storage/context.py](aim/storage/context.py)
- [aim/storage/inmemorytreeview.py](aim/storage/inmemorytreeview.py)
- [aim/storage/locking.py](aim/storage/locking.py)
- [aim/storage/query.py](aim/storage/query.py)
- [aim/storage/rockscontainer.pyx](aim/storage/rockscontainer.pyx)
- [aim/storage/structured/entities.py](aim/storage/structured/entities.py)
- [aim/storage/structured/sql_engine/entities.py](aim/storage/structured/sql_engine/entities.py)
- [aim/storage/structured/sql_engine/factory.py](aim/storage/structured/sql_engine/factory.py)
- [aim/storage/structured/sql_engine/utils.py](aim/storage/structured/sql_engine/utils.py)
- [aim/storage/treeview.py](aim/storage/treeview.py)
- [aim/web/api/projects/project.py](aim/web/api/projects/project.py)
- [aim/web/api/utils.py](aim/web/api/utils.py)
- [aim/web/configs.py](aim/web/configs.py)
- [tests/api/test_run_images_api.py](tests/api/test_run_images_api.py)
- [troubleshooting/TROUBLESHOOTING.md](troubleshooting/TROUBLESHOOTING.md)
- [troubleshooting/base_project_statistics.py](troubleshooting/base_project_statistics.py)

</details>



This document provides an overview of the core components that make up the Aim system architecture. It covers the fundamental building blocks and their relationships that enable Aim's experiment tracking capabilities. For information about specific features or integrations, refer to other dedicated sections of the wiki.

## Overview of Aim Architecture

Aim is organized into several key architectural layers that work together to provide a comprehensive experiment tracking solution:

```mermaid
graph TB
    subgraph "User Interface Layer"
        UI["Aim UI"]
        Explorers["Explorers & Visualizations"]
        RunDetail["Run Detail Pages"]
    end
    
    subgraph "API Layer"
        API["Aim API"]
        QueryEngine["Query Engine"]
    end
    
    subgraph "SDK Layer"
        SDK["Aim SDK"]
        RunClass["Run Class"]
        RepoClass["Repo Class"]
        Tracking["Tracking System"]
    end
    
    subgraph "Storage Layer"
        RocksDB["RocksDB (Time Series)"]
        SQLiteDB["SQLite (Structured Metadata)"]
        FileSystem["File Storage"]
    end
    
    subgraph "CLI Layer"
        CLI["Aim CLI"]
        Commands["Command Modules"]
    end
    
    subgraph "Integrations Layer"
        Adapters["Framework Adapters"]
        Callbacks["Framework Callbacks"]
    end
    
    UI --> API
    Explorers --> API
    RunDetail --> API
    
    API --> RepoClass
    API --> QueryEngine
    QueryEngine --> RepoClass
    
    SDK --> RunClass
    SDK --> RepoClass
    RunClass --> Tracking
    Tracking --> RocksDB
    RepoClass --> RocksDB
    RepoClass --> SQLiteDB
    
    CLI --> RepoClass
    CLI --> Commands
    
    Adapters --> RunClass
    Callbacks --> RunClass
    
    RocksDB --> FileSystem
    SQLiteDB --> FileSystem
```

Sources: [aim/VERSION](aim/VERSION), [CHANGELOG.md](CHANGELOG.md)

## Core Data Flow

The following diagram demonstrates how data flows through the system, from tracking an experiment to visualizing results:

```mermaid
sequenceDiagram
    participant UserScript as "ML Training Script"
    participant RunObj as "Run Object"
    participant Tracker as "RunTracker"
    participant Storage as "Storage System"
    participant Repo as "Repository"
    participant API as "API Layer"
    participant UI as "User Interface"
    
    UserScript->>RunObj: track(value, name, step, ...)
    RunObj->>Tracker: __call__(value, name, step, ...)
    Tracker->>Storage: Store value & update metadata
    
    UI->>API: Request data (query)
    API->>Repo: Query runs/metrics
    Repo->>Storage: Read data
    Storage->>Repo: Return data
    Repo->>API: Return query results
    API->>UI: Display results
```

Sources: [aim/sdk/run.py](aim/sdk/run.py), [aim/sdk/tracker.py](aim/sdk/tracker.py)

## SDK: Run Class

The `Run` class is the central interface for tracking experiments. It provides methods to track metrics, parameters, artifacts, and other data types.

```mermaid
classDiagram
    class Run {
        +hash: str
        +name: str
        +description: str
        +experiment: str
        +props: RunProperties
        +meta_tree: TreeView
        +meta_run_tree: TreeView
        +series_run_trees: Dict
        +track(value, name, step, epoch, context)
        +metrics()
        +get_metric(name, context)
        +get_image_sequence(name, context)
        +get_audio_sequence(name, context)
        +get_text_sequence(name, context)
        +log_artifact(path, name, block)
        +set(key, val, strict)
        +finalize()
        +close()
    }
```

### Key Run Methods and Properties

| Method/Property | Description |
|-----------------|-------------|
| `track()` | Tracks values (metrics, images, etc.) with optional context |
| `metrics()` | Returns a collection of all tracked metrics |
| `get_metric()` | Retrieves a specific metric sequence by name and context |
| `__setitem__` / `set()` | Stores run parameters and metadata |
| `log_artifact()` | Logs external files as artifacts |
| `experiment` | Get/set the experiment name this run belongs to |
| `name` | Get/set a human-readable name for the run |
| `hash` | Unique identifier for the run |
| `tags` | List of tags associated with the run |
| `active` | Boolean indicating if the run is still in progress |

Sources: [aim/sdk/run.py:259-783](aim/sdk/run.py:259-783), [aim/sdk/__init__.py](aim/sdk/__init__.py)

## SDK: Repository Class

The `Repo` class represents an Aim repository and serves as the management interface for runs and queries.

```mermaid
classDiagram
    class Repo {
        +path: str
        +root_path: str
        +read_only: bool
        +meta_tree: TreeView
        +structured_db: DB
        +query_runs(query, paginated, offset, report_mode)
        +query_metrics(query, report_mode)
        +get_run(run_hash)
        +iter_runs()
        +list_all_runs()
        +list_active_runs()
        +delete_run(run_hash)
        +delete_runs(run_hashes)
        +copy_runs(run_hashes, dest_repo)
        +move_runs(run_hashes, dest_repo)
    }
```

### Key Repo Methods

| Method | Description |
|--------|-------------|
| `query_runs()` | Returns runs matching a query expression |
| `query_metrics()` | Returns metrics matching a query expression |
| `get_run()` | Retrieves a specific run by hash |
| `iter_runs()` | Iterates over all runs in the repository |
| `list_all_runs()` | Lists hashes of all runs |
| `list_active_runs()` | Lists hashes of currently active runs |
| `delete_run()` / `delete_runs()` | Removes runs from the repository |
| `copy_runs()` / `move_runs()` | Copies or moves runs between repositories |

Sources: [aim/sdk/repo.py:92-145](aim/sdk/repo.py:92-145), [aim/sdk/repo.py:395-469](aim/sdk/repo.py:395-469)

## Storage System

Aim uses a specialized storage system that combines RocksDB for time-series data and SQLite for structured metadata.

```mermaid
graph TB
    subgraph "Storage Architecture"
        RunData["Run Data"]
        RunData --> MetaTree["Meta Tree"]
        RunData --> SeriesTree["Series Trees"]
        
        MetaTree --> MetaContainer["Meta Container (RocksDB)"]
        SeriesTree --> SeriesContainer["Series Container (RocksDB)"]
        
        subgraph "File Structure"
            AimDir[".aim/"]
            AimDir --> MetaDir["meta/"]
            AimDir --> SeqsDir["seqs/"]
            AimDir --> StructDB["structured_db.sqlite"]
            
            MetaDir --> MetaChunks["chunks/"]
            MetaDir --> MetaIndex["index/"]
            
            SeqsDir --> SeqsChunks["chunks/"]
            SeqsDir --> SeqsIndex["index/"]
        end
        
        MetaContainer --> MetaDir
        SeriesContainer --> SeqsDir
        StructDB["SQLite DB (structured metadata)"]
    end
```

### RocksContainer

The `RocksContainer` class provides an interface to RocksDB, handling the storage of time-series data and object blobs.

Key features:
- Efficient key-value storage
- Data versioning
- Hierarchical data access via TreeView
- Transaction support
- Optimized for read and write operations

Sources: [aim/storage/rockscontainer.pyx:59-125](aim/storage/rockscontainer.pyx:59-125)

### Context System

The `Context` class enables flexible organization and querying of tracked data by associating each tracked item with a dictionary of key-value pairs.

```python
# Example of context usage
run.track(
    value=0.76,
    name="accuracy",
    context={"dataset": "validation", "fold": 3}
)
```

Sources: [aim/storage/context.py](aim/storage/context.py)

## Tracking System

The `RunTracker` manages the tracking of values during run execution, including sequence creation, value processing, and storage.

```mermaid
graph TB
    subgraph "Tracking System"
        Track["run.track()"] --> Tracker["RunTracker"]
        Tracker --> Sequence["Create/Update Sequence"]
        Tracker --> MetaTree["Update Metadata"]
        
        Sequence --> ValStorage["Store Values"]
        Sequence --> StepStorage["Store Steps"]
        Sequence --> TimeStorage["Store Timestamps"]
        
        ValStorage & StepStorage & TimeStorage --> SeriesTree["Series Tree"]
    end
```

Key components:
- Sequence type detection and initialization
- Series data storage
- Metadata updates
- Type compatibility checks
- Optional non-blocking tracking via queue

Sources: [aim/sdk/tracker.py:48-191](aim/sdk/tracker.py:48-191)

## CLI Interface

Aim provides a comprehensive command-line interface for managing repositories, runs, and system operations.

```mermaid
graph TB
    CLI["aim"] --> Init["aim init"]
    CLI --> Up["aim up"]
    CLI --> Runs["aim runs"]
    CLI --> Storage["aim storage"]
    
    Runs --> RunsList["runs ls"]
    Runs --> RunsRemove["runs rm"]
    Runs --> RunsCopy["runs cp"]
    Runs --> RunsMove["runs mv"]
    Runs --> RunsClose["runs close"]
    
    Storage --> StorageUpgrade["storage upgrade"]
    Storage --> StorageRestore["storage restore"]
    Storage --> StoragePrune["storage prune"]
    Storage --> StorageReindex["storage reindex"]
    
    Up --> UIServer["Web UI Server"]
```

### Key CLI Commands

| Command | Description |
|---------|-------------|
| `aim init` | Initialize a new repository |
| `aim up` | Start the web UI server |
| `aim runs ls` | List runs in the repository |
| `aim runs rm` | Remove runs from the repository |
| `aim storage reindex` | Recreate the index database |
| `aim storage upgrade` | Upgrade runs to newer data format |

Sources: [aim/cli/up/commands.py](aim/cli/up/commands.py), [aim/cli/runs/commands.py](aim/cli/runs/commands.py), [aim/cli/storage/commands.py](aim/cli/storage/commands.py)

## Index and Monitoring Systems

### RepoIndexManager

The `RepoIndexManager` optimizes query performance by maintaining indexes of run data.

Key features:
- File system monitoring for changes
- Automatic index updates
- Event-based architecture
- Handles corrupted runs

Sources: [aim/sdk/index_manager.py:70-148](aim/sdk/index_manager.py:70-148)

### Run Status Management

Aim includes systems for monitoring run status and detecting failed or stalled runs:

- `RunStatusReporter`: Reports run activity via check-ins
- `RunStatusWatcher`: Monitors runs for inactivity
- `FileManager`: Manages status files on disk

Sources: [aim/sdk/run_status_watcher.py](aim/sdk/run_status_watcher.py), [aim/sdk/reporter/file_manager.py](aim/sdk/reporter/file_manager.py)

## Remote Tracking

Aim supports distributed training through remote tracking capabilities:

```mermaid
graph TB
    RemoteClient["Remote Client"] -->|"Track()"| RemoteTransport["Transport Protocol"]
    RemoteTransport -->|"Data Stream"| RemoteServer["Remote Tracking Server"]
    RemoteClient <-->|"Heartbeat"| RemoteServer
    RemoteServer --> Repository["Aim Repository"]
```

Key components:
- Client/server architecture for distributed environments
- Heartbeat mechanism to detect disconnections
- Efficient data transport protocol
- Automatic recovery from connection issues

Sources: [aim/sdk/run.py:312-320](aim/sdk/run.py:312-320), [aim/ext/transport/remote_resource.py](aim/ext/transport/remote_resource.py)

## Web UI and Explorers

The Aim UI provides a web-based interface for visualizing and exploring tracked data:

```mermaid
graph TB
    subgraph "UI Components"
        UI["Aim UI"] --> BaseExplorer["BaseExplorer"]
        UI --> RunPage["Run Detail Page"]
        
        BaseExplorer --> MetricsExplorer["Metrics Explorer"]
        BaseExplorer --> ImagesExplorer["Images Explorer"]
        BaseExplorer --> TextsExplorer["Texts Explorer"]
        BaseExplorer --> ParamsExplorer["Params Explorer"]
        BaseExplorer --> FiguresExplorer["Figures Explorer"]
        
        RunPage --> Tabs["Run Tabs"]
        Tabs --> Overview["Overview Tab"]
        Tabs --> MetricsTab["Metrics Tab"]
        Tabs --> ImagesTab["Images Tab"]
        Tabs --> ParamsTab["Params Tab"]
        Tabs --> LogsTab["Logs Tab"]
    end
```

Key features:
- Metrics visualization and comparison
- Image and audio exploration
- Parameter inspection and comparison
- Run details and logs display
- Customizable dashboards
- Responsive interface built with React

Sources: [aim/web/ui/package.json](aim/web/ui/package.json), [aim/web/configs.py](aim/web/configs.py)

## Framework Integrations

Aim provides seamless integration with popular ML frameworks through adapters and callbacks:

- **PyTorch Lightning**: `AimLogger`
- **Hugging Face**: `AimCallback`
- **Keras/TensorFlow**: `AimCallback`
- **PyTorch Ignite**: `AimLogger`
- **XGBoost/LightGBM/CatBoost**: `AimCallback`
- **Others**: FastAI, MXNet, PaddlePaddle, etc.

These integrations allow for automatic tracking with minimal code changes to existing training scripts.

Sources: [aim/sdk/sequences/sequence_type_map.py](aim/sdk/sequences/sequence_type_map.py), [CHANGELOG.md:1-60](CHANGELOG.md:1-60)

## Built-in Data Types

Aim provides specialized objects for tracking various data types:

| Object Type | Purpose |
|-------------|---------|
| `Metric` | Numeric values (loss, accuracy, etc.) |
| `Image` | Image data with metadata |
| `Audio` | Audio data with metadata |
| `Text` | Text data with metadata |
| `Figure` | Interactive plots (Matplotlib, Plotly) |
| `Distribution` | Statistical distributions |

These types enable rich visualization and comparison in the UI.

Sources: [aim/sdk/objects/__init__.py](aim/sdk/objects/__init__.py), [aim/sdk/sequences/sequence_type_map.py](aim/sdk/sequences/sequence_type_map.py)

## Troubleshooting Tools

Aim includes tools for repository diagnostics and performance analysis:

- Repository statistics collection
- Integrity checking
- Performance profiling
- Corruption handling

The `base_project_statistics.py` script provides key metrics about repository size, content, and query performance.

Sources: [troubleshooting/base_project_statistics.py](troubleshooting/base_project_statistics.py), [troubleshooting/TROUBLESHOOTING.md](troubleshooting/TROUBLESHOOTING.md)

---

# Page: Storage System

# Storage System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aim/__init__.py](aim/__init__.py)
- [aim/sdk/query_analyzer.py](aim/sdk/query_analyzer.py)
- [aim/sdk/query_utils.py](aim/sdk/query_utils.py)
- [aim/sdk/reporter/file_manager.py](aim/sdk/reporter/file_manager.py)
- [aim/sdk/run_status_manager.py](aim/sdk/run_status_manager.py)
- [aim/sdk/run_status_watcher.py](aim/sdk/run_status_watcher.py)
- [aim/sdk/sequence_collection.py](aim/sdk/sequence_collection.py)
- [aim/sdk/sequences/sequence_type_map.py](aim/sdk/sequences/sequence_type_map.py)
- [aim/sdk/tracker.py](aim/sdk/tracker.py)
- [aim/storage/arrayview.py](aim/storage/arrayview.py)
- [aim/storage/artifacts/artifact_storage.py](aim/storage/artifacts/artifact_storage.py)
- [aim/storage/inmemorytreeview.py](aim/storage/inmemorytreeview.py)
- [aim/storage/migrations/versions/fbfe5c4702fb_soft_delete.py](aim/storage/migrations/versions/fbfe5c4702fb_soft_delete.py)
- [aim/storage/query.py](aim/storage/query.py)
- [aim/storage/structured/db.py](aim/storage/structured/db.py)
- [aim/storage/structured/entities.py](aim/storage/structured/entities.py)
- [aim/storage/structured/sql_engine/entities.py](aim/storage/structured/sql_engine/entities.py)
- [aim/storage/structured/sql_engine/factory.py](aim/storage/structured/sql_engine/factory.py)
- [aim/storage/treeview.py](aim/storage/treeview.py)
- [aim/storage/union.pyx](aim/storage/union.pyx)
- [aim/utils/deprecation.py](aim/utils/deprecation.py)
- [aim/web/api/__init__.py](aim/web/api/__init__.py)
- [aim/web/api/db.py](aim/web/api/db.py)
- [aim/web/api/projects/pydantic_models.py](aim/web/api/projects/pydantic_models.py)
- [aim/web/api/projects/views.py](aim/web/api/projects/views.py)
- [aim/web/api/runs/object_views.py](aim/web/api/runs/object_views.py)
- [aim/web/ui/src/App.tsx](aim/web/ui/src/App.tsx)
- [aim/web/ui/src/types/services/models/projects/projectsModel.d.ts](aim/web/ui/src/types/services/models/projects/projectsModel.d.ts)
- [troubleshooting/TROUBLESHOOTING.md](troubleshooting/TROUBLESHOOTING.md)
- [troubleshooting/base_project_statistics.py](troubleshooting/base_project_statistics.py)

</details>



## Purpose and Scope

This document outlines how Aim stores and retrieves experiment data, explaining the underlying storage architecture, data organization, and key components that enable efficient data persistence and querying. The storage system is the foundation that powers Aim's ability to track, store, and visualize machine learning experiments.

For information about using the Run API for tracking experiments, see [Run Class](#3.1), and for information about querying data, see [Querying and Searching](#3.3).

## Storage Architecture Overview

Aim employs a multi-layered storage architecture that combines key-value storage for time-series data and relational storage for structured metadata:

```mermaid
graph TB
    subgraph "Core Storage Components"
        RDB["RocksDB Containers"]
        SQLite["Structured SQLite DB"]
        TreeViews["TreeView Hierarchy"]
        MetaIndex["Metadata Index"]
    end
    
    subgraph "Data Management Layer"
        Repo["Repo Class"]
        Run["Run Class"]
        RunTracker["RunTracker"]
    end

    subgraph "Synchronization Layer"
        LockManager["LockManager"]
        FileLocks["File Locks"]
        IndexManager["RepoIndexManager"]
    end
    
    Repo --> RDB
    Repo --> SQLite
    Run --> RunTracker
    RunTracker --> RDB
    Run --> TreeViews
    TreeViews --> RDB
    Repo --> LockManager
    LockManager --> FileLocks 
    Repo --> IndexManager
    IndexManager --> MetaIndex
```

Aim's storage architecture consists of:

1. **RocksDB**: Provides the primary key-value storage for time-series data like metrics
2. **SQLite**: Stores structured metadata such as run properties for efficient querying
3. **TreeView**: Presents a hierarchical view of data stored in the flat key-value store
4. **Locking System**: Ensures data consistency during concurrent operations
5. **Indexing System**: Maintains indices for faster querying and data retrieval

Sources: [aim/sdk/repo.py:92-281](aim/sdk/repo.py:92-281), [aim/storage/rockscontainer.pyx:59-160](aim/storage/rockscontainer.pyx:59-160), [aim/storage/structured/db.py:48-106](aim/storage/structured/db.py:48-106)

## Repository Structure

An Aim repository is organized within a `.aim` directory with the following structure:

```
.aim/
  ├── meta/                  # Main data storage directory
  │   ├── chunks/            # Run-specific data chunks
  │   │   ├── run_hash_1/    # Data for a specific run
  │   │   ├── run_hash_2/    # Data for another run
  │   │   └── ...
  │   └── index/             # Index for fast data access
  ├── locks/                 # Lock files for concurrency control
  ├── check_ins/             # Files for run status monitoring
  ├── progress/              # Active run indicators
  ├── bcp/                   # Backup directory for storage format upgrades
  ├── VERSION                # Repository version information
  └── run_metadata.sqlite    # SQLite database for structured metadata
```

This structure allows Aim to store both time-series data (metrics, parameters, etc.) and structured metadata in an organized and easily accessible way.

Sources: [aim/sdk/repo.py:127-137](aim/sdk/repo.py:127-137), [aim/cli/runs/commands.py:25-83](aim/cli/runs/commands.py:25-83)

## Storage Components

### RocksDB Storage Engine

Aim uses RocksDB as its primary storage engine for time-series data. The `RocksContainer` class implements a key-value store that supports:

- Standard operations: get, set, delete
- Range operations: delete_range, items
- View operations: view, tree
- Batch operations for atomic writes
- Binary large object (BLOB) handling

```mermaid
graph LR
    subgraph "RocksContainer API"
        GetItem["__getitem__(key)"]
        SetItem["__setitem__(key, value)"]
        DeleteItem["__delitem__(key)"]
        Get["get(key, default)"]
        Set["set(key, value)"]
        Delete["delete(key)"]
        Items["items(prefix)"]
        View["view(prefix)"]
        Tree["tree()"]
        Batch["batch()"]
        Commit["commit(batch)"]
    end
    
    subgraph "Internal RocksDB"
        RocksGet["RocksDB.get()"]
        RocksPut["RocksDB.put()"]
        RocksDelete["RocksDB.delete()"]
        RocksDeleteRange["RocksDB.delete_range()"]
        RocksIter["RocksDB.iteritems()"]
        RocksWrite["RocksDB.write()"]
    end
    
    GetItem --> RocksGet
    SetItem --> Set
    DeleteItem --> Delete
    Get --> RocksGet
    Set --> RocksPut
    Delete --> RocksDelete
    Items --> RocksIter
    View --> |"Creates prefix view"| PrefixView["PrefixView"]
    Tree --> |"Creates tree view"| ContainerTreeView["ContainerTreeView"]
    Batch --> |"Creates"| WriteBatch["WriteBatch"]
    Commit --> RocksWrite
```

The `RocksContainer` is optimized for both write and read operations, with special optimizations for read-heavy workloads:

```python
# Example of read optimization logic
def optimize_for_read(self):
    optimize_db_for_read(self.path, self._db_opts, run_compactions=self._extra_opts.get('compaction', False))
```

Sources: [aim/storage/rockscontainer.pyx:59-610](aim/storage/rockscontainer.pyx:59-610), [aim/storage/rockscontainer.pyx:535-564](aim/storage/rockscontainer.pyx:535-564)

### Hierarchical Data Access with TreeView

The `TreeView` class provides a hierarchical view of data stored in the flat key-value RocksDB store, allowing for nested data structures to be easily represented and accessed:

```mermaid
graph TD
    subgraph "TreeView Operations"
        TVGetItem["__getitem__(key)"]
        TVSetItem["__setitem__(key, value)"]
        TVDelItem["__delitem__(key)"]
        TVSubtree["subtree(path)"]
        TVCollect["collect(path)"]
        TVFirstKey["first_key()"]
        TVKeys["keys()"]
    end
    
    subgraph "Key Transformation"
        PathToKey["Path to Key Conversion"]
        KeyToPath["Key to Path Conversion"]
    end
    
    subgraph "Underlying Storage"
        Container["Container (RocksContainer)"]
        Get["get(key)"]
        Set["set(key, value)"]
        Delete["delete(key)"]
        Items["items(prefix)"]
    end
    
    TVGetItem --> PathToKey
    PathToKey --> Get
    TVSetItem --> PathToKey
    PathToKey --> Set
    TVDelItem --> PathToKey
    PathToKey --> Delete
    TVSubtree --> |"Creates subtree view"| SubtreeView["New TreeView"]
    TVCollect --> PathToKey
    PathToKey --> Items
    Items --> KeyToPath
    TVFirstKey --> Items
    TVKeys --> Items
```

The TreeView system is crucial for organizing the data in a hierarchical structure, making it easier to store and retrieve related pieces of data.

Sources: [aim/storage/treeview.py](aim/storage/treeview.py), [aim/sdk/run.py:353-392](aim/sdk/run.py:353-392)

### Structured Metadata with SQLite

Aim uses SQLite to store structured metadata about runs, providing more efficient querying capabilities:

```mermaid
graph TD
    subgraph "DB Class Operations"
        FindRun["find_run(hash_)"]
        CreateRun["create_run(hash_, created_at)"]
        GetSession["get_session()"]
        RunUpgrades["run_upgrades()"]
        Caches["caches"]
    end
    
    subgraph "Run Properties"
        RunProps["Run Props"]
        Name["name"]
        Description["description"]
        Experiment["experiment"]
        Tags["tags"]
        Archived["archived"]
        CreationTime["creation_time"]
        EndTime["end_time"]
    end
    
    subgraph "SQLite Backend"
        Session["SQLAlchemy Session"]
        ORM["ORM Models"]
        Execute["execute SQL"]
    end
    
    FindRun --> Session
    CreateRun --> Session
    GetSession --> Session
    RunUpgrades --> Execute
    RunProps --> Name
    RunProps --> Description
    RunProps --> Experiment
    RunProps --> Tags
    RunProps --> Archived
    RunProps --> CreationTime
    RunProps --> EndTime
    Session --> ORM
    ORM --> Execute
```

The structured database provides fast access to run properties and enables efficient filtering and sorting of runs.

Sources: [aim/storage/structured/db.py:48-117](aim/storage/structured/db.py:48-117), [aim/sdk/run.py:119-144](aim/sdk/run.py:119-144)

## Data Organization

### Run Data Structure

A Run in Aim represents a single machine learning experiment. Its data is organized in a hierarchical structure:

```mermaid
graph TD
    subgraph "Run Data Structure"
        Run["Run Object"]
        
        MetaTree["meta_tree"]
        MetaRunTree["meta_run_tree"]
        MetaAttrsTree["meta_attrs_tree"]
        MetaRunAttrsTree["meta_run_attrs_tree"]
        SeriesRunTrees["series_run_trees"]
    end
    
    Run --> MetaTree
    Run --> MetaRunTree
    Run --> MetaAttrsTree
    Run --> MetaRunAttrsTree
    Run --> SeriesRunTrees
    
    MetaTree --> |"Global metadata"| GlobalMeta["Global Repository Metadata"]
    MetaRunTree --> |"Run-specific metadata"| RunMeta["Run Metadata"]
    MetaAttrsTree --> |"Global attributes"| GlobalAttrs["Global Attributes"]
    MetaRunAttrsTree --> |"Run-specific attributes"| RunAttrs["Run Attributes"]
    SeriesRunTrees --> |"Time-series data"| TrackedData["Tracked Data (metrics, etc.)"]
    
    RunMeta --> Traces["traces"]
    RunMeta --> TypedTraces["typed_traces"]
    RunMeta --> Contexts["contexts"]
    RunMeta --> EndTime["end_time"]
    
    Traces --> |"Context hash"| ContextHash["context_hash"]
    ContextHash --> |"Sequence name"| SequenceName["sequence_name"]
    
    SequenceName --> First["first (value)"]
    SequenceName --> Last["last (value)"]
    SequenceName --> FirstStep["first_step"]
    SequenceName --> LastStep["last_step"]
    SequenceName --> Version["version"]
    SequenceName --> DType["dtype"]
```

This structure allows Aim to efficiently store both metadata about the run and the actual tracked values.

Sources: [aim/sdk/run.py:259-388](aim/sdk/run.py:259-388), [aim/sdk/run.py:395-428](aim/sdk/run.py:395-428)

### Sequence Data Storage

When tracking data like metrics, Aim stores them as sequences. Each sequence has:
- A name (e.g., "loss", "accuracy")
- A context (e.g., {"subset": "train"})
- Values at different steps
- Metadata such as min/max values and data type

```mermaid
graph TD
    subgraph "Sequence Storage"
        SequenceData["Sequence Data"]
        
        MetaData["Sequence Metadata"]
        ValueArray["Value Array"]
        StepArray["Step Array"]
        EpochArray["Epoch Array"]
        TimeArray["Time Array"]
    end
    
    SequenceData --> MetaData
    SequenceData --> ValueArray
    SequenceData --> StepArray
    SequenceData --> EpochArray
    SequenceData --> TimeArray
    
    MetaData --> Name["name"]
    MetaData --> Context["context"]
    MetaData --> DType["dtype"]
    MetaData --> Version["version"]
    MetaData --> Min["min (for metrics)"]
    MetaData --> Max["max (for metrics)"]
    MetaData --> FirstStep["first_step"]
    MetaData --> LastStep["last_step"]
    
    ValueArray --> |"indexed by"| StepHash["step_hash"]
    StepArray --> |"indexed by"| StepHash
    EpochArray --> |"indexed by"| StepHash
    TimeArray --> |"indexed by"| StepHash
```

The sequence data is stored in arrays, with each value indexed by a hash of the step. This allows for efficient storage and retrieval of time-series data.

Sources: [aim/sdk/tracker.py:48-170](aim/sdk/tracker.py:48-170), [aim/sdk/tracker.py:257-290](aim/sdk/tracker.py:257-290)

## Data Flow

### Data Storage Flow

When a user tracks data using `run.track()`, the data flows through the system as follows:

```mermaid
sequenceDiagram
    participant User
    participant Run
    participant RunTracker
    participant SequenceInfo
    participant RocksContainer
    
    User->>Run: track(value, name, step)
    Run->>RunTracker: __call__(value, name, step)
    RunTracker->>RunTracker: _track(value, time, name, step, context)
    RunTracker->>RunTracker: _normalized_values(value, name)
    
    alt First call for this sequence
        RunTracker->>RunTracker: _init_sequence_info(ctx_idx, name, val)
        RunTracker->>RocksContainer: Array.allocate()
    end
    
    RunTracker->>RunTracker: _update_context_data(ctx)
    RunTracker->>RunTracker: _update_sequence_info(ctx_idx, name, val, step)
    RunTracker->>RunTracker: _add_value(seq_info, val, step, epoch, track_time)
    
    RunTracker->>SequenceInfo: val_view[step_hash] = val
    RunTracker->>SequenceInfo: epoch_view[step_hash] = epoch
    RunTracker->>SequenceInfo: time_view[step_hash] = track_time
    
    SequenceInfo->>RocksContainer: set(array_key, value)
```

This design ensures that all tracked data is properly organized and stored in the RocksDB backend.

Sources: [aim/sdk/run.py:394-417](aim/sdk/run.py:394-417), [aim/sdk/tracker.py:88-109](aim/sdk/tracker.py:88-109), [aim/sdk/tracker.py:257-290](aim/sdk/tracker.py:257-290)

### Data Query Flow

When a user queries data, the data flows through the system as follows:

```mermaid
sequenceDiagram
    participant User
    participant Repo
    participant QueryCollection
    participant Run
    participant RocksContainer
    
    User->>Repo: query_runs(query_expression)
    Repo->>QueryCollection: create(query_expression)
    User->>QueryCollection: iter()
    
    loop For each matching run
        QueryCollection->>Run: iter_sequence_info_by_type(dtypes)
        Run->>Run: get_sequence(seq_type, name, context)
        Run->>RocksContainer: get(sequence_keys)
        RocksContainer-->>Run: sequence_data
        Run-->>QueryCollection: sequence
        QueryCollection-->>User: yield sequence
    end
```

The query system uses a combination of the structured database and RocksDB to efficiently filter and retrieve the requested data.

Sources: [aim/sdk/repo.py:490-510](aim/sdk/repo.py:490-510), [aim/sdk/sequence_collection.py:83-127](aim/sdk/sequence_collection.py:83-127), [aim/sdk/sequence_collection.py:130-215](aim/sdk/sequence_collection.py:130-215)

## Indexing and Performance

Aim uses an indexing system to improve query performance. The `RepoIndexManager` watches for changes to run data and updates the index accordingly:

```mermaid
graph TD
    subgraph "RepoIndexManager Components"
        Manager["RepoIndexManager"]
        Observers["File System Observers"]
        IndexingQueue["Indexing Queue"]
        IndexingThread["Indexing Thread"]
    end
    
    subgraph "File System Events"
        NewChunkHandler["NewChunkCreatedHandler"]
        ChunkChangeHandler["ChunkChangedHandler"]
    end
    
    subgraph "Indexing Process"
        MonitorDir["Monitor Directories"]
        DetectChange["Detect Changes"]
        QueueRun["Add Run to Queue"]
        ProcessQueue["Process Queue"]
        IndexRun["Index Run"]
    end
    
    Manager --> Observers
    Manager --> IndexingQueue
    Manager --> IndexingThread
    
    Observers --> NewChunkHandler
    Observers --> ChunkChangeHandler
    
    NewChunkHandler --> MonitorDir
    ChunkChangeHandler --> DetectChange
    MonitorDir --> QueueRun
    DetectChange --> QueueRun
    QueueRun --> IndexingQueue
    IndexingThread --> ProcessQueue
    ProcessQueue --> IndexRun
```

The indexing system works by monitoring the directory structure for changes and updating the index data when runs are created or modified.

Sources: [aim/sdk/index_manager.py:70-148](aim/sdk/index_manager.py:70-148), [aim/cli/runs/commands.py:176-214](aim/cli/runs/commands.py:176-214)

## Locking and Concurrency

Aim implements various locking mechanisms to ensure data consistency when multiple processes access the same repository:

```mermaid
graph TD
    subgraph "Lock Types"
        FileLock["FileLock"]
        SoftLock["SoftFileLock"]
        UnixLock["UnixFileLock"]
        AutoLock["AutoFileLock"]
    end
    
    subgraph "File System Inspector"
        FSInspector["FileSystemInspector"]
        CheckFS["Check Filesystem Type"]
        SelectLock["Select Lock Type"]
    end
    
    subgraph "Lock Usage"
        RepoLock["Repository Lock"]
        RunLock["Run Lock"]
        DBLock["Database Lock"]
        ContainerLock["Container Lock"]
    end
    
    FileLock --> SoftLock
    FileLock --> UnixLock
    AutoLock --> FSInspector
    FSInspector --> CheckFS
    CheckFS --> SelectLock
    SelectLock --> |"Local filesystem"| UnixLock
    SelectLock --> |"Remote filesystem"| SoftLock
    
    RepoLock --> AutoLock
    RunLock --> AutoLock
    DBLock --> AutoLock
    ContainerLock --> AutoLock
```

The locking system intelligently selects the appropriate lock type based on the filesystem, ensuring reliable concurrent access even in distributed environments.

Sources: [aim/storage/locking.py:132-157](aim/storage/locking.py:132-157), [aim/sdk/repo.py:390-395](aim/sdk/repo.py:390-395)

## Storage Format Upgrades

Aim provides storage format upgrade capabilities through the `aim storage upgrade` command:

```mermaid
sequenceDiagram
    participant User
    participant CLI
    participant Repo
    participant Run
    participant BackupUtil
    participant IndexManager
    
    User->>CLI: aim storage upgrade 3.11+ '*'
    CLI->>Repo: from_path(repo_path)
    CLI->>Repo: match_runs(hashes)
    CLI->>IndexManager: get_index_manager(repo, disable_monitoring=True)
    
    loop For each matched run
        CLI->>Run: Run(run_hash, repo=repo)
        Run->>Run: check_metrics_version()
        
        alt Needs Upgrade
            CLI->>BackupUtil: backup_run(repo, run.hash)
            CLI->>Run: update_metrics()
            CLI->>IndexManager: index(run_hash)
        else Already Up to Date
            CLI->>User: Run is already up to date
        end
    end
```

Storage upgrades can significantly improve performance by optimizing the data format for specific access patterns.

Sources: [aim/cli/storage/commands.py:29-72](aim/cli/storage/commands.py:29-72), [aim/sdk/run.py:275-306](aim/sdk/run.py:275-306)

## Remote Tracking

Aim supports remote tracking, allowing experiments to be tracked from remote machines:

```mermaid
graph LR
    subgraph "Client Machine"
        ClientRun["Run"]
        ClientTracker["RunTracker"]
        RemoteReporter["RemoteRunHeartbeatReporter"]
        RemoteFileManager["RemoteFileManager"]
        RPCClient["RPC Client"]
    end
    
    subgraph "Server Machine"
        RPCServer["RPC Server"]
        ServerRepo["Repo"]
        ServerRun["Run"]
        ServerTracker["RunTracker"]
        Storage["RocksDB & SQLite"]
    end
    
    ClientRun --> ClientTracker
    ClientRun --> RemoteReporter
    ClientRun --> RemoteFileManager
    RemoteReporter --> RPCClient
    RemoteFileManager --> RPCClient
    
    RPCClient -- "Network" --> RPCServer
    RPCServer --> ServerRepo
    ServerRepo --> ServerRun
    ServerRun --> ServerTracker
    ServerTracker --> Storage
```

The remote tracking system uses a client-server architecture to send tracking data to a central repository.

Sources: [aim/sdk/run.py:317-320](aim/sdk/run.py:317-320), [aim/sdk/reporter/file_manager.py:11-59](aim/sdk/reporter/file_manager.py:11-59)

## Storage Performance Considerations

The Aim storage system includes several optimizations for performance:

1. **Read Optimization**: RocksDB containers can be optimized for read-heavy workloads
2. **Caching**: SQLite data is cached in memory to reduce database access
3. **Batch Operations**: Writes can be batched for better performance
4. **Sparse Storage**: Time-series data is stored sparsely to save space
5. **Indexing**: Indices are maintained for fast querying

```python
# Example of RocksDB optimization options
self._db_opts = dict(
    create_if_missing=True,
    paranoid_checks=False,
    keep_log_file_num=10,
    skip_stats_update_on_db_open=True,
    skip_checking_sst_file_sizes_on_db_open=True,
    max_open_files=-1,
    write_buffer_size=1024 * 1024,  # 1MB
    db_write_buffer_size=1024 * 1024,  # 1MB
    max_write_buffer_number=1,
    target_file_size_base=64 * 1024 * 1024,  # 64MB
    max_background_compactions=4,
    level0_file_num_compaction_trigger=8,
    level0_slowdown_writes_trigger=17,
    level0_stop_writes_trigger=24,
    num_levels=4,
    max_bytes_for_level_base=512 * 1024 * 1024,  # 512MB
    max_bytes_for_level_multiplier=8,
)
```

Sources: [aim/storage/rockscontainer.pyx:74-92](aim/storage/rockscontainer.pyx:74-92), [aim/storage/rockscontainer.pyx:535-564](aim/storage/rockscontainer.pyx:535-564), [troubleshooting/base_project_statistics.py:13-85](troubleshooting/base_project_statistics.py:13-85)

## Storage System in the Context of Aim's Architecture

The storage system forms the foundation of Aim, supporting the higher-level components:

```mermaid
graph TB
    subgraph "User Interface"
        UI["Web UI"]
        Explorers["Explorers/Visualizations"]
    end
    
    subgraph "API Layer"
        CLI["Aim CLI"]
        API["Aim API"]
    end
    
    subgraph "SDK Layer"
        RunClass["Run Class"]
        RepoClass["Repo Class"]
        Query["Query System"]
    end
    
    subgraph "Storage System"
        RocksDB["RocksDB (Key-Value Store)"]
        SQLite["SQLite (Structured Metadata)"]
        TreeView["Tree Structure"]
        Locks["Locking System"]
        Index["Indexing System"]
    end
    
    UI --> API
    Explorers --> API
    CLI --> RepoClass
    
    API --> RepoClass
    RunClass --> RocksDB
    RunClass --> SQLite
    RepoClass --> RocksDB
    RepoClass --> SQLite
    RepoClass --> Locks
    Query --> Index
    
    RocksDB --> TreeView
```

The storage system provides the persistence layer that enables all of Aim's functionality, from tracking experiments to visualizing results.

Sources: [aim/cli/up/commands.py:50-144](aim/cli/up/commands.py:50-144), [aim/sdk/__init__.py:1-13](aim/sdk/__init__.py:1-13)

## Conclusion

Aim's storage system combines the strengths of key-value storage (RocksDB) and relational storage (SQLite) to provide an efficient and flexible solution for experiment tracking. The hierarchical data structure, robust locking mechanisms, and performance optimizations ensure that Aim can handle large-scale experiment tracking workloads while maintaining data integrity and providing fast query performance.

Understanding the storage system is essential for advanced usage of Aim, such as implementing custom integrations, optimizing performance, or troubleshooting data-related issues.

Sources: [aim/sdk/repo.py:92-112](aim/sdk/repo.py:92-112), [aim/storage/rockscontainer.pyx:59-72](aim/storage/rockscontainer.pyx:59-72)

---

# Page: SDK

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

# Page: Run Class

# Run Class

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aim/cli/init/__init__.py](aim/cli/init/__init__.py)
- [aim/cli/runs/commands.py](aim/cli/runs/commands.py)
- [aim/cli/runs/utils.py](aim/cli/runs/utils.py)
- [aim/cli/storage/commands.py](aim/cli/storage/commands.py)
- [aim/cli/up/commands.py](aim/cli/up/commands.py)
- [aim/ext/transport/remote_resource.py](aim/ext/transport/remote_resource.py)
- [aim/sdk/__init__.py](aim/sdk/__init__.py)
- [aim/sdk/index_manager.py](aim/sdk/index_manager.py)
- [aim/sdk/objects/__init__.py](aim/sdk/objects/__init__.py)
- [aim/sdk/repo.py](aim/sdk/repo.py)
- [aim/sdk/run.py](aim/sdk/run.py)
- [aim/storage/context.py](aim/storage/context.py)
- [aim/storage/locking.py](aim/storage/locking.py)
- [aim/storage/rockscontainer.pyx](aim/storage/rockscontainer.pyx)
- [aim/storage/structured/sql_engine/utils.py](aim/storage/structured/sql_engine/utils.py)
- [aim/web/api/projects/project.py](aim/web/api/projects/project.py)
- [aim/web/api/utils.py](aim/web/api/utils.py)
- [aim/web/configs.py](aim/web/configs.py)
- [docs/source/_static/images/ui/run_details/run-overview-artifacts.png](docs/source/_static/images/ui/run_details/run-overview-artifacts.png)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/refs/cli.md](docs/source/refs/cli.md)
- [docs/source/using/artifacts.md](docs/source/using/artifacts.md)
- [docs/source/using/manage_runs.md](docs/source/using/manage_runs.md)
- [docs/source/using/search.md](docs/source/using/search.md)
- [tests/api/test_run_images_api.py](tests/api/test_run_images_api.py)

</details>



This page documents the `Run` class, the primary SDK object for recording ML experiment data, and the `Repo` class used to open and manage existing runs. It covers the constructor arguments, tracking methods, metadata properties, artifact logging, and lifecycle management. For details on _how_ different data types are tracked (metrics, images, audio, etc.) see [Tracking Metrics and Artifacts](#3.2). For querying and iterating over runs programmatically, see [Querying and Searching](#3.3).

---

## Class Hierarchy

`Run` is the public-facing class. Internally it is assembled from several parent classes, each responsible for a separate concern.

**Class hierarchy diagram:**

```mermaid
graph TD
    Run["Run\naim/sdk/run.py"]
    BasicRun["BasicRun\naim/sdk/run.py"]
    BaseRun["BaseRun\naim/sdk/base_run.py"]
    StructuredRunMixin["StructuredRunMixin\naim/sdk/run.py"]
    BasicRunAutoClean["BasicRunAutoClean\naim/sdk/run.py"]
    RunTracker["RunTracker\naim/sdk/tracker.py"]
    ResourceTracker["ResourceTracker\naim/ext/resource/__init__.py"]

    Run -->|"extends"| BasicRun
    BasicRun -->|"extends"| BaseRun
    BasicRun -->|"extends"| StructuredRunMixin
    BasicRun -->|"owns"| BasicRunAutoClean
    BasicRun -->|"owns"| RunTracker
    Run -->|"owns"| ResourceTracker
```

Sources: [aim/sdk/run.py:259-334](), [aim/sdk/run.py:815-870]()

---

## Constructor

The `Run` class is defined at [aim/sdk/run.py:815-870]().

```
Run(
    run_hash=None,
    *,
    repo=None,
    read_only=False,
    experiment=None,
    force_resume=False,
    system_tracking_interval=DEFAULT_SYSTEM_TRACKING_INT,
    log_system_params=False,
    capture_terminal_logs=True,
)
```

| Parameter | Type | Default | Description |
|---|---|---|---|
| `run_hash` | `str` | `None` | Hash of an existing run to resume. If `None`, a new hash is generated. |
| `repo` | `str \| Repo \| Path` | `None` | Path or `Repo` object for the `.aim` repository. Defaults to nearest `.aim` dir from CWD. Use `aim://host:port` for remote tracking. |
| `read_only` | `bool` | `False` | When `True`, the run cannot be used to track data. Used when reading existing runs. |
| `experiment` | `str` | `None` | Experiment name for grouping runs. Stored in SQLite. |
| `force_resume` | `bool` | `False` | Forces resuming a stalled run even if it holds a lock. |
| `system_tracking_interval` | `int \| float \| None` | `DEFAULT_SYSTEM_TRACKING_INT` | Interval in seconds for recording CPU/GPU/memory usage. Set to `None` to disable. |
| `log_system_params` | `bool` | `False` | When `True`, records installed packages, environment variables, git info, and Python executable info under `__system_params`. |
| `capture_terminal_logs` | `bool` | `True` | When `True`, stdout/stderr output is captured and stored. |

When `read_only=False`, the constructor:
1. Acquires an exclusive lock on the run's RocksDB chunk.
2. Starts a `RunStatusReporter` (`_checkins`) and a `ScheduledStatusReporter` / `RemoteRunHeartbeatReporter` (`_heartbeat`) to maintain a progress file.
3. Resets `end_time` to `None` in the meta tree.
4. Initializes a `RunTracker` instance to handle `track()` calls.
5. Optionally starts a `ResourceTracker` thread.

Sources: [aim/sdk/run.py:837-870](), [aim/sdk/run.py:308-333]()

---

## Tracking Data

### `run.track()`

Defined at [aim/sdk/run.py:394-417]().

```
run.track(value, name, step=None, epoch=None, *, context=None)
```

Appends `value` to the sequence identified by `(name, context)`. Each unique `(name, context)` pair is a separate `Sequence`. All values appended to the same sequence must be the same type (homogeneous sequences).

| Parameter | Type | Description |
|---|---|---|
| `value` | any | Value to track. Supported types: `int`, `float`, `Image`, `Audio`, `Text`, `Distribution`, `Figure`, or a `list` thereof. |
| `name` | `str` | Sequence name (e.g. `'loss'`, `'accuracy'`). |
| `step` | `int` | Sequence step number. Auto-incremented if `None`. |
| `epoch` | `int` | Epoch number. Optional, stored alongside the step. |
| `context` | `dict` | Arbitrary dict used to distinguish variants of the same named sequence (e.g. `{'subset': 'train'}`). Defaults to `{}`. |

The call immediately delegates to `RunTracker.__call__()` ([aim/sdk/tracker.py]()).

### Meta-Parameters (run[...])

`Run` exposes a dictionary-like interface for storing arbitrary hyperparameters and configuration.

| Operation | Example |
|---|---|
| Set all params | `run[...] = {'lr': 0.01, 'batch': 32}` |
| Set a nested key | `run['hparams'] = {'lr': 0.01}` |
| Get a key | `run['hparams']` → `{'lr': 0.01}` |
| Get a nested key | `run['hparams', 'lr']` → `0.01` |
| Delete a key | `del run['hparams']` |

These values are stored in both the run-scoped meta tree and the global meta tree (for cross-run queries).

Sources: [aim/sdk/run.py:341-392]()

---

## Metadata Properties

All structured metadata properties are declared in `StructuredRunMixin` at [aim/sdk/run.py:117-256]() and delegate to `self.props`, which is a `ModelMappedRun` (SQLite-backed) or `StructuredRunProxy` (for remote repos).

| Property | Readable | Writable | Description |
|---|---|---|---|
| `run.name` | ✓ | ✓ | Human-readable run name. |
| `run.description` | ✓ | ✓ | Free-text description. |
| `run.experiment` | ✓ | ✓ | Experiment group name. |
| `run.archived` | ✓ | ✓ | Boolean archival flag. |
| `run.tags` | ✓ | — | List of tag names attached to the run. |
| `run.hash` | ✓ | — | Unique run identifier (hex string). |
| `run.creation_time` | ✓ | — | UTC timestamp of run creation. |
| `run.end_time` | ✓ | — | UTC timestamp of finalization, or `None` if still active. |
| `run.duration` | ✓ | — | Seconds between creation and finalization (or now if active). |
| `run.active` | ✓ | — | `True` if `end_time` is `None`. |

### Tags

```python
run.add_tag('best-model')     # attach a tag
run.remove_tag('best-model')  # detach a tag
run.tags                      # returns list of tag names
```

Sources: [aim/sdk/run.py:117-256]()

---

## Artifact Logging

Artifacts are external files (model checkpoints, configs, etc.) that are uploaded to a configured storage backend. Before logging artifacts, the storage URI must be set.

**Data flow for artifact logging:**

```mermaid
sequenceDiagram
    participant U as "User code"
    participant R as "Run"
    participant A as "Artifact\naim/sdk/objects/artifact.py"
    participant S as "ArtifactStorage\naim/storage/artifacts/"

    U->>R: "run.set_artifacts_uri('s3://bucket/')"
    R->>R: "stores uri in meta_run_tree['artifacts_uri']"
    U->>R: "run.log_artifact('model.pt', name='checkpoint')"
    R->>A: "Artifact(path, uri, name)"
    A->>S: "artifact.upload(block=False)"
    R->>R: "meta_run_tree.subtree('artifacts')[name] = artifact"
```

Sources: [aim/sdk/run.py:419-460]()

### `run.set_artifacts_uri(uri)`

Sets the base URI for artifact storage. The run hash is appended automatically.

```
run.set_artifacts_uri('s3://my-bucket/artifacts/')
run.set_artifacts_uri('file:///mnt/shared/artifacts/')
```

The URI scheme determines the storage backend (`s3://` → `S3ArtifactStorage`, `file://` → `FilesystemArtifactStorage`). See [Artifact Storage](#7.2) for backend details.

### `run.log_artifact(path, name=None, *, block=False)`

Uploads a single file.

| Parameter | Type | Description |
|---|---|---|
| `path` | `str` | Local filesystem path to the file. |
| `name` | `str` | Name under which the artifact is stored. Defaults to the filename. |
| `block` | `bool` | If `True`, blocks until upload completes. If `False`, upload happens asynchronously. |

Raises `ValueError` if `artifacts_uri` has not been set.

### `run.log_artifacts(path, name=None, *, block=False)`

Recursively uploads all files in a directory. Each file is stored as `<name>/<relative_path>`.

### `run.artifacts`

Property returning a `dict[str, Artifact]` of previously logged artifacts for this run, read from the meta tree.

Sources: [aim/sdk/run.py:419-460]()

---

## Sequence Retrieval

These methods are used to read back tracked sequences from an existing run (typically opened `read_only=True`).

| Method | Sequence Type |
|---|---|
| `run.get_metric(name, context)` | `Metric` (float/int) |
| `run.get_image_sequence(name, context)` | `Images` |
| `run.get_audio_sequence(name, context)` | `Audios` |
| `run.get_text_sequence(name, context)` | `Texts` |
| `run.get_distribution_sequence(name, context)` | `Distributions` |
| `run.get_figure_sequence(name, context)` | `Figures` |
| `run.get_terminal_logs()` | `Logs` |
| `run.get_log_records()` | `LogRecords` |
| `run.metrics()` | `SequenceCollection` of all metrics |

All `get_*` methods return `None` if no matching sequence exists.

The `context` argument must be a `Context` object from `aim.storage.context`.

Sources: [aim/sdk/run.py:560-639]()

---

## Logging API

`BasicRun` provides convenience methods for logging text messages into the run's `__log_records` sequence:

| Method | Log Level |
|---|---|
| `run.log_error(msg, **params)` | `ERROR` |
| `run.log_warning(msg, **params)` | `WARNING` |
| `run.log_info(msg, **params)` | `INFO` |
| `run.log_debug(msg, **params)` | `DEBUG` |

Each call internally creates a `LogRecord` object and tracks it via `run.track()`, then fires a check-in signal. Error-level logs are written synchronously (`block=True`).

Sources: [aim/sdk/run.py:463-481]()

---

## Lifecycle Methods

### `run.close()`

[aim/sdk/run.py:716-726]()

Explicitly closes the run and releases all held resources. Internally calls `BasicRunAutoClean._close()`, which:
1. Calls `.close()` on extra resources (e.g. `ResourceTracker`).
2. Drains the remote RPC queue (if remote).
3. Sets `end_time` on the meta tree.
4. Stops the heartbeat reporter.
5. Closes the checkins reporter.
6. Releases the run lock.

`Run` objects are also closed automatically when they go out of scope via the `AutoClean` mechanism.

### `run.report_progress(*, expect_next_in=0, block=False)`

[aim/sdk/run.py:778-796]()

Writes a progress check-in. Use this to inform the `aim-watcher` monitoring system that the run is still alive and when to expect the next check-in.

| Parameter | Type | Description |
|---|---|---|
| `expect_next_in` | `int` | Seconds until next expected progress report. `0` means no expectation. |
| `block` | `bool` | If `True`, blocks until the check-in is written. |

### `run.report_successful_finish(*, block=True)`

[aim/sdk/run.py:798-812]()

Records a successful finish marker. If this is not called before the process exits, the run may be flagged as failed by `aim-watcher`. Blocks by default.

Sources: [aim/sdk/run.py:716-812]()

---

## DataFrame Export

[aim/sdk/run.py:728-776]()

```python
df = run.dataframe(include_props=True, include_params=True)
```

Returns a single-row `pandas.DataFrame` with columns for:
- Run properties: `hash`, `name`, `description`, `archived`, `creation_time`, `end_time`, `active`, `experiment`, `tags`
- All top-level tracked params, flattened with dot notation (depth 3).

---

## The `Repo` Class

`Repo` is the entry point for working with an existing Aim repository. It manages connections to storage, provides factory methods for `Run` objects, and offers query interfaces.

Defined at [aim/sdk/repo.py:94-]().

### Construction

```python
Repo.from_path('/path/to/repo')        # local repo
Repo.default_repo()                    # nearest .aim dir from CWD
Repo.from_path('aim://host:53800')     # remote tracking server
Repo.from_path('ssh://user@host/path') # SSH-mounted repo
```

`Repo` instances are pooled by path via a `WeakValueDictionary`. Calling `from_path()` with the same path returns the same object.

Sources: [aim/sdk/repo.py:180-220]()

### Accessing Runs

| Method | Returns | Description |
|---|---|---|
| `repo.get_run(run_hash)` | `Run \| None` | Opens a single run in `read_only` mode. |
| `repo.iter_runs()` | `Iterator[Run]` | Iterates over all runs in `read_only` mode. |
| `repo.list_all_runs()` | `List[str]` | Returns all run hashes. |
| `repo.list_active_runs()` | `List[str]` | Returns hashes of currently active runs. |
| `repo.list_corrupted_runs()` | `List[str]` | Returns hashes of runs with corrupted storage. |
| `repo.run_exists(run_hash)` | `bool` | Checks if a run hash exists. |
| `repo.total_runs_count()` | `int` | Total number of runs. |

### Modifying Runs

| Method | Description |
|---|---|
| `repo.delete_run(run_hash)` | Permanently deletes a single run's data. |
| `repo.delete_runs(run_hashes)` | Batch delete. Returns `(success, remaining_hashes)`. |
| `repo.copy_runs(run_hashes, dest_repo)` | Copies runs to another `Repo`. |
| `repo.move_runs(run_hashes, dest_repo)` | Moves runs to another `Repo` (copy + delete). |

### Querying

| Method | Returns |
|---|---|
| `repo.query_runs(query, ...)` | `QueryRunSequenceCollection` |
| `repo.query_metrics(query, ...)` | `QuerySequenceCollection` for `Metric` |
| `repo.query_images(query, ...)` | `QuerySequenceCollection` for `Images` |
| `repo.query_audios(query, ...)` | `QuerySequenceCollection` for `Audios` |
| `repo.query_texts(query, ...)` | `QuerySequenceCollection` for `Texts` |
| `repo.query_distributions(query, ...)` | `QuerySequenceCollection` for `Distributions` |
| `repo.query_figure_objects(query, ...)` | `QuerySequenceCollection` for `Figures` |

See [Querying and Searching](#3.3) for the query language syntax and how to iterate results.

Sources: [aim/sdk/repo.py:351-682]()

---

## Run Write Path

The diagram below maps user-facing API calls to the internal code components that handle them.

**Run write path diagram:**

```mermaid
flowchart TD
    user["User Code"]

    subgraph RunAPI["Run (aim/sdk/run.py)"]
        track["run.track(value, name, step, epoch, context)"]
        setitem["run[key] = val"]
        log_artifact["run.log_artifact(path, name)"]
        close["run.close()"]
    end

    subgraph Internals["Internal Components"]
        RunTracker["RunTracker\naim/sdk/tracker.py"]
        MetaRunAttrsTree["meta_run_attrs_tree\nTreeView"]
        MetaRunTree["meta_run_tree\nTreeView"]
        ArtifactObj["Artifact\naim/sdk/objects/artifact.py"]
        ArtifactStorage["ArtifactStorage\naim/storage/artifacts/"]
        BasicRunAutoClean["BasicRunAutoClean\naim/sdk/run.py"]
    end

    subgraph Storage["Storage Layer"]
        RocksDB["RocksContainer\naim/storage/rockscontainer.pyx"]
        SQLite["SQLite (DB)\naim/storage/structured/db.py"]
    end

    user --> track
    user --> setitem
    user --> log_artifact
    user --> close

    track --> RunTracker
    RunTracker --> RocksDB

    setitem --> MetaRunAttrsTree
    MetaRunAttrsTree --> RocksDB

    log_artifact --> ArtifactObj
    ArtifactObj --> ArtifactStorage

    close --> BasicRunAutoClean
    BasicRunAutoClean --> MetaRunTree
    MetaRunTree --> RocksDB

    RunTracker --> SQLite
```

Sources: [aim/sdk/run.py:394-417](), [aim/sdk/run.py:341-392](), [aim/sdk/run.py:436-456](), [aim/sdk/run.py:95-113]()

---

## Initialization Side Effects

When a new writable `Run` is created, several side effects occur beyond opening the storage containers:

```mermaid
sequenceDiagram
    participant U as "User"
    participant R as "Run.__init__"
    participant RC as "RunStatusReporter\n(aim/sdk/reporter)"
    participant HB as "ScheduledStatusReporter\n(aim/sdk/reporter)"
    participant RT as "ResourceTracker\n(aim/ext/resource)"
    participant DB as "SQLite"

    U->>R: "Run(experiment='exp1', ...)"
    R->>DB: "request_props(hash) → create or load row"
    R->>RC: "RunStatusReporter(hash, FileManager)"
    RC-->>R: "_checkins"
    R->>HB: "ScheduledStatusReporter(_checkins, touch_path)"
    HB-->>R: "_heartbeat"
    R->>R: "meta_run_tree['end_time'] = None"
    R->>RT: "ResourceTracker(tracker, interval, capture_logs)"
    RT-->>R: "_system_resource_tracker (thread started)"
```

Sources: [aim/sdk/run.py:308-334](), [aim/sdk/run.py:852-870]()

---

# Page: Tracking Metrics and Artifacts

# Tracking Metrics and Artifacts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aim/cli/init/__init__.py](aim/cli/init/__init__.py)
- [aim/pytorch_lightning.py](aim/pytorch_lightning.py)
- [aim/sdk/__init__.py](aim/sdk/__init__.py)
- [aim/sdk/adapters/pytorch_lightning.py](aim/sdk/adapters/pytorch_lightning.py)
- [aim/sdk/num_utils.py](aim/sdk/num_utils.py)
- [aim/sdk/objects/__init__.py](aim/sdk/objects/__init__.py)
- [aim/sdk/objects/artifact.py](aim/sdk/objects/artifact.py)
- [aim/sdk/sequence.py](aim/sdk/sequence.py)
- [aim/sdk/sequences/metric.py](aim/sdk/sequences/metric.py)
- [aim/sdk/utils.py](aim/sdk/utils.py)
- [aim/storage/artifacts/__init__.py](aim/storage/artifacts/__init__.py)
- [aim/storage/artifacts/artifact_registry.py](aim/storage/artifacts/artifact_registry.py)
- [aim/storage/artifacts/filesystem_storage.py](aim/storage/artifacts/filesystem_storage.py)
- [aim/storage/artifacts/s3_storage.py](aim/storage/artifacts/s3_storage.py)
- [aim/storage/context.py](aim/storage/context.py)
- [aim/storage/treeutils_non_native.py](aim/storage/treeutils_non_native.py)
- [docs/source/_static/images/ui/run_details/run-overview-artifacts.png](docs/source/_static/images/ui/run_details/run-overview-artifacts.png)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/refs/cli.md](docs/source/refs/cli.md)
- [docs/source/using/artifacts.md](docs/source/using/artifacts.md)
- [docs/source/using/manage_runs.md](docs/source/using/manage_runs.md)
- [docs/source/using/search.md](docs/source/using/search.md)
- [examples/pytorch_lightning_track.py](examples/pytorch_lightning_track.py)
- [tests/api/test_run_images_api.py](tests/api/test_run_images_api.py)
- [tests/sdk/test_run_apis.py](tests/sdk/test_run_apis.py)
- [tests/sdk/test_run_metric_types.py](tests/sdk/test_run_metric_types.py)
- [tests/sdk/test_run_track_type_checking.py](tests/sdk/test_run_track_type_checking.py)

</details>



This page documents how to track various types of data using Aim, including metrics (like loss and accuracy values), parameters, and artifacts (like model weights or generated outputs). For information about querying the tracked data, see [Querying and Searching](#3.3).

## Core Concepts

Aim provides a flexible mechanism for tracking different types of data during machine learning experiments. The central concept is the `Run` class, which represents a single execution of a training script. Through this class, you can:

1. Track metrics (numeric values that change over time)
2. Record parameters (hyperparameters, configuration values)
3. Log artifacts (files generated during experiments)
4. Track specialized objects (images, audio, text, distributions, figures)

## Tracking Flow Overview

```mermaid
flowchart TD
    subgraph "User Code"
        UC["Training Script"]
    end
    
    subgraph "Aim SDK"
        Run["Run Class"]
        Tracker["RunTracker"]
        Seq["Sequence System"]
        Obj["Custom Objects"]
    end
    
    subgraph "Storage"
        Meta["Metadata Storage"]
        Series["Series Storage"]
        Art["Artifact Storage"]
    end

    UC -->|"run = Run()"| Run
    UC -->|"run.track()"| Run
    UC -->|"run.log_artifact()"| Run
    
    Run -->|"_tracker(value, name, step...)"| Tracker
    Tracker -->|"Create/Update Sequence"| Seq
    Tracker -->|"Store Custom Object"| Obj
    
    Seq -->|"Store Data"| Series
    Run -->|"Store Metadata"| Meta
    Run -->|"Upload File"| Art
    
    class Run,Tracker,Seq primary
```

Sources:
- [aim/sdk/run.py:394-417](aim/sdk/run.py)
- [aim/sdk/tracker.py:88-108](aim/sdk/tracker.py)
- [aim/sdk/__init__.py:1-14](aim/sdk/__init__.py)

## The Run Class

The `Run` class is the primary interface for tracking experiments in Aim. It handles both metrics tracking and artifact logging.

```mermaid
classDiagram
    class Run {
        +hash: str
        +repo: Repo
        +meta_tree: TreeView
        +meta_run_tree: TreeView
        +track(value, name, step, epoch, context)
        +log_artifact(path, name, block)
        +log_artifacts(path, name, block)
        +__setitem__(key, value)
        +set_artifacts_uri(uri)
        +artifacts_uri: str
        +artifacts: Dict
    }
    
    class RunTracker {
        +__call__(value, name, step, epoch, context)
        +_track(value, track_time, name, step, epoch, context)
        +_update_sequence_info(ctx_id, name, val, step)
    }
    
    class Artifact {
        +name: str
        +path: str
        +uri: str
        +upload(block)
    }
    
    Run *-- RunTracker: _tracker
    Run --> Artifact: creates
```

Sources:
- [aim/sdk/run.py:259-782](aim/sdk/run.py)
- [aim/sdk/tracker.py:48-254](aim/sdk/tracker.py)
- [aim/sdk/objects/__init__.py:1-6](aim/sdk/objects/__init__.py)

### Creating a Run

To start tracking metrics or artifacts, first create a `Run` instance:

```python
from aim import Run

# Create a new run with auto-generated hash
run = Run()

# Create a run with specific experiment name
run = Run(experiment="segmentation_training")

# Create a run with a specific name
run.name = "ResNet50-finetune"

# Access a specific run (read-only mode)
run = Run("a1b2c3d4")  # Using run hash
```

### Setting Parameters

Parameters and hyperparameters can be set using dictionary-style access:

```python
# Set single parameter
run["learning_rate"] = 0.001

# Set multiple parameters at once
run["hparams"] = {
    "batch_size": 32,
    "epochs": 100,
    "optimizer": "adam"
}

# Set nested parameters
run["model.architecture"] = "ResNet50"
run["model.pretrained"] = True
```

Sources:
- [aim/sdk/run.py:394-417](aim/sdk/run.py)
- [aim/sdk/run.py:342-369](aim/sdk/run.py)

## Tracking Metrics

Metrics are typically numeric values (like loss or accuracy) that change over time during training. The primary method for tracking metrics is `run.track()`.

### Basic Metric Tracking

```python
# Track a metric at step 1
run.track(0.75, name="accuracy", step=1)

# Step is auto-incremented if not provided
run.track(0.76, name="accuracy")  # Implicitly step=2
run.track(0.77, name="accuracy")  # Implicitly step=3

# Track with epoch information
run.track(0.5, name="loss", step=10, epoch=1)

# Track multiple metrics with different names
run.track(0.5, name="train_loss", step=1)
run.track(0.7, name="val_loss", step=1)
```

### Using Context for Metric Organization

Context allows you to group related metrics together, which is especially useful when tracking the same metric for different subsets:

```python
# Track the same metric for different data subsets
run.track(0.8, name="accuracy", step=1, context={"subset": "train"})
run.track(0.7, name="accuracy", step=1, context={"subset": "validation"})

# Track metrics from different model components
run.track(0.5, name="loss", step=1, context={"layer": "encoder"})
run.track(0.3, name="loss", step=1, context={"layer": "decoder"})
```

### Dictionary-Based Tracking

You can also track multiple metrics at once using a dictionary:

```python
# Track multiple metrics with a dictionary
metrics = {"loss": 0.5, "accuracy": 0.8}
run.track(metrics, step=1)

# With context
run.track(metrics, step=1, context={"subset": "validation"})
```

Sources:
- [aim/sdk/run.py:394-417](aim/sdk/run.py)
- [aim/sdk/tracker.py:88-108](aim/sdk/tracker.py)
- [aim/sdk/tracker.py:110-134](aim/sdk/tracker.py)

## Tracking Complex Objects

Beyond simple numeric metrics, Aim supports tracking various types of complex data objects.

### Supported Object Types

```mermaid
flowchart LR
    Run[("Run.track()")]
    
    subgraph "Object Types"
        Num["Numeric\n(int/float)"]
        Img["Image"]
        Aud["Audio"]
        Txt["Text"]
        Dist["Distribution"]
        Fig["Figure"]
    end
    
    Run --> Num
    Run --> Img
    Run --> Aud
    Run --> Txt
    Run --> Dist
    Run --> Fig
    
    Num -->|"Stored as"| Met["Metric Sequence"]
    Img -->|"Stored as"| ImgS["Images Sequence"]
    Aud -->|"Stored as"| AudS["Audios Sequence"]
    Txt -->|"Stored as"| TxtS["Texts Sequence"]
    Dist -->|"Stored as"| DistS["Distributions Sequence"]
    Fig -->|"Stored as"| FigS["Figures Sequence"]
```

Sources:
- [aim/sdk/__init__.py:1-14](aim/sdk/__init__.py)
- [aim/sdk/sequences/sequence_type_map.py:1-14](aim/sdk/sequences/sequence_type_map.py)

### Tracking Images

```python
from aim import Image, Run

run = Run()

# Track single image
img = Image("path/to/image.jpg")
run.track(img, name="generated_image", step=1)

# Track list of images
image_batch = [Image(img_array) for img_array in generated_images]
run.track(image_batch, name="sample_images", step=1)

# Image with caption
img_with_caption = Image(img_array, caption="Generated face")
run.track(img_with_caption, name="samples", step=1)
```

### Tracking Audio

```python
from aim import Audio, Run

run = Run()

# Track audio file
audio = Audio("path/to/audio.wav")
run.track(audio, name="generated_speech", step=1)

# Track audio from numpy array
run.track(Audio(audio_array, caption="Sample phrase"), name="speech_samples", step=1)
```

### Tracking Text

```python
from aim import Text, Run

run = Run()

# Track text
text = Text("The model generated this text as output")
run.track(text, name="generation", step=1)

# Track list of texts
texts = [Text(t) for t in ["Sample 1", "Sample 2", "Sample 3"]]
run.track(texts, name="text_samples", step=1)
```

### Tracking Distributions

```python
from aim import Distribution, Run
import numpy as np

run = Run()

# Track distribution of weights
weights = model.get_weights()[0].flatten()
dist = Distribution(values=weights)
run.track(dist, name="layer_weights", step=1)

# Track distribution with bins
values = np.random.normal(0, 1, 1000)
binned_dist = Distribution(bins=20, values=values)
run.track(binned_dist, name="activations", step=1)
```

### Tracking Figures

```python
from aim import Figure, Run
import matplotlib.pyplot as plt

run = Run()

# Track matplotlib figure
fig, ax = plt.subplots()
ax.plot([1, 2, 3, 4])
ax.set_title("Sample Plot")
run.track(Figure(fig), name="training_plot", step=1)

# Track plotly figure
import plotly.graph_objects as go
fig = go.Figure(data=go.Scatter(x=[1, 2, 3], y=[4, 5, 6]))
run.track(Figure(fig), name="interactive_plot", step=1)
```

Sources:
- [aim/sdk/objects/__init__.py:1-6](aim/sdk/objects/__init__.py)
- [aim/cli/runs/commands.py:121-122](aim/cli/runs/commands.py)

## Logging Artifacts

Artifacts are files generated during an experiment that you want to preserve, such as model checkpoints, predictions, or generated outputs.

### Setting Up Artifact Storage

Before logging artifacts, you need to set up a storage URI:

```python
# Configure local artifact storage
run.set_artifacts_uri("file:///path/to/artifacts")

# Configure S3 artifact storage
run.set_artifacts_uri("s3://my-bucket/artifacts")
```

### Logging Individual Artifacts

```python
# Log a model checkpoint
run.log_artifact("model_final.pt", name="final_model")

# Log with default name (uses filename)
run.log_artifact("predictions.csv")

# Log asynchronously
run.log_artifact("large_model.pt", block=False)
```

### Logging Directories of Artifacts

```python
# Log all files in a directory
run.log_artifacts("output_dir", name="predictions")

# Log directory asynchronously
run.log_artifacts("large_output_dir", block=False)
```

### Accessing Artifacts

```python
# Access all artifacts
all_artifacts = run.artifacts

# Access specific artifact
model_artifact = run.artifacts["final_model"]
```

Sources:
- [aim/sdk/run.py:437-462](aim/sdk/run.py)
- [aim/sdk/run.py:420-435](aim/sdk/run.py)

## Artifact System Architecture

```mermaid
flowchart TD
    Run["Run Class"] -->|"log_artifact()"| ArtifactObj["Artifact Object"]
    Run -->|"set_artifacts_uri()"| URI["Storage URI"]
    
    ArtifactObj -->|"upload()"| Storage["Artifact Storage"]
    URI -->|"defines location"| Storage
    
    Storage -->|"local files"| FileSystem["Local File System"]
    Storage -->|"remote files"| S3["S3 Storage"]
    
    Run -->|"stores metadata"| Meta["Run Metadata"]
    Meta -->|"contains"| ArtRef["Artifact References"]
    
    ArtRef -.->|"references"| ArtifactObj
```

Sources:
- [aim/sdk/run.py:420-462](aim/sdk/run.py)
- [aim/sdk/objects/__init__.py:1-6](aim/sdk/objects/__init__.py)

## Internal Storage Mechanism

When you track metrics or artifacts, Aim stores this data in a highly efficient manner:

1. **Metadata Storage**: Run parameters, artifact references, and sequence metadata are stored in a tree structure
2. **Series Storage**: Time-series data (metrics, images, etc.) are stored in optimized RocksDB containers
3. **Artifact Storage**: Actual files are stored either locally or in cloud storage (S3)

```mermaid
flowchart TD
    subgraph "Data Types"
        Metrics["Metrics\n(float/int values)"]
        Images["Images\n(aim.Image objects)"]
        Audio["Audio\n(aim.Audio objects)"]
        Text["Text\n(aim.Text objects)"]
        Artifacts["Artifacts\n(Files)"]
        Params["Parameters\n(key-value pairs)"]
    end
    
    subgraph "Storage System"
        MetaTree["Meta Tree\n(TreeView)"]
        SeriesTree["Series Trees\n(ContainerTreeView)"]
        ArtifactStore["Artifact Storage\n(File/S3)"]
        
        MetaTree -->|"contains"| RunParams["Run Parameters"]
        MetaTree -->|"contains"| SeqMeta["Sequence Metadata"]
        MetaTree -->|"contains"| ArtRefs["Artifact References"]
        
        SeriesTree -->|"contains"| Steps["Step Values"]
        SeriesTree -->|"contains"| Values["Actual Values"]
        SeriesTree -->|"contains"| Times["Timestamps"]
    end
    
    Metrics -->|"stored in"| SeriesTree
    Images -->|"stored in"| SeriesTree
    Audio -->|"stored in"| SeriesTree
    Text -->|"stored in"| SeriesTree
    
    Artifacts -->|"stored in"| ArtifactStore
    ArtRefs -.->|"references"| ArtifactStore
    
    Params -->|"stored in"| RunParams
```

Sources:
- [aim/storage/rockscontainer.pyx:59-183](aim/storage/rockscontainer.pyx)
- [aim/sdk/tracker.py:110-134](aim/sdk/tracker.py)

## Framework Integration

Aim provides integrations with popular ML frameworks to simplify tracking.

### PyTorch Lightning Integration

```python
from aim.pytorch_lightning import AimLogger

# Create an Aim logger
aim_logger = AimLogger(
    experiment="segmentation",
    train_metric_prefix="train_",
    val_metric_prefix="val_"
)

# Use with PyTorch Lightning Trainer
trainer = pl.Trainer(logger=aim_logger)
trainer.fit(model, datamodule)
```

### Keras/TensorFlow Integration

```python
from aim.tensorflow import AimCallback

# Create an Aim callback
aim_callback = AimCallback(experiment="object_detection")

# Use with model.fit
model.fit(
    train_data, 
    epochs=10,
    callbacks=[aim_callback]
)
```

### Hugging Face Integration

```python
from aim.hugging_face import AimCallback

# Create an Aim callback
aim_callback = AimCallback(experiment="text_classification")

# Use with Trainer
trainer = Trainer(
    model=model,
    args=training_args,
    train_dataset=train_dataset,
    callbacks=[aim_callback]
)
trainer.train()
```

Sources:
- [aim/sdk/__init__.py:1-14](aim/sdk/__init__.py)
- [aim/cli/runs/commands.py:101-124](aim/cli/runs/commands.py)

## Best Practices

### Metric Tracking

- **Consistent naming**: Use consistent naming conventions for metrics
- **Use context**: Leverage context to organize related metrics (e.g., `train` vs `validation`)
- **Batch tracking**: Use dictionary-based tracking when tracking multiple metrics at once
- **Step management**: Let Aim auto-increment steps or carefully manage steps for consistent alignment

### Artifact Logging

- **Descriptive names**: Use clear, descriptive names for artifacts
- **Asynchronous logging**: Use `block=False` for large files to avoid blocking execution
- **Organize by run**: Group related artifacts under specific runs
- **URI configuration**: Configure the artifact URI at the beginning of your script

### Performance Considerations

- **Tracking frequency**: Track metrics at a reasonable frequency (not every batch)
- **Selective tracking**: Track only essential metrics and objects to avoid storage bloat
- **Image resolution**: Reduce image resolution when appropriate to save space
- **Batch operations**: Group tracking operations when possible

Sources:
- [aim/sdk/run.py:394-417](aim/sdk/run.py)
- [aim/sdk/tracker.py:48-66](aim/sdk/tracker.py)
- [troubleshooting/base_project_statistics.py:10-56](troubleshooting/base_project_statistics.py)

## Command Line Utilities

Aim provides CLI commands to manage tracked runs and artifacts:

```bash
# List all runs in repository
aim runs ls

# Copy runs to another repository
aim runs cp --destination /path/to/other/repo run_hash1 run_hash2

# Move runs to another repository
aim runs mv --destination /path/to/other/repo run_hash1 run_hash2

# Remove runs
aim runs rm run_hash1 run_hash2

# Upload runs backup to S3
aim runs upload my-bucket-name
```

Sources:
- [aim/cli/runs/commands.py:24-40](aim/cli/runs/commands.py) 
- [aim/cli/runs/commands.py:81-101](aim/cli/runs/commands.py)
- [aim/cli/runs/utils.py:14-68](aim/cli/runs/utils.py)

## UI Visualization

After tracking metrics and artifacts, you can visualize them using the Aim UI:

```bash
# Start the Aim UI
aim up
```

This launches a web interface where you can:
- Explore and compare metrics across runs
- View images, audio, and text tracked during experiments
- Access and download artifacts
- Create custom visualizations

Sources:
- [aim/cli/up/commands.py:31-144](aim/cli/up/commands.py)
- [aim/web/configs.py:1-14](aim/web/configs.py)

---

# Page: Querying and Searching

# Querying and Searching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [aim/__about__.py](aim/__about__.py)
- [aim/__init__.py](aim/__init__.py)
- [aim/cli/storage/__init__.py](aim/cli/storage/__init__.py)
- [aim/sdk/query_analyzer.py](aim/sdk/query_analyzer.py)
- [aim/sdk/query_utils.py](aim/sdk/query_utils.py)
- [aim/sdk/sequence_collection.py](aim/sdk/sequence_collection.py)
- [aim/storage/structured/db.py](aim/storage/structured/db.py)
- [aim/utils/deprecation.py](aim/utils/deprecation.py)
- [aim/web/api/db.py](aim/web/api/db.py)
- [aim/web/api/experiments/pydantic_models.py](aim/web/api/experiments/pydantic_models.py)
- [aim/web/api/experiments/views.py](aim/web/api/experiments/views.py)
- [aim/web/api/runs/pydantic_models.py](aim/web/api/runs/pydantic_models.py)
- [aim/web/api/runs/utils.py](aim/web/api/runs/utils.py)
- [aim/web/api/runs/views.py](aim/web/api/runs/views.py)
- [aim/web/api/tags/pydantic_models.py](aim/web/api/tags/pydantic_models.py)
- [aim/web/api/tags/views.py](aim/web/api/tags/views.py)
- [docs/source/_static/images/logo.svg](docs/source/_static/images/logo.svg)
- [docs/source/_static/images/ui/run_details/run-overview-artifacts.png](docs/source/_static/images/ui/run_details/run-overview-artifacts.png)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/refs/cli.md](docs/source/refs/cli.md)
- [docs/source/understanding/metric_step_hashing.md](docs/source/understanding/metric_step_hashing.md)
- [docs/source/using/artifacts.md](docs/source/using/artifacts.md)
- [docs/source/using/manage_runs.md](docs/source/using/manage_runs.md)
- [docs/source/using/search.md](docs/source/using/search.md)
- [tests/api/test_run_api.py](tests/api/test_run_api.py)
- [tests/api/test_structured_data_api.py](tests/api/test_structured_data_api.py)
- [tests/utils.py](tests/utils.py)

</details>



This page covers the programmatic query interface available in the Aim Python SDK: the AimQL query language, the `SequenceCollection` class hierarchy, `QueryExpressionTransformer`, and how to iterate and export results. For information about the web API endpoints that execute these same queries server-side, see [Runs API](#5.1). For information about how the UI's search boxes interact with this system, see [Explorer Architecture](#4.1).

---

## AimQL — The Query Language

AimQL is the query expression language used to filter runs and sequences. A query is a **Python boolean expression** evaluated against tracked entities. When the expression is truthy for an entity, that entity is included in the result set. When it is falsy or raises an exception, the entity is skipped.

Queries are written as strings and passed to SDK methods or the web UI search box.

### Query Variables

Two primary variables are available inside a query expression depending on the operation:

| Variable | Type | Available in |
|---|---|---|
| `run` | `RunView` | Run queries and metric queries |
| `metric` | `SequenceView` | Metric/sequence queries |
| `images`, `texts`, `audios`, etc. | `SequenceView` | Per-type sequence queries |

### `run` Properties

| Property | Description |
|---|---|
| `run.name` | Run name string |
| `run.hash` | Run hash identifier |
| `run.experiment` | Experiment name |
| `run.tags` | List of tag name strings |
| `run.archived` | `True` if archived |
| `run.active` | `True` if currently in progress |
| `run.duration` | Duration in seconds |
| `run.created_at` | Creation `datetime` |
| `run.finalized_at` | End `datetime` (or `None`) |
| `run.metrics` | `MetricsView` for accessing last metric values |

Run parameters tracked via `run["key"] = value` are accessible as:
- `run.hparams.learning_rate` (dot notation, recommended)
- `run["hparams", "learning_rate"]` (tuple subscript, recommended)
- `run["hparams"]["learning_rate"]` (chained subscript, loads full dict into memory)

The dot and tuple notations load only the needed keys and are significantly faster for large parameter trees.

### `metric` Properties

| Property | Description |
|---|---|
| `metric.name` | Sequence name string |
| `metric.context` | Context dictionary |
| `metric.last` | Last tracked value |
| `metric.last_step` | Step number of the last value |
| `metric.first_step` | Step number of the first value |

### Query Examples

```python
# Filter runs by hyperparameter value
"run.hparams.learning_rate > 0.001 and run.hparams.batch_size <= 64"

# Filter metrics by name and context
"metric.name == 'loss' and metric.context.subset == 'train'"

# Combine run and metric filters
"run.experiment == 'resnet' and metric.name in ['loss', 'accuracy']"

# Filter by run creation date
"run.created_at.year == 2024 and run.created_at.month == 3"

# Use metrics last value on the run
"run.metrics['accuracy'].last > 0.9"
```

### Security Restrictions

Queries are executed via `RestrictedPythonQuery` ([aim/storage/query.py](aim/storage/query.py)) which enforces a Python sandbox — arbitrary imports, file access, and certain builtins are blocked. The `syntax_error_check` function ([aim/storage/query.py](aim/storage/query.py)) validates query syntax before execution and is called at the API layer via `checked_query` in [aim/web/api/runs/utils.py:445-462]().

---

## Programmatic Querying via `Repo`

The `Repo` class ([aim/sdk/repo.py](aim/sdk/repo.py)) is the primary entry point for queries.

```python
from aim import Repo

repo = Repo('/path/to/aim/repo')

# Query metrics matching an expression
metrics_collection = repo.query_metrics("metric.name == 'loss'")

# Query runs matching an expression
runs_collection = repo.query_runs("run.hparams.lr > 0.001")
```

Both methods return a `SequenceCollection` subclass that is lazy — no data is read until iteration begins.

---

## `SequenceCollection` Class Hierarchy

**Diagram: SequenceCollection class hierarchy and their construction contexts**

```mermaid
classDiagram
    class SequenceCollection {
        <<abstract>>
        +iter() Iterator~Sequence~
        +iter_runs() Iterator~SequenceCollection~
        +dataframe() DataFrame
        +_item str
    }
    class SingleRunSequenceCollection {
        +run Run
        +seq_cls type
        +query RestrictedPythonQuery
        +runs_proxy_cache dict
        +iter() Iterator~Sequence~
        +iter_runs() raises StopIteration
    }
    class QuerySequenceCollection {
        +repo Repo
        +seq_cls type
        +query str
        +report_mode QueryReportMode
        +runs_proxy_cache dict
        +iter_runs() Iterator~SequenceCollection~
        +iter() Iterator~Sequence~
    }
    class QueryRunSequenceCollection {
        +repo Repo
        +seq_cls type
        +query RestrictedPythonQuery
        +paginated bool
        +offset str
        +report_mode QueryReportMode
        +iter_runs() Iterator~SequenceCollection~
        +iter() Iterator~Sequence~
    }

    SequenceCollection <|-- SingleRunSequenceCollection
    SequenceCollection <|-- QuerySequenceCollection
    SequenceCollection <|-- QueryRunSequenceCollection
    QuerySequenceCollection --> SingleRunSequenceCollection : "creates per-run"
    QueryRunSequenceCollection --> SingleRunSequenceCollection : "creates per-run"
```

Sources: [aim/sdk/sequence_collection.py:1-282]()

| Class | Purpose | `iter_runs()` behavior | `iter()` behavior |
|---|---|---|---|
| `SingleRunSequenceCollection` | Sequences from one specific `Run` | Raises `StopIteration` | Yields sequences from the bound run matching the query |
| `QuerySequenceCollection` | Sequences from all repo runs matching a query | Yields `(SingleRunSequenceCollection, progress)` per run | Flattens all matching sequences across all runs |
| `QueryRunSequenceCollection` | Runs from the repo matching a run-level query | Yields `(SingleRunSequenceCollection, progress)` per matching run | Flattens all sequences from matching runs |

`QuerySequenceCollection` is used when filtering by **sequence properties** (e.g. `metric.name`). `QueryRunSequenceCollection` is used when filtering only at the **run level** (e.g. `run.experiment`).

In the web API, `run_metric_search_api` instantiates `QuerySequenceCollection` ([aim/web/api/runs/views.py:124-131]()) and `run_search_api` instantiates `QueryRunSequenceCollection` ([aim/web/api/runs/views.py:78-86]()).

---

## Query Execution Pipeline

**Diagram: How a query string flows from user input to matched Sequence objects**

```mermaid
flowchart TD
    Q["query string\ne.g. 'metric.name == loss and run.lr > 0.001'"]
    QET["QueryExpressionTransformer\naim/sdk/query_analyzer.py"]
    RPQ_run["RestrictedPythonQuery\nrun-level sub-expression"]
    RPQ_seq["RestrictedPythonQuery\nfull query expression"]
    RUN_ITER["Repo.iter_runs_from_cache()"]
    RV["RunView\naim/sdk/query_utils.py"]
    RUN_CHECK["run-level pre-filter\nrun_query.check(run=run_view)"]
    SRSC["SingleRunSequenceCollection\nper-run collection"]
    SV["SequenceView\naim/sdk/query_utils.py"]
    SEQ_CHECK["sequence-level filter\nquery.check(run=run_view, metric=seq_view)"]
    YIELD["yield Sequence"]

    Q --> QET
    QET --> RPQ_run
    QET --> RPQ_seq
    RUN_ITER --> RV
    RPQ_run --> RUN_CHECK
    RV --> RUN_CHECK
    RUN_CHECK -- "match=True" --> SRSC
    SRSC --> SV
    RPQ_seq --> SEQ_CHECK
    RV --> SEQ_CHECK
    SV --> SEQ_CHECK
    SEQ_CHECK -- "match=True" --> YIELD
    RUN_CHECK -- "match=False" --> RUN_ITER
    SEQ_CHECK -- "match=False" --> SRSC
```

Sources: [aim/sdk/sequence_collection.py:162-214](), [aim/sdk/query_analyzer.py:1-166]()

### Two-Stage Filtering with `QueryExpressionTransformer`

`QueryExpressionTransformer` ([aim/sdk/query_analyzer.py:24-166]()) performs an AST-level transformation of the query expression. It takes a list of variable names to treat as "unknown" (e.g. `["metric"]`) and attempts to extract a sub-expression that contains only terms not depending on those variables.

For the query `"metric.name == 'loss' and run.lr > 0.001"`:
- The transformer removes all sub-expressions referencing `metric`
- It returns `"run.lr > 0.001"` as a run-level pre-filter
- This allows entire runs to be skipped before loading their sequences

In `QuerySequenceCollection.iter_runs()` ([aim/sdk/sequence_collection.py:162-205]()):
```
t = QueryExpressionTransformer(var_names=["metric"])
run_expr, is_transformed = t.transform(self.query)
run_query = RestrictedPythonQuery(run_expr)
```

If `is_transformed` is `True`, the run-level query is checked first. Runs that fail the run-level check are skipped entirely without loading their sequences.

`QueryRunSequenceCollection` does not use this optimization because its query is already run-level only; it applies `RestrictedPythonQuery` directly against each `RunView` ([aim/sdk/sequence_collection.py:271-273]()).

### `RunView`, `SequenceView`, and `MetricsView` Proxies

These classes in [aim/sdk/query_utils.py]() expose a clean property interface over the underlying storage trees for use inside query expressions.

**Diagram: Query proxy classes and their data sources**

```mermaid
graph TD
    RV["RunView\naim/sdk/query_utils.py"]
    MV["MetricsView\naim/sdk/query_utils.py"]
    SV["SequenceView\naim/sdk/query_utils.py"]
    CV["ContextView\naim/sdk/query_utils.py"]
    
    SQLCACHE["DB.caches runs_cache\naim/storage/structured/db.py"]
    META["meta_run_tree\nTreeView over RocksDB"]
    ATTRS["meta_run_attrs_tree\nTreeView over RocksDB"]
    AOP["AimObjectProxy\naim/storage/proxy.py"]

    RV -- "name, experiment, tags..." --> SQLCACHE
    RV -- "metrics property" --> MV
    RV -- "__getitem__" --> ATTRS
    RV -- "finalized_at, end_time" --> META
    ATTRS --> AOP
    MV -- "subtree(traces, ctx_idx, name)" --> META
    META --> AOP
    SV -- "context property" --> CV
    SV -- "__getattr__" --> META
    SV -- "run property" --> RV
```

Sources: [aim/sdk/query_utils.py:1-171]()

`RunView.__getattr__` distinguishes between:
- Structured fields (`name`, `experiment`, `tags`, etc.) → reads from `DB.caches['runs_cache']` (SQLite-backed, cached in memory)
- Arbitrary run parameters (`run.hparams.lr`) → reads from `meta_run_attrs_tree` (RocksDB)
- `metrics` → constructs a `MetricsView`

`AimObjectProxy` provides lazy evaluation: the value is only retrieved from storage when first accessed within the query expression.

### `QueryReportMode`

`QueryReportMode` ([aim/sdk/types.py](aim/sdk/types.py)) controls how progress is reported during iteration:

| Mode | Behavior |
|---|---|
| `PROGRESS_BAR` | Displays a `tqdm` progress bar to stdout |
| `PROGRESS_TUPLE` | `iter_runs()` yields `(collection, (current_run, total_runs))` tuples |

The API layer uses `PROGRESS_TUPLE` so the HTTP streamer can emit progress packets to the browser ([aim/web/api/runs/views.py:83-86](), [aim/web/api/runs/views.py:128-131]()).

---

## Iterating Results

### Iterating by Run

```python
repo = Repo('/path/to/repo')
for run_collection, progress in repo.query_metrics("metric.name == 'loss'").iter_runs():
    for metric in run_collection:
        print(metric.run.name, metric.name)
        steps, (values, epochs, timestamps) = metric.values.sparse_numpy()
```

- `iter_runs()` yields one `SingleRunSequenceCollection` per run that has at least one matching sequence (plus a `progress` tuple if mode is `PROGRESS_TUPLE`).
- Iterating the inner collection yields individual `Sequence` (or `Metric`) objects.

### Iterating All Sequences Flat

```python
for metric in repo.query_metrics("metric.name == 'loss'"):
    print(metric.run.name, metric.values.last())
```

`__iter__` delegates to `iter()`, which flattens the run-level grouping.

### Accessing Run Parameters Inside Iteration

```python
for metric in repo.query_metrics("metric.name == 'loss'"):
    lr = metric.run["hparams", "learning_rate"]
    steps, metric_values = metric.values.sparse_numpy()
```

`metric.run` is the `Run` object (not a `RunView`), so the full `Run` API is available.

---

## Exporting to Pandas DataFrames

`SequenceCollection.dataframe()` ([aim/sdk/sequence_collection.py:29-59]()) converts results into a `pandas.DataFrame`. It is available on any collection and delegates to per-item `dataframe()` methods.

```python
df = repo.query_metrics("metric.name == 'loss'").dataframe()
```

**Parameters:**

| Parameter | Default | Description |
|---|---|---|
| `only_last` | `False` | Include only the last value per sequence |
| `include_run` | `True` | Include run hash column |
| `include_name` | `True` | Include sequence name column |
| `include_context` | `True` | Include context columns |
| `include_props` | `True` | Include run properties (name, experiment, etc.) |
| `include_params` | `True` | Include run tracked parameters |

When `_item == 'run'` (i.e., on a `QueryRunSequenceCollection`), `dataframe()` calls `run.dataframe()` per run. When `_item == 'sequence'`, it calls `metric.dataframe()` per sequence, then concatenates with `pd.concat`.

---

## Syntax Validation

Before executing a query in the API, `syntax_error_check` from [aim/storage/query.py](aim/storage/query.py) is called via `checked_query` ([aim/web/api/runs/utils.py:445-462]()):

```python
def checked_query(q: str):
    query = q.strip()
    try:
        syntax_error_check(query)
    except SyntaxError as se:
        raise HTTPException(status_code=400, detail={
            'message': 'SyntaxError',
            'detail': {'statement': se.text, 'line': se.lineno, 'offset': se.offset}
        })
    return query
```

This provides structured error responses (see `QuerySyntaxErrorOut` in [aim/web/api/runs/pydantic_models.py:162-169]()) that the UI can display inline in the search box.

---

## Full Query Path: SDK Call to Storage Read

**Diagram: End-to-end flow from Repo.query_metrics() call to data access**

```mermaid
sequenceDiagram
    participant U as "User Code"
    participant R as "Repo"
    participant QSC as "QuerySequenceCollection"
    participant QET as "QueryExpressionTransformer"
    participant RPQ as "RestrictedPythonQuery"
    participant RV as "RunView"
    participant SV as "SequenceView"
    participant DB as "SQLite DB.caches"
    participant RDB as "RocksDB TreeView"

    U->>R: "query_metrics(query_str)"
    R->>QSC: "QuerySequenceCollection(repo, Metric, query)"
    U->>QSC: "iter_runs()"
    QSC->>QET: "transform(query) → run_expr"
    QSC->>RPQ: "RestrictedPythonQuery(run_expr)"
    loop "for each run in iter_runs_from_cache()"
        QSC->>RV: "RunView(run, proxy_cache)"
        QSC->>RPQ: "check(run=run_view)"
        RPQ->>RV: "access run.property"
        RV->>DB: "caches[runs_cache][hash]"
        DB-->>RV: "name, experiment, tags"
        RV->>RDB: "meta_run_attrs_tree.collect(key)"
        RDB-->>RV: "hparam value"
        RPQ-->>QSC: "True / False"
        QSC-->>U: "yield SingleRunSequenceCollection, progress"
    end
    U->>QSC: "iter() on SingleRunSequenceCollection"
    loop "for each sequence in run"
        QSC->>SV: "SequenceView(name, ctx, run_view)"
        QSC->>RPQ: "check(run=run_view, metric=seq_view)"
        RPQ->>SV: "access metric.name, metric.context"
        SV->>RDB: "meta_run_tree.subtree(traces, ctx_idx, name)"
        RPQ-->>QSC: "True / False"
        QSC-->>U: "yield Sequence (Metric object)"
    end
```

Sources: [aim/sdk/sequence_collection.py:130-214](), [aim/sdk/query_utils.py:19-171](), [aim/sdk/query_analyzer.py:24-36]()

---

# Page: UI System

# UI System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aim/web/ui/src/components/CustomTable/Table.scss](aim/web/ui/src/components/CustomTable/Table.scss)
- [aim/web/ui/src/components/CustomTable/Table.tsx](aim/web/ui/src/components/CustomTable/Table.tsx)
- [aim/web/ui/src/components/CustomTable/TableColumn.tsx](aim/web/ui/src/components/CustomTable/TableColumn.tsx)
- [aim/web/ui/src/components/Table/Table.tsx](aim/web/ui/src/components/Table/Table.tsx)
- [aim/web/ui/src/config/table/tableConfigs.ts](aim/web/ui/src/config/table/tableConfigs.ts)
- [aim/web/ui/src/pages/ImagesExplore/ImagesExplore.tsx](aim/web/ui/src/pages/ImagesExplore/ImagesExplore.tsx)
- [aim/web/ui/src/pages/ImagesExplore/components/ImagesExploreTableGrid/ImagesExploreTableGrid.tsx](aim/web/ui/src/pages/ImagesExplore/components/ImagesExploreTableGrid/ImagesExploreTableGrid.tsx)
- [aim/web/ui/src/pages/Metrics/Metrics.tsx](aim/web/ui/src/pages/Metrics/Metrics.tsx)
- [aim/web/ui/src/pages/Metrics/MetricsContainer.tsx](aim/web/ui/src/pages/Metrics/MetricsContainer.tsx)
- [aim/web/ui/src/pages/Metrics/components/MetricsTableGrid/MetricsTableGrid.tsx](aim/web/ui/src/pages/Metrics/components/MetricsTableGrid/MetricsTableGrid.tsx)
- [aim/web/ui/src/pages/Params/Params.tsx](aim/web/ui/src/pages/Params/Params.tsx)
- [aim/web/ui/src/pages/Params/ParamsContainer.tsx](aim/web/ui/src/pages/Params/ParamsContainer.tsx)
- [aim/web/ui/src/pages/Params/components/ParamsTableGrid/ParamsTableGrid.tsx](aim/web/ui/src/pages/Params/components/ParamsTableGrid/ParamsTableGrid.tsx)
- [aim/web/ui/src/pages/Runs/Runs.tsx](aim/web/ui/src/pages/Runs/Runs.tsx)
- [aim/web/ui/src/pages/Runs/RunsContainer.tsx](aim/web/ui/src/pages/Runs/RunsContainer.tsx)
- [aim/web/ui/src/pages/Runs/RunsTable.tsx](aim/web/ui/src/pages/Runs/RunsTable.tsx)
- [aim/web/ui/src/pages/Runs/components/RunsTableGrid/RunsTableGrid.tsx](aim/web/ui/src/pages/Runs/components/RunsTableGrid/RunsTableGrid.tsx)
- [aim/web/ui/src/pages/Scatters/Scatters.tsx](aim/web/ui/src/pages/Scatters/Scatters.tsx)
- [aim/web/ui/src/pages/Scatters/ScattersContainer.tsx](aim/web/ui/src/pages/Scatters/ScattersContainer.tsx)
- [aim/web/ui/src/services/models/explorer/createAppModel.ts](aim/web/ui/src/services/models/explorer/createAppModel.ts)
- [aim/web/ui/src/services/models/imagesExplore/imagesExploreAppModel.ts](aim/web/ui/src/services/models/imagesExplore/imagesExploreAppModel.ts)
- [aim/web/ui/src/types/components/Table/Table.d.ts](aim/web/ui/src/types/components/Table/Table.d.ts)
- [aim/web/ui/src/types/pages/metrics/Metrics.d.ts](aim/web/ui/src/types/pages/metrics/Metrics.d.ts)
- [aim/web/ui/src/types/pages/params/Params.d.ts](aim/web/ui/src/types/pages/params/Params.d.ts)
- [aim/web/ui/src/types/pages/runs/Runs.d.ts](aim/web/ui/src/types/pages/runs/Runs.d.ts)
- [aim/web/ui/src/types/pages/scatters/Scatters.d.ts](aim/web/ui/src/types/pages/scatters/Scatters.d.ts)

</details>



The UI System in Aim is the web-based interface that allows users to visualize, explore, and analyze machine learning experiments. Built with React, it provides specialized explorers for different data types, visualization components, and detailed run views.

This page covers the architecture, components, and data flow of the UI system. For information about the SDK used to track experiments, see [SDK](#3).

## Architecture Overview

The UI system follows a component-based architecture with clear separation between data models and visual components. It uses React for rendering, D3.js for visualizations, and custom app models for state management.

```mermaid
graph TB
    subgraph "UI Components"
        UI["Aim UI"]
        BaseExplorer["BaseExplorer"]
        RunDetail["Run Detail Page"]
        
        UI --> BaseExplorer
        UI --> RunDetail
        
        BaseExplorer --> MetricsExplorer["Metrics Explorer"]
        BaseExplorer --> ImagesExplorer["Images Explorer"]
        BaseExplorer --> ParamsExplorer["Params Explorer"]
        BaseExplorer --> ScattersExplorer["Scatters Explorer"]
        BaseExplorer --> RunsExplorer["Runs Explorer"]
    end
    
    subgraph "Visualization Components"
        MetricsExplorer --> LineChart["LineChart"]
        ScattersExplorer --> ScatterPlot["ScatterPlot"]
        ParamsExplorer --> HighPlot["HighPlot"]
        ImagesExplorer --> MediaPanel["MediaPanel"]
        
        LineChart & ScatterPlot & HighPlot --> D3["D3.js Utils"]
    end
    
    subgraph "Data Models"
        AppModelFactory["createAppModel"]
        
        MetricModel["metricAppModel"]
        ParamsModel["paramsAppModel"]
        RunDetailModel["runDetailAppModel"]
        ImagesModel["imagesExploreAppModel"]
        RunsModel["runsAppModel"]
        
        AppModelFactory --> MetricModel & ParamsModel & ImagesModel & RunsModel
        
        MetricsExplorer --> MetricModel
        ParamsExplorer --> ParamsModel
        RunDetail --> RunDetailModel
        ImagesExplorer --> ImagesModel
        RunsExplorer --> RunsModel
    end
    
    subgraph "API & Backend Services"
        API["Web API Services"]
        Backend["Aim Backend"]
        
        MetricModel & ParamsModel & ImagesModel & RunsModel & RunDetailModel --> API
        API --> Backend
    end
```

Sources:
- [aim/web/ui/src/services/models/explorer/createAppModel.ts]()
- [aim/web/ui/package.json]()

## App Model Factory Pattern

At the core of the UI architecture is the app model factory pattern, which creates specialized data models for each explorer type. This is implemented through the `createAppModel` function:

```mermaid
flowchart TD
    subgraph "App Model Factory"
        createAppModel["createAppModel(appConfig)"]
        getConfig["getConfig()"]
        getMethods["getAppModelMethods()"]
        
        createAppModel --> getConfig
        createAppModel --> getMethods
        
        getMethods --> RunsMethods["getRunsAppModelMethods()"]
        getMethods --> MetricsMethods["getMetricsAppModelMethods()"]
        
        RunsMethods --> ParamsMethods["getParamsModelMethods()"]
        RunsMethods --> RunsMeth["getRunsModelMethods()"]
        RunsMethods --> ScattersMethods["getScattersModelMethods()"]
    end
    
    createAppModel --> AppModels["App Model Instance"]
```

The `createAppModel` function (defined in [aim/web/ui/src/services/models/explorer/createAppModel.ts:18-54]()) takes an app configuration object and returns a model with methods specific to the app type. It consists of two key parts:

1. Initializing the model with a base configuration
2. Adding specialized methods based on app type and data type

This pattern allows for code reuse across different explorers while providing specialized functionality for each.

Sources:
- [aim/web/ui/src/services/models/explorer/createAppModel.ts]()

## Explorer Components

Explorer components are specialized interfaces for exploring different types of data. Each explorer page follows a similar structure:

```mermaid
flowchart TD
    subgraph "Explorer Page Structure"
        ExplorerPage["Explorer Page"]
        AppBar["App Bar"]
        SelectForm["Select Form"]
        Controls["Controls"]
        Grouping["Grouping"]
        Table["Table Component"]
        VisualizationPanel["Visualization Panel"]
        
        ExplorerPage --> AppBar
        ExplorerPage --> SelectForm
        ExplorerPage --> Controls
        ExplorerPage --> Grouping
        ExplorerPage --> Table
        ExplorerPage --> VisualizationPanel
        
        Table --> TableColumns["Table Columns"]
        Table --> TableRows["Table Rows"]
        
        VisualizationPanel --> SpecificVis["Specific Visualization"]
    end
```

### Metrics Explorer

The Metrics Explorer ([aim/web/ui/src/pages/Metrics/Metrics.tsx]()) visualizes metric values over time using line charts. It allows users to:

- Filter metrics using a query language
- Group metrics by various attributes
- Customize chart appearance
- Export data to various formats

### Images Explorer

The Images Explorer ([aim/web/ui/src/pages/ImagesExplore/ImagesExplore.tsx]()) displays images tracked during experiments. It provides:

- Media panel for viewing images
- Controls for adjusting image size and rendering
- Range selection for filtering by step or index

### Params Explorer

The Params Explorer ([aim/web/ui/src/pages/Params/Params.tsx]()) visualizes hyperparameters and their relationships, allowing users to understand how parameter choices affect results.

### Scatters Explorer

The Scatters Explorer visualizes correlations between metrics or parameters using scatter plots.

### Runs Explorer

The Runs Explorer ([aim/web/ui/src/pages/Runs/Runs.tsx]()) provides a high-level view of all experiments, with filtering and sorting capabilities.

Sources:
- [aim/web/ui/src/pages/Metrics/Metrics.tsx]()
- [aim/web/ui/src/pages/ImagesExplore/ImagesExplore.tsx]()
- [aim/web/ui/src/pages/Params/Params.tsx]()
- [aim/web/ui/src/pages/Runs/Runs.tsx]()

## Table System

The table system is a core component used across all explorers for displaying tabular data. It's implemented through several key components:

```mermaid
flowchart TD
    subgraph "Table System"
        Table["Table Component"]
        CustomTable["CustomTable"]
        TableColumn["TableColumn"]
        
        Table --> CustomTable
        CustomTable --> TableColumn
        
        Table --> AutoResizer["AutoResizer"]
        Table --> BaseTable["BaseTable"]
        Table --> ArchiveModal["ArchiveModal"]
        Table --> DeleteModal["DeleteModal"]
    end
```

The table system supports:
- Column customization (hide/show, resize, reorder)
- Row selection and highlighting
- Row grouping
- Sorting and filtering
- Pagination through virtualization

Table configurations for different explorers are defined in [aim/web/ui/src/config/table/tableConfigs.ts:40-107](), which specifies default settings like:
- Column visibility
- Row height
- Resize mode
- Sort fields
- Non-hidable columns

Sources:
- [aim/web/ui/src/components/Table/Table.tsx]()
- [aim/web/ui/src/components/CustomTable/Table.tsx]()
- [aim/web/ui/src/components/CustomTable/TableColumn.tsx]()
- [aim/web/ui/src/config/table/tableConfigs.ts]()

## Visualization Components

The UI includes specialized visualization components for different types of data:

1. **LineChart**: For visualizing metrics over time
2. **ScatterPlot**: For visualizing correlations between metrics
3. **HighPlot**: For visualizing parameter distributions 
4. **MediaPanel**: For displaying images, audio, and text

These components are built on top of D3.js and provide interactive features like zooming, panning, and tooltips.

## Data Flow

Data flows through the UI system through a series of steps:

```mermaid
sequenceDiagram
    participant User
    participant ExplorerPage as Explorer Page
    participant AppModel as App Model
    participant APIService as API Service
    participant Backend as Aim Backend
    
    User->>ExplorerPage: Interacts with UI
    ExplorerPage->>AppModel: Calls model method
    AppModel->>APIService: Makes API request
    APIService->>Backend: Sends request
    Backend->>APIService: Returns data
    APIService->>AppModel: Processes response
    AppModel->>ExplorerPage: Updates state
    ExplorerPage->>User: Renders UI
```

Let's examine the data flow in the Images Explorer as an example:

1. When a user inputs a query and clicks "Apply", the `handleSearch` function is called
2. This function calls `imagesExploreAppModel.getImagesData(true)`
3. The model makes an API request through `imagesExploreService.getImagesExploreData()`
4. The response is processed by `setModelData()` which:
   - Processes the raw data into a usable format
   - Updates the model state with the processed data
   - Updates the UI with the new state

A key pattern in the data flow is the use of request references that allow for request cancellation, as seen in [aim/web/ui/src/services/models/imagesExplore/imagesExploreAppModel.ts:290-295]().

Sources:
- [aim/web/ui/src/services/models/imagesExplore/imagesExploreAppModel.ts]()
- [aim/web/ui/src/pages/ImagesExplore/ImagesExplore.tsx]()

## Table Column Definitions

Each explorer defines its own table columns based on the data it displays. For example, the Metrics Explorer table columns are defined in [aim/web/ui/src/pages/Metrics/components/MetricsTableGrid/MetricsTableGrid.tsx:39-383]().

The column definitions include:
- Key identifier
- Content render function
- Header text
- Pinning behavior
- Sorting behavior
- Grouping options

These column definitions control how data is displayed and interacted with in the table component.

Sources:
- [aim/web/ui/src/pages/Metrics/components/MetricsTableGrid/MetricsTableGrid.tsx]()
- [aim/web/ui/src/pages/Params/components/ParamsTableGrid/ParamsTableGrid.tsx]()
- [aim/web/ui/src/pages/ImagesExplore/components/ImagesExploreTableGrid/ImagesExploreTableGrid.tsx]()
- [aim/web/ui/src/pages/Runs/components/RunsTableGrid/RunsTableGrid.tsx]()

## Run Types and Interfaces

The UI components interact with structured run data defined through TypeScript interfaces. The core run interface is defined in [aim/web/ui/src/types/services/models/metrics/runModel.d.ts:3-18]() and includes:

- Parameters
- Properties (experiment, name, creation time, etc.)
- Traces (metrics data)
- Hash identifier

These interfaces ensure type safety across the UI components and provide a consistent data structure.

## Integration with Backend

The UI communicates with the Aim backend through API services defined for each explorer:
- `metricsExploreService`: For Metrics Explorer
- `imagesExploreService`: For Images Explorer
- `paramsExploreService`: For Params Explorer
- `runsService`: For Runs Explorer

These services make HTTP requests to the backend and process the responses.

## Conclusion

The Aim UI System provides a comprehensive set of visual tools for exploring and analyzing machine learning experiments. Its component-based architecture, with clear separation between data models and visual components, enables a flexible and powerful user experience.

The use of the app model factory pattern allows for specialized functionality for each explorer while reusing common code, and the table system provides consistent data visualization across all parts of the application.

---

# Page: Explorer Architecture

# Explorer Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aim/web/ui/src/components/CustomTable/Table.scss](aim/web/ui/src/components/CustomTable/Table.scss)
- [aim/web/ui/src/components/CustomTable/Table.tsx](aim/web/ui/src/components/CustomTable/Table.tsx)
- [aim/web/ui/src/components/CustomTable/TableColumn.tsx](aim/web/ui/src/components/CustomTable/TableColumn.tsx)
- [aim/web/ui/src/components/GroupingPopover/GroupingPopover.scss](aim/web/ui/src/components/GroupingPopover/GroupingPopover.scss)
- [aim/web/ui/src/components/GroupingPopover/GroupingPopover.tsx](aim/web/ui/src/components/GroupingPopover/GroupingPopover.tsx)
- [aim/web/ui/src/components/Table/Table.tsx](aim/web/ui/src/components/Table/Table.tsx)
- [aim/web/ui/src/components/TooltipContentPopover/TooltipContentPopover.tsx](aim/web/ui/src/components/TooltipContentPopover/TooltipContentPopover.tsx)
- [aim/web/ui/src/config/table/tableConfigs.ts](aim/web/ui/src/config/table/tableConfigs.ts)
- [aim/web/ui/src/modules/BaseExplorer/components/Grouping/GroupingPopover/GroupingPopover.scss](aim/web/ui/src/modules/BaseExplorer/components/Grouping/GroupingPopover/GroupingPopover.scss)
- [aim/web/ui/src/modules/BaseExplorer/components/Grouping/GroupingPopover/GroupingPopover.tsx](aim/web/ui/src/modules/BaseExplorer/components/Grouping/GroupingPopover/GroupingPopover.tsx)
- [aim/web/ui/src/modules/BaseExplorer/components/QueryForm/QueryForm.tsx](aim/web/ui/src/modules/BaseExplorer/components/QueryForm/QueryForm.tsx)
- [aim/web/ui/src/modules/BaseExplorer/index.tsx](aim/web/ui/src/modules/BaseExplorer/index.tsx)
- [aim/web/ui/src/modules/BaseExplorer/types.ts](aim/web/ui/src/modules/BaseExplorer/types.ts)
- [aim/web/ui/src/pages/ImagesExplore/ImagesExplore.tsx](aim/web/ui/src/pages/ImagesExplore/ImagesExplore.tsx)
- [aim/web/ui/src/pages/ImagesExplore/components/ImagesExploreTableGrid/ImagesExploreTableGrid.tsx](aim/web/ui/src/pages/ImagesExplore/components/ImagesExploreTableGrid/ImagesExploreTableGrid.tsx)
- [aim/web/ui/src/pages/Metrics/Metrics.tsx](aim/web/ui/src/pages/Metrics/Metrics.tsx)
- [aim/web/ui/src/pages/Metrics/MetricsContainer.tsx](aim/web/ui/src/pages/Metrics/MetricsContainer.tsx)
- [aim/web/ui/src/pages/Metrics/components/MetricsTableGrid/MetricsTableGrid.tsx](aim/web/ui/src/pages/Metrics/components/MetricsTableGrid/MetricsTableGrid.tsx)
- [aim/web/ui/src/pages/Metrics/components/Table/SortPopover/SortPopover.tsx](aim/web/ui/src/pages/Metrics/components/Table/SortPopover/SortPopover.tsx)
- [aim/web/ui/src/pages/Params/Params.tsx](aim/web/ui/src/pages/Params/Params.tsx)
- [aim/web/ui/src/pages/Params/ParamsContainer.tsx](aim/web/ui/src/pages/Params/ParamsContainer.tsx)
- [aim/web/ui/src/pages/Params/components/ParamsTableGrid/ParamsTableGrid.tsx](aim/web/ui/src/pages/Params/components/ParamsTableGrid/ParamsTableGrid.tsx)
- [aim/web/ui/src/pages/Runs/Runs.tsx](aim/web/ui/src/pages/Runs/Runs.tsx)
- [aim/web/ui/src/pages/Runs/RunsContainer.tsx](aim/web/ui/src/pages/Runs/RunsContainer.tsx)
- [aim/web/ui/src/pages/Runs/RunsTable.tsx](aim/web/ui/src/pages/Runs/RunsTable.tsx)
- [aim/web/ui/src/pages/Runs/components/RunsTableGrid/RunsTableGrid.tsx](aim/web/ui/src/pages/Runs/components/RunsTableGrid/RunsTableGrid.tsx)
- [aim/web/ui/src/pages/Scatters/Scatters.tsx](aim/web/ui/src/pages/Scatters/Scatters.tsx)
- [aim/web/ui/src/pages/Scatters/ScattersContainer.tsx](aim/web/ui/src/pages/Scatters/ScattersContainer.tsx)
- [aim/web/ui/src/services/models/explorer/createAppModel.ts](aim/web/ui/src/services/models/explorer/createAppModel.ts)
- [aim/web/ui/src/services/models/imagesExplore/imagesExploreAppModel.ts](aim/web/ui/src/services/models/imagesExplore/imagesExploreAppModel.ts)
- [aim/web/ui/src/services/models/metrics/metricsAppModel.ts](aim/web/ui/src/services/models/metrics/metricsAppModel.ts)
- [aim/web/ui/src/services/models/params/paramsAppModel.ts](aim/web/ui/src/services/models/params/paramsAppModel.ts)
- [aim/web/ui/src/services/models/runs/runsAppModel.ts](aim/web/ui/src/services/models/runs/runsAppModel.ts)
- [aim/web/ui/src/types/components/Table/Table.d.ts](aim/web/ui/src/types/components/Table/Table.d.ts)
- [aim/web/ui/src/types/core/AimObjects/CustomObject.d.ts](aim/web/ui/src/types/core/AimObjects/CustomObject.d.ts)
- [aim/web/ui/src/types/core/shared/index.d.ts](aim/web/ui/src/types/core/shared/index.d.ts)
- [aim/web/ui/src/types/pages/metrics/Metrics.d.ts](aim/web/ui/src/types/pages/metrics/Metrics.d.ts)
- [aim/web/ui/src/types/pages/params/Params.d.ts](aim/web/ui/src/types/pages/params/Params.d.ts)
- [aim/web/ui/src/types/pages/runs/Runs.d.ts](aim/web/ui/src/types/pages/runs/Runs.d.ts)
- [aim/web/ui/src/types/pages/scatters/Scatters.d.ts](aim/web/ui/src/types/pages/scatters/Scatters.d.ts)
- [aim/web/ui/src/types/services/models/explorer/createAppModel.d.ts](aim/web/ui/src/types/services/models/explorer/createAppModel.d.ts)
- [aim/web/ui/src/types/services/models/metrics/metricsAppModel.d.ts](aim/web/ui/src/types/services/models/metrics/metricsAppModel.d.ts)
- [aim/web/ui/src/types/services/models/params/paramsAppModel.d.ts](aim/web/ui/src/types/services/models/params/paramsAppModel.d.ts)

</details>



The Aim UI contains two distinct Explorer patterns that coexist in the codebase. Understanding which pattern applies to a given explorer is the starting point for navigating the code.

| Pattern | Module | Applies To |
|---|---|---|
| `createAppModel` factory | `services/models/explorer/` | Metrics, Params, Runs, Scatters explorers |
| `createExplorer` / `BaseExplorer` | `modules/BaseExplorer/` | Newer explorers using the engine pipeline |
| Standalone model | `services/models/imagesExplore/` | Images Explorer |

Both patterns share a **container → model → presentational** component split. Container components subscribe to a model's state via the `useModel` hook and pass data and callbacks as props to stateless presentational components.

**Diagram: Two Explorer Patterns and Their Files**

```mermaid
flowchart TD
    subgraph "Pattern1[Older Pattern: createAppModel]"
        createAppModel["createAppModel()\nservices/models/explorer/createAppModel.ts"]
        metricAppModel["metricAppModel\nservices/models/metrics/metricsAppModel.ts"]
        paramsAppModel["paramsAppModel\nservices/models/params/paramsAppModel.ts"]
        runsAppModel["runsAppModel\nservices/models/runs/runsAppModel.ts"]
        scattersAppModel["scattersAppModel\nservices/models/scatters/scattersAppModel.ts"]
        imagesModel["imagesExploreAppModel\nservices/models/imagesExplore/imagesExploreAppModel.ts\n(standalone, not via factory)"]
    end
    subgraph "Pattern2[Newer Pattern: BaseExplorer]"
        createExplorer["createExplorer()\nmodules/BaseExplorer/index.tsx"]
        ExplorerRenderer["ExplorerRenderer"]
        createEngine["createEngine()\nmodules/core/engine/explorer-engine"]
    end

    createAppModel --> metricAppModel
    createAppModel --> paramsAppModel
    createAppModel --> runsAppModel
    createAppModel --> scattersAppModel

    createExplorer --> ExplorerRenderer
    ExplorerRenderer --> createEngine
```

Sources:
- [aim/web/ui/src/modules/BaseExplorer/index.tsx]()
- [aim/web/ui/src/services/models/explorer/createAppModel.ts]()
- [aim/web/ui/src/services/models/imagesExplore/imagesExploreAppModel.ts]()
- [aim/web/ui/src/services/models/metrics/metricsAppModel.ts]()
- [aim/web/ui/src/services/models/params/paramsAppModel.ts]()
- [aim/web/ui/src/services/models/runs/runsAppModel.ts]()

## Pattern 1: `createAppModel` Factory

`createAppModel` at [aim/web/ui/src/services/models/explorer/createAppModel.ts:18-54]() is a factory function that accepts an `IAppInitialConfig` (with `appName` and `dataType` fields) and returns a composed model object. Internally it:

1. Calls `initializeAppModel(appConfig)` to create the base `model` state object and a `getConfig()` function.
2. Dispatches to one of four method sets based on `dataType` and `appName`:

**Diagram: `createAppModel` dispatch logic**

```mermaid
flowchart TD
    createAppModel["createAppModel(appConfig)"]
    initializeAppModel["initializeAppModel(appConfig)\nservices/models/explorer/config"]
    getAppModelMethods["getAppModelMethods()"]
    checkDataType{"appConfig.dataType"}
    metricsPath["getMetricsAppModelMethods()\nservices/models/explorer/metricsModelMethods"]
    checkAppName{"appConfig.appName"}
    paramsPath["getParamsModelMethods()\nservices/models/explorer/paramsModelMethods"]
    runsPath["getRunsModelMethods()\nservices/models/explorer/runsModelMethods"]
    scattersPath["getScattersModelMethods()\nservices/models/explorer/scattersModelMethods"]
    result["return { ...model, ...methods }"]

    createAppModel --> initializeAppModel
    createAppModel --> getAppModelMethods
    getAppModelMethods --> checkDataType
    checkDataType -->|"AppDataTypeEnum.METRICS"| metricsPath
    checkDataType -->|"AppDataTypeEnum.RUNS"| checkAppName
    checkAppName -->|"AppNameEnum.PARAMS"| paramsPath
    checkAppName -->|"AppNameEnum.RUNS"| runsPath
    checkAppName -->|"AppNameEnum.SCATTERS"| scattersPath
    initializeAppModel --> result
    metricsPath --> result
    paramsPath --> result
    runsPath --> result
    scattersPath --> result
```

The three concrete models created via this factory are:

```
// metricsAppModel.ts
const metricAppModel = createAppModel(appInitialConfig.METRICS);

// paramsAppModel.ts
const paramsAppModel = createAppModel(appInitialConfig.PARAMS);

// runsAppModel.ts
const runsAppModel = createAppModel(appInitialConfig.RUNS);
```

The **Images Explorer** uses a separate standalone model (`imagesExploreAppModel`) defined in [aim/web/ui/src/services/models/imagesExplore/imagesExploreAppModel.ts]() and does **not** go through `createAppModel`. It has an equivalent but independently maintained set of functions (`initialize`, `getImagesData`, `setModelData`, `updateModelData`, etc.).

Sources:
- [aim/web/ui/src/services/models/explorer/createAppModel.ts:18-54]()
- [aim/web/ui/src/services/models/metrics/metricsAppModel.ts]()
- [aim/web/ui/src/services/models/params/paramsAppModel.ts]()
- [aim/web/ui/src/services/models/runs/runsAppModel.ts]()
- [aim/web/ui/src/services/models/imagesExplore/imagesExploreAppModel.ts:99-225]()

### Container-Model-Presentational Split

Explorers built on `createAppModel` follow a three-layer structure:

| Layer | Example Files | Responsibility |
|---|---|---|
| **Container** | `MetricsContainer.tsx`, `ParamsContainer.tsx`, `RunsContainer.tsx`, `ScattersContainer.tsx` | Lifecycle management, model subscription, DOM refs |
| **Model** | `metricAppModel`, `paramsAppModel`, `runsAppModel` | State, API calls, data processing |
| **Presentational** | `Metrics.tsx`, `Params.tsx`, `Runs.tsx`, `Scatters.tsx` | Pure rendering from props |

The `ImagesExplore.tsx` file combines the container and presentational roles in one component because it predates the consistent container split.

**Diagram: Container initializes model, subscribes to state, and renders presentational component**

```mermaid
sequenceDiagram
    participant Router as "React Router"
    participant Container as "MetricsContainer\n(MetricsContainer.tsx)"
    participant Model as "metricAppModel\n(metricsAppModel.ts)"
    participant API as "FastAPI /search/metric/"
    participant UI as "Metrics\n(Metrics.tsx)"

    Router->>Container: "mount, route.params.appId"
    Container->>Model: "initialize(appId)"
    Container->>Model: "getAppConfigData(appId) or setDefaultAppConfigData()"
    Model->>API: "HTTP streaming request"
    API-->>Model: "streamed run/metric data"
    Model->>Model: "processData(), setModelData()"
    Model-->>Container: "state update via useModel() hook"
    Container->>UI: "spread metricsData + model methods as props"
    UI-->>Router: "render chart + table"
    Router->>Container: "unmount"
    Container->>Model: "destroy(), abort requests"
```

Inside the container, the `useModel` hook subscribes to all state changes from the model:

```
const metricsData = useModel<Partial<IMetricAppModelState>>(metricAppModel);
```

All model methods are passed directly as props to the presentational component:

```
<Metrics
  {...metricsData}
  onMetricsSelectChange={metricAppModel.onMetricsSelectChange}
  onGroupingSelectChange={metricAppModel.onGroupingSelectChange}
  ...
/>
```

Sources:
- [aim/web/ui/src/pages/Metrics/MetricsContainer.tsx:24-170]()
- [aim/web/ui/src/pages/Params/ParamsContainer.tsx]()
- [aim/web/ui/src/pages/Runs/RunsContainer.tsx]()
- [aim/web/ui/src/pages/Scatters/ScattersContainer.tsx]()
- [aim/web/ui/src/pages/ImagesExplore/ImagesExplore.tsx:52-217]()

### Model Lifecycle

All `createAppModel`-based models follow the same lifecycle:

1. **`initialize(appId)`** — calls `model.init()`, sets initial refs and state, fetches project params for autocomplete suggestions.
2. **`getAppConfigData(appId)` / `setDefaultAppConfigData()`** — restores config from a saved bookmark or from URL parameters and localStorage.
3. **Data fetch** — e.g. `getMetricsData()`, `getRunsData()` — issues a streaming HTTP request, processes the response, calls `setModelData()` which updates `model.setState(...)`.
4. **`destroy()`** — called on component unmount; aborts in-flight requests and releases the model.

The `imagesExploreAppModel` uses equivalent functions: `initialize` at [aim/web/ui/src/services/models/imagesExplore/imagesExploreAppModel.ts:191-225](), `getImagesData` at [aim/web/ui/src/services/models/imagesExplore/imagesExploreAppModel.ts:341-462](), and `setModelData` at [aim/web/ui/src/services/models/imagesExplore/imagesExploreAppModel.ts:613-748]().

Sources:
- [aim/web/ui/src/services/models/imagesExplore/imagesExploreAppModel.ts:191-226]()
- [aim/web/ui/src/pages/Metrics/MetricsContainer.tsx:53-113]()
- [aim/web/ui/src/pages/ImagesExplore/ImagesExplore.tsx:160-217]()

## Pattern 2: `BaseExplorer` / `createExplorer`

The newer `BaseExplorer` module in `aim/web/ui/src/modules/BaseExplorer/` provides a configuration-driven approach. It decouples the explorer from the model details by introducing an **engine** abstraction.

**Diagram: `createExplorer` and engine creation**

```mermaid
flowchart TD
    createExplorer["createExplorer(rootContainer)\nmodules/BaseExplorer/index.tsx"]
    ExplorerRenderer["ExplorerRenderer\n_rendererImpl(configuration, devtool)"]
    getDefaultHydration["getDefaultHydration()\nmodules/BaseExplorer/getDefaultHydration"]
    mergeHydration["merge configuration\nwith defaultHydration"]
    createEngine["createEngine(hydration, basePath, engineName, devtool)\nmodules/core/engine/explorer-engine"]
    EngineNew["EngineNew instance\n(data pipeline + store)"]
    Container["rootContainer component\nreceives configuration + engineInstance"]

    createExplorer --> ExplorerRenderer
    ExplorerRenderer --> getDefaultHydration
    ExplorerRenderer --> mergeHydration
    mergeHydration --> createEngine
    createEngine --> EngineNew
    EngineNew --> Container
    getDefaultHydration --> mergeHydration
```

The `createExplorer` function [aim/web/ui/src/modules/BaseExplorer/index.tsx:27-99]() accepts a `rootContainer` React component and returns an `ExplorerRenderer`. When called with an `ExplorerConfiguration`, the renderer:

1. Calls `getDefaultHydration()` to get fallback values for any unspecified parts of the configuration.
2. Merges the caller's configuration with defaults (components, visualizations, groupings, states).
3. Calls `createEngine(hydration, basePath, engineName, devtool)` to instantiate the data pipeline engine.
4. Returns a zero-argument React component that renders `rootContainer` with `configuration` and `engineInstance` props.

The default export of `modules/BaseExplorer/index.tsx` is `renderer = createExplorer(Explorer)`, which is the pre-built renderer using the `Explorer` component as the root.

### `ExplorerConfiguration` Fields

| Field | Type | Purpose |
|---|---|---|
| `name` | `string` | Human-readable name; also derives `basePath` |
| `basePath` | `string` | URL base path for the explorer |
| `components.groupingContainer` | React component | Renders grouping controls |
| `components.queryForm` | React component | Renders query input |
| `visualizations` | `VisualizationsConfig` | Per-visualization box component, controls, stacking |
| `groupings` | `GroupingConfigs` | Available grouping types |
| `states` | `CustomStates` | Additional Zustand store slices |
| `enablePipelineCache` | `boolean` | Whether to cache pipeline results |

Sources:
- [aim/web/ui/src/modules/BaseExplorer/index.tsx:27-103]()
- [aim/web/ui/src/modules/BaseExplorer/types.ts:14-96]()

## Explorer UI Architecture

Each explorer in the `createAppModel` pattern renders the same four-zone layout. The presentational component (`Metrics.tsx`, `Params.tsx`, etc.) composes these zones from shared components.

**Diagram: Presentational component structure (Metrics Explorer example)**

```mermaid
flowchart TD
    MetricsContainer["MetricsContainer\npages/Metrics/MetricsContainer.tsx"]
    MetricsComp["Metrics\npages/Metrics/Metrics.tsx"]
    MetricsBar["MetricsBar\n(app bar + bookmark)"]
    SelectForm["SelectForm\npages/Metrics/components/SelectForm/"]
    Grouping["Grouping\ncomponents/Grouping/Grouping.tsx"]
    ChartPanel["ChartPanel\ncomponents/ChartPanel/ChartPanel.tsx"]
    ResizePanel["ResizePanel\ncomponents/ResizePanel/"]
    Table["Table\ncomponents/Table/Table.tsx"]
    Controls["Controls\npages/Metrics/components/Controls/"]

    MetricsContainer --> MetricsComp
    MetricsComp --> MetricsBar
    MetricsComp --> SelectForm
    MetricsComp --> Grouping
    MetricsComp --> ChartPanel
    ChartPanel --> Controls
    MetricsComp --> ResizePanel
    MetricsComp --> Table
```

Sources:
- [aim/web/ui/src/pages/Metrics/Metrics.tsx:81-380]()
- [aim/web/ui/src/pages/ImagesExplore/ImagesExplore.tsx:219-401]()
- [aim/web/ui/src/pages/Params/Params.tsx:136-240]()

### Common UI Components

#### SelectForm
Each explorer has a per-explorer `SelectForm` component under its own `components/SelectForm/` subdirectory. It handles:
- Metric/image/param multi-select (populated from project params via API)
- Run filter query input (regular and advanced modes)
- Copy-query-to-clipboard

#### Grouping Controls
`components/Grouping/Grouping.tsx` renders a row of grouping popovers. Each popover is defined in `config/grouping/GroupingPopovers` and uses `GroupingPopover` at [aim/web/ui/src/components/GroupingPopover/GroupingPopover.tsx]() for the field selector. Available grouping dimensions depend on the explorer: Metrics has color/stroke/chart; Params has color/chart; Images has row.

#### Visualization Panel
Rendered conditionally based on `resizeMode` (`ResizeModeEnum.Hide` / `ResizeModeEnum.MaxHeight` / `ResizeModeEnum.Resizable`):
- Metrics → `ChartPanel` with `ChartTypeEnum.LineChart`
- Params → `ChartPanel` with `ChartTypeEnum.HighPlot`
- Scatters → `ChartPanel` with `ChartTypeEnum.ScatterPlot`
- Images → `MediaPanel` with `MediaTypeEnum.IMAGE`

#### Table Panel
All explorers render a `Table` component from `components/Table/Table.tsx`, which wraps `CustomTable` from `components/CustomTable/Table.tsx`. The `custom` prop switches between the virtualized `CustomTable` and a legacy `BaseTable`.

Sources:
- [aim/web/ui/src/components/GroupingPopover/GroupingPopover.tsx]()
- [aim/web/ui/src/components/Table/Table.tsx]()
- [aim/web/ui/src/pages/Metrics/Metrics.tsx:106-130]()
- [aim/web/ui/src/pages/Params/Params.tsx:152-165]()

## Table Component Architecture

The table component is a core part of all explorers, providing a detailed view of the data. It has a complex architecture to handle large datasets efficiently.

```mermaid
flowchart TD
    subgraph "Table Component"
        BaseTable["BaseTable"]
        CustomTable["CustomTable"]
        TableColumn["TableColumn"]
        TableCell["TableCell"]
    end
    
    subgraph "Explorer-Specific Components"
        MetricsTableGrid["MetricsTableGrid"]
        ParamsTableGrid["ParamsTableGrid"]
        ImagesExploreTableGrid["ImagesExploreTableGrid"]
        RunsTableGrid["RunsTableGrid"]
    end
    
    subgraph "Table Configuration"
        ColumnDefinitions["Column Definitions"]
        RowRenderer["Row Renderer"]
        SortFields["Sort Fields"]
        GroupingConfig["Grouping Configuration"]
    end
    
    BaseTable --> CustomTable
    CustomTable --> TableColumn
    TableColumn --> TableCell
    
    MetricsTableGrid --> |"provides"| ColumnDefinitions
    MetricsTableGrid --> |"provides"| RowRenderer
    
    ParamsTableGrid --> |"provides"| ColumnDefinitions
    ParamsTableGrid --> |"provides"| RowRenderer
    
    ImagesExploreTableGrid --> |"provides"| ColumnDefinitions
    ImagesExploreTableGrid --> |"provides"| RowRenderer
    
    RunsTableGrid --> |"provides"| ColumnDefinitions
    RunsTableGrid --> |"provides"| RowRenderer
    
    ColumnDefinitions --> CustomTable
    RowRenderer --> CustomTable
    SortFields --> CustomTable
    GroupingConfig --> CustomTable
```

The table system consists of:

1. **BaseTable**: A high-level wrapper component that provides table functionality
2. **CustomTable**: The core table implementation with virtualization for performance
3. **TableColumn**: Component for rendering table columns with sorting, resizing, etc.
4. **TableCell**: Component for rendering individual cells

Each explorer type provides its own column definitions and row renderers to customize the table display.

Sources:
- [aim/web/ui/src/components/Table/Table.tsx:40-590]()
- [aim/web/ui/src/components/CustomTable/Table.tsx:26-557]()
- [aim/web/ui/src/components/CustomTable/TableColumn.tsx:30-745]()
- [aim/web/ui/src/pages/Metrics/components/MetricsTableGrid/MetricsTableGrid.tsx:39-242]()
- [aim/web/ui/src/pages/Params/components/ParamsTableGrid/ParamsTableGrid.tsx:36-252]()
- [aim/web/ui/src/pages/ImagesExplore/components/ImagesExploreTableGrid/ImagesExploreTableGrid.tsx:32-269]()
- [aim/web/ui/src/pages/Runs/components/RunsTableGrid/RunsTableGrid.tsx:23-208]()

### Table Grouping and Visualization

The table supports grouping data for better organization and visualization:

1. **Row Grouping**: Groups rows based on specified fields
2. **Column Management**: Allows hiding, showing, and reordering columns
3. **Column Sizing**: Supports resizable columns
4. **Sorting**: Allows sorting by multiple columns
5. **Pagination**: Handles large datasets efficiently

Sources:
- [aim/web/ui/src/components/CustomTable/Table.scss:1-625]()
- [aim/web/ui/src/config/table/tableConfigs.ts:1-200]()

## Explorer Data Flow

The data flow for `createAppModel`-based explorers follows a consistent pattern. Grouping and visualization config changes do **not** re-fetch from the API; they re-process the already-fetched `rawData` via `processData()` / `updateModelData()`.

**Diagram: Full data flow from user action to rendered UI**

```mermaid
sequenceDiagram
    participant User
    participant Container as "XxxContainer"
    participant Model as "xxxAppModel"
    participant API as "FastAPI /search/..."
    participant UI as "Xxx (presentational)"

    User->>UI: "clicks Search"
    UI->>Model: "getMetricsData(shouldUrlUpdate=true)"
    Model->>API: "streaming POST /search/metric/"
    API-->>Model: "chunked run data"
    Model->>Model: "processData() → groupData()"
    Model->>Model: "model.setState({ data, tableData, lineChartData, ... })"
    Model-->>Container: "useModel() detects state change"
    Container->>UI: "re-render with new props"

    User->>UI: "changes grouping field"
    UI->>Model: "onGroupingSelectChange({ groupName, list })"
    Model->>Model: "updateModelData(configData, true)"
    Model->>Model: "processData(rawData) → re-groups without API call"
    Model->>Model: "model.setState(...)"
    Model-->>Container: "useModel() detects state change"
    Container->>UI: "re-render"

    User->>UI: "changes chart control (smoothing, zoom, ...)"
    UI->>Model: "onSmoothingChange() / onZoomChange() / ..."
    Model->>Model: "model.setState({ config: { ... } })"
    Model-->>Container: "useModel() detects state change"
    Container->>UI: "re-render"
```

Sources:
- [aim/web/ui/src/services/models/imagesExplore/imagesExploreAppModel.ts:341-461]()
- [aim/web/ui/src/pages/Metrics/MetricsContainer.tsx:53-113]()
- [aim/web/ui/src/pages/ImagesExplore/ImagesExplore.tsx:160-217]()

## Explorer Type Implementations

Each explorer type extends the base architecture with specialized components and behavior:

### 1. Metrics Explorer
- Visualizes time-series metrics data
- Provides line chart visualization
- Supports aggregation and alignment
- Uses metrics-specific controls for smoothing, scaling, etc.

### 2. Images Explorer
- Displays image data from runs
- Provides grid-based image visualization
- Supports image-specific controls (zoom, range, etc.)
- Handles image blob loading and caching

### 3. Params Explorer
- Visualizes parameters and their relationships
- Provides high plot visualization
- Focuses on parameter comparison across runs

### 4. Scatters Explorer
- Creates scatter plot visualizations
- Allows selecting metrics for X and Y axes
- Supports trendline visualization

### 5. Runs Explorer
- Provides a comprehensive view of all runs
- Focuses on run metadata and comparison
- Less visualization-heavy, more data-oriented

Sources:
- [aim/web/ui/src/pages/Metrics/Metrics.tsx]()
- [aim/web/ui/src/pages/ImagesExplore/ImagesExplore.tsx]()
- [aim/web/ui/src/pages/Params/Params.tsx]()
- [aim/web/ui/src/pages/Scatters/Scatters.tsx]()
- [aim/web/ui/src/pages/Runs/Runs.tsx]()

## Customization and Extension

The Explorer Architecture is designed to be extensible, allowing for:

1. **Creating new explorer types**: By using the BaseExplorer framework and implementing a specialized app model
2. **Adding new visualization types**: By extending the visualization components
3. **Customizing behavior**: Through the configuration objects passed to the explorer renderer

To create a new explorer:

1. Define a new app model using `createAppModel`
2. Implement specialized methods for the new explorer type
3. Create UI components for the explorer
4. Configure and render the explorer using the BaseExplorer framework

Sources:
- [aim/web/ui/src/modules/BaseExplorer/index.tsx:28-96]()
- [aim/web/ui/src/modules/BaseExplorer/types.ts:14-96]()

## Conclusion

The Explorer Architecture in Aim provides a powerful, extensible framework for data exploration interfaces. By separating concerns between models, UI components, and visualization logic, it enables a consistent user experience across different data types while allowing for specialized behavior where needed.

The architecture follows consistent patterns that make it maintainable and extensible, allowing for the addition of new explorer types and visualization capabilities as the platform evolves.

---

# Page: Visualization Components

# Visualization Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aim/web/ui/src/components/AutocompleteInput/AutocompleteInput.scss](aim/web/ui/src/components/AutocompleteInput/AutocompleteInput.scss)
- [aim/web/ui/src/components/CustomTable/Table.scss](aim/web/ui/src/components/CustomTable/Table.scss)
- [aim/web/ui/src/components/CustomTable/Table.tsx](aim/web/ui/src/components/CustomTable/Table.tsx)
- [aim/web/ui/src/components/CustomTable/TableColumn.tsx](aim/web/ui/src/components/CustomTable/TableColumn.tsx)
- [aim/web/ui/src/components/HighPlot/HighPlot.scss](aim/web/ui/src/components/HighPlot/HighPlot.scss)
- [aim/web/ui/src/components/HighPlot/HighPlot.tsx](aim/web/ui/src/components/HighPlot/HighPlot.tsx)
- [aim/web/ui/src/components/LineChart/LineChart.scss](aim/web/ui/src/components/LineChart/LineChart.scss)
- [aim/web/ui/src/components/LineChart/LineChart.tsx](aim/web/ui/src/components/LineChart/LineChart.tsx)
- [aim/web/ui/src/components/ScatterPlot/ScatterPlot.tsx](aim/web/ui/src/components/ScatterPlot/ScatterPlot.tsx)
- [aim/web/ui/src/components/ScatterPlot/styles.scss](aim/web/ui/src/components/ScatterPlot/styles.scss)
- [aim/web/ui/src/components/Table/Table.tsx](aim/web/ui/src/components/Table/Table.tsx)
- [aim/web/ui/src/config/table/tableConfigs.ts](aim/web/ui/src/config/table/tableConfigs.ts)
- [aim/web/ui/src/pages/ImagesExplore/components/ImagesExploreTableGrid/ImagesExploreTableGrid.tsx](aim/web/ui/src/pages/ImagesExplore/components/ImagesExploreTableGrid/ImagesExploreTableGrid.tsx)
- [aim/web/ui/src/pages/ImagesExplore/components/SelectForm/SelectForm.tsx](aim/web/ui/src/pages/ImagesExplore/components/SelectForm/SelectForm.tsx)
- [aim/web/ui/src/pages/Metrics/Metrics.scss](aim/web/ui/src/pages/Metrics/Metrics.scss)
- [aim/web/ui/src/pages/Metrics/components/MetricsTableGrid/MetricsTableGrid.tsx](aim/web/ui/src/pages/Metrics/components/MetricsTableGrid/MetricsTableGrid.tsx)
- [aim/web/ui/src/pages/Metrics/components/SelectForm/SelectForm.scss](aim/web/ui/src/pages/Metrics/components/SelectForm/SelectForm.scss)
- [aim/web/ui/src/pages/Metrics/components/SelectForm/SelectForm.tsx](aim/web/ui/src/pages/Metrics/components/SelectForm/SelectForm.tsx)
- [aim/web/ui/src/pages/Params/Params.scss](aim/web/ui/src/pages/Params/Params.scss)
- [aim/web/ui/src/pages/Params/components/ParamsTableGrid/ParamsTableGrid.tsx](aim/web/ui/src/pages/Params/components/ParamsTableGrid/ParamsTableGrid.tsx)
- [aim/web/ui/src/pages/Params/components/SelectForm/SelectForm.scss](aim/web/ui/src/pages/Params/components/SelectForm/SelectForm.scss)
- [aim/web/ui/src/pages/Params/components/SelectForm/SelectForm.tsx](aim/web/ui/src/pages/Params/components/SelectForm/SelectForm.tsx)
- [aim/web/ui/src/pages/Runs/components/RunsTableGrid/RunsTableGrid.tsx](aim/web/ui/src/pages/Runs/components/RunsTableGrid/RunsTableGrid.tsx)
- [aim/web/ui/src/pages/Runs/components/SearchBar/SearchBar.scss](aim/web/ui/src/pages/Runs/components/SearchBar/SearchBar.scss)
- [aim/web/ui/src/pages/Runs/components/SearchBar/SearchBar.tsx](aim/web/ui/src/pages/Runs/components/SearchBar/SearchBar.tsx)
- [aim/web/ui/src/pages/Scatters/Scatters.scss](aim/web/ui/src/pages/Scatters/Scatters.scss)
- [aim/web/ui/src/pages/Scatters/components/SelectForm/SelectForm.tsx](aim/web/ui/src/pages/Scatters/components/SelectForm/SelectForm.tsx)
- [aim/web/ui/src/services/models/explorer/createAppModel.ts](aim/web/ui/src/services/models/explorer/createAppModel.ts)
- [aim/web/ui/src/services/models/imagesExplore/imagesExploreAppModel.ts](aim/web/ui/src/services/models/imagesExplore/imagesExploreAppModel.ts)
- [aim/web/ui/src/styles/abstracts/_mixins.scss](aim/web/ui/src/styles/abstracts/_mixins.scss)
- [aim/web/ui/src/types/components/LineChart/LineChart.d.ts](aim/web/ui/src/types/components/LineChart/LineChart.d.ts)
- [aim/web/ui/src/types/components/Table/Table.d.ts](aim/web/ui/src/types/components/Table/Table.d.ts)
- [aim/web/ui/src/types/utils/d3/drawHoverAttributes.d.ts](aim/web/ui/src/types/utils/d3/drawHoverAttributes.d.ts)
- [aim/web/ui/src/types/utils/d3/drawParallelHoverAttributes.d.ts](aim/web/ui/src/types/utils/d3/drawParallelHoverAttributes.d.ts)
- [aim/web/ui/src/utils/aggregateGroupData.ts](aim/web/ui/src/utils/aggregateGroupData.ts)
- [aim/web/ui/src/utils/d3/drawBrush.ts](aim/web/ui/src/utils/d3/drawBrush.ts)
- [aim/web/ui/src/utils/d3/drawHoverAttributes.ts](aim/web/ui/src/utils/d3/drawHoverAttributes.ts)
- [aim/web/ui/src/utils/d3/drawLines.ts](aim/web/ui/src/utils/d3/drawLines.ts)
- [aim/web/ui/src/utils/d3/drawParallelHoverAttributes.ts](aim/web/ui/src/utils/d3/drawParallelHoverAttributes.ts)
- [aim/web/ui/src/utils/d3/drawPoints.ts](aim/web/ui/src/utils/d3/drawPoints.ts)
- [aim/web/ui/src/utils/d3/index.ts](aim/web/ui/src/utils/d3/index.ts)
- [aim/web/ui/src/utils/d3/processLineChartData.ts](aim/web/ui/src/utils/d3/processLineChartData.ts)

</details>



This page documents the reusable visualization components used across the Explorer pages of the Aim web UI: the D3-based chart components (`LineChart`, `ScatterPlot`, `HighPlot`), their shared hover and focus interaction system, the `CustomTable`/`Table` component stack, and the per-explorer `SelectForm` and grouping controls.

For context on how these components are assembled into full Explorer pages, see [Explorer Architecture](#4.1). For the Run Detail page's use of these components, see [Run Detail Page](#4.3).

---

## Overview

The visualization layer is organized around three chart primitives, a shared D3 utility library, a two-level table system, and per-explorer query forms.

**Component overview diagram:**

```mermaid
graph TD
  subgraph "Chart Components"
    LC["LineChart\ncomponents/LineChart/LineChart.tsx"]
    SP["ScatterPlot\ncomponents/ScatterPlot/ScatterPlot.tsx"]
    HP["HighPlot\ncomponents/HighPlot/HighPlot.tsx"]
  end

  subgraph "D3 Utilities (utils/d3/)"
    DA["drawArea"]
    DAx["drawAxes"]
    DL["drawLines"]
    DB["drawBrush"]
    DHA["drawHoverAttributes"]
    PLD["processLineChartData"]
    DP["drawPoints"]
    DST["drawScatterTrendline"]
    DPA["drawParallelAxes"]
    DPL["drawParallelLines"]
    DPHA["drawParallelHoverAttributes"]
    DPAB["drawParallelAxesBrush"]
    DPCI["drawParallelColorIndicator"]
  end

  subgraph "Table Components"
    TW["Table\ncomponents/Table/Table.tsx"]
    CT["CustomTable\ncomponents/CustomTable/Table.tsx"]
    COL["Column\ncomponents/CustomTable/TableColumn.tsx"]
    CELL["Cell\ncomponents/CustomTable/TableCell.tsx"]
  end

  subgraph "Query Controls"
    SF["SelectForm\n(per-explorer)"]
    AI["AutocompleteInput"]
    GP["GroupingPopover"]
  end

  LC --> DA & DAx & DL & DB & DHA & PLD
  SP --> DA & DAx & DP & DST & DHA
  HP --> DA & DPA & DPL & DPHA & DPAB & DPCI

  TW -->|"custom=true"| CT
  CT --> COL --> CELL
```

Sources: [aim/web/ui/src/components/LineChart/LineChart.tsx:1-50](), [aim/web/ui/src/components/ScatterPlot/ScatterPlot.tsx:1-30](), [aim/web/ui/src/components/HighPlot/HighPlot.tsx:1-25](), [aim/web/ui/src/utils/d3/index.ts:1-50]()

---

## Chart Components

All three chart components follow the same pattern: a React component holds a set of DOM and D3 refs, calls a sequence of `draw*` utility functions on mount and update, and delegates mouse interaction to a hover-attributes function.

### LineChart

**File:** [aim/web/ui/src/components/LineChart/LineChart.tsx]()

`LineChart` is a forward-ref component that renders time-series metric data as SVG line paths. It accepts an array of `ILine` objects (each with `xValues`, `yValues`, `color`, `dasharray`, `groupKey`) and optional aggregated data.

**Key props:**

| Prop | Type | Purpose |
|---|---|---|
| `data` | `ILine[]` | Array of line series to render |
| `aggregatedData` | `IAggregatedData[]` | Aggregation bands (min/max, std dev, etc.) |
| `aggregationConfig` | `IAggregationConfig` | Which aggregation method is active |
| `syncHoverState` | `(args: ISyncHoverStateArgs) => void` | Called on hover to sync across charts |
| `highlightMode` | `HighlightEnum` | Off / Run / Metric |
| `curveInterpolation` | `CurveEnum` | Linear, Cubic, Step, etc. |
| `zoom` | `IChartZoom` | Current zoom state |
| `axesScaleType` | `{ xAxis: ScaleEnum, yAxis: ScaleEnum }` | Linear / Log / Point |
| `axesScaleRange` | `IAxesScaleRange` | Explicit min/max override |
| `readOnly` | `boolean` | Disables interaction |

**Internal ref objects** held by `LineChart`:

| Ref | Contents |
|---|---|
| `visBoxRef` | `{ margin, height, width }` — full SVG dimensions |
| `plotBoxRef` | `{ height, width }` — inner plot area |
| `svgNodeRef` | D3 selection of the `<svg>` element |
| `bgRectNodeRef` | D3 selection of the background `<rect>` |
| `linesNodeRef` | D3 group containing all `<path>` lines |
| `attributesNodeRef` | D3 group containing hover circles and axis lines |
| `axesRef` | Object populated by `drawAxes` with scale update methods |
| `linesRef` | Object populated by `drawLines` with update methods |
| `attributesRef` | Object populated by `drawHoverAttributes` with scale and state |

**Rendering sequence in `draw()`:**

```
drawArea()           → creates the SVG container and sub-groups
processLineChartData() → computes scales, outlier bounds, aggregation
drawAxes()           → renders x/y axes with tick formatting
drawLines()          → renders <path> elements for each series
drawBrush()          → attaches zoom/pan brush
drawHoverAttributes() → attaches mousemove interaction
```

When `linesNodeRef` contains more than `RENDER_LINES_OPTIMIZED_LIMIT` paths, the `optimizeRendering` CSS class is applied to reduce paint cost ([aim/web/ui/src/components/LineChart/LineChart.tsx:180-185]()).

The `ILineChartRef` interface (exposed via `React.forwardRef`) provides `updateFocusedChart` and `clearHoverAttributes` methods for external control.

Sources: [aim/web/ui/src/components/LineChart/LineChart.tsx](), [aim/web/ui/src/types/components/LineChart/LineChart.d.ts]()

---

### ScatterPlot

**File:** [aim/web/ui/src/components/ScatterPlot/ScatterPlot.tsx]()

`ScatterPlot` renders individual points rather than connected lines. It accepts a `data` prop with `{ dimensions, data }`, where `dimensions` describes the x/y axes and `data` is an array of `IPoint` objects.

**Rendering sequence:**

```
drawArea()             → SVG container
getAxisScale()         → computes x/y scales
drawAxes()             → renders axes
drawPoints()           → renders <circle> elements
drawScatterTrendline() → optional trend line (linear/polynomial)
drawHoverAttributes()  → hover interaction (same system as LineChart)
```

The scatter plot reuses the same `drawHoverAttributes` function, passing `processedData` in `scaledValues` format. The scatter-specific `drawPoints` function maps each point to a `<circle>` with position from the x/y scales.

Sources: [aim/web/ui/src/components/ScatterPlot/ScatterPlot.tsx]()

---

### HighPlot (Parallel Coordinates)

**File:** [aim/web/ui/src/components/HighPlot/HighPlot.tsx]()

`HighPlot` renders parallel coordinates — one vertical axis per parameter dimension, with polylines connecting each run's values across dimensions. It is used by the Params Explorer.

**Key props:**

| Prop | Type | Purpose |
|---|---|---|
| `data` | `IHighPlotData` | Lines and dimensions |
| `dimensions` | `Record<string, IDimension>` | Per-axis scale and label |
| `isVisibleColorIndicator` | `boolean` | Show color indicator strip |
| `syncHoverState` | callback | Cross-chart hover sync |
| `brushExtents` | per-axis brush ranges | Axis filtering |

**Rendering sequence:**

```
drawArea()                   → SVG container
drawParallelAxes()           → one vertical axis per dimension
drawParallelLines()          → polylines for each run
drawParallelColorIndicator() → optional color strip on right edge
drawParallelAxesBrush()      → per-axis brush for filtering
drawParallelHoverAttributes() → hover interaction
```

Like `LineChart`, HighPlot applies `optimizeRendering` when line count exceeds `RENDER_LINES_OPTIMIZED_LIMIT` ([aim/web/ui/src/components/HighPlot/HighPlot.tsx:1-25]()).

Sources: [aim/web/ui/src/components/HighPlot/HighPlot.tsx]()

---

## Hover and Focus Interaction System

The hover system is implemented in two D3 utility functions that are shared across chart types.

### drawHoverAttributes

**File:** [aim/web/ui/src/utils/d3/drawHoverAttributes.ts]()

This function attaches a `mousemove` handler to the chart's background rect. On each mouse event it:

1. Finds the nearest data points to the cursor.
2. Draws hover circles at those points.
3. Draws axis crosshair lines.
4. Renders axis labels showing the x and y values at the cursor.
5. Calls `syncHoverState` with an `IActivePoint` to propagate hover state to sibling charts and the data table.

**Hover interaction flow diagram:**

```mermaid
sequenceDiagram
  participant "mousemove" as "DOM mousemove"
  participant "drawHoverAttributes" as "drawHoverAttributes\n(drawHoverAttributes.ts)"
  participant "getNearestCircles" as "getNearestCircles()"
  participant "drawCircles" as "drawCircles()"
  participant "drawVerticalAxisLine" as "drawVerticalAxisLine()"
  participant "drawXAxisLabel" as "drawXAxisLabel()"
  participant "syncHoverState" as "syncHoverState callback\n(metricsAppModel)"

  "mousemove" ->> "drawHoverAttributes": "mousemove event on bgRect"
  "drawHoverAttributes" ->> "getNearestCircles": "mouseX"
  "getNearestCircles" -->> "drawHoverAttributes": "INearestCircle[]"
  "drawHoverAttributes" ->> "drawCircles": "nearestCircles"
  "drawHoverAttributes" ->> "drawVerticalAxisLine": "x position"
  "drawHoverAttributes" ->> "drawXAxisLabel": "x value (formatted)"
  "drawHoverAttributes" ->> "syncHoverState": "IActivePoint (key, xValue, yValue)"
  "syncHoverState" -->> "drawHoverAttributes": "(triggers table highlight)"
```

**Focus state** is a separate concept from hover: clicking a point calls `handlePointClick`, which calls `syncHoverState` with `focusedStateActive: true`. In focused state, `drawFocusedCircle` renders a shadow circle and the state is encoded in the URL.

**Key internal functions in `drawHoverAttributes`:**

| Function | Purpose |
|---|---|
| `getNearestCircles(mouseX)` | For each series, finds the data point closest in x to the cursor using `d3.bisectCenter` |
| `getClosestCircle(mouseX, mouseY, data)` | Finds the single nearest circle by 2D Euclidean distance |
| `drawCircles(nearestCircles)` | D3 join of `.HoverCircle` elements |
| `drawActiveLine(key)` | Raises the hovered line path and applies `.active` class |
| `drawFocusedCircle(key)` | Renders the clicked/focused point with shadow |
| `drawVerticalAxisLine(x)` | Creates/updates `#HoverLine-y` `<line>` element |
| `drawHorizontalAxisLine(y)` | Creates/updates `#HoverLine-x` `<line>` element |
| `drawXAxisLabel(xValue)` | Creates/updates `.ChartMouseValueXAxis` div |
| `drawYAxisLabel(yValue)` | Creates/updates `.ChartMouseValueYAxis` div |
| `drawHighlightedLines(dataSelector)` | Applies `.highlighted` class to lines with matching selector |
| `drawActiveRunsIndicators(data)` | Renders `.inProgressLineIndicator` circles for active runs |

The `attributesRef` object (typed as `IAttributesRef`) is updated with `xScale`, `yScale`, `scaledValues`, `lineKey`, `groupKey`, and `dataSelector` so that the hover state is accessible outside the closure.

Sources: [aim/web/ui/src/utils/d3/drawHoverAttributes.ts](), [aim/web/ui/src/types/utils/d3/drawHoverAttributes.d.ts]()

---

### drawParallelHoverAttributes

**File:** [aim/web/ui/src/utils/d3/drawParallelHoverAttributes.ts]()

The parallel coordinates equivalent. Instead of searching for the nearest x-value, it finds the nearest axis using `d3.bisectCenter` on the x pixel positions of each axis, then projects the y pixel for each line at that axis. The same `syncHoverState` callback mechanism is used.

Additional behavior specific to parallel coordinates:
- `getColorIndicatorYPixel` computes the y position for the color indicator strip.
- Hover circles are drawn at the intersection of each line and the nearest axis.
- `drawParallelFocusedLine` raises and highlights the clicked line.

Sources: [aim/web/ui/src/utils/d3/drawParallelHoverAttributes.ts]()

---

### Cross-chart Hover Synchronization

The `syncHoverState` callback is provided by the Explorer's app model (e.g. `metricsAppModel`). When called, it updates the model's `focusedState` and triggers table row highlighting via `tableRef.current.setHoveredRow()` / `setActiveRow()`. The same callback is passed to all chart instances in a multi-chart layout, so hovering over one chart highlights corresponding rows in all other charts and the table simultaneously.

---

## D3 Utility Library

All chart-related D3 functions are centralized under `aim/web/ui/src/utils/d3/` and re-exported from the index.

**D3 utilities exported from `utils/d3/index.ts`:**

| Function / Enum | Used by |
|---|---|
| `drawArea` | LineChart, ScatterPlot, HighPlot |
| `clearArea` | LineChart, ScatterPlot, HighPlot |
| `drawAxes` | LineChart, ScatterPlot |
| `drawLines` | LineChart |
| `processLineChartData` | LineChart |
| `drawBrush` | LineChart |
| `drawHoverAttributes` | LineChart, ScatterPlot |
| `drawPoints` | ScatterPlot |
| `drawScatterTrendline` | ScatterPlot |
| `drawParallelAxes` | HighPlot |
| `drawParallelLines` | HighPlot |
| `drawParallelHoverAttributes` | HighPlot |
| `drawParallelAxesBrush` | HighPlot |
| `drawParallelColorIndicator` | HighPlot |
| `drawUnableToRender` | LineChart, ScatterPlot |
| `CurveEnum` | Linear, CubicSpline, Stepwise, etc. |
| `HighlightEnum` | Off, Run, Metric |
| `ScaleEnum` | Linear, Log, Point |
| `CircleEnum` | Radius, ActiveRadius, InProgress |

**`drawLines`** ([aim/web/ui/src/utils/d3/drawLines.ts]()) populates `linesRef.current` with update methods:
- `updateScales(xScale, yScale, curve)` — re-renders all paths after zoom.
- `updateLines(data)` — D3 data join for `<path>` elements.
- `updateAggregatedAreas(data)` — renders `.AggrArea` fill paths.
- `updateAggregatedLines(data)` — renders `.AggrLine` paths.

**`aggregateGroupData`** ([aim/web/ui/src/utils/aggregateGroupData.ts]()) produces the aggregated data structures from `IMetricsCollection`. It supports `AggregationLineMethods` (MEAN, MEDIAN, MIN, MAX) and `AggregationAreaMethods` (NONE, MIN_MAX, STD_DEV, STD_ERR, CONF_INT).

Sources: [aim/web/ui/src/utils/d3/index.ts](), [aim/web/ui/src/utils/d3/drawLines.ts](), [aim/web/ui/src/utils/aggregateGroupData.ts]()

---

## Table Components

The table system is a two-level stack: `Table` (`components/Table/Table.tsx`) is the UI wrapper with toolbar, and `CustomTable` (`components/CustomTable/Table.tsx`) is the column-virtualized renderer it delegates to.

### Component Hierarchy

**Table component hierarchy diagram:**

```mermaid
graph TD
  TW["Table\ncomponents/Table/Table.tsx\n(ITableProps, forwardRef)"]
  CT["CustomTable\ncomponents/CustomTable/Table.tsx\n(custom=true path)"]
  BT["BaseTable\ncomponents/Table/BaseTable.tsx\n(custom=false path)"]
  COL["Column\ncomponents/CustomTable/TableColumn.tsx"]
  CELL["Cell\ncomponents/CustomTable/TableCell.tsx"]

  SORT["SortPopover"]
  MANAGE["ManageColumnsPopover"]
  ROWH["RowHeightPopover"]
  HIDE["HideRowsPopover"]
  MVK["MetricsValueKeyPopover"]
  COMP["CompareSelectedRunsPopover"]

  TW -->|"custom=true"| CT
  TW -->|"custom=false"| BT
  CT --> COL
  COL --> CELL
  TW --- SORT & MANAGE & ROWH & HIDE & MVK & COMP
```

Sources: [aim/web/ui/src/components/Table/Table.tsx:1-103](), [aim/web/ui/src/components/CustomTable/Table.tsx:1-60](), [aim/web/ui/src/components/CustomTable/TableColumn.tsx:1-62]()

---

### Table (Wrapper)

**File:** [aim/web/ui/src/components/Table/Table.tsx]()

`Table` is a `React.forwardRef` component with the `ITableProps` interface. It maintains row and column data in refs, handles virtualization window calculation, and exposes an imperative API through `React.useImperativeHandle`:

| Method | Purpose |
|---|---|
| `updateData({ newData, newColumns, hiddenColumns })` | Push new data without full re-render |
| `setHoveredRow(rowKey)` | Highlight a row on hover (called by `syncHoverState`) |
| `setActiveRow(rowKey)` | Mark a row as focused |
| `scrollToRow(rowKey)` | Scroll the table container to bring a row into view |

**Toolbar popovers** (rendered at the top of the table):

| Component | Controlled setting |
|---|---|
| `SortPopover` | Sort fields and order |
| `ManageColumnsPopover` | Column visibility |
| `RowHeightPopover` | `RowHeightSize` (sm=22px, md=28px, lg=32px) |
| `HideRowsPopover` | Hide selected/unselected rows |
| `MetricsValueKeyPopover` | Which metric value to show (last, min, max) |
| `CompareSelectedRunsPopover` | Open selected runs in another explorer |

When `custom` is `true`, the `Table` delegates to `CustomTable` and implements its own virtualization via `listWindow` state ([aim/web/ui/src/components/Table/Table.tsx:139-145]()). When `custom` is `false`, it renders `BaseTable`.

Sources: [aim/web/ui/src/components/Table/Table.tsx]()

---

### CustomTable

**File:** [aim/web/ui/src/components/CustomTable/Table.tsx]()

`CustomTable` is a column-first renderer: the data is split into left-pinned, middle (scrollable), and right-pinned panes, each containing a vertical stack of `Column` components.

**Layout:**

```
+------------------+----------------------------+------------------+
| Table__pane--left| Table__pane--middle        | Table__pane--right|
| (sticky)         | (absolute positioned cols) | (sticky)          |
| leftPane columns | middlePane columns         | rightPane columns |
+------------------+----------------------------+------------------+
```

**Column virtualization** in the middle pane: `middlePaneWindow` is a slice of `middlePane` columns computed from `colLefts` and the current horizontal scroll position. Only columns within `listWindow.left` to `listWindow.left + listWindow.width` (plus a buffer of 5 columns) are rendered ([aim/web/ui/src/components/CustomTable/Table.tsx:95-120]()).

**Row virtualization** is handled inside each `Column` component using the `listWindow` prop (the vertical scroll window). Only cells whose computed top position falls within `listWindow.top ± rowHeightMode * 20` are rendered.

Sources: [aim/web/ui/src/components/CustomTable/Table.tsx]()

---

### Column (TableColumn)

**File:** [aim/web/ui/src/components/CustomTable/TableColumn.tsx]()

The `Column` function renders a vertical slice of the table: a header cell, then one cell per row (or group header + child rows if grouped). It handles:

- **Column resizing**: `mousedown` on `.Table__column__resizeHandler`, `mousemove` updates `maxWidth`, `mouseup` calls `updateColumnWidth(col.key, width)`.
- **Column actions** (via `ControlPopover`): pin left/right, unpin, hide, move left/right, move to start/end, reset width.
- **Color scale**: When `columnsColorScales[col.key]` is active, `getColumnCelBGColor` maps numeric cell values through a gradient from `TABLE_COLUMN_START_COLOR_SCALE` (`#F8EF42`) to `TABLE_COLUMN_END_COLOR_SCALE` (`#0FD64F`).
- **Group rendering**: When `data` is an object (not array), groups are rendered with a header cell that expands to show child rows.
- **Row visibility**: Each cell's `isVisible` is calculated from `listWindow.top` and the cell's absolute position to implement row virtualization.

Sources: [aim/web/ui/src/components/CustomTable/TableColumn.tsx:30-62](), [aim/web/ui/src/config/table/tableConfigs.ts]()

---

### Table Grid Utilities

Each Explorer page defines its own column schema and row renderer, following a consistent pattern.

**Column builder and row renderer functions by page:**

| Explorer | Column builder | Row renderer |
|---|---|---|
| Metrics | `getMetricsTableColumns` | `metricsTableRowRenderer` |
| Params | `getParamsTableColumns` | `paramsTableRowRenderer` |
| Images | `getImagesExploreTableColumns` | `imagesExploreTableRowRenderer` |
| Runs | `getRunsTableColumns` | `runsTableRowRenderer` |

All column builders accept:
- `paramColumns` / `runColumns` — dynamic parameter names from the run data
- `groupingSelectOptions` — options used for the grouping popovers
- `groupFields` — if non-null, prepends `#` and `groups` columns for group headers
- `order` (`{ left, middle, right }`) — which columns are pinned and their order
- `hiddenColumns` — keys of hidden columns; sets `isHidden` on matching `ITableColumn`

Each row renderer handles both group header rows (`groupHeaderRow=true`) and individual rows, converting raw model data into cell content with Rich React nodes (e.g. `RunNameColumn`, `ExperimentNameBox`, `AttachedTagsList`, `Badge` for context).

**Default table config per explorer** is defined in `TABLE_DEFAULT_CONFIG` ([aim/web/ui/src/config/table/tableConfigs.ts:40-124]()):

| Explorer | nonHidableColumns | Default hiddenColumns |
|---|---|---|
| RUNS | `#`, `run` | `hash`, `description` |
| METRICS | `#`, `run`, `actions` | `hash`, `description`, `creator` |
| PARAMS | `#`, `run`, `actions` | `hash`, `description`, `creator` |
| IMAGES | `#`, `run`, `actions` | `hash`, `description`, `creator` |
| SCATTERS | `#`, `run`, `actions` | `hash`, `description`, `creator` |

Sources: [aim/web/ui/src/pages/Metrics/components/MetricsTableGrid/MetricsTableGrid.tsx](), [aim/web/ui/src/pages/Params/components/ParamsTableGrid/ParamsTableGrid.tsx](), [aim/web/ui/src/pages/ImagesExplore/components/ImagesExploreTableGrid/ImagesExploreTableGrid.tsx](), [aim/web/ui/src/pages/Runs/components/RunsTableGrid/RunsTableGrid.tsx](), [aim/web/ui/src/config/table/tableConfigs.ts]()

---

## SelectForm Components

Each Explorer page has a `SelectForm` component responsible for query input and metric/parameter selection. They share a common structure with minor differences per data type.

### Common Structure

**SelectForm structure diagram:**

```mermaid
graph TD
  subgraph "SelectForm (all variants)"
    BTN["'+ Metrics' / '+ Run Params' Button"]
    POPPER["MUI Popper\n(Autocomplete dropdown)\nList of ISelectOption"]
    BADGES["Selected metric/param badges\n(dismissible Badge components)"]
    FILTERINPUT["AutocompleteInput\n(AimQL run filter)"]
    ADVMODE["Advanced mode toggle\n(full AimQL AutocompleteInput)"]
    SEARCHBTN["Search / Cancel button"]
    RESETBTN["Reset query button"]
  end

  BTN -->|"click opens"| POPPER
  POPPER -->|"selection"| BADGES
  FILTERINPUT -->|"run filter expression"| SEARCHBTN
  ADVMODE -.->|"replaces both"| FILTERINPUT
```

### Per-Explorer SelectForm Variants

| File | Explorer | Notable differences |
|---|---|---|
| `pages/Metrics/components/SelectForm/SelectForm.tsx` | Metrics | Has advanced mode; both metric selection and run filter |
| `pages/Params/components/SelectForm/SelectForm.tsx` | Params | "Run Params" button; no advanced mode |
| `pages/ImagesExplore/components/SelectForm/SelectForm.tsx` | Images | Advanced mode; image sequence selection |
| `pages/Scatters/components/SelectForm/SelectForm.tsx` | Scatters | X/Y axis selection instead of metrics list |
| `pages/Runs/components/SearchBar/SearchBar.tsx` | Runs | Only `AutocompleteInput`, no metric/param picker |

### Standard Mode

In standard mode, the SelectForm renders:
1. A **"+ Metrics"** (or "Run Params") button that opens a Material-UI `Popper` containing an `Autocomplete` component. Options are `ISelectOption` objects (from `selectFormData.options`), grouped by metric/param name. Selected options are displayed as dismissible `Badge` components.
2. An `AutocompleteInput` for the **run filter** expression (typed AimQL, with context-aware suggestions from `selectFormData.suggestions`).

### Advanced Mode

Toggled via the edit icon button. Replaces both the dropdown picker and the run filter input with a single `AutocompleteInput` in `advanced` mode. The full AimQL expression is stored in `selectedMetricsData.advancedQuery`. Context suggestions are from `selectFormData.advancedSuggestions`.

### AutocompleteInput

`AutocompleteInput` is a Monaco-based text input (or a simpler inline input) that provides AimQL completion. It is referenced via a `refObject` and exposes a `getValue()` method used by the `SelectForm` to read the current query string on search.

Sources: [aim/web/ui/src/pages/Metrics/components/SelectForm/SelectForm.tsx](), [aim/web/ui/src/pages/Params/components/SelectForm/SelectForm.tsx](), [aim/web/ui/src/pages/ImagesExplore/components/SelectForm/SelectForm.tsx](), [aim/web/ui/src/pages/Runs/components/SearchBar/SearchBar.tsx]()

---

## Grouping Controls

Grouping is controlled by `GroupingPopover` components, one per grouping dimension. The grouping config structure varies by explorer:

- **Metrics Explorer**: `color`, `stroke`, `chart` grouping dimensions.
- **Params Explorer**: `color`, `stroke` dimensions.
- **Images Explorer**: `row` dimension only.

The grouping config is stored under `config.grouping` in the app model state. Each dimension holds an array of `IGroupingSelectOption` value paths (e.g. `"run.params.lr"`, `"run.props.experiment.name"`). `GroupNameEnum` (from `config/grouping/GroupingPopovers`) maps dimension names to enum values.

**Grouping config shape (Images Explorer example):**

```typescript
grouping: {
  row: string[],            // active grouping fields
  reverseMode: { row: boolean },
  isApplied:   { row: boolean },
}
```

When a user selects grouping fields, `onGroupingSelectChange` updates the config and calls `updateModelData`, which re-runs `groupData()` and updates both `imagesData` (or chart data) and `tableData`.

Sources: [aim/web/ui/src/services/models/imagesExplore/imagesExploreAppModel.ts:884-912](), [aim/web/ui/src/services/models/imagesExplore/imagesExploreAppModel.ts:838-872]()

---

## Data Flow: From Model to Chart and Table

The following diagram shows how app model state flows into the visualization components.

**Data flow diagram:**

```mermaid
flowchart TD
  MODEL["appModel state\n(metricsAppModel / paramsAppModel / etc.)"]

  subgraph "Chart layer"
    CHDATA["chartData\n(ILine[] / IPoint[] / IHighPlotData)"]
    LC2["LineChart / ScatterPlot / HighPlot"]
    SYNC["syncHoverState callback"]
  end

  subgraph "Table layer"
    TDATA["tableData (rows)\ntableColumns (ITableColumn[])"]
    T2["Table (Table.tsx)"]
    TREF["tableRef.current\n(updateData, setHoveredRow, setActiveRow)"]
  end

  subgraph "Query layer"
    SF2["SelectForm"]
    SEARCH["getMetricsData() / getParamsData()"]
  end

  MODEL -->|"processedData"| CHDATA
  CHDATA --> LC2
  LC2 -->|"mousemove"| SYNC
  SYNC -->|"setHoveredRow(key)"| TREF
  SYNC -->|"setState focusedState"| MODEL

  MODEL -->|"tableData, tableColumns"| TDATA
  TDATA --> T2
  T2 --> TREF

  SF2 -->|"query string"| SEARCH
  SEARCH -->|"streaming response"| MODEL
```

Sources: [aim/web/ui/src/services/models/imagesExplore/imagesExploreAppModel.ts:1136-1200](), [aim/web/ui/src/utils/d3/drawHoverAttributes.ts:600-700](), [aim/web/ui/src/components/Table/Table.tsx:167-172]()

---

# Page: Run Detail Page

# Run Detail Page

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aim/cli/storage/__init__.py](aim/cli/storage/__init__.py)
- [aim/web/api/experiments/pydantic_models.py](aim/web/api/experiments/pydantic_models.py)
- [aim/web/api/experiments/views.py](aim/web/api/experiments/views.py)
- [aim/web/api/runs/pydantic_models.py](aim/web/api/runs/pydantic_models.py)
- [aim/web/api/runs/utils.py](aim/web/api/runs/utils.py)
- [aim/web/api/runs/views.py](aim/web/api/runs/views.py)
- [aim/web/api/tags/pydantic_models.py](aim/web/api/tags/pydantic_models.py)
- [aim/web/api/tags/views.py](aim/web/api/tags/views.py)
- [aim/web/ui/src/components/RunCreatorBox/RunCreatorBox.d.ts](aim/web/ui/src/components/RunCreatorBox/RunCreatorBox.d.ts)
- [aim/web/ui/src/components/RunCreatorBox/RunCreatorBox.scss](aim/web/ui/src/components/RunCreatorBox/RunCreatorBox.scss)
- [aim/web/ui/src/components/RunCreatorBox/RunCreatorBox.tsx](aim/web/ui/src/components/RunCreatorBox/RunCreatorBox.tsx)
- [aim/web/ui/src/components/RunCreatorBox/index.ts](aim/web/ui/src/components/RunCreatorBox/index.ts)
- [aim/web/ui/src/pages/RunDetail/RunDetail.scss](aim/web/ui/src/pages/RunDetail/RunDetail.scss)
- [aim/web/ui/src/pages/RunDetail/RunDetail.tsx](aim/web/ui/src/pages/RunDetail/RunDetail.tsx)
- [aim/web/ui/src/pages/RunDetail/RunDetailMetricsAndSystemTab.tsx](aim/web/ui/src/pages/RunDetail/RunDetailMetricsAndSystemTab.tsx)
- [aim/web/ui/src/pages/RunDetail/RunDetailParamsTab.tsx](aim/web/ui/src/pages/RunDetail/RunDetailParamsTab.tsx)
- [aim/web/ui/src/pages/RunDetail/RunMetricCard.tsx](aim/web/ui/src/pages/RunDetail/RunMetricCard.tsx)
- [aim/web/ui/src/pages/RunDetail/RunOverviewTab/components/RunOverviewSidebar/RunOverviewSidebar.tsx](aim/web/ui/src/pages/RunDetail/RunOverviewTab/components/RunOverviewSidebar/RunOverviewSidebar.tsx)
- [aim/web/ui/src/pages/RunDetail/RunSelectPopoverContent.tsx](aim/web/ui/src/pages/RunDetail/RunSelectPopoverContent.tsx)
- [aim/web/ui/src/pages/RunDetail/TextsVisualizer/TextsVisualizer.scss](aim/web/ui/src/pages/RunDetail/TextsVisualizer/TextsVisualizer.scss)
- [aim/web/ui/src/pages/RunDetail/TextsVisualizer/TextsVisualizer.tsx](aim/web/ui/src/pages/RunDetail/TextsVisualizer/TextsVisualizer.tsx)
- [aim/web/ui/src/pages/RunDetail/types.d.ts](aim/web/ui/src/pages/RunDetail/types.d.ts)
- [aim/web/ui/src/services/models/explorer/runsModelMethods.ts](aim/web/ui/src/services/models/explorer/runsModelMethods.ts)
- [aim/web/ui/src/services/models/runs/runDetailAppModel.ts](aim/web/ui/src/services/models/runs/runDetailAppModel.ts)
- [aim/web/ui/src/types/services/models/metrics/runModel.d.ts](aim/web/ui/src/types/services/models/metrics/runModel.d.ts)
- [docs/source/understanding/metric_step_hashing.md](docs/source/understanding/metric_step_hashing.md)
- [tests/api/test_run_api.py](tests/api/test_run_api.py)
- [tests/api/test_structured_data_api.py](tests/api/test_structured_data_api.py)
- [tests/utils.py](tests/utils.py)

</details>



This page documents the Run Detail page in the Aim web UI: its tabbed layout, the `runDetailAppModel` data model that coordinates all data fetching, and the component hierarchy used to render each tab. For documentation on the Explorer pages that allow searching across many runs, see [Explorer Architecture](#4.1). For the underlying API endpoints consumed by this page, see [Runs API](#5.1).

---

## Page Layout and Tab Structure

The Run Detail page lives at the URL path `/runs/:runHash/:tabKey`. It is implemented in `RunDetail` ([aim/web/ui/src/pages/RunDetail/RunDetail.tsx]()) and is a single-page view with a fixed app bar at the top, a horizontal tab bar below it, and a content panel that fills the remaining height.

The following tabs are declared in the `tabs` constant at [aim/web/ui/src/pages/RunDetail/RunDetail.tsx:83-97]():

| Tab key | Label | Content Component |
|---|---|---|
| `overview` | Overview | `RunOverviewTab` |
| `run_parameters` | Run Params | `RunDetailParamsTab` |
| `notes` | Notes | `RunDetailNotesTab` |
| `logs` | Logs | `RunLogsTab` |
| `messages` | Messages | `RunLogRecords` |
| `metrics` | Metrics | `RunDetailMetricsAndSystemTab` (isSystem=false) |
| `system` | System | `RunDetailMetricsAndSystemTab` (isSystem=true) |
| `distributions` | Distributions | `TraceVisualizationContainer` (traceType='distributions') |
| `images` | Images | `TraceVisualizationContainer` (traceType='images') |
| `audios` | Audios | `TraceVisualizationContainer` (traceType='audios') |
| `texts` | Texts | `TraceVisualizationContainer` (traceType='texts') |
| `figures` | Figures | `TraceVisualizationContainer` (traceType='figures') |
| `settings` | Settings | `RunDetailSettingsTab` |

All tab content components are loaded with `React.lazy` to avoid loading unused bundles. Each tab is a `Route` under the base `url` (e.g. `/runs/abc123/metrics`), and a `Switch` renders the matching one. If the pathname does not match any known tab key, the page redirects to `./overview`.

Sources: [aim/web/ui/src/pages/RunDetail/RunDetail.tsx:46-97](), [aim/web/ui/src/pages/RunDetail/RunDetail.tsx:131-217](), [aim/web/ui/src/pages/RunDetail/RunDetail.tsx:452-487]()

---

## Component Hierarchy

**Diagram: RunDetail Component Tree**

```mermaid
graph TD
  RunDetail["RunDetail\n(RunDetail.tsx)"]
  AppBar["AppBar\n(experiment name / run name / status)"]
  ControlPopover["ControlPopover"]
  RunSelectPopoverContent["RunSelectPopoverContent\n(RunSelectPopoverContent.tsx)"]
  TabBar["Tabs\n(Material-UI Paper + Tabs)"]
  BusyLoaderWrapper["BusyLoaderWrapper\nisRunInfoLoading"]
  Switch["React Router Switch"]

  RunOverviewTab["RunOverviewTab\n(RunOverviewTab/)"]
  RunOverviewSidebar["RunOverviewSidebar\n(RunOverviewSidebar.tsx)"]

  RunDetailParamsTab["RunDetailParamsTab\n(RunDetailParamsTab.tsx)"]
  DictVisualizer["DictVisualizer"]

  MetricsTab["RunDetailMetricsAndSystemTab\n(RunDetailMetricsAndSystemTab.tsx)"]
  RunMetricCard["RunMetricCard\n(RunMetricCard.tsx)"]
  LineChart["LineChart"]

  TraceViz["TraceVisualizationContainer\n(TraceVisualizationContainer/)"]

  RunLogsTab["RunLogsTab\n(RunLogsTab/)"]
  RunLogRecords["RunLogRecords\n(RunLogRecords/)"]
  RunDetailNotesTab["RunDetailNotesTab\n(RunDetailNotesTab/)"]
  RunDetailSettingsTab["RunDetailSettingsTab\n(RunDetailSettingsTab/)"]

  RunDetail --> AppBar
  AppBar --> ControlPopover
  ControlPopover --> RunSelectPopoverContent
  RunDetail --> TabBar
  RunDetail --> BusyLoaderWrapper
  BusyLoaderWrapper --> Switch

  Switch --> RunOverviewTab
  RunOverviewTab --> RunOverviewSidebar

  Switch --> RunDetailParamsTab
  RunDetailParamsTab --> DictVisualizer

  Switch --> MetricsTab
  MetricsTab --> RunMetricCard
  RunMetricCard --> LineChart

  Switch --> TraceViz

  Switch --> RunLogsTab
  Switch --> RunLogRecords
  Switch --> RunDetailNotesTab
  Switch --> RunDetailSettingsTab
```

Sources: [aim/web/ui/src/pages/RunDetail/RunDetail.tsx:46-82](), [aim/web/ui/src/pages/RunDetail/RunDetail.tsx:277-497]()

---

## `runDetailAppModel` — State and Methods

`runDetailAppModel` is the sole data model for the Run Detail page. It is created using the `createModel` factory and lives at [aim/web/ui/src/services/models/runs/runDetailAppModel.ts](). The `RunDetail` component subscribes to it via `useModel(runDetailAppModel)`.

### Initial State

```
isRunInfoLoading:          true
isExperimentsLoading:      false
isRunBatchLoading:         false
isRunsOfExperimentLoading: false
isRunLogsLoading:          false
isLoadMoreButtonShown:     true
```

After `getRunInfo` resolves, the model also holds:

| State key | Source |
|---|---|
| `runParams` | `data.params` from `/info/` endpoint |
| `runTraces` | `data.traces` from `/info/` endpoint |
| `runInfo` | `data.props` from `/info/` endpoint |
| `runArtifacts` | `data.artifacts` from `/info/` endpoint |
| `experimentId` | `data.props.experiment.id` |
| `experimentsData` | list of all experiments from experiments endpoint |
| `runsOfExperiment` | paginated list of runs from the active experiment |
| `runMetricsBatch` | processed user metrics (not system) |
| `runSystemBatch` | processed system metrics (names starting with `__system__`) |
| `runLogs` | map of `{ [step]: { index, value } }` for terminal logs |
| `updatedLogsCount` | new log lines added in the last fetch |
| `notifyData` | array of active `INotification` toasts |

Sources: [aim/web/ui/src/services/models/runs/runDetailAppModel.ts:26-33](), [aim/web/ui/src/services/models/runs/runDetailAppModel.ts:66-89](), [aim/web/ui/src/services/models/runs/runDetailAppModel.ts:198-246]()

### Model Methods

| Method | Description |
|---|---|
| `initialize()` | Calls `model.init()` to reset state |
| `getRunInfo(runHash)` | Fetches `GET /{run_id}/info/`, populates `runParams`, `runTraces`, `runInfo`, `runArtifacts` |
| `getExperimentsData()` | Fetches all experiments, alphabetically sorted, sets `experimentsData` |
| `getRunsOfExperiment(id, params?, isLoadMore?)` | Fetches paginated runs for an experiment, supports append-on-load-more |
| `getRunMetricsBatch(body, runHash)` | Fetches `POST /{run_id}/metric/get-batch/`, calls `processRunBatchData` |
| `getRunLogs({runHash, record_range?, isLiveUpdate?, isLoadMore?})` | Streams `GET /{run_id}/logs/`, decodes binary pairs |
| `archiveRun(id, archived)` | Calls archive endpoint, updates `runInfo.archived` in state |
| `deleteRun(id, successCallback)` | Calls delete endpoint, invokes callback on success |
| `editRunNameAndDescription(id, name, description, archived)` | Updates run props, sets `runInfo.name` and `runInfo.description` in state |
| `editTags(tags)` | Synchronously updates `runInfo.tags` in model state |
| `onNotificationAdd(notification)` | Appends to `notifyData`, auto-removes after 3 seconds |
| `onNotificationDelete(id)` | Removes notification by id from `notifyData` |

Sources: [aim/web/ui/src/services/models/runs/runDetailAppModel.ts:41-403]()

### `processRunBatchData`

[aim/web/ui/src/services/models/runs/runDetailAppModel.ts:123-165]()

This internal function separates a batch of metric records into `runMetricsBatch` (user metrics) and `runSystemBatch` (system metrics). System metrics have names that start with `__system__`. Both lists are alphabetically sorted by `sortKey` (`name + context`) and de-duplicated by `sortKey`.

---

## API Interactions

**Diagram: runDetailAppModel API Call Map**

```mermaid
sequenceDiagram
  participant RunDetail as "RunDetail\n(component)"
  participant Model as "runDetailAppModel"
  participant RunsAPI as "runs_router\n(aim/web/api/runs/views.py)"
  participant ExperimentsAPI as "experiment_router\n(aim/web/api/experiments/views.py)"

  RunDetail->>Model: initialize()
  RunDetail->>Model: getRunInfo(runHash)
  Model->>RunsAPI: GET /{run_id}/info/?sequence=...
  RunsAPI-->>Model: {params, traces, props, artifacts}
  Model-->>RunDetail: runParams, runTraces, runInfo

  RunDetail->>Model: getExperimentsData()
  Model->>ExperimentsAPI: GET /experiments/
  ExperimentsAPI-->>Model: [{id, name, ...}]
  Model-->>RunDetail: experimentsData

  Note over RunDetail: User opens Metrics tab
  RunDetail->>Model: getRunMetricsBatch(visibleMetrics, runHash)
  Model->>RunsAPI: POST /{run_id}/metric/get-batch/
  RunsAPI-->>Model: [{name, context, values, iters}]
  Model-->>RunDetail: runMetricsBatch / runSystemBatch

  Note over RunDetail: User opens Logs tab
  RunDetail->>Model: getRunLogs({runHash})
  Model->>RunsAPI: GET /{run_id}/logs/ (streaming)
  RunsAPI-->>Model: encoded binary stream
  Model-->>RunDetail: runLogs

  Note over RunDetail: User opens run selector
  RunDetail->>Model: getRunsOfExperiment(experimentId)
  Model->>ExperimentsAPI: GET /experiments/{exp_id}/runs/?limit=10
  ExperimentsAPI-->>Model: {id, runs: [...]}
  Model-->>RunDetail: runsOfExperiment
```

Sources: [aim/web/ui/src/services/models/runs/runDetailAppModel.ts:45-121](), [aim/web/ui/src/pages/RunDetail/RunDetail.tsx:252-269](), [aim/web/api/runs/views.py:147-172]()

---

## App Bar

The app bar contains:

- **Experiment + Run name** displayed as a breadcrumb (`ExperimentName / RunName`). The experiment name links to the experiment page. Clicking anywhere on the breadcrumb opens `RunSelectPopoverContent`.
- **Status badge** (`StatusLabel`): "In Progress" (green) when `runInfo.end_time` is null, "Finished" (amber) otherwise.
- **Creation time and duration** formatted with `moment` and `processDurationTime`.
- **Explore button** (`CompareSelectedRunsPopover`): pre-fills a query `run.hash == "<runHash>"` to open the current run in a Metrics or Params Explorer.
- **Edit icon** (pencil): navigates to `./settings`.

Sources: [aim/web/ui/src/pages/RunDetail/RunDetail.tsx:280-428]()

---

## `RunSelectPopoverContent`

[aim/web/ui/src/pages/RunDetail/RunSelectPopoverContent.tsx]()

This popover renders inside `ControlPopover` when the breadcrumb is clicked. It has a two-panel layout:

- **Left panel – Experiments**: Lists all experiments from `experimentsData`. Clicking an experiment calls `getRunsOfExperiment(experiment.id)` to load its runs.
- **Right panel – Runs**: Lists runs of the selected experiment, ordered by `creation_time` descending. Each run entry is a `NavLink` that replaces the current `runHash` in `pathname`, navigating to the selected run while preserving the active tab. A "Load More" button triggers `getRunsOfExperiment` with an `offset` of the last run's `run_id`, appending to the existing list.

Sources: [aim/web/ui/src/pages/RunDetail/RunSelectPopoverContent.tsx:24-218](), [aim/web/ui/src/pages/RunDetail/RunSelectPopoverContent.tsx:39-69]()

---

## Tab Components

### Overview Tab — `RunOverviewTab` + `RunOverviewSidebar`

`RunOverviewTab` is a compound component that renders the run params tree on the left and the `RunOverviewSidebar` on the right.

`RunOverviewSidebar` ([aim/web/ui/src/pages/RunDetail/RunOverviewTab/components/RunOverviewSidebar/RunOverviewSidebar.tsx]()) contains:

- **Information section**: creation date, time, duration, and run hash (with copy-to-clipboard).
- **Tags section**: `AttachedTagsList` component. Tag changes call `runDetailAppModel.editTags` to synchronously update state.
- **Description section**: collapsible text with "See more / See less" when the box exceeds `CLOSED_DESCRIPTION_BOX_MAX_HEIGHT` (72px).
- **Creator section**: avatar + username + email, shown only when `info.creator` is present.
- **Insights section**: links to every data tab with a count badge. System metrics are separated from user metrics by checking `m.name.startsWith('__system__')`.

The insights list is computed from the `traces` object:

| Insight name | Count source |
|---|---|
| Notes | `info.notes` |
| Metrics | `traces.metric.length` minus system metrics |
| System | number of `traces.metric` entries starting with `__system__` |
| Distributions | `traces.distributions.length` |
| Images | `traces.images.length` |
| Audios | `traces.audios.length` |
| Texts | `traces.texts.length` |
| Figures | `traces.figures.length` |

Sources: [aim/web/ui/src/pages/RunDetail/RunOverviewTab/components/RunOverviewSidebar/RunOverviewSidebar.tsx:54-101](), [aim/web/ui/src/pages/RunDetail/RunOverviewTab/components/RunOverviewSidebar/RunOverviewSidebar.tsx:115-265]()

---

### Metrics and System Tabs — `RunDetailMetricsAndSystemTab`

[aim/web/ui/src/pages/RunDetail/RunDetailMetricsAndSystemTab.tsx]()

Both the **Metrics** and **System** tabs render `RunDetailMetricsAndSystemTab`. The `isSystem` boolean prop controls which subset of `runTraces.metric` is shown: system metrics (name starts with `__system__`) or user metrics.

**Lazy loading via `IntersectionObserver`:**

Metric data is not all loaded at once. An `IntersectionObserver` is attached to the scroll container. When a `RunMetricCard` div enters the viewport, its `data-name` and `data-context` attributes are read. If that metric is not yet in `runBatch`, it is added to `visibleMetrics`. A 100ms debounce timer then calls `runDetailAppModel.getRunMetricsBatch(visibleMetrics, runHash)`, which hits `POST /{run_id}/metric/get-batch/`.

**Pinned metrics:**

Metrics can be pinned to always appear first. Pinned state is stored server-side via `projectsModel.setPinnedSequences`. Pinned metrics are read from `projectsData.pinnedSequences` (from `projectsModel`) and matched by name + context string.

Sources: [aim/web/ui/src/pages/RunDetail/RunDetailMetricsAndSystemTab.tsx:46-159](), [aim/web/ui/src/pages/RunDetail/RunDetailMetricsAndSystemTab.tsx:174-250]()

---

### `RunMetricCard`

[aim/web/ui/src/pages/RunDetail/RunMetricCard.tsx]()

Each metric card renders as a card with:

- A **pin button** (top-right) that calls `togglePin(metric, isPinned)`.
- A `LineChart` displaying `batch.iters` on the x-axis and `batch.values` on the y-axis, or a `Spinner` while data is loading.
- The **metric name** below the chart. System metric names are re-formatted via `formatSystemMetricName`.
- **Context badges** rendered from `contextToString(batch.context).split(',')`.

The card uses a `ref` to register itself with the parent's `IntersectionObserver`, enabling the lazy-fetch pattern described above.

Sources: [aim/web/ui/src/pages/RunDetail/RunMetricCard.tsx:17-113]()

---

### Params Tab — `RunDetailParamsTab`

[aim/web/ui/src/pages/RunDetail/RunDetailParamsTab.tsx]()

Renders the run's hyperparameters using `DictVisualizer`. The `__system_params` key is explicitly excluded via `_.omit(runParams, '__system_params')`. Shows an `IllustrationBlock` placeholder if `runParams` is empty.

Sources: [aim/web/ui/src/pages/RunDetail/RunDetailParamsTab.tsx:15-48]()

---

### Trace Visualization Tabs — `TraceVisualizationContainer`

The tabs for **Distributions**, **Images**, **Audios**, **Texts**, and **Figures** all use `TraceVisualizationContainer`. It receives `runHash`, `traceType`, and `traceInfo` as props and handles fetching the sequence data for the specific object type. The container internally renders a type-specific visualizer.

**`TextsVisualizer`** ([aim/web/ui/src/pages/RunDetail/TextsVisualizer/TextsVisualizer.tsx]()) renders text sequences as a table using `DataList` with columns `step`, `index`, and `text`. The `text` column renders inside a `<pre>` tag and the table is searchable by the `text` field.

Sources: [aim/web/ui/src/pages/RunDetail/TextsVisualizer/TextsVisualizer.tsx:12-63](), [aim/web/ui/src/pages/RunDetail/RunDetail.tsx:172-207]()

---

### Logs Tab — `RunLogsTab`

Uses `runDetailAppModel.getRunLogs` which streams from `GET /{run_id}/logs/`. The model decodes the binary stream via `decodeBufferPairs` → `decodePathsVals` → `iterFoldTree` and stores the result as a step-indexed object (`runLogs`). Live updates are supported via the `isLiveUpdate` flag.

Sources: [aim/web/ui/src/services/models/runs/runDetailAppModel.ts:198-246](), [aim/web/api/runs/views.py:356-361](), [aim/web/api/runs/utils.py:362-391]()

---

### Messages Tab — `RunLogRecords`

Streams from `GET /{run_id}/log-records/` ([aim/web/api/runs/views.py:364-369]()). Log records are structured log entries (as opposed to raw terminal output). Each record includes an `is_notified` flag set based on `run.props.info.last_notification_index`.

Sources: [aim/web/api/runs/utils.py:394-430]()

---

### Settings Tab — `RunDetailSettingsTab`

[aim/web/ui/src/pages/RunDetail/RunDetailSettingsTab/RunDetailSettingsTab.tsx]()

Provides forms to:
- Edit the run's `name` and `description` via `runDetailAppModel.editRunNameAndDescription`.
- Archive / unarchive the run via `runDetailAppModel.archiveRun`.
- Delete the run via `runDetailAppModel.deleteRun`.

Sources: [aim/web/ui/src/services/models/runs/runDetailAppModel.ts:248-358]()

---

## API Endpoint Reference for This Page

The following table maps model methods to the API layer. All endpoints are defined in [aim/web/api/runs/views.py]().

| Model method | HTTP method | Path | Handler |
|---|---|---|---|
| `getRunInfo` | `GET` | `/{run_id}/info/` | `run_params_api` |
| `getRunMetricsBatch` | `POST` | `/{run_id}/metric/get-batch/` | `run_metric_batch_api` |
| `getRunLogs` | `GET` | `/{run_id}/logs/` | `get_logs_api` |
| — | `GET` | `/{run_id}/log-records/` | `get_log_records_api` |
| `archiveRun` | `POST` | `/archive-batch/` | `archive_runs_batch_api` |
| `deleteRun` | `DELETE` | `/{run_id}/` | `delete_run_api` |
| `editRunNameAndDescription` | `PUT` | `/{run_id}/` | `update_run_properties_api` |
| `getExperimentsData` | `GET` | `/experiments/` | `get_experiments_list_api` |
| `getRunsOfExperiment` | `GET` | `/experiments/{exp_id}/runs/` | `get_experiment_runs_api` |

**`run_params_api` response shape** (defined in `RunInfoOut` at [aim/web/api/runs/pydantic_models.py:85-89]()):

```
{
  "params":    dict,
  "traces":    {sequence_type: [TraceOverview]},
  "props":     PropsView,
  "artifacts": [ArtifactInfo]
}
```

`get_run_artifacts` and `get_run_props` in [aim/web/api/runs/utils.py:80-112]() construct the `props` and `artifacts` fields respectively.

Sources: [aim/web/api/runs/views.py:147-172](), [aim/web/api/runs/views.py:175-180](), [aim/web/api/runs/views.py:356-369](), [aim/web/api/runs/pydantic_models.py:51-89]()

---

## Lifecycle Summary

**Diagram: RunDetail Initialization Lifecycle**

```mermaid
flowchart TD
  Mount["Component mounts\n(runHash from useParams)"]
  Init["runDetailAppModel.initialize()"]
  FetchInfo["getRunInfo(runHash)\n→ GET /{run_id}/info/"]
  FetchExps["getExperimentsData()\n→ GET /experiments/"]
  SetDocTitle["setDocumentTitle(runInfo.props.name)"]
  Redirect["redirect() → navigate to ./overview"]
  TabRender["Route renders active tab content"]

  OpenMetrics["User navigates to /metrics"]
  IntersectionObserver["IntersectionObserver fires\n(card enters viewport)"]
  FetchBatch["getRunMetricsBatch(visibleMetrics, runHash)\n→ POST /{run_id}/metric/get-batch/"]
  RenderChart["RunMetricCard renders LineChart"]

  Mount --> Init
  Mount --> FetchInfo
  Mount --> FetchExps
  Mount --> Redirect
  FetchInfo --> SetDocTitle
  Redirect --> TabRender

  TabRender --> OpenMetrics
  OpenMetrics --> IntersectionObserver
  IntersectionObserver --> FetchBatch
  FetchBatch --> RenderChart
```

Sources: [aim/web/ui/src/pages/RunDetail/RunDetail.tsx:245-275](), [aim/web/ui/src/pages/RunDetail/RunDetailMetricsAndSystemTab.tsx:76-159]()

---

# Page: API Layer

# API Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aim/cli/storage/__init__.py](aim/cli/storage/__init__.py)
- [aim/storage/migrations/versions/fbfe5c4702fb_soft_delete.py](aim/storage/migrations/versions/fbfe5c4702fb_soft_delete.py)
- [aim/storage/union.pyx](aim/storage/union.pyx)
- [aim/web/api/__init__.py](aim/web/api/__init__.py)
- [aim/web/api/experiments/pydantic_models.py](aim/web/api/experiments/pydantic_models.py)
- [aim/web/api/experiments/views.py](aim/web/api/experiments/views.py)
- [aim/web/api/projects/pydantic_models.py](aim/web/api/projects/pydantic_models.py)
- [aim/web/api/projects/views.py](aim/web/api/projects/views.py)
- [aim/web/api/runs/object_views.py](aim/web/api/runs/object_views.py)
- [aim/web/api/runs/pydantic_models.py](aim/web/api/runs/pydantic_models.py)
- [aim/web/api/runs/utils.py](aim/web/api/runs/utils.py)
- [aim/web/api/runs/views.py](aim/web/api/runs/views.py)
- [aim/web/api/tags/pydantic_models.py](aim/web/api/tags/pydantic_models.py)
- [aim/web/api/tags/views.py](aim/web/api/tags/views.py)
- [aim/web/ui/src/App.tsx](aim/web/ui/src/App.tsx)
- [aim/web/ui/src/types/services/models/projects/projectsModel.d.ts](aim/web/ui/src/types/services/models/projects/projectsModel.d.ts)
- [docs/source/understanding/metric_step_hashing.md](docs/source/understanding/metric_step_hashing.md)
- [tests/api/test_run_api.py](tests/api/test_run_api.py)
- [tests/api/test_structured_data_api.py](tests/api/test_structured_data_api.py)
- [tests/utils.py](tests/utils.py)

</details>



This page describes the structure of the Aim web API: how the FastAPI application is constructed, how routers are registered, the binary streaming response pattern used for large datasets, and the read-only mode guard. It is the entry point for the API section of this wiki.

For details on specific router groups, see:
- [Runs API](#5.1) — metric search, run info, CRUD, logs
- [Objects API](#5.2) — images, texts, audios, distributions, figures
- [Projects and Tags API](#5.3) — project info, tags, experiments

---

## Application Entry Point

The API server is a standard FastAPI ASGI application constructed by the `create_app` function in [aim/web/api/__init__.py]().

The function builds two nested FastAPI instances:

- **outer `app`**: handles CORS, mounts the inner API app and the static file app
- **inner `api_app`**: hosts all `/api/...` routes; has its own middleware stack and exception handlers

**Diagram: FastAPI Application Structure**

```mermaid
graph TD
    subgraph "outer app (FastAPI)"
        CORS["CORSMiddleware\nallow_origins=['*']"]
        subgraph "api_app mounted at /api"
            GZIP["GZipMiddleware\ncompresslevel=1"]
            CLEANUP["ResourceCleanupMiddleware"]
            EXC1["http_exception_handler"]
            EXC2["fallback_exception_handler"]
            subgraph "Routers"
                R1["/runs — runs_router"]
                R2["/projects — projects_router"]
                R3["/tags — tags_router"]
                R4["/experiments — experiment_router"]
                R5["/apps — dashboard_apps_router"]
                R6["/dashboards — dashboards_router"]
                R7["/reports — reports_router"]
            end
        end
        subgraph "static_files_app mounted at /"
            STATIC["statics_router"]
        end
    end
```

Sources: [aim/web/api/__init__.py:14-67]()

---

## Router Registration

Each router module defines an `APIRouter` instance and registers endpoint functions on it. The `create_app` function calls `add_api_routes()` (which registers media-type endpoints onto `runs_router`) and then includes each router with its URL prefix.

| Router variable | Module | URL prefix |
|---|---|---|
| `runs_router` | `aim/web/api/runs/views.py` | `/api/runs` |
| `projects_router` | `aim/web/api/projects/views.py` | `/api/projects` |
| `tags_router` | `aim/web/api/tags/views.py` | `/api/tags` |
| `experiment_router` | `aim/web/api/experiments/views.py` | `/api/experiments` |
| `dashboard_apps_router` | `aim/web/api/dashboard_apps/views.py` | `/api/apps` |
| `dashboards_router` | `aim/web/api/dashboards/views.py` | `/api/dashboards` |
| `reports_router` | `aim/web/api/reports/views.py` | `/api/reports` |

The `add_api_routes()` function in [aim/web/api/runs/views.py:372-377]() calls `register_endpoints` on five `CustomObjectApiConfig` subclasses, which dynamically mount media-type search, batch, and blob endpoints onto `runs_router`:

```
ImageApiConfig.register_endpoints(runs_router)
TextApiConfig.register_endpoints(runs_router)
DistributionApiConfig.register_endpoints(runs_router)
AudioApiConfig.register_endpoints(runs_router)
FigureApiConfig.register_endpoints(runs_router)
```

Sources: [aim/web/api/__init__.py:49-57](), [aim/web/api/runs/views.py:372-377]()

---

## Middleware Stack

**Diagram: Request Processing Pipeline**

```mermaid
sequenceDiagram
    participant "Client (Browser/UI)"
    participant "CORSMiddleware"
    participant "GZipMiddleware"
    participant "ResourceCleanupMiddleware"
    participant "Route handler"
    participant "Storage (RocksDB/SQLite)"

    "Client (Browser/UI)" ->> "CORSMiddleware": HTTP request
    "CORSMiddleware" ->> "GZipMiddleware": forward
    "GZipMiddleware" ->> "ResourceCleanupMiddleware": forward
    "ResourceCleanupMiddleware" ->> "Route handler": forward
    "Route handler" ->> "Storage (RocksDB/SQLite)": read data
    "Storage (RocksDB/SQLite)" -->> "Route handler": data
    "Route handler" -->> "ResourceCleanupMiddleware": StreamingResponse or JSONResponse
    "ResourceCleanupMiddleware" -->> "GZipMiddleware": cleanup resources after response
    "GZipMiddleware" -->> "Client (Browser/UI)": compressed response
```

`GZipMiddleware` is applied at `compresslevel=1` to balance compression speed against CPU cost. `ResourceCleanupMiddleware` ensures that any database session or repository handle opened during request processing is released after the response is fully sent — this is especially important for streaming responses, which may hold resources open for the full duration of the stream.

Sources: [aim/web/api/__init__.py:38-42]()

---

## Streaming Response Pattern

Endpoints that return potentially large datasets (metric search, run search, media search, active runs, logs) use FastAPI's `StreamingResponse` with an async generator. Rather than waiting for all data to be assembled, each item is encoded and yielded as it is produced.

### Wire Format

The `collect_streamable_data` function in [aim/web/api/runs/utils.py:156-158]() defines the binary framing format. Each key-value pair is written as:

```
[4-byte unsigned int: key length][key bytes][4-byte unsigned int: value length][value bytes]
```

The UI side decodes this stream chunk by chunk. The `decode_encoded_tree_stream` helper in [tests/utils.py:19-53]() illustrates the decoding logic and is used in tests.

Actual data encoding is handled by `encode_tree` (from `aim.storage.treeutils`), which serializes Python dicts into the `(bytes_key, bytes_value)` pairs consumed by `collect_streamable_data`.

### Async Generator Structure

**Diagram: Streaming Response Data Flow**

```mermaid
graph TD
    H["Route handler\ne.g. run_metric_search_api"]
    SC["StreamingResponse(streamer)"]
    G["async generator\ne.g. metric_search_result_streamer"]
    QSC["QuerySequenceCollection\nor QueryRunSequenceCollection"]
    E["encode_tree()"]
    C["collect_streamable_data()"]
    B["bytes chunk yielded to client"]

    H --> SC
    SC --> G
    G --> QSC
    QSC -->|"iter_runs()"| G
    G --> E
    E --> C
    C --> B
```

A representative async generator, `metric_search_result_streamer` in [aim/web/api/runs/utils.py:194-257](), iterates over a `SequenceCollection`, calls `await asyncio.sleep(ASYNC_SLEEP_INTERVAL)` between iterations to allow the event loop to remain responsive (see the reference comment at [aim/web/api/runs/utils.py:34-35]()), encodes each run's data with `encode_tree`, and yields the binary blob.

`ASYNC_SLEEP_INTERVAL` is set to `0.00001` to simulate cooperative async yielding, since storage reads are synchronous.

### Progress Reporting

All major streamers accept a `report_progress` boolean. When `True`, they periodically yield progress records keyed with a pattern like `progress_{n}`. Progress keys include a `PROGRESS_KEY_SUFFIX` — a 2000-character random string — to prevent HTTP/gzip buffering from delaying delivery of progress events to the client [aim/web/api/runs/utils.py:30-30]().

The reporting interval is controlled by `AIM_PROGRESS_REPORT_INTERVAL` from `aim.web.configs`.

Sources: [aim/web/api/runs/utils.py:156-158](), [aim/web/api/runs/utils.py:194-257](), [aim/web/api/runs/utils.py:260-304]()

---

## Read-Only Mode Guard

Write endpoints are decorated with `@check_read_only` from `aim.web.api.utils`. When the server is started in read-only mode, this decorator causes the endpoint to return an HTTP error before executing the handler body. Endpoints affected include:

- `PUT /{run_id}/` (update run properties)
- `DELETE /{run_id}/` (delete run)
- `POST /delete-batch/`
- `POST /archive-batch/`
- `DELETE /{exp_id}/` (delete experiment)
- `PUT /{exp_id}/` (update experiment)

Read-only endpoints (search, info retrieval, listing) are unaffected.

Sources: [aim/web/api/runs/views.py:184-184](), [aim/web/api/runs/views.py:228-228](), [aim/web/api/runs/views.py:240-240](), [aim/web/api/experiments/views.py:87-87]()

---

## Shared Utilities

### `get_project_repo()`

Most route handlers begin by calling `get_project_repo()` from [aim/web/api/runs/utils.py:440-442](), which instantiates a `Project`, verifies it exists (raising HTTP 404 otherwise), and returns `project.repo`. This provides a consistent read-only `Repo` handle for storage access.

### `get_run_or_404()`

[aim/web/api/runs/utils.py:38-46]() retrieves a `Run` by hash from the repo, raising HTTP 404 if it does not exist.

### `checked_query()`

[aim/web/api/runs/utils.py:445-462]() strips and validates an AimQL query string using `syntax_error_check`. If parsing fails, it raises HTTP 400 with structured error details (statement, line number, offset).

### `convert_nan_and_inf_to_str()`

[aim/web/api/runs/utils.py:57-70]() recursively walks a dict/list/value tree and replaces `float('nan')`, `float('inf')`, and `float('-inf')` with their string equivalents. This is applied to run info responses before JSON serialization, since JSON does not support these values natively.

### `numpy_to_encodable()`

[aim/web/api/runs/utils.py:115-128]() converts a NumPy array to a dict with `type`, `shape`, `dtype`, and `blob` fields, where `blob` contains the raw `float64` byte representation. This dict is what the UI decodes to reconstruct metric value arrays.

Sources: [aim/web/api/runs/utils.py:38-46](), [aim/web/api/runs/utils.py:57-70](), [aim/web/api/runs/utils.py:115-128](), [aim/web/api/runs/utils.py:440-470]()

---

## Pydantic Response Models

Each router module has a corresponding `pydantic_models.py` file that defines request and response shapes used for validation and OpenAPI schema generation.

| Module | Pydantic models file |
|---|---|
| `aim/web/api/runs/views.py` | `aim/web/api/runs/pydantic_models.py` |
| `aim/web/api/projects/views.py` | `aim/web/api/projects/pydantic_models.py` |
| `aim/web/api/tags/views.py` | `aim/web/api/tags/pydantic_models.py` |
| `aim/web/api/experiments/views.py` | `aim/web/api/experiments/pydantic_models.py` |

Key models from `aim/web/api/runs/pydantic_models.py`:

| Model | Purpose |
|---|---|
| `EncodedNumpyArray` | Represents a NumPy array transferred as raw bytes with type/shape metadata |
| `TraceFullView` | Full metric trace: values, iters, epochs, timestamps, x-axis alignment |
| `PropsView` | Run metadata: name, experiment, tags, times, archived status |
| `RunInfoOut` | Response body for `GET /{run_id}/info/` |
| `RunMetricSearchApiOut` | Streaming response model for metric search (documented type only) |
| `RunSearchApiOut` | Streaming response model for run search |
| `StructuredRunUpdateIn` | Request body for `PUT /{run_id}/` |
| `QuerySyntaxErrorOut` | Error response for invalid AimQL queries |
| `ObjectSearchRunView` | Response for media-type search endpoints |

Sources: [aim/web/api/runs/pydantic_models.py:1-240](), [aim/web/api/projects/pydantic_models.py:1-43](), [aim/web/api/tags/pydantic_models.py:1-46](), [aim/web/api/experiments/pydantic_models.py:1-51]()

---

## Object (Media) API Architecture

Media endpoints are not hard-coded in `views.py` — they are generated at startup by `CustomObjectApiConfig.register_endpoints()` in [aim/web/api/runs/object_views.py:44-124]().

**Diagram: CustomObjectApiConfig Class Hierarchy and Generated Routes**

```mermaid
graph TD
    BASE["CustomObjectApiConfig\nregister_endpoints(router)"]
    IMG["ImageApiConfig\nsequence_type=Images\nresolve_blobs=False"]
    TXT["TextApiConfig\nsequence_type=Texts\nresolve_blobs=True"]
    DIST["DistributionApiConfig\nsequence_type=Distributions\nresolve_blobs=True"]
    AUD["AudioApiConfig\nsequence_type=Audios\nresolve_blobs=False"]
    FIG["FigureApiConfig\nsequence_type=Figures\nresolve_blobs=True"]

    BASE --> IMG
    BASE --> TXT
    BASE --> DIST
    BASE --> AUD
    BASE --> FIG

    IMG -->|"registers"| R1["/search/images/\n/{run_id}/images/get-batch/\n/images/get-batch"]
    TXT -->|"registers"| R2["/search/texts/\n/{run_id}/texts/get-batch/"]
    DIST -->|"registers"| R3["/search/distributions/\n/{run_id}/distributions/get-batch/"]
    AUD -->|"registers"| R4["/search/audios/\n/{run_id}/audios/get-batch/\n/audios/get-batch"]
    FIG -->|"registers"| R5["/search/figures/\n/{run_id}/figures/get-batch/"]
```

When `resolve_blobs=False`, a separate `POST /{seq_name}/get-batch` endpoint is also registered for fetching raw blob data by URI via `get_blobs_batch`. When `resolve_blobs=True`, the blob bytes are inlined into the response directly.

Sources: [aim/web/api/runs/object_views.py:32-182]()

---

# Page: Runs API

# Runs API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aim/cli/runs/commands.py](aim/cli/runs/commands.py)
- [aim/cli/runs/utils.py](aim/cli/runs/utils.py)
- [aim/cli/storage/__init__.py](aim/cli/storage/__init__.py)
- [aim/cli/storage/commands.py](aim/cli/storage/commands.py)
- [aim/cli/up/commands.py](aim/cli/up/commands.py)
- [aim/ext/transport/remote_resource.py](aim/ext/transport/remote_resource.py)
- [aim/sdk/index_manager.py](aim/sdk/index_manager.py)
- [aim/sdk/repo.py](aim/sdk/repo.py)
- [aim/sdk/run.py](aim/sdk/run.py)
- [aim/storage/locking.py](aim/storage/locking.py)
- [aim/storage/rockscontainer.pyx](aim/storage/rockscontainer.pyx)
- [aim/storage/structured/sql_engine/utils.py](aim/storage/structured/sql_engine/utils.py)
- [aim/web/api/experiments/pydantic_models.py](aim/web/api/experiments/pydantic_models.py)
- [aim/web/api/experiments/views.py](aim/web/api/experiments/views.py)
- [aim/web/api/projects/project.py](aim/web/api/projects/project.py)
- [aim/web/api/runs/pydantic_models.py](aim/web/api/runs/pydantic_models.py)
- [aim/web/api/runs/utils.py](aim/web/api/runs/utils.py)
- [aim/web/api/runs/views.py](aim/web/api/runs/views.py)
- [aim/web/api/tags/pydantic_models.py](aim/web/api/tags/pydantic_models.py)
- [aim/web/api/tags/views.py](aim/web/api/tags/views.py)
- [aim/web/api/utils.py](aim/web/api/utils.py)
- [aim/web/configs.py](aim/web/configs.py)
- [docs/source/understanding/metric_step_hashing.md](docs/source/understanding/metric_step_hashing.md)
- [tests/api/test_run_api.py](tests/api/test_run_api.py)
- [tests/api/test_structured_data_api.py](tests/api/test_structured_data_api.py)
- [tests/utils.py](tests/utils.py)

</details>



This page documents all HTTP endpoints registered on `runs_router` in [aim/web/api/runs/views.py](). These endpoints serve the web UI's Explorer and Run Detail pages and expose search, metadata read/write, deletion, archival, and log streaming operations for runs stored in an Aim repository.

For tracked media objects (images, texts, audio, distributions, figures) surfaced through the same router, see [Objects API](#5.2). For the projects, tags, and experiments endpoints, see [Projects and Tags API](#5.3).

---

## Router Registration

`runs_router` is an instance of the local `APIRouter` wrapper (defined in [aim/web/api/utils.py:40-56]()), which automatically registers both trailing-slash and non-trailing-slash variants of each route. The router is mounted under the `/api/runs` prefix by the main FastAPI application.

At module load time, `add_api_routes()` ([aim/web/api/runs/views.py:372-377]()) attaches the media-object endpoints (`ImageApiConfig`, `TextApiConfig`, etc.) to the same router.

**Diagram: Router and its endpoint groupings**

```mermaid
graph TD
  runs_router["runs_router\n(APIRouter)"]

  subgraph "Search / Query"
    A["GET /search/run/\nrun_search_api"]
    B["GET /search/metric/\nrun_metric_search_api"]
    C["POST /search/metric/align/\nrun_metric_custom_align_api"]
    D["GET /active/\nget_active_runs_api"]
  end

  subgraph "Run Info & Metrics"
    E["GET /{run_id}/info/\nrun_params_api"]
    F["POST /{run_id}/metric/get-batch/\nrun_metric_batch_api"]
  end

  subgraph "Mutation"
    G["PUT /{run_id}/\nupdate_run_properties_api"]
    H["DELETE /{run_id}/\ndelete_run_api"]
    I["POST /delete-batch/\ndelete_runs_batch_api"]
    J["POST /archive-batch/\narchive_runs_batch_api"]
    K["POST /{run_id}/tags/new/\nadd_run_tag_api"]
    L["DELETE /{run_id}/tags/{tag_id}/\nremove_run_tag_api"]
  end

  subgraph "Notes"
    N1["GET /{run_id}/note/\nlist_note_api"]
    N2["POST /{run_id}/note/\ncreate_note_api"]
    N3["GET /{run_id}/note/{_id}\nget_note_api"]
    N4["PUT /{run_id}/note/{_id}\nupdate_note_api"]
    N5["DELETE /{run_id}/note/{_id}\ndelete_note_api"]
  end

  subgraph "Log Streaming"
    L1["GET /{run_id}/logs/\nget_logs_api"]
    L2["GET /{run_id}/log-records/\nget_log_records_api"]
  end

  subgraph "Media Objects"
    M["add_api_routes()\nImageApiConfig\nTextApiConfig\nDistributionApiConfig\nAudioApiConfig\nFigureApiConfig"]
  end

  runs_router --> A & B & C & D
  runs_router --> E & F
  runs_router --> G & H & I & J & K & L
  runs_router --> N1 & N2 & N3 & N4 & N5
  runs_router --> L1 & L2
  runs_router --> M
```

Sources: [aim/web/api/runs/views.py:56-377]()

---

## Streaming Response Mechanism

Most search and log endpoints return a `StreamingResponse` rather than a standard JSON body. This is necessary because the result set can be arbitrarily large and results are produced incrementally run-by-run.

### Binary Frame Format

Each chunk yielded by an async generator is a sequence of binary-encoded key-value frames. The `collect_streamable_data()` function in [aim/web/api/runs/utils.py:156-158]() packs frames as:

```
[4-byte uint key_len][key bytes][4-byte uint val_len][value bytes]
```

Keys and values are produced by `encode_tree()` from `aim.storage.treeutils`. The client accumulates frames and calls `decode_tree()` to reconstruct a Python dict.

### Async Yielding

Each streamer uses `await asyncio.sleep(ASYNC_SLEEP_INTERVAL)` (`ASYNC_SLEEP_INTERVAL = 0.00001`) between iterations ([aim/web/api/runs/utils.py:35]()) to prevent blocking the event loop, as described in [FastAPI issue #4146](https://github.com/tiangolo/fastapi/issues/4146).

### Progress Reporting

While iterating runs, streamers periodically emit a progress frame so the UI can show a progress bar. Progress is emitted when:
- More than `AIM_PROGRESS_REPORT_INTERVAL` seconds (0.5 s, defined in [aim/web/configs.py:11]()) have elapsed since the last progress report, **or**
- After each run is processed.

A progress frame has a key of the form `progress_N` (or `progress_N_{PROGRESS_KEY_SUFFIX}` for time-interval reports) and a value of `(current, total)`. The long suffix in `PROGRESS_KEY_SUFFIX` ([aim/web/api/runs/utils.py:30]()) prevents gzip compression from buffering the small frame before sending it.

**Diagram: Streaming data flow from storage to client**

```mermaid
sequenceDiagram
  participant UI as "React UI"
  participant V as "views.py\n(FastAPI endpoint)"
  participant S as "utils.py\n(async streamer)"
  participant SDK as "QuerySequenceCollection\n/ Repo"
  participant DB as "RocksDB / SQLite"

  UI->>V: "GET /search/run/?q=..."
  V->>SDK: "QueryRunSequenceCollection(repo, query, ...)"
  V->>S: "run_search_result_streamer(runs, ...)"
  V-->>UI: "StreamingResponse (async generator)"
  loop "for each run"
    S->>SDK: "runs.iter_runs()"
    SDK->>DB: "read meta / sequences"
    DB-->>SDK: "run data"
    SDK-->>S: "run_trace_collection, progress"
    S->>S: "encode_tree(run_dict)"
    S->>S: "collect_streamable_data(encoded)"
    S-->>UI: "binary chunk (frames)"
    S-->>UI: "progress frame"
  end
```

Sources: [aim/web/api/runs/utils.py:156-304](), [aim/web/api/runs/views.py:62-89](), [aim/web/configs.py:11]()

---

## NaN and Inf Encoding

JSON does not support `NaN`, `Infinity`, or `-Infinity`. The `convert_nan_and_inf_to_str()` function ([aim/web/api/runs/utils.py:57-70]()) recursively walks dicts, tuples, and lists and replaces:

| Python value | JSON string |
|---|---|
| `float('inf')` | `"inf"` |
| `float('-inf')` | `"-inf"` |
| `float('nan')` | `"NaN"` |

This is applied to the full response dict in `run_params_api` before returning it ([aim/web/api/runs/views.py:169]()).

For the metric streaming endpoints, `numpy_to_encodable()` ([aim/web/api/runs/utils.py:115-128]()) serializes a NumPy array to a dict with `type`, `shape`, `dtype`, and a raw `blob` (little-endian float64 bytes). Object-type arrays (which can contain Python objects rather than numerics) return `None`.

---

## Common Dependencies

| Dependency | Source | Purpose |
|---|---|---|
| `get_project_repo()` | [aim/web/api/runs/utils.py:440-442]() | Returns the `Repo` instance for the mounted project path |
| `get_run_or_404(run_id)` | [aim/web/api/runs/utils.py:38-46]() | Looks up a run by hash, raises HTTP 404 if missing |
| `object_factory` (FastAPI `Depends`) | [aim/web/api/utils.py:16-23]() | Yields `repo.structured_db` for SQLite-backed operations |
| `check_read_only` | [aim/web/api/utils.py:30-37]() | Decorator that returns HTTP 403 when `AIM_READ_ONLY_UI` env var is set |
| `checked_query(q)` | [aim/web/api/runs/utils.py:445-462]() | Validates AimQL query syntax, raises HTTP 400 on `SyntaxError` |

---

## Search Endpoints

### `GET /search/run/`

Searches runs matching an AimQL expression and streams back per-run metadata.

**Handler:** `run_search_api` ([aim/web/api/runs/views.py:62-89]())  
**Streamer:** `run_search_result_streamer` ([aim/web/api/runs/utils.py:260-304]())

| Parameter | Type | Default | Description |
|---|---|---|---|
| `q` | `str` | `""` | AimQL filter expression |
| `limit` | `int` | `0` | Max runs to return; `0` = unlimited |
| `offset` | `str` | `None` | Run hash to begin after (pagination) |
| `skip_system` | `bool` | `True` | Exclude `__system_params` from params dict |
| `report_progress` | `bool` | `True` | Emit progress frames |
| `exclude_params` | `bool` | `False` | Omit `params` from the response |
| `exclude_traces` | `bool` | `False` | Omit `traces` from the response |
| `X-Timezone-Offset` | header `int` | `0` | Timezone offset in minutes for query evaluation |

**Streamed payload structure (per run):**

```
{
  "<run_hash>": {
    "props": PropsView,
    "params": dict,           # omitted if exclude_params=True
    "traces": {               # omitted if exclude_traces=True
      "metric": [TraceOverview, ...]
    }
  }
}
```

`PropsView` contains: `name`, `description`, `experiment`, `tags`, `creation_time`, `end_time`, `archived`, `active`.

The run collection is a `QueryRunSequenceCollection` with `report_mode=QueryReportMode.PROGRESS_TUPLE`.

---

### `GET /search/metric/`

Searches metric sequences matching an AimQL expression and streams back sampled metric values.

**Handler:** `run_metric_search_api` ([aim/web/api/runs/views.py:102-134]())  
**Streamer:** `metric_search_result_streamer` ([aim/web/api/runs/utils.py:194-257]())

| Parameter | Type | Default | Description |
|---|---|---|---|
| `q` | `str` | `""` | AimQL filter expression |
| `p` | `int` | `50` | Number of steps to sample per metric sequence |
| `x_axis` | `str` | `None` | Name of a metric to use as the x-axis |
| `skip_system` | `bool` | `True` | Exclude system params |
| `report_progress` | `bool` | `True` | Emit progress frames |
| `X-Timezone-Offset` | header `int` | `0` | Timezone offset |

**Streamed payload structure (per run):**

```
{
  "<run_hash>": {
    "params": dict,
    "props": PropsView,
    "traces": [
      {
        "name": str,
        "context": dict,
        "slice": [0, 0, p],
        "values": EncodedNumpyArray,
        "iters": EncodedNumpyArray,
        "epochs": EncodedNumpyArray,
        "timestamps": EncodedNumpyArray,
        "x_axis_values": EncodedNumpyArray | None,
        "x_axis_iters": EncodedNumpyArray | None,
      }
    ]
  }
}
```

`EncodedNumpyArray` has shape `{"type": "numpy", "shape": int, "dtype": "float64", "blob": bytes}`.

X-axis alignment is computed by `collect_x_axis_data()` ([aim/web/api/runs/utils.py:131-153]()), which uses `step_hash` to look up the x-axis trace value at each sampled iteration index.

---

### `POST /search/metric/align/`

Given a list of run+trace pairs, aligns them to a common x-axis metric and streams the x-axis values.

**Handler:** `run_metric_custom_align_api` ([aim/web/api/runs/views.py:92-99]())  
**Streamer:** `custom_aligned_metrics_streamer` ([aim/web/api/runs/utils.py:161-191]())

**Request body (`MetricAlignApiIn`):**

```json
{
  "align_by": "step_metric_name",
  "runs": [
    {
      "run_id": "<hash>",
      "traces": [
        {"name": "loss", "context": {"subset": "train"}, "slice": [0, 0, 100]}
      ]
    }
  ]
}
```

**Streamed payload per run:**

```
{
  "<run_hash>": [
    {
      "name": str,
      "context": dict,
      "x_axis_values": EncodedNumpyArray | None,
      "x_axis_iters": EncodedNumpyArray | None
    }
  ]
}
```

---

### `GET /active/`

Returns all runs that currently have no `end_time` set (i.e., are still in progress).

**Handler:** `get_active_runs_api` ([aim/web/api/runs/views.py:137-144]())  
**Streamer:** `run_active_result_streamer` ([aim/web/api/runs/utils.py:307-335]())

Active run hashes are discovered via `repo.list_active_runs()`, which reads the `meta/progress/` directory ([aim/sdk/repo.py:405-416]()). Each run is then opened in read-only mode and its `active` property is confirmed before streaming.

**Streamed payload per active run:**

```
{
  "<run_hash>": {
    "props": PropsView,
    "traces": {"metric": [TraceOverview, ...]}
  }
}
```

---

## Run Info and Metrics

### `GET /{run_id}/info/`

Returns a complete snapshot of a single run's metadata, trace overview, params, and artifacts. This is a standard JSON (non-streaming) response.

**Handler:** `run_params_api` ([aim/web/api/runs/views.py:147-172]())

| Parameter | Type | Default | Description |
|---|---|---|---|
| `skip_system` | `bool` | `False` | Exclude `__system_params` from params |
| `sequence` | `tuple[str]` | `()` (all) | Sequence types to include in trace overview |

**Response (`RunInfoOut`):**

```json
{
  "params": {},
  "props": {
    "name": "...", "description": "...",
    "experiment": {"id": "...", "name": "..."},
    "tags": [{"id": "...", "name": "...", "color": "...", "description": "..."}],
    "creation_time": 1700000000.0,
    "end_time": 1700001000.0,
    "archived": false,
    "active": false,
    "notes": 2
  },
  "traces": {
    "metric": [{"name": "loss", "context": {...}, "last_value": 0.01}]
  },
  "artifacts": [{"name": "...", "path": "...", "uri": "..."}]
}
```

NaN/Inf values in `params` and `traces` are converted to strings via `convert_nan_and_inf_to_str()`.

---

### `POST /{run_id}/metric/get-batch/`

Returns sampled values for a specified list of metric traces. Unlike the search endpoint, this is a direct JSON response (not streaming) and works for a single run.

**Handler:** `run_metric_batch_api` ([aim/web/api/runs/views.py:175-180]())  
**Helper:** `collect_requested_metric_traces()` ([aim/web/api/runs/utils.py:338-359]())

**Request body (`RunTracesBatchApiIn`):** Array of `{"name": str, "context": dict}`.

**Response (`RunMetricsBatchApiOut`):** Array of `{"name": str, "context": dict, "values": [float], "iters": [int]}`. NaN/Inf values in the values list are replaced with `None` ([aim/web/api/runs/utils.py:348]()).

---

## Mutation Endpoints

All mutation endpoints that modify stored data are protected by the `@check_read_only` decorator, which returns HTTP 403 when the server is started with `--read-only`.

### `PUT /{run_id}/`

Updates structured metadata for a run (name, description, experiment, archived flag).

**Handler:** `update_run_properties_api` ([aim/web/api/runs/views.py:183-199]())  
**Request body (`StructuredRunUpdateIn`):**

| Field | Type | Description |
|---|---|---|
| `name` | `str \| None` | New run name |
| `description` | `str \| None` | New run description |
| `archived` | `bool \| None` | Archive / un-archive |
| `experiment` | `str \| None` | Experiment name (creates if not exists) |

Uses `object_factory` (the SQLite `structured_db`) to find and update the run. Writes are committed within the `with factory:` context manager.

---

### `DELETE /{run_id}/`

Permanently deletes a run's data from both RocksDB and SQLite.

**Handler:** `delete_run_api` ([aim/web/api/runs/views.py:227-237]())

Delegates to `repo.delete_run(run_id)` ([aim/sdk/repo.py:466-483]()), which removes the run's index entry, chunk directories (`meta/chunks/<hash>`, `seqs/chunks/<hash>`), and the SQLite record.

---

### `POST /delete-batch/`

Deletes multiple runs by hash in a single request.

**Handler:** `delete_runs_batch_api` ([aim/web/api/runs/views.py:240-251]())  
**Request body (`RunsBatchIn`):** `List[str]` of run hashes.

Returns HTTP 400 with `{"detail": {"Remaining runs id": [...]}}` if any run fails to delete.

---

### `POST /archive-batch/`

Archives or un-archives multiple runs.

**Handler:** `archive_runs_batch_api` ([aim/web/api/runs/views.py:254-267]())  
**Request body:** `RunsBatchIn` (list of hashes).  
**Query param:** `archive: bool = True`.

---

### Tag Endpoints

| Method | Path | Handler | Description |
|---|---|---|---|
| `POST` | `/{run_id}/tags/new/` | `add_run_tag_api` | Add a tag to a run by name |
| `DELETE` | `/{run_id}/tags/{tag_id}/` | `remove_run_tag_api` | Remove a tag by UUID |

Both use `object_factory` (SQLite) and do not require `@check_read_only`.

---

## Note Endpoints

Each run can have multiple user-created notes stored in SQLite. All note endpoints use `object_factory`.

| Method | Path | Handler | Description |
|---|---|---|---|
| `GET` | `/{run_id}/note/` | `list_note_api` | Return all notes for a run |
| `POST` | `/{run_id}/note/` | `create_note_api` | Create a note (201 Created) |
| `GET` | `/{run_id}/note/{_id}` | `get_note_api` | Get a specific note by integer ID |
| `PUT` | `/{run_id}/note/{_id}` | `update_note_api` | Update note content |
| `DELETE` | `/{run_id}/note/{_id}` | `delete_note_api` | Delete a note |

A `NoteIn` body carries a single `content: str` field.

Sources: [aim/web/api/runs/views.py:270-353]()

---

## Log Streaming Endpoints

### `GET /{run_id}/logs/`

Streams captured terminal output (stdout/stderr) for a run.

**Handler:** `get_logs_api` ([aim/web/api/runs/views.py:356-361]())  
**Streamer:** `run_logs_streamer` ([aim/web/api/runs/utils.py:362-391]())

The run's terminal log sequence is retrieved via `run.get_terminal_logs()` ([aim/sdk/run.py:621-627]()). The `record_range` parameter accepts a Python-slice-style string (`start:stop`).

Default behavior when range is empty: streams the last 200 steps (`max(last_step - 200, 0)` to `last_step + 1`).

**Streamed payload:** Binary frames where key = step number and value = raw log text bytes.

---

### `GET /{run_id}/log-records/`

Streams structured log records emitted by `run.log_error()`, `run.log_warning()`, etc.

**Handler:** `get_log_records_api` ([aim/web/api/runs/views.py:364-369]())  
**Streamer:** `run_log_records_streamer` ([aim/web/api/runs/utils.py:394-430]())

Compared to `/logs/`, this endpoint additionally:
- Yields a `log_records_count` frame first.
- Includes `is_notified` in each record (whether the step is `>= last_notification_index`).

**Streamed payload:** Frames of `{step: {level, message, timestamp, is_notified, ...}}`.

---

## Data Flow Summary

**Diagram: Endpoint-to-storage mapping**

```mermaid
graph LR
  subgraph "FastAPI handlers\n(views.py)"
    SRA["run_search_api"]
    MSA["run_metric_search_api"]
    AAR["get_active_runs_api"]
    RPA["run_params_api"]
    RMB["run_metric_batch_api"]
    DRA["delete_run_api"]
    URA["update_run_properties_api"]
    NoteAPIs["note CRUD handlers"]
    LogAPIs["log streaming handlers"]
  end

  subgraph "utils.py\n(streamers / helpers)"
    RSS["run_search_result_streamer"]
    MRS["metric_search_result_streamer"]
    ARS["run_active_result_streamer"]
    CRM["collect_requested_metric_traces"]
    RLS["run_logs_streamer"]
    RLRS["run_log_records_streamer"]
    GRP["get_run_props"]
    GRPar["get_run_params"]
    GRA["get_run_artifacts"]
  end

  subgraph "SDK"
    QRSC["QueryRunSequenceCollection"]
    QSC["QuerySequenceCollection"]
    RUN["Run"]
    REPO["Repo"]
  end

  subgraph "Storage"
    RDB["RocksDB\n(meta + seqs containers)"]
    SDB["SQLite\n(structured_db)"]
  end

  SRA --> RSS --> QRSC --> RDB
  MSA --> MRS --> QSC --> RDB
  AAR --> ARS --> REPO --> RDB
  RPA --> GRP & GRPar & GRA --> RUN --> RDB
  RMB --> CRM --> RUN --> RDB
  DRA --> REPO --> RDB & SDB
  URA --> SDB
  NoteAPIs --> SDB
  LogAPIs --> RLS & RLRS --> RUN --> RDB
```

Sources: [aim/web/api/runs/views.py](), [aim/web/api/runs/utils.py](), [aim/sdk/repo.py](), [aim/sdk/run.py]()

---

## Pydantic Models Reference

Key models defined in [aim/web/api/runs/pydantic_models.py]():

| Model | Direction | Used By |
|---|---|---|
| `RunSearchApiOut` | Response | `GET /search/run/` |
| `RunMetricSearchApiOut` | Response | `GET /search/metric/` |
| `RunMetricCustomAlignApiOut` | Response | `POST /search/metric/align/` |
| `RunActiveOut` | Response | `GET /active/` |
| `RunInfoOut` | Response | `GET /{run_id}/info/` |
| `RunMetricsBatchApiOut` | Response | `POST /{run_id}/metric/get-batch/` |
| `MetricAlignApiIn` | Request | `POST /search/metric/align/` |
| `RunTracesBatchApiIn` | Request | `POST /{run_id}/metric/get-batch/` |
| `StructuredRunUpdateIn` | Request | `PUT /{run_id}/` |
| `RunsBatchIn` | Request | `/delete-batch/`, `/archive-batch/` |
| `StructuredRunAddTagIn` | Request | `POST /{run_id}/tags/new/` |
| `NoteIn` | Request | Note CRUD endpoints |
| `EncodedNumpyArray` | Embedded | Metric values in streaming responses |
| `PropsView` | Embedded | All run responses |
| `QuerySyntaxErrorOut` | Error (400) | Search endpoints |

Sources: [aim/web/api/runs/pydantic_models.py]()

---

# Page: Objects API

# Objects API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pull-request.yml](.github/workflows/pull-request.yml)
- [aim/cli/init/__init__.py](aim/cli/init/__init__.py)
- [aim/sdk/__init__.py](aim/sdk/__init__.py)
- [aim/sdk/configs.py](aim/sdk/configs.py)
- [aim/sdk/objects/__init__.py](aim/sdk/objects/__init__.py)
- [aim/sdk/objects/plugins/deeplake_dataset.py](aim/sdk/objects/plugins/deeplake_dataset.py)
- [aim/sdk/uri_service.py](aim/sdk/uri_service.py)
- [aim/storage/context.py](aim/storage/context.py)
- [aim/storage/migrations/versions/fbfe5c4702fb_soft_delete.py](aim/storage/migrations/versions/fbfe5c4702fb_soft_delete.py)
- [aim/storage/union.pyx](aim/storage/union.pyx)
- [aim/web/api/__init__.py](aim/web/api/__init__.py)
- [aim/web/api/projects/pydantic_models.py](aim/web/api/projects/pydantic_models.py)
- [aim/web/api/projects/views.py](aim/web/api/projects/views.py)
- [aim/web/api/runs/object_api_utils.py](aim/web/api/runs/object_api_utils.py)
- [aim/web/api/runs/object_views.py](aim/web/api/runs/object_views.py)
- [aim/web/ui/src/App.tsx](aim/web/ui/src/App.tsx)
- [aim/web/ui/src/types/services/models/projects/projectsModel.d.ts](aim/web/ui/src/types/services/models/projects/projectsModel.d.ts)
- [performance_tests/BASELINE](performance_tests/BASELINE)
- [performance_tests/base.py](performance_tests/base.py)
- [performance_tests/conftest.py](performance_tests/conftest.py)
- [performance_tests/sdk/test_data_collection.py](performance_tests/sdk/test_data_collection.py)
- [performance_tests/sdk/test_query.py](performance_tests/sdk/test_query.py)
- [performance_tests/sdk/utils.py](performance_tests/sdk/utils.py)
- [performance_tests/storage/__init__.py](performance_tests/storage/__init__.py)
- [performance_tests/storage/test_container_open.py](performance_tests/storage/test_container_open.py)
- [performance_tests/storage/test_iterative_access.py](performance_tests/storage/test_iterative_access.py)
- [performance_tests/storage/utils.py](performance_tests/storage/utils.py)
- [performance_tests/utils.py](performance_tests/utils.py)
- [tests/api/test_run_images_api.py](tests/api/test_run_images_api.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/integrations/test_deeplake_dataset.py](tests/integrations/test_deeplake_dataset.py)
- [tests/requirements.txt](tests/requirements.txt)

</details>



This page documents the API endpoints for retrieving tracked media objects: images, texts, audios, distributions, and figures. These endpoints are served under the `/api/runs/` prefix and are registered dynamically using the `CustomObjectApiConfig` class.

For documentation of the metric and run search endpoints, see [Runs API](#5.1). For information about the underlying sequence and object types tracked by the SDK, see [Tracking Metrics and Artifacts](#3.2).

---

## Overview

When a `Run` tracks media objects via `run.track(...)`, the data is stored in RocksDB as binary blobs. The Objects API provides a standardized way to query these sequences with configurable sampling density and to retrieve the raw binary blob data separately via opaque URIs.

Each supported media type registers three or four HTTP endpoints at startup using the `CustomObjectApiConfig.register_endpoints` class method in [aim/web/api/runs/object_views.py]().

---

## Supported Sequence Types

Each media type has a dedicated configuration class that subclasses `CustomObjectApiConfig`. The key behavioral difference is the `resolve_blobs` flag, which controls whether binary data is inlined in the response or returned as a URI for deferred retrieval.

| Config Class | Sequence Type | `resolve_blobs` | Blob Delivery |
|---|---|---|---|
| `ImageApiConfig` | `Images` | `False` | `blob_uri` in response |
| `AudioApiConfig` | `Audios` | `False` | `blob_uri` in response |
| `TextApiConfig` | `Texts` | `True` | `data` inlined in response |
| `DistributionApiConfig` | `Distributions` | `True` | numpy weights inlined |
| `FigureApiConfig` | `Figures` | `True` | `data` inlined in response |

Sources: [aim/web/api/runs/object_views.py:153-182]()

---

## Endpoint Registration

The following diagram shows how the `CustomObjectApiConfig` class dynamically creates endpoints for each sequence type.

**Diagram: Endpoint Registration Flow**

```mermaid
graph TD
    subgraph "object_views.py"
        Base["CustomObjectApiConfig"]
        Img["ImageApiConfig\nsequence_type=Images\nresolve_blobs=False"]
        Txt["TextApiConfig\nsequence_type=Texts\nresolve_blobs=True"]
        Dist["DistributionApiConfig\nsequence_type=Distributions\nresolve_blobs=True"]
        Aud["AudioApiConfig\nsequence_type=Audios\nresolve_blobs=False"]
        Fig["FigureApiConfig\nsequence_type=Figures\nresolve_blobs=True"]
    end
    Base -->|"register_endpoints(router)"| Img
    Base -->|"register_endpoints(router)"| Txt
    Base -->|"register_endpoints(router)"| Dist
    Base -->|"register_endpoints(router)"| Aud
    Base -->|"register_endpoints(router)"| Fig

    Img --> E1["GET /runs/search/images/"]
    Img --> E2["POST /runs/{run_id}/images/get-batch/"]
    Img --> E3["POST /runs/images/get-batch"]
    Img --> E4["POST /runs/{run_id}/images/get-step/"]
```

Sources: [aim/web/api/runs/object_views.py:44-151]()

---

## Endpoints

### 1. Search Endpoint

```
GET /api/runs/search/{seq_name}/
```

Returns all matching sequences across all runs for a given media type, streamed as encoded tree chunks.

**Query Parameters:**

| Parameter | Type | Default | Description |
|---|---|---|---|
| `q` | `str` | `''` | AimQL filter expression |
| `skip_system` | `bool` | `True` | Exclude system-tracked metrics |
| `record_range` | `str` | `''` | Step range, e.g. `"10:20"`, `":30"`, `"30:"` |
| `record_density` | `int` | `50` | Max number of steps sampled per trace |
| `index_range` | `str` | `''` | Inner item range (for collection types like images/audios) |
| `index_density` | `int` | `5` | Max items per step for collection types |
| `report_progress` | `bool` | `True` | Include progress chunks in stream |

**Response format** (decoded from binary stream):

```
{
  "<run_hash>": {
    "ranges": {
      "record_range_used": [start, stop],
      "record_range_total": [start, stop],
      "index_range_used": [start, stop],   // collection types only
      "index_range_total": [start, stop]   // collection types only
    },
    "params": { ... },
    "props": { ... },
    "traces": [
      {
        "name": "...",
        "context": { ... },
        "iters": [...],
        "values": [...],   // list of records or list-of-records per step
        "epochs": [...],
        "timestamps": [...]
      }
    ]
  }
}
```

For `Images` and `Audios` (`resolve_blobs=False`), each record in `values` includes a `blob_uri` field instead of raw binary data. For `Texts`, `Distributions`, and `Figures` (`resolve_blobs=True`), the `data` field is populated directly.

Sources: [aim/web/api/runs/object_views.py:48-89](), [aim/web/api/runs/object_api_utils.py:113-160]()

---

### 2. Run Sequence Batch Endpoint

```
POST /api/runs/{run_id}/{seq_name}/get-batch/
```

Retrieves specific named sequences for a single run, identified by name and context. Useful for the Run Detail page to load particular sequences by name.

**Query Parameters:** `record_range`, `record_density`, `index_range`, `index_density` (same as search endpoint)

**Request body** (`RunTracesBatchApiIn`): a list of objects, each with `name` (str) and `context` (dict).

**Response:** A streamed list of trace objects. Each trace includes `name`, `context`, `iters`, `values`, `record_range_used`, `record_range_total`, and optionally `index_range` fields.

Sources: [aim/web/api/runs/object_views.py:92-116](), [aim/web/api/runs/object_api_utils.py:164-179]()

---

### 3. Blob Batch Endpoint

```
POST /api/runs/{seq_name}/get-batch
```

Only registered for sequence types where `resolve_blobs=False` (currently `Images` and `Audios`). Accepts a list of opaque URI strings and returns the corresponding binary blobs.

**Request body** (`URIBatchIn`): a JSON array of URI strings previously obtained from the `blob_uri` field of a search or batch response.

**Response:** A streamed encoded tree mapping each URI to its blob bytes.

The URI strings are encrypted using the `Fernet` symmetric cipher with a per-repo key. The client cannot construct valid URIs — they must be obtained from a prior search response.

Sources: [aim/web/api/runs/object_views.py:118-124](), [aim/web/api/runs/object_api_utils.py:27-31]()

---

### 4. Step of Sequence Endpoint

```
POST /api/runs/{run_id}/{seq_name}/get-step/
```

Retrieves data for a single specific step of a sequence. Defaults to the last step when `record_step=-1`.

**Query Parameters:** `index_range`, `index_density`, `record_step` (int, default `-1`)

**Request body:** same as the batch endpoint (`RunTracesBatchApiIn`)

Sources: [aim/web/api/runs/object_views.py:127-150]()

---

## Density and Range Parameters

The `record_range` and `index_range` parameters accept a Python slice-like syntax: `start:stop`, `:stop`, or `start:`. Both ends are optional; an empty string means "use the full range."

Sampling is performed by the `range(...).sample(density)` chain on the storage `ArrayView`. The density is an upper bound on the number of results — it does not guarantee exactly that many results.

For collection types (Images, Audios), each step holds a list of items. The `index_range` and `index_density` parameters control which items within each step are returned, independently of the step sampling.

**Diagram: Range and Density Parameters in the Data Path**

```mermaid
sequenceDiagram
    participant "Client"
    participant "search_api (object_views.py)"
    participant "CustomObjectApi (object_api_utils.py)"
    participant "QuerySequenceCollection"
    participant "ArrayView (storage)"

    "Client"->>"search_api (object_views.py)": GET /search/images/?record_density=50&index_density=5
    "search_api (object_views.py)">>"CustomObjectApi (object_api_utils.py)": set_ranges(record_range, record_density, index_range, index_density)
    "CustomObjectApi (object_api_utils.py)">>"QuerySequenceCollection": iter_runs()
    "QuerySequenceCollection">>"ArrayView (storage)": .range(start, stop).sample(density)
    "ArrayView (storage)">>"CustomObjectApi (object_api_utils.py)": sampled (step, value) pairs
    "CustomObjectApi (object_api_utils.py)">>"search_api (object_views.py)": search_result_streamer()
    "search_api (object_views.py)">>"Client": StreamingResponse (encoded tree chunks)
```

Sources: [aim/web/api/runs/object_api_utils.py:78-108](), [aim/web/api/runs/object_views.py:56-89]()

---

## URIService Blob Access Mechanism

For types where `resolve_blobs=False`, binary data is not included in the search or batch responses. Instead, each record carries a `blob_uri` — an encrypted, opaque string. The client submits these URIs to the blob batch endpoint to retrieve the actual bytes.

**Diagram: URI Generation and Resolution**

```mermaid
graph LR
    subgraph "Search Response (object_api_utils.py)"
        R["_record_to_encodable()"]
        G["URIService.generate_uri(repo, run_hash, 'seqs', data_path)"]
        R --> G
        G -->|"Fernet encrypt\nrun_hash__seqs__hex_path"| URI["blob_uri string"]
    end

    subgraph "Blob Batch Request (object_api_utils.py)"
        B["get_blobs_batch(uri_batch, repo)"]
        U["URIService(repo).request_batch(uri_batch)"]
        D["URIService.decode_uri(repo, uri)\nFernet decrypt"]
        C["repo.request_container(sub_name, run_name)"]
        L["container.tree().subtree(path).collect()"]
        B --> U --> D --> C --> L
    end

    URI -->|"POST /runs/images/get-batch"| B
```

The `URIService` class in [aim/sdk/uri_service.py]() holds the encryption/decryption logic. The repo's `encryption_key` is used as the Fernet key, so URIs are only valid within the same Aim repository.

`generate_resource_path` in [aim/sdk/uri_service.py:15-18]() converts a storage tree path (tuple of keys) to a hex string, which becomes the third segment of the encrypted payload.

`request_batch` in [aim/sdk/uri_service.py:48-68]() groups URIs by run hash, opens the relevant storage container once per run, and yields `{uri: blob_bytes}` dicts.

Sources: [aim/sdk/uri_service.py:1-69](), [aim/web/api/runs/object_api_utils.py:27-31](), [aim/web/api/runs/object_api_utils.py:211-233]()

---

## CustomObjectApi Class

`CustomObjectApi` in [aim/web/api/runs/object_api_utils.py:34-305]() is the central class coordinating data retrieval. It is instantiated per request by the endpoint handlers.

**Key methods:**

| Method | Purpose |
|---|---|
| `set_dump_data_fn(fn)` | Sets the function that extracts serializable data from a record object |
| `set_trace_collection(traces)` | Provides the `QuerySequenceCollection` for search endpoints |
| `set_requested_traces(run, traces)` | Provides specific trace name+context pairs for batch endpoints |
| `set_ranges(...)` | Configures record and index ranges and densities; also calls `_calculate_ranges()` and `_adjust_ranges()` |
| `search_result_streamer(...)` | Async generator yielding encoded tree chunks for the search endpoint |
| `requested_traces_streamer()` | Async generator yielding encoded tree chunks for the batch endpoint |

**Internal flow:**

1. `_foreach_trace(callback)` iterates over either the `QuerySequenceCollection` or the list of explicitly requested traces, populating `self.trace_cache`.
2. `_calculate_ranges()` determines `total_record_range` and `total_index_range` by scanning all traces.
3. `_adjust_ranges()` fills in missing range bounds from total range values.
4. The streamer methods then call `_get_trace_info(trace, ...)`, which slices and samples the storage arrays and builds the response dict.

Sources: [aim/web/api/runs/object_api_utils.py:34-296]()

---

## Request and Response Flow

**Diagram: Full Request Lifecycle for Image Search**

```mermaid
sequenceDiagram
    participant "UI (images explorer)"
    participant "search_api"
    participant "CustomObjectApi"
    participant "QuerySequenceCollection"
    participant "RocksDB (seqs)"
    participant "URIService"

    "UI (images explorer)"->>"search_api": GET /api/runs/search/images/?q=...&record_density=50
    "search_api"->>"CustomObjectApi": set_trace_collection(QuerySequenceCollection)
    "search_api"->>"CustomObjectApi": set_ranges(record_range, 50, index_range, 5)
    "CustomObjectApi"->>"QuerySequenceCollection": _foreach_trace -> iter_runs()
    "QuerySequenceCollection"->>"RocksDB (seqs)": read sampled steps
    "RocksDB (seqs)">>"CustomObjectApi": (step, record_object) pairs
    "CustomObjectApi"->>"URIService": generate_uri() per record
    "URIService">>"CustomObjectApi": encrypted blob_uri
    "CustomObjectApi">>"search_api": search_result_streamer() yields encoded chunks
    "search_api">>"UI (images explorer)": StreamingResponse
    "UI (images explorer)"->>"search_api": POST /api/runs/images/get-batch [uri1, uri2, ...]
    "search_api"->>"URIService": request_batch(uri_batch)
    "URIService"->>"RocksDB (seqs)": load blob bytes
    "RocksDB (seqs)">>"URIService": raw bytes
    "URIService">>"search_api": {uri: bytes}
    "search_api">>"UI (images explorer)": StreamingResponse (blob bytes)
```

Sources: [aim/web/api/runs/object_views.py:48-124](), [aim/web/api/runs/object_api_utils.py:27-31](), [aim/sdk/uri_service.py:48-68]()

---

## Endpoint Summary Table

The following table lists all endpoints registered by `CustomObjectApiConfig.register_endpoints`, substituting `{seq_name}` with each concrete type name.

| Method | Path | `resolve_blobs` types | Description |
|---|---|---|---|
| `GET` | `/api/runs/search/images/` | N/A | Search all image sequences |
| `POST` | `/api/runs/{run_id}/images/get-batch/` | N/A | Batch-load image sequences for a run |
| `POST` | `/api/runs/images/get-batch` | `False` only | Resolve image blob URIs to bytes |
| `POST` | `/api/runs/{run_id}/images/get-step/` | N/A | Load a single step of image sequences |
| `GET` | `/api/runs/search/audios/` | N/A | Search all audio sequences |
| `POST` | `/api/runs/{run_id}/audios/get-batch/` | N/A | Batch-load audio sequences for a run |
| `POST` | `/api/runs/audios/get-batch` | `False` only | Resolve audio blob URIs to bytes |
| `POST` | `/api/runs/{run_id}/audios/get-step/` | N/A | Load a single step of audio sequences |
| `GET` | `/api/runs/search/texts/` | N/A | Search all text sequences (data inlined) |
| `POST` | `/api/runs/{run_id}/texts/get-batch/` | N/A | Batch-load text sequences for a run |
| `POST` | `/api/runs/{run_id}/texts/get-step/` | N/A | Load a single step of text sequences |
| `GET` | `/api/runs/search/distributions/` | N/A | Search all distribution sequences (weights inlined) |
| `POST` | `/api/runs/{run_id}/distributions/get-batch/` | N/A | Batch-load distribution sequences |
| `POST` | `/api/runs/{run_id}/distributions/get-step/` | N/A | Load a single step of distributions |
| `GET` | `/api/runs/search/figures/` | N/A | Search all figure sequences (data inlined) |
| `POST` | `/api/runs/{run_id}/figures/get-batch/` | N/A | Batch-load figure sequences for a run |
| `POST` | `/api/runs/{run_id}/figures/get-step/` | N/A | Load a single step of figures |

Note: the blob batch endpoint (`/get-batch` without `{run_id}`) is only registered when `resolve_blobs=False`. For types where data is resolved inline (`Texts`, `Distributions`, `Figures`), the client does not need to perform a second request.

Sources: [aim/web/api/runs/object_views.py:44-151]()

---

# Page: Projects and Tags API

# Projects and Tags API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aim/cli/storage/__init__.py](aim/cli/storage/__init__.py)
- [aim/storage/migrations/versions/fbfe5c4702fb_soft_delete.py](aim/storage/migrations/versions/fbfe5c4702fb_soft_delete.py)
- [aim/storage/union.pyx](aim/storage/union.pyx)
- [aim/web/api/__init__.py](aim/web/api/__init__.py)
- [aim/web/api/experiments/pydantic_models.py](aim/web/api/experiments/pydantic_models.py)
- [aim/web/api/experiments/views.py](aim/web/api/experiments/views.py)
- [aim/web/api/projects/pydantic_models.py](aim/web/api/projects/pydantic_models.py)
- [aim/web/api/projects/views.py](aim/web/api/projects/views.py)
- [aim/web/api/runs/object_views.py](aim/web/api/runs/object_views.py)
- [aim/web/api/runs/pydantic_models.py](aim/web/api/runs/pydantic_models.py)
- [aim/web/api/runs/utils.py](aim/web/api/runs/utils.py)
- [aim/web/api/runs/views.py](aim/web/api/runs/views.py)
- [aim/web/api/tags/pydantic_models.py](aim/web/api/tags/pydantic_models.py)
- [aim/web/api/tags/views.py](aim/web/api/tags/views.py)
- [aim/web/ui/src/App.tsx](aim/web/ui/src/App.tsx)
- [aim/web/ui/src/types/services/models/projects/projectsModel.d.ts](aim/web/ui/src/types/services/models/projects/projectsModel.d.ts)
- [docs/source/understanding/metric_step_hashing.md](docs/source/understanding/metric_step_hashing.md)
- [tests/api/test_run_api.py](tests/api/test_run_api.py)
- [tests/api/test_structured_data_api.py](tests/api/test_structured_data_api.py)
- [tests/utils.py](tests/utils.py)

</details>



This page documents the three structured-metadata API router groups registered under the main FastAPI application: the **Projects API**, the **Tags API**, and the **Experiments API**. These routers deal with repository-level metadata and organizational entities (tags, experiments, pinned sequences), as opposed to the raw metric and tracked-object data covered in pages [5.1](5.1) and [5.2](5.2).

All three routers are registered in `aim/web/api/__init__.py` and rely on the `object_factory` dependency (from `aim/web/api/utils.py`) to access the SQLite-backed structured database.

---

## Router Registration

**Router mounting in `create_app`**

```mermaid
graph LR
    app["FastAPI app"]
    api_app["api_app (sub-application)\n/api prefix"]
    projects_router["projects_router\n/projects"]
    tags_router["tags_router\n/tags"]
    experiment_router["experiment_router\n/experiments"]

    app --> api_app
    api_app --> projects_router
    api_app --> tags_router
    api_app --> experiment_router
```

Sources: [aim/web/api/__init__.py:26-57]()

The routers are defined with `APIRouter` (a thin wrapper around FastAPI's `APIRouter`) and mounted at the following prefixes:

| Router variable | Module | URL prefix |
|---|---|---|
| `projects_router` | `aim/web/api/projects/views.py` | `/api/projects` |
| `tags_router` | `aim/web/api/tags/views.py` | `/api/tags` |
| `experiment_router` | `aim/web/api/experiments/views.py` | `/api/experiments` |

---

## Projects API

The `projects_router` exposes read-only metadata about the current Aim repository. It reads from both the structured SQLite database (via `object_factory`) and the RocksDB layer (for sequence/param info), and consults a flat JSON settings file for pinned sequences.

**Projects endpoint map**

```mermaid
graph TD
    projects_router["projects_router"]

    GET_root["GET /\nproject_api()"]
    GET_activity["GET /activity/\nproject_activity_api()"]
    GET_params["GET /params/\nproject_params_api()"]
    GET_pinned["GET /pinned-sequences/\nget_pinned_metrics_api()"]
    POST_pinned["POST /pinned-sequences/\nupdate_pinned_metrics_api()"]

    projects_router --> GET_root
    projects_router --> GET_activity
    projects_router --> GET_params
    projects_router --> GET_pinned
    projects_router --> POST_pinned
```

Sources: [aim/web/api/projects/views.py:1-172]()

### `GET /api/projects/`

Returns basic project metadata. Also checks for storage corruption and signals warnings to the UI via `warn_index` and `warn_runs` flags.

Response model: `ProjectApiOut`

| Field | Type | Description |
|---|---|---|
| `name` | `str` | Project name |
| `path` | `str` | Filesystem path to the repo |
| `description` | `str` | Project description |
| `telemetry_enabled` | `int` | Always `0` |
| `warn_index` | `bool` | `True` if the RocksDB index was corrupted and deleted |
| `warn_runs` | `bool` | `True` if corrupted run chunks are detected |

The `warn_index` flag is set by calling `project.repo.is_index_corrupted()`. The `warn_runs` flag is set when `project.repo.list_corrupted_runs()` is non-empty. Both warnings are surfaced as `AlertBanner` components in the UI (see `aim/web/ui/src/App.tsx`).

Sources: [aim/web/api/projects/views.py:30-62](), [aim/web/api/projects/pydantic_models.py:6-12]()

### `GET /api/projects/activity/`

Returns aggregate run counts and a run-creation heatmap. Accepts the `X-Timezone-Offset` header (integer minutes) to shift timestamps before bucketing.

Response model: `ProjectActivityApiOut`

| Field | Type | Description |
|---|---|---|
| `num_experiments` | `int` | Total experiment count |
| `num_runs` | `int` | Total run count |
| `num_archived_runs` | `int` | Archived run count |
| `num_active_runs` | `int` | Currently active (in-progress) run count |
| `activity_map` | `Dict[str, int]` | Map of ISO-8601 hour strings to run creation counts |

The `activity_map` key format is `YYYY-MM-DDTHH:00:00`. The values are computed by iterating over all runs via `factory.runs()`, adjusting each `run.created_at` by `x_timezone_offset` minutes.

Sources: [aim/web/api/projects/views.py:65-88](), [aim/web/api/projects/pydantic_models.py:25-31]()

### `GET /api/projects/params/`

Returns the union of all hyperparameter keys tracked across all runs, plus per-sequence-type context schemas. Used by the UI to populate query autocomplete and grouping menus.

Query parameters:

| Parameter | Type | Default | Description |
|---|---|---|---|
| `sequence` | `Tuple[str, ...]` | `()` | Filter to specific sequence types (e.g. `metric`, `images`) |
| `exclude_params` | `bool` | `False` | Omit the `params` key from the response |

Response model: `ProjectParamsOut`

| Field | Type | Description |
|---|---|---|
| `params` | `Dict` | Nested dict of all tracked hyperparameter keys |
| `metric` | `Dict[str, list]` | Metric context schemas (optional) |
| `images` | `Dict[str, list]` | Images context schemas (optional) |
| `texts` | `Dict[str, list]` | Texts context schemas (optional) |
| `figures` | `Dict[str, list]` | Figures context schemas (optional) |
| `distributions` | `Dict[str, list]` | Distributions context schemas (optional) |
| `audios` | `Dict[str, list]` | Audios context schemas (optional) |

The response is assembled by `project.repo.collect_params_info()` and `project.repo.collect_sequence_info(sequence)`.

Sources: [aim/web/api/projects/views.py:151-172](), [aim/web/api/projects/pydantic_models.py:15-22]()

### `GET /api/projects/pinned-sequences/` and `POST /api/projects/pinned-sequences/`

These two endpoints manage a list of pinned metric sequences stored in a project settings JSON file. The file path is `{repo_path}/{AIM_PROJECT_SETTINGS_FILE}` (the constant comes from `aim/web/configs.py`). Access is protected by `AutoFileLock` from `aim/storage/locking.py`.

- **GET**: Reads the `pinned_sequences.metric` key from the settings file. Returns `ProjectPinnedSequencesApiOut` (a list of `{name, context}` pairs).
- **POST**: Accepts `ProjectPinnedSequencesApiIn` (same structure), overwrites the `pinned_sequences.metric` key, and returns the updated list.

Sources: [aim/web/api/projects/views.py:91-148](), [aim/web/api/projects/pydantic_models.py:33-43]()

---

## Tags API

The `tags_router` provides CRUD operations for run labels (tags). Tags are stored in the SQLite structured database as `ModelMappedTag` entities. All write operations use the `object_factory` dependency in a context manager to manage the database session and transaction.

**Tags endpoint map**

```mermaid
graph TD
    tags_router["tags_router"]

    GET_list["GET /\nget_tags_list_api()"]
    GET_search["GET /search/\nsearch_tags_by_name_api()"]
    POST_create["POST /\ncreate_tag_api()"]
    GET_single["GET /{tag_id}/\nget_tag_api()"]
    PUT_update["PUT /{tag_id}/\nupdate_tag_properties_api()"]
    DELETE_tag["DELETE /{tag_id}/\ndelete_tag_api()"]
    GET_runs["GET /{tag_id}/runs/\nget_tagged_runs_api()"]

    tags_router --> GET_list
    tags_router --> GET_search
    tags_router --> POST_create
    tags_router --> GET_single
    tags_router --> PUT_update
    tags_router --> DELETE_tag
    tags_router --> GET_runs
```

Sources: [aim/web/api/tags/views.py:1-143]()

### `GET /api/tags/`

Returns all tags. Response is a list of `TagGetOut` objects.

### `GET /api/tags/search/?q=<query>`

Returns tags whose names contain the `q` substring (case sensitivity depends on the SQLite collation). Delegates to `factory.search_tags(q.strip())`.

Both list endpoints return the same shape per tag:

| Field | Type | Description |
|---|---|---|
| `id` | `UUID` | Tag UUID |
| `name` | `str` | Tag name |
| `color` | `str \| None` | Optional hex color string |
| `description` | `str \| None` | Optional description |
| `run_count` | `int` | Number of runs associated with this tag |
| `archived` | `bool` | Whether the tag is archived |

Sources: [aim/web/api/tags/views.py:22-49](), [aim/web/api/tags/pydantic_models.py:25-34]()

### `POST /api/tags/`

Creates a new tag. Request body: `TagCreateIn` (`name`, optional `color`, optional `description`).

Returns `TagUpdateOut` (`id: UUID`, `status: "OK"`). Raises HTTP 400 if the tag name already exists (the underlying model raises `ValueError`).

Sources: [aim/web/api/tags/views.py:52-64](), [aim/web/api/tags/pydantic_models.py:7-18]()

### `GET /api/tags/{tag_id}/`

Returns a single tag by UUID. Returns `TagGetOut`. Raises HTTP 404 if not found.

### `PUT /api/tags/{tag_id}/`

Updates tag properties. Request body: `TagUpdateIn` (all fields optional: `name`, `color`, `description`, `archived`). Returns `TagUpdateOut`.

The `archived` flag soft-deletes the tag and filters it from the run props response (see `get_run_props` in `aim/web/api/runs/utils.py`).

Sources: [aim/web/api/tags/views.py:84-100](), [aim/web/api/tags/pydantic_models.py:13-18]()

### `DELETE /api/tags/{tag_id}/`

Deletes a tag permanently. Delegates to `factory.delete_tag(tag_id)`. Returns HTTP 404 if the tag does not exist.

Sources: [aim/web/api/tags/views.py:103-108]()

### `GET /api/tags/{tag_id}/runs/`

Returns all runs associated with a tag. This endpoint sets up a run-props cache keyed to `'tag_runs'` using `project.repo.structured_db.init_cache` to avoid N+1 queries when loading run metadata.

Response model: `TagGetRunsOut`

| Field | Description |
|---|---|
| `id` | Tag UUID |
| `runs` | List of `{run_id, name, creation_time, end_time, experiment}` objects |

Sources: [aim/web/api/tags/views.py:110-142](), [aim/web/api/tags/pydantic_models.py:37-46]()

---

## Experiments API

The `experiment_router` manages experiment groupings. Experiments are stored in SQLite as `ModelMappedExperiment` entities; each run belongs to exactly one experiment. The router also supports per-experiment notes.

**Experiments endpoint map**

```mermaid
graph TD
    experiment_router["experiment_router"]

    GET_list["GET /\nget_experiments_list_api()"]
    GET_search["GET /search/\nsearch_experiments_by_name_api()"]
    POST_create["POST /\ncreate_experiment_api()"]
    GET_single["GET /{exp_id}/\nget_experiment_api()"]
    PUT_update["PUT /{exp_id}/\nupdate_experiment_properties_api()"]
    DELETE_exp["DELETE /{exp_id}/\ndelete_experiment_api()"]
    GET_runs["GET /{exp_id}/runs/\nget_experiment_runs_api()"]
    GET_activity["GET /{exp_id}/activity/\nexperiment_runs_activity_api()"]

    subgraph "Notes sub-endpoints"
        GET_notes["GET /{exp_id}/note/\nlist_note_api()"]
        POST_note["POST /{exp_id}/note/\ncreate_note_api()"]
        GET_note["GET /{exp_id}/note/{_id}\nget_note_api()"]
        PUT_note["PUT /{exp_id}/note/{_id}\nupdate_note_api()"]
        DELETE_note["DELETE /{exp_id}/note/{_id}\ndelete_note_api()"]
    end

    experiment_router --> GET_list
    experiment_router --> GET_search
    experiment_router --> POST_create
    experiment_router --> GET_single
    experiment_router --> PUT_update
    experiment_router --> DELETE_exp
    experiment_router --> GET_runs
    experiment_router --> GET_activity
    experiment_router --> GET_notes
    experiment_router --> POST_note
    experiment_router --> GET_note
    experiment_router --> PUT_note
    experiment_router --> DELETE_note
```

Sources: [aim/web/api/experiments/views.py:1-293]()

### `GET /api/experiments/`

Returns all experiments as `ExperimentListOut` (list of `ExperimentGetOut`).

### `GET /api/experiments/search/?q=<query>`

Returns experiments whose names contain `q`. Delegates to `factory.search_experiments(q)`. Returns a reduced `ExperimentListOut` (no `description` or `creation_time` fields in the search variant).

### `POST /api/experiments/`

Creates a new experiment. Request: `ExperimentCreateIn` (`name: str`). Returns `ExperimentUpdateOut` (`id: UUID`, `status: "OK"`). Raises HTTP 400 if the name already exists.

Sources: [aim/web/api/experiments/views.py:58-66]()

### `GET /api/experiments/{exp_id}/`

Returns a single experiment. Response model: `ExperimentGetOut`.

| Field | Type | Description |
|---|---|---|
| `id` | `UUID` | Experiment UUID |
| `name` | `str` | Experiment name |
| `description` | `str \| None` | Optional description |
| `archived` | `bool` | Archive flag |
| `run_count` | `int` | Number of associated runs |
| `creation_time` | `float \| None` | Unix timestamp |

Sources: [aim/web/api/experiments/views.py:69-83](), [aim/web/api/experiments/pydantic_models.py:17-26]()

### `PUT /api/experiments/{exp_id}/`

Updates experiment properties. Request: `ExperimentUpdateIn` (optional `name`, `description`, `archived`). Decorated with `@check_read_only`.

Notable constraints enforced by the endpoint:
- If `name` is being changed and a duplicate already exists in SQLite, it catches `sqlalchemy.exc.IntegrityError` and returns HTTP 400.
- An experiment with associated runs **cannot** be archived; the endpoint raises HTTP 400 if `archived=True` and `len(exp.runs) > 0`.

Sources: [aim/web/api/experiments/views.py:97-121]()

### `DELETE /api/experiments/{exp_id}/`

Permanently deletes an experiment. Delegates to `repo.delete_experiment(exp_id)`. Decorated with `@check_read_only`. Returns HTTP 400 on failure.

Sources: [aim/web/api/experiments/views.py:86-93]()

### `GET /api/experiments/{exp_id}/runs/`

Returns runs belonging to the experiment with optional pagination.

Query parameters:

| Parameter | Type | Default | Description |
|---|---|---|---|
| `limit` | `int \| None` | `None` | Maximum number of runs to return |
| `offset` | `str \| None` | `None` | Run hash after which to start returning results |

The endpoint sets up a `'exp_runs'` props cache via `project.repo.structured_db.init_cache` before iterating, then invalidates it after. Response model: `ExperimentGetRunsOut`.

| Field | Description |
|---|---|
| `id` | Experiment UUID |
| `runs` | List of `{run_id, name, creation_time, end_time, archived}` |

Sources: [aim/web/api/experiments/views.py:124-168](), [aim/web/api/experiments/pydantic_models.py:34-44]()

### `GET /api/experiments/{exp_id}/activity/`

Identical in structure to `GET /api/projects/activity/` but scoped to a single experiment. Accepts `X-Timezone-Offset` header. Returns `ExperimentActivityApiOut`.

| Field | Description |
|---|---|
| `num_runs` | Runs in this experiment |
| `num_archived_runs` | Archived runs in this experiment |
| `num_active_runs` | Currently active runs in this experiment |
| `activity_map` | `Dict[str, int]` hourly run-creation counts |

Sources: [aim/web/api/experiments/views.py:257-292](), [aim/web/api/experiments/pydantic_models.py:46-51]()

### Experiment Notes Sub-endpoints

Experiments support the same note CRUD pattern as runs (see page [5.1](5.1)). Notes are managed through the experiment's `ModelMappedExperiment` entity; the shared `NoteIn` pydantic model is imported from `aim/web/api/runs/pydantic_models.py`.

| Method | Path | Function | Description |
|---|---|---|---|
| `GET` | `/{exp_id}/note/` | `list_note_api` | List all notes for an experiment |
| `POST` | `/{exp_id}/note/` | `create_note_api` | Create a note (returns `{id, created_at}`) |
| `GET` | `/{exp_id}/note/{_id}` | `get_note_api` | Get a single note by integer ID |
| `PUT` | `/{exp_id}/note/{_id}` | `update_note_api` | Update note content |
| `DELETE` | `/{exp_id}/note/{_id}` | `delete_note_api` | Remove a note |

Sources: [aim/web/api/experiments/views.py:174-254]()

---

## Data Flow and Shared Dependencies

**Data flow: structured metadata read/write path**

```mermaid
flowchart LR
    HTTPClient["HTTP Client\n(UI / tests)"]

    subgraph "FastAPI api_app"
        projects_router["projects_router"]
        tags_router["tags_router"]
        experiment_router["experiment_router"]
        object_factory["object_factory\n(Depends)"]
    end

    subgraph "Storage Layer"
        structured_db["structured_db\n(SQLAlchemy / SQLite)"]
        Project["Project\naim/web/api/projects/project.py"]
        repo["Repo\naim/sdk/repo.py"]
        settings_file["AIM_PROJECT_SETTINGS_FILE\n(JSON on disk)"]
    end

    HTTPClient --> projects_router
    HTTPClient --> tags_router
    HTTPClient --> experiment_router

    projects_router --> object_factory
    tags_router --> object_factory
    experiment_router --> object_factory

    object_factory --> structured_db
    projects_router --> Project
    Project --> repo
    repo --> structured_db
    projects_router --> settings_file
```

Sources: [aim/web/api/__init__.py:26-57](), [aim/web/api/projects/views.py:1-30](), [aim/web/api/tags/views.py:1-20](), [aim/web/api/experiments/views.py:1-25]()

Key shared utilities:

- **`object_factory`** (`aim/web/api/utils.py`): A FastAPI dependency that provides a session-scoped factory object with methods like `factory.tags()`, `factory.find_tag(id)`, `factory.create_tag(name)`, `factory.delete_tag(id)`, `factory.experiments()`, `factory.find_experiment(id)`, and `factory.runs()`. Used as a context manager for write operations.
- **`check_read_only`** (`aim/web/api/utils.py`): Decorator applied to mutating experiment endpoints. Returns HTTP 403 when the server is in read-only mode.
- **`Project`** (`aim/web/api/projects/project.py`): Wraps the `Repo` instance; exposes `.name`, `.path`, `.description`, `.repo`, and `.exists()`.
- **`AutoFileLock`** (`aim/storage/locking.py`): Used by the pinned-sequences endpoints to prevent concurrent writes to the settings JSON file.

Sources: [aim/web/api/projects/views.py:8-22](), [aim/web/api/tags/views.py:12-16](), [aim/web/api/experiments/views.py:17-22]()

---

## Pydantic Model Summary

The following table cross-references all request/response models used by these three routers:

| Model | File | Used by |
|---|---|---|
| `ProjectApiOut` | `aim/web/api/projects/pydantic_models.py` | `GET /projects/` |
| `ProjectActivityApiOut` | `aim/web/api/projects/pydantic_models.py` | `GET /projects/activity/` |
| `ProjectParamsOut` | `aim/web/api/projects/pydantic_models.py` | `GET /projects/params/` |
| `ProjectPinnedSequencesApiOut` | `aim/web/api/projects/pydantic_models.py` | `GET/POST /projects/pinned-sequences/` |
| `ProjectPinnedSequencesApiIn` | `aim/web/api/projects/pydantic_models.py` | `POST /projects/pinned-sequences/` |
| `TagCreateIn` | `aim/web/api/tags/pydantic_models.py` | `POST /tags/` |
| `TagUpdateIn` | `aim/web/api/tags/pydantic_models.py` | `PUT /tags/{tag_id}/` |
| `TagUpdateOut` | `aim/web/api/tags/pydantic_models.py` | `POST/PUT /tags/` |
| `TagGetOut` | `aim/web/api/tags/pydantic_models.py` | `GET /tags/{tag_id}/` |
| `TagListOut` | `aim/web/api/tags/pydantic_models.py` | `GET /tags/`, `GET /tags/search/` |
| `TagGetRunsOut` | `aim/web/api/tags/pydantic_models.py` | `GET /tags/{tag_id}/runs/` |
| `ExperimentCreateIn` | `aim/web/api/experiments/pydantic_models.py` | `POST /experiments/` |
| `ExperimentUpdateIn` | `aim/web/api/experiments/pydantic_models.py` | `PUT /experiments/{exp_id}/` |
| `ExperimentUpdateOut` | `aim/web/api/experiments/pydantic_models.py` | `POST/PUT /experiments/` |
| `ExperimentGetOut` | `aim/web/api/experiments/pydantic_models.py` | `GET /experiments/{exp_id}/` |
| `ExperimentListOut` | `aim/web/api/experiments/pydantic_models.py` | `GET /experiments/`, `GET /experiments/search/` |
| `ExperimentGetRunsOut` | `aim/web/api/experiments/pydantic_models.py` | `GET /experiments/{exp_id}/runs/` |
| `ExperimentActivityApiOut` | `aim/web/api/experiments/pydantic_models.py` | `GET /experiments/{exp_id}/activity/` |
| `NoteIn` (shared) | `aim/web/api/runs/pydantic_models.py` | All note create/update endpoints |

Sources: [aim/web/api/projects/pydantic_models.py:1-43](), [aim/web/api/tags/pydantic_models.py:1-46](), [aim/web/api/experiments/pydantic_models.py:1-51]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aim/cli/cli.py](aim/cli/cli.py)
- [aim/cli/configs.py](aim/cli/configs.py)
- [aim/cli/init/commands.py](aim/cli/init/commands.py)
- [aim/cli/server/commands.py](aim/cli/server/commands.py)
- [aim/sdk/remote_repo_proxy.py](aim/sdk/remote_repo_proxy.py)
- [docs/source/_static/images/ui/run_details/run-overview-artifacts.png](docs/source/_static/images/ui/run_details/run-overview-artifacts.png)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/refs/cli.md](docs/source/refs/cli.md)
- [docs/source/using/artifacts.md](docs/source/using/artifacts.md)
- [docs/source/using/manage_runs.md](docs/source/using/manage_runs.md)
- [docs/source/using/search.md](docs/source/using/search.md)

</details>



This page describes the top-level structure of the `aim` command line interface: how the CLI is assembled, which commands are registered, and what each one is responsible for. Detailed documentation for each command group is in the subsections:

- Repository initialization, run management, and storage maintenance → see [Repository Management](#6.1)
- Launching the web UI and the remote tracking server → see [UI and Server Commands](#6.2)
- Importing data from third-party systems → see [Data Conversion](#6.3)

---

## Entry Point

The CLI is built with [Click](https://click.palletsprojects.com/). The root group is `cli_entry_point`, defined in [aim/cli/cli.py]().

[aim/cli/cli.py:25-38]()

`cli_entry_point` is a Click group that accepts a single global flag (`-v` / `--verbose`). All sub-commands are attached via `add_command`. The command names are defined as string constants in [aim/cli/configs.py]().

[aim/cli/configs.py:1-7]()

The `cli_entry_point` function is registered as the `aim` console script entry point in the package configuration (see [Build System and Deployment](#8.1)).

A second, independent entry point `aim-watcher` is also installed for training-run status monitoring. It is separate from `cli_entry_point` and is documented in [Repository Management](#6.1).

---

## Command Tree

The following diagram maps the command tree to the source modules that implement each command.

**Aim CLI Command Tree**

```mermaid
graph TD
    AIM["aim\n(cli_entry_point)\naim/cli/cli.py"] --> INIT["aim init\naim/cli/init/commands.py"]
    AIM --> VERSION["aim version\naim/cli/version/commands.py"]
    AIM --> UP["aim up\naim/cli/up/commands.py"]
    AIM --> SERVER["aim server\naim/cli/server/commands.py"]
    AIM --> RUNS["aim runs\naim/cli/runs/commands.py"]
    AIM --> CONVERT["aim convert\naim/cli/convert/commands.py"]
    AIM --> STORAGE["aim storage\naim/cli/storage/commands.py"]

    RUNS --> RUNS_LS["ls"]
    RUNS --> RUNS_RM["rm"]
    RUNS --> RUNS_CP["cp"]
    RUNS --> RUNS_MV["mv"]
    RUNS --> RUNS_UPLOAD["upload"]

    CONVERT --> CONV_TB["tensorboard"]
    CONVERT --> CONV_MF["mlflow"]
    CONVERT --> CONV_WB["wandb"]

    STORAGE --> STOR_REINDEX["reindex"]
    STORAGE --> STOR_PRUNE["prune"]
    STORAGE --> STOR_UPGRADE["upgrade 3.11+"]
    STORAGE --> STOR_RESTORE["restore"]

    WATCHER["aim-watcher\naim/cli/watcher/"] --> WATCH_START["start"]
    WATCHER --> WATCH_NOTIFIERS["notifiers\n(add / list / remove / disable / enable)"]
```

Sources: [aim/cli/cli.py](), [aim/cli/configs.py](), [docs/source/refs/cli.md]()

---

## Top-Level Commands Reference

| Command | Registered Name | Source Module | Purpose |
|---|---|---|---|
| `init` | `INIT_NAME` | `aim/cli/init/commands.py` | Initialize a `.aim` repository |
| `version` | `VERSION_NAME` | `aim/cli/version/commands.py` | Print the installed Aim version |
| `up` | `UP_NAME` | `aim/cli/up/commands.py` | Start the web UI server |
| `server` | `SERVER_NAME` | `aim/cli/server/commands.py` | Start the remote tracking server |
| `runs` | `RUNS_NAME` | `aim/cli/runs/commands.py` | Manage run data (list, delete, copy, move, upload) |
| `convert` | `CONVERT` | `aim/cli/convert/commands.py` | Import data from TensorBoard, MLflow, W&B |
| `storage` | `STORAGE` | `aim/cli/storage/commands.py` | Maintain internal storage (reindex, prune, upgrade, restore) |

Sources: [aim/cli/cli.py:32-38](), [aim/cli/configs.py:1-7]()

---

## Structural Pattern

Every command group follows the same three-layer pattern:

```mermaid
graph LR
    A["cli_entry_point\n(click.group)"] -->|"add_command()"| B["Command Group\n(click.group or click.command)"]
    B -->|"sub-commands"| C["Leaf Command\n(click.command)"]
    C --> D["SDK / Storage calls\n(Repo, RocksContainer, etc.)"]
    C --> E["Service startup\nuvicorn via exec_cmd()"]
```

- **Leaf commands** that manage data (e.g., `aim runs rm`, `aim storage prune`) call `Repo` or lower-level storage APIs directly.
- **Service commands** (`aim up`, `aim server`) build a `uvicorn` shell command and hand off to `exec_cmd` from `aim/cli/utils.py`, which execs the ASGI application in a subprocess.

Sources: [aim/cli/server/commands.py:87-96](), [aim/cli/init/commands.py:19-42]()

---

## `aim init` Quick Summary

`aim init` is the simplest leaf command. It calls `Repo.exists()` to check whether a repository is already present at the target path. If it is, the user is prompted before the old `.aim` directory is cleared and a new one is created via `Repo.from_path(repo_path, init=True)`.

[aim/cli/init/commands.py:13-42]()

| Option | Description |
|---|---|
| `--repo <path>` | Parent directory for the `.aim` repo. Defaults to `os.getcwd()`. |
| `-y` / `--yes` | Auto-confirm the re-initialization prompt. |
| `-s` / `--skip-if-exists` | Exit silently if a repo already exists. |

> `aim init` is not required before tracking. The `Run` constructor initializes a repository automatically on first use.

Sources: [aim/cli/init/commands.py](), [docs/source/refs/cli.md:17-35]()

---

## Service Command Architecture

`aim up` and `aim server` both delegate process execution to `build_uvicorn_command` + `exec_cmd` from `aim/cli/utils.py`. They differ only in which ASGI application they target:

| Command | ASGI App | Default Port |
|---|---|---|
| `aim up` | `aim.web.app` | `43800` |
| `aim server` | `aim.ext.transport.run:app` | `53800` |

Configuration is passed to the ASGI app via environment variables, not command-line arguments, so the running process can read them without needing Click context. For example, `aim server` sets `AIM_SERVER_MOUNTED_REPO_PATH` before forking.

[aim/cli/server/commands.py:53-96]()

Detailed option tables for both commands are in [UI and Server Commands](#6.2).

---

## `aim-watcher` Entry Point

`aim-watcher` is a separate console script (not a sub-command of `aim`) for monitoring training run health. It polls the repository for runs that have become stuck or failed and dispatches notifications via configured notifiers (Slack, Workplace, etc.).

```
aim-watcher [--repo <path>] SUBCOMMAND
```

| Sub-command | Description |
|---|---|
| `start` | Begin watching the given repo |
| `notifiers add` | Add a notification channel |
| `notifiers list` | Show configured notifiers |
| `notifiers remove [ID]` | Remove a notifier |
| `notifiers disable [ID]` | Pause a notifier |
| `notifiers enable [ID]` | Resume a notifier |

Sources: [docs/source/refs/cli.md:218-277]()

---

# Page: Repository Management

# Repository Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aim/cli/cli.py](aim/cli/cli.py)
- [aim/cli/configs.py](aim/cli/configs.py)
- [aim/cli/init/commands.py](aim/cli/init/commands.py)
- [aim/cli/runs/commands.py](aim/cli/runs/commands.py)
- [aim/cli/runs/utils.py](aim/cli/runs/utils.py)
- [aim/cli/server/commands.py](aim/cli/server/commands.py)
- [aim/cli/storage/commands.py](aim/cli/storage/commands.py)
- [aim/cli/up/commands.py](aim/cli/up/commands.py)
- [aim/ext/transport/remote_resource.py](aim/ext/transport/remote_resource.py)
- [aim/sdk/index_manager.py](aim/sdk/index_manager.py)
- [aim/sdk/remote_repo_proxy.py](aim/sdk/remote_repo_proxy.py)
- [aim/sdk/repo.py](aim/sdk/repo.py)
- [aim/sdk/run.py](aim/sdk/run.py)
- [aim/storage/locking.py](aim/storage/locking.py)
- [aim/storage/rockscontainer.pyx](aim/storage/rockscontainer.pyx)
- [aim/storage/structured/sql_engine/utils.py](aim/storage/structured/sql_engine/utils.py)
- [aim/web/api/projects/project.py](aim/web/api/projects/project.py)
- [aim/web/api/utils.py](aim/web/api/utils.py)
- [aim/web/configs.py](aim/web/configs.py)
- [docs/source/_static/images/ui/run_details/run-overview-artifacts.png](docs/source/_static/images/ui/run_details/run-overview-artifacts.png)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/refs/cli.md](docs/source/refs/cli.md)
- [docs/source/using/artifacts.md](docs/source/using/artifacts.md)
- [docs/source/using/manage_runs.md](docs/source/using/manage_runs.md)
- [docs/source/using/search.md](docs/source/using/search.md)

</details>



This page documents the commands and operations for managing Aim repositories. It covers how to create, initialize, and maintain repositories, as well as how to manage runs, storage, and perform repository-specific operations. For information about tracking experiments in a repository, see [Run Class](#3.1) and [Tracking Metrics and Artifacts](#3.2).

## 1. Introduction to Aim Repositories

An Aim repository is a central storage location for your machine learning experiments. It stores runs, metrics, artifacts, and metadata in a structured format using a combination of RocksDB and SQLite.

```mermaid
graph TD
    subgraph "Repository Structure"
        repo["Aim Repository (.aim/)"]
        meta["meta/"]
        db["db/"]
        locks["locks/"]
        progress["progress/"]
        check_ins["check_ins/"]
        meta_chunks["meta/chunks/"]
        meta_index["meta/index/"]
        
        repo --> meta
        repo --> db
        repo --> locks
        repo --> progress
        repo --> check_ins
        
        meta --> meta_chunks
        meta --> meta_index
        
        meta_chunks --> run1["run_hash_1/"]
        meta_chunks --> run2["run_hash_2/"]
        meta_chunks --> runN["run_hash_n/"]
    end
    
    subgraph "Core Classes"
        RepoClass["Repo Class"]
        RunClass["Run Class"]
        RepoIndexManager["RepoIndexManager"]
        RepoStatus["RepoStatus"]
        RunStatusManager["RunStatusManager"]
    end
    
    RepoClass -- "manages" --> repo
    RunClass -- "stored in" --> meta_chunks
    RepoIndexManager -- "indexes" --> meta_index
    RunStatusManager -- "monitors" --> check_ins
```

Sources: [aim/sdk/repo.py:92-156](). [aim/sdk/index_manager.py:70-148]().

## 2. Repository Command Line Interface

Aim provides a command-line interface for managing repositories. The main commands are:

| Command | Description |
|---------|-------------|
| `aim init` | Initialize a new repository |
| `aim runs` | Manage runs in a repository |
| `aim storage` | Manage repository data format and maintenance |
| `aim up` | Start the Aim UI server |
| `aim server` | Start the remote tracking server |

Below is a diagram of the command structure:

```mermaid
graph TD
    subgraph "Command Line Interface"
        cli["aim cli"]
        init["aim init"]
        runs["aim runs"]
        storage["aim storage"]
        up["aim up"]
        server["aim server"]
        
        cli --> init
        cli --> runs
        cli --> storage
        cli --> up
        cli --> server
        
        runs --> runs_ls["runs ls"]
        runs --> runs_rm["runs rm"]
        runs --> runs_cp["runs cp"]
        runs --> runs_mv["runs mv"]
        runs --> runs_upload["runs upload"]
        runs --> runs_close["runs close"]
        runs --> runs_update["runs update-metrics"]
        
        storage --> upgrade["storage upgrade"]
        storage --> restore["storage restore"]
        storage --> prune["storage prune"]
        storage --> reindex["storage reindex"]
    end
```

Sources: [aim/cli/cli.py:25-38](). [aim/cli/configs.py:1-8](). [aim/cli/runs/commands.py:16-213](). [aim/cli/storage/commands.py:13-147]().

### 2.1 Repository Initialization

The `aim init` command initializes a new Aim repository in the specified directory or the current working directory if no directory is specified.

```
aim init [--repo REPO] [--yes] [--skip-if-exists]
```

- `--repo`: Path to the directory where the repository will be created
- `--yes`: Automatically confirm prompt for re-initialization
- `--skip-if-exists`: Skip initialization if the repository already exists

Sources: [aim/cli/init/commands.py:9-42]().

### 2.2 Run Management Commands

The `aim runs` command provides subcommands for managing runs in a repository.

```
aim runs [--repo REPO] SUBCOMMAND [ARGUMENTS]
```

Subcommands:

- `ls`: List runs in the repository
- `rm`: Remove runs from the repository
- `cp`: Copy runs to another repository
- `mv`: Move runs to another repository
- `upload`: Upload repository backup to an S3 bucket
- `close`: Close failed or stalled runs
- `update-metrics`: Update run metrics to the latest data format

Sources: [aim/cli/runs/commands.py:24-213](). [aim/cli/runs/utils.py:14-68]().

### 2.3 Storage Management Commands

The `aim storage` command provides subcommands for managing repository data and format updates.

```
aim storage [--repo REPO] SUBCOMMAND [ARGUMENTS]
```

Subcommands:

- `upgrade 3.11+`: Update runs to use the optimized metric format introduced in Aim 3.11+
- `restore`: Restore runs from backups
- `prune`: Remove dangling/orphan parameters and sequences
- `reindex`: Recreate the repository index from scratch

Sources: [aim/cli/storage/commands.py:13-147]().

### 2.4 Server Commands

The `aim up` and `aim server` commands start the Aim UI server and remote tracking server, respectively.

```
aim up [--host HOST] [--port PORT] [--repo REPO] [OPTIONS]
aim server [--host HOST] [--port PORT] [--repo REPO] [OPTIONS]
```

Sources: [aim/cli/up/commands.py:31-144](). [aim/cli/server/commands.py:24-99]().

## 3. Repository Structure and Components

An Aim repository consists of several key components:

```mermaid
graph TD
    subgraph "Repository Structure Details"
        repo["Aim Repository (.aim/)"]
        
        repo --> meta["meta/"]
        repo --> db["db/"]
        repo --> locks["locks/"]
        repo --> progress["progress/"]
        repo --> check_ins["check_ins/"]
        repo --> bcp["bcp/"]
        
        meta --> chunks["chunks/"]
        meta --> index["index/"]
        
        chunks --> run1["run_hash_1/"]
        chunks --> run2["run_hash_2/"]
        chunks --> runN["run_hash_n/"]
        
        run1 --> traced["traces/"]
        run1 --> typed_traces["typed_traces/"]
        run1 --> attrs["attrs/"]
        run1 --> artifacts["artifacts/"]
        
        db --> sqlite["aim.sqlite"]
        
        locks --> run_locks["run locks"]
        locks --> db_locks["db locks"]
        
        bcp --> backups["run backups"]
    end
    
    subgraph "Storage Systems"
        rocks["RocksDB (Series Data)"]
        sqlite_db["SQLite (Structured Data)"]
    end
    
    chunks --> rocks
    sqlite --> sqlite_db
```

Sources: [aim/storage/rockscontainer.pyx:59-183](). [aim/sdk/repo.py:92-156]().

### 3.1 Key Components

1. **meta/**: Contains experiment metadata and metrics
   - **chunks/**: Stores run-specific data in separate RocksDB instances
   - **index/**: Contains a global index for efficient querying

2. **db/**: Contains SQLite database for structured data like run properties

3. **locks/**: Contains lock files to prevent concurrent access to the same resources

4. **progress/**: Contains files to track run progress

5. **check_ins/**: Contains files used for run status monitoring

6. **bcp/**: Contains run backups created before data format upgrades

Sources: [aim/sdk/repo.py:111-137](). [aim/sdk/index_manager.py:81-86]().

### 3.2 Storage Systems

Aim uses two primary storage systems:

1. **RocksDB**: Used for storing time-series data (metrics, sequences)
   - Efficient for handling large volumes of append-only time-series data
   - Organized in a hierarchical structure using TreeView
   - Stored in the meta/chunks/ directory

2. **SQLite**: Used for structured metadata (run properties, tags, etc.)
   - Efficient for querying and indexing metadata
   - Stores run properties, experiment names, tags, etc.
   - Used for database upgrades during repository maintenance

Sources: [aim/storage/rockscontainer.pyx:59-183](). [aim/sdk/repo.py:146-152]().

## 4. Core Repository Operations

### 4.1 Creating and Initializing a Repository

You can create a new repository either programmatically or using the CLI:

**Using CLI:**
```bash
aim init --repo /path/to/repo
```

**Using the Python API:**
```python
from aim.sdk.repo import Repo
repo = Repo.from_path('/path/to/repo', init=True)
```

Sources: [aim/cli/init/commands.py:9-42](). [aim/sdk/repo.py:192-214]().

### 4.2 Managing Runs

Aim provides several commands for managing runs in a repository:

#### Listing Runs

```bash
aim runs ls [--corrupted]
```

This command lists all runs in the repository or only corrupted runs if the `--corrupted` flag is specified.

Sources: [aim/cli/runs/commands.py:24-40]().

#### Removing Runs

```bash
aim runs rm RUN_HASH1 [RUN_HASH2 ...] [--corrupted] [--yes]
```

This command permanently deletes runs from the repository. You can specify multiple run hashes or use wildcards like `*` to match multiple runs.

Sources: [aim/cli/runs/commands.py:42-79](). [aim/sdk/repo.py:512-566]().

#### Copying and Moving Runs

```bash
aim runs cp --destination DEST_REPO RUN_HASH1 [RUN_HASH2 ...]
aim runs mv --destination DEST_REPO RUN_HASH1 [RUN_HASH2 ...]
```

These commands copy or move runs between repositories.

Sources: [aim/cli/runs/commands.py:81-123](). [aim/sdk/repo.py:556-606]().

#### Closing Failed Runs

```bash
aim runs close RUN_HASH1 [RUN_HASH2 ...] [--yes]
```

This command forcefully closes failed or stalled runs.

Sources: [aim/cli/runs/commands.py:146-174]().

#### Updating Run Metrics Format

```bash
aim runs update-metrics [--yes]
```

This command updates run metrics to the latest data format for better performance.

Sources: [aim/cli/runs/commands.py:176-213]().

### 4.3 Repository Maintenance

#### Upgrading Data Format

```bash
aim storage upgrade 3.11+ RUN_HASH1 [RUN_HASH2 ...] [--yes]
```

This command upgrades the data format of runs to the optimized format introduced in Aim 3.11+.

Sources: [aim/cli/storage/commands.py:22-74]().

#### Restoring Runs from Backups

```bash
aim storage restore RUN_HASH1 [RUN_HASH2 ...] [--yes]
```

This command restores runs from backups created before data format upgrades.

Sources: [aim/cli/storage/commands.py:76-114]().

#### Pruning Orphaned Data

```bash
aim storage prune
```

This command removes dangling or orphaned parameters and sequences with no referring runs.

Sources: [aim/cli/storage/commands.py:116-124]().

#### Reindexing the Repository

```bash
aim storage reindex [--yes]
```

This command recreates the repository index from scratch, which can be useful if the index becomes corrupted.

Sources: [aim/cli/storage/commands.py:126-147]().

## 5. Repository Status Monitoring

Aim provides mechanisms for monitoring the status of runs and the repository itself:

```mermaid
graph LR
    subgraph "Repository Status Monitoring"
        repo["Aim Repository"]
        
        RunStatusManager["RunStatusManager"]
        RepoIndexManager["RepoIndexManager"]
        RunWatcher["RunStatusWatcher"]
        
        repo --> RunStatusManager
        repo --> RepoIndexManager
        
        RunStatusManager --> RunWatcher
        
        RunWatcher --> CheckInFiles["check_ins/*.files"]
        RepoIndexManager --> IndexFiles["meta/index/*"]
        
        subgraph "Run Status"
            active["Active Runs"]
            completed["Completed Runs"]
            failed["Failed Runs"]
        end
        
        CheckInFiles -- "monitors" --> active
        CheckInFiles -- "detects" --> completed
        CheckInFiles -- "identifies" --> failed
    end
```

Sources: [aim/sdk/run_status_watcher.py:217-372](). [aim/sdk/index_manager.py:70-148]().

### 5.1 Run Status Manager

The `RunStatusManager` monitors the status of runs in the repository:

- Tracks active, completed, and failed runs
- Detects when a run completes successfully or fails
- Can send notifications about run status changes

Sources: [aim/sdk/run_status_watcher.py:217-372]().

### 5.2 Repository Index Manager

The `RepoIndexManager` manages the repository index:

- Monitors the repository for changes to runs
- Updates the index when runs are modified
- Handles indexing of new runs and reindexing of existing runs
- Detects and marks corrupted runs

Sources: [aim/sdk/index_manager.py:70-148]().

## 6. Troubleshooting and Diagnostics

Aim provides a script for collecting repository statistics that can be useful for troubleshooting:

```bash
python -m troubleshooting.base_project_statistics --repo /path/to/repo
```

This script collects and reports:
- Number of runs in the repository
- Number of unindexed runs
- Total metrics count
- Average metrics per run
- Query performance metrics

The script generates a JSON file with the repository statistics.

Sources: [troubleshooting/base_project_statistics.py:10-84](). [troubleshooting/TROUBLESHOOTING.md:1-54]().

## Summary

Repository management in Aim involves creating and maintaining repositories, managing runs, and performing maintenance operations. The command-line interface provides commands for these operations, and the Python API allows for programmatic management of repositories. Understanding the repository structure and components is essential for effective management and troubleshooting.

Sources: [aim/sdk/repo.py:92-156](). [aim/cli/cli.py:25-38]().

---

# Page: UI and Server Commands

# UI and Server Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aim/cli/cli.py](aim/cli/cli.py)
- [aim/cli/configs.py](aim/cli/configs.py)
- [aim/cli/init/commands.py](aim/cli/init/commands.py)
- [aim/cli/runs/commands.py](aim/cli/runs/commands.py)
- [aim/cli/runs/utils.py](aim/cli/runs/utils.py)
- [aim/cli/server/commands.py](aim/cli/server/commands.py)
- [aim/cli/storage/commands.py](aim/cli/storage/commands.py)
- [aim/cli/up/commands.py](aim/cli/up/commands.py)
- [aim/ext/transport/remote_resource.py](aim/ext/transport/remote_resource.py)
- [aim/sdk/index_manager.py](aim/sdk/index_manager.py)
- [aim/sdk/remote_repo_proxy.py](aim/sdk/remote_repo_proxy.py)
- [aim/sdk/repo.py](aim/sdk/repo.py)
- [aim/sdk/run.py](aim/sdk/run.py)
- [aim/storage/locking.py](aim/storage/locking.py)
- [aim/storage/rockscontainer.pyx](aim/storage/rockscontainer.pyx)
- [aim/storage/structured/sql_engine/utils.py](aim/storage/structured/sql_engine/utils.py)
- [aim/web/api/projects/project.py](aim/web/api/projects/project.py)
- [aim/web/api/utils.py](aim/web/api/utils.py)
- [aim/web/configs.py](aim/web/configs.py)

</details>



This page documents the `aim up` and `aim server` CLI commands: their options, startup sequences, and the environment variables each one sets before delegating to an ASGI application. For documentation of repository management commands (`aim init`, `aim runs`, `aim storage`), see [6.1](#6.1). For the remote tracking client-server protocol, see [9.1](#9.1) and [9.2](#9.2).

---

## Overview

Both commands are registered in the Click group at [aim/cli/cli.py:34-35]() and follow the same structural pattern:

1. Normalize inputs and validate the repository path.
2. Write configuration into process environment variables.
3. Launch a `uvicorn` subprocess pointing at a specific ASGI application module.

The two ASGI apps they launch are distinct:

| Command | ASGI Module | Purpose |
|---|---|---|
| `aim up` | `aim.web.run:app` | Web UI + REST API for browser access |
| `aim server` | `aim.ext.transport.run:app` | Remote tracking server for SDK clients |

---

## `aim up` — Web UI

Defined in [aim/cli/up/commands.py]().

### Options

| Option | Default | Type | Description |
|---|---|---|---|
| `-h`, `--host` | `127.0.0.1` | `str` | Interface to bind |
| `-p`, `--port` | `43800` | `int` | TCP port (0 = auto-select free port) |
| `-w`, `--workers` | `2` | `int` | Number of uvicorn worker processes |
| `--uds` | — | path | Unix domain socket path (mutually exclusive with host/port) |
| `--repo` | cwd | directory path | Path to Aim repository |
| `--tf_logs` | — | path | TensorFlow logs directory to serve |
| `--dev` | `False` | flag | Enable development mode and `debug` log level |
| `--ssl-keyfile` | — | path | Path to TLS private key |
| `--ssl-certfile` | — | path | Path to TLS certificate |
| `--base-path` | `''` | `str` | URL prefix (e.g., `/aim`) for reverse-proxy deployments |
| `--profiler` | `False` | flag | Enable request profiler |
| `--log-level` | `''` | `str` | Override uvicorn log level |
| `--read-only` | `False` | flag | Disable all write endpoints |
| `-y`, `--yes` | `False` | flag | Skip confirmation prompts |

### Startup Sequence

**Startup sequence for `aim up`**

```mermaid
sequenceDiagram
    participant CLI as "aim up (commands.py)"
    participant ENV as "os.environ"
    participant Repo as "Repo.from_path()"
    participant DBUpgrade as "build_db_upgrade_command()"
    participant IdxMgr as "RepoIndexManager"
    participant StatusMgr as "RunStatusManager"
    participant Uvicorn as "uvicorn aim.web.run:app"

    CLI->>ENV: AIM_ENV_MODE_KEY = 'dev'/'prod'
    CLI->>ENV: AIM_UI_BASE_PATH (if --base-path)
    CLI->>Repo: get_repo_instance(repo_path, yes)
    Repo-->>CLI: repo_inst
    CLI->>ENV: AIM_UI_MOUNTED_REPO_PATH = repo_inst.path
    CLI->>ENV: AIM_TF_LOGS_PATH_KEY (if --tf_logs)
    CLI->>ENV: AIM_READ_ONLY_UI = '1' (if --read-only)
    CLI->>ENV: AIM_PROFILER_KEY = '1' (if --profiler)
    CLI->>DBUpgrade: exec_cmd(build_db_upgrade_command())
    CLI->>IdxMgr: RepoIndexManager.get_index_manager(repo_inst).start()
    CLI->>StatusMgr: RunStatusManager(repo_inst).start()
    CLI->>Uvicorn: exec_cmd(build_uvicorn_command(...))
```

Sources: [aim/cli/up/commands.py:50-146]()

### Environment Variables Set by `aim up`

The ASGI app `aim.web.run:app` reads its configuration exclusively from environment variables. All constants are defined in [aim/web/configs.py]().

| Environment Variable | Constant Name | Set When |
|---|---|---|
| `__AIM_ENV_MODE__` | `AIM_ENV_MODE_KEY` | Always (`dev` or `prod`) |
| `__AIM_UI_MOUNT_REPO_PATH__` | `AIM_UI_MOUNTED_REPO_PATH` | Always |
| `__AIM_UI_BASE_PATH__` | `AIM_UI_BASE_PATH` | `--base-path` provided |
| `__AIM_TF_LOGS_PATH__` | `AIM_TF_LOGS_PATH_KEY` | `--tf_logs` provided |
| `__AIM_READ_ONLY_UI__` | `AIM_READ_ONLY_UI` | `--read-only` flag set |
| `__AIM_PROFILER_ENABLED__` | `AIM_PROFILER_KEY` | `--profiler` flag set |
| `__AIM_PROXY_URL__` | `AIM_PROXY_URL` | Read (not set) — used to display proxy URL at startup |

The `Project` class in [aim/web/api/projects/project.py:8-31]() reads `AIM_UI_MOUNTED_REPO_PATH` via `get_root_path()` to locate the repository for every API request. The `check_read_only` decorator in [aim/web/api/utils.py:30-37]() reads `AIM_READ_ONLY_UI` to enforce the read-only constraint.

Sources: [aim/web/configs.py](), [aim/cli/up/commands.py:66-96](), [aim/web/api/utils.py:30-37]()

### Background Services Started by `aim up`

Before spawning uvicorn, the `up` command starts two background services in the same process:

- **`RepoIndexManager`** ([aim/sdk/index_manager.py:79-200]()): Watches `meta/chunks/` for new or changed run directories and maintains the RocksDB index database. This ensures the web API can read freshly-written data efficiently.
- **`RunStatusManager`**: Monitors run health and detects stalled or failed runs.

```mermaid
graph TD
    aimup["aim up"]
    aimup --> idxmgr["RepoIndexManager.start()"]
    aimup --> statusmgr["RunStatusManager.start()"]
    aimup --> uvicorn["uvicorn\naim.web.run:app"]

    idxmgr --> newchunk["NewChunkCreatedHandler\n(watchdog Observer)"]
    idxmgr --> chunkchange["ChunkChangedHandler\n(PollingObserver)"]
    idxmgr --> indexqueue["indexing_queue\n(PriorityQueue)"]
    indexqueue --> indexfn["RepoIndexManager.index(run_hash)"]

    uvicorn --> webapi["FastAPI Web API\n(aim/web/api/)"]
    webapi --> rocks["RocksContainer / RocksUnionContainer"]
    webapi --> sqlite["SQLite via DB.from_path()"]
```

Sources: [aim/cli/up/commands.py:127-143](), [aim/sdk/index_manager.py:113-127]()

---

## `aim server` — Remote Tracking Server

Defined in [aim/cli/server/commands.py]().

### Options

| Option | Default | Type | Description |
|---|---|---|---|
| `-h`, `--host` | `AIM_SERVER_DEFAULT_HOST` | `str` | Interface to bind |
| `-p`, `--port` | `AIM_SERVER_DEFAULT_PORT` | `int` | TCP port (0 = auto-select) |
| `--repo` | `os.getcwd()` | directory path | Path to Aim repository |
| `--ssl-keyfile` | — | path | Path to TLS private key |
| `--ssl-certfile` | — | path | Path to TLS certificate |
| `--base-path` | `''` | `str` | URL prefix |
| `--log-level` | `''` | `str` | uvicorn log level |
| `--dev` | `False` | flag | Enable development mode |
| `-y`, `--yes` | `False` | flag | Skip confirmation prompts |

Default host and port values come from `aim/ext/transport/config.py` via `AIM_SERVER_DEFAULT_HOST` and `AIM_SERVER_DEFAULT_PORT`.

### Startup Sequence

**Startup sequence for `aim server`**

```mermaid
sequenceDiagram
    participant CLI as "aim server (commands.py)"
    participant ENV as "os.environ"
    participant Repo as "Repo.from_path()"
    participant Uvicorn as "uvicorn aim.ext.transport.run:app"

    CLI->>ENV: AIM_ENV_MODE_KEY = 'dev'/'prod'
    CLI->>ENV: AIM_SERVER_BASE_PATH (if --base-path)
    CLI->>Repo: get_repo_instance(repo_path, yes)
    Repo-->>CLI: repo_inst
    CLI->>ENV: AIM_SERVER_MOUNTED_REPO_PATH = repo_inst.path
    CLI->>Uvicorn: exec_cmd(build_uvicorn_command('aim.ext.transport.run:app', ...))
```

Sources: [aim/cli/server/commands.py:43-99]()

### Environment Variables Set by `aim server`

Constants come from `aim/ext/transport/config.py`.

| Environment Variable | Constant Name | Set When |
|---|---|---|
| `__AIM_ENV_MODE__` | `AIM_ENV_MODE_KEY` | Always (`dev` or `prod`) |
| `AIM_SERVER_MOUNTED_REPO_PATH` | `AIM_SERVER_MOUNTED_REPO_PATH` | Always |
| `AIM_SERVER_BASE_PATH` | `AIM_SERVER_BASE_PATH` | `--base-path` provided |

The transport ASGI app (`aim.ext.transport.run:app`) reads `AIM_SERVER_MOUNTED_REPO_PATH` to locate the repository that remote SDK clients will write to.

Sources: [aim/cli/server/commands.py:13-18](), [aim/cli/server/commands.py:53-81]()

---

## Side-by-Side Comparison

**Mapping of CLI commands to underlying components**

```mermaid
graph LR
    subgraph "aim up"
        up_cmd["up()\naim/cli/up/commands.py"]
        up_env["AIM_UI_MOUNTED_REPO_PATH\nAIM_UI_BASE_PATH\nAIM_READ_ONLY_UI\nAIM_PROFILER_KEY\nAIM_TF_LOGS_PATH_KEY"]
        up_app["aim.web.run:app\n(FastAPI - web UI + REST API)"]
        up_bg["RepoIndexManager\nRunStatusManager"]
    end

    subgraph "aim server"
        srv_cmd["server()\naim/cli/server/commands.py"]
        srv_env["AIM_SERVER_MOUNTED_REPO_PATH\nAIM_SERVER_BASE_PATH"]
        srv_app["aim.ext.transport.run:app\n(FastAPI - tracking server)"]
    end

    up_cmd -->|"sets"| up_env
    up_env -->|"consumed by"| up_app
    up_cmd -->|"starts"| up_bg
    up_cmd -->|"launches via uvicorn"| up_app

    srv_cmd -->|"sets"| srv_env
    srv_env -->|"consumed by"| srv_app
    srv_cmd -->|"launches via uvicorn"| srv_app
```

| Feature | `aim up` | `aim server` |
|---|---|---|
| ASGI app | `aim.web.run:app` | `aim.ext.transport.run:app` |
| Default port | `43800` | Defined in `aim/ext/transport/config.py` |
| Workers option | Yes (`-w`) | No |
| UDS option | Yes (`--uds`) | No |
| `--read-only` | Yes | No |
| `--tf_logs` | Yes | No |
| `--profiler` | Yes | No |
| Starts `RepoIndexManager` | Yes | No |
| Starts `RunStatusManager` | Yes | No |

Sources: [aim/cli/up/commands.py](), [aim/cli/server/commands.py](), [aim/web/configs.py]()

---

## Shared Utilities

Both commands share helper functions from `aim/cli/utils.py`:

- **`build_uvicorn_command()`**: Constructs the `uvicorn` shell command with the given app module, host, port, workers, UDS, SSL options, and log level.
- **`exec_cmd(cmd, stream_output=True)`**: Executes the shell command, streaming stdout/stderr to the terminal. Raises `ShellCommandException` on non-zero exit code.
- **`get_free_port_num()`**: Used when `--port 0` is specified to find an available port.
- **`get_repo_instance(repo_path, yes)`**: Opens (or prompts to initialize) the Aim repository at `repo_path`.
- **`set_log_level(log_level)`**: Configures the Python logging level for the current process.

Sources: [aim/cli/up/commands.py:5-13](), [aim/cli/server/commands.py:5-12]()

---

## Base Path Configuration

Both `aim up` and `aim server` normalize the `--base-path` value with the same logic before storing it:

1. Strip a trailing `/`.
2. Prepend a `/` if one is not already present.

This means `--base-path aim`, `--base-path /aim`, and `--base-path aim/` all result in `/aim` being stored in the environment variable.

The base path is used to mount the app at a sub-path when Aim is served behind a reverse proxy.

Sources: [aim/cli/up/commands.py:75-81](), [aim/cli/server/commands.py:62-67]()

---

## TLS / SSL

Both commands accept `--ssl-keyfile` and `--ssl-certfile`. When either is provided, these are forwarded directly to the `build_uvicorn_command()` call. The URL scheme displayed at startup switches from `http` to `https` accordingly [aim/cli/up/commands.py:115-116]().

The certificate and key files are validated at the Click layer to confirm they exist and are readable before the process starts.

Sources: [aim/cli/up/commands.py:40-44](), [aim/cli/server/commands.py:33-38]()

---

# Page: Data Conversion

# Data Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aim/cli/convert/commands.py](aim/cli/convert/commands.py)
- [aim/cli/convert/processors/__init__.py](aim/cli/convert/processors/__init__.py)
- [aim/cli/convert/processors/mlflow.py](aim/cli/convert/processors/mlflow.py)
- [aim/cli/convert/processors/tensorboard.py](aim/cli/convert/processors/tensorboard.py)
- [aim/cli/convert/processors/wandb.py](aim/cli/convert/processors/wandb.py)
- [aim/sdk/objects/plugins/__init__.py](aim/sdk/objects/plugins/__init__.py)
- [aim/sdk/objects/plugins/hub_dataset.py](aim/sdk/objects/plugins/hub_dataset.py)
- [docs/source/_static/images/ui/run_details/run-overview-artifacts.png](docs/source/_static/images/ui/run_details/run-overview-artifacts.png)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/quick_start/convert_data.md](docs/source/quick_start/convert_data.md)
- [docs/source/refs/cli.md](docs/source/refs/cli.md)
- [docs/source/using/artifacts.md](docs/source/using/artifacts.md)
- [docs/source/using/manage_runs.md](docs/source/using/manage_runs.md)
- [docs/source/using/search.md](docs/source/using/search.md)
- [examples/requirements.txt](examples/requirements.txt)

</details>



This page documents the `aim convert` command group, which provides tools for migrating experiment logs from third-party tracking frameworks into Aim's native storage format. After conversion, the imported runs are immediately accessible via the Aim UI and SDK.

This page covers only the CLI-driven conversion tools. For information about tracking new runs with the Aim SDK directly, see [SDK](3). For framework adapters that wrap the SDK for live tracking, see [Framework Integrations](7).

---

## Overview

The converters read data from an external source (a log directory, a remote MLflow server, or the W&B API) and write it into an Aim `Repo` using the standard `Run` SDK object — the same write path used by live instrumented training runs. Converted runs are indistinguishable from natively tracked runs at the storage layer.

**Supported converters:**

| Subcommand | Source | Entry point |
|---|---|---|
| `tensorboard` | TensorBoard event files (`events.out.tfevents.*`) | `parse_tb_logs` |
| `mlflow` | MLflow tracking server or local mlruns directory | `parse_mlflow_logs` |
| `wandb` | Weights & Biases project via the W&B API | `parse_wandb_logs` |

All three processor functions are exposed from `aim/cli/convert/processors/__init__.py` [aim/cli/convert/processors/__init__.py:1-4]() and invoked by the Click commands in `aim/cli/convert/commands.py` [aim/cli/convert/commands.py:1-69]().

---

## Command Structure

The `convert` group is defined as a Click group. Its parent `--repo` option opens the target Aim repository before any subcommand runs.

**`aim convert` — entry point: `aim/cli/convert/commands.py`**

```
aim convert [--repo <path>] SUBCOMMAND [OPTIONS]
```

| Option | Default | Description |
|---|---|---|
| `--repo <path>` | Current working directory | Path to the parent directory of the `.aim` repo |

**Subcommands:**

```
aim convert tensorboard --logdir <path> [--flat] [--no-cache]
aim convert mlflow [--tracking_uri <uri>] [-e <experiment>]
aim convert wandb --entity <entity> --project <project> [--run-id <id>]
```

The deprecated `aim convert tf` alias maps to the same `parse_tb_logs` function as `tensorboard` but omits the `--no-cache` option [aim/cli/convert/commands.py:37-47]().

**Diagram: Command dispatch flow**

```mermaid
flowchart TD
    CLI["\"aim convert\""] --> REPO["\"Repo.from_path(repo_path)\""]
    REPO --> CTX["\"ctx.obj['repo_inst']\""]
    CTX --> TB["\"convert tensorboard\""]
    CTX --> ML["\"convert mlflow\""]
    CTX --> WB["\"convert wandb\""]
    TB --> PARSE_TB["\"parse_tb_logs(logdir, repo_inst, flat, no_cache)\""]
    ML --> PARSE_ML["\"parse_mlflow_logs(repo_inst, tracking_uri, experiment)\""]
    WB --> PARSE_WB["\"parse_wandb_logs(repo_inst, entity, project, run_id)\""]
    PARSE_TB --> RUN["\"Run(repo=repo_inst, ...)\""]
    PARSE_ML --> RUN
    PARSE_WB --> RUN
    RUN --> ROCKS["\"RocksContainer (aim storage)\""]
```

Sources: [aim/cli/convert/commands.py:1-69]()

---

## TensorBoard Converter

**Source file:** `aim/cli/convert/processors/tensorboard.py`

**Entry point function:** `parse_tb_logs(tb_logs, repo_inst, flat=False, no_cache=False)`

### Options

| Option | Type | Default | Description |
|---|---|---|---|
| `--logdir` | path | *required* | Root directory containing TensorBoard event files |
| `--flat` | flag | `False` | Treat each directory containing event files as a separate run, ignoring context grouping |
| `--no-cache` | flag | `False` | Delete the cache file and reprocess all log files from scratch |

### Dependencies

Requires `tensorflow` and `tensorboard` Python packages to be installed. If the import fails, the command prints an error and returns without processing [aim/cli/convert/processors/tensorboard.py:21-27]().

### Directory Structure Convention

The converter walks the `--logdir` tree and categorizes directories into three roles:

| Role | Description |
|---|---|
| **group** | A directory containing one or more `run` directories |
| **run** | A directory containing event files or `context` subdirectories |
| **context** | A subdirectory inside a `run` that contains event files |

Event files placed directly under a `group` directory or at the root of `--logdir` are ignored with a warning.

**Example directory tree:**

```
my_logdir/
  run_1/
    events.out.tfevents.*          ← tracked, no context
  group_1/
    events.out.tfevents.*          ← IGNORED
    run_2/
      train/
        events.out.tfevents.*      ← tracked, context="train"
      validate/
        events.out.tfevents.*      ← tracked, context="validate"
      events.out.tfevents.*        ← IGNORED if --flat is inactive
    run_3/
      events.out.tfevents.*        ← tracked, no context
  events.out.tfevents.*            ← IGNORED
```

With `--flat`, every directory that directly contains event files becomes a distinct run; the context grouping is not applied.

### Caching Mechanism

The converter maintains a JSON cache file at `<repo_path>/tb_logs_cache`. The cache maps each log directory to a `run_hash` and a per-event-file dictionary recording `last_modified_at` timestamps and last-seen value metadata.

- On each invocation, event files whose `mtime` has not changed since the last run are skipped.
- The `--no-cache` flag deletes the cache file before processing, forcing full reprocessing.
- After processing, the cache is written back to disk.

[aim/cli/convert/processors/tensorboard.py:32-40]()  
[aim/cli/convert/processors/tensorboard.py:163-183]()  
[aim/cli/convert/processors/tensorboard.py:251-254]()

### Supported Plugins and Data Mapping

Only two TensorBoard plugin types are supported. All other plugin types emit a one-time warning and are skipped [aim/cli/convert/processors/tensorboard.py:204-213]().

| TensorBoard plugin | Value field | Aim object | Tracking call |
|---|---|---|---|
| `scalars` | `tensor` or `simple_value` | Python numeric (ndarray or float) | `run._tracker._track(val, timestamp, tag, step, context)` |
| `images` | `tensor.string_val` or `image` | `aim.Image` | same |
| `audio` | `audio.encoded_audio_string` | `aim.Audio` | same |

The `context` in the tracked sequence is set to `{'entry': <subdirectory_name>}`, where `<subdirectory_name>` is the name of the context directory (e.g., `train`, `validate`), or `None` for files directly under the run directory [aim/cli/convert/processors/tensorboard.py:132-135]().

Each run gets a `tensorboard_logdir` parameter set to its source path [aim/cli/convert/processors/tensorboard.py:156]().

**Diagram: TensorBoard conversion data flow**

```mermaid
flowchart LR
    LOGDIR["\"--logdir root\""] --> WALK["\"os.walk() scan\""]
    WALK --> FILTER["\"run_dir_candidates_filtered\""]
    FILTER --> CACHE{"\"tb_logs_cache hit?\""}
    CACHE -- "yes" --> LOADRUN["\"Run(run_hash=cached_hash)\""]
    CACHE -- "no" --> NEWRUN["\"Run(repo=repo_inst)\""]
    LOADRUN --> MTIME{"\"mtime changed?\""}
    NEWRUN --> MTIME
    MTIME -- "no change" --> SKIP["\"skip event file\""]
    MTIME -- "changed" --> ITER["\"summary_iterator(event_file)\""]
    ITER --> PLUGIN{"\"plugin_name\""}
    PLUGIN -- "scalars" --> SCALAR["\"create_ndarray(tensor)\""]
    PLUGIN -- "images" --> IMAGE["\"aim.Image(decoded)\""]
    PLUGIN -- "audio" --> AUDIO["\"aim.Audio(decoded)\""]
    SCALAR --> TRACK["\"run._tracker._track(val, ts, tag, step, context)\""]
    IMAGE --> TRACK
    AUDIO --> TRACK
    TRACK --> ROCKSDB["\"RocksContainer\""]
```

Sources: [aim/cli/convert/processors/tensorboard.py:10-256]()

---

## MLflow Converter

**Source file:** `aim/cli/convert/processors/mlflow.py`

**Entry point function:** `parse_mlflow_logs(repo_inst, tracking_uri, experiment)`

### Options

| Option | Description |
|---|---|
| `--tracking_uri` | MLflow tracking URI (HTTP/HTTPS, database connection string, or local path). If omitted, falls back to the `MLFLOW_TRACKING_URI` environment variable. |
| `-e` / `--experiment` | MLflow experiment ID or name. If omitted, all experiments are converted. |

If neither `--tracking_uri` nor `MLFLOW_TRACKING_URI` is set, the command raises a `ClickException` [aim/cli/convert/commands.py:54-58]().

### Dependencies

Requires the `mlflow` Python package. If the import fails, the command prints an error and returns [aim/cli/convert/processors/mlflow.py:36-40]().

### Data Mapping

For each MLflow run, the converter creates one Aim `Run` object and populates the following fields:

| MLflow source | Aim destination |
|---|---|
| `run.info.run_id` | `aim_run['mlflow_run_id']` |
| `run.data.tags['mlflow.runName']` | `aim_run['mlflow_run_name']` |
| `run.data.tags['mlflow.note.content']` | `aim_run.description` |
| `run.data.params` | `aim_run['params']` |
| Non-`mlflow.*` tags | `aim_run['tags']` |
| Metric history (`client.get_metric_history`) | `aim_run.track(m.value, step=m.step, name=m.key)` |
| Experiment ID | `experiment=ex.experiment_id` (Run constructor) |

[aim/cli/convert/processors/mlflow.py:60-78]()

### Artifact Conversion

Artifacts are downloaded to a `TemporaryDirectory` and categorized by file extension [aim/cli/convert/processors/mlflow.py:81-133]():

| Extension | Aim type | Notes |
|---|---|---|
| `jpg`, `bmp`, `jpeg`, `png`, `gif`, `svg` | `aim.Image` | |
| `txt`, `log`, `py`, `js`, `yaml`, `yml`, `json`, `csv`, `tsv`, `md`, `rst`, `jsonnet` | `aim.Text` | File content read into string |
| `flac`, `mp3`, `wav` | `aim.Audio` | |
| `html` | *(skipped)* | Not yet implemented |
| All others | *(skipped)* | Warning issued |

Artifact batches are tracked at step 0 per artifact directory, with context `{'type': 'image' | 'text' | 'audio'}`.

**Diagram: MLflow conversion data flow**

```mermaid
flowchart TD
    URI["\"--tracking_uri or MLFLOW_TRACKING_URI\""] --> CLIENT["\"mlflow.tracking.client.MlflowClient\""]
    CLIENT --> EXPS["\"client.list_experiments()\""]
    EXPS --> RUNS["\"client.search_runs(ex.experiment_id)\""]
    RUNS --> AIMRUN["\"Run(repo=repo_inst, experiment=ex.experiment_id)\""]
    AIMRUN --> PARAMS["\"aim_run['params'] = run.data.params\""]
    AIMRUN --> TAGS["\"aim_run['tags'] = ...\""]
    AIMRUN --> METRICS["\"client.get_metric_history(run_id, key)\""]
    METRICS --> TRACK["\"aim_run.track(m.value, step=m.step, name=m.key)\""]
    AIMRUN --> ARTIFACTS["\"client.list_artifacts(run_id)\""]
    ARTIFACTS --> DOWNLOAD["\"client.download_artifacts(run_id, path, dst_path)\""]
    DOWNLOAD --> EXT{"\"file extension\""}
    EXT -- "image" --> AIMIMG["\"aim.Image\""]
    EXT -- "text" --> AIMTXT["\"aim.Text\""]
    EXT -- "audio" --> AIMAUDIO["\"aim.Audio\""]
    AIMIMG --> TRACKBATCH["\"aim_run.track(batch, step=0, name=loc, context={'type': ...})\""]
    AIMTXT --> TRACKBATCH
    AIMAUDIO --> TRACKBATCH
```

Sources: [aim/cli/convert/processors/mlflow.py:35-133]()

---

## Weights & Biases Converter

**Source file:** `aim/cli/convert/processors/wandb.py`

**Entry point function:** `parse_wandb_logs(repo_inst, entity, project, run_id)`

### Options

| Option | Required | Description |
|---|---|---|
| `--entity` | Yes | W&B entity (team or user name) |
| `--project` | Yes | W&B project name |
| `--run-id` | No | Specific W&B run ID. If omitted, all runs in the project are converted. |

### Dependencies

Requires the `wandb` Python package. If the import fails, the command prints an error and returns [aim/cli/convert/processors/wandb.py:17-19]().

### Data Mapping

For each W&B run, the converter creates one Aim `Run`:

| W&B source | Aim destination |
|---|---|
| `run.id` | `aim_run['wandb_run_id']` |
| `run.name` | `aim_run['wandb_run_name']` |
| `run.notes` | `aim_run.description` |
| `run.config` | `aim_run['params']` |
| `run.tags` | `aim_run.add_tag(tag)` (per tag) |
| Project name | `experiment=project` (Run constructor) |

[aim/cli/convert/processors/wandb.py:38-61]()

### Metric Conversion

The converter calls `run.scan_history()` to iterate over all logged steps [aim/cli/convert/processors/wandb.py:66-93](). For each record:

- `_step`, `epoch`, and `_timestamp` fields are extracted as tracking metadata.
- Metric keys are parsed to extract context. Keys containing `/` are split: the prefix becomes a `tag` value and the suffix becomes the metric `name`. Train/val/test subsets are inferred from the tag text.
- Metrics without a `/` are tracked with an empty context.

**Metric key parsing example:**

| W&B key | Aim name | Aim context |
|---|---|---|
| `train/loss` | `loss` | `{'tag': 'train', 'subset': 'train'}` |
| `val/accuracy` | `accuracy` | `{'tag': 'val', 'subset': 'val'}` |
| `learning_rate` | `learning_rate` | `{}` |

[aim/cli/convert/processors/wandb.py:74-93]()

### System Metric Conversion

System metrics are fetched via `run.history(stream='system')` and remapped to Aim's system metric naming convention using `_normalize_system_metric_key` [aim/cli/convert/processors/wandb.py:98-121]().

The remapping table normalizes W&B system metric keys (e.g., `system.gpu.0.gpu`) to Aim's internal system metric names (e.g., prefixed with `AIM_RESOURCE_METRIC_PREFIX`):

| W&B system key category | Example W&B key | Aim metric name | Context |
|---|---|---|---|
| CPU | `system.cpu` | `cpu` | `{'tag': 'system'}` |
| Memory | `system.memory` | `memory_percent` | `{'tag': 'system'}` |
| Disk | `system.disk` | `disk_percent` | `{'tag': 'system'}` |
| GPU (per-device) | `system.gpu.0.gpu` | `gpu` | `{'gpu': 0, 'tag': 'system', 'subset': 'gpu'}` |
| GPU memory | `system.gpu.0.memory` | `gpu_memory_percent` | `{'gpu': 0, 'tag': 'system', 'subset': 'gpu'}` |
| Process memory | `system.proc.memory.percent` | `p_memory_percent` | `{'tag': 'system', 'subset': 'proc'}` |

System metrics with no mapping defined in `SYSTEM_METRICS_NAME_MAP` return `None` for the name and are dropped [aim/cli/convert/processors/wandb.py:124-179]().

### Console Logs

The converter attempts to download `output.log` from each W&B run and tracks each line as a `LogLine` object under the `logs` sequence [aim/cli/convert/processors/wandb.py:44-54]().

**Diagram: W&B conversion data flow**

```mermaid
flowchart TD
    ARGS["\"--entity, --project, --run-id\""] --> API["\"wandb.Api()\""]
    API --> RUNS["\"client.runs(entity/project)\""]
    RUNS --> AIMRUN["\"Run(repo=repo_inst, experiment=project)\""]
    AIMRUN --> CONFIG["\"aim_run['params'] = run.config\""]
    AIMRUN --> TAGS2["\"aim_run.add_tag(tag)\""]
    AIMRUN --> LOG["\"run.file('output.log').download()\""]
    LOG --> LOGTRACK["\"aim_run.track(LogLine(line), name='logs')\""]
    AIMRUN --> HISTORY["\"run.scan_history()\""]
    HISTORY --> KEYPARSE["\"_normalize_metric_key(key)\""]
    KEYPARSE --> TRACK["\"aim_run._tracker._track(value, ts, name, step, epoch, context)\""]
    AIMRUN --> SYSHIST["\"run.history(stream='system')\""]
    SYSHIST --> SYSPARSE["\"_normalize_system_metric_key(key)\""]
    SYSPARSE --> SYSTRACK["\"aim_run._tracker._track(value, ts, AIM_RESOURCE_METRIC_PREFIX+name, context)\""]
```

Sources: [aim/cli/convert/processors/wandb.py:14-179]()

---

## Converter Comparison

The table below summarizes what each converter imports and any known limitations.

| Feature | TensorBoard | MLflow | W&B |
|---|---|---|---|
| Scalars/metrics | ✓ | ✓ | ✓ |
| Images | ✓ (`scalars`, `images` plugins) | ✓ (by extension) | ✗ (not yet implemented) |
| Audio | ✓ | ✓ (by extension) | ✗ |
| Text | ✗ | ✓ (by extension) | ✗ |
| Run parameters | ✗ | ✓ (`run.data.params`) | ✓ (`run.config`) |
| Tags | ✗ | ✓ (non-`mlflow.*`) | ✓ |
| Description/notes | ✗ | ✓ | ✓ |
| Console logs | ✗ | ✗ | ✓ (`output.log`) |
| System metrics | ✗ | ✗ | ✓ (remapped) |
| Incremental updates (cache) | ✓ (file mtime cache) | ✗ | ✗ |
| Requires external library | `tensorflow`, `tensorboard` | `mlflow` | `wandb` |
| Artifact download | ✗ | ✓ (temp dir) | ✗ (planned) |
| HTML artifacts | ✗ | ✗ (skipped, warning) | ✗ |

---

## Known Limitations

- **TensorBoard:** Only `scalars` and `images` plugin types are processed. Other plugins (e.g., histograms, embeddings, PR curves) produce a one-time warning and are skipped. The `--flat` flag changes how directories are categorized as runs but does not recover ignored files at the root level [aim/cli/convert/processors/tensorboard.py:204-213]().
- **MLflow:** Artifacts are classified only by file extension. Files with unrecognized extensions are skipped with a warning. HTML files are explicitly skipped with a `TODO` note. The conversion is not incremental; re-running will create duplicate runs [aim/cli/convert/processors/mlflow.py:99-105]().
- **W&B:** Only primitive numeric datatypes are supported for metrics; non-numeric values raise a `ValueError` that is caught and reported per key [aim/cli/convert/processors/wandb.py:93-94](). Media artifacts are not yet transferred. The system history endpoint is sampled (default `samples=1000`), so high-frequency system metrics are downsampled [aim/cli/convert/processors/wandb.py:99]().
- **All converters:** Re-running without cache support (MLflow, W&B) creates new Aim runs on each invocation, resulting in duplicate data. The TensorBoard converter uses file mtime caching to avoid re-processing unchanged files.

---

# Page: Framework Integrations

# Framework Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aim/fastai.py](aim/fastai.py)
- [aim/keras.py](aim/keras.py)
- [aim/mxnet.py](aim/mxnet.py)
- [aim/pytorch_lightning.py](aim/pytorch_lightning.py)
- [aim/sdk/adapters/__init__.py](aim/sdk/adapters/__init__.py)
- [aim/sdk/adapters/fastai.py](aim/sdk/adapters/fastai.py)
- [aim/sdk/adapters/hugging_face.py](aim/sdk/adapters/hugging_face.py)
- [aim/sdk/adapters/keras.py](aim/sdk/adapters/keras.py)
- [aim/sdk/adapters/keras_mixins.py](aim/sdk/adapters/keras_mixins.py)
- [aim/sdk/adapters/lightgbm.py](aim/sdk/adapters/lightgbm.py)
- [aim/sdk/adapters/mxnet.py](aim/sdk/adapters/mxnet.py)
- [aim/sdk/adapters/pytorch_ignite.py](aim/sdk/adapters/pytorch_ignite.py)
- [aim/sdk/adapters/pytorch_lightning.py](aim/sdk/adapters/pytorch_lightning.py)
- [aim/sdk/adapters/tensorflow.py](aim/sdk/adapters/tensorflow.py)
- [aim/sdk/adapters/xgboost.py](aim/sdk/adapters/xgboost.py)
- [aim/sdk/objects/artifact.py](aim/sdk/objects/artifact.py)
- [aim/storage/artifacts/__init__.py](aim/storage/artifacts/__init__.py)
- [aim/storage/artifacts/artifact_registry.py](aim/storage/artifacts/artifact_registry.py)
- [aim/storage/artifacts/filesystem_storage.py](aim/storage/artifacts/filesystem_storage.py)
- [aim/storage/artifacts/s3_storage.py](aim/storage/artifacts/s3_storage.py)
- [aim/tensorflow.py](aim/tensorflow.py)
- [examples/keras_track.py](examples/keras_track.py)
- [examples/mxnet_track.py](examples/mxnet_track.py)
- [examples/pytorch_lightning_track.py](examples/pytorch_lightning_track.py)
- [examples/tensorflow_keras_track.py](examples/tensorflow_keras_track.py)

</details>



## Overview

Aim provides adapter classes for a range of ML frameworks. These adapters wrap Aim's `Run` class and hook into framework-specific training lifecycle events to automatically track metrics, hyperparameters, and system resources. All adapters live under `aim/sdk/adapters/` and are re-exported from top-level `aim.*` modules for convenience.

For detailed documentation on each adapter's hooks and behavior, see page 7.1 (Adapter Pattern). For information about artifact storage backends, see page 7.2 (Artifact Storage).

## Integration Architecture

**Adapter files in `aim/sdk/adapters/` and their relationship to `aim/sdk/run.py`**

```mermaid
flowchart TD
    subgraph adapters["aim/sdk/adapters/"]
        PTL["pytorch_lightning.py\nAimLogger"]
        HF["hugging_face.py\nAimCallback"]
        TFK["tensorflow.py\nAimCallback"]
        K["keras.py\nAimCallback"]
        XI["pytorch_ignite.py\nAimLogger"]
        XGB["xgboost.py\nAimCallback"]
        LGB["lightgbm.py\nAimCallback"]
        FAI["fastai.py\nAimCallback"]
        MX["mxnet.py\nAimLoggingHandler"]
    end

    subgraph core["aim SDK Core"]
        Run["aim/sdk/run.py\nRun"]
        Storage["aim/storage/\nRocksDB + SQLite"]
    end

    PTL --> |"track()/set()"| Run
    HF --> |"track()/set()"| Run
    TFK --> |"track()/set()"| Run
    K --> |"track()/set()"| Run
    XI --> |"track()/set()"| Run
    XGB --> |"track()/set()"| Run
    LGB --> |"track()/set()"| Run
    FAI --> |"track()/set()"| Run
    MX --> |"track()/set()"| Run
    Run --> Storage
```

Sources: [aim/sdk/adapters/pytorch_lightning.py](), [aim/sdk/adapters/hugging_face.py](), [aim/sdk/adapters/keras.py](), [aim/sdk/adapters/tensorflow.py](), [aim/sdk/adapters/pytorch_ignite.py](), [aim/sdk/adapters/xgboost.py](), [aim/sdk/adapters/lightgbm.py](), [aim/sdk/adapters/fastai.py](), [aim/sdk/adapters/mxnet.py]()

## Naming Pattern

Aim adapters use three class names depending on how the framework expects the integration to behave:

| Class Name | Usage | Frameworks |
|---|---|---|
| `AimCallback` | Implements a framework `Callback` interface | Hugging Face, Keras, TF Keras, XGBoost, LightGBM, fastai |
| `AimLogger` | Implements a framework `Logger` interface | PyTorch Lightning, PyTorch Ignite |
| `AimLoggingHandler` | Implements a framework event handler interface | MXNet Gluon |

Each adapter exposes an `experiment` property that returns the underlying `Run` instance. The `Run` is typically created lazily on first access or on the first relevant lifecycle hook. Adapters also maintain `_run_hash` to support resuming an existing run.

Sources: [aim/sdk/adapters/pytorch_lightning.py:46-149](), [aim/sdk/adapters/hugging_face.py:22-45](), [aim/sdk/adapters/keras.py:16-58](), [aim/sdk/adapters/tensorflow.py:17-59](), [aim/sdk/adapters/pytorch_ignite.py:27-88](), [aim/sdk/adapters/xgboost.py:15-57](), [aim/sdk/adapters/lightgbm.py:15-66](), [aim/sdk/adapters/fastai.py:20-62](), [aim/sdk/adapters/mxnet.py:21-196]()

## Common Constructor Parameters

Every adapter accepts the same core set of constructor parameters, which map directly to parameters of the underlying `Run` constructor in `aim/sdk/run.py`.

| Parameter | Type | Default | Description |
|---|---|---|---|
| `repo` | `str \| None` | `None` | Path to the Aim repository. Uses the current directory if `None`. |
| `experiment` | `str \| None` | `None` | Experiment name to assign to the run. |
| `system_tracking_interval` | `int \| None` | `DEFAULT_SYSTEM_TRACKING_INT` | Interval in seconds for logging system metrics (CPU, RAM, GPU). `None` disables system tracking. |
| `log_system_params` | `bool` | `True` | Whether to log system parameters (OS, Python version, etc.) at run start. |
| `capture_terminal_logs` | `bool` | `True` | Whether to capture and track terminal (stdout/stderr) output. |

`DEFAULT_SYSTEM_TRACKING_INT` is defined in `aim/ext/resource/configs.py`.

Sources: [aim/sdk/adapters/hugging_face.py:23-35](), [aim/sdk/adapters/pytorch_lightning.py:47-61](), [aim/sdk/adapters/xgboost.py:16-30](), [aim/sdk/adapters/keras.py:17-30](), [aim/sdk/adapters/tensorflow.py:18-30](), [aim/sdk/adapters/lightgbm.py:22-35](), [aim/sdk/adapters/fastai.py:22-34](), [aim/sdk/adapters/mxnet.py:39-50](), [aim/sdk/adapters/pytorch_ignite.py:43-53]()

## Supported Frameworks

**Top-level alias modules and the adapter files they re-export**

```mermaid
flowchart LR
    subgraph aliases["aim/ top-level aliases"]
        A1["aim/pytorch_lightning.py"]
        A2["aim/keras.py"]
        A3["aim/tensorflow.py"]
        A4["aim/fastai.py"]
        A5["aim/mxnet.py"]
    end
    subgraph adapters["aim/sdk/adapters/"]
        B1["pytorch_lightning.py\nAimLogger"]
        B2["keras.py\nAimCallback\nAimTracker"]
        B3["tensorflow.py\nAimCallback\nAimTracker"]
        B4["fastai.py\nAimCallback"]
        B5["mxnet.py\nAimLoggingHandler"]
        B6["hugging_face.py\nAimCallback"]
        B7["xgboost.py\nAimCallback"]
        B8["lightgbm.py\nAimCallback"]
        B9["pytorch_ignite.py\nAimLogger\nOutputHandler\nOptimizerParamsHandler"]
    end
    A1 --> B1
    A2 --> B2
    A3 --> B3
    A4 --> B4
    A5 --> B5
```

Sources: [aim/pytorch_lightning.py](), [aim/keras.py](), [aim/tensorflow.py](), [aim/fastai.py](), [aim/mxnet.py]()

| Framework | Adapter Class | Import | Source File |
|---|---|---|---|
| PyTorch Lightning | `AimLogger` | `aim.pytorch_lightning` | `aim/sdk/adapters/pytorch_lightning.py` |
| Hugging Face Transformers | `AimCallback` | `aim.hugging_face` | `aim/sdk/adapters/hugging_face.py` |
| Keras (standalone) | `AimCallback` | `aim.keras` | `aim/sdk/adapters/keras.py` |
| TensorFlow Keras | `AimCallback` | `aim.tensorflow` | `aim/sdk/adapters/tensorflow.py` |
| PyTorch Ignite | `AimLogger` | `aim.pytorch_ignite` | `aim/sdk/adapters/pytorch_ignite.py` |
| XGBoost | `AimCallback` | `aim.xgboost` | `aim/sdk/adapters/xgboost.py` |
| LightGBM | `AimCallback` | `aim.lightgbm` | `aim/sdk/adapters/lightgbm.py` |
| fastai | `AimCallback` | `aim.fastai` | `aim/sdk/adapters/fastai.py` |
| MXNet Gluon | `AimLoggingHandler` | `aim.mxnet` | `aim/sdk/adapters/mxnet.py` |

## Framework-Specific Notes

### PyTorch Lightning

`AimLogger` [aim/sdk/adapters/pytorch_lightning.py:46-221]() implements Lightning's `Logger` interface. It supports distributed training through `@rank_zero_experiment` and `@rank_zero_only` decorators, ensuring only the rank-0 process logs.

Metric names are parsed by `parse_context()` [aim/sdk/adapters/pytorch_lightning.py:179-196]() using configurable `context_prefixes` and `context_postfixes` dicts. By default, metric names starting with `train_`, `val_`, or `test_` are stripped of their prefix and recorded with a `subset` context key. The deprecated `train_metric_prefix`, `val_metric_prefix`, `test_metric_prefix` constructor arguments perform the same function.

- `log_hyperparams()` stores hyperparameters under the `hparams` key on the run.
- `log_metrics()` calls `run.track()` with parsed name and context.
- An existing run can be resumed by passing `run_hash` to the constructor.

**`AimLogger` call flow**

```mermaid
flowchart LR
    PLTrainer["pl.Trainer(logger=AimLogger)"]
    PLTrainer --> |"log_hyperparams(params)"| logHP["log_hyperparams()\nrun.set(('hparams', key), value)"]
    PLTrainer --> |"log_metrics(metrics, step)"| logM["log_metrics()\nparse_context(k)"]
    logM --> |"run.track(v, name, step, epoch, context)"| Run["aim/sdk/run.py\nRun"]
```

Sources: [aim/sdk/adapters/pytorch_lightning.py:46-221](), [examples/pytorch_lightning_track.py]()

### Hugging Face Transformers

`AimCallback` [aim/sdk/adapters/hugging_face.py:22-155]() implements `transformers.trainer_callback.TrainerCallback`.

| Hook | Action |
|---|---|
| `on_init_end` | Initializes the Aim run |
| `on_train_begin` | Records training arguments under `hparams` and model config under `model` |
| `on_log` | Strips `train_`/`eval_`/`test_` prefixes, assigns `subset` context, calls `run.track()` |
| `on_train_end` | Calls `close()` |

Only the world-process-zero rank logs; others return early via `state.is_world_process_zero` check. Non-numeric log values are skipped with a warning (see `_log_value_warned` flag).

Sources: [aim/sdk/adapters/hugging_face.py:22-155]()

### Keras / TF Keras

Both `aim/sdk/adapters/keras.py` and `aim/sdk/adapters/tensorflow.py` define an `AimCallback` that multiple-inherits from `TrackerKerasCallbackMetricsEpochEndMixin` and the framework's native `Callback` class.

**Keras adapter inheritance**

```mermaid
classDiagram
    class TrackerKerasCallbackMetricsEpochEndMixin {
        +on_epoch_end(epoch, logs)
        +_log_epoch_metrics(epoch, logs)
        +_get_learning_rate()
    }
    class NativeCallback["keras.callbacks.Callback\nor tf.keras.callbacks.Callback"]
    class AimCallback {
        -_run: Run
        -_run_hash: str
        +experiment: Run
        +close()
    }
    AimCallback --|> TrackerKerasCallbackMetricsEpochEndMixin
    AimCallback --|> NativeCallback
```

The mixin's `_log_epoch_metrics()` [aim/sdk/adapters/keras_mixins.py:13-29]() separates the `logs` dict: keys starting with `val_` go to `subset=val`, all others to `subset=train`. It also tracks the learning rate via `_get_learning_rate()`.

Unlike most adapters, Keras adapters create the `Run` at construction time, not lazily. `AimTracker` is a backward-compatible alias for `AimCallback` in both modules.

Sources: [aim/sdk/adapters/keras.py](), [aim/sdk/adapters/tensorflow.py](), [aim/sdk/adapters/keras_mixins.py]()

### XGBoost

`AimCallback` [aim/sdk/adapters/xgboost.py:15-93]() implements `xgboost.callback.TrainingCallback`.

| Hook | Action |
|---|---|
| `before_training` | Calls `setup()` to create the run |
| `after_iteration` | Iterates `evals_log`; tracks score with `context={'stdv': False}` and optionally stdv with `context={'stdv': True}` |
| `after_training` | Calls `close()` |

Sources: [aim/sdk/adapters/xgboost.py:15-93]()

### LightGBM

`AimCallback` [aim/sdk/adapters/lightgbm.py:15-103]() is a callable (not inheriting from LightGBM's callback base). LightGBM calls it with a `CallbackEnv` at each iteration. It reads `env.evaluation_result_list` and calls `run.track()` with a `data_name` context key for each item.

Sources: [aim/sdk/adapters/lightgbm.py:15-103]()

### PyTorch Ignite

`AimLogger` [aim/sdk/adapters/pytorch_ignite.py:27-138]() extends Ignite's `BaseLogger`. Two additional handler classes are provided:

- `OutputHandler` [aim/sdk/adapters/pytorch_ignite.py:147-196](): logs engine output metrics and state attributes per event.
- `OptimizerParamsHandler` [aim/sdk/adapters/pytorch_ignite.py:199-223](): logs optimizer parameter group values (e.g., learning rate) per event.

Sources: [aim/sdk/adapters/pytorch_ignite.py]()

### fastai

`AimCallback` [aim/sdk/adapters/fastai.py:20-148]() extends fastai's `Callback`. `before_fit` calls `gather_args()` to collect learner and dataloader configuration and logs it as hyperparameters. `after_batch` tracks batch loss and optimizer hyperparameters. `after_epoch` tracks epoch-level metrics.

Sources: [aim/sdk/adapters/fastai.py]()

### MXNet Gluon

`AimLoggingHandler` [aim/sdk/adapters/mxnet.py:21-200]() extends multiple Gluon `Estimator` event handler interfaces: `TrainBegin`, `TrainEnd`, `EpochBegin`, `EpochEnd`, `BatchBegin`, `BatchEnd`. It logs training parameters at `train_begin` and tracks metrics at `epoch_end` or at `batch_end` depending on the `log_interval` constructor argument.

Sources: [aim/sdk/adapters/mxnet.py:21-200]()

## Distributed Training Support

Several adapters guard against duplicate logging in multi-process training:

- PyTorch Lightning decorates `log_hyperparams` and `log_metrics` with `@rank_zero_only` and the `experiment` property with `@rank_zero_experiment` [aim/sdk/adapters/pytorch_lightning.py:127-178](). These decorators are imported from `lightning.pytorch.utilities` or `pytorch_lightning.utilities` depending on which package is installed.
- Hugging Face `AimCallback` checks `state.is_world_process_zero` at the top of each hook [aim/sdk/adapters/hugging_face.py:46-95]().

For multi-host scenarios, any adapter can point to a remote Aim server by setting `repo` to a remote URI (e.g., `aim://host:port`). See page 9 (Remote Tracking) for details.

Sources: [aim/sdk/adapters/pytorch_lightning.py:127-178](), [aim/sdk/adapters/hugging_face.py:46-95]()

## Extending Framework Integrations

All adapters expose an `experiment` property that returns the underlying `Run` instance. This allows custom tracking beyond what the adapter hooks provide — such as logging images, audio, or text — by calling `run.track()`, `run.set()`, or `run.log_artifact()` directly on the object returned by `adapter.experiment`.

Custom adapters can subclass existing ones and override specific lifecycle hooks to add or modify tracking behavior. See page 7.1 (Adapter Pattern) for full details on each adapter's hook methods.

Sources: [aim/sdk/adapters/pytorch_lightning.py:126-149](), [aim/sdk/adapters/hugging_face.py:40-45](), [aim/sdk/adapters/xgboost.py:34-38]()

## Artifact Storage

Aim supports storing artifacts (files, models, etc.) in various backends through its storage system:

```mermaid
flowchart LR
    Run --> |"Creates"| Artifact["Artifact Object"]
    Artifact --> |"upload()"| StorageRegistry["Storage Registry"]
    StorageRegistry --> FSStorage["Filesystem Storage"]
    StorageRegistry --> S3Storage["S3 Storage"]
    
    subgraph "Storage Types" 
        FSStorage
        S3Storage
    end
```

Sources: [aim/storage/artifacts/artifact_registry.py](), [aim/storage/artifacts/s3_storage.py](), [aim/storage/artifacts/filesystem_storage.py]()

Framework adapters can leverage this storage capability to save model checkpoints, outputs, or other large artifacts. The system supports:

1. Local filesystem storage (`file://` scheme)
2. Amazon S3 compatible storage (`s3://` scheme)

## Best Practices

When using Aim's framework integrations:

1. **Context Organization**: Use contexts to organize metrics by training phase (train/val/test)
2. **Run Naming**: Set meaningful experiment and run names for better organization
3. **Custom Tracking**: Use the `experiment` property for custom tracking needs
4. **Resource Monitoring**: Enable system tracking for resource usage monitoring
5. **Cleanup**: Ensure runs are properly closed after training

For framework-specific guidance, refer to the [Integration Guides](#7.1).

Sources: [docs/source/using/integration_guides.md](), [docs/source/quick_start/integrations.md]()

---

# Page: Adapter Pattern

# Adapter Pattern

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aim/fastai.py](aim/fastai.py)
- [aim/keras.py](aim/keras.py)
- [aim/mxnet.py](aim/mxnet.py)
- [aim/pytorch_lightning.py](aim/pytorch_lightning.py)
- [aim/sdk/adapters/__init__.py](aim/sdk/adapters/__init__.py)
- [aim/sdk/adapters/fastai.py](aim/sdk/adapters/fastai.py)
- [aim/sdk/adapters/hugging_face.py](aim/sdk/adapters/hugging_face.py)
- [aim/sdk/adapters/keras.py](aim/sdk/adapters/keras.py)
- [aim/sdk/adapters/keras_mixins.py](aim/sdk/adapters/keras_mixins.py)
- [aim/sdk/adapters/lightgbm.py](aim/sdk/adapters/lightgbm.py)
- [aim/sdk/adapters/mxnet.py](aim/sdk/adapters/mxnet.py)
- [aim/sdk/adapters/pytorch_ignite.py](aim/sdk/adapters/pytorch_ignite.py)
- [aim/sdk/adapters/pytorch_lightning.py](aim/sdk/adapters/pytorch_lightning.py)
- [aim/sdk/adapters/tensorflow.py](aim/sdk/adapters/tensorflow.py)
- [aim/sdk/adapters/xgboost.py](aim/sdk/adapters/xgboost.py)
- [aim/sdk/objects/artifact.py](aim/sdk/objects/artifact.py)
- [aim/storage/artifacts/__init__.py](aim/storage/artifacts/__init__.py)
- [aim/storage/artifacts/artifact_registry.py](aim/storage/artifacts/artifact_registry.py)
- [aim/storage/artifacts/filesystem_storage.py](aim/storage/artifacts/filesystem_storage.py)
- [aim/storage/artifacts/s3_storage.py](aim/storage/artifacts/s3_storage.py)
- [aim/tensorflow.py](aim/tensorflow.py)
- [examples/keras_track.py](examples/keras_track.py)
- [examples/mxnet_track.py](examples/mxnet_track.py)
- [examples/pytorch_lightning_track.py](examples/pytorch_lightning_track.py)
- [examples/tensorflow_keras_track.py](examples/tensorflow_keras_track.py)

</details>



This page covers the structure and behavior of Aim's framework adapter layer: the classes in `aim/sdk/adapters/` that translate framework-native callback/logging hooks into calls on the Aim `Run` API. For information about the `Run` class and its tracking methods, see [3.1](#3.1) and [3.2](#3.2). For artifact storage (S3, filesystem), see [7.2](#7.2).

---

## Purpose

Each adapter wraps a single `Run` instance and implements the callback or logger interface required by the target framework. The adapter's job is to:

1. Lazily create a `Run` when the framework first signals training has started.
2. Translate framework-native metric dictionaries and event hooks into `run.track()` calls with appropriate `name`, `step`, `epoch`, and `context` arguments.
3. Forward hyperparameter dictionaries to `run.set()`.
4. Close the `Run` when the framework signals training has ended.

---

## Common Constructor Parameters

Every adapter accepts the same set of configuration parameters, regardless of the target framework.

| Parameter | Type | Default | Description |
|---|---|---|---|
| `repo` | `Optional[str]` | `None` | Path to the Aim repository. Uses default if `None`. |
| `experiment` | `Optional[str]` | `None` | Experiment name to assign to the `Run`. |
| `system_tracking_interval` | `Optional[int]` | `DEFAULT_SYSTEM_TRACKING_INT` | Interval in seconds for CPU/memory/GPU metric collection. |
| `log_system_params` | `Optional[bool]` | `True` | Whether to log system parameters at run start. |
| `capture_terminal_logs` | `Optional[bool]` | `True` | Whether to capture stdout/stderr to the run. |

`DEFAULT_SYSTEM_TRACKING_INT` is imported from `aim.ext.resource.configs` in each adapter.

---

## Shared Structural Pattern

All adapters follow the same internal structure regardless of which framework they target.

**Diagram: Internal Structure of an Adapter**

```mermaid
classDiagram
    class "FrameworkBaseClass" {
        <<framework>>
    }
    class "AimCallback_or_AimLogger" {
        -_run: Run
        -_run_hash: str
        -_repo_path: str
        -_experiment_name: str
        +experiment: Run
        +setup()
        +close()
        +__del__()
    }
    class "Run" {
        +track(value, name, step, epoch, context)
        +set(key, value, strict)
        +close()
        +hash: str
    }

    "FrameworkBaseClass" <|-- "AimCallback_or_AimLogger"
    "AimCallback_or_AimLogger" --> "Run" : "creates and owns"
```

Sources: [aim/sdk/adapters/hugging_face.py:22-155](), [aim/sdk/adapters/xgboost.py:15-93](), [aim/sdk/adapters/keras.py:16-76]()

**Lazy initialization sequence:**

The `Run` object is not created at construction time. It is created the first time the `experiment` property is accessed, which happens when the first framework hook fires.

**Diagram: Run Initialization Sequence**

```mermaid
sequenceDiagram
    participant "Framework" as fw
    participant "AimCallback" as cb
    participant "Run" as run

    fw->>cb: "on_train_begin / before_training / before_fit"
    cb->>cb: "setup() called"
    cb->>run: "Run(repo=..., experiment=...)"
    run-->>cb: "run instance"
    cb->>run: "run.set(hparams, ...)"
    fw->>cb: "on_log / after_iteration / epoch_end"
    cb->>run: "run.track(value, name, step, context)"
    fw->>cb: "on_train_end / after_training"
    cb->>run: "run.close()"
```

Sources: [aim/sdk/adapters/hugging_face.py:46-95](), [aim/sdk/adapters/xgboost.py:39-83](), [aim/sdk/adapters/fastai.py:44-71]()

---

## Adapter Inventory

**Diagram: Adapters, Class Names, and Public Import Paths**

```mermaid
graph LR
    subgraph "aim/sdk/adapters/"
        hf["hugging_face.py\nAimCallback"]
        pl["pytorch_lightning.py\nAimLogger"]
        xgb["xgboost.py\nAimCallback"]
        keras["keras.py\nAimCallback"]
        tf["tensorflow.py\nAimCallback"]
        mx["mxnet.py\nAimLoggingHandler"]
        ign["pytorch_ignite.py\nAimLogger"]
        fai["fastai.py\nAimCallback"]
        lgbm["lightgbm.py\nAimCallback"]
    end

    subgraph "Public aliases (aim/*.py)"
        aim_pl["aim.pytorch_lightning"]
        aim_mx["aim.mxnet"]
        aim_tf["aim.tensorflow"]
        aim_keras["aim.keras"]
        aim_fai["aim.fastai"]
    end

    pl --> aim_pl
    mx --> aim_mx
    tf --> aim_tf
    keras --> aim_keras
    fai --> aim_fai
```

Sources: [aim/pytorch_lightning.py:1-3](), [aim/mxnet.py:1-3](), [aim/tensorflow.py:1-4](), [aim/keras.py:1-4](), [aim/fastai.py:1-3]()

---

## Hugging Face

**File:** `aim/sdk/adapters/hugging_face.py`  
**Class:** `AimCallback(TrainerCallback)`  
**Import:** `from aim.sdk.adapters.hugging_face import AimCallback`

Extends `transformers.trainer_callback.TrainerCallback`. The `Trainer` class in the Hugging Face Transformers library calls these hooks at fixed points during training.

| Hook | Aim Action |
|---|---|
| `on_init_end` | Calls `setup(state=state)` to create the `Run` early. |
| `on_train_begin` | Calls `setup(args, state, model)` to log training arguments and model config via `run.set()`. |
| `on_log` | Iterates over `logs` dict. Strips `train_`, `eval_`, `test_` prefixes to derive `context={'subset': ...}`. Calls `run.track()` for numeric values only. |
| `on_train_end` | Calls `close()`. |

The `on_log` handler uses `AimCallback.find_most_common_substring` to detect sub-dataset names when a metric key contains an underscore after the prefix [aim/sdk/adapters/hugging_face.py:103-132]().

Non-numeric values trigger a one-time warning via the `_log_value_warned` flag and are skipped [aim/sdk/adapters/hugging_face.py:116-124]().

Sources: [aim/sdk/adapters/hugging_face.py:1-156]()

---

## XGBoost

**File:** `aim/sdk/adapters/xgboost.py`  
**Class:** `AimCallback(TrainingCallback)`  
**Import:** `from aim.sdk.adapters.xgboost import AimCallback`

Extends `xgboost.callback.TrainingCallback`.

| Hook | Aim Action |
|---|---|
| `before_training` | Calls `setup()` to create the `Run`. |
| `after_iteration` | Iterates over `evals_log` dict. For each `(data, metric_name)` pair, tracks the score with `context={'stdv': False}`. If the log entry is a tuple `(score, stdv)`, also tracks with `context={'stdv': True}`. |
| `after_training` | Calls `close()`. |

`after_iteration` must return `False` to signal to XGBoost that training should continue [aim/sdk/adapters/xgboost.py:63-80]().

Sources: [aim/sdk/adapters/xgboost.py:1-93]()

---

## Keras and TF Keras

Both the standalone Keras adapter and the TensorFlow Keras adapter share a mixin that provides the epoch-end tracking logic.

### `TrackerKerasCallbackMetricsEpochEndMixin`

**File:** `aim/sdk/adapters/keras_mixins.py`  
**Class:** `TrackerKerasCallbackMetricsEpochEndMixin`

This mixin provides `on_epoch_end` and `_log_epoch_metrics`. It is used by both Keras and TF Keras adapters via multiple inheritance.

`_log_epoch_metrics` splits `logs` into train and validation groups by checking for the `val_` prefix:

- Train metrics: logged with `context={'subset': 'train'}`.
- Validation metrics: logged with the `val_` prefix stripped and `context={'subset': 'val'}`.
- Learning rate (if available): read from `self.model.optimizer.lr` and logged as `lr` with `context={'subset': 'train'}`.

Sources: [aim/sdk/adapters/keras_mixins.py:1-29]()

### `AimCallback` (Keras)

**File:** `aim/sdk/adapters/keras.py`  
**Class:** `AimCallback(TrackerKerasCallbackMetricsEpochEndMixin, Callback)`

Inherits from both the Aim mixin and `keras.callbacks.Callback`. The `Run` is created eagerly in `__init__`, unlike the deferred pattern used by other adapters [aim/sdk/adapters/keras.py:31-46]().

`AimTracker` is kept as a backward-compatibility alias for `AimCallback` [aim/sdk/adapters/keras.py:76]().

Sources: [aim/sdk/adapters/keras.py:1-77]()

### `AimCallback` (TF Keras)

**File:** `aim/sdk/adapters/tensorflow.py`  
**Class:** `AimCallback(TrackerKerasCallbackMetricsEpochEndMixin, Callback)`

Identical structure to the Keras adapter but uses `tensorflow.keras.callbacks.Callback` as the base [aim/sdk/adapters/tensorflow.py:17]().

`AimTracker` alias also provided [aim/sdk/adapters/tensorflow.py:77]().

Sources: [aim/sdk/adapters/tensorflow.py:1-78]()

---

## MXNet

**File:** `aim/sdk/adapters/mxnet.py`  
**Class:** `AimLoggingHandler(TrainBegin, TrainEnd, EpochBegin, EpochEnd, BatchBegin, BatchEnd)`  
**Import:** `from aim.mxnet import AimLoggingHandler`

Extends multiple MXNet Gluon estimator event-handler base classes. Unlike the other adapters, this class is passed to the estimator as an event handler, not registered as a callback.

| Hook | Aim Action |
|---|---|
| `train_begin` | Calls `setup()` with extracted optimizer, learning rate, and architecture params. Logs them via `run.set()`. |
| `epoch_end` | Iterates over `self.metrics`. Parses `"context_name metric_name"` format from metric names. Tracks via `run.track()` with a `context={'subset': context_name}`. |
| `batch_end` | When `log_interval` is an integer, tracks per-batch metrics at the configured interval. |

The `priority` parameter controls execution order among handlers; defaults to `np.inf` so Aim runs last [aim/sdk/adapters/mxnet.py:60-61]().

Sources: [aim/sdk/adapters/mxnet.py:1-200]()

---

## PyTorch Ignite

**File:** `aim/sdk/adapters/pytorch_ignite.py`  
**Classes:** `AimLogger`, `OutputHandler`, `OptimizerParamsHandler`  
**Import:** `from aim.sdk.adapters.pytorch_ignite import AimLogger`

Extends `ignite.contrib.handlers.base_logger.BaseLogger`.

The Ignite integration uses a three-class design:

| Class | Base | Role |
|---|---|---|
| `AimLogger` | `BaseLogger` | Owns the `Run`. Provides `log_params()` and `log_metrics()`. |
| `OutputHandler` | `BaseOutputHandler` | Called on engine events; reads engine outputs and calls `logger.log_metrics()`. |
| `OptimizerParamsHandler` | `BaseOptimizerParamsHandler` | Reads optimizer `param_groups` at an engine event and calls `logger.log_metrics()`. |

`AimLogger._create_output_handler` and `_create_opt_params_handler` factory methods produce `OutputHandler` and `OptimizerParamsHandler` instances respectively [aim/sdk/adapters/pytorch_ignite.py:140-144]().

`OutputHandler.__call__` validates that the logger passed to it is an `AimLogger`, then calls `logger.log_metrics()` with the rendered engine outputs [aim/sdk/adapters/pytorch_ignite.py:178-196]().

`OptimizerParamsHandler.__call__` extracts per-group parameter values from `optimizer.param_groups` and calls `logger.log_metrics()` [aim/sdk/adapters/pytorch_ignite.py:212-223]().

Prefix-based context mapping (`train_`, `val_`, `test_`) is performed inside `AimLogger.log_metrics` [aim/sdk/adapters/pytorch_ignite.py:104-117]().

Sources: [aim/sdk/adapters/pytorch_ignite.py:1-224]()

---

## FastAI

**File:** `aim/sdk/adapters/fastai.py`  
**Class:** `AimCallback(Callback)`  
**Import:** `from aim.fastai import AimCallback`

Extends `fastai.learner.Callback`. Uses `fastcore.basics.store_attr` to store constructor arguments as instance attributes [aim/sdk/adapters/fastai.py:29]().

| Hook | Aim Action |
|---|---|
| `before_fit` | Calls `gather_args()` to collect learner config (input dims, batch size, device, model params), formats with `format_config()`, and calls `setup()`. |
| `after_batch` | Tracks `train_loss` per batch. Also tracks each optimizer hyperparameter (e.g. `lr`) per parameter group. |
| `before_epoch` | Resets all metrics. |
| `after_epoch` | Iterates over `self.recorder.metric_names` and logs each metric value that is not `train_loss`, `epoch`, or `time`. |

`gather_args` collects learner-level and callback-level configs stored by `store_attr`, then adds input shape and optimizer state [aim/sdk/adapters/fastai.py:99-130]().

`format_config` recursively converts config values so that any object with `__stored_args__` is serialized as a dict [aim/sdk/adapters/fastai.py:132-148]().

Sources: [aim/sdk/adapters/fastai.py:1-149]()

---

## LightGBM

**File:** `aim/sdk/adapters/lightgbm.py`  
**Class:** `AimCallback`  
**Import:** `from aim.sdk.adapters.lightgbm import AimCallback`

Unlike most other adapters, `AimCallback` for LightGBM does not inherit from a framework base class. LightGBM's callback protocol requires a callable with `order` and `before_iteration` attributes.

`AimCallback.__call__` is invoked by LightGBM at each iteration with a `CallbackEnv` object [aim/sdk/adapters/lightgbm.py:76-93]():

- If `env.iteration == env.begin_iteration`, calls `setup()`.
- Calls `before_tracking(env=env)` (no-op by default, meant to be overridden by subclasses).
- Iterates over `env.evaluation_result_list`. Each item is either a 4-tuple `(data_name, eval_name, result, _)` or a 5-tuple containing mean and stdv. Tracks results with `context={'data_name': data_name}`.
- Calls `after_tracking(env=env)` (no-op by default).

`order = 25` and `before_iteration = False` are set as class-level attributes required by LightGBM's callback dispatch [aim/sdk/adapters/lightgbm.py:39-40]().

Sources: [aim/sdk/adapters/lightgbm.py:1-103]()

---

## PyTorch Lightning

**File:** `aim/sdk/adapters/pytorch_lightning.py`  
**Class:** `AimLogger(Logger)`  
**Import:** `from aim.pytorch_lightning import AimLogger`

Extends the Lightning `Logger` base class (imported from either `lightning.pytorch` or `pytorch_lightning` depending on availability) [aim/sdk/adapters/pytorch_lightning.py:11-38]().

| Method | Aim Action |
|---|---|
| `experiment` (property) | Lazily creates the `Run`. If `run_hash` is set, resumes that run with `force_resume=True`. |
| `log_hyperparams` | Converts `Namespace` or `OmegaConf` objects to plain dicts. Stores each key under `('hparams', key)` via `run.set()`. |
| `log_metrics` | Pops `epoch` from the metrics dict, then calls `parse_context()` for each remaining metric. Calls `run.track()`. |
| `finalize` | Calls `run.close()` and clears `self._run`. Only runs on rank 0 via `@rank_zero_only`. |

### Context Parsing

`parse_context` strips metric name prefixes and postfixes to derive Aim context keys. Configuration is passed via `context_prefixes` and `context_postfixes` constructor arguments [aim/sdk/adapters/pytorch_lightning.py:179-196]().

Default context prefix mapping:

```
context_prefixes = {
    'subset': {
        'train': 'train_',
        'val':   'val_',
        'test':  'test_',
    }
}
```

A metric named `train_loss` would be tracked as `name='loss'` with `context={'subset': 'train'}`.

The deprecated `train_metric_prefix`, `val_metric_prefix`, and `test_metric_prefix` constructor arguments map to the `context_prefixes['subset']` dict with deprecation warnings [aim/sdk/adapters/pytorch_lightning.py:74-104]().

### Distributed Training

All public methods are decorated with `@rank_zero_only` so that only process rank 0 writes to Aim during distributed training [aim/sdk/adapters/pytorch_lightning.py:151-177]().

The `experiment` property is decorated with `@rank_zero_experiment` so that accessing it from non-zero ranks returns `None` rather than creating a spurious run [aim/sdk/adapters/pytorch_lightning.py:127-149]().

Sources: [aim/sdk/adapters/pytorch_lightning.py:1-221]()

---

## Summary Table

| Framework | File | Class Name | Base Class | Run Init Strategy |
|---|---|---|---|---|
| Hugging Face | `hugging_face.py` | `AimCallback` | `TrainerCallback` | Deferred via `setup()` |
| XGBoost | `xgboost.py` | `AimCallback` | `TrainingCallback` | Deferred via `setup()` |
| Keras | `keras.py` | `AimCallback` | `keras.callbacks.Callback` | Eager in `__init__` |
| TF Keras | `tensorflow.py` | `AimCallback` | `tensorflow.keras.callbacks.Callback` | Eager in `__init__` |
| MXNet | `mxnet.py` | `AimLoggingHandler` | Multiple Gluon event handlers | Deferred via `setup()` |
| PyTorch Ignite | `pytorch_ignite.py` | `AimLogger` | `BaseLogger` | Deferred via `experiment` property |
| FastAI | `fastai.py` | `AimCallback` | `fastai.learner.Callback` | Deferred via `setup()` |
| LightGBM | `lightgbm.py` | `AimCallback` | None (callable protocol) | Deferred via `setup()` |
| PyTorch Lightning | `pytorch_lightning.py` | `AimLogger` | `Logger` | Deferred via `experiment` property |

Sources: [aim/sdk/adapters/__init__.py](), [aim/sdk/adapters/hugging_face.py](), [aim/sdk/adapters/xgboost.py](), [aim/sdk/adapters/keras.py](), [aim/sdk/adapters/tensorflow.py](), [aim/sdk/adapters/mxnet.py](), [aim/sdk/adapters/pytorch_ignite.py](), [aim/sdk/adapters/fastai.py](), [aim/sdk/adapters/lightgbm.py](), [aim/sdk/adapters/pytorch_lightning.py]()

---

# Page: Artifact Storage

# Distributed Training Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aim/pytorch_lightning.py](aim/pytorch_lightning.py)
- [aim/sdk/adapters/pytorch_lightning.py](aim/sdk/adapters/pytorch_lightning.py)
- [aim/sdk/objects/artifact.py](aim/sdk/objects/artifact.py)
- [aim/storage/artifacts/__init__.py](aim/storage/artifacts/__init__.py)
- [aim/storage/artifacts/artifact_registry.py](aim/storage/artifacts/artifact_registry.py)
- [aim/storage/artifacts/filesystem_storage.py](aim/storage/artifacts/filesystem_storage.py)
- [aim/storage/artifacts/s3_storage.py](aim/storage/artifacts/s3_storage.py)
- [docs/source/_static/images/ui/run_details/run-overview-artifacts.png](docs/source/_static/images/ui/run_details/run-overview-artifacts.png)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/refs/cli.md](docs/source/refs/cli.md)
- [docs/source/using/artifacts.md](docs/source/using/artifacts.md)
- [docs/source/using/manage_runs.md](docs/source/using/manage_runs.md)
- [docs/source/using/search.md](docs/source/using/search.md)
- [examples/pytorch_lightning_track.py](examples/pytorch_lightning_track.py)

</details>



## Overview

This page explains how Aim handles tracking metrics from distributed training environments across various machine learning frameworks. Distributed training involves multiple processes or machines working together to train a model, which presents unique challenges for metric tracking and visualization.

Aim's distributed training support ensures that metrics from all processes in a distributed training job are correctly captured and associated with a single run, providing a unified view of the training process.

Sources: [aim/sdk/adapters/distributed_hugging_face.py:279-459](), [aim/distributed_hugging_face.py:1-3]()

## Supported Frameworks

Aim provides distributed training support for several popular ML frameworks:

| Framework | Adapter Class | Distributed Training Support |
|-----------|--------------|---------------------------|
| Hugging Face Transformers | `AimCallback` | Full support with specialized distributed implementation |
| PyTorch Lightning | `AimCallback` | Native support through rank-aware callbacks |
| PyTorch Ignite | `AimLogger` | Support through engine state detection |
| Keras/TensorFlow | `AimCallback` | Basic support |
| XGBoost | `AimCallback` | Basic support |
| MXNet | `AimLoggingHandler` | Basic support |

Sources: [aim/sdk/adapters/hugging_face.py:22-156](), [aim/sdk/adapters/xgboost.py:15-94](), [aim/sdk/adapters/pytorch_ignite.py:27-224](), [aim/sdk/adapters/keras.py:16-77](), [aim/sdk/adapters/tensorflow.py:17-77](), [aim/sdk/adapters/mxnet.py:21-200]()

## Architecture Overview

### Distributed Training Pattern

```mermaid
flowchart TB
    subgraph "Distributed Training Environment"
        Rank0["Main Process (Rank 0)"]
        Rank1["Worker Process (Rank 1)"]
        Rank2["Worker Process (Rank 2)"]
        Rank3["Worker Process (Rank N)"]
    end
    
    subgraph "Aim Tracking"
        AimRun["Single Aim Run"]
        Storage["Aim Storage"]
    end
    
    Rank0 -->|"Direct tracking"| AimRun
    Rank1 -->|"Send metrics to main process"| Rank0
    Rank2 -->|"Send metrics to main process"| Rank0
    Rank3 -->|"Send metrics to main process"| Rank0
    
    AimRun -->|"Persists data"| Storage
```

Aim's distributed training support follows the primary pattern where:

1. Only one process (typically rank 0) is responsible for creating and managing the Aim Run
2. Worker processes send their metrics to the main process, which centralizes data collection
3. All metrics from all processes are stored in a single Aim Run for unified visualization

This pattern prevents duplication of runs and ensures that metrics from distributed training can be properly tracked and visualized.

Sources: [aim/sdk/adapters/distributed_hugging_face.py:279-319](), [aim/sdk/adapters/hugging_face.py:22-156]()

## Hugging Face Distributed Integration

The most comprehensive distributed training support in Aim is for Hugging Face Transformers, using the specialized `AimCallback` implementation in the `distributed_hugging_face` module.

### Architecture of Distributed Hugging Face Integration

```mermaid
flowchart TD
    subgraph "Node 1"
        MainProcess["Main Process (Rank 0)"]
        subgraph "Main Process Components"
            AimCallback["AimCallback"]
            MetricsReceiver["MetricsReceiver"]
            Run["Aim Run"]
        end
    end
    
    subgraph "Node 2+"
        WorkerProcess["Worker Process (Rank > 0)"]
        subgraph "Worker Process Components"
            WorkerCallback["AimCallback"]
            MetricsReporter["MetricsReporter"]
            ResourceTracker["ResourceTrackerForwarder"]
        end
    end
    
    MainProcess -->|"1. Initialize"| AimCallback
    AimCallback -->|"2. Create"| Run
    AimCallback -->|"3. Initialize"| MetricsReceiver
    
    WorkerProcess -->|"1. Initialize"| WorkerCallback
    WorkerCallback -->|"2. Initialize"| MetricsReporter
    MetricsReporter -->|"3. Initialize"| ResourceTracker
    
    ResourceTracker -->|"4. Track system metrics"| MetricsReporter
    MetricsReporter -->|"5. Send metrics"| MetricsReceiver
    MetricsReceiver -->|"6. Forward metrics"| Run
    
    Run -->|"7. Store in repository"| AimRepo["Aim Repository"]
```

Sources: [aim/sdk/adapters/distributed_hugging_face.py:64-277](), [aim/sdk/adapters/distributed_hugging_face.py:279-459]()

### Metrics Flow in Distributed Training

```mermaid
sequenceDiagram
    participant Worker as Worker Process
    participant ResourceTracker as ResourceTrackerForwarder
    participant Reporter as MetricsReporter
    participant Receiver as MetricsReceiver
    participant Main as Main Process
    participant Run as Aim Run
    
    Worker->>ResourceTracker: System metrics update
    ResourceTracker->>Reporter: Forward system metrics
    Reporter->>Reporter: Format metrics as packet
    Reporter->>Receiver: Send metrics packet
    Receiver->>Receiver: Decode packet
    Receiver->>Main: Forward decoded metrics
    Main->>Run: Track metrics with worker context
    Run->>Run: Store metrics with worker identification
```

Sources: [aim/sdk/adapters/distributed_hugging_face.py:64-103](), [aim/sdk/adapters/distributed_hugging_face.py:150-224](), [aim/sdk/adapters/distributed_hugging_face.py:399-443]()

## Implementation Details

### Communication Protocol

The distributed Hugging Face integration uses a socket-based communication protocol with the following components:

1. **MetricsReceiver**: A server running on the main process (rank 0) that accepts connections from worker processes
2. **MetricsReporter**: A client running on worker processes that sends system metrics to the main process
3. **Packet Format**: A simple protocol that encodes metrics as JSON with a length-prefixed header

This protocol ensures reliable transmission of metrics from workers to the main process, even in environments with limited network connectivity.

Sources: [aim/sdk/adapters/distributed_hugging_face.py:42-53](), [aim/sdk/adapters/distributed_hugging_face.py:150-224]()

### Worker Identification

To properly identify metrics coming from different workers, Aim uses a context-based approach:

```python
context = {
    'rank': worker_rank,
    'node_rank': node_rank,
    # GPU metrics include additional context
    'gpu': gpu_idx  # Only for GPU metrics
}
```

This context is attached to metrics tracked from worker processes, allowing for proper filtering and visualization in the Aim UI.

Sources: [aim/sdk/adapters/distributed_hugging_face.py:399-443]()

## Using Distributed Training Support

### Hugging Face Transformers

To use Aim with distributed Hugging Face training:

```python
from aim.distributed_hugging_face import AimCallback

# Initialize the callback with distributed support
callback = AimCallback(
    main_port=12345,  # Port for communication between processes
    repo="aim_repo",  # Aim repository path
    experiment="my_experiment",  # Experiment name
    system_tracking_interval=10,  # System metrics tracking interval in seconds
)

# Use the callback in your Trainer
trainer = Trainer(
    # ... other trainer arguments
    callbacks=[callback]
)
```

The distributed AimCallback automatically detects the distributed environment and configures itself accordingly:
- On rank 0: Creates a standard Aim Run and starts a metrics receiver
- On other ranks: Starts a metrics reporter that sends system metrics to rank 0

Sources: [aim/sdk/adapters/distributed_hugging_face.py:279-319](), [aim/distributed_hugging_face.py:1-3]()

### Other Frameworks

Most other framework adapters have built-in support for distributed training through rank detection:

```python
from aim.pytorch_lightning import AimCallback

# The callback will automatically handle distributed training
callback = AimCallback()
```

These adapters typically follow a pattern where:
- Only the main process (rank 0) creates and manages the Aim Run
- Other processes either skip tracking or send their metrics to the main process

Sources: [aim/sdk/adapters/hugging_face.py:47-95](), [aim/sdk/adapters/xgboost.py:15-94]()

## Visualizing Distributed Training Metrics

Metrics from distributed training are displayed in the Run Detail page, with additional context indicating which process/worker they came from:

1. **Metrics Tab**: Shows metrics from all processes with process-specific contexts
2. **System Tab**: Shows system metrics from all workers, labeled by rank and node
3. **Overview Tab**: Provides a summary of all metrics across all processes

This unified view helps users understand the performance and behavior of their distributed training jobs.

Sources: [aim/web/ui/src/pages/RunDetail/RunDetail.tsx:1-501](), [aim/web/ui/src/pages/RunDetail/RunDetailMetricsAndSystemTab.tsx:1-277](), [aim/web/ui/src/pages/RunDetail/RunOverviewTab/RunOverviewTab.tsx:1-173]()

## Advanced Configuration

### Custom Host and Port

For environments with specific networking requirements, you can configure the host and port used for communication:

```python
callback = AimCallback(
    main_addr="192.168.1.100",  # Custom address
    main_port=12345,  # Custom port
    # ... other arguments
)
```

### Connection Timeout

For large clusters where connection establishment might take longer:

```python
callback = AimCallback(
    connection_timeout=300,  # 5 minutes timeout (in seconds)
    # ... other arguments
)
```

Sources: [aim/sdk/adapters/distributed_hugging_face.py:279-319]()

## Technical Limitations

1. **Network Requirements**: Processes must be able to communicate with each other over the network
2. **Framework Support**: Level of distributed support varies by framework
3. **Metrics Collection**: Some specialized metrics may not be properly collected in distributed environments

Sources: [aim/sdk/adapters/distributed_hugging_face.py:279-319]()

## Related Pages

For more information about framework-specific integrations, see [Framework Integrations](#7.1).

For details about the overall tracking system and Run object, see [Core Components](#2.1).

---

# Page: Build System and Deployment

# Build System and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/override-version.sh](.github/scripts/override-version.sh)
- [.github/workflows/create-docker-image.yml](.github/workflows/create-docker-image.yml)
- [.github/workflows/nightly-release.yml](.github/workflows/nightly-release.yml)
- [.github/workflows/python-package.yml](.github/workflows/python-package.yml)
- [.readthedocs.yaml](.readthedocs.yaml)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [aim/pytorch_ignite.py](aim/pytorch_ignite.py)
- [aim/storage/proxy.py](aim/storage/proxy.py)
- [aim/web/ui/src/utils/app/alignMetricData.ts](aim/web/ui/src/utils/app/alignMetricData.ts)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/build-wheels.sh](docker/build-wheels.sh)
- [docker/create-docker-image.sh](docker/create-docker-image.sh)
- [docs/requirements.txt](docs/requirements.txt)
- [docs/source/quick_start/setup.md](docs/source/quick_start/setup.md)
- [pyproject.toml](pyproject.toml)
- [requirements.dev.txt](requirements.dev.txt)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This page describes how Aim is built, packaged, and deployed. It covers the package structure, Cython compilation, CI/CD pipeline, and distribution channels. Detailed subsections are at [Package Structure](#8.1) and [CI/CD Pipeline](#8.2). For running Aim in production see [Remote Tracking](#9).

## Overview

The `aim` package is distributed as pre-compiled binary wheels for Linux and macOS. Binary wheels are necessary because the storage layer includes Cython-compiled C++ extensions that bind to RocksDB. Building from source requires `Cython==3.0.10` and `aimrocks`. The web UI is built and published as a separate `aim-ui` package, then declared as a version-pinned dependency of `aim`.

**Release channels:**

| Channel | Install Command | Version Format |
|---|---|---|
| Stable (PyPI) | `pip install aim` | `3.x.y` |
| Nightly (PyPI pre-release) | `pip install --pre aim` | `3.x.0.devYYYYMMDD` |
| Docker Hub | `docker pull aimstack/aim` | `aimstack/aim:latest`, `aimstack/aim:nightly` |

Sources: [setup.py:1-212](), [aim/VERSION](), [.github/scripts/override-version.sh:1-11]()

## Package Structure

The following diagram maps the top-level distribution components to their source locations and key `setup.py` symbols.

**Package assembly — `setup.py` view**

```mermaid
flowchart TB
    setuppy["setup.py"]
    version["aim/VERSION"]
    pyproject["pyproject.toml"]

    setuppy -->|"reads"| version
    pyproject -->|"build-system requires:\nsetuptools, cython==3.0.10,\naimrocks==0.5.*"| setuppy

    subgraph "find_packages result"
        aimSDK["aim/sdk/"]
        aimWeb["aim/web/"]
        aimStorage["aim/storage/"]
        aimCLI["aim/cli/"]
        aimExt["aim/ext/"]
    end

    setuppy -->|"find_packages()"| aimSDK
    setuppy -->|"find_packages()"| aimWeb
    setuppy -->|"find_packages()"| aimStorage
    setuppy -->|"find_packages()"| aimCLI
    setuppy -->|"find_packages()"| aimExt

    subgraph "package_data"
        migrations["aim/web/migrations/"]
        storagemig["aim/storage/migrations/"]
        notifier["aim/ext/notifier/"]
    end

    setuppy -->|"package_files()"| migrations
    setuppy -->|"package_files()"| storagemig
    setuppy -->|"package_files()"| notifier

    subgraph "console_scripts entry_points"
        aim_ep["aim → aim.cli.cli:cli_entry_point"]
        watcher_ep["aim-watcher → aim.cli.watcher_cli:cli_entry_point"]
    end

    setuppy --> aim_ep
    setuppy --> watcher_ep

    subgraph "ext_modules — cytonize_extensions()"
        cython_exts["CYTHON_SCRIPTS compiled via\nconfigure_extension()"]
    end

    setuppy --> cython_exts
```

Sources: [setup.py:14-18](), [setup.py:27-46](), [setup.py:131-176](), [setup.py:180-212](), [pyproject.toml:1-3]()

### Core Package Components

| Source Path | Purpose |
|---|---|
| `aim/sdk/` | Python SDK — `Run`, `Repo`, `Sequence` |
| `aim/web/` | FastAPI app, web UI static assets, DB migrations |
| `aim/storage/` | RocksDB container, encoding, hashing (mostly Cython) |
| `aim/cli/` | Click-based CLI commands |
| `aim/ext/` | Remote transport, framework adapters, notifier |
| `aim/VERSION` | Single source-of-truth for the version string |

The `aim-ui` React bundle is built and published as a separate PyPI package. `setup.py` pins the dependency as `aim-ui=={__version__}` [setup.py:57](), enforcing exact version alignment.

**External runtime dependencies** declared in `setup.py` `REQUIRED`:

| Dependency | Role |
|---|---|
| `aimrocks==0.5.*` | RocksDB Python bindings |
| `aimrecords==0.0.7` | Record serialization |
| `aim-ui=={version}` | Pre-built web UI static bundle |
| `fastapi`, `uvicorn` | Web API server |
| `SQLAlchemy`, `alembic` | Structured metadata DB |
| `Cython==3.0.10` | Build-time only (in `setup_requires`) |
| `boto3` | S3 artifact storage |
| `websockets` | Remote tracking transport |
| `astunparse` | Python < 3.9 only (query AST) |

Sources: [setup.py:51-85](), [pyproject.toml:1-3]()

## Build Process

**Build flow from source to published wheel**

```mermaid
flowchart TD
    subgraph "aim-ui-dist job"
        npminstall["npm i --legacy-peer-deps\n(aim/web/ui)"]
        npmbuild["CI=false npm run build"]
        uisdist["python setup.py sdist\n→ aim-ui PyPI package"]
        npminstall --> npmbuild --> uisdist
    end

    subgraph "linux-dist job (docker/build-wheels.sh)"
        docker["docker run quay.io/pypa/manylinux*"]
        pybuild["python -m build\n→ dist/*.whl"]
        auditwheel["auditwheel repair\n--exclude LIBS_BUNDLED\n--wheel-dir multilinux_dist/"]
        docker --> pybuild --> auditwheel
    end

    subgraph "macos-dist job"
        archbuild["arch -arm64|-x86_64 python -m build\n→ dist/*.whl"]
    end

    uisdist -->|"aim-ui on PyPI\n(needed by linux-dist/macos-dist)"| docker
    uisdist --> archbuild

    auditwheel -->|"twine upload multilinux_dist/*"| PyPI["PyPI"]
    archbuild -->|"twine upload dist/*.whl"| PyPI
    archbuild -->|"sdist (arm64/3.10 only)\ntwine upload dist/*.tar.gz"| PyPI
```

Sources: [.github/workflows/python-package.yml:19-208](), [docker/build-wheels.sh:1-27]()

### Cython Extensions

The `CYTHON_SCRIPTS` list in `setup.py` defines every module compiled to C++. The `configure_extension()` function wraps each into a `setuptools.Extension` with RocksDB include/lib paths from `aimrocks.lib_utils`. `cytonize_extensions()` then passes all extensions through `Cython.Build.cythonize`.

**Compile flags applied to every extension** [setup.py:134]():
`-std=c++11 -O3 -Wall -Wextra -Wconversion -fno-strict-aliasing -fno-rtti -fPIC`

**Cython modules in `CYTHON_SCRIPTS`** [setup.py:135-153]():

| Module | Source File | Notes |
|---|---|---|
| `aim.storage.hashing.c_hash` | `c_hash.pyx` | Native hash implementation |
| `aim.storage.hashing.hashing` | `hashing.py` | Cythonized Python |
| `aim.storage.encoding.encoding_native` | `encoding_native.pyx` | Native encoder |
| `aim.storage.encoding.encoding` | `encoding.pyx` | Main encoding |
| `aim.storage.treeutils` | `treeutils.pyx` | Tree utilities |
| `aim.storage.rockscontainer` | `rockscontainer.pyx` | RocksDB wrapper |
| `aim.storage.union` | `union.pyx` | RocksUnionContainer |
| `aim.storage.arrayview` | `arrayview.py` | Cythonized Python |
| `aim.storage.treearrayview` | `treearrayview.py` | Cythonized Python |
| `aim.storage.treeview` | `treeview.py` | Cythonized Python |
| `aim.storage.container` | `container.py` | Cythonized Python |
| `aim.storage.containertreeview` | `containertreeview.py` | Cythonized Python |
| `aim.storage.inmemorytreeview` | `inmemorytreeview.py` | Cythonized Python |
| `aim.storage.prefixview` | `prefixview.py` | Cythonized Python |
| `aim.storage.utils` | `utils.py` | Cythonized Python |

Sources: [setup.py:131-176]()

### Linux Wheel Repair

On Linux, `docker/build-wheels.sh` uses a forked `auditwheel` to produce `manylinux`-compatible wheels. The RocksDB shared libraries bundled inside `aimrocks` are intentionally excluded from repair via `--exclude $LIBS_BUNDLED`, preventing double-bundling.

Sources: [docker/build-wheels.sh:1-27]()

### UI Build

The `aim-ui` package is built first (in the `aim-ui-dist` job) because the main `aim` package lists it as a runtime dependency. The UI build steps inside `aim/web/ui`:

1. `npm i --legacy-peer-deps`
2. `CI=false npm run build`
3. `python setup.py sdist` — produces the `aim-ui` distribution
4. Publish to PyPI via `twine`

Sources: [.github/workflows/python-package.yml:19-59]()

## CI/CD Pipeline

Three GitHub Actions workflows drive the release process.

**GitHub Actions workflow relationships**

```mermaid
flowchart TD
    subgraph "nightly-release.yml (cron 20:00 UTC)"
        NV["version-override job\n.github/scripts/override-version.sh\n→ writes 3.x+1.0.devYYYYMMDD to aim/VERSION"]
        NV -->|"triggers via uses:"| PKG["python-package.yml\n(aim packaging pipeline)"]
    end

    subgraph "python-package.yml (workflow_call / workflow_dispatch)"
        UI["aim-ui-dist job\nbuild aim/web/ui + publish aim-ui to PyPI"]
        LX["linux-dist job\nmanylinux2014_x86_64\nmanylinux_2_24_x86_64\nmanylinux_2_28_x86_64"]
        MAC["macos-dist job\narm64 + x86_64\nPy 3.7–3.12"]
        DK["Build & Push aim image\n(manylinux_2_24 only)\ndocker/create-docker-image.sh"]
        UI -->|"needs:"| LX
        UI -->|"needs:"| MAC
        LX --> DK
    end

    subgraph "create-docker-image.yml (workflow_dispatch)"
        DKMANUAL["docker-image job\ndocker/create-docker-image.sh\nmanual version input"]
    end

    PKG --> UI
    DK -->|"push aimstack/aim:VERSION\naimstack/aim:latest|nightly"| DockerHub["Docker Hub\naimstack/aim"]
    DKMANUAL --> DockerHub
    LX -->|"twine upload multilinux_dist/*"| PyPI["PyPI"]
    MAC -->|"twine upload dist/*.whl"| PyPI
```

Sources: [.github/workflows/python-package.yml:1-208](), [.github/workflows/nightly-release.yml:1-71](), [.github/workflows/create-docker-image.yml:1-36](), [docker/create-docker-image.sh:1-20]()

### Workflow: `python-package.yml`

The main packaging workflow runs as `workflow_call` (triggered by `nightly-release.yml`) or `workflow_dispatch`. It is gated to run only for commits by named maintainers or on schedule [.github/workflows/python-package.yml:20]().

**Jobs summary:**

| Job | Runner | Key Action |
|---|---|---|
| `aim-ui-dist` | ubuntu-latest | Build React UI, publish `aim-ui` to PyPI |
| `linux-dist` | ubuntu-latest | Build manylinux wheels via Docker for 3 platform variants, publish to PyPI, push Docker image |
| `macos-dist` | m1 (self-hosted) | Build wheels for arm64 and x86_64, 6 Python versions, publish to PyPI |

Sources: [.github/workflows/python-package.yml:18-208]()

### Workflow: `nightly-release.yml`

Runs on cron `0 20 * * *`. Steps:

1. **`version-override` job**: Checks out the `nightly` branch, merges from `main`, then runs `.github/scripts/override-version.sh` to compute the nightly version string and write it to `aim/VERSION`.
2. **`run-checks` job**: Runs `ruff check`, `ruff format --check`, and `pytest tests` against the `nightly` branch.
3. **`trigger-packaging-workflow`**: Calls `python-package.yml` with `branch: nightly`.

The version override script [.github/scripts/override-version.sh:1-11]() produces versions of the form `MAJOR.(MINOR+1).0.devYYYYMMDD`.

Sources: [.github/workflows/nightly-release.yml:1-71](), [.github/scripts/override-version.sh:1-11]()

### Workflow: `create-docker-image.yml`

A `workflow_dispatch`-only workflow that accepts a `pkg_version` input and calls `docker/create-docker-image.sh` to rebuild and push a specific version's Docker image to Docker Hub without rebuilding the Python package.

Sources: [.github/workflows/create-docker-image.yml:1-36]()

## Multi-platform Support

**Build matrix — Python versions per platform**

| Platform / Tag | cp37 | cp38 | cp39 | cp310 | cp311 | cp312 |
|---|:---:|:---:|:---:|:---:|:---:|:---:|
| `manylinux2014_x86_64` | — | ✓ | ✓ | ✓ | ✓ | — |
| `manylinux_2_24_x86_64` | ✓ | ✓ | ✓ | ✓ | ✓ | — |
| `manylinux_2_28_x86_64` | — | ✓ | ✓ | ✓ | ✓ | ✓ |
| macOS arm64 | — | ✓ | ✓ | ✓ | ✓ | ✓ |
| macOS x86_64 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |

`setup.py` classifiers declare support for CPython 3.7–3.12 and PyPy [setup.py:192-203]().

### Linux Builds

Each Linux build runs inside `quay.io/pypa/<manylinux-version>` via `docker run`. The script `docker/build-wheels.sh` runs inside the container:

1. Sets `PATH` to the target CPython ABI (`cp37-cp37m`, `cp38-cp38`, etc.)
2. Runs `python -m build` (invokes `setup.py` → `cytonize_extensions()`)
3. Installs the produced wheel to verify it loads
4. Runs `auditwheel repair --exclude $LIBS_BUNDLED` to produce a self-contained manylinux wheel in `multilinux_dist/`

The `LIBS_BUNDLED` variable is computed from the RocksDB `.so` files in `aimrocks`'s lib directory, preventing them from being bundled twice [docker/build-wheels.sh:14-22]().

Sources: [docker/build-wheels.sh:1-27](), [.github/workflows/python-package.yml:98-152]()

### macOS Builds

macOS builds run on a self-hosted M1 runner. The `PYTHON` variable points to a Conda environment for each version/arch combination. The `arch` command selects the target architecture:

```
arch -arm64  $PYTHON -m build
arch -x86_64 $PYTHON -m build
```

`MACOSX_DEPLOYMENT_TARGET=10.14` is set for all macOS builds [.github/workflows/python-package.yml:182]().

Sources: [.github/workflows/python-package.yml:168-208]()

## Distribution Channels

### PyPI

The `linux-dist` and `macos-dist` jobs upload wheels via `twine`. The sdist (source tarball) is published once, from the `macos-dist` job when `python-version == 3.10` and `arch == arm64` [.github/workflows/python-package.yml:197-202]().

Install commands:

```
pip install aim            # latest stable
pip install --pre aim      # latest nightly
pip install aim==3.x.0.devYYYYMMDD   # specific nightly build
```

### Docker Image

`docker/Dockerfile` [docker/Dockerfile:1-11]() produces the `aimstack/aim` image:

- Base: `python:3.9.10-slim`
- Installs `Cython==3.0.10` and `aim==$AIM_VERSION` from PyPI
- Runs `aim init` to pre-create a repository at `/opt/aim`
- `ENTRYPOINT ["aim"]`, `CMD ["up"]`

`docker/create-docker-image.sh` tags the image as both `aimstack/aim:$AIM_VERSION` and `aimstack/aim:latest` (or `nightly`) before pushing all tags [docker/create-docker-image.sh:1-20]().

Default port mapping for each service:

| Command | Default Port |
|---|---|
| `aim up` (web UI) | 43800 |
| `aim server` (remote tracking) | 53800 |

```
docker run --publish 43800:43800 aimstack/aim          # web UI
docker run --publish 53800:53800 aimstack/aim server   # tracking server
```

Sources: [docker/Dockerfile:1-11](), [docker/create-docker-image.sh:1-20](), [.github/workflows/python-package.yml:154-166]()

## Dependency Management

Aim has several categories of dependencies:

| Type | Purpose | File |
|------|---------|------|
| Runtime | Required for normal operation | setup.py |
| Build | Required to build the package | pyproject.toml |
| Development | Used for development | requirements.dev.txt |
| Test | Required for testing | tests/requirements.txt |
| Documentation | Required for docs | docs/requirements.txt |

Key dependencies include:
- **aimrocks**: RocksDB bindings
- **aimrecords**: Record handling
- **Cython**: For compiled extensions
- **aim-ui**: UI component

Sources: [setup.py:51-85](), [pyproject.toml:1-3](), [requirements.dev.txt:1-4](), [tests/requirements.txt:1-14]()

## Performance Testing

Aim includes a performance testing system to ensure consistent performance across releases.

1. Tests are run against baseline performance metrics
2. Results are compared with allowed deviation (typically 5%)
3. New baselines can be established for significant changes

This system helps prevent performance regressions during development.

Sources: [performance_tests/base.py:1-39](), [performance_tests/BASELINE:1-21](), [.github/workflows/pull-request.yml:69-94]()

## Documentation Build

Aim's documentation is built using Sphinx and hosted on Read the Docs:

1. Documentation source is in the `docs/` directory
2. Built using Sphinx with Read the Docs theme
3. Automatically deployed on new releases

The documentation build configuration is separate from the main package build process.

Sources: [docs/requirements.txt:1-7](), [.readthedocs.yaml:1-28]()

## Community Contribution Process

Aim follows an open contribution model:

1. Contributors follow the guidelines in `CONTRIBUTING.md`
2. Pull requests are subject to automated checks
3. Maintainers review and approve changes
4. Changes are included in the next release

The project has a defined governance structure and release cycle.

Sources: [CONTRIBUTING.md:1-152](), [CODE_OF_CONDUCT.md:1-75]()

---

# Page: Package Structure

# Package Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/override-version.sh](.github/scripts/override-version.sh)
- [.github/workflows/create-docker-image.yml](.github/workflows/create-docker-image.yml)
- [.github/workflows/nightly-release.yml](.github/workflows/nightly-release.yml)
- [.github/workflows/python-package.yml](.github/workflows/python-package.yml)
- [.readthedocs.yaml](.readthedocs.yaml)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [aim/__version__.py](aim/__version__.py)
- [aim/pytorch_ignite.py](aim/pytorch_ignite.py)
- [aim/storage/proxy.py](aim/storage/proxy.py)
- [aim/web/ui/src/utils/app/alignMetricData.ts](aim/web/ui/src/utils/app/alignMetricData.ts)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/build-wheels.sh](docker/build-wheels.sh)
- [docker/create-docker-image.sh](docker/create-docker-image.sh)
- [docs/requirements.txt](docs/requirements.txt)
- [docs/source/quick_start/setup.md](docs/source/quick_start/setup.md)
- [pyproject.toml](pyproject.toml)
- [requirements.dev.txt](requirements.dev.txt)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This page describes the packaging configuration for the `aim` Python distribution: the build system files, Cython extension modules, runtime dependency declarations, console script entry points, and the version mechanism. For information about the CI/CD workflows that produce and publish those packages, see [8.2](#8.2).

---

## Overview

The `aim` package is distributed as a compiled wheel containing both pure-Python modules and several Cython/C++ extension modules. The build is driven by `setup.py` with build-system requirements declared in `pyproject.toml`. The compiled extensions are required because the storage hot path (RocksDB integration, encoding, hashing) is performance-critical and cannot be shipped as pure Python.

```
aim/
├── VERSION                  # Canonical version string, read at build and runtime
├── __version__.py           # Exposes __version__ by reading aim/VERSION
├── setup.py                 # setuptools + Cython build configuration
├── pyproject.toml           # PEP 517 build-system declaration
├── requirements.txt         # Developer install shortcut (-e . and -e ./aim/web/ui)
├── requirements.dev.txt     # Build-time tooling (wheel, twine, ruff)
└── docs/requirements.txt    # Sphinx documentation dependencies
```

Sources: [setup.py:1-212](), [pyproject.toml:1-3](), [aim/__version__.py:1-11]()

---

## Version Mechanism

The authoritative version string lives in `aim/VERSION`, a plain text file containing a single line such as `3.19.3`.

At build time, `setup.py` reads this file directly:

[setup.py:14-17]()

At runtime, `aim/__version__.py` reads the same file relative to its own location and exposes `__version__`:

[aim/__version__.py:1-11]()

The nightly release workflow overwrites `aim/VERSION` with a dev version like `3.20.0.dev20241015` before triggering the packaging pipeline:

[.github/scripts/override-version.sh:1-10]()

**Version string format:**

| Channel | Example |
|---|---|
| Stable release | `3.19.3` |
| Nightly / dev | `3.20.0.dev20241015` |

Sources: [aim/__version__.py:1-11](), [setup.py:14-17](), [.github/scripts/override-version.sh:1-10]()

---

## Build System Files

### `pyproject.toml`

Declares PEP 517 build-system requirements. These packages must be present before `setup.py` is executed:

[pyproject.toml:1-3]()

| Requirement | Role |
|---|---|
| `setuptools` | Package discovery and wheel building |
| `cython == 3.0.10` | Transpiles `.pyx` and annotated `.py` files to C++ |
| `aimrocks == 0.5.*` | Provides RocksDB headers and library paths used at compile time |

### `setup.py`

Contains the full package configuration including metadata, dependencies, Cython extension declarations, package data inclusion, entry points, and the `UploadCommand` helper.

Key configuration constants defined at the top of `setup.py`:

[setup.py:21-26]()

| Constant | Value |
|---|---|
| `NAME` | `aim` |
| `REQUIRES_PYTHON` | `>=3.7.0` |
| `VERSION` | read from `aim/VERSION` |

Sources: [setup.py:1-50](), [pyproject.toml:1-3]()

---

## Cython Extension Modules

All performance-sensitive storage modules are compiled with Cython and linked against RocksDB. The list of extension modules and their source files is defined in `CYTHON_SCRIPTS` in `setup.py`:

[setup.py:135-153]()

The `configure_extension` function wraps each entry into a `setuptools.Extension` compiled as C++11 with optimizations:

[setup.py:156-168]()

The `cytonize_extensions` function iterates over `CYTHON_SCRIPTS` and passes all extensions to `cythonize()`:

[setup.py:171-176]()

### Extension Module Map

**Extension modules and their source files:**

| Module (importable name) | Source file | Purpose |
|---|---|---|
| `aim.storage.hashing.c_hash` | `aim/storage/hashing/c_hash.pyx` | Fast C++ hash function |
| `aim.storage.hashing.hashing` | `aim/storage/hashing/hashing.py` | Python-level hashing utilities |
| `aim.storage.hashing` | `aim/storage/hashing/__init__.py` | Package init |
| `aim.storage.encoding.encoding_native` | `aim/storage/encoding/encoding_native.pyx` | Native binary encoding |
| `aim.storage.encoding.encoding` | `aim/storage/encoding/encoding.pyx` | High-level encoding dispatch |
| `aim.storage.encoding` | `aim/storage/encoding/__init__.py` | Package init |
| `aim.storage.treeutils` | `aim/storage/treeutils.pyx` | Tree traversal utilities |
| `aim.storage.rockscontainer` | `aim/storage/rockscontainer.pyx` | RocksDB container binding |
| `aim.storage.union` | `aim/storage/union.pyx` | RocksDB union/merge container |
| `aim.storage.arrayview` | `aim/storage/arrayview.py` | Array view abstraction |
| `aim.storage.treearrayview` | `aim/storage/treearrayview.py` | Tree-backed array view |
| `aim.storage.treeview` | `aim/storage/treeview.py` | Tree view abstraction |
| `aim.storage.utils` | `aim/storage/utils.py` | Storage utility functions |
| `aim.storage.container` | `aim/storage/container.py` | Base container abstraction |
| `aim.storage.containertreeview` | `aim/storage/containertreeview.py` | Container-backed tree view |
| `aim.storage.inmemorytreeview` | `aim/storage/inmemorytreeview.py` | In-memory tree view |
| `aim.storage.prefixview` | `aim/storage/prefixview.py` | Prefix-scoped view |

The diagram below shows the dependency structure among the compiled extension modules:

**Cython Extension Dependency Graph:**

```mermaid
graph TD
    rockscontainer["aim.storage.rockscontainer\n(rockscontainer.pyx)"]
    union["aim.storage.union\n(union.pyx)"]
    treeutils["aim.storage.treeutils\n(treeutils.pyx)"]
    encoding["aim.storage.encoding.encoding\n(encoding.pyx)"]
    encoding_native["aim.storage.encoding.encoding_native\n(encoding_native.pyx)"]
    c_hash["aim.storage.hashing.c_hash\n(c_hash.pyx)"]
    hashing["aim.storage.hashing.hashing\n(hashing.py)"]
    container["aim.storage.container\n(container.py)"]
    treeview["aim.storage.treeview\n(treeview.py)"]
    arrayview["aim.storage.arrayview\n(arrayview.py)"]
    treearrayview["aim.storage.treearrayview\n(treearrayview.py)"]
    containertreeview["aim.storage.containertreeview\n(containertreeview.py)"]
    inmemorytreeview["aim.storage.inmemorytreeview\n(inmemorytreeview.py)"]
    prefixview["aim.storage.prefixview\n(prefixview.py)"]

    rockscontainer --> encoding
    rockscontainer --> c_hash
    union --> rockscontainer
    treeutils --> encoding
    encoding --> encoding_native
    hashing --> c_hash
    container --> rockscontainer
    containertreeview --> container
    containertreeview --> treeview
    containertreeview --> treeutils
    treearrayview --> treeview
    treearrayview --> arrayview
    inmemorytreeview --> treeview
    prefixview --> treeview
```

Sources: [setup.py:131-176]()

---

## Console Script Entry Points

Two CLI entry points are registered in `setup.py`:

[setup.py:205-210]()

| Command | Python callable |
|---|---|
| `aim` | `aim.cli.cli:cli_entry_point` |
| `aim-watcher` | `aim.cli.watcher_cli:cli_entry_point` |

After installation, both commands become available on `PATH`. `aim` is the primary CLI (see [6](#6)); `aim-watcher` is a monitoring daemon for detecting stuck or failed runs (see [6.1](#6.1)).

Sources: [setup.py:205-210]()

---

## Package Data

Beyond Python modules, `setup.py` includes several categories of non-code files in the wheel via `package_data`:

[setup.py:40-45](), [setup.py:190-190]()

| Variable | Source directory | Content |
|---|---|---|
| `migration_files` | `aim/web/migrations/` | Alembic migration scripts for the web SQLite DB |
| `storage_migration_files` | `aim/storage/migrations/` | Storage schema migration scripts |
| `notifier_files` | `aim/ext/notifier/` | Notifier templates and configuration |
| `version_files` | `aim/VERSION` | The canonical version file |

The `aim/web/ui` directory (the compiled React app) is intentionally excluded from `find_packages()`:

[setup.py:28-28]()

The React build artifacts are packaged separately as the `aim-ui` PyPI distribution. The `aim` wheel declares a versioned dependency on it:

[setup.py:57-57]()

Sources: [setup.py:28-45](), [setup.py:57-57](), [setup.py:190-190]()

---

## Runtime Dependencies

All runtime dependencies are declared in the `REQUIRED` list in `setup.py`:

[setup.py:56-82]()

**Dependency groups by function:**

| Category | Packages |
|---|---|
| UI distribution | `aim-ui=={__version__}` |
| Storage (RocksDB) | `aimrocks==0.5.*`, `aimrecords==0.0.7` |
| Web framework | `fastapi<1,>=0.69.0`, `uvicorn<1,>=0.12.0`, `aiofiles>=0.5.0` |
| Database (SQLite ORM) | `SQLAlchemy>=1.4.1`, `alembic<2,>=1.5.0` |
| CLI | `click>=7.0` |
| Numerics / data | `numpy<3,>=1.12.0`, `Pillow>=8.0.0` |
| Utilities | `cachetools>=4.0.0`, `filelock<4,>=3.3.0`, `psutil>=5.6.7`, `tqdm>=4.20.0`, `packaging>=15.0`, `pytz>=2019.1`, `python-dateutil` |
| Query sandbox | `RestrictedPython>=5.1` |
| Remote transport | `requests`, `websockets` |
| Artifact storage | `boto3` |
| Filesystem events | `watchdog` |
| Security | `cryptography>=3.0` |
| Templating | `jinja2<4,>=2.10.0` |

One conditional dependency applies to Python < 3.9, where the built-in AST module lacks the `unparse` function:

[setup.py:84-85]()

```
if sys.version_info.minor < 9:
    REQUIRED += ['astunparse']
```

Sources: [setup.py:56-85]()

---

## Dependency Files

| File | Purpose | Used By |
|---|---|---|
| `requirements.txt` | Developer install: `-e .` and `-e ./aim/web/ui` | Local dev setup |
| `requirements.dev.txt` | Build tooling: `wheel`, `twine`, `ruff` | CI and local builds |
| `docs/requirements.txt` | Sphinx doc build: `sphinx`, `sphinx_rtd_theme`, `m2r2`, `Cython==3.0.10` | ReadTheDocs, local doc build |
| `tests/requirements.txt` | Test runner dependencies | CI unit test job |

Note: `requirements.txt` does not pin versions; it simply installs the package and the UI subpackage in editable mode for development. Actual pinned runtime dependencies are expressed in `setup.py`'s `REQUIRED` list.

Sources: [requirements.txt:1-4](), [requirements.dev.txt:1-4](), [docs/requirements.txt:1-7]()

---

## Build Artifact Flow

**From source to published wheel:**

```mermaid
flowchart TD
    src["Source tree\n(aim/ directory)"]
    versionfile["aim/VERSION\n(version string)"]
    pyprojecttoml["pyproject.toml\n(build-system requires)"]
    setuppy["setup.py\n(setuptools + Cython)"]
    cythonize["cythonize()\n(Cython transpiler)"]
    aimrocks["aimrocks\n(RocksDB headers + libs)"]
    cppcompile["C++ compiler\n(-std=c++11 -O3)"]
    rawwheel["dist/*.whl\n(raw wheel, non-manylinux)"]
    auditwheel["auditwheel repair\n(bundle shared libs)"]
    manylinuxwheel["multilinux_dist/*.whl\n(manylinux wheel)"]
    pypi["PyPI\n(aim package)"]

    versionfile --> setuppy
    pyprojecttoml --> setuppy
    src --> setuppy
    setuppy --> cythonize
    aimrocks --> cppcompile
    cythonize --> cppcompile
    cppcompile --> rawwheel
    rawwheel --> auditwheel
    auditwheel --> manylinuxwheel
    manylinuxwheel --> pypi
    rawwheel --> pypi
```

The `auditwheel repair` step is used for Linux builds only, run inside manylinux Docker containers via `docker/build-wheels.sh`. macOS wheels are built directly with `python -m build` on the target architecture.

Sources: [docker/build-wheels.sh:1-27](), [.github/workflows/python-package.yml:61-153](), [setup.py:171-176]()

---

## Docker Image

The official Docker image at `aimstack/aim` is built from `docker/Dockerfile`:

[docker/Dockerfile:1-10]()

| Step | Detail |
|---|---|
| Base image | `python:3.9.10-slim` |
| Build arg | `AIM_VERSION` — the specific wheel version to install |
| Install | `pip install aim==$AIM_VERSION` (pulls from PyPI) |
| Init | `aim init` run at image build time |
| Entrypoint | `aim` CLI |
| Default command | `up` (starts the web UI) |

The `docker/create-docker-image.sh` script tags the image as both `aimstack/aim:<version>` and `aimstack/aim:latest` (or `aimstack/aim:nightly`) depending on the branch:

[docker/create-docker-image.sh:1-19]()

Sources: [docker/Dockerfile:1-10](), [docker/create-docker-image.sh:1-19]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/override-version.sh](.github/scripts/override-version.sh)
- [.github/workflows/create-docker-image.yml](.github/workflows/create-docker-image.yml)
- [.github/workflows/nightly-release.yml](.github/workflows/nightly-release.yml)
- [.github/workflows/pull-request.yml](.github/workflows/pull-request.yml)
- [.github/workflows/python-package.yml](.github/workflows/python-package.yml)
- [.readthedocs.yaml](.readthedocs.yaml)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [aim/pytorch_ignite.py](aim/pytorch_ignite.py)
- [aim/sdk/configs.py](aim/sdk/configs.py)
- [aim/sdk/objects/plugins/deeplake_dataset.py](aim/sdk/objects/plugins/deeplake_dataset.py)
- [aim/sdk/uri_service.py](aim/sdk/uri_service.py)
- [aim/storage/proxy.py](aim/storage/proxy.py)
- [aim/web/api/runs/object_api_utils.py](aim/web/api/runs/object_api_utils.py)
- [aim/web/ui/src/utils/app/alignMetricData.ts](aim/web/ui/src/utils/app/alignMetricData.ts)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/build-wheels.sh](docker/build-wheels.sh)
- [docker/create-docker-image.sh](docker/create-docker-image.sh)
- [docs/requirements.txt](docs/requirements.txt)
- [docs/source/quick_start/setup.md](docs/source/quick_start/setup.md)
- [performance_tests/BASELINE](performance_tests/BASELINE)
- [performance_tests/base.py](performance_tests/base.py)
- [performance_tests/conftest.py](performance_tests/conftest.py)
- [performance_tests/sdk/test_data_collection.py](performance_tests/sdk/test_data_collection.py)
- [performance_tests/sdk/test_query.py](performance_tests/sdk/test_query.py)
- [performance_tests/sdk/utils.py](performance_tests/sdk/utils.py)
- [performance_tests/storage/__init__.py](performance_tests/storage/__init__.py)
- [performance_tests/storage/test_container_open.py](performance_tests/storage/test_container_open.py)
- [performance_tests/storage/test_iterative_access.py](performance_tests/storage/test_iterative_access.py)
- [performance_tests/storage/utils.py](performance_tests/storage/utils.py)
- [performance_tests/utils.py](performance_tests/utils.py)
- [pyproject.toml](pyproject.toml)
- [requirements.dev.txt](requirements.dev.txt)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/integrations/test_deeplake_dataset.py](tests/integrations/test_deeplake_dataset.py)
- [tests/requirements.txt](tests/requirements.txt)

</details>



This page documents the Continuous Integration and Continuous Deployment (CI/CD) pipeline for the Aim project. It covers how code quality is enforced through automated checks, how packages are built for different platforms, and how releases are managed and distributed. For information about the package structure itself, see [Package Structure](#8.1).

## Overview

Aim's CI/CD pipeline is built with GitHub Actions and facilitates multiple processes:

1. Pull request validation through automated tests and checks
2. Building packages for multiple platforms (Linux and macOS)
3. Publishing releases to PyPI and Docker Hub
4. Automating nightly builds for development versions

### CI/CD Architecture

The four GitHub Actions workflow files and their relationships are shown below.

**Workflow file to trigger mapping:**

| Workflow file | Trigger | Purpose |
|---|---|---|
| `pull-request.yml` | `pull_request` to `main`, `release/**`, `feature/**` | Unit tests, code style, performance tests |
| `python-package.yml` | `workflow_call` or `workflow_dispatch` | Build and publish wheels + Docker image |
| `nightly-release.yml` | `schedule` (cron: `0 20 * * *`) | Version override, then calls `python-package.yml` |
| `create-docker-image.yml` | `workflow_dispatch` | Standalone Docker image build for a given version |

```mermaid
flowchart TD
    subgraph "pull-request.yml"
        PR["pull_request event"] --> run-checks["run-checks job\n(unit tests + ruff)"]
        run-checks --> storage-performance-checks["storage-performance-checks job\n(self-hosted: perf-tests)"]
    end

    subgraph "nightly-release.yml"
        CRON["schedule: cron 0 20 * * *"] --> version-override["version-override job\n(override-version.sh)"]
        version-override --> run-checks-nightly["run-checks job"]
        version-override --> trigger-packaging["trigger-packaging-workflow job"]
        trigger-packaging --> |"workflow_call"| PKG["python-package.yml"]
    end

    subgraph "python-package.yml"
        PKG --> aim-ui-dist["aim-ui-dist job\n(npm build + twine upload)"]
        aim-ui-dist --> linux-dist["linux-dist job\n(Docker manylinux)"]
        aim-ui-dist --> macos-dist["macos-dist job\n(self-hosted m1)"]
        linux-dist --> |"manylinux_2_24_x86_64 only"| docker-push["Build & Push aimstack/aim"]
    end

    subgraph "create-docker-image.yml"
        DISPATCH["workflow_dispatch\n(pkg_version input)"] --> docker-image["docker-image job\n(create-docker-image.sh)"]
    end
```

Sources: [.github/workflows/pull-request.yml:1-94](), [.github/workflows/python-package.yml:1-209](), [.github/workflows/nightly-release.yml:1-71](), [.github/workflows/create-docker-image.yml:1-36]()

## Pull Request Validation

All pull requests to the Aim repository go through automated validation to ensure code quality and maintain performance standards.

### Code Quality Checks

The `run-checks` job in `pull-request.yml` enforces code style using `ruff` (pinned to `0.9.2` in `requirements.dev.txt`). Two checks are run in sequence:

```
ruff check .
ruff format . --check
```

The workflow is triggered on `pull_request` events of types `opened`, `synchronize`, `ready_for_review`, `reopened`, `edited` — but only when the PR targets one of:
- `main`
- `release/**`
- `feature/**`

And only when the changeset touches at least one of these path prefixes:
- `aim/cli/**`, `aim/ext/**`, `aim/sdk/**`, `aim/web/api/**`, `aim/storage/**`, `aim/utils/**`
- `tests/**`, `performance_tests/**`, `setup.py`
- `.github/workflows/pull-request.yml`

Draft PRs are skipped (`github.event.pull_request.draft == false`).

Sources: [.github/workflows/pull-request.yml:3-67](), [requirements.dev.txt:1-4]()

### Unit Testing

Unit tests run in the same `run-checks` job, after the style checks. The command is:

```
pytest --cov-report term --cov-branch --cov-fail-under=50 --cov=aim/web --cov=aim/sdk tests
```

Coverage must be at least 50% across `aim/web`, `aim/sdk`, and `aim/storage`. The test session is configured by `tests/conftest.py`, which initializes a temporary `.aim-test-repo` directory and runs the Alembic DB migration before any tests execute.

Sources: [.github/workflows/pull-request.yml:58-67](), [tests/requirements.txt:1-14](), [tests/conftest.py:1-42]()

### Performance Testing

The `storage-performance-checks` job runs after `run-checks` succeeds. It targets self-hosted runners tagged `[self-hosted, perf-tests]` and uses a `concurrency` key to prevent parallel runs on the same runner.

**Test categories in `performance_tests/`:**

| Test module | Class | What is measured |
|---|---|---|
| `sdk/test_query.py` | `TestQueryExecutionTime` | `query_runs`, `query_metrics` |
| `sdk/test_data_collection.py` | `TestDataCollectionExecutionTime` | `collect_runs_data`, `collect_metrics_data` |
| `storage/test_container_open.py` | `TestContainerOpenExecutionTime` | `RocksContainer` open time |
| `storage/test_iterative_access.py` | `TestIterativeAccessExecutionTime` | Iterative metric value reads |
| `storage/test_random_access.py` | (random access variants) | Random metric value reads |

The `assertInRange` helper in `performance_tests/base.py` compares each test's execution time against the stored baseline (file: `performance_tests/BASELINE`) and fails if the result falls outside a ±5% window. When no baseline exists, the measured time is written as the new baseline.

Performance test data is downloaded from S3 (`aim-demo-logs` bucket) at session start via `conftest.py`, using `AWS_ACCESS_KEY_ID` and `AWS_SECRET_ACCESS_KEY` secrets.

Sources: [.github/workflows/pull-request.yml:69-94](), [performance_tests/BASELINE:1-21](), [performance_tests/base.py:1-39](), [performance_tests/utils.py:1-49](), [performance_tests/conftest.py:1-67]()

## Package Building Process

`python-package.yml` defines three jobs that run in dependency order. The `aim-ui-dist` job must complete before `linux-dist` and `macos-dist` start, because `setup.py` declares `aim-ui=={version}` as a hard install dependency.

### UI Building (`aim-ui-dist` job)

The React UI located at `aim/web/ui` is built and published as a separate `aim-ui` Python package:

```mermaid
flowchart LR
    subgraph "aim-ui-dist job"
        A["actions/checkout"] --> B["setup-node v16"]
        B --> C["npm i --legacy-peer-deps\n(aim/web/ui)"]
        C --> D["CI=false npm run build\n(aim/web/ui)"]
        D --> E["python setup.py sdist\n(aim/web/ui)"]
        E --> F["twine upload\naim-ui dist to PyPI"]
    end
```

This job is gated: it only runs if the triggering actor is one of the designated maintainers or if the event is a `schedule`.

Sources: [.github/workflows/python-package.yml:19-59](), [setup.py:56-57]()

### Linux Wheels Building (`linux-dist` job)

Linux wheels are built inside Docker containers using `quay.io/pypa` manylinux images. The job runs a matrix across three image variants, and for each variant calls `docker/build-wheels.sh` once per Python version.

**Matrix: `manylinux-version`**

| Image | Python versions built |
|---|---|
| `manylinux2014_x86_64` | cp38, cp39, cp310, cp311 |
| `manylinux_2_24_x86_64` | cp37, cp38, cp39, cp310, cp311 |
| `manylinux_2_28_x86_64` | cp38, cp39, cp310, cp311, cp312 |

Each Docker invocation mounts the repository as `/opt/aim` and runs `docker/build-wheels.sh`, which:

1. Calls `python -m build` to produce a raw wheel in `dist/`
2. Installs the wheel to verify it
3. Calls a patched `auditwheel repair` (from `aimhubio/auditwheel`) to bundle required `.so` libraries into the wheel, writing the repaired wheel to `multilinux_dist/`
4. The `LIBS_BUNDLED` variable is derived from `aimrocks.lib_utils.get_lib_dir()` to tell `auditwheel` which libraries to exclude from bundling

After all Python versions are built for a given matrix cell, the job runs `twine upload` from `multilinux_dist/`.

The Docker image push step runs only when `matrix.manylinux-version == 'manylinux_2_24_x86_64'`.

```mermaid
flowchart TD
    subgraph "linux-dist job (per matrix cell)"
        A["docker pull quay.io/pypa/{manylinux-version}"] --> B["Capture aim/VERSION"]
        B --> C["For each PYTHON_VERSION:"]
        C --> D["docker run ... bash /opt/aim/docker/build-wheels.sh"]
        D --> E["python -m build  →  dist/"]
        E --> F["auditwheel repair --exclude LIBS_BUNDLED  →  multilinux_dist/"]
        F --> G["twine upload multilinux_dist/*"]
        G --> H{"manylinux_2_24_x86_64?"}
        H --> |"yes"| I["docker/create-docker-image.sh\n→ aimstack/aim:{version} + tag"]
        H --> |"no"| J["done"]
    end
```

Sources: [.github/workflows/python-package.yml:61-166](), [docker/build-wheels.sh:1-27]()

### macOS Wheels Building (`macos-dist` job)

macOS wheels run on a self-hosted runner labeled `m1`. The job uses a matrix across Python versions and architectures.

**Matrix:**

| `python-version` | `arm64` | `x86_64` |
|---|---|---|
| 3.7 | excluded | ✓ |
| 3.8–3.12 | ✓ | ✓ |

The Python interpreter is resolved from a Conda environment at `/opt/conda/{arch}/envs/py{version}/bin/python`. The `MACOSX_DEPLOYMENT_TARGET` is set to `10.14`. Build artifacts land in `dist/`.

For the `arm64` + Python 3.10 combination, the source distribution (`.tar.gz`) is also published in addition to the wheel.

Sources: [.github/workflows/python-package.yml:168-209]()

## Publishing Process

### PyPI Distribution

Aim packages are published to PyPI in multiple parts:

1. `aim-ui` - The UI component
2. `aim` - The main package with wheels for different platforms and Python versions

The package dependencies are defined in `setup.py`:

| Dependency Type | Key Packages |
|----------------|--------------|
| UI | `aim-ui=={version}` |
| Storage | `aimrocks`, `aimrecords` |
| Web | `fastapi`, `alembic`, `uvicorn` |
| Core | `numpy`, `cachetools`, `tqdm` |
| Cloud | `boto3` |

Sources: [setup.py:51-85](), [.github/workflows/python-package.yml:54-59](), [.github/workflows/python-package.yml:148-151]()

### Docker Image Creation

Docker images are created and pushed to `aimstack/aim` on Docker Hub through two paths:

**Path 1 — Automatic, during `linux-dist` job** (`python-package.yml`):  
Triggered only for the `manylinux_2_24_x86_64` matrix cell. Calls `docker/create-docker-image.sh` with `AIM_VERSION` (read from `aim/VERSION`) and `UPDATE_TAG` (the branch name, or `latest` if not set). The script tags the image as both `aimstack/aim:{AIM_VERSION}` and `aimstack/aim:{UPDATE_TAG}`.

**Path 2 — Manual** (`create-docker-image.yml`):  
Triggered via `workflow_dispatch` with a `pkg_version` input. Useful for rebuilding an image for a specific already-published PyPI version.

**`docker/Dockerfile`** definition:
- Base: `python:3.9.10-slim`
- Installs `Cython==3.0.10` then `aim==$AIM_VERSION` via pip
- `WORKDIR /opt/aim` + `aim init`
- `ENTRYPOINT ["aim"]`, `CMD ["up"]`

**`docker/create-docker-image.sh`** tagging logic:
- If `UPDATE_TAG` is `latest` or `nightly`: tags with both `{AIM_VERSION}` and `{UPDATE_TAG}`
- Otherwise: tags with `{AIM_VERSION}` only
- Retries up to 5 times on build failure with 120-second wait

```mermaid
flowchart TD
    subgraph "create-docker-image.sh"
        A["AIM_VERSION from aim/VERSION\nUPDATE_TAG from inputs.branch or latest"] --> B{"UPDATE_TAG ==\n'latest' or 'nightly'?"}
        B --> |"yes"| C["docker build\n-t aimstack/aim:{AIM_VERSION}\n-t aimstack/aim:{UPDATE_TAG}\n--build-arg AIM_VERSION"]
        B --> |"no"| D["docker build\n-t aimstack/aim:{AIM_VERSION}\n--build-arg AIM_VERSION"]
        C --> E["docker image push --all-tags aimstack/aim"]
        D --> E
    end
```

Sources: [.github/workflows/python-package.yml:154-166](), [.github/workflows/create-docker-image.yml:1-36](), [docker/Dockerfile:1-11](), [docker/create-docker-image.sh:1-20]()

## Nightly Builds

Aim provides nightly builds to make development versions available to users.

### Versioning Scheme

The `.github/scripts/override-version.sh` script reads the current `aim/VERSION` file, increments the minor version by 1, resets the patch to 0, and appends a `dev{YYYYMMDD}` suffix:

```
{major}.{minor+1}.0.dev{YYYYMMDD}
```

For example, if `aim/VERSION` contains `3.5.1`, the nightly version becomes `3.6.0.dev20230615`. The script uses `date -u +%Y%m%d` for a UTC-based date stamp.

Sources: [.github/scripts/override-version.sh:1-11](), [.github/workflows/nightly-release.yml:8-29]()

### Automation Process

The nightly workflow (`nightly-release.yml`) runs on a cron schedule of `0 20 * * *` (20:00 UTC daily) and has three jobs:

```mermaid
flowchart TD
    subgraph "nightly-release.yml"
        CRON["schedule: cron 0 20 * * *"] --> vo["version-override job"]
        vo --> A["git checkout nightly"]
        A --> B["git merge main --strategy-option theirs"]
        B --> C["git checkout main -- ./aim/VERSION"]
        C --> D[".github/scripts/override-version.sh\n(increment minor, append devYYYYMMDD)"]
        D --> E["git push nightly branch"]

        CRON --> rc["run-checks job\n(ruff + pytest on nightly branch)"]

        vo --> tp["trigger-packaging-workflow job\n(needs: version-override)"]
        tp --> |"workflow_call with branch=nightly"| PKG["python-package.yml"]
        PKG --> |"UPDATE_TAG=nightly"| DH["aimstack/aim:nightly on Docker Hub"]
        PKG --> |"dev version"| PYPI["PyPI nightly pre-release"]
    end
```

Key behaviors:
- `version-override` and `run-checks` run in parallel; only `trigger-packaging-workflow` depends on `version-override` completing
- The `nightly` branch is kept in sync with `main` using `--strategy-option theirs` to prefer the `main` side on conflicts, but `aim/VERSION` is always taken from `main` before the version override
- The packaging workflow receives `branch: nightly` as input, which controls both the checkout ref and the `UPDATE_TAG` for Docker

Nightly packages are installable via `pip install --pre aim`.

Sources: [.github/workflows/nightly-release.yml:1-71](), [.github/scripts/override-version.sh:1-11](), [docs/source/quick_start/setup.md:28-42]()

## Contributing to the CI/CD Pipeline

For developers looking to contribute to the Aim project, the CI/CD pipeline provides important guardrails:

1. Follow the code style guidelines enforced by `ruff`
2. Ensure your changes pass unit tests
3. Verify that performance is not degraded

The contribution process is documented in `CONTRIBUTING.md` and includes guidelines for:
- Opening issues before contributing code
- Following the code of conduct
- Testing your changes locally

Sources: [CONTRIBUTING.md:1-152](), [CODE_OF_CONDUCT.md:1-75]()

---

# Page: Remote Tracking

# Remote Tracking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aim/cli/cli.py](aim/cli/cli.py)
- [aim/cli/configs.py](aim/cli/configs.py)
- [aim/cli/init/commands.py](aim/cli/init/commands.py)
- [aim/cli/server/commands.py](aim/cli/server/commands.py)
- [aim/ext/transport/client.py](aim/ext/transport/client.py)
- [aim/ext/transport/config.py](aim/ext/transport/config.py)
- [aim/ext/transport/handlers.py](aim/ext/transport/handlers.py)
- [aim/ext/transport/heartbeat.py](aim/ext/transport/heartbeat.py)
- [aim/ext/transport/message_utils.py](aim/ext/transport/message_utils.py)
- [aim/ext/transport/router.py](aim/ext/transport/router.py)
- [aim/ext/transport/server.py](aim/ext/transport/server.py)
- [aim/ext/transport/tracking.py](aim/ext/transport/tracking.py)
- [aim/ext/transport/utils.py](aim/ext/transport/utils.py)
- [aim/sdk/remote_repo_proxy.py](aim/sdk/remote_repo_proxy.py)
- [aim/storage/containertreeview.py](aim/storage/containertreeview.py)
- [aim/storage/structured/proxy.py](aim/storage/structured/proxy.py)
- [aim/storage/treearrayview.py](aim/storage/treearrayview.py)
- [aim/storage/treeviewproxy.py](aim/storage/treeviewproxy.py)
- [docs/source/understanding/overview.md](docs/source/understanding/overview.md)
- [docs/source/using/remote_tracking.md](docs/source/using/remote_tracking.md)

</details>



Remote Tracking in Aim provides a robust client-server architecture that enables experiment tracking across distributed environments. This feature allows multiple ML training processes running on different machines to log metrics and artifacts to a centralized Aim repository.

This document describes the architecture, setup, and implementation details of Aim's remote tracking capabilities. For information about the local tracking functionality or storage system, see [Architecture](#2) and [Storage System](#2.2).

## 1. Remote Tracking Architecture

Aim's remote tracking system is built on a client-server architecture that facilitates real-time tracking of ML experiments across distributed environments. The system consists of two main components: a tracking server that maintains a centralized Aim repository, and client libraries that send tracking data from training processes.

### Remote Tracking System Overview

```mermaid
flowchart TB
    subgraph "Client Environment"
        RunObj["Run(repo='aim://server:port')"]
        ClientSDK["Client SDK"]
        HBS["HeartbeatSender"]
    end

    subgraph "Server Environment"
        AimServer["Aim Tracking Server"]
        HBW["HeartbeatWatcher"]
        ResourcePool["Resource Pool"]
        AimRepo["Aim Repository"]
    end

    RunObj -- "track() calls" --> ClientSDK
    ClientSDK -- "HTTP/WebSocket" --> AimServer
    HBS -- "Heartbeat" --> AimServer
    HBS -- "Monitors Connection" --> ClientSDK
    
    AimServer -- "Stores Data" --> AimRepo
    HBW -- "Monitors Clients" --> ResourcePool
    ResourcePool -- "Manages Resources" --> AimServer
```

Sources: 
- [aim/ext/transport/client.py:36-325]()
- [aim/ext/transport/server.py:1-70]()
- [aim/ext/transport/heartbeat.py:1-167]()
- [docs/source/using/remote_tracking.md:1-237]()

### Client-Server Communication Flow

```mermaid
sequenceDiagram
    participant Client as "Client (Run)"
    participant ClientTrans as "Client Transport Layer"
    participant Server as "Server Transport Layer"
    participant Resources as "ResourceTypeRegistry"
    participant Repo as "Aim Repository"
    
    Client->>ClientTrans: Initialize with "aim://server:port"
    ClientTrans->>Server: Connect
    
    activate ClientTrans
    ClientTrans->>ClientTrans: Start HeartbeatSender
    deactivate ClientTrans
    
    Client->>ClientTrans: run_instruction(resource, method, args)
    ClientTrans->>Server: HTTP/WS Request
    Server->>Resources: Get/Create Resource
    Resources->>Repo: Access Repository Data
    Repo-->>Resources: Return Data
    Resources-->>Server: Return Resource
    Server-->>ClientTrans: Response
    ClientTrans-->>Client: Return Result
    
    loop Every 10 seconds
        ClientTrans->>Server: Heartbeat
        Server->>Server: Update Heartbeat Timestamp
    end
    
    Note over Server,Resources: Server cleans up resources if client doesn't send heartbeat
```

Sources:
- [aim/ext/transport/client.py:142-149]()
- [aim/ext/transport/heartbeat.py:14-116]()
- [aim/ext/transport/heartbeat.py:118-167]()
- [aim/ext/transport/tracking.py:62-209]()

## 2. Implementation Details

### 2.1 Client Implementation

The client-side remote tracking implementation handles communication with the server, resource management, and data transmission. It provides a transparent interface that makes remote tracking feel like local tracking to the user.

```mermaid
classDiagram
    class Client {
        +String _id
        +String _remote_path
        +WeakValueDictionary _resource_pool
        +RequestQueue _queue
        +HeartbeatSender _heartbeat_sender
        +connect()
        +run_instruction()
        +get_resource_handler()
        +release_resource()
    }
    
    class HeartbeatSender {
        +Client _remote_client
        +Float _heartbeat_send_interval
        +start()
        +stop()
        +_send_heartbeat()
        +_check_network_state()
    }
    
    class RequestQueue {
        +String name
        +Int max_queue_memory
        +register_task()
        +wait_for_finish()
    }
    
    Client "1" -- "1" HeartbeatSender : has
    Client "1" -- "1" RequestQueue : has
```

Sources:
- [aim/ext/transport/client.py:36-325]()
- [aim/ext/transport/heartbeat.py:14-116]()
- [aim/ext/transport/request_queue.py]() (referenced in client.py)

The `Client` class is responsible for:

1. Establishing and maintaining connections with the server
2. Managing resources through the `_resource_pool`
3. Executing instructions on remote resources
4. Sending heartbeats to indicate activity
5. Handling reconnection when network issues occur

Key methods include:

- `connect()`: Establishes initial connection to the server
- `run_instruction()`: Executes methods on remote resources
- `get_resource_handler()`: Creates or retrieves resource handles
- `release_resource()`: Cleans up resources when no longer needed

The client uses HTTP for metadata and read operations and WebSockets for write operations, providing efficient data transfer for different types of operations.

### 2.2 Server Implementation

The server-side implementation processes incoming requests, manages resources, and handles data storage in the Aim repository.

```mermaid
classDiagram
    class FastAPI {
        +include_router()
        +mount()
    }
    
    class ClientRouter {
        +Dict client_heartbeat_pool
        +List clients
        +get_version()
        +heartbeat()
        +connect()
        +disconnect()
    }
    
    class TrackingRouter {
        +Dict resource_pool
        +ResourceTypeRegistry registry
        +get_resource()
        +release_resource()
        +run_instruction()
        +run_write_instructions()
    }
    
    class ResourceTypeRegistry {
        +Dict _registry
        +register()
    }
    
    class HeartbeatWatcher {
        +Dict _heartbeat_pool
        +Float _client_keep_alive_time
        +start()
        +stop()
        +_release_client_resources()
    }
    
    FastAPI "1" -- "1" ClientRouter : includes
    FastAPI "1" -- "1" TrackingRouter : includes
    TrackingRouter "1" -- "1" ResourceTypeRegistry : uses
    ClientRouter "1" -- "1" HeartbeatWatcher : monitors
```

Sources:
- [aim/ext/transport/server.py:1-70]()
- [aim/ext/transport/router.py:1-49]()
- [aim/ext/transport/tracking.py:1-246]()
- [aim/ext/transport/heartbeat.py:118-167]()

The server consists of:

1. **ClientRouter**: Handles client connection management and heartbeats
2. **TrackingRouter**: Processes resource creation and method execution
3. **ResourceTypeRegistry**: Maps resource types to their implementation
4. **HeartbeatWatcher**: Monitors client activity and cleans up inactive clients

### 2.3 Message Protocol

Communication between client and server uses a binary protocol for efficient data transfer. The protocol handles serialization and deserialization of complex data structures.

Key message utilities:

- `encode_tree()`: Converts Python objects to a binary representation
- `decode_tree()`: Converts binary data back to Python objects
- `pack_args()` and `unpack_args()`: Package and unpackage method arguments
- `pack_stream()` and `unpack_stream()`: Handle streaming data

Sources:
- [aim/ext/transport/message_utils.py:1-86]()

## 3. Setting Up Remote Tracking

### 3.1 Server-Side Setup

Setting up the Aim remote tracking server involves initializing a repository and starting the server:

1. **Initialize an Aim repository** (optional if an existing repository is used):
   ```bash
   aim init
   ```

2. **Start the tracking server**:
   ```bash
   aim server --repo /path/to/repo
   ```

Key server command options:

| Option | Description | Default |
|--------|-------------|---------|
| `--host` | Host address to bind server | `0.0.0.0` |
| `--port` | Port number to listen on | `53800` |
| `--repo` | Path to Aim repository | Current directory |
| `--ssl-keyfile` | Path to SSL key file for secure mode | None |
| `--ssl-certfile` | Path to SSL certificate file | None |
| `--base-path` | Base URL path for server | Empty string |

Sources:
- [aim/cli/server/commands.py:1-100]()
- [aim/cli/configs.py:1-8]()
- [docs/source/using/remote_tracking.md:16-41]()

### 3.2 Client-Side Usage

Using remote tracking in client code is almost identical to local tracking, with the only difference being the repository URL:

```python
from aim import Run

# Connect to remote tracking server
run = Run(repo='aim://hostname:53800')

# Track metrics and parameters as usual
run['params'] = {
    'learning_rate': 0.001,
    'batch_size': 32,
}

# Track metrics
for epoch in range(10):
    run.track(loss_value, name='loss', epoch=epoch)
    run.track(accuracy_value, name='accuracy', epoch=epoch)
```

Sources:
- [docs/source/using/remote_tracking.md:48-187]()

## 4. Security Features

Aim's remote tracking system supports secure connections via SSL:

### 4.1 SSL Configuration

To enable secure communication:

1. **Server-side**: Provide SSL certificate and key files
   ```bash
   aim server --ssl-keyfile server.key --ssl-certfile server.crt
   ```

2. **Client-side**: For self-signed certificates, set environment variable
   ```bash
   export __AIM_CLIENT_SSL_CERTIFICATES_FILE__=/path/to/certificate.pem
   ```

The client will automatically detect if the server supports secure connection and switch protocols from `http://` and `ws://` to `https://` and `wss://` accordingly.

Sources:
- [aim/ext/transport/client.py:45-93]()
- [aim/ext/transport/config.py:1-10]()
- [docs/source/using/remote_tracking.md:205-232]()

## 5. Reliability Features

### 5.1 Heartbeat Mechanism

Aim implements a heartbeat mechanism to maintain connections and detect disconnections:

1. **HeartbeatSender** (client-side): Sends periodic heartbeats to server
   - Default interval: 10 seconds
   - Monitors network stability
   - Issues warnings on unstable or absent connection

2. **HeartbeatWatcher** (server-side): Monitors client activity
   - Default client timeout: 5 minutes
   - Cleans up resources for inactive clients
   - Prevents resource leaks

Sources:
- [aim/ext/transport/heartbeat.py:14-116]() (HeartbeatSender)
- [aim/ext/transport/heartbeat.py:118-167]() (HeartbeatWatcher)

### 5.2 Reconnection Handling

The client implements reconnection logic to handle temporary network disruptions:

- Client detects server disconnection via failed heartbeats
- `reconnect()` method re-establishes connection
- Resources are reinitialized using stored resource handlers
- Ensures training runs continue tracking even after brief disconnections

Sources:
- [aim/ext/transport/client.py:164-174]()

## 6. Resource Management

The remote tracking system uses a resource management system to handle objects across the client-server boundary.

```mermaid
flowchart TD
    subgraph "Client Side"
        RC["Run Client"]
        RPP["RemoteRepoProxy"]
        SRP["StructuredRunProxy"]
        RRL["Remote Resource List"]
    end
    
    subgraph "Server Side"
        RR["ResourceTypeRegistry"]
        TP["TrackingRouter"]
        RP["resource_pool"]
        RSG["Resource Getters"]
        
        RR --> RSG
        RSG --> |"get_tree()"| TR["TreeView Resource"]
        RSG --> |"get_repo()"| RE["Repo Resource"]
        RSG --> |"get_structured_run()"| SR["StructuredRun Resource"]
        RSG --> |"get_lock()"| LK["Lock Resource"]
        RSG --> |"get_run_heartbeat()"| RH["RunHeartbeat Resource"]
        RSG --> |"get_file_manager()"| FM["FileManager Resource"]
        
        TP --> RP
    end
    
    RC --> RPP
    RC --> SRP
    RC --> RRL
    
    RPP --> |"get_resource_handler()"| TP
    SRP --> |"get_resource_handler()"| TP
    
    TP --> |"Creates Resource"| RR
```

Sources:
- [aim/ext/transport/handlers.py:1-117]()
- [aim/ext/transport/tracking.py:32-101]()
- [aim/sdk/remote_repo_proxy.py:1-53]()
- [aim/storage/structured/proxy.py:1-89]()

Key aspects:

1. **Resource Handlers**: Unique identifiers for server-side resources
2. **Resource Pool**: Maintains mapping between handlers and actual resources
3. **Resource Types**: Different types of resources (Repo, Run, Lock, etc.)
4. **Proxy Objects**: Client-side proxies that represent server-side resources

The resource management system ensures proper cleanup of resources through:
- Client-side tracking of resource references
- Server-side monitoring of client activity
- Automatic cleanup of resources when clients disconnect

## 7. Version Compatibility

The system includes version compatibility checks to ensure client and server versions are compatible:

- Client checks server version during connection
- Error is raised if the server version is newer than the client
- Warning is displayed for other version mismatches
- Prevents compatibility issues between different Aim versions

Sources:
- [aim/ext/transport/client.py:105-141]()

## 8. CLI Integration

Aim's CLI provides commands for managing the remote tracking server:

```
aim server [OPTIONS]
```

The server command is integrated into the main Aim CLI, making it easy to start and configure the remote tracking server alongside other Aim functionality.

Sources:
- [aim/cli/cli.py:1-39]()
- [aim/cli/server/commands.py:1-100]()

## 9. Conclusion

Aim's Remote Tracking system provides a robust solution for tracking ML experiments in distributed environments. With minimal code changes, users can transition from local to remote tracking, enabling centralized experiment monitoring and comparison.

The architecture balances ease of use, performance, and reliability, with features like automatic reconnection and secure communications ensuring a stable and secure tracking experience.

---

# Page: Client-Server Architecture

# Client-Server Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aim/cli/cli.py](aim/cli/cli.py)
- [aim/cli/configs.py](aim/cli/configs.py)
- [aim/cli/init/commands.py](aim/cli/init/commands.py)
- [aim/cli/server/commands.py](aim/cli/server/commands.py)
- [aim/ext/transport/client.py](aim/ext/transport/client.py)
- [aim/ext/transport/config.py](aim/ext/transport/config.py)
- [aim/ext/transport/handlers.py](aim/ext/transport/handlers.py)
- [aim/ext/transport/heartbeat.py](aim/ext/transport/heartbeat.py)
- [aim/ext/transport/message_utils.py](aim/ext/transport/message_utils.py)
- [aim/ext/transport/router.py](aim/ext/transport/router.py)
- [aim/ext/transport/server.py](aim/ext/transport/server.py)
- [aim/ext/transport/tracking.py](aim/ext/transport/tracking.py)
- [aim/ext/transport/utils.py](aim/ext/transport/utils.py)
- [aim/sdk/remote_repo_proxy.py](aim/sdk/remote_repo_proxy.py)
- [aim/storage/containertreeview.py](aim/storage/containertreeview.py)
- [aim/storage/structured/proxy.py](aim/storage/structured/proxy.py)
- [aim/storage/treearrayview.py](aim/storage/treearrayview.py)
- [aim/storage/treeviewproxy.py](aim/storage/treeviewproxy.py)
- [docs/source/understanding/overview.md](docs/source/understanding/overview.md)
- [docs/source/using/remote_tracking.md](docs/source/using/remote_tracking.md)

</details>



This page documents the internal architecture of Aim's remote tracking system: specifically, how the client-side proxy objects and the server-side resource management components are structured and how they interact. For a description of the wire protocol (message serialization, WebSocket batching, `RequestQueue`) see [Transport Protocol](#9.2). For general context on what remote tracking is and how to configure it, see [Remote Tracking](#9).

---

## Overview

When a `Run` is created with a `repo` URI of the form `aim://<host>:<port>`, the SDK substitutes every local storage call with an equivalent remote procedure call (RPC) to a running `aim server` process. The goal is that existing tracking code requires no changes beyond the `repo=` argument.

The system is split into two layers:

| Layer | Components | Location |
|---|---|---|
| **Client** | `Client`, `HeartbeatSender`, `RequestQueue`, proxy objects | `aim/ext/transport/client.py`, `aim/sdk/`, `aim/storage/` |
| **Server** | FastAPI ASGI app, `ClientRouter`, `TrackingRouter`, `ResourceTypeRegistry`, `ResourceRef` | `aim/ext/transport/server.py`, `aim/ext/transport/router.py`, `aim/ext/transport/tracking.py`, `aim/ext/transport/handlers.py` |

The server listens on port **53800** by default (`AIM_SERVER_DEFAULT_PORT` in [aim/ext/transport/config.py:1-9]()).

---

## Component Map

**Diagram: Client and server components mapped to source files**

```mermaid
graph TD
    subgraph "Client Process"
        Run["\"Run\n(aim/sdk/run.py)\""]
        RemoteRepoProxy["\"RemoteRepoProxy\n(aim/sdk/remote_repo_proxy.py)\""]
        ProxyTree["\"ProxyTree\n(aim/storage/treeviewproxy.py)\""]
        StructuredRunProxy["\"StructuredRunProxy\n(aim/storage/structured/proxy.py)\""]
        Client["\"Client\n(aim/ext/transport/client.py)\""]
        HeartbeatSender["\"HeartbeatSender\n(aim/ext/transport/heartbeat.py)\""]
        RequestQueue["\"RequestQueue\n(aim/ext/transport/request_queue.py)\""]
    end

    subgraph "Server Process (aim server)"
        App["\"create_app()\n(aim/ext/transport/server.py)\""]
        ClientRouter["\"ClientRouter\n(aim/ext/transport/router.py)\""]
        TrackingRouter["\"TrackingRouter\n(aim/ext/transport/tracking.py)\""]
        Registry["\"ResourceTypeRegistry\n(aim/ext/transport/tracking.py)\""]
        ResourcePool["\"resource_pool: dict\n(TrackingRouter class var)\""]
        HeartbeatWatcher["\"HeartbeatWatcher\n(aim/ext/transport/heartbeat.py)\""]
        Handlers["\"Handler functions\n(aim/ext/transport/handlers.py)\""]
        Storage["\"RocksDB / SQLite\""]
    end

    Run --> RemoteRepoProxy
    Run --> ProxyTree
    Run --> StructuredRunProxy
    RemoteRepoProxy --> Client
    ProxyTree --> Client
    StructuredRunProxy --> Client
    Client --> HeartbeatSender
    Client --> RequestQueue

    Client -- "HTTP /client/*" --> ClientRouter
    Client -- "HTTP POST /tracking/{uri}/read-instruction/" --> TrackingRouter
    Client -- "WebSocket /tracking/{uri}/write-instruction/" --> TrackingRouter
    Client -- "HTTP POST /tracking/{uri}/get-resource/" --> TrackingRouter

    App --> ClientRouter
    App --> TrackingRouter
    App --> HeartbeatWatcher

    TrackingRouter --> Registry
    TrackingRouter --> ResourcePool
    Registry --> Handlers
    Handlers --> Storage
```

Sources: [aim/ext/transport/client.py:36-326](), [aim/ext/transport/server.py:1-70](), [aim/ext/transport/tracking.py:1-245](), [aim/ext/transport/router.py:1-48](), [aim/ext/transport/handlers.py:1-115]()

---

## Server Side

### `create_app()` — Server Bootstrap

`create_app()` in [aim/ext/transport/server.py:32-70]() assembles the FastAPI application:

1. Builds a `ResourceTypeRegistry` by calling `prepare_resource_registry()`, which registers all supported resource types.
2. Creates `ClientRouter` and `TrackingRouter` instances and mounts them at `/client` and `/tracking`.
3. Starts a `HeartbeatWatcher` daemon thread that monitors client liveness.
4. Mounts the sub-application at a configurable base path (environment variable `__AIM_SERVER_BASE_PATH__`).

### `ResourceTypeRegistry`

Defined in [aim/ext/transport/tracking.py:32-41](), `ResourceTypeRegistry` is a simple dictionary from a type-name string to a factory callable. The registered types are:

| Type Name | Factory Function | Creates |
|---|---|---|
| `"TreeView"` | `get_tree` | A `TreeView` backed by a RocksDB container |
| `"StructuredRun"` | `get_structured_run` | A structured run (SQLite row) |
| `"Repo"` | `get_repo` | The `Repo` object itself |
| `"Lock"` | `get_lock` | A `SFRunLock` for a specific run hash |
| `"RunHeartbeat"` | `get_run_heartbeat` | A `ScheduledStatusReporter` |
| `"FileManager"` | `get_file_manager` | A `LocalFileManager` |

Registered in [aim/ext/transport/server.py:21-29]().

### `ResourceRef`

Defined in [aim/ext/transport/handlers.py:30-38](), `ResourceRef` wraps a resource object together with an optional finalizer function. When a resource is released or garbage-collected, `ResourceRefAutoClean._close()` calls the finalizer (e.g., `SFRunLock.release`).

### `TrackingRouter`

Defined in [aim/ext/transport/tracking.py:62-245](), `TrackingRouter` handles all resource lifecycle and instruction dispatch. It exposes four route families, all scoped to `/{client_uri}/`:

| Route | Method | Purpose |
|---|---|---|
| `/get-resource/` | POST | Allocate a server-side resource; return its handler UUID |
| `/release-resource/{resource_handler}/` | GET | Release a resource and call its finalizer |
| `/read-instruction/` | POST | Execute a method on a resource; stream back the result |
| `/write-instruction/` | WebSocket | Receive and execute batched write-only instructions |

The class-level `resource_pool` dict maps each `resource_handler` UUID to a `(client_uri, ResourceRef)` tuple. `_verify_resource_handler()` checks that the handler belongs to the requesting `client_uri` before executing any instruction.

**Instruction dispatch logic** (from [aim/ext/transport/tracking.py:165-208]()):

- If the `method_name` ends with `.setter`, the server calls `setattr(resource, attr_name, value)`.
- Otherwise, it calls `getattr(resource, method_name)(*args)` or returns the attribute directly if it is not callable.
- `ResourceObject` arguments are resolved to their actual server-side resource refs before dispatch.

### `ClientRouter`

Defined in [aim/ext/transport/router.py:6-48](), `ClientRouter` manages client registration and heartbeat tracking:

| Route | Effect |
|---|---|
| `/connect/{client_uri}/` | Adds URI to `clients` list |
| `/reconnect/{client_uri}/` | Adds if not present |
| `/disconnect/{client_uri}/` | Removes from `clients` list |
| `/heartbeat/{client_uri}/` | Updates `client_heartbeat_pool[client_uri]` with current timestamp |
| `/get-version/` | Returns the server's `__version__` string |

`client_heartbeat_pool` is a class-level dict consumed by `HeartbeatWatcher`.

### `HeartbeatWatcher`

Defined in [aim/ext/transport/heartbeat.py:118-166](), `HeartbeatWatcher` runs as a daemon thread, checking all entries in `client_heartbeat_pool` every second. If any client's last heartbeat timestamp is older than `CLIENT_KEEP_ALIVE_TIME_DEFAULT` (5 minutes), `_release_client_resources()` is called:

1. `TrackingRouter.cleanup_client_resources(dead_client_uri)` — deletes all `resource_pool` entries for that client.
2. `ClientRouter.remove_client(dead_client_uri)` — removes the client from the active list.

---

## Client Side

### `Client`

Defined in [aim/ext/transport/client.py:36-326](), `Client` is the single gateway for all communication with the server. One `Client` instance is created per remote `Run` session.

**Initialization sequence** ([aim/ext/transport/client.py:39-72]()):

1. Generates a UUID as `self._id` (the `client_uri`).
2. Runs `protocol_probe()` to detect whether the server supports HTTP or HTTPS/WSS.
3. Calls `connect()` → `GET /client/connect/{client_uri}/`.
4. Creates a `RequestQueue` for batching write instructions.
5. Starts a `HeartbeatSender` daemon thread.

**Key methods:**

| Method | Transport | Description |
|---|---|---|
| `get_resource_handler(resource, resource_type, handler, args)` | HTTP POST | Acquires a server-side resource handle; stores the proxy in `_resource_pool` |
| `release_resource(queue_id, resource_handler)` | HTTP GET | Flushes write queue, then releases the resource on the server |
| `run_instruction(queue_id, resource, method, args, is_write_only)` | HTTP or WebSocket | Routes to `_run_read_instructions` or enqueues a write |
| `start_instructions_batch(hash_)` | — | Begins accumulating instructions into a thread-local batch |
| `flush_instructions_batch(hash_)` | — | Submits the accumulated batch as a single write task |
| `reconnect()` | HTTP GET | Re-registers with server; refreshes WebSocket; re-acquires all resource handles |
| `disconnect()` | HTTP GET | Stops heartbeat, closes WebSocket, notifies server |

The `_resource_pool` is a `weakref.WeakValueDictionary` mapping handler UUIDs to proxy objects. This allows the server to be re-notified of needed resources after a reconnect without requiring the client code to do anything.

### `HeartbeatSender`

Defined in [aim/ext/transport/heartbeat.py:14-115](), `HeartbeatSender` runs a daemon thread that:

- Calls `client.client_heartbeat()` (`GET /client/heartbeat/{client_uri}/`) every `HEARTBEAT_INTERVAL_DEFAULT` = 10 seconds.
- Every `NETWORK_CHECK_INTERVAL` = 180 seconds, evaluates the success/failure ratio of recent heartbeats and logs `WARNING`-level messages if the connection appears unstable or absent.

It holds a `weakref` to the `Client` to avoid preventing garbage collection during shutdown.

### Proxy Objects

The three proxy classes follow an identical pattern: on construction they call `client.get_resource_handler()` to obtain a server-side handle, then every method delegates to `client.run_instruction()`.

**Diagram: Proxy delegation pattern**

```mermaid
sequenceDiagram
    participant UserCode as "\"User Code\""
    participant ProxyObj as "\"ProxyTree / StructuredRunProxy / RemoteRepoProxy\""
    participant Client as "\"Client\n(client.py)\""
    participant Server as "\"TrackingRouter\n(tracking.py)\""
    participant Resource as "\"ResourceRef.ref\n(e.g. TreeView)\""

    UserCode->>ProxyObj: "\"proxy.__init__(client, ...)\""
    ProxyObj->>Client: "\"get_resource_handler(self, resource_type, args)\""
    Client->>Server: "\"POST /tracking/{uri}/get-resource/\""
    Server->>Server: "\"registry[resource_type](**kwargs)\""
    Server->>Server: "\"resource_pool[handler] = (uri, ResourceRef)\""
    Server-->>Client: "\"{ handler: UUID }\""
    Client-->>ProxyObj: "\"handler UUID\""

    UserCode->>ProxyObj: "\"proxy.collect(path)\""
    ProxyObj->>Client: "\"run_instruction(hash, handler, 'collect', (path,))\""
    Client->>Server: "\"POST /tracking/{uri}/read-instruction/\""
    Server->>Resource: "\"resource.collect(path)\""
    Resource-->>Server: "\"result\""
    Server-->>Client: "\"StreamingResponse (packed tree)\""
    Client-->>ProxyObj: "\"decoded result\""
    ProxyObj-->>UserCode: "\"result\""
```

Sources: [aim/storage/treeviewproxy.py:19-120](), [aim/storage/structured/proxy.py:18-88](), [aim/sdk/remote_repo_proxy.py:16-53]()

#### `ProxyTree`

[aim/storage/treeviewproxy.py:19-120]() implements `TreeView`. All read operations (`collect`, `keys_eager`, `items_eager`, `first_key`, `last_key`) use `run_instruction(..., is_write_only=False)`. All write operations (`set`, `__setitem__`, `__delitem__`, `make_array`, `update`) use `run_instruction(..., is_write_only=True)`, which routes through the `RequestQueue` → WebSocket path.

A `SubtreeView` ([aim/storage/treeviewproxy.py:122-191]()) wraps a `ProxyTree` and prepends a path prefix to every call, without adding any extra network traffic.

#### `StructuredRunProxy`

[aim/storage/structured/proxy.py:18-88]() proxies the structured metadata of a run (name, description, archived, experiment, tags). Getter properties use `is_write_only=False`; setter properties use `is_write_only=True`. The server-side `run_instruction` handler recognizes method names ending in `.setter` and calls `setattr` instead of calling the method.

#### `RemoteRepoProxy`

[aim/sdk/remote_repo_proxy.py:16-53]() proxies repository-level operations (`list_all_runs`, `delete_run`, `prune`, `_close_run`, `_recreate_index`). All calls use `queue_id=-1`, which means read instructions wait for any pending write queue to drain before executing.

---

## Connection Lifecycle

**Diagram: Full connection lifecycle**

```mermaid
sequenceDiagram
    participant Client as "\"Client.__init__\""
    participant ClientRouter as "\"ClientRouter\""
    participant TrackingRouter as "\"TrackingRouter\""
    participant HeartbeatWatcher as "\"HeartbeatWatcher\""

    Client->>Client: "\"protocol_probe() — detect HTTP/HTTPS\""
    Client->>ClientRouter: "\"GET /client/connect/{client_uri}/\""
    ClientRouter->>ClientRouter: "\"clients.append(client_uri)\""
    Client->>TrackingRouter: "\"POST /tracking/{uri}/get-resource/ (resource_type='TreeView')\""
    TrackingRouter-->>Client: "\"{ handler: UUID }\""

    loop "Every 10 s (HeartbeatSender)"
        Client->>ClientRouter: "\"GET /client/heartbeat/{client_uri}/\""
        ClientRouter->>ClientRouter: "\"client_heartbeat_pool[uri] = now()\""
    end

    loop "Every 1 s (HeartbeatWatcher)"
        HeartbeatWatcher->>HeartbeatWatcher: "\"check client_heartbeat_pool\""
        alt "\"last heartbeat > 5 min\""
            HeartbeatWatcher->>TrackingRouter: "\"cleanup_client_resources(uri)\""
            HeartbeatWatcher->>ClientRouter: "\"remove_client(uri)\""
        end
    end

    Client->>TrackingRouter: "\"GET /tracking/{uri}/release-resource/{handler}/\""
    Client->>ClientRouter: "\"GET /client/disconnect/{client_uri}/\""
    ClientRouter->>ClientRouter: "\"clients.remove(client_uri)\""
```

Sources: [aim/ext/transport/client.py:39-187](), [aim/ext/transport/router.py:6-48](), [aim/ext/transport/heartbeat.py:118-166]()

---

## SSL Support

The `Client` determines the correct protocol (HTTP vs HTTPS, WS vs WSS) during `protocol_probe()` ([aim/ext/transport/client.py:74-93]()). It first attempts a plain HTTP connection to `/status/`, then falls back to HTTPS.

For self-signed certificates, the `__AIM_CLIENT_SSL_CERTIFICATES_FILE__` environment variable (`AIM_CLIENT_SSL_CERTIFICATES_FILE` in [aim/ext/transport/config.py:9]()) should point to a PEM file containing the root certificate (and optionally the private key). The `Client` builds an `ssl.SSLContext` from this file and passes it to both `requests` calls and the WebSocket `connect()` call.

The server is started with `--ssl-keyfile` and `--ssl-certfile` arguments via `aim server`, which are forwarded directly to uvicorn ([aim/cli/server/commands.py:87-96]()).

---

## Version Compatibility

`Client._check_remote_version_compatibility()` ([aim/ext/transport/client.py:105-139]()) calls `GET /client/get-version/` and compares the returned version string against the client's own `__version__`. Rules:

- If the server returns a 404 (version endpoint absent), the server is considered `< 3.19.0` and an error is raised.
- If the server version is newer than the client, a `RuntimeError` is raised.
- If the client version is newer than the server, a `WARNING` is logged but execution continues.

---

## Summary of HTTP Endpoints

| Path | Method | Handler | Purpose |
|---|---|---|---|
| `/status/` | GET | inline in `create_app` | Liveness probe; used by `protocol_probe` |
| `/client/get-version/` | GET | `ClientRouter.get_version` | Version negotiation |
| `/client/connect/{uri}/` | GET | `ClientRouter.connect` | Register client session |
| `/client/reconnect/{uri}/` | GET | `ClientRouter.reconnect` | Re-register after disconnect |
| `/client/disconnect/{uri}/` | GET | `ClientRouter.disconnect` | Unregister client session |
| `/client/heartbeat/{uri}/` | GET | `ClientRouter.heartbeat` | Update liveness timestamp |
| `/tracking/{uri}/get-resource/` | POST | `TrackingRouter.get_resource` | Allocate server-side resource |
| `/tracking/{uri}/release-resource/{handler}/` | GET | `TrackingRouter.release_resource` | Deallocate resource |
| `/tracking/{uri}/read-instruction/` | POST | `TrackingRouter.run_instruction` | Execute a read, stream result |
| `/tracking/{uri}/write-instruction/` | WebSocket | `TrackingRouter.run_write_instructions` | Execute batched writes |

Sources: [aim/ext/transport/server.py:1-70](), [aim/ext/transport/router.py:1-48](), [aim/ext/transport/tracking.py:62-245]()

---

# Page: Transport Protocol

# Artifact Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aim/ext/transport/client.py](aim/ext/transport/client.py)
- [aim/ext/transport/config.py](aim/ext/transport/config.py)
- [aim/ext/transport/handlers.py](aim/ext/transport/handlers.py)
- [aim/ext/transport/heartbeat.py](aim/ext/transport/heartbeat.py)
- [aim/ext/transport/message_utils.py](aim/ext/transport/message_utils.py)
- [aim/ext/transport/router.py](aim/ext/transport/router.py)
- [aim/ext/transport/server.py](aim/ext/transport/server.py)
- [aim/ext/transport/tracking.py](aim/ext/transport/tracking.py)
- [aim/ext/transport/utils.py](aim/ext/transport/utils.py)
- [aim/storage/containertreeview.py](aim/storage/containertreeview.py)
- [aim/storage/structured/proxy.py](aim/storage/structured/proxy.py)
- [aim/storage/treearrayview.py](aim/storage/treearrayview.py)
- [aim/storage/treeviewproxy.py](aim/storage/treeviewproxy.py)
- [docs/source/understanding/overview.md](docs/source/understanding/overview.md)
- [docs/source/using/remote_tracking.md](docs/source/using/remote_tracking.md)

</details>



This document explains how Aim manages and stores artifacts across different storage backends. Artifacts in Aim are binary objects that can be tracked and versioned alongside experiment metadata. The artifact storage system provides a unified interface for storing, retrieving, and managing artifacts regardless of where they're physically stored.

## Overview

The Artifact Storage system in Aim enables the framework to manage files and binary objects related to machine learning experiments across different storage backends. It supports local filesystem storage and cloud storage (currently Amazon S3), with a pluggable architecture that allows for extending to other storage providers.

```mermaid
graph TB
    subgraph "ML Training Script"
        Run["Run Object"]
        TrackMethod["Run.track()"]
    end
    
    subgraph "Artifact System"
        ArtifactClass["Artifact Class"]
        Registry["Storage Registry"]
        AbstractStorage["AbstractArtifactStorage"]
    end
    
    subgraph "Storage Backends"
        FileSystem["FilesystemArtifactStorage"]
        S3Storage["S3ArtifactStorage"]
    end
    
    Run --> TrackMethod
    TrackMethod --> ArtifactClass
    ArtifactClass --> Registry
    Registry --> AbstractStorage
    AbstractStorage --> FileSystem
    AbstractStorage --> S3Storage
    
    class Registry,AbstractStorage,FileSystem,S3Storage primary
```

Sources:
- [aim/storage/artifacts/artifact_registry.py]()
- [aim/storage/artifacts/artifact_storage.py]()
- [aim/sdk/objects/artifact.py]()

## Architecture

The artifact storage system follows a registry pattern, where different storage backends are registered with a central registry. This registry is responsible for creating the appropriate storage instances based on the URI scheme.

```mermaid
classDiagram
    class ArtifactStorageRegistry {
        +registry: Dict
        +register(name, storage_class)
        +get_storage(url): AbstractArtifactStorage
    }
    
    class AbstractArtifactStorage {
        <<abstract>>
        +url: str
        +upload_artifact(file_path, artifact_path, block)
        +download_artifact(artifact_path, dest_dir): str
        +delete_artifact(artifact_path)
    }
    
    class FilesystemArtifactStorage {
        +_prefix: str
        +upload_artifact()
        +download_artifact()
        +delete_artifact()
    }
    
    class S3ArtifactStorage {
        +_bucket: str
        +_prefix: str
        +_client: boto3.client
        +_thread_pool: ThreadPoolExecutor
        +_futures: set
        +upload_artifact()
        +download_artifact()
        +delete_artifact()
    }
    
    class Artifact {
        +name: str
        +path: str
        +uri: str
        +upload(block)
        +download(dest_dir): str
    }
    
    ArtifactStorageRegistry --> AbstractArtifactStorage : "manages"
    AbstractArtifactStorage <|-- FilesystemArtifactStorage : "implements"
    AbstractArtifactStorage <|-- S3ArtifactStorage : "implements"
    Artifact --> ArtifactStorageRegistry : "uses"
```

Sources:
- [aim/storage/artifacts/artifact_registry.py:1-34]()
- [aim/storage/artifacts/filesystem_storage.py:1-40]()
- [aim/storage/artifacts/s3_storage.py:1-95]()
- [aim/sdk/objects/artifact.py:1-49]()

## Storage Backends

Aim currently supports two storage backends:

### 1. Filesystem Storage

The filesystem storage backend handles storing artifacts on the local file system or network-mounted drives. It's the simplest backend and is used by default when no other storage is specified.

| Method | Description |
|--------|-------------|
| `upload_artifact` | Copies a file to the destination path in the filesystem |
| `download_artifact` | Copies an artifact from storage to a destination directory |
| `delete_artifact` | Removes an artifact from storage |

This backend is implemented in the `FilesystemArtifactStorage` class and uses URLs with the `file://` scheme.

Sources:
- [aim/storage/artifacts/filesystem_storage.py:12-40]()

### 2. S3 Storage

The S3 storage backend allows artifacts to be stored in Amazon S3 buckets. It supports both synchronous (blocking) and asynchronous uploads.

| Method | Description |
|--------|-------------|
| `upload_artifact` | Uploads a file to an S3 bucket (blocking or non-blocking) |
| `download_artifact` | Downloads an artifact from an S3 bucket to a local directory |
| `delete_artifact` | Deletes an artifact from an S3 bucket |

Key features:
- Uses boto3 for AWS S3 operations
- Handles async uploads using a ThreadPoolExecutor
- Customizable S3 client configuration via factory methods

This backend is implemented in the `S3ArtifactStorage` class and uses URLs with the `s3://` scheme.

Sources:
- [aim/storage/artifacts/s3_storage.py:25-68]()
- [aim/storage/artifacts/s3_storage.py:76-88]()

## Registration Mechanism

The registration mechanism is the heart of the artifact storage system, allowing for dynamic discovery and instantiation of storage backends based on URL schemes.

```mermaid
sequenceDiagram
    participant Client
    participant Artifact as "Artifact Class"
    participant Registry as "ArtifactStorageRegistry"
    participant StorageBackend as "Storage Backend"
    
    Client->>Artifact: new Artifact(path, uri="scheme://path")
    Client->>Artifact: upload()
    Artifact->>Registry: get_storage("scheme://path")
    Registry->>Registry: Parse URL scheme
    Registry->>StorageBackend: Create instance for scheme
    Registry-->>Artifact: Return storage instance
    Artifact->>StorageBackend: upload_artifact(file_path, name)
    StorageBackend-->>Artifact: Upload complete
    Artifact-->>Client: Return
```

The registry is initialized with the built-in backends:

```python
registry = ArtifactStorageRegistry()
registry.register('s3', S3ArtifactStorage)
registry.register('file', FilesystemArtifactStorage)
```

Sources:
- [aim/storage/artifacts/artifact_registry.py:13-33]()

## Working with Artifacts

The `Artifact` class provides a high-level interface for interacting with the storage system:

```mermaid
flowchart LR
    A["Create Artifact"] --> B["Set Metadata"]
    B --> C["Upload Artifact"]
    C --> D["Run Tracking"]
    E["Download Artifact"] --> F["Use Artifact"]
    
    subgraph "Artifact Lifecycle"
        A
        B
        C
        D
        E
        F
    end
```

### Creating and Uploading Artifacts

To create and upload an artifact:

```python
from aim.sdk.objects.artifact import Artifact

# Create an artifact pointing to a local file
artifact = Artifact(
    path="/path/to/local/file.h5",
    uri="s3://my-bucket/artifacts",
    name="model_checkpoint.h5"
)

# Upload the artifact (blocking)
artifact.upload(block=True)

# Track the artifact with a Run
run.track(artifact, name="model_checkpoint")
```

Sources:
- [aim/sdk/objects/artifact.py:10-44]()

### Downloading Artifacts

To download a previously uploaded artifact:

```python
# Download the artifact to a local directory
local_path = artifact.download(dest_dir="/path/to/download/directory")
```

Sources:
- [aim/sdk/objects/artifact.py:45-48]()

## Integration with ML Frameworks

Aim's artifact storage system is used across various ML framework integrations to store experiment artifacts. The following diagram illustrates how artifacts are used in the context of a PyTorch Lightning integration:

```mermaid
flowchart TD
    A["ML Training Script"] --> B["PyTorch Lightning Trainer"]
    B --> C["AimLogger"]
    C --> D["Run Object"]
    D --> E["Tracking Methods"]
    E --> F["Artifact Storage"]
    
    subgraph "PyTorch Lightning Integration"
        B
        C
    end
    
    subgraph "Aim Core"
        D
        E
        F
    end
```

The `AimLogger` class used in PyTorch Lightning can access the underlying `Run` object through the `experiment` property, allowing direct tracking of artifacts:

```python
# Access the underlying Run object from a framework logger
aim_logger = AimLogger(experiment='my_experiment')
trainer = pl.Trainer(logger=aim_logger)

# Later, access the Run object to track an artifact
artifact = Artifact(path="/path/to/checkpoint.pt", uri="file:///artifacts")
aim_logger.experiment.track(artifact, name="model_checkpoint")
```

Sources:
- [aim/pytorch_lightning.py:1-3]()
- [aim/sdk/adapters/pytorch_lightning.py:126-149]()
- [examples/pytorch_lightning_track.py:76-83]()

## Extending with Custom Storage Backends

The artifact storage system is designed to be extensible. New storage backends can be added by:

1. Creating a new class that inherits from `AbstractArtifactStorage`
2. Implementing the required methods: `upload_artifact`, `download_artifact`, and `delete_artifact`
3. Registering the new backend with the registry

For example, the S3 storage system provides a factory method to create custom S3 backends with specific configurations:

```python
def S3ArtifactStorage_clientconfig(**boto3_client_kwargs):
    from aim.storage.artifacts import registry
    registry.registry['s3'] = S3ArtifactStorage_factory(**boto3_client_kwargs)
```

Sources:
- [aim/storage/artifacts/s3_storage.py:76-95]()

## Conclusion

The Artifact Storage system provides a flexible and extensible way to manage ML experiment artifacts across different storage backends. By using a registry pattern and abstract interfaces, Aim ensures that artifacts can be stored and retrieved consistently regardless of the underlying storage technology.