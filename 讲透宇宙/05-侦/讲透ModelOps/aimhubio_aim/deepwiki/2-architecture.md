<!-- source: DeepWiki mcp.deepwiki.com · repo aimhubio/aim · page 2 Architecture · fetched 2026-11-28 -->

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

