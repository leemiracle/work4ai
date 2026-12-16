# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [dvc/__init__.py](dvc/__init__.py)
- [dvc/dependency/repo.py](dvc/dependency/repo.py)
- [dvc/exceptions.py](dvc/exceptions.py)
- [dvc/output.py](dvc/output.py)
- [dvc/repo/__init__.py](dvc/repo/__init__.py)
- [dvc/repo/get.py](dvc/repo/get.py)
- [dvc/repo/index.py](dvc/repo/index.py)
- [dvc/stage/__init__.py](dvc/stage/__init__.py)
- [dvc/version.py](dvc/version.py)
- [pyproject.toml](pyproject.toml)
- [tests/func/test_external_repo.py](tests/func/test_external_repo.py)
- [tests/func/test_get.py](tests/func/test_get.py)
- [tests/func/test_import.py](tests/func/test_import.py)
- [tests/func/test_repo_index.py](tests/func/test_repo_index.py)

</details>



## Purpose and Scope

This document provides a high-level introduction to the DVC (Data Version Control) codebase architecture. DVC is a version control system for data science and machine learning projects that enables reproducible experiments, pipeline management, and data versioning built on top of Git.

This overview covers the core architectural concepts, primary system components, and their relationships. For detailed information about specific subsystems:
- Repository management and lifecycle: see [Repository Management](#2.1)
- Pipeline definition and execution: see [Pipeline Operations](#4)
- Data storage and caching: see [Data Management](#3)
- Experiment tracking: see [Experiment Management](#5)

Sources: [pyproject.toml:1-34](), [dvc/__init__.py:1-12]()

---

## What is DVC?

DVC is a command-line tool and Python library that makes data science projects reproducible and shareable. It extends Git's version control capabilities to handle large data files, ML models, and computational pipelines. DVC operates as a layer on top of Git repositories, tracking data files and pipeline definitions while storing the actual data in separate content-addressed storage.

**Key Capabilities:**
- **Data Versioning**: Track large files and datasets without storing them in Git
- **Pipeline Management**: Define and execute reproducible computational workflows
- **Remote Storage**: Push/pull data to/from cloud storage (S3, GCS, Azure, etc.)
- **Experiment Tracking**: Run and compare ML experiments systematically
- **Metrics & Plots**: Track and visualize model performance over time

Sources: [pyproject.toml:6-8](), [README context from diagrams]()

---

## Core Architecture

DVC follows a layered architecture where the `Repo` class serves as the central coordinator for all subsystems. The system is organized into distinct layers:

```mermaid
graph TB
    subgraph "CLI & API Layer"
        CLI["CLI Entry Point<br/>dvc.cli:main"]
        API["Python API<br/>dvc.api"]
        FSSpec["fsspec Integration<br/>DVCFileSystem"]
    end
    
    subgraph "Repository Core"
        Repo["Repo Class<br/>dvc.repo.Repo<br/>Central coordinator"]
        Config["Config<br/>dvc.config.Config<br/>Multi-level configuration"]
        Index["Index<br/>dvc.repo.index.Index<br/>Repository state view"]
        SCM["SCM<br/>dvc.scm.Git<br/>Git integration"]
    end
    
    subgraph "Pipeline Layer"
        Stage["Stage<br/>dvc.stage.Stage<br/>Pipeline unit"]
        Output["Output<br/>dvc.output.Output<br/>Data artifact"]
        Dependency["Dependency<br/>dvc.dependency<br/>Input tracking"]
    end
    
    subgraph "Storage Layer"
        Cache["CacheManager<br/>dvc.cachemgr<br/>Local ODB"]
        DataCloud["DataCloud<br/>dvc.data_cloud<br/>Remote ops"]
        FileSystem["FileSystem<br/>dvc.fs<br/>Storage abstraction"]
    end
    
    CLI --> Repo
    API --> Repo
    FSSpec --> Index
    
    Repo --> Config
    Repo --> Index
    Repo --> SCM
    Repo --> Cache
    Repo --> DataCloud
    
    Index --> Stage
    Stage --> Output
    Stage --> Dependency
    
    Output --> Cache
    DataCloud --> FileSystem
```

**Architectural Layers:**

| Layer | Purpose | Key Components |
|-------|---------|----------------|
| **User Interface** | Entry points for CLI, API, and integrations | `dvc.cli:main`, `dvc.api`, `DVCFileSystem` |
| **Repository Core** | Central orchestration and state management | `Repo`, `Config`, `Index`, `SCM` |
| **Pipeline** | Workflow definition and execution | `Stage`, `Output`, `Dependency` |
| **Storage** | Data persistence and remote operations | `CacheManager`, `DataCloud`, `FileSystem` |

Sources: [dvc/repo/__init__.py:64-101](), [dvc/stage/__init__.py:129-165](), [dvc/output.py:281-309]()

---

## Core Components

### The Repo Class

The `Repo` class [dvc/repo/__init__.py:64-681]() is the central coordinator and primary entry point for all DVC operations. It manages:

- Configuration through the `Config` subsystem
- Repository state via the `Index`
- Git integration through `SCM`
- Data caching via `CacheManager`
- Remote storage through `DataCloud`
- Locking and concurrency control

```mermaid
graph LR
    subgraph "Repo Lifecycle"
        Init["Repo.__init__<br/>Initialize subsystems"]
        Lock["@locked decorator<br/>Acquire repository lock"]
        Reset["_reset()<br/>Invalidate caches"]
        Operation["Execute operation"]
        Unlock["Release lock"]
    end
    
    Init --> Lock
    Lock --> Reset
    Reset --> Operation
    Operation --> Reset
    Reset --> Unlock
```

**Key Methods:**
- `Repo.find_root()` - Locate DVC repository root by searching for `.dvc` directory
- `Repo.init()` - Initialize new DVC repository
- `Repo.add()`, `Repo.run()`, `Repo.reproduce()` - Pipeline operations
- `Repo.push()`, `Repo.pull()`, `Repo.fetch()` - Remote data operations

Sources: [dvc/repo/__init__.py:64-134](), [dvc/repo/__init__.py:37-62]()

### The Index

The `Index` class [dvc/repo/index.py:286-716]() provides a unified view of the repository state by aggregating all stages, outputs, and dependencies. It acts as a cache-aware facade over the repository contents.

```mermaid
graph TB
    subgraph "Index Components"
        Index["Index<br/>Repository view"]
        Stages["stages: list[Stage]<br/>All pipeline stages"]
        Graph["graph: DiGraph<br/>DAG of stages"]
        OutsTrie["outs_trie: Trie<br/>Output path index"]
        DataIndex["data: dict[str, DataIndex]<br/>Workspace data views"]
    end
    
    Index --> Stages
    Index --> Graph
    Index --> OutsTrie
    Index --> DataIndex
    
    CollectFiles["collect_files()<br/>Scan .dvc and dvc.yaml"]
    FromRepo["Index.from_repo()<br/>Build from filesystem"]
    
    CollectFiles --> FromRepo
    FromRepo --> Index
```

**Key Properties:**
- `index.stages` - All stages in the repository
- `index.outs` - All outputs from all stages
- `index.deps` - All dependencies from all stages
- `index.graph` - Dependency graph for execution ordering
- `index.data` - Data indices for workspace and remote storage

Sources: [dvc/repo/index.py:286-361](), [dvc/repo/index.py:47-108]()

### Stage and Output

The `Stage` class [dvc/stage/__init__.py:129-703]() represents a single unit of computation in a pipeline, while `Output` [dvc/output.py:281-1279]() represents a data artifact produced or tracked by DVC.

```mermaid
graph TB
    subgraph "Pipeline Abstractions"
        Stage["Stage<br/>Computational unit"]
        Cmd["cmd: str<br/>Command to execute"]
        Deps["deps: list[Dependency]<br/>Input files"]
        Outs["outs: list[Output]<br/>Output files"]
        MD5["md5: str<br/>Stage checksum"]
    end
    
    subgraph "Output Abstraction"
        Output["Output<br/>Data artifact"]
        Path["fs_path: str<br/>File location"]
        HashInfo["hash_info: HashInfo<br/>Content checksum"]
        Meta["meta: Meta<br/>File metadata"]
        UseCache["use_cache: bool<br/>Cache flag"]
    end
    
    Stage --> Cmd
    Stage --> Deps
    Stage --> Outs
    Stage --> MD5
    
    Outs --> Output
    Output --> Path
    Output --> HashInfo
    Output --> Meta
    Output --> UseCache
```

**Stage Types:**
- **Data Source**: Created by `dvc add` (no command, single output)
- **Import**: Created by `dvc import` (single dependency, single output)
- **Pipeline Stage**: Created by `dvc run` (command with deps and outs)

**Output Properties:**
- `output.fs_path` - Absolute filesystem path
- `output.hash_info` - Content-addressed hash (MD5, etag, etc.)
- `output.meta` - Metadata (size, nfiles, version_id)
- `output.cache` - Associated cache ODB

Sources: [dvc/stage/__init__.py:129-165](), [dvc/output.py:281-442]()

---

## Data Flow

DVC operations follow consistent data flow patterns through the system's layers:

```mermaid
graph LR
    subgraph "User Operations"
        Add["dvc add<br/>Track data"]
        Import["dvc import<br/>Import external"]
        Run["dvc run<br/>Execute pipeline"]
        Push["dvc push<br/>Upload data"]
        Pull["dvc pull<br/>Download data"]
    end
    
    subgraph "Stage Layer"
        CreateStage["Create/Load Stage<br/>stage.Stage()"]
        Validate["Validate<br/>check_graph()"]
        ComputeHash["Compute MD5<br/>compute_md5()"]
        SaveStage["Save to dvc.yaml<br/>dvcfile.dump()"]
    end
    
    subgraph "Data Layer"
        BuildODB["Build in ODB<br/>build()"]
        TransferCache["Transfer<br/>otransfer()"]
        Checkout["Checkout<br/>checkout()"]
    end
    
    subgraph "Storage"
        Workspace["Workspace<br/>Local files"]
        CacheODB["Cache ODB<br/>.dvc/cache"]
        RemoteODB["Remote<br/>S3/GCS/Azure"]
        GitRepo["Git<br/>.dvc files"]
    end
    
    Add --> CreateStage
    Import --> CreateStage
    Run --> CreateStage
    
    CreateStage --> Validate
    Validate --> ComputeHash
    ComputeHash --> SaveStage
    SaveStage --> GitRepo
    
    Add --> BuildODB
    Run --> BuildODB
    BuildODB --> TransferCache
    TransferCache --> CacheODB
    
    Pull --> TransferCache
    RemoteODB --> TransferCache
    TransferCache --> Checkout
    Checkout --> Workspace
    
    Push --> TransferCache
    CacheODB --> TransferCache
    TransferCache --> RemoteODB
```

**Data Flow Patterns:**

1. **Adding Data** (`dvc add`):
   - Stage created with output path
   - Data hashed and built into cache ODB
   - `.dvc` file created with hash info
   - Original file added to `.gitignore`

2. **Running Pipelines** (`dvc run`):
   - Stage created with command and outputs
   - Command executed in workspace
   - Outputs hashed and cached
   - `dvc.yaml` and `dvc.lock` updated

3. **Pushing Data** (`dvc push`):
   - Objects collected from cache ODB
   - Transferred to remote storage
   - Hash-based deduplication ensures efficiency

4. **Pulling Data** (`dvc pull`):
   - Objects fetched from remote to cache
   - Checked out from cache to workspace
   - Links or copies created based on cache type

Sources: [dvc/repo/add.py:1-170](), [dvc/repo/run.py:1-140](), [dvc/repo/push.py:1-50](), [dvc/repo/pull.py:1-40]()

---

## Entry Points and Usage

### Command-Line Interface

The primary CLI entry point is `dvc.cli:main` [pyproject.toml:137](), which provides the `dvc` command with subcommands for all operations:

```mermaid
graph TB
    subgraph "CLI Structure"
        Main["main()<br/>dvc.cli:main"]
        Parser["ArgumentParser<br/>Parse arguments"]
        Command["Command class<br/>dvc.commands.*"]
        Execute["run()<br/>Execute command"]
    end
    
    Main --> Parser
    Parser --> Command
    Command --> Execute
    
    Execute --> RepoOps["Repo operations<br/>add/run/push/pull"]
    Execute --> ExpOps["Experiment ops<br/>exp run/show"]
    Execute --> MetricOps["Metrics/plots<br/>metrics/plots show"]
```

**Common Commands:**
- `dvc init` - Initialize DVC in a Git repository
- `dvc add <file>` - Track a file or directory
- `dvc run -n <name> -d <dep> -o <out> <cmd>` - Define pipeline stage
- `dvc repro` - Reproduce pipeline stages
- `dvc push`/`dvc pull` - Sync with remote storage
- `dvc exp run` - Run experiments

Sources: [pyproject.toml:136-138](), [dvc/cli:1-50]()

### Python API

DVC provides a Python API for programmatic access [dvc/api:1-100]():

```python
import dvc.api

# Get file from DVC repo
with dvc.api.open('data.csv', repo='path/to/repo') as f:
    data = f.read()

# Read parameters
params = dvc.api.params_show(repo='path/to/repo')

# Get metrics
metrics = dvc.api.metrics_show(repo='path/to/repo')
```

### fsspec Integration

DVC registers itself with fsspec [pyproject.toml:139-140](), enabling access to DVC-tracked files through the filesystem abstraction:

```python
from fsspec import filesystem

# Access DVC files via fsspec
fs = filesystem('dvc', repo='path/to/repo')
with fs.open('data/train.csv') as f:
    data = f.read()
```

Sources: [pyproject.toml:139-149](), [dvc/api:1-100]()

---

## Repository Structure

A DVC repository is a Git repository with additional DVC-specific directories and files:

```
my-project/
├── .git/                    # Git repository
├── .dvc/                    # DVC directory
│   ├── config               # DVC configuration
│   ├── .gitignore          # Ignore cache and temp files
│   ├── cache/              # Local content-addressed cache
│   │   └── files/          # Cached data objects (by hash)
│   └── tmp/                # Temporary files
│       └── lock            # Repository lock file
├── .dvcignore              # DVC-specific ignore patterns
├── data.dvc                # Single-file DVC tracking
├── dvc.yaml                # Pipeline definition
├── dvc.lock                # Pipeline lock with checksums
└── params.yaml             # Parameters file
```

**Key Files:**

| File/Directory | Purpose |
|----------------|---------|
| `.dvc/` | DVC metadata and local cache |
| `.dvc/config` | Repository-level configuration |
| `.dvc/cache/` | Content-addressed object storage |
| `*.dvc` | Single-file tracking metadata (`.dvc` files) |
| `dvc.yaml` | Pipeline stage definitions |
| `dvc.lock` | Pipeline lock file with checksums |

Sources: [dvc/repo/__init__.py:65](), [dvc/repo/__init__.py:409-443]()

---

## Concurrency and State Management

DVC uses a lock-based approach to ensure repository consistency during operations:

```mermaid
stateDiagram-v2
    [*] --> Unlocked
    
    Unlocked --> Acquiring: Operation starts
    Acquiring --> Locked: lock_repo()
    
    state Locked {
        [*] --> Reset1
        Reset1: _reset() - Clear caches
        Reset1 --> Execute
        Execute: Perform operation
        Execute --> Reset2
        Reset2: _reset() - Prepare for external changes
        Reset2 --> [*]
    }
    
    Locked --> Unlocked: Release lock
    Unlocked --> [*]
```

**Locking Mechanism:**
- The `@locked` decorator [dvc/repo/__init__.py:55-61]() wraps operations
- Acquires `repo.lock` before execution
- Calls `_reset()` to invalidate cached properties
- Executes the operation
- Calls `_reset()` again before releasing lock
- Supports reentrant locking via `_lock_depth` counter

**Cached Properties Invalidated:**
- `config` - Configuration object
- `index` - Repository index
- `dvcfs` - DVC filesystem
- `datafs` - Data filesystem
- `dvcignore` - Ignore filter

Sources: [dvc/repo/__init__.py:37-62](), [dvc/repo/__init__.py:664-675]()

---

## Extension and Plugin Architecture

DVC's modular design enables extensibility through multiple mechanisms:

```mermaid
graph TB
    subgraph "Core DVC"
        Core["DVC Core"]
    end
    
    subgraph "Filesystem Plugins"
        FSSpec["fsspec<br/>Filesystem abstraction"]
        LocalFS["LocalFileSystem"]
        DVCFS["DVCFileSystem"]
        GitFS["GitFileSystem"]
    end
    
    subgraph "Remote Storage"
        S3["dvc-s3<br/>S3FileSystem"]
        GS["dvc-gs<br/>GSFileSystem"]
        Azure["dvc-azure<br/>AzureFileSystem"]
        SSH["dvc-ssh<br/>SSHFileSystem"]
    end
    
    subgraph "Entry Points"
        EPCLI["console_scripts<br/>dvc = dvc.cli:main"]
        EPFSSpec["fsspec.specs<br/>dvc = DVCFileSystem"]
        EPUPath["universal_pathlib<br/>dvc = DVCPath"]
    end
    
    Core --> FSSpec
    FSSpec --> LocalFS
    FSSpec --> DVCFS
    FSSpec --> GitFS
    FSSpec --> S3
    FSSpec --> GS
    FSSpec --> Azure
    FSSpec --> SSH
    
    Core --> EPCLI
    Core --> EPFSSpec
    Core --> EPUPath
```

**Extension Points:**

1. **Remote Storage Plugins**: Separate packages (dvc-s3, dvc-gs, etc.) provide cloud storage support
2. **fsspec Integration**: Enables any fsspec-compatible filesystem
3. **Entry Points**: Registered via setuptools entry points for discoverability
4. **Git Hooks**: Pre-commit integration for automatic DVC operations

Sources: [pyproject.toml:139-149](), [.pre-commit-config.yaml:44-78]()

---

## Design Patterns

DVC employs several key design patterns:

| Pattern | Usage | Example |
|---------|-------|---------|
| **Facade** | `Repo` class unifies subsystems | [dvc/repo/__init__.py:64-681]() |
| **Strategy** | `FileSystem` abstraction for storage | [dvc/fs/]() |
| **Observer** | `Index` tracks state changes | [dvc/repo/index.py:286-716]() |
| **Decorator** | `@locked`, `@scm_context` for operations | [dvc/repo/__init__.py:55-61]() |
| **Factory** | `Repo.open()` creates repository instances | [dvc/repo/__init__.py:303-306]() |
| **Content-Addressed Storage** | Hash-based object storage | [dvc/output.py:534-566]() |

Sources: [dvc/repo/__init__.py:64-681](), [dvc/repo/index.py:286-716](), [dvc/output.py:281-1279]()

---

## Summary

DVC is a comprehensive data version control system built as a layer on top of Git. Its architecture centers around the `Repo` class, which orchestrates all subsystems including configuration, state management (via `Index`), pipeline execution (via `Stage` and `Output`), and data storage (via `CacheManager` and `DataCloud`).

The system follows a layered architecture with clear separation between user interfaces (CLI, API, fsspec), repository management, pipeline abstractions, and storage backends. This modular design enables extensibility through plugins while maintaining a consistent programming model across different storage backends and usage patterns.

Sources: [dvc/repo/__init__.py:1-681](), [dvc/stage/__init__.py:1-703](), [dvc/output.py:1-1279](), [dvc/repo/index.py:1-895]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [dvc/dependency/repo.py](dvc/dependency/repo.py)
- [dvc/exceptions.py](dvc/exceptions.py)
- [dvc/output.py](dvc/output.py)
- [dvc/repo/__init__.py](dvc/repo/__init__.py)
- [dvc/repo/get.py](dvc/repo/get.py)
- [dvc/repo/index.py](dvc/repo/index.py)
- [dvc/stage/__init__.py](dvc/stage/__init__.py)
- [pyproject.toml](pyproject.toml)
- [tests/func/test_external_repo.py](tests/func/test_external_repo.py)
- [tests/func/test_get.py](tests/func/test_get.py)
- [tests/func/test_import.py](tests/func/test_import.py)
- [tests/func/test_repo_index.py](tests/func/test_repo_index.py)

</details>



## Purpose and Scope

This page describes DVC's core architectural design, including its layered structure, central components, and key design patterns. It covers the fundamental abstractions that enable DVC to manage data versioning, pipelines, and storage operations.

For information about specific subsystems, see:
- Repository initialization and lifecycle: [Repository Management](#2.1)
- Pipeline building blocks: [Stage and Output System](#2.2)
- Dependency graph management: [Index and Graph System](#2.3)
- Configuration management: [Configuration System](#2.4)

## Architectural Overview

DVC follows a layered architecture with the `Repo` class serving as the central facade. The system separates concerns into distinct layers: user interface, repository management, pipeline execution, data management, and support systems.

### Layered Architecture

```mermaid
graph TB
    subgraph "User Interface Layer"
        CLI["CLI (dvc.cli:main)"]
        API["Python API (dvc.api)"]
        FSSpec["fsspec (DVCFileSystem)"]
    end
    
    subgraph "Repository Core"
        Repo["Repo<br/>dvc/repo/__init__.py"]
        Index["Index<br/>dvc/repo/index.py"]
        Config["Config<br/>dvc/config.py"]
    end
    
    subgraph "Pipeline Layer"
        Stage["Stage<br/>dvc/stage/__init__.py"]
        Output["Output<br/>dvc/output.py"]
        Dependency["Dependency<br/>dvc/dependency/"]
    end
    
    subgraph "Data Management"
        Cache["CacheManager<br/>dvc/cachemgr.py"]
        DataCloud["DataCloud<br/>dvc/data_cloud.py"]
        FileSystem["FileSystem<br/>dvc/fs/"]
    end
    
    subgraph "Support Systems"
        State["State<br/>dvc_data.hashfile.state"]
        Lock["Lock<br/>dvc/lock.py"]
        SCM["SCM<br/>dvc/scm.py"]
    end
    
    CLI --> Repo
    API --> Repo
    FSSpec --> Index
    
    Repo --> Index
    Repo --> Config
    Repo --> Cache
    Repo --> DataCloud
    Repo --> SCM
    
    Index --> Stage
    Stage --> Output
    Stage --> Dependency
    
    Output --> Cache
    Cache --> FileSystem
    DataCloud --> FileSystem
    
    Repo --> Lock
    Repo --> State
```

**Sources:** [dvc/repo/__init__.py:64-681](), [dvc/repo/index.py:286-716](), [dvc/output.py:281-309](), [dvc/stage/__init__.py:129-228]()

## Core Components

### The Repo Class

The `Repo` class is the central orchestrator that provides a unified interface to all DVC subsystems. It manages the repository lifecycle, coordinates operations, and maintains references to all major components.

```mermaid
classDiagram
    class Repo {
        +str root_dir
        +str dvc_dir
        +FileSystem fs
        +Config config
        +Index index
        +CacheManager cache
        +DataCloud cloud
        +SCM scm
        +State state
        +LockBase lock
        +int _lock_depth
        +__init__(root_dir, fs, rev, ...)
        +add(targets)
        +reproduce(targets)
        +push(targets)
        +pull(targets)
        +find_root(root, fs)
        +_reset()
    }
    
    class Index {
        +Repo repo
        +list~Stage~ stages
        +DiGraph graph
        +Trie outs_trie
        +dict~str,DataIndex~ data
        +from_repo(repo)
        +check_graph()
        +used_objs(targets)
        +targets_view(targets)
    }
    
    class Config {
        +dict files
        +fs FileSystem
        +load()
        +read(level)
        +edit(level)
    }
    
    class CacheManager {
        +Repo repo
        +HashFileDB local
        +HashFileDB legacy
        +HashFileDB repo
    }
    
    class DataCloud {
        +Repo repo
        +get_remote(name)
        +push(objs)
        +pull(objs)
    }
    
    Repo --> Index
    Repo --> Config
    Repo --> CacheManager
    Repo --> DataCloud
```

**Key Responsibilities:**
- **Repository Discovery**: `find_root()` and `find_dvc_dir()` locate the `.dvc` directory
- **Initialization**: Sets up filesystem, config, cache, cloud, and SCM integrations
- **Lifecycle Management**: `_reset()` invalidates cached state, `close()` cleans up resources
- **Operation Coordination**: Provides unified entry points for `add`, `reproduce`, `push`, `pull`, etc.

**Sources:** [dvc/repo/__init__.py:64-681](), [dvc/repo/__init__.py:135-239](), [dvc/repo/__init__.py:408-443]()

### The Index Class

The `Index` aggregates all stages in the repository and provides efficient access patterns for querying outputs, dependencies, and the dependency graph.

```mermaid
graph LR
    subgraph "Index Construction"
        CollectFiles["collect_files()<br/>Walk filesystem"]
        LoadDVCFiles["load DVC files<br/>dvcfile.load()"]
        BuildIndex["Index.from_indexes()<br/>Aggregate stages"]
    end
    
    subgraph "Index Data Structures"
        Stages["stages: list[Stage]"]
        OutsTrie["outs_trie: Trie<br/>Fast path lookup"]
        Graph["graph: DiGraph<br/>Dependency DAG"]
        DataIndex["data: dict[str, DataIndex]<br/>Content-addressed view"]
    end
    
    subgraph "Index Views"
        TargetsView["targets_view()<br/>Filtered subset"]
        UsedObjs["used_objs()<br/>Cache objects"]
        DataKeys["data_keys<br/>Workspace keys"]
    end
    
    CollectFiles --> LoadDVCFiles
    LoadDVCFiles --> BuildIndex
    BuildIndex --> Stages
    Stages --> OutsTrie
    Stages --> Graph
    Stages --> DataIndex
    
    DataIndex --> TargetsView
    Graph --> UsedObjs
    DataIndex --> DataKeys
```

**Key Features:**
- **Lazy Loading**: Uses `@cached_property` for expensive computations like `graph` and `outs_trie`
- **Efficient Lookups**: `outs_trie` enables fast path-based output lookups
- **View Pattern**: `targets_view()` creates filtered, read-only views for specific operations
- **Data Index**: Provides content-addressed access to tracked files via `data` property

**Sources:** [dvc/repo/index.py:286-716](), [dvc/repo/index.py:47-108](), [dvc/repo/index.py:318-390](), [dvc/repo/index.py:559-591]()

### Stage and Output System

Stages represent computational units in DVC pipelines, while Outputs represent the data artifacts they produce.

```mermaid
classDiagram
    class Stage {
        +Repo repo
        +str path
        +str cmd
        +str wdir
        +list~Output~ outs
        +list~Dependency~ deps
        +str md5
        +bool frozen
        +reproduce()
        +run()
        +save()
        +changed()
        +compute_md5()
    }
    
    class Output {
        +Stage stage
        +Repo repo
        +FileSystem fs
        +str fs_path
        +str def_path
        +HashInfo hash_info
        +Meta meta
        +bool use_cache
        +bool metric
        +bool plot
        +save()
        +commit()
        +checkout()
        +changed()
        +get_hash()
    }
    
    class Dependency {
        +Stage stage
        +str fs_path
        +HashInfo hash_info
        +changed()
        +save()
        +download()
    }
    
    Stage "1" --> "*" Output
    Stage "1" --> "*" Dependency
    Output --> "1" Stage
```

**Stage Properties:**
- `is_data_source`: Created via `dvc add` (no cmd)
- `is_import`: Created via `dvc import` (1 dep, 1 out, no cmd)
- `is_callback`: Runs every time (cmd but no deps/outs)
- `changed()`: Checks if stage needs re-execution by comparing `md5`, deps, and outs

**Output Properties:**
- `is_in_repo`: Whether output is inside the DVC repository
- `use_cache`: Whether to store in ODB
- `cache_path`: Path in content-addressed cache
- Content-addressed via `hash_info` (md5/etag/checksum)

**Sources:** [dvc/stage/__init__.py:129-228](), [dvc/output.py:281-487](), [dvc/dependency/repo.py:17-169]()

## Design Patterns

### Facade Pattern: Repo as Unified Interface

The `Repo` class encapsulates complexity and provides a clean API for all DVC operations.

```mermaid
graph TB
    Client["Client Code"]
    
    subgraph "Facade"
        Repo["Repo"]
    end
    
    subgraph "Complex Subsystems"
        Index["Index<br/>Stage Collection"]
        Cache["CacheManager<br/>ODB Operations"]
        Cloud["DataCloud<br/>Remote Sync"]
        SCM["SCM<br/>Git Integration"]
        Config["Config<br/>Settings"]
        Lock["Lock<br/>Concurrency"]
    end
    
    Client --> Repo
    Repo --> Index
    Repo --> Cache
    Repo --> Cloud
    Repo --> SCM
    Repo --> Config
    Repo --> Lock
```

**Example Operations:**
- `repo.add(targets)` → Coordinates `Index`, `Stage`, `Output`, `Cache`
- `repo.push(targets)` → Uses `Index.used_objs()`, `DataCloud.push()`
- `repo.reproduce(targets)` → Builds graph via `Index`, executes stages, commits to cache

**Sources:** [dvc/repo/__init__.py:67-100]()

### Strategy Pattern: Pluggable FileSystem

The `FileSystem` abstraction enables DVC to work with multiple storage backends transparently.

```mermaid
classDiagram
    class FileSystem {
        <<interface>>
        +str protocol
        +exists(path)
        +info(path)
        +open(path, mode)
        +get(rpath, lpath)
        +put(lpath, rpath)
    }
    
    class LocalFileSystem {
        +protocol = "local"
    }
    
    class S3FileSystem {
        +protocol = "s3"
    }
    
    class GSFileSystem {
        +protocol = "gs"
    }
    
    class DVCFileSystem {
        +protocol = "dvc"
        +Repo repo
    }
    
    class GitFileSystem {
        +protocol = "local"
        +SCM scm
        +str rev
    }
    
    FileSystem <|-- LocalFileSystem
    FileSystem <|-- S3FileSystem
    FileSystem <|-- GSFileSystem
    FileSystem <|-- DVCFileSystem
    FileSystem <|-- GitFileSystem
    
    Output --> FileSystem
    CacheManager --> FileSystem
```

**Usage in Output:**
```python
# Output determines fs based on path/protocol
fs_cls, fs_config, fs_path = get_cloud_fs(config, url=path)
self.fs = fs_cls(**fs_config)
```

**Sources:** [dvc/output.py:346-370](), [dvc/fs/](/dvc/fs/)

### Locking and Concurrency Control

DVC uses repository-wide locking with automatic state invalidation to ensure consistency.

```mermaid
stateDiagram-v2
    [*] --> Unlocked
    
    Unlocked --> Acquiring: @locked decorator
    Acquiring --> Locked: lock.acquire()
    
    state Locked {
        [*] --> Reset1: _reset()
        Reset1 --> ClearCache: Clear cached properties
        ClearCache --> Execute: Run operation
        Execute --> Reset2: _reset()
        Reset2 --> Release
    }
    
    Locked --> Unlocked: lock.release()
    Unlocked --> [*]
    
    note right of Reset1
        Invalidate cached state:
        - index
        - dvcignore
        - dvcfs
        - config
    end note
```

**Implementation:**
```python
@locked
def add(repo, targets):
    # Automatically wraps with lock_repo()
    pass

def lock_repo(repo):
    repo._lock_depth += 1
    if depth == 0:
        with repo.lock:
            repo._reset()  # Clear cached state
            yield
            repo._reset()  # Prepare for external changes
```

**Reentrant Locking**: `_lock_depth` counter enables nested `@locked` operations without deadlock.

**Sources:** [dvc/repo/__init__.py:37-62](), [dvc/repo/__init__.py:664-675]()

## Repository Initialization Flow

```mermaid
sequenceDiagram
    participant Client
    participant Repo
    participant FS as FileSystem
    participant SCM
    participant Config
    participant Cache
    participant Index
    
    Client->>Repo: __init__(root_dir, fs, rev)
    Repo->>Repo: _get_repo_dirs()
    Repo->>FS: find .dvc directory
    FS-->>Repo: root_dir, dvc_dir
    
    alt rev specified
        Repo->>SCM: SCM(root_dir)
        Repo->>FS: GitFileSystem(scm, rev)
    else no rev
        Repo->>FS: LocalFileSystem()
    end
    
    Repo->>Config: Config(dvc_dir, fs)
    Config-->>Repo: config
    
    Repo->>Cache: CacheManager(repo)
    Cache-->>Repo: cache
    
    Repo->>SCM: SCM(root_dir)
    SCM-->>Repo: scm
    
    Client->>Repo: index (property access)
    Repo->>Index: Index.from_repo(repo)
    Index->>Index: collect_files(repo)
    Index->>Index: from_indexes(idxs)
    Index-->>Repo: index
    Repo-->>Client: repo
```

**Key Initialization Steps:**

1. **Directory Discovery** ([dvc/repo/__init__.py:102-133]()):
   - `find_root()` walks up directory tree looking for `.dvc/`
   - Handles both initialized and uninitialized repos

2. **Filesystem Setup** ([dvc/repo/__init__.py:174-183]()):
   - For `rev`: Creates `GitFileSystem` pointing to specific commit
   - For workspace: Uses `LocalFileSystem`

3. **Component Construction** ([dvc/repo/__init__.py:190-233]()):
   - Config loaded from `.dvc/config`, `.dvc/config.local`, etc.
   - Cache manager initialized with local and legacy ODBs
   - State tracking enabled for `LocalFileSystem` only
   - Lock created for concurrency control

4. **Lazy Properties** ([dvc/repo/__init__.py:243-351]()):
   - `index`, `scm`, `experiments`, etc. loaded on first access
   - Uses `@cached_property` decorator

**Sources:** [dvc/repo/__init__.py:135-239]()

## Exception Hierarchy

DVC uses a custom exception hierarchy rooted at `DvcException`.

```mermaid
graph TB
    DvcException["DvcException<br/>Base exception"]
    
    DvcException --> InvalidArgumentError
    DvcException --> NotDvcRepoError
    DvcException --> OutputDuplicationError
    DvcException --> OutputNotFoundError
    DvcException --> StageNotFoundError
    DvcException --> CyclicGraphError
    DvcException --> CheckoutError
    DvcException --> MergeError
    DvcException --> CacheLinkError
    
    OutputNotFoundError --> NoOutputOrStageError
    
    style DvcException fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Common Exceptions:**
- `NotDvcRepoError`: Raised by `find_root()` when `.dvc/` not found
- `OutputDuplicationError`: Same output specified in multiple stages
- `CyclicGraphError`: Pipeline contains circular dependencies
- `CheckoutError`: Failed to restore files from cache

**Sources:** [dvc/exceptions.py:12-372]()

## Cache State Management

The `_reset()` method invalidates cached state to ensure fresh data after external changes.

```mermaid
graph LR
    subgraph "Cached Properties"
        Index["index"]
        Config["config"]
        DVCFS["dvcfs"]
        DataFS["datafs"]
        DVCIgnore["dvcignore"]
    end
    
    subgraph "_reset() Operations"
        SCMReset["scm._reset()"]
        StateClose["state.close()"]
        DVCFSClose["dvcfs.close()"]
        PopCache["__dict__.pop(keys)"]
    end
    
    Index --> PopCache
    Config --> PopCache
    DVCFS --> DVCFSClose
    DataFS --> PopCache
    DVCIgnore --> PopCache
    
    PopCache --> Fresh["Fresh state on<br/>next access"]
```

**When `_reset()` is Called:**
1. Before executing `@locked` operation
2. After completing `@locked` operation
3. When `fs` property is set (changes filesystem)

**What Gets Reset:**
- `index`: Stage collection must be re-scanned
- `dvcignore`: Ignore patterns may have changed
- `dvcfs`/`datafs`: Filesystem views invalidated
- `config`: Configuration may have been modified

**Sources:** [dvc/repo/__init__.py:664-675]()

## Data Flow Example: `dvc add`

```mermaid
sequenceDiagram
    participant CLI
    participant Repo
    participant Index
    participant Stage
    participant Output
    participant Cache
    
    CLI->>Repo: add(targets)
    Repo->>Repo: lock_repo() + _reset()
    
    loop for each target
        Repo->>Stage: create_stage(repo, path)
        Stage->>Output: Output(stage, path, cache=True)
        Output->>Output: _build(cache, fs_path)
        Output->>Cache: Build in ODB
        Cache-->>Output: meta, hash_info
        Output->>Output: save()
        Output-->>Stage: 
        
        Stage->>Stage: check_graph()
        Stage->>Stage: dump()
        Stage-->>Repo: stage
    end
    
    Repo->>Repo: _reset()
    Repo-->>CLI: stages
```

**Steps:**

1. **Lock Acquisition**: Acquire repo lock, invalidate cache
2. **Stage Creation**: For each target, create `Stage` with `Output`
3. **Build**: `Output._build()` computes hashes, transfers to cache
4. **Save**: `Output.save()` persists hash info, adds to gitignore
5. **Dump**: `Stage.dump()` writes `.dvc` file
6. **Reset**: Invalidate cache for next operation

**Sources:** [dvc/repo/add.py](), [dvc/output.py:682-728](), [dvc/stage/__init__.py:83-102]()

## Configuration Architecture

```mermaid
graph TB
    subgraph "Config Levels"
        System["System<br/>/etc/dvc/config"]
        Global["Global<br/>~/.config/dvc/config"]
        Repo["Repo<br/>.dvc/config"]
        Local["Local<br/>.dvc/config.local"]
    end
    
    subgraph "Config Object"
        ConfigClass["Config<br/>dvc/config.py"]
        Files["files: dict"]
        Read["read(level)"]
        Edit["edit(level)"]
        Validate["validate(data)"]
    end
    
    System --> ConfigClass
    Global --> ConfigClass
    Repo --> ConfigClass
    Local --> ConfigClass
    
    ConfigClass --> Files
    ConfigClass --> Read
    ConfigClass --> Edit
    ConfigClass --> Validate
    
    style Local fill:#f9f9f9,stroke:#333,stroke-width:2px
    
    note1["Priority: Local > Repo > Global > System"]
```

**Config Sections:**
- `core`: Basic settings (analytics, autostaging, etc.)
- `cache`: Cache directory, type (copy/symlink/hardlink/reflink)
- `remote`: Named remote storage configurations
- `state`: State database settings
- `experiments`: Experiment-specific settings

**Sources:** See [Configuration System](#2.4) for detailed documentation

## Summary

DVC's core architecture follows these principles:

1. **Separation of Concerns**: Clear boundaries between layers (UI, Repo, Pipeline, Data, Support)
2. **Facade Pattern**: `Repo` provides unified access to complex subsystems
3. **Strategy Pattern**: Pluggable filesystem abstraction for multiple backends
4. **Lazy Loading**: Expensive computations deferred via `@cached_property`
5. **Concurrency Safety**: Repository-wide locking with automatic state invalidation
6. **Content Addressing**: Outputs and cache objects identified by hash
7. **Graph-Based**: Dependency resolution via DAG

The architecture enables DVC to manage complex ML workflows while maintaining data integrity and supporting diverse storage backends.

**Sources:** [dvc/repo/__init__.py:64-681](), [dvc/repo/index.py:286-716](), [dvc/output.py:281-1149](), [dvc/stage/__init__.py:129-843](), [pyproject.toml:1-317]()

---

# Page: Repository Management

# Repository Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/benchmarks.yaml](.github/workflows/benchmarks.yaml)
- [.github/workflows/build.yaml](.github/workflows/build.yaml)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/plugin_tests.yaml](.github/workflows/plugin_tests.yaml)
- [.github/workflows/tests.yaml](.github/workflows/tests.yaml)
- [CITATION.cff](CITATION.cff)
- [README.rst](README.rst)
- [dvc/commands/init.py](dvc/commands/init.py)
- [dvc/config.py](dvc/config.py)
- [dvc/data_cloud.py](dvc/data_cloud.py)
- [dvc/dependency/repo.py](dvc/dependency/repo.py)
- [dvc/exceptions.py](dvc/exceptions.py)
- [dvc/repo/__init__.py](dvc/repo/__init__.py)
- [dvc/repo/get.py](dvc/repo/get.py)
- [dvc/repo/init.py](dvc/repo/init.py)
- [tests/func/test_external_repo.py](tests/func/test_external_repo.py)
- [tests/func/test_get.py](tests/func/test_get.py)
- [tests/func/test_import.py](tests/func/test_import.py)
- [tests/func/test_remote.py](tests/func/test_remote.py)
- [tests/unit/command/test_status.py](tests/unit/command/test_status.py)

</details>



## Purpose and Scope

This document covers the `Repo` class and the repository lifecycle in DVC. The `Repo` class serves as the central coordinator for all DVC operations, managing configuration, file system access, caching, remote storage, and integration with Git. This includes repository discovery, initialization, configuration management, concurrency control, and cleanup.

For information about the Index and how stages are aggregated, see [Index and Graph System](#2.3). For configuration schema and validation details, see [Configuration System](#2.4). For cache and object database management, see [Cache and Object Database](#3.2).

---

## Repository Structure and Discovery

DVC repositories are identified by a `.dvc` directory in the repository root. The repository structure consists of:

```
project/
├── .dvc/
│   ├── config           # Repository-level configuration
│   ├── config.local     # Local (not tracked) configuration  
│   ├── tmp/             # Temporary files and locks
│   └── cache/           # Local object database (optional)
├── .git/                # Git repository (optional with no_scm)
└── dvc.yaml            # Pipeline definitions
```

**Repository Discovery Algorithm**

```mermaid
flowchart TD
    Start["find_root(root, fs)"] --> CheckDir{"Is root a directory?"}
    CheckDir -->|No| RaiseNotDir["Raise NotDvcRepoError:<br/>directory does not exist"]
    CheckDir -->|Yes| CheckDvcDir{"Does .dvc/<br/>exist in root?"}
    CheckDvcDir -->|Yes| ReturnRoot["Return root_dir"]
    CheckDvcDir -->|No| CheckMount{"Is mount point<br/>(LocalFS only)?"}
    CheckMount -->|Yes| RaiseNotRepo["Raise NotDvcRepoError:<br/>not inside DVC repo"]
    CheckMount -->|No| GetParent["parent = fs.parent(root)"]
    GetParent --> CheckSame{"parent == root?"}
    CheckSame -->|Yes| RaiseNotRepo
    CheckSame -->|No| CheckDvcDir
    
    style Start fill:#e1f5ff
    style ReturnRoot fill:#e1ffe1
    style RaiseNotDir fill:#ffe1e1
    style RaiseNotRepo fill:#ffe1e1
```

The `find_root` class method traverses up the directory tree looking for a `.dvc` directory. On local filesystems, it stops at mount points to avoid searching the entire filesystem.

**Sources:** [dvc/repo/__init__.py:408-435]()

---

## The Repo Class: Central Coordinator

The `Repo` class is the primary interface for all DVC operations. It acts as a facade, coordinating access to various subsystems.

**Class Structure and Key Attributes**

```mermaid
classDiagram
    class Repo {
        +str DVC_DIR = ".dvc"
        +str root_dir
        +str? dvc_dir
        +FileSystem fs
        +Config config
        +Index index
        +SCM scm
        +CacheManager cache
        +DataCloud cloud
        +StateBase state
        +LockBase lock
        +Experiments experiments
        +Metrics metrics
        +Plots plots
        +Params params
        +int _lock_depth
        +find_root(root, fs)
        +find_dvc_dir(root, fs)
        +init(root_dir, no_scm, force, subdir)
        +open(url, *args, **kwargs)
        +close()
        +_reset()
    }
    
    Repo --> Config : manages
    Repo --> Index : aggregates
    Repo --> CacheManager : stores objects
    Repo --> DataCloud : syncs remotes
    Repo --> Experiments : tracks
```

The `Repo` class imports operations as methods, making them available through the repo instance:

**Sources:** [dvc/repo/__init__.py:64-101]()

---

## Repository Initialization

### Init Process

The `init()` function creates a new DVC repository by setting up the `.dvc` directory structure and configuration files.

```mermaid
flowchart TD
    Start["init(root_dir, no_scm, force, subdir)"] --> ValidateArgs{"no_scm AND subdir?"}
    ValidateArgs -->|Yes| RaiseInvalid["Raise InvalidArgumentError"]
    ValidateArgs -->|No| InitSCM["scm = SCM(root_dir,<br/>search_parent=subdir,<br/>no_scm=no_scm)"]
    InitSCM --> SCMError{"SCMError?"}
    SCMError -->|Yes| RaiseInit["Raise InitError:<br/>not tracked by SCM"]
    SCMError -->|No| CheckIgnored{"Is .dvc ignored<br/>by SCM?"}
    CheckIgnored -->|Yes| RaiseInit2["Raise InitError:<br/>.dvc is ignored"]
    CheckIgnored -->|No| CheckExists{"Does .dvc<br/>exist?"}
    CheckExists -->|Yes| CheckForce{"force flag?"}
    CheckForce -->|No| RaiseExists["Raise InitError:<br/>use -f to force"]
    CheckForce -->|Yes| Remove["remove(.dvc)"]
    CheckExists -->|No| CreateDir["makedirs(.dvc)"]
    Remove --> CreateDir
    CreateDir --> InitConfig["Config.init(dvc_dir)"]
    InitConfig --> SetNoSCM{"no_scm?"}
    SetNoSCM -->|Yes| WriteNoSCM["config['core']['no_scm'] = True"]
    SetNoSCM -->|No| InitIgnore["init_dvcignore(root_dir)"]
    WriteNoSCM --> InitIgnore
    InitIgnore --> CreateRepo["repo = Repo(root_dir)"]
    CreateRepo --> CleanSiteCache["Remove site_cache_dir<br/>if exists"]
    CleanSiteCache --> TrackFiles["Track config and<br/>.dvcignore in SCM"]
    TrackFiles --> ReturnRepo["Return repo"]
    
    style Start fill:#e1f5ff
    style ReturnRepo fill:#e1ffe1
    style RaiseInvalid fill:#ffe1e1
    style RaiseInit fill:#ffe1e1
    style RaiseInit2 fill:#ffe1e1
    style RaiseExists fill:#ffe1e1
```

**Sources:** [dvc/repo/init.py:15-96]()

### Repo Constructor

The `Repo.__init__` method handles both initialized and uninitialized repositories. It accepts various parameters for different use cases:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `root_dir` | `str` | Root directory of the repository |
| `fs` | `FileSystem` | Filesystem to use (defaults to local) |
| `rev` | `str` | Git revision to checkout (creates GitFileSystem) |
| `subrepos` | `bool` | Whether to traverse subrepos in DVCFileSystem |
| `uninitialized` | `bool` | Allow opening non-DVC directories |
| `config` | `dict` | Override configuration |
| `url` | `str` | URL of external repository |
| `scm` | `Git/NoSCM` | Pre-initialized SCM instance |
| `remote` | `str` | Remote name to use |
| `remote_config` | `dict` | Remote configuration override |

**Special Initialization Modes:**

1. **GitFileSystem Mode** (when `rev` is specified): Creates a `GitFileSystem` for historical repository states
2. **Uninitialized Mode**: Allows opening directories without `.dvc` for operations like `dvc get`
3. **Remote Repository Mode**: Used when opening external repositories via URL

**Sources:** [dvc/repo/__init__.py:135-238]()

---

## Configuration Management

Configuration in DVC follows a hierarchical, multi-level structure similar to Git:

```mermaid
flowchart LR
    System["System Level<br/>/etc/dvc/config"] --> Global["Global Level<br/>~/.config/dvc/config"]
    Global --> Repo["Repo Level<br/>.dvc/config<br/>(tracked)"]
    Repo --> Local["Local Level<br/>.dvc/config.local<br/>(not tracked)"]
    
    Local --> Merged["Merged Config<br/>(later levels<br/>override earlier)"]
    
    style Merged fill:#e1f5ff
```

**Configuration Levels:**

| Level | Location | Tracked | Purpose |
|-------|----------|---------|---------|
| `system` | Platform-specific system directory | N/A | System-wide defaults |
| `global` | `~/.config/dvc/config` | N/A | User-specific settings |
| `repo` | `.dvc/config` | Yes | Repository configuration |
| `local` | `.dvc/config.local` | No | Local overrides (credentials, paths) |

The `Config` class provides methods for reading and editing configuration at specific levels:

```python
# Reading merged configuration
config = repo.config
remote_url = config["remote"]["myremote"]["url"]

# Editing a specific level
with repo.config.edit(level="local") as conf:
    conf["remote"]["myremote"]["password"] = "secret"
```

**Configuration Loading:**

The `Config` class lazily loads and merges configuration from all levels. When `Repo.config` is accessed, it:
1. Loads each level's config file
2. Merges them in order (system → global → repo → local)
3. Resolves relative paths based on the config file's location
4. Validates the merged configuration against the schema

**Sources:** [dvc/repo/__init__.py:243-254](), [dvc/config.py:71-119](), [dvc/config.py:359-372]()

---

## Repository Lifecycle

### Opening Repositories

The `Repo.open()` static method provides a unified interface for opening local and external repositories:

```mermaid
flowchart TD
    Start["Repo.open(url, rev, subrepos, ...)"] --> CheckURL{"Is url None<br/>or local path?"}
    CheckURL -->|Yes| OpenLocal["Open local repository<br/>Repo(url, ...)"]
    CheckURL -->|No| CheckRev{"Is rev specified?"}
    CheckRev -->|Yes| ExternalRev["_external_repo(url, rev)<br/>context manager"]
    CheckRev -->|No| CheckSubrepos{"subrepos = True?"}
    CheckSubrepos -->|Yes| CloneFull["Clone full repo<br/>cached in site_cache"]
    CheckSubrepos -->|No| CloneShallow["Clone with shallow_branch<br/>cached in site_cache"]
    
    CloneFull --> ReturnExternal["Return external Repo"]
    CloneShallow --> ReturnExternal
    ExternalRev --> ReturnExternal
    
    OpenLocal --> ReturnLocal["Return local Repo"]
    
    style Start fill:#e1f5ff
    style ReturnLocal fill:#e1ffe1
    style ReturnExternal fill:#e1ffe1
```

**External Repository Caching:**

When opening external repositories, DVC maintains a clone cache to avoid repeated network operations. The cache key is based on:
- Repository URL
- User identity
- DVC version
- Birth time (to invalidate old caches)

**Sources:** [dvc/repo/__init__.py:302-306](), [tests/func/test_external_repo.py:13-31]()

### Cached Properties

The `Repo` class uses `@cached_property` extensively to lazily initialize subsystems:

| Property | Type | Purpose |
|----------|------|---------|
| `config` | `Config` | Multi-level configuration |
| `local_dvc_dir` | `str` | Local .dvc directory (for GitFileSystem) |
| `tmp_dir` | `str` | Temporary directory path |
| `index` | `Index` | Repository view with stages/outputs |
| `scm` | `Git/NoSCM` | Source control management |
| `scm_context` | `SCMContext` | SCM operations wrapper |
| `dvcignore` | `DvcIgnoreFilter` | Ignore pattern matcher |
| `experiments` | `Experiments` | Experiment management |
| `dvcfs` | `DVCFileSystem` | DVC-aware filesystem |
| `datafs` | `DataFileSystem` | Data index filesystem |
| `site_cache_dir` | `str` | Per-repo cache directory |

These properties are computed once and cached until `_reset()` is called.

**Sources:** [dvc/repo/__init__.py:243-332](), [dvc/repo/__init__.py:577-654]()

### Cleanup and Reset

```mermaid
sequenceDiagram
    participant User
    participant Repo
    participant SCM
    participant State
    participant DVCFileSystem
    participant DataIndex
    
    User->>Repo: close()
    Repo->>SCM: close()
    Repo->>State: close()
    Repo->>DVCFileSystem: close() (if initialized)
    Repo->>DataIndex: close() (if initialized)
    
    Note over User,DataIndex: Separate _reset() for cache invalidation
    
    User->>Repo: _reset()
    Repo->>SCM: _reset()
    Repo->>State: close()
    Repo->>DVCFileSystem: close() (if initialized)
    Repo-->>Repo: Pop cached properties:<br/>index, dvcignore, dvcfs,<br/>datafs, config
```

The `_reset()` method invalidates cached properties without closing the repository. This is called:
- Before and after locked operations (to ensure fresh state)
- When the filesystem changes
- When external changes are detected

**Sources:** [dvc/repo/__init__.py:656-681]()

---

## Concurrency Control

DVC uses a file-based locking mechanism with automatic cache invalidation to ensure consistency during concurrent operations.

### Locking Mechanism

```mermaid
sequenceDiagram
    participant Operation
    participant locked_decorator as "@locked decorator"
    participant lock_repo
    participant Repo
    participant FileLock
    
    Operation->>locked_decorator: Call locked function
    locked_decorator->>lock_repo: Context manager
    lock_repo->>Repo: _lock_depth += 1
    
    alt _lock_depth > 1 (reentrant)
        lock_repo->>Operation: Execute (no lock)
    else _lock_depth == 1 (first entry)
        lock_repo->>FileLock: acquire()
        FileLock-->>lock_repo: Lock acquired
        lock_repo->>Repo: _reset() (clear cache)
        lock_repo->>Operation: Execute
        Operation-->>lock_repo: Complete
        lock_repo->>Repo: _reset() (prepare for external changes)
        lock_repo->>FileLock: release()
    end
    
    lock_repo->>Repo: _lock_depth -= 1
```

**Lock Implementation:**

- Lock file location: `.dvc/tmp/lock`
- Uses `make_lock()` which creates platform-appropriate lock types
- Configurable via `core.hardlink_lock` config option
- `_lock_depth` counter enables reentrant locking for nested operations

**Cache Invalidation Pattern:**

1. **Before operation:** `_reset()` clears cached properties to ensure fresh state
2. **Execute:** Perform the operation under lock
3. **After operation:** `_reset()` again to prepare for external changes

This pattern ensures that:
- No stale cached data is used during operations
- State is refreshed after the lock is released
- Other processes can observe changes immediately

**Sources:** [dvc/repo/__init__.py:37-62]()

### Locked Operations

The `@locked` decorator is applied to operations that modify repository state:

```python
@locked
def add(repo, targets, **kwargs):
    # Operation executes under lock
    ...

@locked  
def checkout(repo, **kwargs):
    # Operation executes under lock
    ...
```

Operations imported in the `Repo` class are automatically protected when they need locking.

**Sources:** [dvc/repo/__init__.py:55-61](), [dvc/repo/__init__.py:67-91]()

---

## Opening External Repositories

DVC supports working with external repositories through URLs, which is used by operations like `dvc import`, `dvc get`, and `dvc update`.

### External Repository Flow

```mermaid
flowchart TD
    Start["User calls dvc import/get"] --> Open["Repo.open(url, rev)"]
    Open --> CheckCache{"URL in<br/>CLONES cache?"}
    CheckCache -->|Yes| CheckRev{"Rev changed?"}
    CheckRev -->|No| Reuse["Reuse cached repo"]
    CheckRev -->|Yes| Fetch["git fetch"]
    CheckCache -->|No| Clone["Git.clone(url,<br/>shallow_branch=rev)"]
    Clone --> Store["Store in CLONES cache"]
    Store --> CreateRepo["Create Repo instance<br/>with GitFileSystem"]
    Fetch --> CreateRepo
    Reuse --> CreateRepo
    CreateRepo --> ConfigureCache["Configure to use<br/>local cache dir"]
    ConfigureCache --> Return["Return Repo instance"]
    
    style Start fill:#e1f5ff
    style Return fill:#e1ffe1
```

**Clone Caching:**

External repository clones are cached in the site cache directory to avoid repeated network operations. The cache is keyed by URL and invalidated when:
- The URL changes
- The source repository has new commits (detected on subsequent opens)

**Cache Configuration Override:**

When opening external repositories, DVC configures them to use the local repository's cache instead of their own. This avoids re-downloading data that already exists locally:

```python
# From RepoDependency._make_fs
config["cache"] = self.repo.config["cache"]  
config["cache"]["dir"] = self.repo.cache.local_cache_dir
```

This is particularly useful for chained imports where data flows through multiple repositories.

**Sources:** [dvc/dependency/repo.py:129-164](), [tests/func/test_external_repo.py:47-68](), [tests/func/test_import.py:598-628]()

---

## Repository Properties and Subsystems

### Key Directories

```mermaid
graph TD
    Root["Root Directory<br/>(root_dir)"] --> DVC[".dvc Directory<br/>(dvc_dir)"]
    Root --> Workspace["Workspace Files"]
    
    DVC --> Config["config files"]
    DVC --> TmpDir["tmp/<br/>(tmp_dir)"]
    DVC --> CacheDir["cache/<br/>(optional)"]
    
    System["System Directory"] --> SiteCache["site_cache_dir"]
    SiteCache --> RepoCache["repo/&lt;token&gt;/<br/>Per-repo cache"]
    RepoCache --> IndexDB["index/data/db.db<br/>(data_index)"]
    RepoCache --> StateDB["state files"]
    
    style Root fill:#e1f5ff
    style DVC fill:#fff4e1
    style SiteCache fill:#e1ffe1
```

**Directory Resolution:**

| Property | Purpose | Location |
|----------|---------|----------|
| `root_dir` | Repository root | User-specified or discovered |
| `dvc_dir` | DVC configuration directory | `{root_dir}/.dvc` |
| `local_dvc_dir` | Local .dvc (for GitFileSystem) | Physical `.dvc` on disk |
| `tmp_dir` | Temporary files and locks | `{local_dvc_dir}/tmp` |
| `site_cache_dir` | Per-repository cache | `~/.cache/dvc/repo/{token}` |

The `site_cache_dir` token is computed from:
- Root directory path
- Subdirectory (for subrepos)
- Birth time (filesystem creation time)
- Username
- DVC major version
- Salt (for cache busting)

**Sources:** [dvc/repo/__init__.py:257-286](), [dvc/repo/__init__.py:609-654]()

### Filesystem Abstraction

The `Repo.fs` property provides the underlying filesystem interface:

| Mode | FileSystem Type | Use Case |
|------|----------------|----------|
| Local | `LocalFileSystem` | Normal operations on local repos |
| Git revision | `GitFileSystem` | Historical state access (`rev` parameter) |
| Custom | User-provided | External repos, testing, special cases |

When `fs` is set, `_reset()` is called to invalidate cached state based on the previous filesystem.

**Sources:** [dvc/repo/__init__.py:353-362]()

### Data Index

The data index provides fast lookup of DVC-tracked files and their metadata:

```python
# Access data index
index = repo.data_index  # SQLite database

# Get entry for a specific file
index, entry = repo.get_data_index_entry(path, workspace="repo")
```

The data index is:
- Stored in `{site_cache_dir}/index/data/db.db`
- Implemented as a SQLite database
- Lazily opened on first access
- Shared across operations for performance

**Sources:** [dvc/repo/__init__.py:364-403]()

---

## Integration with Git

### SCM Context

The `scm_context` provides a convenient interface for Git operations with DVC conventions:

```python
with repo.scm_context(autostage=True) as context:
    context.track_file(files)  # Add to .gitignore
    context.ignore(file)        # Add to .dvcignore
```

During initialization, this is used to track DVC configuration files in Git:

```python
with proj.scm_context(autostage=True) as context:
    files = [config.files["repo"], dvcignore]
    proj.scm_context.track_file(files)
```

**Sources:** [dvc/repo/__init__.py:325-329](), [dvc/repo/init.py:86-91]()

### NoSCM Mode

DVC can operate without Git using the `no_scm` configuration:

```python
# Initialize without SCM
Repo.init(root_dir, no_scm=True)

# Configuration
config["core"]["no_scm"] = True
```

In this mode:
- No Git integration
- No automatic tracking of .dvc files
- Manual file management required

**Sources:** [dvc/repo/init.py:70-72](), [dvc/repo/__init__.py:315-323]()

---

## Error Handling

DVC defines several repository-specific exceptions:

| Exception | Raised When | Typical Cause |
|-----------|-------------|---------------|
| `NotDvcRepoError` | `.dvc` directory not found | Outside DVC repository |
| `InitError` | Initialization fails | Already initialized, .dvc ignored |
| `OutputNotFoundError` | Output path not found | Invalid target specification |
| `RevCollectionError` | Failed to collect revision | Git checkout failed, missing rev |

**Example Usage:**

```python
try:
    repo = Repo.find_root(root)
except NotDvcRepoError:
    # Handle: not in a DVC repository
    pass
```

**Sources:** [dvc/exceptions.py:143-145](), [dvc/exceptions.py:170-171](), [dvc/exceptions.py:62-76](), [dvc/exceptions.py:362-371]()

---

# Page: Stage and Output System

# Stage and Output System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [dvc/output.py](dvc/output.py)
- [dvc/repo/index.py](dvc/repo/index.py)
- [dvc/repo/reproduce.py](dvc/repo/reproduce.py)
- [dvc/repo/run.py](dvc/repo/run.py)
- [dvc/repo/stage.py](dvc/repo/stage.py)
- [dvc/stage/__init__.py](dvc/stage/__init__.py)
- [dvc/stage/run.py](dvc/stage/run.py)
- [pyproject.toml](pyproject.toml)
- [tests/func/test_commit.py](tests/func/test_commit.py)
- [tests/func/test_lockfile.py](tests/func/test_lockfile.py)
- [tests/func/test_repo_index.py](tests/func/test_repo_index.py)
- [tests/func/test_stage.py](tests/func/test_stage.py)
- [tests/func/test_stage_load.py](tests/func/test_stage_load.py)
- [tests/unit/repo/test_repo.py](tests/unit/repo/test_repo.py)
- [tests/unit/repo/test_reproduce.py](tests/unit/repo/test_reproduce.py)
- [tests/unit/stage/test_run.py](tests/unit/stage/test_run.py)

</details>



## Purpose and Scope

The Stage and Output System defines the core abstractions for representing pipeline building blocks in DVC. A **Stage** encapsulates a computational step with its inputs (dependencies) and outputs, while an **Output** represents a versioned data artifact. This system provides the foundation for DVC's pipeline execution, data tracking, and reproducibility features.

For information about how stages are organized and managed at the repository level, see [Repository Management](#2.1). For details on how stages are collected into dependency graphs, see [Index and Graph System](#2.3). For practical usage of stages in pipeline operations, see [Running and Reproducing Pipelines](#4.3).

---

## Core Class Architecture

```mermaid
classDiagram
    class Stage {
        +Repo repo
        +str path
        +str cmd
        +str wdir
        +list~Output~ outs
        +list~Dependency~ deps
        +str md5
        +bool frozen
        +bool always_changed
        +str desc
        +dict meta
        +save()
        +run()
        +reproduce()
        +commit()
        +checkout()
        +changed()
        +dumpd()
    }
    
    class PipelineStage {
        +str name
    }
    
    class Output {
        +Stage stage
        +str def_path
        +str fs_path
        +FileSystem fs
        +HashInfo hash_info
        +Meta meta
        +bool use_cache
        +bool metric
        +bool plot
        +bool persist
        +bool can_push
        +Annotation annot
        +save()
        +commit()
        +checkout()
        +get_hash()
        +changed()
        +dumpd()
    }
    
    class Dependency {
        +bool IS_DEPENDENCY
        +changed()
        +download()
        +status()
    }
    
    Stage "1" --> "*" Output : outs
    Stage "1" --> "*" Dependency : deps
    PipelineStage --|> Stage
    Output <|-- Dependency
```

Sources: [dvc/stage/__init__.py:129-165](), [dvc/output.py:281-310]()

---

## Stage Class

The `Stage` class represents a unit of computation in a DVC pipeline. Stages can be either standalone (`.dvc` files) or part of a multi-stage pipeline (`dvc.yaml` files).

### Stage Properties

| Property | Type | Description |
|----------|------|-------------|
| `repo` | `Repo` | Reference to parent repository |
| `path` | `str` | Absolute path to the DVC file |
| `cmd` | `str` or `list[str]` | Command(s) to execute |
| `wdir` | `str` | Working directory for execution |
| `outs` | `list[Output]` | Stage outputs |
| `deps` | `list[Dependency]` | Stage dependencies |
| `md5` | `str` | Stage checksum for change detection |
| `frozen` | `bool` | Whether stage is locked from execution |
| `always_changed` | `bool` | Force re-execution on every reproduce |
| `desc` | `str` | Optional stage description |
| `meta` | `dict` | Arbitrary metadata |

Sources: [dvc/stage/__init__.py:130-165]()

### Stage Types

```mermaid
graph TB
    Stage["Stage<br/>(base class)"]
    PipelineStage["PipelineStage<br/>(dvc.yaml)"]
    DataSource["Data Source<br/>(no cmd)"]
    ImportStage["Import Stage<br/>(1 dep, 1 out)"]
    CallbackStage["Callback Stage<br/>(no deps, no outs)"]
    
    Stage --> PipelineStage
    Stage --> DataSource
    DataSource --> ImportStage
    PipelineStage --> CallbackStage
    
    PipelineStage -.->|"has name property"| Name["stage.name"]
    DataSource -.->|"is_data_source = True"| Add["Created by dvc add"]
    ImportStage -.->|"is_import = True"| Import["Created by dvc import"]
    CallbackStage -.->|"is_callback = True"| Always["Always runs"]
```

Sources: [dvc/stage/__init__.py:238-249](), [dvc/stage/__init__.py:252-290]()

### Stage Lifecycle Methods

| Method | Purpose | Key Behavior |
|--------|---------|--------------|
| `save()` | Persist stage state | Saves deps, outs, computes MD5, updates run cache |
| `run()` | Execute stage | Runs command, saves outputs, commits to cache |
| `reproduce()` | Conditionally re-execute | Only runs if changed or forced |
| `commit()` | Move outputs to cache | Transfers workspace files to content-addressed cache |
| `checkout()` | Restore outputs | Links cached files back to workspace |
| `changed()` | Detect modifications | Checks stage MD5, deps, and outs for changes |

Sources: [dvc/stage/__init__.py:492-525](), [dvc/stage/__init__.py:586-624](), [dvc/stage/__init__.py:420-452]()

---

## Output Class

The `Output` class represents a versioned data artifact produced by a stage. Outputs can be files or directories, cached or uncached, and may have special types (metrics, plots).

### Output Properties and Types

| Property | Type | Description |
|----------|------|-------------|
| `stage` | `Stage` | Parent stage reference |
| `def_path` | `str` | Path as defined in DVC file |
| `fs_path` | `str` | Resolved absolute filesystem path |
| `fs` | `FileSystem` | Filesystem abstraction (local or remote) |
| `hash_info` | `HashInfo` | Content hash (MD5, etag, etc.) |
| `meta` | `Meta` | File metadata (size, isdir, version_id, etc.) |
| `use_cache` | `bool` | Whether to cache this output |
| `metric` | `bool` or `dict` | Metrics configuration |
| `plot` | `bool` or `dict` | Plot configuration |
| `persist` | `bool` | Keep output after stage re-execution |
| `can_push` | `bool` | Allow pushing to remote |
| `annot` | `Annotation` | Description, type, labels, meta |

Sources: [dvc/output.py:310-406]()

### Output Initialization Flow

```mermaid
flowchart TD
    Init["Output.__init__()"]
    ParsePath["_parse_path()<br/>Resolve absolute path"]
    GetFS["get_cloud_fs()<br/>Get filesystem instance"]
    ComputeHash["_compute_hash_info_from_meta()<br/>Extract hash from metadata"]
    ComputeFiles["_compute_meta_hash_info_from_files()<br/>Build tree from files list"]
    ValidatePath["_validate_output_path()<br/>Check path validity"]
    
    Init --> GetFS
    GetFS --> ValidatePath
    ValidatePath --> ParsePath
    ParsePath --> ComputeHash
    ComputeHash --> ComputeFiles
    
    GetFS -.->|"returns"| FSResult["fs: FileSystem<br/>fs_config: dict<br/>fs_path: str"]
    ComputeHash -.->|"sets"| HashResult["hash_name: str<br/>hash_info: HashInfo"]
    ComputeFiles -.->|"if files"| TreeResult["hash_info: tree.hash_info<br/>meta.isdir: True"]
```

Sources: [dvc/output.py:310-441]()

### Output Operations

```mermaid
flowchart LR
    subgraph "Save"
        S1["Check exists()"]
        S2["Build hash tree"]
        S3["Transfer to cache"]
        S4["Update hash_info"]
        S1 --> S2 --> S3 --> S4
    end
    
    subgraph "Commit"
        C1["Build workspace tree"]
        C2["Transfer to cache"]
        C3["Checkout/relink"]
        C1 --> C2 --> C3
    end
    
    subgraph "Checkout"
        K1["Get cached object"]
        K2["Link to workspace"]
        K3["Set permissions"]
        K1 --> K2 --> K3
    end
    
    subgraph "Changed Detection"
        D1["Compare hash_info"]
        D2["Check cache"]
        D3["Check version_id"]
        D1 --> D2 --> D3
    end
```

Sources: [dvc/output.py:682-728](), [dvc/output.py:752-820](), [dvc/output.py:939-986](), [dvc/output.py:599-642]()

---

## Dependency Class

Dependencies are specialized outputs that serve as inputs to stages. The `Dependency` class inherits from `Output` but sets `IS_DEPENDENCY = True` to modify behavior.

### Dependency Variants

| Dependency Type | Location | Purpose |
|----------------|----------|---------|
| Regular | Local filesystem | File or directory dependencies |
| `ParamsDependency` | YAML/JSON/TOML files | Parameter tracking |
| `RepoDependency` | External DVC repos | Import from other repositories |
| `DbDependency` | Database connections | Import from databases |
| `DatasetDependency` | Dataset registries | Import from dataset catalogs |

Sources: [dvc/output.py:282](), [dvc/stage/__init__.py:197-200]()

---

## Stage and Output Serialization

### DVC File Format

Stages and outputs are persisted in YAML files. Single-stage files (`.dvc`) contain one stage, while pipeline files (`dvc.yaml`) contain multiple named stages.

**Single-Stage File Format (`.dvc`):**

```yaml
outs:
- path: data.csv
  md5: d8e8fca2dc0f896fd7cb4cb0031ba249
  size: 1024
  hash: md5
desc: Training dataset
meta:
  creator: pipeline
```

**Pipeline File Format (`dvc.yaml`):**

```yaml
stages:
  preprocess:
    cmd: python preprocess.py
    deps:
    - data.csv
    params:
    - params.yaml:
        learning_rate
    outs:
    - features.csv
```

Sources: [dvc/stage/__init__.py:480-481](), [dvc/output.py:822-891]()

### Output Serialization Process

```mermaid
flowchart TD
    Dumpd["Output.dumpd()"]
    WithFiles{"with_files?"}
    SerializeTree["_serialize_tree_obj_to_files()"]
    SerializeHash["_serialize_hi_to_dict()"]
    SplitCloud["split_file_meta_from_cloud()"]
    AddAnnot["Add annotations"]
    AddFlags["Add cache, persist, push flags"]
    
    Dumpd --> WithFiles
    WithFiles -->|"Yes"| SerializeTree
    WithFiles -->|"No"| SerializeHash
    SerializeTree --> SplitCloud
    SerializeHash --> SplitCloud
    SplitCloud --> AddAnnot
    AddAnnot --> AddFlags
    
    SerializeHash -.->|"output"| HashDict["md5: value or<br/>etag: value"]
    SplitCloud -.->|"moves remote meta"| CloudDict["cloud:<br/>  remote_name:<br/>    etag: value<br/>    version_id: value"]
```

Sources: [dvc/output.py:822-891](), [dvc/output.py:220-241](), [dvc/output.py:200-218]()

---

## Stage Creation and Loading

### Stage Creation

Stage creation involves multiple validation steps and graph checks to ensure pipeline consistency.

```mermaid
flowchart TD
    CreateStage["create_stage()"]
    CheckPath["check_dvcfile_path()<br/>check_stage_path()"]
    LoadsFrom["loads_from()<br/>Parse stage data"]
    FillOutputs["fill_stage_outputs()<br/>Create Output objects"]
    CheckExternals["check_no_externals()<br/>Validate external outputs"]
    FillDeps["fill_stage_dependencies()<br/>Create Dependency objects"]
    CheckCircular["check_circular_dependency()<br/>Detect cycles"]
    CheckDups["check_duplicated_arguments()<br/>Validate uniqueness"]
    
    CreateStage --> CheckPath
    CheckPath --> LoadsFrom
    LoadsFrom --> FillOutputs
    FillOutputs --> CheckExternals
    CheckExternals --> FillDeps
    FillDeps --> CheckCircular
    CheckCircular --> CheckDups
```

Sources: [dvc/stage/__init__.py:83-102](), [dvc/stage/utils.py]()(referenced but not provided)

### Stage Loading from Files

```mermaid
flowchart TD
    LoadFile["load_file(repo, path)"]
    IsSingle{"is .dvc file?"}
    SingleLoader["SingleStageFile.stage"]
    ProjectFile["ProjectFile.stages"]
    IsGroup{"is foreach/matrix?"}
    ExpandGroup["Expand generated stages"]
    ReturnStages["Return stage list"]
    
    LoadFile --> IsSingle
    IsSingle -->|"Yes"| SingleLoader
    IsSingle -->|"No"| ProjectFile
    SingleLoader --> ReturnStages
    ProjectFile --> IsGroup
    IsGroup -->|"Yes"| ExpandGroup
    IsGroup -->|"No"| ReturnStages
    ExpandGroup --> ReturnStages
```

Sources: [dvc/repo/stage.py:253-284](), [dvc/dvcfile.py]()(referenced but not provided)

---

## Change Detection and Hashing

### Stage MD5 Computation

The stage MD5 is computed from stage properties excluding certain fields:

```mermaid
flowchart LR
    ComputeMD5["compute_md5()"]
    GetDump["stage.dumpd()"]
    ExcludeFields["Exclude:<br/>- md5<br/>- annotations<br/>- meta, desc"]
    HashDict["dict_md5(cleaned)"]
    ReturnMD5["Return MD5 string"]
    
    ComputeMD5 --> GetDump
    GetDump --> ExcludeFields
    ExcludeFields --> HashDict
    HashDict --> ReturnMD5
```

Sources: [dvc/stage/__init__.py:483-490](), [dvc/stage/utils.py:compute_md5]()(referenced)

### Output Change Detection

```mermaid
flowchart TD
    Changed["Output.changed()"]
    CheckExists["exists?"]
    CheckChecksum["changed_checksum()<br/>Compare hash_info"]
    CheckCache["changed_cache()<br/>Verify in cache"]
    CheckMeta["changed_meta()<br/>Check version_id"]
    
    Changed --> CheckExists
    CheckExists -->|"No"| ReturnDeleted["Return 'deleted'"]
    CheckExists -->|"Yes"| CheckChecksum
    CheckChecksum -->|"Changed"| ReturnModified["Return 'modified'"]
    CheckChecksum -->|"Same"| CheckCache
    CheckCache -->|"Not in cache"| ReturnNotCached["Return 'not in cache'"]
    CheckCache -->|"In cache"| CheckMeta
    CheckMeta -->|"Changed"| ReturnModified
    CheckMeta -->|"Same"| ReturnUnchanged["Return {}"]
```

Sources: [dvc/output.py:599-642](), [dvc/output.py:616-619]()

---

## Key Data Structures

### HashInfo

Stores content hash information with algorithm name and value:

```python
HashInfo(name="md5", value="d8e8fca2dc0f896fd7cb4cb0031ba249")
HashInfo(name="md5-dos2unix", value="...")  # Legacy 2.x format
HashInfo(name="etag", value="...")  # S3/cloud checksums
```

Sources: [dvc/output.py:407-423]()

### Meta

Contains file metadata:

| Field | Type | Description |
|-------|------|-------------|
| `size` | `int` | File size in bytes |
| `nfiles` | `int` | Number of files (for directories) |
| `isdir` | `bool` | Whether path is a directory |
| `isexec` | `bool` | Whether file is executable |
| `version_id` | `str` | Cloud storage version identifier |
| `remote` | `str` | Remote name for cloud metadata |

Sources: [dvc/output.py:334-336](), [dvc_data.hashfile.meta.Meta]()(from dvc-data)

### Annotation

Stores human-readable metadata:

```python
Annotation(
    desc="Training dataset",
    type="dataset", 
    labels=["ml", "training"],
    meta={"source": "kaggle"}
)
```

Sources: [dvc/output.py:330-332](), [dvc/annotations.py]()(referenced)

---

## Integration with Cache and Remote

### Output-to-Cache Flow

```mermaid
flowchart TD
    WorkspaceFile["Workspace File"]
    Build["build(odb, fs_path, fs, hash_name)"]
    StagingODB["Staging ODB<br/>(temp location)"]
    Transfer["otransfer(staging, cache)"]
    CacheODB["Cache ODB<br/>(.dvc/cache)"]
    
    WorkspaceFile --> Build
    Build --> StagingODB
    StagingODB --> Transfer
    Transfer --> CacheODB
    
    Build -.->|"computes"| HashInfo["HashInfo"]
    Build -.->|"generates"| TreeObj["Tree object<br/>(for directories)"]
```

Sources: [dvc/output.py:538-565](), [dvc/output.py:752-820]()

### Cache Properties

Outputs determine their cache based on hash algorithm:

```python
@property
def cache(self):
    from dvc.cachemgr import LEGACY_HASH_NAMES
    assert self.is_in_repo
    assert self.repo
    odb_name = "legacy" if self.hash_name in LEGACY_HASH_NAMES else "repo"
    return getattr(self.repo.cache, odb_name)
```

Sources: [dvc/output.py:511-517]()

---

## Stage Parameters and Types

### Parameter Dependencies

`ParamsDependency` objects track parameters from structured files:

```yaml
params:
  - params.yaml:
      learning_rate
      batch_size
  - config.json:
      model.layers
```

Sources: [dvc/stage/__init__.py:197-200]()

### Stage Property Queries

```python
stage.is_data_source      # True for dvc add stages
stage.is_import           # True for dvc import stages  
stage.is_repo_import      # True for dvc import from DVC repos
stage.is_partial_import   # True for import --no-download
stage.is_callback         # True for stages with no deps/outs
stage.is_versioned_import # True for version-aware imports
```

Sources: [dvc/stage/__init__.py:238-290]()

---

## Stage Execution Pipeline

The complete flow from stage creation to output checkout:

```mermaid
flowchart TD
    Create["Create Stage"]
    CheckChanged["stage.changed()"]
    RemoveOuts["stage.remove_outs()"]
    RunCmd["run_stage()<br/>Execute command"]
    SaveDeps["stage.save_deps()"]
    SaveOuts["stage.save_outs()"]
    ComputeMD5["stage.compute_md5()"]
    SaveRunCache["stage_cache.save()"]
    Commit["stage.commit()"]
    Dump["stage.dump()"]
    
    Create --> CheckChanged
    CheckChanged -->|"Changed or Force"| RemoveOuts
    CheckChanged -->|"Not changed"| Skip["Skip execution"]
    RemoveOuts --> RunCmd
    RunCmd --> SaveDeps
    SaveDeps --> SaveOuts
    SaveOuts --> ComputeMD5
    ComputeMD5 --> SaveRunCache
    SaveRunCache --> Commit
    Commit --> Dump
```

Sources: [dvc/stage/__init__.py:586-624](), [dvc/stage/run.py:166-183]()

---

## Summary

The Stage and Output System provides:

1. **Stage abstraction** - Encapsulates commands, dependencies, and outputs as pipeline units
2. **Output tracking** - Versioned data artifacts with content-addressable storage
3. **Dependency management** - Input tracking with specialized types (files, params, external sources)
4. **Change detection** - Hash-based comparison for reproducibility
5. **Serialization** - YAML-based persistence for version control
6. **Cache integration** - Content-addressed storage with remote sync capabilities

This system forms the foundation for DVC's pipeline operations ([4.3](#4.3)), experiment tracking ([5](#5)), and data versioning capabilities ([3](#3)).

---

# Page: Index and Graph System

# Index and Graph System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [dvc/output.py](dvc/output.py)
- [dvc/repo/index.py](dvc/repo/index.py)
- [dvc/stage/__init__.py](dvc/stage/__init__.py)
- [pyproject.toml](pyproject.toml)
- [tests/func/test_repo_index.py](tests/func/test_repo_index.py)

</details>



The Index and Graph System provides a unified view of DVC repository state by aggregating stages, outputs, and dependencies into queryable structures with dependency graph management. The Index serves as the primary interface for navigating and filtering pipeline components, while the graph system validates pipeline consistency and determines execution order.

For information about the Stage and Output abstractions that the Index aggregates, see [Stage and Output System](#2.2). For configuration that affects index behavior, see [Configuration System](#2.4). For experiment-specific indexing, see [Experiment Storage and Collection](#5.3).

## Core Architecture

The Index system consists of three primary components that work together to provide repository views:

```mermaid
graph TB
    subgraph "Collection Layer"
        CF["collect_files()<br/>[dvc/repo/index.py:47-108]"]
        LFF["load_from_file()"]
    end
    
    subgraph "Index Layer"
        Index["Index<br/>[dvc/repo/index.py:286]"]
        IV["IndexView<br/>[dvc/repo/index.py:723]"]
        DataTree["data_tree<br/>Tree of outputs"]
    end
    
    subgraph "Graph Layer"
        Graph["graph (DiGraph)<br/>[index.py:405]"]
        OutsGraph["outs_graph<br/>[index.py:399]"]
        OutsTrie["outs_trie (Trie)<br/>[index.py:393]"]
    end
    
    subgraph "Data Layer"
        DataIndex["data (DataIndex)<br/>[index.py:560]"]
        StorageMap["storage_map<br/>FileStorage/ObjectStorage"]
    end
    
    CF --> Index
    LFF --> Index
    
    Index --> Graph
    Index --> OutsGraph
    Index --> OutsTrie
    Index --> DataTree
    Index --> DataIndex
    Index --> IV
    
    DataIndex --> StorageMap
    
    IV --> DataIndex
```

**Sources:** [dvc/repo/index.py:1-992]()

### Index Class

The `Index` class is the central repository view that aggregates all stages, outputs, and dependencies:

```mermaid
classDiagram
    class Index {
        +Repo repo
        +list~Stage~ stages
        +rev: Optional~str~
        +from_repo(repo) Index
        +from_file(repo, path) Index
        +from_indexes(repo, idxs) Index
        +update(stages) Index
        +collect_targets(targets) list~StageInfo~
        +targets_view(targets) IndexView
        +used_objs(targets) ObjectContainer
    }
    
    class IndexProperties {
        +graph: DiGraph
        +outs_graph: DiGraph
        +outs_trie: Trie
        +outs: Iterator~Output~
        +deps: Iterator~Dependency~
        +params: Iterator~ParamsDependency~
        +metrics: Iterator~Output~
        +plots: Iterator~Output~
        +data: dict~str_DataIndex~
        +data_tree: Tree
        +data_keys: dict
        +out_data_keys: dict
        +metric_keys: dict
        +param_keys: dict
        +plot_keys: dict
    }
    
    Index --> IndexProperties
```

The Index maintains several types of metadata organized by file:

| Property | Type | Description |
|----------|------|-------------|
| `stages` | `list[Stage]` | All pipeline stages in the repository |
| `_metrics` | `dict[str, list[str]]` | Metrics files by DVC file path |
| `_plots` | `dict[str, list[str]]` | Plots files by DVC file path |
| `_params` | `dict[str, Any]` | Parameters by DVC file path |
| `_artifacts` | `dict[str, Any]` | Artifacts by DVC file path |
| `_datasets` | `dict[str, list[dict]]` | Dataset definitions by DVC file path |
| `_collected_targets` | `dict[int, list[StageInfo]]` | Cached target collections |

**Sources:** [dvc/repo/index.py:286-306](), [dvc/repo/index.py:308-316]()

## Stage Collection

The Index builds its view by traversing the repository and collecting DVC files:

```mermaid
graph TB
    Start["from_repo(repo)"]
    Walk["collect_files()<br/>Walk directory tree"]
    Filter["Filter DVC files<br/>is_valid_filename()"]
    LoadFile["Index.from_file()<br/>Load each DVC file"]
    Outs["Extract output paths"]
    PruneTree["Prune tree<br/>Skip output directories"]
    Merge["from_indexes()<br/>Merge all indexes"]
    
    Start --> Walk
    Walk --> Filter
    Filter --> LoadFile
    LoadFile --> Outs
    Outs --> PruneTree
    PruneTree --> Filter
    Filter --> Merge
    Merge --> Index["Final Index"]
    
    style Walk fill:#f9f9f9
    style Index fill:#f9f9f9
```

The collection process uses several optimization strategies:

1. **Directory Pruning**: Directories containing outputs are skipped during traversal [dvc/repo/index.py:100-107]()
2. **Git Ignore Integration**: Respects `.gitignore` patterns to skip ignored directories [dvc/repo/index.py:70-80]()
3. **DVC Ignore Support**: Uses the repository's `dvcignore` filter [dvc/repo/index.py:82-84]()
4. **Error Handling**: Optional error callback for graceful failure handling [dvc/repo/index.py:47-58]()

**Sources:** [dvc/repo/index.py:47-108](), [dvc/repo/index.py:319-327]()

### Loading from Files

The `from_file` class method creates an Index from a single DVC file:

```mermaid
graph LR
    File["DVC File<br/>(dvc.yaml or *.dvc)"]
    LoadFile["load_file(repo, path)"]
    DvcFile["DVCFile object"]
    Extract["Extract components"]
    
    File --> LoadFile
    LoadFile --> DvcFile
    DvcFile --> Extract
    
    Extract --> Stages["stages"]
    Extract --> Metrics["metrics"]
    Extract --> Plots["plots"]
    Extract --> Params["params"]
    Extract --> Artifacts["artifacts"]
    Extract --> Datasets["datasets"]
    
    Stages --> Index
    Metrics --> Index
    Plots --> Index
    Params --> Index
    Artifacts --> Index
    Datasets --> Index
```

**Sources:** [dvc/repo/index.py:330-345]()

## Graph System

The Index constructs three graph structures for different purposes:

### Dependency Graph

The primary `graph` property builds a directed graph representing stage dependencies:

```mermaid
graph TB
    subgraph "Graph Construction"
        Stages["stages list"]
        OutsTrie["outs_trie<br/>PyGTrie of outputs"]
        BuildGraph["build_graph()<br/>[dvc/repo/graph.py]"]
        Graph["DiGraph<br/>networkx graph"]
    end
    
    Stages --> BuildGraph
    OutsTrie --> BuildGraph
    BuildGraph --> Graph
    
    subgraph "Graph Nodes"
        StageNodes["Stage objects<br/>Pipeline stages"]
    end
    
    subgraph "Graph Edges"
        DepEdges["Dependency edges<br/>Stage A depends on Stage B"]
    end
    
    Graph --> StageNodes
    Graph --> DepEdges
```

The graph is constructed lazily via the `@cached_property` decorator and includes cycle detection and validation [dvc/repo/index.py:405-412]().

**Sources:** [dvc/repo/index.py:405-408]()

### Outputs Graph

The `outs_graph` extends the dependency graph with output-level granularity:

```mermaid
graph LR
    DependencyGraph["graph (DiGraph)"]
    OutsTrie["outs_trie (Trie)"]
    BuildOutsGraph["build_outs_graph()<br/>[dvc/repo/graph.py]"]
    OutsGraph["outs_graph (DiGraph)"]
    
    DependencyGraph --> BuildOutsGraph
    OutsTrie --> BuildOutsGraph
    BuildOutsGraph --> OutsGraph
```

This graph enables fine-grained tracking of which outputs depend on which other outputs, supporting granular operations like partial checkouts [dvc/repo/index.py:399-402]().

**Sources:** [dvc/repo/index.py:399-402]()

### Outputs Trie

The `outs_trie` provides efficient prefix-based lookups for outputs:

```mermaid
graph TB
    Stages["stages list"]
    BuildTrie["build_outs_trie()<br/>[dvc/repo/trie.py]"]
    Trie["PyGTrie<br/>Prefix tree"]
    
    Stages --> BuildTrie
    BuildTrie --> Trie
    
    subgraph "Trie Structure"
        Root["Root"]
        DirNode["dir/"]
        FileNode["dir/file.txt"]
        
        Root --> DirNode
        DirNode --> FileNode
    end
    
    Trie --> Root
```

The trie enables O(log n) lookups for checking if a path is an output or finding all outputs under a directory [dvc/repo/index.py:393-396]().

**Sources:** [dvc/repo/index.py:393-396]()

## Data Index Management

The Index provides a `DataIndex` view that maps outputs to their storage locations:

```mermaid
graph TB
    subgraph "Data Index Building"
        Outs["Index.outs<br/>All outputs"]
        DataTree["_build_tree_from_outs()<br/>[index.py:259]"]
        Tree["Tree<br/>Hash tree"]
        LoadData["_load_data_from_outs()<br/>[index.py:132]"]
    end
    
    subgraph "Data Index Structure"
        DI["DataIndex<br/>repo.data_index"]
        Prefix["Prefix: ('tree', hash)"]
        Workspaces["Workspaces"]
    end
    
    subgraph "Storage Mapping"
        SM["storage_map"]
        Cache["Cache (ObjectStorage)"]
        Remote["Remote (ObjectStorage/FileStorage)"]
    end
    
    Outs --> DataTree
    DataTree --> Tree
    Tree --> Prefix
    
    Outs --> LoadData
    LoadData --> DI
    Prefix --> DI
    
    DI --> Workspaces
    Workspaces --> Repo["repo workspace"]
    Workspaces --> Local["local workspace"]
    Workspaces --> Proto["protocol workspaces"]
    
    DI --> SM
    SM --> Cache
    SM --> Remote
```

**Sources:** [dvc/repo/index.py:556-591](), [dvc/repo/index.py:259-283](), [dvc/repo/index.py:132-187]()

### Workspace Organization

Data is organized by workspace, where each workspace represents a filesystem protocol:

| Workspace | Description |
|-----------|-------------|
| `repo` | Files within the repository using local filesystem |
| `local` | Local files outside the repository |
| `s3` | Files on S3 storage |
| `gs` | Files on Google Cloud Storage |
| `azure` | Files on Azure Blob Storage |
| *others* | Any other fsspec-supported protocol |

Each output's workspace is determined by its `index_key` property [dvc/output.py:587-597]():

```python
# From Output.index_key property
if self.is_in_repo:
    workspace = "repo"
    key = self.repo.fs.relparts(self.fs_path, self.repo.root_dir)
else:
    workspace = self.fs.protocol
    key = self.fs.parts(no_drive)[1:]
return workspace, key
```

**Sources:** [dvc/output.py:587-597](), [dvc/repo/index.py:574-591]()

### Storage Mapping

The `_load_storage_from_out` function maps outputs to their storage backends:

```mermaid
graph LR
    Out["Output"]
    CheckImport{"is_import?"}
    Cache["ObjectStorage<br/>out.cache"]
    Remote["Remote Storage"]
    ImportRemote["Import Source<br/>(read-only)"]
    ImportCache["Import Cache<br/>fs_cache"]
    
    Out --> CheckImport
    CheckImport -->|No| Cache
    CheckImport -->|Yes| ImportRemote
    CheckImport -->|Yes| ImportCache
    
    Cache --> SM["storage_map"]
    Remote --> SM
    ImportRemote --> SM
    ImportCache --> SM
```

**Sources:** [dvc/repo/index.py:222-257]()

## Index Views and Filtering

The `IndexView` class provides filtered, read-only views of the Index:

```mermaid
graph TB
    Index["Index"]
    CT["collect_targets()<br/>Collect matching stages"]
    TV["targets_view()<br/>Create view"]
    
    Index --> CT
    CT --> StageInfos["list[StageInfo]<br/>(stage, filter_info)"]
    
    Index --> TV
    TV --> IV["IndexView"]
    
    subgraph "Filters"
        SF["stage_filter<br/>Callable[[Stage], bool]"]
        OF["outs_filter<br/>Callable[[Output], bool]"]
    end
    
    SF --> TV
    OF --> TV
    
    StageInfos --> IV
    
    subgraph "View Properties"
        ViewStages["stages"]
        ViewOuts["outs"]
        ViewDeps["deps"]
        ViewData["data"]
    end
    
    IV --> ViewStages
    IV --> ViewOuts
    IV --> ViewDeps
    IV --> ViewData
```

**Sources:** [dvc/repo/index.py:673-715](), [dvc/repo/index.py:723-834]()

### Target Collection

The `collect_targets` method resolves targets (file paths, stage names, etc.) to concrete stages:

```mermaid
graph TB
    Targets["targets<br/>(file, stage, or None)"]
    Hash["_hash_targets()<br/>Cache key"]
    Cache{"In cache?"}
    
    Targets --> Hash
    Hash --> Cache
    
    Cache -->|Yes| Return["Return cached"]
    Cache -->|No| Collect["stage.collect_granular()"]
    
    Collect --> WithDeps{"with_deps?"}
    Collect --> Recursive{"recursive?"}
    
    WithDeps -->|Yes| DepStages["Include dependencies"]
    Recursive -->|Yes| RecStages["Include subdirectories"]
    
    DepStages --> Result["list[StageInfo]"]
    RecStages --> Result
    Collect --> Result
    
    Result --> StoreCache["Store in _collected_targets"]
    StoreCache --> Return
```

The method caches results based on targets and collection options (with_deps, recursive) to avoid repeated traversals [dvc/repo/index.py:603-628]().

**Sources:** [dvc/repo/index.py:603-628](), [dvc/repo/index.py:594-601]()

### View Data Filtering

IndexView provides efficient data filtering using prefix trees:

```mermaid
graph TB
    FilteredOuts["Filtered outputs"]
    BuildPrefixes["_data_prefixes<br/>Build prefix sets"]
    
    FilteredOuts --> BuildPrefixes
    
    subgraph "Prefix Types"
        Explicit["explicit<br/>Exact keys to include"]
        Recursive["recursive<br/>Directory prefixes"]
    end
    
    BuildPrefixes --> Explicit
    BuildPrefixes --> Recursive
    
    subgraph "Data View"
        KeyFilter["key_filter()<br/>Check key membership"]
        ViewData["DataIndexView"]
    end
    
    Explicit --> KeyFilter
    Recursive --> KeyFilter
    KeyFilter --> ViewData
```

The view only includes data entries that match either:
1. Exact keys in the `explicit` set
2. Keys with prefixes in the `recursive` set

This enables efficient filtering of large data indexes [dvc/repo/index.py:780-834]().

**Sources:** [dvc/repo/index.py:780-794](), [dvc/repo/index.py:816-834]()

## Building Data Indexes from Workspace

The `build_data_index` function creates a DataIndex by scanning the workspace filesystem:

```mermaid
graph TB
    Input["Index/IndexView<br/>path, fs, workspace"]
    DataKeys["index.data_keys<br/>Keys to scan"]
    
    Input --> DataKeys
    
    subgraph "Building Process"
        Init["DataIndex()"]
        IterKeys["For each key"]
        CheckExists{"fs.exists()?"}
        BuildEntry["build_entry()<br/>[dvc_data.index.build]"]
        BuildEntries["build_entries()<br/>For directories"]
        BuildTree["build_tree()<br/>Compute dir hash"]
    end
    
    DataKeys --> IterKeys
    IterKeys --> CheckExists
    
    CheckExists -->|Yes| BuildEntry
    CheckExists -->|No| Skip["Skip"]
    
    BuildEntry --> IsDir{"Is directory?"}
    IsDir -->|Yes| BuildEntries
    IsDir -->|No| AddEntry["Add to DataIndex"]
    
    BuildEntries --> AddEntry
    AddEntry --> ComputeHash{"compute_hash?"}
    
    ComputeHash -->|Yes| BuildTree
    BuildTree --> UpdateEntry["Update entry with hash"]
    ComputeHash -->|No| Return
    UpdateEntry --> Return["Return DataIndex"]
```

This function is used by commands like `dvc status` and `dvc diff` to compare workspace state with the index [dvc/repo/index.py:837-925]().

**Sources:** [dvc/repo/index.py:837-925](), [dvc/repo/index.py:928-943]()

## Usage Patterns

### Creating an Index

```python
# Create from entire repository
index = Index.from_repo(repo)

# Create from specific file
index = Index.from_file(repo, "dvc.yaml")

# Create from multiple indexes
indexes = [Index.from_file(repo, f) for f in files]
index = Index.from_indexes(repo, indexes)
```

**Sources:** [dvc/repo/index.py:319-327](), [dvc/repo/index.py:330-345](), [dvc/repo/index.py:362-390]()

### Accessing Index Properties

```python
# Iterate over all stages
for stage in index.stages:
    print(stage.addressing)

# Access outputs, dependencies, parameters
for out in index.outs:
    print(out.fs_path)
    
for dep in index.deps:
    print(dep.fs_path)
    
for param_dep in index.params:
    print(param_dep.params)
    
# Check graph structure
if has_cycles(index.graph):
    raise CyclicGraphError()
```

**Sources:** [dvc/repo/index.py:414-464]()

### Creating Filtered Views

```python
# Create view for specific targets
view = index.targets_view(["train.py", "data/"])

# Apply stage filter
view = index.targets_view(
    None,
    stage_filter=lambda s: s.name.startswith("preprocess")
)

# Apply output filter
view = index.targets_view(
    None,
    outs_filter=lambda o: o.metric
)

# Combine filters
view = index.targets_view(
    targets=["model/"],
    stage_filter=lambda s: not s.frozen,
    outs_filter=lambda o: o.use_cache,
    with_deps=True,
    recursive=True
)
```

**Sources:** [dvc/repo/index.py:673-715]()

### Working with Data Indexes

```python
# Access data by workspace
repo_data = index.data["repo"]
local_data = index.data["local"]

# Check if entry exists
if ("model", "weights.pth") in repo_data:
    entry = repo_data[("model", "weights.pth")]
    print(entry.hash_info)
    
# Access storage map
storage = repo_data.storage_map[("data", "train.csv")]
if storage.cache:
    print(f"Cached in: {storage.cache.path}")
if storage.remote:
    print(f"Remote: {storage.remote.path}")
```

**Sources:** [dvc/repo/index.py:560-591]()

### Computing Used Objects

```python
# Get all used objects
used = index.used_objs()
for odb, objs in used.items():
    print(f"ODB: {odb}")
    for hash_info in objs:
        print(f"  {hash_info}")

# Get used objects for specific targets
used = index.used_objs(
    targets=["train"],
    with_deps=True,
    push=True
)
```

**Sources:** [dvc/repo/index.py:630-651]()

## Graph Validation

The `check_graph` method validates the dependency graph:

```mermaid
graph LR
    CheckGraph["check_graph()"]
    SkipCheck{"_skip_graph_checks?"}
    BuildGraph["Build graph property"]
    Validate["Detect cycles<br/>Check consistency"]
    
    CheckGraph --> SkipCheck
    SkipCheck -->|No| BuildGraph
    SkipCheck -->|Yes| Return["Return"]
    BuildGraph --> Validate
    Validate -->|Error| Raise["Raise exception"]
    Validate -->|OK| Return
```

This validation happens automatically when accessing the `graph` property and can be explicitly triggered. The validation can be skipped with `repo._skip_graph_checks = True` for performance-critical operations [dvc/repo/index.py:410-412]().

**Sources:** [dvc/repo/index.py:410-412](), [tests/func/test_repo_index.py:127-146]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dvc/config.py](dvc/config.py)
- [dvc/data_cloud.py](dvc/data_cloud.py)
- [tests/func/test_remote.py](tests/func/test_remote.py)
- [tests/unit/command/test_status.py](tests/unit/command/test_status.py)

</details>



## Purpose and Scope

The Configuration System manages DVC's multi-level configuration hierarchy, providing a unified interface for reading, writing, and validating configuration across system, global, repository, and local scopes. This system handles configuration file parsing, validation against schemas, path resolution, and special handling for named sections like remotes and machines.

For information about how remotes are used for data operations, see [Remote Storage Operations](#3.3). For repository-level management, see [Repository Management](#2.1).

---

## Configuration Hierarchy

DVC uses a four-level configuration hierarchy where settings at lower levels override those at higher levels. This design mirrors Git's configuration system.

### Configuration Levels

| Level | Scope | File Location | Override Priority |
|-------|-------|---------------|-------------------|
| `system` | System-wide | System config directory | Lowest (1) |
| `global` | User-wide | Global config directory | Low (2) |
| `repo` | Repository | `.dvc/config` | High (3) |
| `local` | Repository (local) | `.dvc/config.local` | Highest (4) |

The `Config` class defines these levels in [dvc/config.py:85-88]():

```
SYSTEM_LEVELS = ("system", "global")
REPO_LEVELS = ("repo", "local")
LEVELS = SYSTEM_LEVELS + REPO_LEVELS
```

**Sources:** [dvc/config.py:85-88]()

---

## The Config Class

### Class Structure

```mermaid
classDiagram
    class Config {
        +dict SYSTEM_LEVELS
        +dict REPO_LEVELS
        +dict LEVELS
        +str CONFIG = "config"
        +str CONFIG_LOCAL = "config.local"
        +str dvc_dir
        +str local_dvc_dir
        +FileSystem wfs
        +FileSystem fs
        +dict files
        +__init__(dvc_dir, validate, fs, config, remote, remote_config)
        +load(validate, config, remote, remote_config)
        +load_one(level) dict
        +load_config_to_level(level) dict
        +read(level) dict
        +edit(level, validate) ContextManager
        +validate(data) dict
        +merge(config)
        +from_cwd(fs) Config
        +init(dvc_dir) Config
    }
    
    class FileSystem {
        <<interface>>
        +exists(path)
        +open(path)
        +makedirs(path)
        +join(path)
        +abspath(path)
    }
    
    Config --> FileSystem : uses
```

**Diagram: Config Class Structure**

The `Config` class inherits from `dict` and manages all configuration operations. It maintains references to two filesystems: `wfs` (workspace filesystem, always `LocalFileSystem`) for local files and `fs` (configurable filesystem) for repository files [dvc/config.py:103-108]().

**Sources:** [dvc/config.py:71-403]()

---

## Configuration File Format

DVC uses INI-style configuration files parsed by `ConfigObj`. The format supports sections, named sections, and nested values.

### Standard Sections

```ini
[core]
    remote = myremote
    autostage = true

[cache]
    dir = /path/to/cache
```

### Named Sections

Named sections use a special syntax for defining multiple instances of a type (remotes, machines):

```ini
[remote "myremote"]
    url = s3://bucket/path
    
[remote "another"]
    url = /local/path
    
[machine "aws-instance"]
    startup_script = /path/to/script
```

These are internally transformed during loading and saving:

```mermaid
graph LR
    File["File Format<br/>[remote 'myremote']<br/>url = s3://..."] 
    Internal["Internal Format<br/>remote: {<br/>  myremote: {<br/>    url: s3://...<br/>  }<br/>}"]
    
    File -->|"_parse_named()"| Internal
    Internal -->|"_pack_named()"| File
```

**Diagram: Named Section Transformation**

The transformation happens in [dvc/config.py:405-429]():
- `_parse_named()` converts file format to internal nested dict format
- `_pack_named()` converts internal format back to file format for saving

**Sources:** [dvc/config.py:405-429](), [dvc/config.py:215-231]()

---

## Configuration Loading and Merging

### Loading Process

```mermaid
flowchart TD
    Start["Config.__init__()"] --> LoadMethod["load()"]
    LoadMethod --> LoadToLevel["load_config_to_level()"]
    LoadToLevel --> System["load_one('system')"]
    LoadToLevel --> Global["load_one('global')"]
    LoadToLevel --> Repo["load_one('repo')"]
    LoadToLevel --> Local["load_one('local')"]
    
    System --> Merge1["merge()"]
    Global --> Merge1
    Merge1 --> Merge2["merge()"]
    Repo --> Merge2
    Merge2 --> Merge3["merge()"]
    Local --> Merge3
    
    Merge3 --> CustomConfig{"config param<br/>provided?"}
    CustomConfig -->|Yes| MergeCustom["merge(config)"]
    CustomConfig -->|No| ValidateStep
    MergeCustom --> ValidateStep
    
    ValidateStep{"validate=True?"} -->|Yes| Validate["validate(conf)"]
    ValidateStep -->|No| Update
    Validate --> Update["self.update(conf)"]
    Update --> End["Loaded Config"]
```

**Diagram: Configuration Loading Flow**

The loading process in [dvc/config.py:176-208]() follows these steps:

1. **Load each level**: Call `load_one()` for each level in order
2. **Merge progressively**: Each level merges into the previous using recursive dict merge
3. **Apply overrides**: Merge any programmatic `config` parameter
4. **Validate**: Run schema validation if `validate=True`
5. **Store**: Update the Config dict with final merged values

**Sources:** [dvc/config.py:176-208](), [dvc/config.py:359-372](), [dvc/config.py:432-438]()

### Loading a Single Level

```mermaid
flowchart TD
    LoadOne["load_one(level)"] --> LoadConfig["_load_config(level)"]
    LoadConfig --> LoadFile["load_file(path, fs)"]
    LoadFile --> ConfigObj["ConfigObj(fobj)"]
    ConfigObj --> LowerKeys["_lower_keys()"]
    LowerKeys --> ParseNamed["_parse_named()"]
    ParseNamed --> LoadPaths["_load_paths()"]
    LoadPaths --> ResolvePaths["_resolve() for each path"]
    ResolvePaths --> SetDefaults["Set default sections"]
    SetDefaults --> Return["Return config dict"]
```

**Diagram: Single Level Loading Process**

Each level goes through:
1. **File loading**: Read INI file with `ConfigObj` [dvc/config.py:216-230]()
2. **Key normalization**: Convert all keys to lowercase [dvc/config.py:441-444]()
3. **Named section parsing**: Transform named sections [dvc/config.py:405-416]()
4. **Path resolution**: Convert relative paths to absolute [dvc/config.py:257-266]()

**Sources:** [dvc/config.py:257-298](), [dvc/config.py:216-231](), [dvc/config.py:405-416](), [dvc/config.py:441-444]()

---

## Path Resolution

Configuration values containing file paths are automatically resolved relative to the configuration file's directory. This ensures paths work correctly regardless of where DVC is invoked.

### Resolution Strategy

```mermaid
flowchart TD
    Start["Path in config"] --> CheckProtocol{"Has protocol?<br/>e.g., s3://"}
    CheckProtocol -->|Yes| Return1["Return as-is"]
    CheckProtocol -->|No| CheckAbs{"Absolute path?"}
    
    CheckAbs -->|Yes| CheckWinPosix{"Windows +<br/>POSIX abs path?"}
    CheckAbs -->|No| CheckExpanded
    
    CheckWinPosix -->|Yes| Return2["Return as-is"]
    CheckWinPosix -->|No| Return3["Return as-is"]
    
    CheckExpanded{"expanduser()<br/>changes path?"} -->|Yes| CheckExpAbs{"Expanded is<br/>absolute?"}
    CheckExpanded -->|No| MakeAbs
    
    CheckExpAbs -->|Yes| ReturnExp["Return ExpPath(expanded, original)"]
    CheckExpAbs -->|No| MakeAbs["Make absolute:<br/>join(conf_dir, path)"]
    
    MakeAbs --> ReturnRel["Return RelPath(absolute)"]
    
    Return1 --> End
    Return2 --> End
    Return3 --> End
    ReturnExp --> End
    ReturnRel --> End["Resolved path"]
```

**Diagram: Path Resolution Logic**

The `_resolve()` method in [dvc/config.py:268-291]() handles multiple cases:

1. **URLs with protocols** (e.g., `s3://bucket`): Returned unchanged
2. **Absolute paths**: Returned unchanged (with special Windows handling)
3. **User home paths** (e.g., `~/data`): Expanded and wrapped in `ExpPath`
4. **Relative paths**: Made absolute relative to config file directory, wrapped in `RelPath`

When saving, `_to_relpath()` [dvc/config.py:301-323]() reverses this:
- `ExpPath` objects are saved with their original definition
- `RelPath` objects are saved as relative to the config directory
- URLs and absolute paths remain unchanged

**Sources:** [dvc/config.py:268-291](), [dvc/config.py:301-323](), [dvc/config.py:294-298](), [dvc/config.py:326-330]()

### Path Field Mapping

Specific fields in configuration are automatically resolved as paths:

```python
dirs_schema = {
    "cache": {"dir": func},
    "remote": {
        str: {
            "url": func,
            "gdrive_user_credentials_file": func,
            "gdrive_service_account_json_file_path": func,
            "credentialpath": func,
            "configpath": func,
            "keyfile": func,
            "cert_path": func,
            "key_path": func,
        }
    },
    "machine": {
        str: {
            "startup_script": func,
            "setup_script": func,
        }
    },
}
```

This schema in [dvc/config.py:336-356]() defines which fields are treated as paths.

**Sources:** [dvc/config.py:332-357]()

---

## Configuration Validation

DVC validates configuration against a schema defined in `dvc.config_schema`. The validation ensures configuration correctness before use.

### Validation Process

```mermaid
flowchart TD
    Validate["Config.validate(data)"] --> GetSchema["get_compiled_schema()"]
    GetSchema --> CheckMemo{"Schema<br/>memoized?"}
    CheckMemo -->|Yes| UseCached["Use cached schema"]
    CheckMemo -->|No| Compile["Import SCHEMA<br/>Create Schema(SCHEMA)"]
    Compile --> Memoize["Memoize for reuse"]
    Memoize --> UseCached
    
    UseCached --> Apply["schema(data)"]
    Apply --> CheckValid{"Valid?"}
    CheckValid -->|Yes| ReturnData["Return validated data"]
    CheckValid -->|No| RaiseError["Raise ConfigError"]
    
    ReturnData --> End
    RaiseError --> End
```

**Diagram: Validation Flow**

The validation happens in [dvc/config.py:395-402]():
1. Get compiled schema (memoized) from [dvc/config.py:56-62]()
2. Apply schema to configuration data using voluptuous
3. Raise `ConfigError` with details if validation fails
4. Return validated (and potentially coerced) data on success

**Sources:** [dvc/config.py:395-402](), [dvc/config.py:56-62]()

---

## Editing Configuration

The `edit()` method provides a context manager for safely modifying configuration at a specific level.

### Edit Context Manager

```mermaid
sequenceDiagram
    participant User
    participant Config
    participant ContextMgr as edit() Context
    participant FileSystem
    
    User->>Config: with config.edit(level="repo")
    Config->>ContextMgr: __enter__()
    ContextMgr->>Config: load_one(level)
    Config-->>ContextMgr: conf dict
    ContextMgr-->>User: yield conf
    
    Note over User: User modifies conf dict
    
    User->>ContextMgr: exit context
    ContextMgr->>Config: _save_paths(conf, filename)
    ContextMgr->>Config: load_config_to_level(level)
    ContextMgr->>Config: merge(merged_conf, conf)
    ContextMgr->>Config: validate(merged_conf)
    ContextMgr->>Config: _save_config(level, conf)
    Config->>FileSystem: makedirs(dirname)
    Config->>FileSystem: open(filename, "wb")
    Config->>FileSystem: ConfigObj.write(fobj)
    ContextMgr->>Config: load(validate=True)
    ContextMgr-->>User: Complete
```

**Diagram: Configuration Edit Sequence**

The edit workflow in [dvc/config.py:374-393]():

1. **Load current level**: Get existing config for the specified level
2. **Yield for modification**: User modifies the dict in the `with` block
3. **Convert paths**: Transform absolute paths back to relative with `_save_paths()`
4. **Validate merged**: Load configs up to this level and merge, then validate
5. **Save to file**: Write the config using `ConfigObj`
6. **Reload**: Call `load()` to refresh the Config object with saved changes

**Sources:** [dvc/config.py:374-393](), [dvc/config.py:242-255]()

---

## Remote Configuration

Remote configuration is a critical part of DVC's data management. The `DataCloud` class uses configuration to instantiate remote storage connections.

### Remote Configuration Structure

```mermaid
graph TB
    subgraph "Config Structure"
        Core["core:<br/>  remote: 'myremote'"]
        Remote["remote:<br/>  myremote:<br/>    url: 's3://bucket'<br/>    region: 'us-west-2'<br/>    worktree: false"]
    end
    
    subgraph "DataCloud Usage"
        DC["DataCloud"]
        GR["get_remote(name)"]
        GCF["get_cloud_fs(config, name)"]
        RemoteObj["Remote(name, fs_path, fs)"]
        ODB["remote.odb"]
    end
    
    Core --> GR
    Remote --> GR
    DC --> GR
    GR --> GCF
    GCF --> RemoteObj
    RemoteObj --> ODB
```

**Diagram: Remote Configuration Flow**

The process in [dvc/data_cloud.py:81-109]():

1. **Get remote name**: From parameter or `core.remote` in config
2. **Load remote config**: Use `get_cloud_fs()` to parse remote section
3. **Create filesystem**: Instantiate appropriate filesystem class (S3FileSystem, etc.)
4. **Create Remote object**: Wrap filesystem with Remote class
5. **Access ODB**: The Remote's `odb` property provides HashFileDB interface

**Sources:** [dvc/data_cloud.py:81-109](), [dvc/data_cloud.py:21-50](), [dvc/config.py:6-7]()

### Remote Configuration Options

Common remote configuration keys:

| Key | Description | Example |
|-----|-------------|---------|
| `url` | Remote storage location | `s3://mybucket/path` |
| `region` | Cloud region (AWS, Azure, etc.) | `us-west-2` |
| `profile` | AWS profile name | `myprofile` |
| `worktree` | Use remote as worktree | `true` |
| `jobs` | Number of concurrent jobs | `4` |
| `ssl_verify` | Verify SSL certificates | `false` |

Remote configuration is validated against the schema and used throughout data operations like push, pull, and status [dvc/data_cloud.py:168-350]().

**Sources:** [dvc/data_cloud.py:21-50](), [dvc/config.py:336-356]()

---

## Configuration File Management

### File Locations

The `files` property provides a mapping of level names to file paths:

```mermaid
graph TB
    Files["Config.files Property"]
    
    System["system:<br/>system_config_dir() / 'config'"]
    Global["global:<br/>global_config_dir() / 'config'"]
    Repo["repo:<br/>{dvc_dir} / 'config'"]
    Local["local:<br/>{local_dvc_dir} / 'config.local'"]
    
    Files --> System
    Files --> Global
    Files --> Repo
    Files --> Local
```

**Diagram: Configuration File Locations**

The `files` cached property in [dvc/config.py:144-157]() builds this mapping:
- **System/Global**: Use `get_dir()` to find platform-specific config directories
- **Repo**: Located in `.dvc/config` within the repository
- **Local**: Located in `.dvc/config.local` (gitignored by default)

**Sources:** [dvc/config.py:144-157](), [dvc/config.py:133-142]()

### Filesystem Separation

Configuration uses two filesystems:
- **`wfs` (workspace filesystem)**: Always `LocalFileSystem`, used for system, global, and local configs
- **`fs` (repository filesystem)**: Configurable (can be `GitFileSystem` for read-only operations), used for repo config

This separation is handled by `_get_fs()` in [dvc/config.py:210-213](), allowing DVC to work with configurations in Git without checking out the repository.

**Sources:** [dvc/config.py:210-213](), [dvc/config.py:107-108]()

---

## Configuration Initialization

### Creating a New Config

```mermaid
flowchart TD
    Init["Config.init(dvc_dir)"] --> CreateFile["Create empty config file"]
    CreateFile --> Open["open(config_file, 'w+')"]
    Open --> CreateConfig["Config(dvc_dir)"]
    CreateConfig --> Return["Return Config instance"]
```

**Diagram: Configuration Initialization**

The static `init()` method in [dvc/config.py:160-171]() creates an empty configuration file and returns a Config instance. This is called during `dvc init`.

**Sources:** [dvc/config.py:160-171]()

### From Current Directory

The `from_cwd()` class method in [dvc/config.py:122-130]() creates a Config instance by:
1. Finding the `.dvc` directory using `Repo.find_dvc_dir()`
2. Creating Config with that directory (or None if not in a repo)

This allows configuration access outside a repository context (uses only system/global levels).

**Sources:** [dvc/config.py:122-130]()

---

## Configuration Exceptions

The configuration system defines a hierarchy of exceptions:

```mermaid
classDiagram
    DvcException <|-- ConfigError
    ConfigError <|-- RemoteConfigError
    ConfigError <|-- MachineConfigError
    RemoteConfigError <|-- NoRemoteError
    RemoteConfigError <|-- RemoteNotFoundError
    MachineConfigError <|-- NoMachineError
    MachineConfigError <|-- MachineNotFoundError
    
    class ConfigError {
        +__init__(msg)
    }
    
    class RemoteConfigError {
    }
    
    class MachineConfigError {
    }
```

**Diagram: Configuration Exception Hierarchy**

These exceptions in [dvc/config.py:25-53]() provide specific error handling:
- `ConfigError`: General configuration errors (invalid format, validation failures)
- `RemoteConfigError`: Issues with remote configuration
- `NoRemoteError`: No default remote specified
- `RemoteNotFoundError`: Named remote doesn't exist
- `MachineConfigError`: Issues with machine configuration
- `NoMachineError`: No default machine specified
- `MachineNotFoundError`: Named machine doesn't exist

**Sources:** [dvc/config.py:25-53]()

---

## Configuration in Tests

Tests demonstrate typical configuration usage patterns:

### Adding and Modifying Remotes

```python
# Add remote
main(["remote", "add", "myremote", "s3://bucket/path"])

# Modify remote settings
main(["remote", "modify", "myremote", "region", "us-west-2"])

# Verify in config file
config = configobj.ConfigObj(dvc.config.files["repo"])
assert config['remote "myremote"']["url"] == "s3://bucket/path"
assert config['remote "myremote"']["region"] == "us-west-2"
```

Tests in [tests/func/test_remote.py:15-90]() show:
- Adding remotes with `remote add`
- Modifying remote configuration with `remote modify`
- Setting default remotes
- Using local and repo config levels
- Validating configuration changes

**Sources:** [tests/func/test_remote.py:15-90](), [tests/func/test_remote.py:259-276]()

### Multi-Level Configuration

```python
# Add remote at repo level
main(["remote", "add", "myremote", "http://example.com/path"])

# Modify at local level
main(["remote", "modify", "myremote", "user", "xxx", "--local"])

# Repo level has URL only
assert dvc.config.load_one("repo")["remote"]["myremote"] == {
    "url": "http://example.com/path"
}

# Local level has user only
assert dvc.config.load_one("local")["remote"]["myremote"] == {"user": "xxx"}

# Merged config has both
dvc.config.load()
assert dvc.config["remote"]["myremote"] == {
    "url": "http://example.com/path",
    "user": "xxx",
    "verify": False,
}
```

This test in [tests/func/test_remote.py:263-276]() demonstrates:
- Configuration split across levels
- Proper merging when loading
- Level isolation with `load_one()`

**Sources:** [tests/func/test_remote.py:263-276]()

---

## Integration with Repository

The Config system integrates with the Repo class as a core component:

```mermaid
graph LR
    Repo["Repo"] --> Config["Config"]
    Config --> DC["DataCloud"]
    DC --> Remote["Remote"]
    Config --> Cache["CacheManager"]
    Config --> Experiments["Experiments"]
    
    Remote --> FS["FileSystem"]
    Cache --> FS
```

**Diagram: Config Integration with Repo**

The Repo maintains a Config instance and passes it to subsystems:
- **DataCloud**: Uses config to create Remote instances [dvc/data_cloud.py:81-124]()
- **CacheManager**: Uses cache configuration for cache directory location
- **Experiments**: Uses experiment-related configuration settings

The Config is typically loaded once during Repo initialization and cached as a property.

**Sources:** [dvc/data_cloud.py:78-124]()

---

## Summary

The Configuration System provides:

1. **Multi-level hierarchy**: System, global, repo, and local configuration with proper override semantics
2. **Automatic path resolution**: Relative paths made absolute relative to config file location
3. **Schema validation**: Type checking and validation of all configuration values
4. **Safe editing**: Context manager pattern for atomic configuration updates
5. **Remote management**: Special handling for remote storage configuration
6. **Named sections**: Support for multiple instances of remotes, machines, and databases
7. **Filesystem abstraction**: Works with both local and Git filesystems

The Config class serves as the single source of truth for all DVC settings, ensuring consistent behavior across the entire system.

**Sources:** [dvc/config.py:1-445](), [dvc/data_cloud.py:1-356]()

---

# Page: Data Management

# Data Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [dvc/config.py](dvc/config.py)
- [dvc/data_cloud.py](dvc/data_cloud.py)
- [dvc/output.py](dvc/output.py)
- [dvc/repo/index.py](dvc/repo/index.py)
- [dvc/stage/__init__.py](dvc/stage/__init__.py)
- [pyproject.toml](pyproject.toml)
- [tests/func/test_remote.py](tests/func/test_remote.py)
- [tests/func/test_repo_index.py](tests/func/test_repo_index.py)
- [tests/unit/command/test_status.py](tests/unit/command/test_status.py)

</details>



## Purpose and Scope

This document provides an overview of DVC's data versioning and storage architecture. It covers the core concepts of content-addressed storage, the three-layer storage model (workspace, cache, remote), and the key abstractions that manage data throughout its lifecycle.

For implementation details of specific subsystems, see:
- Filesystem abstraction layer: [Filesystem Abstraction](#3.1)
- Local cache implementation: [Cache and Object Database](#3.2)
- Remote storage operations: [Remote Storage Operations](#3.3)
- File state management: [State Tracking](#3.4)

For repository and stage-level operations that use these abstractions, see [Repository Management](#2.1) and [Stage and Output System](#2.2).

## Architecture Overview

DVC's data management system is built on three foundational principles:

1. **Content-Addressed Storage**: Files are stored and retrieved by their content hash, enabling deduplication and integrity verification
2. **Three-Layer Architecture**: Data flows between workspace (working directory), cache (local content store), and remote storage (cloud/network storage)
3. **Declarative Tracking**: Data artifacts are tracked in `.dvc` files or `dvc.yaml`, with metadata separated from actual content

```mermaid
graph TB
    subgraph "Workspace Layer"
        WS["Working Directory<br/>User-visible files"]
        Out["Output Class<br/>dvc/output.py"]
    end
    
    subgraph "Cache Layer"
        Cache["CacheManager<br/>dvc/cachemgr.py"]
        LocalODB["HashFileDB<br/>local cache"]
        LegacyODB["HashFileDB<br/>legacy md5-dos2unix"]
    end
    
    subgraph "Remote Layer"
        DataCloud["DataCloud<br/>dvc/data_cloud.py"]
        Remote["Remote<br/>name, path, fs"]
        RemoteODB["HashFileDB<br/>remote storage"]
    end
    
    subgraph "Core Abstractions"
        HashInfo["HashInfo<br/>content hash"]
        Meta["Meta<br/>file metadata"]
        Tree["Tree<br/>directory structure"]
    end
    
    Out --> WS
    Out --> Cache
    Out --> HashInfo
    Out --> Meta
    Cache --> LocalODB
    Cache --> LegacyODB
    DataCloud --> Remote
    Remote --> RemoteODB
    LocalODB --> Tree
    
    style Out fill:#e1f5ff
    style Cache fill:#fff4e1
    style DataCloud fill:#e1ffe1
```

Sources: [dvc/output.py:281-487](), [dvc/data_cloud.py:67-124](), [dvc/repo/index.py:286-346]()

## Storage Layers

### Workspace

The workspace contains user-visible files in their original locations. The `Output` class in [dvc/output.py:281]() manages the relationship between workspace files and their tracked state.

| Attribute | Description |
|-----------|-------------|
| `fs_path` | Absolute path to file/directory |
| `def_path` | Path as defined in DVC file |
| `hash_info` | Content hash (HashInfo object) |
| `meta` | File metadata (size, mtime, isdir, etc.) |
| `use_cache` | Whether to store in cache |

### Cache (Local ODB)

The cache is a content-addressed object database stored in `.dvc/cache/files/`. Files are stored by their hash value, enabling deduplication across the repository.

```mermaid
graph LR
    subgraph "CacheManager Structure"
        CM["CacheManager<br/>repo.cache"]
        Local["local: HashFileDB<br/>.dvc/cache/files/md5/"]
        Legacy["legacy: HashFileDB<br/>.dvc/cache/md5-dos2unix/"]
        FSCache["fs_cache<br/>external fs cache"]
    end
    
    CM --> Local
    CM --> Legacy
    CM --> FSCache
    
    subgraph "HashFileDB Operations"
        Local --> Add["add(path)<br/>build + transfer"]
        Local --> Get["get(hash)<br/>retrieve object"]
        Local --> Exists["exists(hash)<br/>check presence"]
    end
```

Sources: [dvc/output.py:511-527](), [dvc/data_cloud.py:32-50]()

### Remote Storage

Remote storage backends (S3, GS, Azure, SSH, etc.) are accessed through the `DataCloud` class, which provides a unified interface for push/pull/status operations.

The `Remote` class [dvc/data_cloud.py:21-50]() wraps:
- `name`: Remote identifier
- `path`: Storage location
- `fs`: FileSystem implementation
- `odb`: HashFileDB for content storage
- `legacy_odb`: HashFileDB for legacy checksums

Sources: [dvc/data_cloud.py:21-50](), [dvc/config.py:71-209]()

## Content-Addressed Storage

### Hash Algorithms

DVC supports multiple hash algorithms with automatic selection based on the storage backend:

| Hash Name | Usage | Serialization |
|-----------|-------|---------------|
| `md5` | Default for DVC 3.x local files | `hash_info.to_dict()` |
| `md5-dos2unix` | Legacy DVC 2.x format | Serialized as `"md5"` key |
| `etag` | S3, GS, OSS, Azure, HTTP | Case-sensitive |
| `checksum` | HDFS | Standard format |

The hash name is determined in [dvc/output.py:407-423]():
```python
def _compute_hash_info_from_meta(self, hash_name: Optional[str]) -> tuple[str, HashInfo]:
    if self.is_in_repo:
        if hash_name is None:
            # Legacy 2.x output, use "md5-dos2unix" but read "md5" from file meta
            hash_name = "md5-dos2unix"
            meta_name = "md5"
        else:
            meta_name = hash_name
    else:
        hash_name = meta_name = self.fs.PARAM_CHECKSUM
```

Sources: [dvc/output.py:54-80](), [dvc/output.py:407-441]()

### Directory Handling

Directories are tracked using `Tree` objects that store the structure and hashes of all contained files. The directory itself gets a `.dir` hash computed from its contents:

```mermaid
graph TD
    Dir["Directory<br/>data/"]
    DirHash["HashInfo<br/>name: md5<br/>value: abc123.dir"]
    Tree["Tree Object<br/>Sorted list of entries"]
    
    File1["data/file1.txt<br/>hash: def456"]
    File2["data/file2.txt<br/>hash: ghi789"]
    
    Dir --> DirHash
    DirHash --> Tree
    Tree --> File1
    Tree --> File2
    
    Cache["Cache Storage<br/>.dvc/cache/files/md5/"]
    Cache --> TreeFile["ab/c123.dir<br/>(JSON metadata)"]
    Cache --> DataFile1["de/f456<br/>(actual content)"]
    Cache --> DataFile2["gh/i789<br/>(actual content)"]
```

Sources: [dvc/output.py:220-241](), [dvc/output.py:425-441](), [dvc/repo/index.py:259-283]()

## Data Operations Flow

### Building and Saving

When tracking a file with `dvc add` or saving an output, the system:

1. **Build**: Computes hashes recursively [dvc/output.py:538-565]()
2. **Transfer**: Moves/links content to cache if `use_cache=True`
3. **Save metadata**: Updates `hash_info` and `meta` on the Output object

```mermaid
sequenceDiagram
    participant User
    participant Output
    participant BuildFunc as "build()<br/>dvc_data.hashfile.build"
    participant ODB as "HashFileDB<br/>(cache)"
    participant FS as "FileSystem"
    
    User->>Output: save()
    Output->>Output: Check exists, isfile/isdir
    Output->>BuildFunc: _build(odb, fs_path, fs, hash_name)
    BuildFunc->>FS: Walk directory/read file
    BuildFunc->>BuildFunc: Compute hashes
    BuildFunc->>ODB: Transfer files
    BuildFunc-->>Output: (staging_odb, meta, obj)
    Output->>Output: self.hash_info = obj.hash_info
    Output->>Output: self.meta = meta
```

Sources: [dvc/output.py:682-728](), [dvc/output.py:538-565]()

### Checkout

Checkout restores files from cache to workspace [dvc/output.py:939-986]():

```python
def checkout(self, force=False, progress_callback=DEFAULT_CALLBACK, 
             relink=False, filter_info=None, allow_missing=False, **kwargs):
    if not self.use_cache:
        return None
    
    obj = self.get_obj(filter_info=filter_info)
    modified = self._checkout(
        filter_info or self.fs_path,
        self.fs,
        obj,
        self.cache,
        force=force,
        progress_callback=callback,
        relink=relink,
        state=self.repo.state,
        prompt=prompt.confirm,
    )
    self.set_exec()
    return added, modified
```

### Commit

Commit updates cache from workspace, used after running a pipeline stage [dvc/output.py:752-820]():

1. **Build**: Scan workspace files and compute hashes
2. **Transfer**: Copy/link new content to cache
3. **Relink**: Optionally relink workspace files to cache (for hardlink cache types)

Sources: [dvc/output.py:752-820](), [dvc/output.py:737-750]()

## Key Classes and Their Roles

### Output Class

The `Output` class [dvc/output.py:281]() is the primary abstraction for tracked data artifacts:

| Method | Purpose |
|--------|---------|
| `save()` | Build hash, transfer to cache, update metadata |
| `checkout()` | Restore from cache to workspace |
| `commit()` | Update cache from workspace |
| `get_hash()` | Compute current hash |
| `changed()` | Check if workspace differs from tracked state |
| `get_obj()` | Retrieve Tree/HashFile object |

Key properties:
- `cache`: Returns appropriate ODB (local or legacy) based on hash_name [dvc/output.py:511-527]()
- `index_key`: Returns (workspace, key) tuple for data index [dvc/output.py:587-597]()
- `is_in_repo`: Whether output is inside repository [dvc/output.py:493-501]()

Sources: [dvc/output.py:281-1064]()

### DataCloud Class

The `DataCloud` class [dvc/data_cloud.py:67]() manages remote operations:

```python
def push(self, objs, jobs=None, remote=None, odb=None) -> TransferResult:
    """Push data items in a cloud-agnostic way."""
    # Split objects by hash algorithm (legacy vs default)
    legacy_objs, default_objs = _split_legacy_hash_infos(objs)
    
    # Push legacy objects
    if legacy_objs:
        odb = self.get_remote_odb(remote, "push", hash_name="md5-dos2unix")
        result.update(self._push(legacy_objs, jobs=jobs, odb=odb))
    
    # Push default objects
    if default_objs:
        odb = self.get_remote_odb(remote, "push")
        result.update(self._push(default_objs, jobs=jobs, odb=odb))
```

Similar patterns exist for `pull()` [dvc/data_cloud.py:228-288]() and `status()` [dvc/data_cloud.py:290-350]().

Sources: [dvc/data_cloud.py:67-356]()

### Index and Data Management

The `Index` class [dvc/repo/index.py:286]() aggregates outputs and provides access to the data index:

```mermaid
graph TB
    Index["Index<br/>repo.index"]
    
    subgraph "Data Access"
        DataTree["data_tree<br/>_build_tree_from_outs()"]
        Data["data<br/>dict[workspace, DataIndex]"]
        DataKeys["data_keys<br/>by workspace"]
    end
    
    subgraph "Data Loading"
        LoadData["_load_data_from_outs()<br/>Populate data index"]
        LoadStorage["_load_storage_from_out()<br/>Map to cache/remote"]
    end
    
    Index --> DataTree
    Index --> Data
    Index --> DataKeys
    
    DataTree --> LoadData
    Data --> LoadData
    Data --> LoadStorage
    
    LoadStorage --> CacheStorage["ObjectStorage<br/>cache ODB"]
    LoadStorage --> RemoteStorage["ObjectStorage<br/>remote ODB"]
    LoadStorage --> ImportStorage["FileStorage<br/>import source"]
```

The data index provides a unified view across all tracked data, with entries keyed by workspace and path components. Storage mappings enable transparent access to data in cache, remote, or import sources.

Sources: [dvc/repo/index.py:132-257](), [dvc/repo/index.py:556-591]()

## File Metadata and Serialization

### HashInfo and Meta

Data tracking uses two key structures:

**HashInfo** [dvc_data.hashfile.hash_info.HashInfo]():
- `name`: Hash algorithm (md5, etag, etc.)
- `value`: Hash value
- `obj_name`: Optional human-readable name

**Meta** [dvc_data.hashfile.meta.Meta]():
- `size`: File size in bytes
- `nfiles`: Number of files (for directories)
- `isdir`: Whether this is a directory
- `isexec`: Whether file is executable
- `version_id`: Cloud version identifier
- `remote`: Remote storage name

### Serialization Format

Outputs are serialized to `.dvc` files or `dvc.yaml` with different formats based on hash algorithm [dvc/output.py:822-891]():

**DVC 3.x format** (default):
```yaml
outs:
- path: data.csv
  hash: md5
  md5: abc123...
  size: 1024
```

**DVC 2.x legacy format**:
```yaml
outs:
- path: data.csv
  md5: abc123...  # md5-dos2unix algorithm
  size: 1024
```

**Directory with files**:
```yaml
outs:
- path: data/
  hash: md5
  md5: abc123.dir
  size: 4096
  nfiles: 3
  files:
  - relpath: file1.txt
    md5: def456
    size: 1024
  - relpath: file2.txt
    md5: ghi789
    size: 2048
```

Sources: [dvc/output.py:200-218](), [dvc/output.py:822-891]()

## Transfer Operations

### Push/Pull Architecture

Data transfer between cache and remote follows a consistent pattern:

```mermaid
sequenceDiagram
    participant Repo
    participant DataCloud
    participant ODB as "Source/Dest ODB"
    participant Transfer as "transfer()<br/>dvc_data"
    participant Index as "get_index()"
    
    Repo->>DataCloud: push(objs, remote)
    DataCloud->>DataCloud: Split legacy/default objs
    DataCloud->>DataCloud: get_remote_odb(remote, hash_name)
    DataCloud->>ODB: Resolve cache & remote ODB
    DataCloud->>Index: Get remote index
    DataCloud->>Transfer: transfer(cache, remote, objs)
    Transfer->>Transfer: Validate, copy files
    Transfer-->>DataCloud: TransferResult
    DataCloud-->>Repo: TransferResult
```

The `transfer()` function from `dvc_data.hashfile.transfer` handles the actual file copying with:
- Progress callbacks
- Error handling
- Partial transfer support
- Cache validation

Sources: [dvc/data_cloud.py:157-288](), [dvc/output.py:1018-1063]()

### Import Operations

Imports from external sources follow a specialized flow [dvc/repo/index.py:190-257]():

1. **Import URL**: Downloads from HTTP/cloud URL to cache
2. **Repo Import**: Tracks data from another DVC repository
3. **Partial Import**: Tracks metadata without downloading content

Storage mapping for imports [dvc/repo/index.py:190-220]():
- Import sources get `FileStorage` with `read_only=True`
- Cache gets `FileStorage` for filesystem-cached imports
- Version-aware imports store metadata for efficient updates

Sources: [dvc/repo/index.py:190-257]()

---

# Page: Filesystem Abstraction

# Filesystem Abstraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dvc/fs/__init__.py](dvc/fs/__init__.py)
- [tests/unit/fs/test_fs.py](tests/unit/fs/test_fs.py)
- [tests/unit/output/test_load.py](tests/unit/output/test_load.py)
- [tests/unit/remote/test_remote.py](tests/unit/remote/test_remote.py)
- [tests/unit/remote/test_webdav.py](tests/unit/remote/test_webdav.py)
- [tests/unit/remote/test_webhdfs.py](tests/unit/remote/test_webhdfs.py)

</details>



## Purpose and Scope

This document describes DVC's filesystem abstraction layer, which provides a unified interface for accessing data across different storage backends. The abstraction enables DVC to work seamlessly with local filesystems, cloud storage providers (S3, Google Cloud Storage, Azure), remote servers (SSH, HDFS, WebDAV), and specialized filesystems (DVC, Git).

For information about how filesystems are used in cache operations, see [Cache and Object Database](#3.2). For remote storage operations built on top of this abstraction, see [Remote Storage Operations](#3.3).

## Architecture Overview

The filesystem abstraction layer sits between DVC's high-level operations and the underlying storage implementations. It provides a consistent API for file operations regardless of the storage backend.

```mermaid
graph TB
    subgraph "High-Level Operations"
        Repo["Repo"]
        Stage["Stage"]
        Output["Output"]
        DataCloud["DataCloud"]
    end
    
    subgraph "Filesystem Abstraction Layer"
        get_cloud_fs["get_cloud_fs()"]
        get_fs_config["get_fs_config()"]
        get_fs_cls["get_fs_cls()"]
        download["download()"]
    end
    
    subgraph "Base Abstractions"
        FileSystem["FileSystem<br/>(base class)"]
        registry["registry<br/>(known_implementations)"]
    end
    
    subgraph "Local Implementations"
        LocalFS["LocalFileSystem"]
        MemoryFS["MemoryFileSystem"]
    end
    
    subgraph "DVC-Specific Implementations"
        DVCFS["DVCFileSystem"]
        GitFS["GitFileSystem"]
        DataFS["DataFileSystem"]
    end
    
    subgraph "Remote Implementations"
        S3["S3FileSystem"]
        GS["GSFileSystem"]
        Azure["AzureFileSystem"]
        SSH["SSHFileSystem"]
        HDFS["HDFSFileSystem"]
        WebDAV["WebDAVFileSystem"]
        HTTP["HTTPFileSystem"]
    end
    
    Repo --> get_cloud_fs
    Output --> get_cloud_fs
    DataCloud --> get_cloud_fs
    
    get_cloud_fs --> get_fs_config
    get_cloud_fs --> get_fs_cls
    get_fs_config --> get_cloud_fs
    
    get_fs_cls --> registry
    registry --> FileSystem
    
    FileSystem --> LocalFS
    FileSystem --> MemoryFS
    FileSystem --> DVCFS
    FileSystem --> GitFS
    FileSystem --> DataFS
    FileSystem --> S3
    FileSystem --> GS
    FileSystem --> Azure
    FileSystem --> SSH
    FileSystem --> HDFS
    FileSystem --> WebDAV
    FileSystem --> HTTP
```

**Sources:** [dvc/fs/__init__.py:1-174]()

## Core Components

### FileSystem Base Class

The `FileSystem` base class from `dvc_objects.fs` defines the interface that all filesystem implementations must follow. DVC imports this base class and builds upon it.

**Key methods:**
- `exists(path)` - Check if a path exists
- `info(path)` - Get file metadata
- `get(rpath, lpath)` - Download file from remote to local
- `put(lpath, rpath)` - Upload file from local to remote
- `ls(path)` - List directory contents
- `find(path)` - Recursively find all files

**Sources:** [dvc/fs/__init__.py:23]()

### get_cloud_fs() Function

The `get_cloud_fs()` function is the primary entry point for obtaining a filesystem instance. It resolves configuration, selects the appropriate filesystem class, and returns both the class and configuration.

```mermaid
graph TB
    Input["Input:<br/>repo_config, **kwargs"]
    get_cloud_fs["get_cloud_fs()"]
    get_fs_config["get_fs_config()"]
    resolve_refs["_resolve_remote_refs()"]
    validate["SCHEMA validation"]
    get_fs_cls["get_fs_cls()"]
    strip_protocol["cls._strip_protocol()"]
    get_kwargs["cls._get_kwargs_from_urls()"]
    Output["Output:<br/>(cls, config, fs_path)"]
    
    Input --> get_cloud_fs
    get_cloud_fs --> get_fs_config
    get_fs_config --> resolve_refs
    resolve_refs --> get_fs_config
    get_fs_config --> validate
    validate --> get_fs_cls
    get_fs_cls --> strip_protocol
    strip_protocol --> get_kwargs
    get_kwargs --> Output
```

**Function signature:**
```python
def get_cloud_fs(repo_config, **kwargs) -> tuple[type, dict, str]:
    """
    Returns: (filesystem_class, config_dict, filesystem_path)
    """
```

**Sources:** [dvc/fs/__init__.py:146-173]()

### Configuration Resolution

Configuration for filesystems comes from multiple sources and must be resolved in priority order.

#### get_fs_config() Function

The `get_fs_config()` function retrieves remote configuration from the repository config or from provided kwargs.

**Configuration priority:**
1. Inline kwargs (highest priority)
2. Named remote configuration from `config["remote"][name]`
3. Cross-referenced remote bases (via `remote://` URLs)

**Sources:** [dvc/fs/__init__.py:99-110]()

#### Cross-Referenced Remotes

The `_resolve_remote_refs()` function handles the `remote://` URL scheme, which allows remotes to reference and extend other remotes.

**Example configuration:**
```yaml
remote:
  base:
    url: ssh://server.com
    user: root
  derived:
    url: remote://base/path/to/data
    user: alice
```

**Resolved configuration for "derived":**
```python
{
    "url": "ssh://server.com/path/to/data",
    "user": "alice"  # Overrides base user
}
```

**Sources:** [dvc/fs/__init__.py:113-143](), [tests/unit/fs/test_fs.py:48-61]()

## Filesystem Implementations

### Filesystem Registry

DVC maintains a registry of known filesystem implementations through the `known_implementations` dict. This registry is used by `get_fs_cls()` to map URL schemes to filesystem classes.

| Protocol | Class | Package |
|----------|-------|---------|
| `file`, `local` | `LocalFileSystem` | `dvc_objects.fs` |
| `memory` | `MemoryFileSystem` | `dvc_objects.fs` |
| `dvc` | `DVCFileSystem` | `dvc.fs.dvc` |
| `git` | `GitFileSystem` | `dvc.fs.git` |
| `s3` | `S3FileSystem` | `dvc_s3` |
| `gs`, `gcs` | `GSFileSystem` | `dvc_gs` |
| `azure` | `AzureFileSystem` | `dvc_azure` |
| `ssh` | `SSHFileSystem` | `dvc_ssh` |
| `hdfs` | `HDFSFileSystem` | `dvc_hdfs` |
| `webdav`, `webdavs` | `WebDAVFileSystem` | `dvc_webdav` |
| `webhdfs` | `WebHDFSFileSystem` | `dvc_webhdfs` |
| `http`, `https` | `HTTPFileSystem`, `HTTPSFileSystem` | `dvc_http` |

**Sources:** [dvc/fs/__init__.py:35-46](), [tests/unit/fs/test_fs.py:9-30]()

### Local Filesystems

#### LocalFileSystem

The default filesystem for local file operations. Imported from `dvc_objects.fs`.

**Common operations:**
- Reading and writing files
- Directory traversal
- Path manipulation
- File metadata (size, mtime, etc.)

**Sources:** [dvc/fs/__init__.py:12](), [tests/unit/output/test_load.py:39]()

#### MemoryFileSystem

An in-memory filesystem used primarily for testing and temporary operations.

**Sources:** [dvc/fs/__init__.py:13]()

### DVC-Specific Filesystems

#### DVCFileSystem

Provides read access to DVC-tracked data in a repository at any Git revision. Registered with fsspec as the `dvc://` protocol.

**Key features:**
- Read DVC-tracked files without checkout
- Access data at specific Git revisions
- Integration with LFS prefetch for performance

**Sources:** [dvc/fs/__init__.py:32](), [dvc/fs/__init__.py:57-67]()

#### GitFileSystem

Provides access to files in Git repositories at specific revisions.

**Sources:** [dvc/fs/__init__.py:33]()

#### DataFileSystem

Provides a unified view combining Git and DVC filesystems for a repository.

**Sources:** [dvc/fs/__init__.py:31]()

### Remote Filesystems

Remote filesystems are implemented in separate packages (e.g., `dvc_s3`, `dvc_gs`) and provide access to cloud storage and remote servers.

#### Configuration Examples

**S3 Configuration:**
```python
config = {
    "url": "s3://my-bucket/path",
    "region": "us-west-2",
    "access_key_id": "...",
    "secret_access_key": "...",
}
cls, config, path = get_cloud_fs(None, **config)
# cls = S3FileSystem
# path = "my-bucket/path"
```

**SSH Configuration:**
```python
config = {
    "url": "ssh://user@server.com:/data",
    "password": "...",
}
cls, config, path = get_cloud_fs(None, **config)
# cls = SSHFileSystem
# path = "/data"
```

**Sources:** [tests/unit/fs/test_fs.py:64-68]()

#### WebDAV Special Handling

WebDAV filesystems treat the URL itself as the root path, unlike other filesystems that extract the path from the URL.

```mermaid
graph LR
    URL["url:<br/>webdav://server.com/path"]
    get_cloud_fs["get_cloud_fs()"]
    Check["protocol in<br/>[webdav, webdavs]?"]
    SetRoot["fs_path =<br/>cls.root_marker"]
    StripProtocol["fs_path =<br/>cls._strip_protocol(url)"]
    Output["Output:<br/>(cls, config, fs_path)"]
    
    URL --> get_cloud_fs
    get_cloud_fs --> Check
    Check -->|"Yes"| SetRoot
    Check -->|"No"| StripProtocol
    SetRoot --> Output
    StripProtocol --> Output
```

**Sources:** [dvc/fs/__init__.py:164-169](), [tests/unit/remote/test_webdav.py:1-156]()

## Configuration Features

### Checksum Jobs Configuration

The `checksum_jobs` parameter controls the number of parallel threads used for hashing operations. It can be configured at two levels:

1. **Remote level** (highest priority): `remote.name.checksum_jobs`
2. **Core level** (fallback): `core.checksum_jobs`

**Configuration flow:**

```mermaid
graph TB
    Config["Repository Config"]
    Check1["remote config has<br/>checksum_jobs?"]
    Check2["core config has<br/>checksum_jobs?"]
    UseRemote["Use remote<br/>checksum_jobs"]
    UseCore["Use core<br/>checksum_jobs"]
    UseDefault["Use filesystem<br/>default HASH_JOBS"]
    Apply["Apply to<br/>remote_conf"]
    
    Config --> Check1
    Check1 -->|"Yes"| UseRemote
    Check1 -->|"No"| Check2
    Check2 -->|"Yes"| UseCore
    Check2 -->|"No"| UseDefault
    UseRemote --> Apply
    UseCore --> Apply
    UseDefault --> Apply
```

**Sources:** [dvc/fs/__init__.py:156-159](), [tests/unit/remote/test_remote.py:8-42]()

### Authentication Configuration

Different remote filesystems support various authentication methods:

| Filesystem | Authentication Methods |
|------------|----------------------|
| S3 | Access key ID, Secret access key, Session token, IAM role |
| GS | Service account key, OAuth2, ADC |
| Azure | Connection string, SAS token, Account key |
| SSH | Password, Key file, Agent |
| WebDAV | Username/password, Bearer token, Custom auth header |
| WebHDFS | Kerberos, Token, Username |

**WebDAV authentication example:**

```mermaid
graph TB
    Config["WebDAV Config"]
    HasToken["Has token?"]
    HasCustom["Has custom_auth_header?"]
    HasPassword["Has password?"]
    AskPassword["ask_password<br/>enabled?"]
    UseToken["headers:<br/>Authorization: Bearer {token}"]
    UseCustom["headers:<br/>{custom_auth_header}: {password}"]
    UseBasic["auth:<br/>(user, password)"]
    PromptPassword["Prompt for<br/>password"]
    
    Config --> HasToken
    HasToken -->|"Yes"| UseToken
    HasToken -->|"No"| HasCustom
    HasCustom -->|"Yes"| UseCustom
    HasCustom -->|"No"| HasPassword
    HasPassword -->|"Yes"| UseBasic
    HasPassword -->|"No"| AskPassword
    AskPassword -->|"Yes"| PromptPassword
    PromptPassword --> UseBasic
```

**Sources:** [tests/unit/remote/test_webdav.py:43-123]()

## Usage Patterns

### Obtaining a Filesystem Instance

The typical pattern for obtaining a filesystem instance:

```python
# From repository configuration
cls, config, path = get_cloud_fs(repo.config, name="myremote")
fs = cls(**config)

# From URL directly
cls, config, path = get_cloud_fs(None, url="s3://bucket/path")
fs = cls(**config)

# From external URL with separate config
fs, path = parse_external_url(url, fs_config, config)
```

**Sources:** [dvc/fs/__init__.py:91-96](), [dvc/fs/__init__.py:146-173]()

### File Download Operations

The `download()` function provides a high-level interface for downloading files with progress tracking and optimization for different filesystem types.

```mermaid
graph TB
    Start["download(fs, fs_path, to, jobs)"]
    IsDVC["isinstance(fs,<br/>DVCFileSystem)?"]
    LFSPrefetch["lfs_prefetch()"]
    HasMagic["glob.has_magic()?"]
    DVCGet["fs._get()"]
    IsDir["fs.isdir()?"]
    FindFiles["fs.find()"]
    SetupPaths["Setup from_infos,<br/>to_infos"]
    GenericCopy["generic.copy()"]
    Return["Return results"]
    
    Start --> IsDVC
    IsDVC -->|"Yes"| LFSPrefetch
    LFSPrefetch --> HasMagic
    HasMagic -->|"No"| DVCGet
    DVCGet --> Return
    HasMagic -->|"Yes"| IsDir
    IsDVC -->|"No"| IsDir
    IsDir -->|"Yes"| FindFiles
    IsDir -->|"No"| SetupPaths
    FindFiles --> SetupPaths
    SetupPaths --> GenericCopy
    GenericCopy --> Return
```

**Key features:**
- LFS prefetch for DVCFileSystem
- Atomic file operations via `generic.copy()`
- Progress tracking via callbacks
- Parallel downloads via `jobs` parameter
- Avoids fsspec glob/regex expansion issues

**Sources:** [dvc/fs/__init__.py:49-88]()

### URL Parsing

The `parse_external_url()` function is a convenience wrapper that combines configuration resolution and filesystem instantiation:

```python
def parse_external_url(url, fs_config=None, config=None):
    """Parse external URL and return filesystem instance and path.
    
    Args:
        url: The URL to parse (e.g., "s3://bucket/path")
        fs_config: Optional filesystem-specific configuration
        config: Optional repository configuration
        
    Returns:
        (fs, fs_path): Filesystem instance and path
    """
```

**Sources:** [dvc/fs/__init__.py:91-96]()

## Integration with fsspec

DVC registers its custom filesystems with the fsspec library, allowing other tools to access DVC-managed data through the fsspec API.

### Entry Points

DVC filesystems are registered via Python entry points:

```python
# In setup.py or pyproject.toml
entry_points = {
    "fsspec.specs": [
        "dvc = dvc.fs.dvc:DVCFileSystem",
        "git = dvc.fs.git:GitFileSystem",
    ]
}
```

### Known Implementations Registry

DVC updates the global `known_implementations` registry with its custom protocols:

```python
known_implementations.update({
    "dvc": {
        "class": "dvc.fs.dvc.DVCFileSystem",
        "err": "dvc is supported, but requires 'dvc' to be installed",
    },
    "git": {
        "class": "dvc.fs.git.GitFileSystem", 
        "err": "git is supported, but requires 'dvc' to be installed",
    },
})
```

This allows users to open DVC filesystems using fsspec directly:

```python
import fsspec
fs = fsspec.filesystem("dvc", repo="path/to/repo", rev="HEAD")
```

**Sources:** [dvc/fs/__init__.py:35-46]()

## URL Scheme to Class Resolution

The filesystem class is determined by examining the URL scheme or configuration:

```mermaid
graph TB
    Input["Input: config with 'url'"]
    get_fs_cls["get_fs_cls(config)"]
    HasScheme["URL has<br/>known scheme?"]
    CheckRegistry["Look up in<br/>known_implementations"]
    ImportClass["Import and<br/>return class"]
    DefaultLocal["Return<br/>LocalFileSystem"]
    
    Input --> get_fs_cls
    get_fs_cls --> HasScheme
    HasScheme -->|"Yes"| CheckRegistry
    HasScheme -->|"No"| DefaultLocal
    CheckRegistry --> ImportClass
```

**Scheme detection logic:**
1. Parse URL scheme (e.g., `s3://` → `s3`)
2. Look up scheme in `known_implementations`
3. Import class from specified module
4. Return class for instantiation

**Fallback behavior:**
- If scheme is unknown or missing, defaults to `LocalFileSystem`
- This allows local paths to work without explicit `file://` prefix

**Sources:** [dvc/fs/__init__.py:16](), [tests/unit/fs/test_fs.py:33-35]()

## Error Handling

The filesystem abstraction layer defines several error types:

| Error | Description | Usage |
|-------|-------------|-------|
| `ConfigError` | Invalid filesystem configuration | Raised when config validation fails |
| `AuthError` | Authentication failure | Raised when credentials are invalid |
| `RemoteMissingDepsError` | Required dependencies not installed | Raised when filesystem package is missing |
| `RemoteNotFoundError` | Named remote not found | Raised when referencing non-existent remote |

**Sources:** [dvc/fs/__init__.py:6](), [dvc/fs/__init__.py:24-28](), [tests/unit/fs/test_fs.py:43-45]()

## Summary

The filesystem abstraction layer provides DVC with a unified interface to diverse storage backends. Key design principles:

1. **Uniform API**: All filesystems implement the same base interface
2. **Configuration flexibility**: Multiple configuration sources with clear priority
3. **Extensibility**: New filesystems can be added via plugins
4. **Cross-references**: Remotes can extend other remotes via `remote://` URLs
5. **fsspec integration**: DVC filesystems are accessible to other tools

The `get_cloud_fs()` function serves as the primary entry point, handling configuration resolution, filesystem selection, and URL parsing to return a ready-to-use filesystem instance.

---

# Page: Cache and Object Database

# Cache and Object Database

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [dvc/config.py](dvc/config.py)
- [dvc/data_cloud.py](dvc/data_cloud.py)
- [dvc/output.py](dvc/output.py)
- [dvc/repo/index.py](dvc/repo/index.py)
- [dvc/stage/__init__.py](dvc/stage/__init__.py)
- [pyproject.toml](pyproject.toml)
- [tests/func/test_remote.py](tests/func/test_remote.py)
- [tests/func/test_repo_index.py](tests/func/test_repo_index.py)
- [tests/unit/command/test_status.py](tests/unit/command/test_status.py)

</details>



## Purpose and Scope

This document covers DVC's content-addressed storage system, including the local object database (ODB), cache management, and the `HashFileDB` abstraction. The cache stores data files by their hash values, enabling efficient deduplication and versioning. For remote storage operations (push/pull/status), see [Remote Storage Operations](#3.3). For filesystem abstraction, see [Filesystem Abstraction](#3.1). For state tracking and checksum management, see [State Tracking](#3.4).

---

## Core Concepts

### Content-Addressed Storage

DVC uses content-addressed storage where files are stored by their hash values rather than their original paths. This provides:

- **Deduplication**: Identical content is stored only once
- **Integrity**: Hash values ensure data hasn't been corrupted
- **Version control**: Different versions are tracked by different hashes

**Hash Algorithms**:
- `md5` - Modern DVC 3.x default algorithm
- `md5-dos2unix` - Legacy DVC 2.x algorithm that normalizes line endings
- Remote-specific algorithms: `etag` (S3, GS, Azure), `checksum` (HDFS)

Sources: [dvc/output.py:66-80](), [dvc/output.py:407-423]()

### Object Database Structure

The cache directory structure follows this pattern:

```
.dvc/cache/
└── files/
    └── md5/           # Hash algorithm directory
        └── ab/        # First 2 characters of hash
            └── cdef...  # Remaining hash characters
```

For legacy hashes, files are stored directly under the cache root without the algorithm subdirectory.

Sources: [dvc/data_cloud.py:32-49]()

---

## Architecture Overview

### Cache System Components

```mermaid
graph TB
    subgraph "Output/Stage Layer"
        Output["Output<br/>(dvc/output.py)"]
        Stage["Stage<br/>(dvc/stage)"]
    end
    
    subgraph "Cache Management"
        CacheManager["CacheManager<br/>.repo.cache"]
        LocalCache["local<br/>HashFileDB"]
        LegacyCache["legacy<br/>HashFileDB"]
        RepoCache["repo<br/>HashFileDB"]
    end
    
    subgraph "Object Database Abstraction"
        HashFileDB["HashFileDB<br/>(dvc-data)"]
        FileSystem["FileSystem<br/>abstraction"]
    end
    
    subgraph "Storage Layer"
        CacheDir[".dvc/cache/files/md5/<br/>Content-addressed files"]
        LegacyDir[".dvc/cache/<br/>Legacy storage"]
    end
    
    Output -->|"cache property"| CacheManager
    Output -->|"local_cache property"| CacheManager
    Stage -->|"get_used_objs()"| Output
    
    CacheManager --> LocalCache
    CacheManager --> LegacyCache
    CacheManager --> RepoCache
    
    LocalCache --> HashFileDB
    LegacyCache --> HashFileDB
    RepoCache --> HashFileDB
    
    HashFileDB --> FileSystem
    
    LocalCache -.->|"stores in"| CacheDir
    LegacyCache -.->|"stores in"| LegacyDir
    RepoCache -.->|"stores in"| CacheDir
```

**Key Relationships**:
- **Output** objects determine which cache (local/legacy/repo) to use based on `hash_name`
- **CacheManager** provides access to different ODB instances
- **HashFileDB** abstracts the underlying storage using a filesystem interface
- **FileSystem** handles actual file operations (local, remote, etc.)

Sources: [dvc/output.py:511-527](), [dvc/data_cloud.py:32-49]()

---

## CacheManager and Cache Types

### Cache Property Resolution

The `Output` class provides different cache properties depending on context:

| Property | Usage | Hash Algorithm | Location |
|----------|-------|----------------|----------|
| `cache` | In-repo outputs | Based on `hash_name` | `.dvc/cache/files/md5` or legacy |
| `local_cache` | Non-repo outputs | Modern or legacy | `.dvc/cache/` |

**Cache Selection Logic**:

```mermaid
flowchart TD
    Start["Output.cache property"] --> IsInRepo{"is_in_repo?"}
    IsInRepo -->|"Yes"| CheckHash{"hash_name in<br/>LEGACY_HASH_NAMES?"}
    IsInRepo -->|"No"| Error["Assertion error:<br/>must be in repo"]
    
    CheckHash -->|"Yes"| LegacyODB["Return repo.cache.legacy<br/>(md5-dos2unix)"]
    CheckHash -->|"No"| RepoODB["Return repo.cache.repo<br/>(md5)"]
    
    Start2["Output.local_cache property"] --> CheckHash2{"hash_name in<br/>LEGACY_HASH_NAMES?"}
    CheckHash2 -->|"Yes"| LocalLegacy["Return repo.cache.legacy"]
    CheckHash2 -->|"No"| LocalModern["Return repo.cache.local"]
```

Sources: [dvc/output.py:511-527]()

### LEGACY_HASH_NAMES

Legacy hash names include hash algorithms that require special handling for backward compatibility. The primary legacy hash is `md5-dos2unix`, which normalizes Windows line endings before hashing.

Sources: [dvc/cachemgr.py:LEGACY_HASH_NAMES]() (referenced in [dvc/output.py:512](), [dvc/data_cloud.py:55]())

---

## HashFileDB Interface

### Core Operations

`HashFileDB` is the primary abstraction from the `dvc-data` library for content-addressed storage:

**Key Methods**:

| Method | Purpose | Description |
|--------|---------|-------------|
| `get(hash)` | Retrieve object | Get object by hash value |
| `add(path)` | Store object | Add file/directory to ODB |
| `exists(hash)` | Check presence | Verify object exists in ODB |
| `oid_to_path(oid)` | Path resolution | Convert hash to storage path |

**HashFileDB Initialization**:

```mermaid
classDiagram
    class HashFileDB {
        +FileSystem fs
        +str path
        +str hash_name
        +get(hash_info) HashFile
        +add(path) HashInfo
        +exists(hash_info) bool
        +oid_to_path(oid) str
    }
    
    class Remote {
        +cached_property odb
        +cached_property legacy_odb
    }
    
    class Output {
        +property cache
        +property local_cache
        +property cache_path
    }
    
    Remote --> HashFileDB : "creates via<br/>get_odb()"
    Output --> HashFileDB : "accesses via<br/>cache properties"
```

Sources: [dvc/output.py:29]() (import), [dvc/data_cloud.py:32-49]()

---

## Cache Operations

### Building Objects

The `build()` function from `dvc-data` computes hashes and optionally stores objects in the cache:

**Build Process**:

```mermaid
sequenceDiagram
    participant Output
    participant _build
    participant HashFileDB
    participant FileSystem
    
    Output->>_build: _build(odb, fs_path, fs, hash_name)
    _build->>FileSystem: Scan files and compute hashes
    FileSystem-->>_build: File metadata + hashes
    _build->>HashFileDB: Store objects (if not dry_run)
    HashFileDB-->>_build: HashFile object
    _build-->>Output: (odb, Meta, HashFile)
    
    Note over Output,_build: dry_run=True: only compute hashes<br/>dry_run=False: store in cache
```

**Build Usage Patterns**:

1. **Save Operation** (stores in cache):
   ```python
   _, self.meta, self.obj = self._build(
       self.cache,      # Target ODB
       self.fs_path,    # Source path
       self.fs,         # Source filesystem
       self.hash_name,  # Hash algorithm
       ignore=self.dvcignore
   )
   ```

2. **Dry Run** (compute only):
   ```python
   _, meta, obj = self._build(
       self.local_cache,
       self.fs_path,
       self.fs,
       self.hash_name,
       dry_run=True  # Don't store in cache
   )
   ```

Sources: [dvc/output.py:538-565](), [dvc/output.py:706-727]()

### Transfer Operations

The `transfer()` function moves objects between object databases:

**Transfer Flow**:

```mermaid
flowchart LR
    subgraph "Source"
        SrcODB["Source ODB<br/>(staging/cache)"]
    end
    
    subgraph "Transfer Process"
        Transfer["otransfer()<br/>(dvc-data)"]
        Callback["TqdmCallback<br/>(progress bar)"]
    end
    
    subgraph "Destination"
        DestODB["Destination ODB<br/>(cache/remote)"]
    end
    
    SrcODB -->|"hash_infos"| Transfer
    Transfer -->|"copy/link files"| DestODB
    Transfer -.->|"progress updates"| Callback
```

**Common Transfer Scenarios**:

| Operation | Source | Destination | Purpose |
|-----------|--------|-------------|---------|
| `commit()` | Staging ODB | Local cache | Store workspace files |
| `push()` | Local cache | Remote ODB | Upload to remote |
| `pull()` | Remote ODB | Local cache | Download from remote |

Sources: [dvc/output.py:752-820](), [dvc/output.py:1018-1063]()

### Checkout from Cache

The `checkout()` operation restores files from cache to workspace:

**Checkout Flow**:

```mermaid
stateDiagram-v2
    [*] --> CheckCache: Output.checkout()
    CheckCache --> GetObject: Get object from cache
    GetObject --> CheckExists: Check if workspace file exists
    
    CheckExists --> Compare: File exists
    CheckExists --> Checkout: File missing
    
    Compare --> UpToDate: Checksums match
    Compare --> Checkout: Checksums differ
    
    Checkout --> Link: Create link/copy
    Link --> SetExec: Set executable bit if needed
    SetExec --> [*]
    UpToDate --> [*]
    
    note right of Link
        Link types (in order of preference):
        - reflink (copy-on-write)
        - hardlink
        - symlink
        - copy
    end note
```

**Checkout with Filters**:

When checking out a specific subdirectory from a versioned directory output:

```python
# Checkout specific path within directory
obj = out.get_obj(filter_info=filter_path)
modified = self._checkout(
    filter_path,
    self.fs,
    obj,
    self.cache,
    force=force,
    relink=relink,
    state=self.repo.state
)
```

Sources: [dvc/output.py:939-986](), [dvc/output.py:737-750]()

---

## Remote ODB Configuration

### Remote Class

The `Remote` class represents a remote storage location with its own object database:

**Remote ODB Properties**:

```mermaid
classDiagram
    class Remote {
        +str name
        +str path
        +FileSystem fs
        +bool worktree
        +dict config
        +cached_property odb
        +cached_property legacy_odb
    }
    
    class HashFileDB {
        +FileSystem fs
        +str path
        +str hash_name
    }
    
    Remote --> HashFileDB : "odb"
    Remote --> HashFileDB : "legacy_odb"
    
    note for Remote "Path determination:
    worktree=True: path/.dvc/cache/files/md5
    worktree=False: path/files/md5"
    
    note for HashFileDB "odb: DEFAULT_ALGORITHM (md5)
    legacy_odb: md5-dos2unix"
```

**ODB Initialization**:

1. **Modern ODB** (`odb` property):
   - Uses `DEFAULT_ALGORITHM` (md5)
   - Path: `{path}/files/md5` or `{path}/.dvc/cache/files/md5`

2. **Legacy ODB** (`legacy_odb` property):
   - Uses `md5-dos2unix` hash
   - Path: `{path}` (root level)

Sources: [dvc/data_cloud.py:21-49]()

### DataCloud Integration

`DataCloud` manages operations between local cache and remotes:

**Operation Routing**:

```mermaid
flowchart TD
    Operation["push() / pull() / status()"] --> Split["_split_legacy_hash_infos()"]
    
    Split --> Legacy["Legacy hash_infos<br/>(md5-dos2unix)"]
    Split --> Default["Default hash_infos<br/>(md5)"]
    
    Legacy --> GetLegacyODB["get_remote_odb()<br/>hash_name='md5-dos2unix'"]
    Default --> GetDefaultODB["get_remote_odb()<br/>hash_name='md5'"]
    
    GetLegacyODB --> LegacyTransfer["_push/_pull/_status<br/>with legacy_odb"]
    GetDefaultODB --> DefaultTransfer["_push/_pull/_status<br/>with odb"]
    
    LegacyTransfer --> MergeResults["Merge results"]
    DefaultTransfer --> MergeResults
    
    MergeResults --> Return["Return combined<br/>TransferResult"]
```

**Key Methods**:

| Method | Purpose | Hash Handling |
|--------|---------|---------------|
| `push(objs, remote)` | Upload to remote | Splits legacy/default |
| `pull(objs, remote)` | Download from remote | Splits legacy/default |
| `status(objs, remote)` | Compare with remote | Splits legacy/default |
| `get_remote_odb(name, hash_name)` | Get remote ODB | Returns specific ODB |

Sources: [dvc/data_cloud.py:157-350]()

---

## Directory Object Storage

### Tree Objects

Directory outputs are stored as "tree" objects containing metadata for all files:

**Tree Structure**:

```mermaid
graph TB
    subgraph "Workspace"
        Dir["dir/<br/>(directory)"]
        File1["dir/foo<br/>(file)"]
        File2["dir/bar<br/>(file)"]
    end
    
    subgraph "Cache"
        TreeFile[".dvc/cache/files/md5/ab/cdef.dir<br/>(tree metadata)"]
        CachedFile1[".dvc/cache/files/md5/12/3456<br/>(foo content)"]
        CachedFile2[".dvc/cache/files/md5/78/9abc<br/>(bar content)"]
    end
    
    Dir -->|"represents"| TreeFile
    File1 -->|"stored as"| CachedFile1
    File2 -->|"stored as"| CachedFile2
    
    TreeFile -.->|"references"| CachedFile1
    TreeFile -.->|"references"| CachedFile2
```

**Tree File Format**:

Tree files (`.dir` extension) contain JSON with entries for each file:

```json
[
  {
    "relpath": "foo",
    "md5": "123456...",
    "size": 1024
  },
  {
    "relpath": "bar", 
    "md5": "789abc...",
    "size": 2048
  }
]
```

### Tree Operations

**Loading Tree from Files**:

```mermaid
sequenceDiagram
    participant Output
    participant Tree
    participant Cache
    
    Output->>Tree: Tree.from_list(files, hash_name)
    Tree->>Tree: digest(with_meta=True)
    Tree-->>Output: Tree object with hash_info
    
    Note over Output: Files already provided,<br/>tree object created in memory
    
    Output->>Cache: Store if needed
```

**Loading Tree from Cache**:

```mermaid
sequenceDiagram
    participant Output
    participant Cache
    participant Tree
    
    Output->>Cache: oload(cache, hash_info)
    Cache->>Cache: Read .dir file
    Cache->>Tree: Parse JSON to Tree
    Tree-->>Output: Tree object
    
    Note over Output: Tree loaded from<br/>cached .dir file
```

Sources: [dvc/output.py:425-440](), [dvc/output.py:912-928]()

---

## Cache Path Resolution

### OID to Path Conversion

The `cache_path` property converts a hash value to its storage location:

**Path Construction**:

```python
cache_path = cache.oid_to_path(hash_info.value)
# Example: "acbd18db4cc2f85cedef654fccc4a4d8"
# Becomes: ".dvc/cache/files/md5/ac/bd18db4cc2f85cedef654fccc4a4d8"
```

**Path Structure**:

| Component | Description | Example |
|-----------|-------------|---------|
| Cache root | `.dvc/cache/files/` | `.dvc/cache/files/` |
| Algorithm dir | Hash algorithm name | `md5/` |
| Prefix dir | First 2 chars of hash | `ac/` |
| Hash file | Remaining hash chars | `bd18db4cc2f85cedef654fccc4a4d8` |

This structure provides:
- **Efficient filesystem operations**: Limits files per directory
- **Algorithm separation**: Different hash types don't conflict
- **Backward compatibility**: Legacy cache uses flat structure

Sources: [dvc/output.py:529-533]()

---

## Integration with Output Lifecycle

### Output State Transitions

```mermaid
stateDiagram-v2
    [*] --> New: Create Output
    New --> Saved: save()
    Saved --> Committed: commit()
    Committed --> CheckedOut: checkout()
    
    state Saved {
        [*] --> ComputeHash
        ComputeHash --> BuildObject
        BuildObject --> StoreInCache
    }
    
    state Committed {
        [*] --> BuildStaging
        BuildStaging --> TransferToCache
        TransferToCache --> RelinkWorkspace
    }
    
    state CheckedOut {
        [*] --> GetFromCache
        GetFromCache --> LinkToWorkspace
        LinkToWorkspace --> SetPermissions
    }
```

**Operation Details**:

1. **save()**: Computes hashes and stores objects in cache
   - Calls `_build()` with target cache
   - Updates `hash_info` and `meta` attributes
   - Stores in `.dvc/cache/files/md5/` for modern hashes

2. **commit()**: Stores workspace changes to cache
   - Rebuilds from workspace
   - Transfers to cache using `otransfer()`
   - Optionally relinks workspace files to cache

3. **checkout()**: Restores files from cache to workspace
   - Gets object from cache via `get_obj()`
   - Links/copies to workspace location
   - Sets executable permissions if needed

Sources: [dvc/output.py:682-727](), [dvc/output.py:752-820](), [dvc/output.py:939-986]()

---

## Summary

**Key Cache System Components**:

| Component | Purpose | Location |
|-----------|---------|----------|
| **CacheManager** | Central cache access | `repo.cache` |
| **HashFileDB** | ODB abstraction | `dvc-data` library |
| **Local cache** | Modern hash storage | `.dvc/cache/files/md5/` |
| **Legacy cache** | Backward compatibility | `.dvc/cache/` |
| **Remote ODB** | Remote storage | Configured remote path |

**Hash Algorithm Handling**:
- DVC 3.x uses `md5` by default
- DVC 2.x compatibility via `md5-dos2unix`
- Remote-specific hashes (etag, checksum) for cloud storage
- Automatic routing to correct ODB based on `hash_name`

**Core Operations**:
- **build()**: Compute hashes and optionally cache
- **transfer()**: Move objects between ODBs
- **checkout()**: Restore files from cache
- **get_obj()**: Load tree/file objects from cache

Sources: [dvc/output.py:1-1064](), [dvc/data_cloud.py:1-356]()

---

# Page: Remote Storage Operations

# Remote Storage Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dvc/config.py](dvc/config.py)
- [dvc/data_cloud.py](dvc/data_cloud.py)
- [dvc/fs/__init__.py](dvc/fs/__init__.py)
- [tests/func/test_remote.py](tests/func/test_remote.py)
- [tests/unit/command/test_status.py](tests/unit/command/test_status.py)
- [tests/unit/fs/test_fs.py](tests/unit/fs/test_fs.py)
- [tests/unit/output/test_load.py](tests/unit/output/test_load.py)
- [tests/unit/remote/test_remote.py](tests/unit/remote/test_remote.py)
- [tests/unit/remote/test_webdav.py](tests/unit/remote/test_webdav.py)
- [tests/unit/remote/test_webhdfs.py](tests/unit/remote/test_webhdfs.py)

</details>



This document describes DVC's remote storage operations system, which enables pushing, pulling, and synchronizing data between local cache and remote storage backends (S3, GCS, Azure, SSH, etc.). The `DataCloud` class coordinates these operations by managing remote configurations and orchestrating data transfers through the object database (ODB) abstraction.

For information about the underlying filesystem abstraction layer, see [Filesystem Abstraction](#3.1). For details on the local cache and ODB structure, see [Cache and Object Database](#3.2). For configuration management details, see [Configuration System](#2.4).

## System Architecture

The remote storage system consists of three primary components: `DataCloud` which manages remote operations, `Remote` which represents a configured remote storage location, and the underlying `HashFileDB` (ODB) which provides content-addressed storage operations.

**Architecture: Remote Storage Components**

```mermaid
graph TB
    subgraph "Repository Layer"
        Repo["Repo<br/>(dvc.repo.Repo)"]
        Config["Config<br/>(dvc.config.Config)"]
    end
    
    subgraph "Remote Management Layer"
        DataCloud["DataCloud<br/>(dvc.data_cloud.DataCloud)"]
        Remote["Remote<br/>(dvc.data_cloud.Remote)"]
    end
    
    subgraph "Storage Layer"
        RemoteODB["remote.odb<br/>(HashFileDB)"]
        LegacyODB["remote.legacy_odb<br/>(HashFileDB)"]
        LocalCache["repo.cache.local<br/>(HashFileDB)"]
    end
    
    subgraph "Filesystem Layer"
        CloudFS["FileSystem<br/>(S3/GCS/Azure/etc)"]
        get_cloud_fs["get_cloud_fs()"]
    end
    
    Repo --> DataCloud
    Repo --> Config
    DataCloud --> Remote
    DataCloud --> LocalCache
    Remote --> RemoteODB
    Remote --> LegacyODB
    Remote --> CloudFS
    Config --> get_cloud_fs
    get_cloud_fs --> CloudFS
    RemoteODB --> CloudFS
```

Sources: [dvc/data_cloud.py:1-356](), [dvc/repo.py](), [dvc/config.py:1-445]()

## Remote Class

The `Remote` class represents a configured remote storage location. It wraps a filesystem and path, providing access to the remote's object database (ODB). Each remote has both a default ODB and a legacy ODB for backward compatibility with older hash algorithms.

**Remote Properties:**

| Property | Type | Description |
|----------|------|-------------|
| `name` | `str` | Remote name from configuration |
| `path` | `str` | Base path in remote filesystem |
| `fs` | `FileSystem` | Filesystem instance for this remote |
| `worktree` | `bool` | Whether this is a worktree remote |
| `index` | Index view | Optional data index view for this remote |
| `odb` | `HashFileDB` | Default ODB using current hash algorithm |
| `legacy_odb` | `HashFileDB` | Legacy ODB for md5-dos2unix hashes |

The `odb` property is cached and lazily constructed based on the remote configuration:

```python
# For worktree remotes: <path>/.dvc/cache/files/<hash_name>
# For regular remotes: <path>/files/<hash_name>
```

Sources: [dvc/data_cloud.py:21-50]()

### Remote ODB Construction

The remote's ODB path differs based on the `worktree` configuration option. Worktree remotes store their cache under `.dvc/cache/files/`, while regular remotes use `files/` directly.

**Remote ODB Path Resolution**

```mermaid
graph LR
    Remote["Remote instance"]
    CheckWorktree{"`worktree?`"}
    WorktreePath["`path + .dvc/cache/files/<algorithm>`"]
    RegularPath["`path + files/<algorithm>`"]
    ODB["HashFileDB<br/>(remote.odb)"]
    
    Remote --> CheckWorktree
    CheckWorktree -->|"true"| WorktreePath
    CheckWorktree -->|"false"| RegularPath
    WorktreePath --> ODB
    RegularPath --> ODB
```

Sources: [dvc/data_cloud.py:31-42](), [dvc/cachemgr.py]()

## DataCloud Class

The `DataCloud` class is the primary interface for remote storage operations. It is instantiated per-repository and coordinates all interactions with remote storage backends. The class provides methods for pushing, pulling, checking status, and resolving remote configurations.

**DataCloud Core Methods:**

| Method | Purpose | Returns |
|--------|---------|---------|
| `get_remote(name)` | Resolve and instantiate a Remote | `Remote` |
| `get_remote_odb(name, hash_name)` | Get remote ODB for specific hash | `HashFileDB` |
| `push(objs, jobs, remote, odb)` | Push objects to remote | `TransferResult` |
| `pull(objs, jobs, remote, odb)` | Pull objects from remote | `TransferResult` |
| `status(objs, jobs, remote, odb)` | Compare local vs remote | `CompareStatusResult` |
| `transfer(src_odb, dest_odb, objs)` | Low-level transfer | `TransferResult` |

Sources: [dvc/data_cloud.py:67-356]()

## Remote Configuration Resolution

Remote configuration is resolved through the `get_cloud_fs()` function, which takes repository configuration and remote parameters, validates them, and returns a filesystem class, resolved configuration, and path.

**Remote Resolution Flow**

```mermaid
graph TB
    Start["get_remote()<br/>(DataCloud)"]
    GetName{"`name specified?`"}
    UseDefault["Use core.remote<br/>from config"]
    GetConfig["get_fs_config()<br/>(dvc.fs)"]
    ResolveRefs["_resolve_remote_refs()"]
    ValidateSchema["Validate against<br/>SCHEMA['remote']"]
    GetCloudFS["get_cloud_fs()"]
    CreateFS["Instantiate<br/>FileSystem"]
    CreateRemote["Create Remote<br/>instance"]
    
    Start --> GetName
    GetName -->|"no"| UseDefault
    GetName -->|"yes"| GetConfig
    UseDefault --> GetConfig
    GetConfig --> ResolveRefs
    ResolveRefs --> ValidateSchema
    ValidateSchema --> GetCloudFS
    GetCloudFS --> CreateFS
    CreateFS --> CreateRemote
```

Sources: [dvc/data_cloud.py:81-109](), [dvc/fs/__init__.py:99-174]()

### Cross-Referenced Remotes

DVC supports cross-referenced remotes using the `remote://` protocol. This allows defining base remotes and deriving others from them with modified settings. The `_resolve_remote_refs()` function recursively resolves these references.

**Example Configuration:**
```ini
['remote "base"']
    url = ssh://server/path
    user = admin

['remote "derived"']
    url = remote://base/subdir
    password = secret
```

The derived remote resolves to:
- URL: `ssh://server/path/subdir`
- User: `admin` (inherited)
- Password: `secret` (overridden)

Sources: [dvc/fs/__init__.py:113-143]()

## Transfer Operations

Transfer operations (push, pull, status) follow a common pattern: split objects by hash algorithm (legacy vs default), obtain appropriate ODBs, and perform transfers with progress tracking.

**Transfer Operation Pattern**

```mermaid
graph TB
    Start["push/pull/status()"]
    SplitHashes["_split_legacy_hash_infos()<br/>Separate legacy from default"]
    ProcessLegacy{"`legacy hashes?`"}
    GetLegacyODB["get_remote_odb()<br/>hash_name='md5-dos2unix'"]
    LegacyTransfer["_push/_pull/_status<br/>with legacy ODB"]
    ProcessDefault{"`default hashes?`"}
    GetDefaultODB["get_remote_odb()<br/>hash_name='md5'"]
    DefaultTransfer["_push/_pull/_status<br/>with default ODB"]
    MergeResults["Merge TransferResult/<br/>CompareStatusResult"]
    
    Start --> SplitHashes
    SplitHashes --> ProcessLegacy
    ProcessLegacy -->|"yes"| GetLegacyODB
    GetLegacyODB --> LegacyTransfer
    ProcessLegacy -->|"no"| ProcessDefault
    LegacyTransfer --> ProcessDefault
    ProcessDefault -->|"yes"| GetDefaultODB
    GetDefaultODB --> DefaultTransfer
    DefaultTransfer --> MergeResults
    ProcessDefault -->|"no"| MergeResults
```

Sources: [dvc/data_cloud.py:168-328]()

### Push Operation

The `push()` method transfers objects from local cache to remote storage. It handles both default and legacy hash algorithms, showing progress and validating transfers.

**Push Implementation Details:**
- Splits hash infos by algorithm type [dvc/data_cloud.py:186-187]()
- Selects appropriate local cache (legacy vs default) [dvc/data_cloud.py:209-212]()
- Creates progress callback with destination description [dvc/data_cloud.py:213-216]()
- Transfers with validation and cache ODB reference [dvc/data_cloud.py:217-226]()

The actual transfer is delegated to `dvc_data.hashfile.transfer.transfer()`, which:
1. Validates status against cache
2. Transfers missing objects
3. Updates destination index
4. Reports transferred and failed objects

Sources: [dvc/data_cloud.py:168-227]()

### Pull Operation

The `pull()` method transfers objects from remote storage to local cache. It mirrors the push operation but in reverse direction.

**Pull vs Push Differences:**

| Aspect | Push | Pull |
|--------|------|------|
| Source ODB | `cache` (local) | `odb` (remote) |
| Destination ODB | `odb` (remote) | `cache` (local) |
| Progress message | "Pushing to {remote}" | "Fetching from {remote}" |
| Transfer params | `dest_index`, `callback` | `src_index`, `verify`, `callback` |
| Verification | Not performed | `odb.verify` flag used |

Sources: [dvc/data_cloud.py:228-288]()

### Status Operation

The `status()` method compares local cache against remote storage without transferring data. It returns which objects are in sync, missing, new, or deleted.

**CompareStatusResult Structure:**
```python
CompareStatusResult(
    ok=set(),       # Objects present in both
    missing=set(),  # Objects missing from both
    new=set(),      # Objects only in local cache
    deleted=set()   # Objects only in remote
)
```

The status operation uses `dvc_data.hashfile.status.compare_status()` which efficiently checks existence in both ODBs without downloading data.

Sources: [dvc/data_cloud.py:290-350]()

## Legacy Hash Support

DVC maintains backward compatibility with the legacy `md5-dos2unix` hash algorithm. The `_split_legacy_hash_infos()` function separates objects by hash algorithm, enabling parallel processing.

**Hash Algorithm Classification:**

```mermaid
graph LR
    HashInfos["Iterable[HashInfo]"]
    Split["_split_legacy_hash_infos()"]
    Legacy["legacy: set[HashInfo]<br/>(md5-dos2unix, md5, etc)"]
    Default["default: set[HashInfo]<br/>(current algorithm)"]
    
    HashInfos --> Split
    Split --> Legacy
    Split --> Default
```

**Legacy Hash Names:**
- `md5-dos2unix` - Legacy default hash
- `md5` - Standard MD5 (legacy context)

When legacy hashes are detected, operations use the `legacy_odb` property of the cache and remote, ensuring correct storage locations.

Sources: [dvc/data_cloud.py:52-64](), [dvc/cachemgr.py]()

## Error Handling and Validation

The remote storage system defines specific exception types and validation patterns to handle common error scenarios.

**Remote Exception Hierarchy:**

```mermaid
graph TB
    ConfigError["ConfigError<br/>(dvc.config)"]
    RemoteConfigError["RemoteConfigError"]
    NoRemoteError["NoRemoteError"]
    RemoteNotFoundError["RemoteNotFoundError"]
    
    ConfigError --> RemoteConfigError
    RemoteConfigError --> NoRemoteError
    RemoteConfigError --> RemoteNotFoundError
```

**Common Error Scenarios:**

| Error Type | Condition | Message Pattern |
|------------|-----------|-----------------|
| `NoRemoteError` | No default remote configured | "no remote specified... Setup default remote..." |
| `NoRemoteError` | No remotes defined | "no remote specified... Create a default remote..." |
| `RemoteNotFoundError` | Named remote not found | "remote '{name}' doesn't exist" |
| `RemoteConfigError` | Unsupported configuration | "worktree remotes require version_aware cloud" |

The `_log_missing()` method logs warnings when objects are missing from both local and remote storage, indicating potential data loss.

Sources: [dvc/config.py:32-42](), [dvc/data_cloud.py:111-124](), [dvc/data_cloud.py:143-155]()

## URL Resolution

The `get_url_for()` method converts a checksum to its remote URL, useful for generating shareable links to remote objects.

**URL Generation Flow:**
1. Get remote ODB via `get_remote_odb()` [dvc/data_cloud.py:353]()
2. Convert checksum to path via `odb.oid_to_path()` [dvc/data_cloud.py:354]()
3. Unstrip protocol via `fs.unstrip_protocol()` [dvc/data_cloud.py:355]()

This produces fully qualified URLs like:
- `s3://bucket/files/md5/ab/cdef123456...`
- `gs://bucket/files/md5/ab/cdef123456...`
- `ssh://user@host/path/files/md5/ab/cdef123456...`

Sources: [dvc/data_cloud.py:352-356]()

## Worktree Remotes

Worktree remotes are DVC repositories used as remote storage. They require `version_aware` filesystem support and store data in the standard `.dvc/cache` structure.

**Worktree Configuration Validation:**
- If `worktree=true` and `version_aware=false`, raises `RemoteConfigError` [dvc/data_cloud.py:97-99]()
- If `worktree=true` and `version_aware` is unset, defaults to `true` [dvc/data_cloud.py:100-101]()

Worktree remotes enable using one DVC repository as the storage backend for another, useful for:
- Sharing data between related projects
- Using a central repository as a cache
- Multi-stage data pipelines across repositories

Sources: [dvc/data_cloud.py:94-101]()

## Integration with Repository

The `DataCloud` instance is accessed via `repo.cloud` and integrates with the repository's configuration and cache systems.

**DataCloud Repository Integration:**

```mermaid
graph TB
    Repo["Repo instance"]
    Cloud["repo.cloud<br/>(DataCloud)"]
    Config["repo.config"]
    Cache["repo.cache"]
    DataIndex["repo.data_index"]
    
    Repo --> Cloud
    Cloud --> Config
    Cloud --> Cache
    Cloud --> DataIndex
    
    Config -->|"remote configs"| Cloud
    Cache -->|"local ODB"| Cloud
    DataIndex -->|"index view"| Cloud
```

The repository's `data_index` provides views for each remote, enabling efficient status checks and transfer optimization.

Sources: [dvc/data_cloud.py:78-109](), [dvc/repo/__init__.py]()

---

# Page: State Tracking

# State Tracking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dvc/utils/__init__.py](dvc/utils/__init__.py)
- [dvc/utils/fs.py](dvc/utils/fs.py)
- [tests/func/test_state.py](tests/func/test_state.py)
- [tests/func/test_utils.py](tests/func/test_utils.py)
- [tests/unit/utils/test_fs.py](tests/unit/utils/test_fs.py)
- [tests/unit/utils/test_utils.py](tests/unit/utils/test_utils.py)

</details>



## Purpose and Scope

State tracking in DVC provides efficient file change detection and checksum caching to avoid redundant hash computations during DVC operations. The state system maintains a persistent database that tracks file metadata (inode, mtime, size) and their corresponding checksums, enabling DVC to quickly determine if a file has changed without recomputing expensive hash operations.

This document covers the state database architecture, hash computation utilities, link tracking, and state management lifecycle. For information about the content-addressed storage system that consumes these checksums, see [Cache and Object Database](#3.2). For details on how outputs use state tracking, see [Stage and Output System](#2.2).

## State Class Overview

The state tracking system is built around the `State` class from the `dvc-data` library. This class maintains a database that maps file paths to their checksums and metadata, serving as a performance optimization layer for DVC operations.

### Initialization and Core Responsibilities

```mermaid
graph TB
    subgraph "State Initialization"
        Repo["Repo"]
        State["State(root_dir, tmp_dir, dvcignore)"]
        DB["SQLite Database<br/>.dvc/tmp/state"]
    end
    
    subgraph "Core Operations"
        Save["save(path, fs, hash_info)"]
        Get["get(path, fs)"]
        Links["Link Management"]
    end
    
    subgraph "Use Cases"
        HashCache["Hash Caching"]
        ChangeDetection["Change Detection"]
        LinkTracking["Link Tracking"]
    end
    
    Repo --> State
    State --> DB
    
    State --> Save
    State --> Get
    State --> Links
    
    Save --> HashCache
    Get --> ChangeDetection
    Links --> LinkTracking
```

**Sources:** [tests/func/test_state.py:8-27]()

The `State` class is initialized with three parameters:
- `root_dir`: The DVC repository root directory
- `tmp_dir`: The temporary directory where the state database is stored
- `dvcignore`: The dvcignore patterns to exclude files from tracking

### State Database Schema

The state database uses SQLite to persist file state information. Each entry maps file metadata to hash information:

| Field | Purpose |
|-------|---------|
| Path | File path (relative or absolute) |
| Inode | File system inode number for quick comparison |
| Mtime | File modification time |
| Size | File size in bytes |
| Hash Type | Algorithm used (md5, sha256, etc.) |
| Hash Value | Computed checksum |

**Sources:** [tests/func/test_state.py:8-27]()

## Hash Computation Utilities

DVC provides utility functions for computing hashes of various data types. These functions are used throughout the codebase to generate checksums for files, directories, and metadata.

### Hash Function Hierarchy

```mermaid
graph LR
    subgraph "Hash Computation Functions"
        BytesHash["bytes_hash(byts, typ)"]
        DictHash["dict_hash(d, typ, exclude)"]
        DictMD5["dict_md5(d, **kwargs)"]
        DictSHA256["dict_sha256(d, **kwargs)"]
    end
    
    subgraph "Usage Context"
        FileHash["File Checksums"]
        MetaHash["Metadata Checksums"]
        StageHash["Stage Checksums"]
    end
    
    DictHash --> BytesHash
    DictMD5 --> DictHash
    DictSHA256 --> DictHash
    
    BytesHash --> FileHash
    DictHash --> MetaHash
    DictHash --> StageHash
```

**Sources:** [dvc/utils/__init__.py:21-51]()

### Hash Function Details

#### bytes_hash()

Computes a hash from raw bytes using the specified algorithm:

```python
def bytes_hash(byts, typ):
    hasher = getattr(hashlib, typ)(usedforsecurity=False)
    hasher.update(byts)
    return hasher.hexdigest()
```

**Sources:** [dvc/utils/__init__.py:21-24]()

#### dict_hash()

Computes a deterministic hash from a dictionary by:
1. Filtering out excluded keys
2. Converting to JSON with sorted keys
3. Encoding as UTF-8 bytes
4. Computing hash using specified algorithm

```python
def dict_hash(d, typ, exclude=()):
    filtered = dict_filter(d, exclude)
    byts = json.dumps(filtered, sort_keys=True).encode("utf-8")
    return bytes_hash(byts, typ)
```

This function supports excluding specific keys, which is useful for computing stable hashes that ignore volatile fields like timestamps or metrics.

**Sources:** [dvc/utils/__init__.py:27-43]()

#### dict_md5() and dict_sha256()

Convenience wrappers for common hash types:

```python
def dict_md5(d, **kwargs):
    return dict_hash(d, "md5", **kwargs)

def dict_sha256(d, **kwargs):
    return dict_hash(d, "sha256", **kwargs)
```

These are commonly used for computing stage checksums and validating pipeline reproducibility.

**Sources:** [dvc/utils/__init__.py:46-51]()

## State Save and Retrieval Operations

The state system provides two primary operations for managing file state: saving and retrieving.

### State Save Operation

```mermaid
sequenceDiagram
    participant Output
    participant State
    participant FS as "FileSystem"
    participant DB as "State Database"
    
    Output->>FS: Compute file hash
    FS-->>Output: hash_info
    Output->>State: save(path, fs, hash_info)
    State->>FS: Get file metadata (inode, mtime, size)
    FS-->>State: metadata
    State->>DB: INSERT/UPDATE (path, metadata, hash_info)
    DB-->>State: Success
```

**Sources:** [tests/func/test_state.py:13-16]()

The `save()` method stores the association between a file's current state (inode, mtime, size) and its computed checksum. This allows future operations to skip hash computation if the file metadata hasn't changed.

### State Get Operation

```mermaid
sequenceDiagram
    participant Output
    participant State
    participant FS as "FileSystem"
    participant DB as "State Database"
    
    Output->>State: get(path, fs)
    State->>FS: Get current file metadata
    FS-->>State: current_metadata
    State->>DB: SELECT hash_info WHERE path matches
    DB-->>State: stored_metadata, hash_info
    State->>State: Compare stored vs current metadata
    alt Metadata matches
        State-->>Output: (metadata, hash_info)
    else Metadata changed
        State-->>Output: (None, None)
    end
```

**Sources:** [tests/func/test_state.py:16-22]()

The `get()` method returns a tuple `(metadata, hash_info)`. If the file's current metadata matches what's stored in the database, it returns the cached hash. Otherwise, it returns `(None, None)`, indicating the hash needs to be recomputed.

### Change Detection Example

The state system efficiently detects file changes:

1. File initially tracked with content "foo content"
2. State saves hash_info for the file
3. File content changes to "1"
4. State.get() detects change by comparing metadata
5. Returns (None, None) to signal recomputation needed
6. New hash computed and saved

**Sources:** [tests/func/test_state.py:18-26]()

## Link Tracking

The state system tracks "links" - files that DVC manages in the workspace. This enables operations like garbage collection and validation.

### Link Management Operations

```mermaid
graph TB
    subgraph "Link Operations"
        Links["state.links<br/>Property"]
        RemoveLinks["remove_links(paths, fs)"]
        GetUnused["get_unused_links(used, fs)"]
    end
    
    subgraph "Use Cases"
        GC["Garbage Collection"]
        Validation["Workspace Validation"]
        Cleanup["Cleanup Operations"]
    end
    
    Links --> RemoveLinks
    Links --> GetUnused
    
    RemoveLinks --> Cleanup
    GetUnused --> GC
    GetUnused --> Validation
```

**Sources:** [tests/func/test_state.py:49-71]()

### Link Tracking Details

| Method | Purpose | Returns |
|--------|---------|---------|
| `state.links` | Access all tracked links | Set of file paths |
| `remove_links(paths, fs)` | Remove specified paths from tracking | None |
| `get_unused_links(used_paths, fs)` | Find links not in used_paths | Set of unused paths |

The link tracking system maintains which files are part of DVC-managed outputs. When files are added via `dvc add` or created by pipeline stages, they're registered as links.

**Example Usage:**

```python
# After dvc add
assert len(dvc.state.links) == 2  # Two files tracked

# Remove specific links
dvc.state.remove_links(["foo", "bar"], dvc.fs)
assert len(dvc.state.links) == 0  # No files tracked

# Find unused links for cleanup
used = [os.path.join(dvc.root_dir, "foo")]
unused = dvc.state.get_unused_links(used, dvc.fs)
# Returns {"bar"} - the file not in used list
```

**Sources:** [tests/func/test_state.py:49-71]()

## State Database Management

### Row Limit and Cleanup

The state database has a configurable row limit to prevent unbounded growth. When the limit is exceeded, DVC performs cleanup and vacuum operations.

```mermaid
stateDiagram-v2
    [*] --> Normal
    Normal --> CheckLimit: save() called
    CheckLimit --> Normal: Below limit
    CheckLimit --> Cleanup: Exceeds row_limit
    Cleanup --> Vacuum: Remove old entries
    Vacuum --> Normal: Database compacted
```

**Sources:** [tests/func/test_state.py:29-39]()

**Configuration:**

```python
dvc.config["state"]["row_limit"] = 10
```

This configuration controls the maximum number of entries in the state database. When exceeded, DVC:
1. Removes least-recently-used entries
2. Performs SQLite VACUUM to reclaim space
3. Continues normal operation

**Sources:** [tests/func/test_state.py:29-39]()

### State Database Location

The state database is stored in the DVC temporary directory:

```
.dvc/
└── tmp/
    └── state
        └── <database-files>
```

This location ensures the state database doesn't interfere with Git operations and can be safely cleaned if needed.

## Integration with DVC Operations

### State in the Add Operation Flow

```mermaid
sequenceDiagram
    participant User
    participant Add as "dvc add"
    participant Output
    participant HashFileDB
    participant State
    
    User->>Add: dvc add data.csv
    Add->>Output: Create Output object
    Output->>State: get(data.csv, fs)
    State-->>Output: (None, None) - no cache
    Output->>HashFileDB: Compute hash
    HashFileDB-->>Output: hash_info
    Output->>State: save(data.csv, fs, hash_info)
    Output->>HashFileDB: add() - store in cache
```

**Sources:** [tests/func/test_state.py:8-27]()

### State in the Status Operation Flow

```mermaid
sequenceDiagram
    participant User
    participant Status as "dvc status"
    participant Output
    participant State
    
    User->>Status: dvc status
    Status->>Output: Check each output
    Output->>State: get(output.path, fs)
    alt Cache hit
        State-->>Output: (metadata, hash_info)
        Output->>Output: Compare with saved hash_info
    else Cache miss
        State-->>Output: (None, None)
        Output->>Output: Compute new hash
    end
    Output-->>Status: Changed/Unchanged
```

### Performance Implications

The state system provides significant performance benefits:

| Operation | Without State | With State Cache Hit |
|-----------|---------------|---------------------|
| File hash check | Full hash computation | Metadata comparison only |
| Directory status | Hash all files | Check metadata for unchanged files |
| Large file validation | Minutes | Milliseconds |

The state cache is especially critical for:
- Large files (multi-GB)
- Directories with many files
- Frequent `dvc status` calls
- CI/CD pipelines checking reproducibility

## State and Filesystem Abstraction

The state system is filesystem-aware through the `fs` parameter passed to its methods. This enables state tracking across different filesystem types.

### Filesystem-Specific State Tracking

```mermaid
graph LR
    subgraph "State API"
        SaveMethod["state.save(path, fs, hash_info)"]
        GetMethod["state.get(path, fs)"]
    end
    
    subgraph "Filesystem Types"
        LocalFS["LocalFileSystem"]
        DVCFS["DVCFileSystem"]
        GitFS["GitFileSystem"]
        RemoteFS["Remote Filesystems"]
    end
    
    SaveMethod --> LocalFS
    SaveMethod --> DVCFS
    SaveMethod --> GitFS
    SaveMethod --> RemoteFS
    
    GetMethod --> LocalFS
    GetMethod --> DVCFS
    GetMethod --> GitFS
    GetMethod --> RemoteFS
```

The filesystem parameter allows state tracking to work correctly with:
- Local workspace files
- Files in DVC cache
- Files in Git history
- Files on remote storage

For more details on the filesystem abstraction, see [Filesystem Abstraction](#3.1).

**Sources:** [tests/func/test_state.py:8-27]()

## Path Resolution Utilities

DVC includes utilities for resolving and validating paths used in state tracking.

### Symlink Detection

```mermaid
graph TB
    ContainsSymlink["contains_symlink_up_to(path, base_path)"]
    
    CheckPath["Check if path contains base_path"]
    PathEquals["path == base_path?"]
    IsSymlink["Is path a symlink?"]
    RecurseUp["Check parent directory"]
    
    ContainsSymlink --> CheckPath
    CheckPath -->|Not contained| Exception["BasePathNotInCheckedPathException"]
    CheckPath -->|Contained| PathEquals
    PathEquals -->|Yes| ReturnFalse["Return False"]
    PathEquals -->|No| IsSymlink
    IsSymlink -->|Yes| ReturnTrue["Return True"]
    IsSymlink -->|No| RecurseUp
    RecurseUp --> PathEquals
```

**Sources:** [dvc/utils/fs.py:23-38](), [tests/unit/utils/test_fs.py:16-72]()

The `contains_symlink_up_to()` function checks if any component of a path is a symlink. This is important because:
- DVC cannot reliably track files inside symlinked directories
- File metadata (inode) may not be stable across symlinks
- State tracking requires reliable path resolution

**Usage:**

```python
from dvc.utils.fs import contains_symlink_up_to

# Check if path contains symlinks
if contains_symlink_up_to("/repo/data/file.csv", "/repo"):
    raise DvcException("Cannot track files inside symlinked directories")
```

### Path Checking

The `path_isin()` function determines if a path is inside another path:

```python
from dvc.utils.fs import path_isin

# Returns True if child is inside parent
if path_isin("/repo/data/file.csv", "/repo/data"):
    # File is inside the data directory
    pass
```

This utility is used to validate paths before state tracking operations.

**Sources:** [dvc/utils/fs.py:75-83](), [tests/unit/utils/test_fs.py:93-131]()

## State Lifecycle in Repository Operations

### Repository Initialization

When a DVC repository is initialized or opened, the state system is set up:

```mermaid
graph TB
    RepoInit["Repo.__init__()"]
    StateInit["State(root_dir, tmp_dir, dvcignore)"]
    LoadLinks["Load existing links"]
    ValidateDB["Validate database integrity"]
    
    RepoInit --> StateInit
    StateInit --> LoadLinks
    LoadLinks --> ValidateDB
```

### Operation Lock and State Reset

DVC operations that modify state use a locking mechanism with state invalidation. From the high-level architecture diagrams, operations call `_reset()` to clear cached state before and after operations.

**Sources:** Referenced in high-level Diagram 5: Concurrency and State Management

### State Persistence

State information persists across DVC operations through the SQLite database. The database is:
- Created on first use
- Automatically maintained during operations
- Cleaned up based on row_limit configuration
- Preserved between DVC commands

## Summary

The state tracking system provides three core capabilities:

1. **Hash Caching**: Stores checksums with file metadata to avoid redundant computation
2. **Change Detection**: Efficiently determines if files have changed by comparing metadata
3. **Link Management**: Tracks which files are managed by DVC for validation and cleanup

Key components:

| Component | File/Module | Purpose |
|-----------|-------------|---------|
| State class | dvc_data.hashfile.state | Core state tracking |
| Hash utilities | dvc/utils/__init__.py | Checksum computation |
| Path utilities | dvc/utils/fs.py | Path validation |
| State database | .dvc/tmp/state | Persistent storage |

The state system integrates with all DVC operations that need to verify file integrity, detect changes, or track managed files, providing significant performance improvements for large-scale data versioning.

**Sources:** [tests/func/test_state.py:1-72](), [dvc/utils/__init__.py:21-51](), [dvc/utils/fs.py:1-84]()

---

# Page: Pipeline Operations

# Pipeline Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [dvc/output.py](dvc/output.py)
- [dvc/repo/index.py](dvc/repo/index.py)
- [dvc/repo/reproduce.py](dvc/repo/reproduce.py)
- [dvc/repo/run.py](dvc/repo/run.py)
- [dvc/repo/stage.py](dvc/repo/stage.py)
- [dvc/stage/__init__.py](dvc/stage/__init__.py)
- [dvc/stage/run.py](dvc/stage/run.py)
- [pyproject.toml](pyproject.toml)
- [tests/func/test_commit.py](tests/func/test_commit.py)
- [tests/func/test_lockfile.py](tests/func/test_lockfile.py)
- [tests/func/test_repo_index.py](tests/func/test_repo_index.py)
- [tests/func/test_stage.py](tests/func/test_stage.py)
- [tests/func/test_stage_load.py](tests/func/test_stage_load.py)
- [tests/unit/repo/test_repo.py](tests/unit/repo/test_repo.py)
- [tests/unit/repo/test_reproduce.py](tests/unit/repo/test_reproduce.py)
- [tests/unit/stage/test_run.py](tests/unit/stage/test_run.py)

</details>



This page provides an overview of DVC's pipeline definition and execution capabilities. It covers the core concepts, stage types, execution mechanisms, and state management that enable DVC to track and reproduce computational workflows.

For specific operations, see:
- [Adding and Tracking Data](#4.1) for `dvc add` operations
- [Importing Data](#4.2) for `dvc import` and `dvc import-url` operations  
- [Running and Reproducing Pipelines](#4.3) for `dvc run` and `dvc reproduce` operations
- [External Repository Integration](#4.4) for working with external repositories

For information about the underlying stage and output abstractions, see [Stage and Output System](#2.2). For stage collection and dependency graph construction, see [Index and Graph System](#2.3).

## Core Concepts

DVC pipelines are composed of **stages** that define computational steps with their inputs (**dependencies**) and outputs. The pipeline system tracks these relationships to enable reproduction, caching, and change detection.

### Stage-Dependency-Output Model

```mermaid
graph LR
    subgraph "Stage Components"
        Stage["Stage<br/>(dvc/stage/__init__.py)"]
        Cmd["cmd: str<br/>Command to execute"]
        Deps["deps: list[Dependency]<br/>Input dependencies"]
        Outs["outs: list[Output]<br/>Output artifacts"]
    end
    
    subgraph "Dependency Types"
        FileDep["File/Directory<br/>Dependency"]
        ParamsDep["ParamsDependency<br/>Parameter files"]
        RepoDep["RepoDependency<br/>External DVC repos"]
    end
    
    subgraph "Output Types"
        CachedOut["Cached Output<br/>cache=true"]
        MetricOut["Metric Output<br/>metric=true"]
        PlotOut["Plot Output<br/>plot=true"]
        PersistOut["Persist Output<br/>persist=true"]
    end
    
    Stage --> Cmd
    Stage --> Deps
    Stage --> Outs
    
    Deps --> FileDep
    Deps --> ParamsDep
    Deps --> RepoDep
    
    Outs --> CachedOut
    Outs --> MetricOut
    Outs --> PlotOut
    Outs --> PersistOut
```

Sources: [dvc/stage/__init__.py:129-165](), [dvc/output.py:281-309](), [dvc/dependency/__init__.py]()

### Stage States

A stage can be in various states that determine whether it needs to be executed:

| State | Description | Detection Method |
|-------|-------------|------------------|
| **Changed** | Stage definition, dependencies, or outputs have changed | `Stage.changed()` [dvc/stage/__init__.py:361-373]() |
| **Frozen** | Stage is locked and will not be reproduced | `Stage.frozen` attribute [dvc/stage/__init__.py:159]() |
| **Callback** | Stage runs on every reproduction (no deps/outs) | `Stage.is_callback` [dvc/stage/__init__.py:244-249]() |
| **Cached** | Stage results are available in run cache | `RunCache.restore()` [dvc/stage/run.py:174]() |

Sources: [dvc/stage/__init__.py:301-373](), [dvc/stage/run.py:166-183]()

## Stage Types

DVC supports two primary stage types with different purposes and storage formats:

### Stage Type Comparison

```mermaid
graph TB
    subgraph "Stage Type Hierarchy"
        BaseStage["Stage<br/>(dvc/stage/__init__.py:129)"]
        SingleStage["Stage<br/>Single-stage files (.dvc)"]
        PipelineStage["PipelineStage<br/>Pipeline files (dvc.yaml)"]
    end
    
    subgraph "File Formats"
        DvcFile[".dvc files<br/>SingleStageFile"]
        YamlFile["dvc.yaml<br/>ProjectFile"]
        LockFile["dvc.lock<br/>Lockfile"]
    end
    
    subgraph "Stage Characteristics"
        DataSource["Data Source<br/>cmd=None"]
        Computational["Computational<br/>cmd!=None"]
        Import["Import<br/>1 dep, 1 out, no cmd"]
    end
    
    BaseStage --> SingleStage
    BaseStage --> PipelineStage
    
    SingleStage --> DvcFile
    PipelineStage --> YamlFile
    YamlFile --> LockFile
    
    BaseStage --> DataSource
    BaseStage --> Computational
    DataSource --> Import
```

Sources: [dvc/stage/__init__.py:129](), [dvc/stage/params.py](), [dvc/dvcfile.py]()

### Data Source Stages

Data source stages are created by `dvc add`, `dvc import`, or `dvc import-url` and have no command. They track data artifacts without defining how to generate them.

**Key properties:**
- `Stage.is_data_source` returns `True` when `cmd is None` [dvc/stage/__init__.py:239-241]()
- `Stage.is_import` identifies import-specific stages [dvc/stage/__init__.py:252-254]()
- Stored in `.dvc` files for `dvc add` operations
- Do not compute stage MD5 for simple `dvc add` [dvc/stage/__init__.py:483-490]()

### Computational Stages

Computational stages execute commands and define how outputs are generated from dependencies. Created by `dvc run` or defined in `dvc.yaml`.

**Key properties:**
- Have a `cmd` field defining the command to execute
- Support run caching for reproducibility [dvc/stage/run.py:166-183]()
- Compute stage MD5 from stage definition [dvc/stage/utils.py:compute_md5]()
- Can have multiple dependencies and outputs

Sources: [dvc/stage/__init__.py:239-249](), [dvc/stage/run.py:139-183]()

## Pipeline Definition

Pipelines are defined in two file formats, each serving different use cases:

### File Format Structure

**SingleStageFile (.dvc files):**
```yaml
# Generated by dvc add or dvc import-url
outs:
- path: data.csv
  md5: 5d41402abc4b2a76b9719d911017c592
  size: 1234
```

**ProjectFile (dvc.yaml + dvc.lock):**
```yaml
# dvc.yaml - stage definitions
stages:
  preprocess:
    cmd: python preprocess.py
    deps:
    - raw_data.csv
    outs:
    - processed_data.csv
    
# dvc.lock - execution state
stages:
  preprocess:
    cmd: python preprocess.py
    deps:
    - path: raw_data.csv
      md5: abc123...
    outs:
    - path: processed_data.csv
      md5: def456...
```

Sources: [dvc/dvcfile.py](), [tests/func/test_lockfile.py:18-24]()

### Stage Creation Flow

```mermaid
sequenceDiagram
    participant User
    participant StageLoad["StageLoad<br/>(dvc/repo/stage.py)"]
    participant CreateStage["create_stage()<br/>(dvc/stage/__init__.py)"]
    participant Stage["Stage/PipelineStage"]
    participant DvcFile["DvcFile"]
    
    User->>StageLoad: create(cmd, deps, outs)
    StageLoad->>CreateStage: create_stage(cls, repo, path, **kwargs)
    CreateStage->>CreateStage: validate paths and arguments
    CreateStage->>CreateStage: fill_stage_outputs()
    CreateStage->>CreateStage: fill_stage_dependencies()
    CreateStage->>CreateStage: check_circular_dependency()
    CreateStage->>Stage: __init__(repo, path, cmd, deps, outs)
    Stage-->>StageLoad: stage instance
    StageLoad->>DvcFile: stage.dump()
    DvcFile-->>User: stage persisted
```

Sources: [dvc/repo/stage.py:146-199](), [dvc/stage/__init__.py:83-102](), [dvc/stage/utils.py:fill_stage_outputs]()

## Pipeline Execution

Pipeline execution involves running stages, saving their state, and managing output artifacts.

### Stage Execution Lifecycle

```mermaid
stateDiagram-v2
    [*] --> ValidateStage
    ValidateStage --> CheckCache: Run cache enabled
    ValidateStage --> RemoveOutputs: No cache / force
    
    CheckCache --> RestoreFromCache: Cache hit
    CheckCache --> RemoveOutputs: Cache miss
    
    RestoreFromCache --> [*]: Skip execution
    
    RemoveOutputs --> ExecuteCommand
    ExecuteCommand --> SaveDependencies
    SaveDependencies --> SaveOutputs
    SaveOutputs --> CommitToCache: cache=true
    SaveOutputs --> ComputeMD5: cache=false
    
    CommitToCache --> UpdateStageFile
    ComputeMD5 --> UpdateStageFile
    
    UpdateStageFile --> [*]
```

Sources: [dvc/stage/__init__.py:586-625](), [dvc/stage/run.py:166-183]()

### Run Operation

The `Stage.run()` method orchestrates execution: [dvc/stage/__init__.py:586-625]()

1. **Remove existing outputs** (if not frozen/persistent) [dvc/stage/__init__.py:376-384]()
2. **Sync imports** for import stages [dvc/stage/__init__.py:598-599]()
3. **Execute command** for computational stages [dvc/stage/__init__.py:600-601]()
4. **Save stage state** (dependencies and outputs) [dvc/stage/__init__.py:492-526]()
5. **Commit outputs to cache** [dvc/stage/__init__.py:548-561]()

**Command execution details** [dvc/stage/run.py:139-154]():
```python
def cmd_run(stage, dry=False, run_env=None):
    logger.info("Running stage '%s':", stage.addressing)
    commands = _enforce_cmd_list(stage.cmd)
    kwargs = prepare_kwargs(stage, run_env=run_env)
    executable = get_executable()  # Shell to use
    
    for cmd in commands:
        display_command(cmd)
        if not dry:
            _run(executable, cmd, **kwargs)
```

Sources: [dvc/stage/run.py:78-154](), [dvc/stage/__init__.py:586-625]()

### Output Saving and Caching

Output saving involves computing hashes and transferring data to cache:

```mermaid
graph TD
    SaveOut["Output.save()<br/>(dvc/output.py:682-728)"]
    Build["build()<br/>Compute hashes"]
    Cache["Transfer to Cache<br/>otransfer()"]
    Ignore["Add to .gitignore"]
    
    SaveOut --> Ignore
    SaveOut --> Build
    Build --> Cache
    
    Build --> CheckEmpty["Check if empty<br/>warn if so"]
    Build --> VerifyMetric["verify_metric()<br/>for metrics"]
    Build --> BuildODB["_build(cache, path, fs)"]
    
    BuildODB --> ComputeHashes["Compute MD5/etag<br/>dvc_data.hashfile.build"]
    ComputeHashes --> TreeDigest["tree.digest()<br/>for directories"]
    
    Cache --> LinkToWorkspace["Checkout/relink<br/>if needed"]
```

Sources: [dvc/output.py:682-728](), [dvc/output.py:538-565](), [dvc/stage/__init__.py:512-526]()

## Pipeline Reproduction

Reproduction executes stages in dependency order, respecting the pipeline graph and skipping unchanged stages.

### Reproduction Flow

```mermaid
graph TB
    ReproduceEntry["reproduce()<br/>(dvc/repo/reproduce.py:210)"]
    CollectStages["collect_stages()<br/>Target stages"]
    BuildGraph["get_active_graph()<br/>Exclude frozen stages"]
    PlanRepro["plan_repro()<br/>DFS post-order"]
    ExecuteStages["_reproduce()<br/>Execute in order"]
    
    ReproduceEntry --> CollectStages
    CollectStages --> BuildGraph
    BuildGraph --> PlanRepro
    PlanRepro --> ExecuteStages
    
    ExecuteStages --> CheckChanged{"Stage.changed()?"}
    CheckChanged -->|Yes| RunStage["Stage.reproduce()"]
    CheckChanged -->|No| SkipStage["Skip stage"]
    
    RunStage --> UpdateState["Stage.dump()"]
    RunStage --> HandleError{"Error?"}
    HandleError -->|fail| AbortRepro["Abort"]
    HandleError -->|keep-going| SkipDeps["Skip dependents"]
    HandleError -->|ignore| Continue["Continue"]
```

Sources: [dvc/repo/reproduce.py:210-248](), [dvc/repo/reproduce.py:158-206](), [dvc/repo/reproduce.py:65-109]()

### Change Detection

Stages determine if they need to run by checking multiple conditions [dvc/stage/__init__.py:301-373]():

1. **Stage definition changed** - Compare stage MD5 [dvc/stage/__init__.py:354-358]()
2. **Dependencies changed** - Check dependency status [dvc/stage/__init__.py:301-335]()
3. **Outputs changed** - Verify output state [dvc/stage/__init__.py:337-352]()

**Change detection logic:**
```python
def changed(self, allow_missing: bool = False, upstream: Optional[list] = None) -> bool:
    is_changed = (
        self.changed_stage()  # Stage definition MD5
        or self.changed_deps(allow_missing, upstream)  # Dependency state
        or self.changed_outs(allow_missing)  # Output state
    )
    return is_changed
```

Sources: [dvc/stage/__init__.py:301-373](), [dvc/output.py:599-642]()

### Execution Order Planning

The reproduction planner uses graph algorithms to determine execution order [dvc/repo/reproduce.py:65-109]():

```python
def plan_repro(
    graph: "DiGraph",
    stages: Optional[list["T"]] = None,
    pipeline: bool = False,
    downstream: bool = False,
) -> list["T"]:
    """Derive evaluation order using DFS post-order traversal."""
    import networkx as nx
    
    sub = get_subgraph(graph, stages, pipeline, downstream)
    return list(nx.dfs_postorder_nodes(sub))
```

This ensures stages run after their dependencies, enabling proper data flow through the pipeline.

Sources: [dvc/repo/reproduce.py:65-109](), [dvc/repo/graph.py]()

## Stage Collection and Loading

DVC provides flexible mechanisms to load and collect stages based on targets, supporting various selection patterns.

### Stage Collection Methods

```mermaid
graph TB
    subgraph "Collection Entry Points"
        CollectGranular["collect_granular()<br/>(dvc/repo/stage.py:361)"]
        Collect["collect()<br/>(dvc/repo/stage.py:311)"]
        LoadAll["load_all()<br/>(dvc/repo/stage.py:253)"]
        LoadOne["load_one()<br/>(dvc/repo/stage.py:286)"]
    end
    
    subgraph "Target Resolution"
        ParseTarget["parse_target()<br/>Split file:name"]
        CheckDvcYaml["Check dvc.yaml<br/>for stage name"]
        FindOutput["find_outs_by_path()<br/>Match outputs"]
        RecursiveDir["collect_inside_path()<br/>Recursive collection"]
    end
    
    subgraph "Stage Loading"
        LoadFile["load_file()<br/>DvcFile"]
        StageLoader["StageLoader<br/>Multiple stages"]
        SingleStage["SingleStageLoader<br/>.dvc files"]
    end
    
    CollectGranular --> ParseTarget
    ParseTarget --> CheckDvcYaml
    CheckDvcYaml --> FindOutput
    CheckDvcYaml --> RecursiveDir
    
    Collect --> LoadFile
    LoadAll --> LoadFile
    LoadOne --> LoadFile
    
    LoadFile --> StageLoader
    LoadFile --> SingleStage
```

Sources: [dvc/repo/stage.py:311-417](), [dvc/dvcfile.py]()

### Target Patterns

The stage collection system supports various target patterns [dvc/repo/stage.py:318-345]():

| Pattern | Example | Description |
|---------|---------|-------------|
| **Stage name** | `train` | Stage in `dvc.yaml` |
| **File path** | `foo.dvc` | Specific DVC file |
| **File:stage** | `dvc.yaml:train` | Stage in specific file |
| **Output path** | `data/processed.csv` | Find stage by output |
| **Foreach group** | `build` | All stages in foreach group |
| **Glob pattern** | `build*` | Wildcard stage matching |
| **Recursive dir** | `dir/` | All stages in directory |

Sources: [dvc/repo/stage.py:311-417](), [tests/func/test_stage_load.py:20-60]()

### Stage Collection with Dependencies

The `with_deps` flag enables collecting stages with their upstream dependencies using graph traversal [dvc/repo/stage.py:40-54]():

```python
def _collect_with_deps(stages: StageList, graph: "DiGraph") -> StageSet:
    """Collect stages and their dependencies from graph."""
    res: StageSet = set()
    for stage in stages:
        pl = list(collect_pipeline(stage, graph=graph))
        res.update(pl)
    return res
```

This is used by commands like `dvc repro --with-deps` to ensure all dependencies are available.

Sources: [dvc/repo/stage.py:40-54](), [dvc/repo/graph.py:collect_pipeline]()

## Index and Graph Integration

The `Index` class aggregates all stages and constructs dependency graphs for the repository. See [Index and Graph System](#2.3) for detailed information.

### Index Role in Pipeline Operations

```mermaid
graph LR
    subgraph "Index Construction"
        CollectFiles["collect_files()<br/>(dvc/repo/index.py:47)"]
        LoadStages["Load stages from<br/>DVC files"]
        BuildGraph["build_graph()<br/>Create DiGraph"]
    end
    
    subgraph "Index Properties"
        Stages["index.stages<br/>All stages"]
        Graph["index.graph<br/>Dependency graph"]
        OutsTrie["index.outs_trie<br/>Output lookup"]
        DataTree["index.data_tree<br/>Data index"]
    end
    
    subgraph "Pipeline Operations"
        Reproduce["reproduce()<br/>Use graph"]
        Status["status()<br/>Check stages"]
        Commit["commit()<br/>Update outputs"]
    end
    
    CollectFiles --> LoadStages
    LoadStages --> BuildGraph
    BuildGraph --> Graph
    LoadStages --> Stages
    Stages --> OutsTrie
    Stages --> DataTree
    
    Graph --> Reproduce
    Stages --> Status
    Stages --> Commit
```

Sources: [dvc/repo/index.py:47-108](), [dvc/repo/index.py:286-441]()

### Graph Construction

The dependency graph enables change detection and execution planning:

- **Nodes**: Stage objects [dvc/repo/graph.py:build_graph]()
- **Edges**: Dependency relationships (stage → dependent stage)
- **Validation**: Checks for cycles and duplicate outputs [dvc/repo/graph.py:check_acyclic]()

Sources: [dvc/repo/graph.py](), [dvc/repo/index.py:405-408]()

## Stage State Management

Stages track their state across multiple dimensions to enable change detection and caching.

### Stage Checksum

The stage MD5 is computed from its definition (excluding metadata) [dvc/stage/utils.py:compute_md5]():

```python
def compute_md5(stage: "Stage") -> Optional[str]:
    """Compute stage definition hash, excluding metadata and annotations."""
    from dvc.dvcfile import PROJECT_FILE
    
    d = stage.dumpd()
    # Remove metadata fields that don't affect execution
    d.pop(Stage.PARAM_DESC, None)
    d.pop(Stage.PARAM_META, None)
    
    # Remove annotation fields from outputs
    for out in d.get(Stage.PARAM_OUTS, []):
        for key in ANNOTATION_FIELDS:
            out.pop(key, None)
    
    return dict_md5(d)
```

Sources: [dvc/stage/utils.py:compute_md5](), [tests/func/test_stage.py:125-168]()

### Dependency and Output Status

Dependencies and outputs track their status independently:

**Output status methods** [dvc/output.py:621-642]():
- `workspace_status()` - Check if file changed on disk
- `status()` - Check workspace and cache status
- `changed_checksum()` - Compare computed vs stored hash
- `changed_cache()` - Verify cache availability

**Dependency status** [dvc/dependency/base.py]():
- Similar to outputs but focused on input changes
- Used by `Stage.changed_deps()` to determine if stage should run

Sources: [dvc/output.py:599-642](), [dvc/stage/__init__.py:301-335]()

### Lock Files

Pipeline stages store execution state in `dvc.lock` files [dvc/dvcfile.py:Lockfile]():

```yaml
schema: '2.0'
stages:
  preprocess:
    cmd: python preprocess.py
    deps:
    - path: raw_data.csv
      hash: md5
      md5: abc123...
      size: 1234
    outs:
    - path: processed_data.csv  
      hash: md5
      md5: def456...
      size: 5678
```

Lock files enable:
- Reproducibility - Exact state of dependencies/outputs
- Change detection - Compare current vs locked state
- Cache key generation - Use hashes for cache lookups

Sources: [dvc/dvcfile.py:Lockfile](), [tests/func/test_lockfile.py]()

## Error Handling

Pipeline operations include robust error handling for various failure scenarios.

### Reproduction Error Modes

The `on_error` parameter controls error handling during reproduction [dvc/repo/reproduce.py:158-206]():

| Mode | Behavior | Use Case |
|------|----------|----------|
| `fail` | Abort on first error | Default - ensure correctness |
| `keep-going` | Skip failed stage and dependents | CI/CD - get partial results |
| `ignore` | Continue despite errors | Debugging - see all failures |

```python
def _reproduce(stages, on_error: str = "fail", **kwargs):
    """Execute stages with error handling."""
    assert on_error in ("fail", "keep-going", "ignore")
    
    for stage in stages:
        try:
            ret = repro_fn(stage, **kwargs)
        except Exception as exc:
            if on_error == "fail":
                raise ReproductionError(...)
            
            # Track dependents to skip
            dependents = handle_error(graph, on_error, exc, stage)
            to_skip.update(dict.fromkeys(dependents, stage))
```

Sources: [dvc/repo/reproduce.py:158-206](), [dvc/repo/reproduce.py:135-149]()

### Stage Validation

Stage creation validates various constraints [dvc/stage/utils.py]():

- **Circular dependencies** - Prevent cycles in pipeline graph
- **Duplicate outputs** - Ensure no output conflicts
- **Path validation** - Check paths are within repository
- **External outputs** - Validate remote storage configuration

Sources: [dvc/stage/utils.py:check_circular_dependency](), [dvc/stage/utils.py:check_duplicated_arguments](), [dvc/exceptions.py:OutputDuplicationError]()

---

# Page: Adding and Tracking Data

# Adding and Tracking Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dvc/commands/add.py](dvc/commands/add.py)
- [dvc/commands/get.py](dvc/commands/get.py)
- [dvc/commands/imp.py](dvc/commands/imp.py)
- [dvc/commands/imp_url.py](dvc/commands/imp_url.py)
- [dvc/commands/update.py](dvc/commands/update.py)
- [dvc/repo/add.py](dvc/repo/add.py)
- [dvc/repo/imp.py](dvc/repo/imp.py)
- [dvc/repo/imp_url.py](dvc/repo/imp_url.py)
- [tests/func/test_add.py](tests/func/test_add.py)
- [tests/func/test_import_url.py](tests/func/test_import_url.py)
- [tests/unit/command/test_add.py](tests/unit/command/test_add.py)
- [tests/unit/command/test_imp.py](tests/unit/command/test_imp.py)
- [tests/unit/command/test_imp_url.py](tests/unit/command/test_imp_url.py)

</details>



## Purpose and Scope

This document describes how DVC tracks data files and directories using the `dvc add` command. Adding data creates `.dvc` files that record metadata and hash information, allowing DVC to version control data without storing it directly in Git. The tracked data is stored in a content-addressed cache and can be shared through remote storage.

For importing data from external URLs or repositories, see [Importing Data](#4.2). For running computational pipelines that produce tracked outputs, see [Running and Reproducing Pipelines](#4.3). For details on the underlying cache and storage architecture, see [Cache and Object Database](#3.2).

## Overview

The `dvc add` command is the primary mechanism for bringing data under DVC version control. It performs three main operations:

1. **Computes hash information** for the target file or directory
2. **Stores data in the cache** (content-addressed storage)
3. **Creates a `.dvc` file** with metadata and tracking information

The `.dvc` file is committed to Git, while the actual data file is added to `.gitignore` and linked to the cached copy.

Sources: [dvc/repo/add.py:1-242](), [tests/func/test_add.py:35-60]()

## Add Command Workflow

```mermaid
graph TD
    CLI["CLI: dvc add targets"] --> FindTargets["find_targets()<br/>Resolve glob patterns"]
    FindTargets --> CreateStages["get_or_create_stage()<br/>For each target"]
    CreateStages --> CheckExisting{"Stage exists?"}
    CheckExisting -->|Yes| ValidateSource["Validate is_data_source"]
    CheckExisting -->|No| CreateNew["repo.stage.create()<br/>single_stage=True"]
    ValidateSource --> StageInfo["Return StageInfo"]
    CreateNew --> StageInfo
    StageInfo --> CheckGraph["repo.check_graph()<br/>Validate no overlaps"]
    CheckGraph --> DetermineMode{"Mode?"}
    DetermineMode -->|to_remote| Transfer["_add_transfer()"]
    DetermineMode -->|normal| Add["_add()"]
    Transfer --> SaveDeps["stage.save_deps()"]
    SaveDeps --> Dump1["stage.dump()"]
    Add --> AddOuts["stage.add_outs()"]
    AddOuts --> Dump2["stage.dump()"]
    Dump1 --> UpdateGitignore["Update .gitignore"]
    Dump2 --> UpdateGitignore
```

**Workflow: Add Command Execution Path**

The add workflow begins with target resolution and proceeds through stage creation, validation, and execution. The `add()` function in [dvc/repo/add.py:190-241]() orchestrates this process.

Sources: [dvc/repo/add.py:190-241](), [dvc/repo/add.py:46-76](), [dvc/repo/add.py:174-188]()

## Stage Creation and .dvc Files

### Stage Structure

When you run `dvc add`, DVC creates a `Stage` object with a single output and no dependencies or commands. This distinguishes "data source stages" from pipeline stages.

```mermaid
graph LR
    subgraph "Stage Object"
        Stage["Stage<br/>is_data_source=True"]
        Stage --> Props["cmd: None<br/>deps: []<br/>wdir: dirname(path)"]
        Stage --> Output["Output<br/>path<br/>hash_info<br/>meta"]
    end
    
    subgraph ".dvc File"
        DvcFile["foo.dvc"]
        DvcFile --> Content["outs:<br/>- path: foo<br/>  md5: acbd18...<br/>  size: 3<br/>  hash: md5"]
    end
    
    Stage --> Serialize["stage.dump()"]
    Serialize --> DvcFile
```

**Stage and .dvc File Relationship**

Sources: [tests/func/test_add.py:35-60](), [dvc/repo/add.py:67-74]()

### get_or_create_stage Function

The `get_or_create_stage()` function determines whether to update an existing stage or create a new one:

| Scenario | Action | Return |
|----------|--------|--------|
| Target already tracked | Find existing stage via `repo.find_outs_by_path()` | `StageInfo(stage, output_exists=True)` |
| Target is pipeline output | Raise `DvcException` | N/A |
| Target not tracked | Create new stage via `repo.stage.create()` | `StageInfo(stage, output_exists=False)` |

The function validates that pipeline-tracked outputs cannot be updated with `dvc add`:

```
PIPELINE_TRACKED_UPDATE_FMT = (
    "cannot update {out!r}: overlaps with an output of {stage} in '{path}'.\n"
    "Run the pipeline or use 'dvc commit' to force update it."
)
```

Sources: [dvc/repo/add.py:46-76](), [dvc/repo/add.py:40-43]()

## Data Flow and Cache Operations

### Basic Add Flow

```mermaid
sequenceDiagram
    participant WS as "Workspace<br/>LocalFileSystem"
    participant Stage as "Stage"
    participant Output as "Output"
    participant Cache as "HashFileDB<br/>(Cache)"
    participant State as "State DB"
    
    WS->>Output: source file
    Output->>Output: compute hash_info
    Output->>Cache: save()<br/>transfer to cache
    Cache->>Cache: store by hash
    Output->>State: update state entry
    Output->>WS: checkout()<br/>create link
    Stage->>WS: dump .dvc file
```

**Data Transfer from Workspace to Cache**

The `_add()` function [dvc/repo/add.py:174-188]() calls `stage.add_outs()`, which:

1. Computes hash information for the target
2. Transfers data to the cache if not already present
3. Updates the state database
4. Creates a link from workspace to cache (unless `--no-commit`)
5. Dumps the `.dvc` file with hash metadata

Sources: [dvc/repo/add.py:174-188](), [tests/func/test_add.py:324-335]()

### Cache Linking Strategies

DVC supports multiple cache types that determine how workspace files relate to cached copies:

| Cache Type | Behavior | Protection |
|------------|----------|------------|
| `copy` | Full file copy | Write-protected in cache |
| `hardlink` | Hard link to cache | Write-protected (both sides) |
| `symlink` | Symbolic link to cache | Write-protected in cache |
| `reflink` | Copy-on-write link | Write-protected in cache |

The cache type is configured via `cache.type` in [dvc/config]() and affects:
- Storage efficiency (hardlink/symlink use no extra space)
- Performance (copy is slower but safer)
- Protection (prevents accidental modification)

Sources: [tests/func/test_add.py:536-551](), [tests/func/test_add.py:553-573]()

## Add Command Options

### Core Options

**Basic Usage**
```bash
dvc add <targets>...
```

The `add()` function signature:
```python
def add(
    repo: "Repo",
    targets: Union["StrOrBytesPath", Iterator["StrOrBytesPath"]],
    no_commit: bool = False,
    glob: bool = False,
    out: Optional[str] = None,
    remote: Optional[str] = None,
    to_remote: bool = False,
    remote_jobs: Optional[int] = None,
    force: bool = False,
    relink: bool = True,
) -> list["Stage"]
```

Sources: [dvc/repo/add.py:190-203](), [dvc/commands/add.py:9-63]()

### --no-commit Option

When `--no-commit` is specified, DVC creates the `.dvc` file but does not transfer data to the cache. This is useful for preparing metadata before committing large files.

```mermaid
graph LR
    Add["dvc add --no-commit"] --> SkipCache["Skip cache transfer"]
    SkipCache --> CreateDVC[".dvc file created"]
    CreateDVC --> Later["Later: dvc commit"]
    Later --> Transfer["Transfer to cache"]
```

**No-commit Workflow**

Sources: [tests/func/test_add.py:324-335](), [dvc/commands/add.py:76-80]()

### --glob Option

Enables shell-style wildcard expansion for targets:

```python
# Example patterns from tests
"dir/subdir/subdata*"     # Matches subdata, subdata123
"dir/subdir/?subdata"     # Matches esubdata, isubdata
"dir/**/subdata*"         # Recursive match
```

The `find_targets()` function uses `glob_targets()` to expand patterns when `glob=True`:

Sources: [dvc/repo/add.py:30-37](), [tests/func/test_add.py:168-237]()

### --out Option

Specifies a destination path different from the source:

```python
dvc.add("source_file", out="destination_file")
```

This creates `destination_file.dvc` tracking `destination_file`, with data copied from `source_file`. The `resolve_output()` function handles path resolution:

Sources: [dvc/repo/add.py:53-54](), [tests/func/test_add.py:889-894]()

### --to-remote Option

Bypasses the local cache and transfers data directly to remote storage. This is useful for tracking data that exists outside the workspace.

```mermaid
graph LR
    Source["External source"] --> Transfer["stage.transfer()"]
    Transfer --> Remote["Remote ODB"]
    Remote --> SaveDeps["stage.save_deps()"]
    SaveDeps --> ComputeMD5["stage.compute_md5()"]
    ComputeMD5 --> Dump[".dvc file created"]
```

**To-Remote Workflow**

The `_add_transfer()` function [dvc/repo/add.py:159-172]() handles this mode:

```python
def _add_transfer(
    stage: "Stage",
    source: str,
    remote: Optional[str] = None,
    to_remote: bool = False,
    jobs: Optional[int] = None,
    force: bool = False,
) -> None:
    odb = None
    if to_remote:
        odb = stage.repo.cloud.get_remote_odb(remote, "add")
    stage.transfer(source, odb=odb, to_remote=to_remote, jobs=jobs, force=force)
    stage.dump()
```

Sources: [dvc/repo/add.py:159-172](), [dvc/repo/add.py:224-228](), [tests/func/test_add.py:832-851]()

## Special Cases and Behaviors

### Directory Tracking

When adding a directory, DVC:
1. Recursively computes hashes for all files
2. Creates a `.dir` file in the cache containing the directory structure
3. Stores individual files in the cache by their hashes

The directory hash is computed from the tree structure:

Sources: [tests/func/test_add.py:97-112](), [tests/func/test_add.py:337-351]()

### Executable Files

DVC preserves the executable bit on Unix-like systems. The `.dvc` file includes `isexec: true`:

```yaml
outs:
- path: foo
  md5: acbd18db4cc2f85cedef654fccc4a4d8
  size: 3
  isexec: true
  hash: md5
```

Sources: [tests/func/test_add.py:62-81]()

### Symlink Handling

When adding a symlink, DVC:
1. **For files**: Resolves the symlink and tracks the target content
2. **For directories**: Raises an error (symlinked directories cannot be added)

Example from tests:
```python
# Adding a symlinked file works
(tmp_dir / "dir" / "foo").symlink_to(os.path.join(".", "bar"))
dvc.add(os.path.join("dir", "foo"))  # Tracks bar's content

# Adding a symlinked directory fails
(tmp_dir / "dir").symlink_to(target)
dvc.add("dir")  # Raises DvcException
```

Sources: [tests/func/test_add.py:692-728](), [tests/func/test_add.py:730-752]()

### Empty Files

Empty files are tracked but handled specially for optimization. With hardlink cache, DVC skips the hardlink check for empty files since they have no content:

Sources: [tests/func/test_add.py:619-650]()

## Graph Validation and Error Handling

### Overlapping Outputs

DVC prevents overlapping outputs where one tracked path contains another. The `translate_graph_error()` context manager [dvc/repo/add.py:93-117]() provides user-friendly error messages:

```mermaid
graph TD
    CheckGraph["repo.check_graph()"]
    CheckGraph --> Overlap{"Overlap<br/>detected?"}
    Overlap -->|Parent overlap| ParentMsg["Cannot add 'parent',<br/>overlaps with 'child'"]
    Overlap -->|Child overlap| ChildMsg["Cannot add 'child',<br/>overlaps with 'parent'"]
    Overlap -->|Duplicate| DupMsg["Output duplication<br/>error"]
    ParentMsg --> Suggest1["Suggest: dvc remove child.dvc"]
    ChildMsg --> Suggest2["Suggest: dvc commit parent.dvc"]
```

**Overlap Detection and Error Messages**

The error messages guide users to resolve conflicts:

| Error Type | Message Format | Suggested Action |
|------------|----------------|------------------|
| Parent overlap | `Cannot add '{parent}', because it is overlapping with other DVC tracked output: '{out}'` | `dvc remove {out_stage}` then `dvc add {parent}` |
| Child overlap | `Cannot add '{out}', because it is overlapping with other DVC tracked output: '{parent}'` | `dvc commit {parent_stage}` |

Sources: [dvc/repo/add.py:78-117](), [tests/func/test_add.py:597-610]()

### Pipeline Output Protection

Data source stages (from `dvc add`) can be updated freely, but pipeline outputs cannot:

```python
if not stage.is_data_source:
    msg = PIPELINE_TRACKED_UPDATE_FMT.format(
        out=out, stage=stage, path=stage.relpath
    )
    raise DvcException(msg)
```

Sources: [dvc/repo/add.py:60-64](), [tests/func/test_add.py:652-661]()

## State Management and Optimization

### State Database Updates

DVC maintains a state database to avoid recomputing hashes. The state is updated during `add_outs()`:

```mermaid
graph LR
    ComputeHash["Compute hash<br/>(first time)"] --> SaveState["Update State DB"]
    SaveState --> Status["dvc status"]
    Status --> CheckState{"State valid?"}
    CheckState -->|Yes| SkipHash["Skip hash computation"]
    CheckState -->|No| RecomputeHash["Recompute hash"]
```

**State-Based Hash Optimization**

Tests verify that hash computation only happens when necessary:
- Initial add: computes hash
- Status check: uses state (no recomputation)
- After checkout: recomputes to validate

Sources: [tests/func/test_add.py:273-296](), [tests/func/test_add.py:298-322]()

### Cache Link Failures

When cache linking fails (e.g., unsupported link type), DVC:
1. Completes the add operation
2. Dumps the `.dvc` file
3. Displays a warning with suggestions

The `warn_link_failures()` context manager [dvc/repo/add.py:145-157]() collects failures and displays guidance:

```
LINK_FAILURE_MESSAGE = (
    "\nSome targets could not be linked from cache to workspace.\n{}\n"
    "To re-link these targets, reconfigure cache types and then run:\n"
    "\n\tdvc checkout {}"
)
```

Sources: [dvc/repo/add.py:138-157](), [tests/func/test_add.py:754-774]()

## Progress and UI

The add command displays progress for multiple targets:

```python
def progress_iter(stages: dict[str, StageInfo]) -> Iterator[tuple[str, StageInfo]]:
    total = len(stages)
    desc = "Adding..."
    with ui.progress(
        stages.items(), total=total, desc=desc, unit="file", leave=True
    ) as pbar:
        if total == 1:
            pbar.bar_format = desc
            pbar.refresh()

        for item, stage_info in pbar:
            if total > 1:
                pbar.set_msg(str(stage_info.stage.outs[0]))
                pbar.refresh()
            yield item, stage_info
```

The progress bar shows:
- "Adding..." for single files
- Individual file names when processing multiple targets
- Final statistics after completion

Sources: [dvc/repo/add.py:119-136]()

## Metadata Preservation

When re-adding files, DVC preserves custom metadata fields in `.dvc` files:

```yaml
# Before re-add
desc: top desc
outs:
- path: foo
  desc: out desc
  type: mytype
  labels:
  - label1
  - label2
  remote: testremote
meta: some metadata

# After re-add (hash updated, metadata preserved)
desc: top desc
outs:
- path: foo
  desc: out desc
  type: mytype
  labels:
  - label1
  - label2
  remote: testremote
  md5: acbd18db4cc2f85cedef654fccc4a4d8
  size: 3
  hash: md5
meta: some metadata
```

Sources: [tests/func/test_add.py:776-812]()

## Integration Points

### CLI Command

The `CmdAdd` class [dvc/commands/add.py:9-63]() validates arguments and invokes the repository method:

```python
class CmdAdd(CmdBase):
    def validate_args(self) -> None:
        # Validates option combinations
        
    def run(self):
        self.repo.add(
            self.args.targets,
            no_commit=self.args.no_commit,
            glob=self.args.glob,
            out=self.args.out,
            remote=self.args.remote,
            to_remote=self.args.to_remote,
            remote_jobs=self.args.remote_jobs,
            force=self.args.force,
            relink=self.args.relink,
        )
```

Sources: [dvc/commands/add.py:9-63](), [dvc/commands/add.py:65-134]()

### SCM Context and Locking

The add operation uses two decorators:

1. **`@locked`**: Acquires repository-wide lock [dvc/repo/add.py:190]()
2. **`@scm_context`**: Manages `.gitignore` updates [dvc/repo/add.py:191]()

This ensures:
- Thread-safe operations
- Automatic `.gitignore` maintenance
- Proper Git integration

Sources: [dvc/repo/add.py:190-191]()

### Related Operations

| Operation | Purpose | Key Difference |
|-----------|---------|----------------|
| `dvc add` | Track local data | Creates data source stage |
| `dvc import-url` | Import from URL | Creates dependency on external source |
| `dvc import` | Import from DVC repo | Tracks remote repository and revision |
| `dvc run` | Run pipeline stage | Creates stage with command and dependencies |

Sources: [dvc/repo/add.py:1-242](), [dvc/repo/imp_url.py:1-91](), [dvc/repo/imp.py:1-45]()

---

# Page: Importing Data

# Importing Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dvc/commands/add.py](dvc/commands/add.py)
- [dvc/commands/get.py](dvc/commands/get.py)
- [dvc/commands/imp.py](dvc/commands/imp.py)
- [dvc/commands/imp_url.py](dvc/commands/imp_url.py)
- [dvc/commands/update.py](dvc/commands/update.py)
- [dvc/dependency/repo.py](dvc/dependency/repo.py)
- [dvc/exceptions.py](dvc/exceptions.py)
- [dvc/repo/__init__.py](dvc/repo/__init__.py)
- [dvc/repo/add.py](dvc/repo/add.py)
- [dvc/repo/get.py](dvc/repo/get.py)
- [dvc/repo/imp.py](dvc/repo/imp.py)
- [dvc/repo/imp_url.py](dvc/repo/imp_url.py)
- [tests/func/test_add.py](tests/func/test_add.py)
- [tests/func/test_external_repo.py](tests/func/test_external_repo.py)
- [tests/func/test_get.py](tests/func/test_get.py)
- [tests/func/test_import.py](tests/func/test_import.py)
- [tests/func/test_import_url.py](tests/func/test_import_url.py)
- [tests/unit/command/test_add.py](tests/unit/command/test_add.py)
- [tests/unit/command/test_imp.py](tests/unit/command/test_imp.py)
- [tests/unit/command/test_imp_url.py](tests/unit/command/test_imp_url.py)

</details>



## Purpose and Scope

This page covers DVC's data import capabilities: bringing external data into your project while maintaining dependencies on the original source. DVC provides two import commands that create tracked, reproducible links to external data sources:

- `dvc import` - imports data from external DVC or Git repositories
- `dvc import-url` - imports data from URLs or cloud storage locations

Both commands download data, add it to your workspace, create a `.dvc` stage file that tracks the dependency, and add the data to `.gitignore`. Unlike `dvc add` (see [Adding and Tracking Data](#4.1)), which tracks local files, import commands create dependencies that can be updated when the source changes. Unlike `dvc get` (see [External Repository Integration](#4.4)), which only downloads data without tracking, import commands maintain a connection to the source for future updates.

Sources: [dvc/repo/imp.py:1-45](), [dvc/repo/imp_url.py:1-91](), [dvc/commands/imp.py:42-45](), [dvc/commands/imp_url.py:38-39]()

## Import Operations Overview

```mermaid
graph TB
    subgraph "User Commands"
        Import["dvc import"]
        ImportURL["dvc import-url"]
        Update["dvc update"]
    end
    
    subgraph "External Sources"
        ExtRepo["External DVC/Git Repo"]
        URL["URLs/Cloud Storage<br/>S3, GS, HTTP, etc."]
    end
    
    subgraph "Import Processing"
        ImpFunc["imp()<br/>dvc/repo/imp.py"]
        ImpURLFunc["imp_url()<br/>dvc/repo/imp_url.py"]
        CreateStage["stage.create()"]
    end
    
    subgraph "Dependency Types"
        RepoDep["RepoDependency<br/>tracks repo + rev_lock"]
        URLDep["Dependency<br/>tracks URL"]
    end
    
    subgraph "Local Workspace"
        DvcFile[".dvc File<br/>Stage definition"]
        Data["Downloaded Data"]
        GitIgnore[".gitignore<br/>Ignore data"]
    end
    
    Import --> ImpFunc
    ImportURL --> ImpURLFunc
    
    ImpFunc --> ExtRepo
    ImpURLFunc --> URL
    
    ImpFunc --> CreateStage
    ImpURLFunc --> CreateStage
    
    CreateStage --> RepoDep
    CreateStage --> URLDep
    
    RepoDep --> DvcFile
    URLDep --> DvcFile
    
    DvcFile --> Data
    DvcFile --> GitIgnore
    
    Update --> DvcFile
    Update -.->|"updates dependency"| RepoDep
```

Sources: [dvc/repo/imp.py:1-45](), [dvc/repo/imp_url.py:1-91](), [dvc/dependency/repo.py:1-169]()

## Import from External Repositories

### Command Flow

The `dvc import` command downloads data from external DVC or Git repositories and creates a `RepoDependency` that tracks the source repository and revision. The implementation is in [dvc/repo/imp.py:1-45]().

```mermaid
graph LR
    UserCmd["dvc import<br/>url path out"]
    
    ImpFunc["imp()<br/>dvc/repo/imp.py:1-45"]
    
    BuildErepo["Build erepo dict<br/>url, rev, config, remote"]
    
    CallImpURL["imp_url()<br/>with erepo param"]
    
    CreateStage["stage.create()<br/>deps=[path]<br/>outs=[out]<br/>erepo=erepo"]
    
    RepoDep["RepoDependency<br/>def_repo metadata"]
    
    DvcFile["output.dvc<br/>frozen: true"]
    
    UserCmd --> ImpFunc
    ImpFunc --> BuildErepo
    BuildErepo --> CallImpURL
    CallImpURL --> CreateStage
    CreateStage --> RepoDep
    RepoDep --> DvcFile
```

The key function processes parameters and delegates to `imp_url`:

| Parameter | Purpose |
|-----------|---------|
| `url` | URL of external repository |
| `path` | Path within external repository |
| `out` | Output path in local workspace |
| `rev` | Git revision (branch, tag, SHA) |
| `config` | Config file to merge with target repo |
| `remote` | Remote name to use in target repo |
| `remote_config` | Remote configuration dict |

Sources: [dvc/repo/imp.py:1-45](), [dvc/commands/imp.py:10-39]()

### RepoDependency Structure

When importing from a repository, DVC creates a `RepoDependency` object that stores metadata about the external source in the `def_repo` dictionary:

```mermaid
graph TB
    Stage["Stage Object"]
    Dep["RepoDependency<br/>dvc/dependency/repo.py:17-169"]
    DefRepo["def_repo dict"]
    
    URL["url: external repo URL"]
    Rev["rev: specified revision"]
    RevLock["rev_lock: resolved SHA"]
    Config["config: merged config"]
    Remote["remote: remote name/dict"]
    
    DVCFileSystem["DVCFileSystem<br/>_make_fs()"]
    
    Stage --> Dep
    Dep --> DefRepo
    
    DefRepo --> URL
    DefRepo --> Rev
    DefRepo --> RevLock
    DefRepo --> Config
    DefRepo --> Remote
    
    Dep --> DVCFileSystem
```

The `def_repo` structure in the `.dvc` file looks like:

```yaml
deps:
- path: foo
  repo:
    url: /path/to/external/repo
    rev_lock: abc123def456...  # resolved commit SHA
    rev: branch_name           # optional, if specified
```

Sources: [dvc/dependency/repo.py:17-169](), [tests/func/test_import.py:21-35]()

### Filesystem Abstraction

`RepoDependency` creates a `DVCFileSystem` to access the external repository. The implementation ensures that data is retrieved from the local cache when possible:

[dvc/dependency/repo.py:129-164]()

Key aspects:
- Uses the external repo's configuration but overrides cache settings to use local cache
- Supports `rev_lock` (locked to specific commit) vs `rev` (tracks branch/tag)
- The `_make_fs()` method creates a `DVCFileSystem` instance for the external repo
- Cache reuse avoids re-downloading data that already exists locally

Sources: [dvc/dependency/repo.py:129-169](), [tests/func/test_import.py:54-70]()

## Import from URLs

### Command Processing

The `dvc import-url` command handles various URL schemes including local paths, HTTP(S), S3, GS, Azure, SSH, and more. Implementation is in [dvc/repo/imp_url.py:1-91]().

```mermaid
graph TB
    UserCmd["dvc import-url<br/>url out"]
    
    ImpURLFunc["imp_url()<br/>dvc/repo/imp_url.py:17-91"]
    
    ResolveOutput["resolve_output()<br/>resolve_paths()"]
    
    CheckLocal["Check if URL is<br/>within current repo"]
    
    CreateStage["stage.create()<br/>deps=[url]<br/>outs=[out]"]
    
    ExecutionMode{"Execution Mode"}
    
    NoExec["no_exec:<br/>ignore_outs()"]
    
    ToRemote["to_remote:<br/>transfer to remote ODB"]
    
    Normal["stage.run()<br/>download data"]
    
    Dump["stage.dump()<br/>frozen=True"]
    
    UserCmd --> ImpURLFunc
    ImpURLFunc --> ResolveOutput
    ResolveOutput --> CheckLocal
    CheckLocal --> CreateStage
    CreateStage --> ExecutionMode
    
    ExecutionMode -->|"--no-exec"| NoExec
    ExecutionMode -->|"--to-remote"| ToRemote
    ExecutionMode -->|"default"| Normal
    
    NoExec --> Dump
    ToRemote --> Dump
    Normal --> Dump
```

Sources: [dvc/repo/imp_url.py:17-91](), [dvc/commands/imp_url.py:10-35]()

### Execution Modes

The `imp_url` function supports multiple execution modes:

| Mode | Flag | Behavior |
|------|------|----------|
| Normal | (default) | Downloads data to workspace and cache |
| No Execute | `--no-exec` | Creates `.dvc` file without downloading |
| No Download | `--no-download` | Computes hashes but doesn't download data |
| To Remote | `--to-remote` | Uploads directly to remote storage |

**No Execute Mode** [dvc/repo/imp_url.py:75-76]():
- Creates the stage file with dependency information
- Calls `stage.ignore_outs()` to prevent tracking the output
- Useful for setting up pipelines without downloading large files

**To Remote Mode** [dvc/repo/imp_url.py:77-82]():
- Gets remote ODB: `self.cloud.get_remote_odb(remote, "import-url")`
- Transfers directly: `stage.outs[0].transfer(url, odb=remote_odb, jobs=jobs)`
- Saves dependency information
- Computes stage MD5

**Normal Mode** [dvc/repo/imp_url.py:84-86]():
- Runs the stage: `stage.run(jobs=jobs, no_download=no_download)`
- Downloads data to workspace
- Adds to cache
- Generates hash information

Sources: [dvc/repo/imp_url.py:75-86](), [tests/func/test_import_url.py:100-107](), [tests/func/test_import_url.py:174-186]()

### URL Schemes and Filesystem Configuration

Import-url supports custom filesystem configuration via the `fs_config` parameter [dvc/repo/imp_url.py:29]():

```mermaid
graph LR
    URL["URL Input"]
    FSConfig["fs_config dict"]
    
    Dependency["Dependency Object"]
    
    FileSystem["Filesystem Instance<br/>S3, GS, HTTP, etc."]
    
    Download["Download Operation"]
    
    URL --> Dependency
    FSConfig --> Dependency
    Dependency --> FileSystem
    FileSystem --> Download
```

The filesystem configuration is stored in the dependency definition and reused for operations like `dvc pull` and `dvc update`:

Sources: [dvc/repo/imp_url.py:52-56](), [tests/func/test_import_url.py:242-268]()

## Stage Creation and Validation

Both import commands create stages through a common path:

```mermaid
sequenceDiagram
    participant Cmd as "imp/imp_url"
    participant Create as "stage.create()"
    participant Stage as "Stage Object"
    participant Check as "check_graph()"
    participant Dump as "stage.dump()"
    
    Cmd->>Create: single_stage=True<br/>deps=[url/path]<br/>outs=[out]
    Create->>Stage: Build stage object
    Stage->>Check: Validate graph
    
    alt OutputDuplicationError
        Check-->>Cmd: Raise error
    end
    
    Check->>Stage: Graph valid
    Stage->>Dump: Write .dvc file
    Dump-->>Cmd: Return stage
```

Key validation performed [dvc/repo/imp_url.py:68-73]():
- Checks for output duplication
- Ensures no circular dependencies
- Validates output paths don't overlap with existing tracked files

The stage is created with `frozen=True` [dvc/repo/imp_url.py:88](), meaning:
- The stage won't be re-executed during `dvc repro`
- Changes to dependencies don't trigger automatic re-execution
- Users must explicitly run `dvc update` to refresh imported data

Sources: [dvc/repo/imp_url.py:57-89](), [dvc/repo/imp.py:12-44](), [tests/func/test_import.py:198-213]()

## Dependency Download and Transfer

### Download Process for Import

When importing from an external repository, the `RepoDependency.download()` method handles data transfer [dvc/dependency/repo.py:96-116]():

```mermaid
graph TB
    Download["RepoDependency.download()"]
    
    BaseDownload["base.download()<br/>transfers files"]
    
    CheckFS{"Is target<br/>LocalFileSystem?"}
    
    ExtractHash["Extract hash_info<br/>from dvc_info"]
    
    SaveState["cache.state.save_many()<br/>save hash info"]
    
    Download --> BaseDownload
    BaseDownload --> CheckFS
    
    CheckFS -->|"No"| End["Return"]
    CheckFS -->|"Yes"| ExtractHash
    
    ExtractHash --> SaveState
    SaveState --> End
```

The download process:
1. Calls parent `Dependency.download()` to transfer files
2. For local filesystems, extracts hash information from the source
3. Saves hash info to the local cache state to avoid re-hashing

This optimization is important because files imported from DVC repositories already have verified hashes [dvc/dependency/repo.py:103-115]().

Sources: [dvc/dependency/repo.py:96-116](), [tests/func/test_import.py:54-70]()

### Transfer Options

Both import commands support parallel transfers via the `jobs` parameter:

| Operation | Jobs Parameter | Default |
|-----------|---------------|---------|
| Download to workspace | `--jobs N` | 4 * CPU count |
| Upload to remote | `--remote-jobs N` | 4 * CPU count |

Sources: [dvc/commands/imp.py:96-105](), [dvc/commands/imp_url.py:94-102](), [tests/func/test_import.py:575-596]()

## Update Mechanism

Imported data can be updated to reflect changes in the source:

```mermaid
graph TB
    Update["dvc update target.dvc"]
    
    LoadStage["Load stage from .dvc file"]
    
    CheckType{"Dependency Type"}
    
    RepoDep["RepoDependency.update()"]
    URLDep["Dependency.save()"]
    
    UpdateRev["Update rev/rev_lock<br/>in def_repo"]
    
    ReDownload["Re-download data"]
    
    SaveDVC["Save updated .dvc file"]
    
    Update --> LoadStage
    LoadStage --> CheckType
    
    CheckType -->|"RepoDependency"| RepoDep
    CheckType -->|"URL Dependency"| URLDep
    
    RepoDep --> UpdateRev
    UpdateRev --> ReDownload
    URLDep --> ReDownload
    
    ReDownload --> SaveDVC
```

For repository dependencies [dvc/dependency/repo.py:117-122]():
- Updates `rev` if specified
- Resolves and updates `rev_lock` to the current commit SHA
- Re-creates the `DVCFileSystem` with the new revision
- Downloads updated data

Sources: [dvc/dependency/repo.py:117-122](), [dvc/commands/update.py:10-27]()

## Advanced Features

### Local Path Import

When importing from a URL that points to a path within the current repository [dvc/repo/imp_url.py:44-50]():
- Converts the absolute path to a relative path from the stage's working directory
- Enables proper dependency tracking even for local files
- Used when doing local imports within the same repository

### Version-Aware Import

Cloud storage with versioning support (S3, GCS) can be imported with version awareness [dvc/repo/imp_url.py:52-55]():
- Set `version_aware=True` or pass `--version-aware` flag
- Filesystem configuration includes `version_aware` flag
- Output is marked as `can_push=False` [dvc/repo/imp_url.py:84-85]()
- Prevents pushing version-aware data back to storage

### Configuration Merging

The `dvc import` command supports sophisticated configuration merging [dvc/repo/imp.py:15-43]():

**Remote Configuration** - when `remote` and `remote_config` are specified:
```python
conf = {
    "core": {"remote": "myremote"},
    "remote": {
        "myremote": {**remote_config}
    }
}
```

**Config File** - when `config` path is specified:
- Loads external config file
- Merges with target repository's config
- Cannot be combined with both `remote` and `remote_config`

This allows fine-grained control over how the external repository is accessed.

Sources: [dvc/repo/imp.py:15-43](), [tests/func/test_import.py:661-709]()

### Subrepo Support

Both import commands support importing from Git subrepositories [tests/func/test_import.py:484-520]():
- Path includes the subrepo directory: `subrepo/file`
- DVC correctly resolves paths relative to the subrepo
- `def_path` in the dependency points to the full path including subrepo prefix
- Works with both DVC-tracked and Git-tracked files in subrepos

### Import to Remote

The `--to-remote` flag allows uploading imported data directly to a configured remote [dvc/repo/add.py:159-172](), [dvc/repo/imp_url.py:77-82]():
- Bypasses local workspace and cache
- Useful for large datasets on machines with limited disk space
- Creates `.dvc` file with dependency information
- Data remains in remote storage until explicitly pulled

Sources: [dvc/repo/imp_url.py:77-82](), [tests/func/test_import_url.py:174-186](), [tests/func/test_add.py:832-851]()

## Stage File Format

### Import Stage File

A typical `.dvc` file created by `dvc import`:

```yaml
deps:
- path: data/file.txt
  repo:
    url: https://github.com/user/repo
    rev: main
    rev_lock: abc123def456...
outs:
- path: imported_file.txt
  md5: 098f6bcd4621d373cade4e832627b4f6
  size: 1234
  hash: md5
frozen: true
```

### Import-URL Stage File

A typical `.dvc` file created by `dvc import-url`:

```yaml
deps:
- path: https://example.com/data.csv
  md5: abc123...
  size: 5678
  hash: md5
outs:
- path: data.csv
  md5: 098f6bcd...
  size: 5678
  hash: md5
frozen: true
md5: stage_hash
```

The `frozen: true` field indicates the stage won't auto-run during reproduction.

Sources: [tests/func/test_import.py:30-34](), [tests/func/test_import_url.py:123-172]()

---

# Page: Running and Reproducing Pipelines

# Running and Reproducing Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dvc/repo/reproduce.py](dvc/repo/reproduce.py)
- [dvc/repo/run.py](dvc/repo/run.py)
- [dvc/repo/stage.py](dvc/repo/stage.py)
- [dvc/stage/run.py](dvc/stage/run.py)
- [tests/func/test_commit.py](tests/func/test_commit.py)
- [tests/func/test_lockfile.py](tests/func/test_lockfile.py)
- [tests/func/test_stage.py](tests/func/test_stage.py)
- [tests/func/test_stage_load.py](tests/func/test_stage_load.py)
- [tests/unit/repo/test_repo.py](tests/unit/repo/test_repo.py)
- [tests/unit/repo/test_reproduce.py](tests/unit/repo/test_reproduce.py)
- [tests/unit/stage/test_run.py](tests/unit/stage/test_run.py)

</details>



## Purpose and Scope

This document describes the mechanisms for creating pipeline stages with `dvc run` and reproducing computational workflows with `dvc reproduce`. It covers stage execution, dependency-based graph traversal, run caching, and error handling strategies.

For information about adding and tracking data files, see [Adding and Tracking Data](#4.1). For experiment tracking and ML-specific workflows, see [Experiment Management](#5).

---

## System Overview

The pipeline execution system consists of two primary operations:

| Operation | Purpose | Entry Point |
|-----------|---------|-------------|
| `dvc run` | Create and execute a new stage | [dvc/repo/run.py:14-36]() |
| `dvc reproduce` | Re-execute stages based on changes | [dvc/repo/reproduce.py:208-249]() |

Both operations share the underlying stage execution machinery but differ in how they select and plan execution.

**Execution Flow**

```mermaid
graph TB
    Run["dvc run<br/>[repo/run.py:16-36]"]
    Repro["dvc reproduce<br/>[repo/reproduce.py:210-249]"]
    
    CollectStages["collect_stages()<br/>[repo/reproduce.py:26-35]"]
    PlanRepro["plan_repro()<br/>[repo/reproduce.py:65-109]"]
    GetActiveGraph["get_active_graph()<br/>[repo/reproduce.py:56-62]"]
    
    CreateStage["stage.create()<br/>[repo/stage.py:146-199]"]
    ReproduceStage["_reproduce_stage()<br/>[repo/reproduce.py:112-120]"]
    RunStage["run_stage()<br/>[stage/run.py:166-183]"]
    
    CmdRun["cmd_run()<br/>[stage/run.py:139-153]"]
    RunCache["stage_cache.restore()<br/>[stage/run.py:174]"]
    
    Dump["stage.dump()<br/>[repo/run.py:34]"]
    
    Run --> CreateStage
    CreateStage --> RunStage
    
    Repro --> CollectStages
    CollectStages --> GetActiveGraph
    GetActiveGraph --> PlanRepro
    PlanRepro --> ReproduceStage
    ReproduceStage --> RunStage
    
    RunStage --> RunCache
    RunCache --> CmdRun
    CmdRun --> Dump
    
    style Run fill:#e1f5ff
    style Repro fill:#e1f5ff
    style RunStage fill:#fff4e1
```

Sources: [dvc/repo/run.py:14-36](), [dvc/repo/reproduce.py:208-249](), [dvc/stage/run.py:139-183]()

---

## Creating Stages with `dvc run`

The `dvc.run()` method creates a new stage and optionally executes it immediately.

### Basic Flow

```mermaid
graph LR
    run["run()<br/>[repo/run.py:16-36]"]
    create["stage.create()<br/>[repo/stage.py:146-199]"]
    validate["check_stage_exists()<br/>[repo/stage.py:189]"]
    checkgraph["repo.check_graph()<br/>[repo/stage.py:192]"]
    execute["stage.run()<br/>[stage/__init__.py]"]
    ignore["stage.ignore_outs()<br/>[repo/run.py:30]"]
    dump["stage.dump()<br/>[repo/run.py:34]"]
    
    run --> create
    create --> validate
    validate --> checkgraph
    create --> execute
    execute --> ignore
    ignore --> dump
    
    style create fill:#fff4e1
```

**Parameters:**

| Parameter | Type | Purpose |
|-----------|------|---------|
| `no_exec` | bool | Create stage without executing |
| `no_commit` | bool | Execute but don't cache outputs |
| `run_cache` | bool | Use run cache for result reuse |
| `force` | bool | Force execution even if unchanged |

**Stage Creation Process:**

1. **Parse and validate stage data** - [repo/run.py:26]()
2. **Create Stage/PipelineStage object** - [repo/stage.py:184]()
3. **Validate against existing stages** - [repo/stage.py:189]()
4. **Check for output duplication** - [repo/stage.py:192-196]()
5. **Execute if `no_exec=False`** - [repo/run.py:29-32]()
6. **Dump to `dvc.yaml`** - [repo/run.py:34]()

Sources: [dvc/repo/run.py:14-36](), [dvc/repo/stage.py:146-199]()

---

## Reproducing Pipelines

The `reproduce()` method re-executes stages based on dependency changes and pipeline structure.

### Stage Collection

Before execution, DVC collects target stages using the `collect_stages()` function:

```mermaid
graph TB
    targets["Target Specification"]
    
    collect["collect_stages()<br/>[repo/reproduce.py:26-35]"]
    stagecollect["repo.stage.collect()<br/>[repo/stage.py:311-359]"]
    
    specific["Specific Stage<br/>name or path"]
    recursive["Recursive Directory"]
    glob["Glob Pattern"]
    allpipes["all_pipelines=True"]
    
    targets --> collect
    collect --> stagecollect
    
    stagecollect --> specific
    stagecollect --> recursive
    stagecollect --> glob
    
    targets --> allpipes
    allpipes --> indexstages["repo.index.stages"]
    
    style collect fill:#fff4e1
```

**Target Types:**

| Target | Example | Behavior |
|--------|---------|----------|
| Stage name | `copy-foo-bar` | Load from `dvc.yaml` |
| DVC file | `foo.dvc` | Load single-stage file |
| Pipeline file | `dvc.yaml:stage` | Load specific stage |
| Output path | `data/output.csv` | Find owning stage |
| Directory | `subdir/` (with `recursive=True`) | Collect all stages in directory |
| Glob pattern | `build*` (with `glob=True`) | Match stage names |

Sources: [dvc/repo/reproduce.py:26-35](), [dvc/repo/stage.py:311-359]()

### Execution Planning

The `plan_repro()` function uses graph traversal to determine execution order:

```mermaid
graph TB
    subgraph "Input"
        graph["Dependency Graph<br/>DiGraph"]
        stages["Target Stages"]
        opts["Options:<br/>pipeline, downstream"]
    end
    
    subgraph "Planning [repo/reproduce.py:65-109]"
        getsubgraph["get_subgraph()<br/>[repo/reproduce.py:38-53]"]
        
        decision{"Options?"}
        
        pipeline["pipeline=True<br/>Include entire pipeline(s)"]
        downstream["downstream=True<br/>Include ancestors"]
        nodes["Include dependencies<br/>(default)"]
        
        getsubgraph --> decision
        decision -->|pipeline| pipeline
        decision -->|downstream| downstream
        decision -->|neither| nodes
    end
    
    subgraph "Output"
        dfsorder["DFS Post-order<br/>Execution sequence"]
    end
    
    graph --> getsubgraph
    stages --> getsubgraph
    opts --> decision
    
    pipeline --> dfsorder
    downstream --> dfsorder
    nodes --> dfsorder
    
    style getsubgraph fill:#fff4e1
    style dfsorder fill:#e1ffe1
```

**Graph Traversal Example:**

For a pipeline with structure:
```
       E
      / \
     D   F
    / \   \
   B   C   G
    \ /
     A
```

| Call | Result |
|------|--------|
| `plan_repro(graph, [D])` | `[A, B, C, D]` |
| `plan_repro(graph, [D], downstream=True)` | `[D, E]` |
| `plan_repro(graph, [D], pipeline=True)` | `[A, B, C, D, F, G, E]` |

Sources: [dvc/repo/reproduce.py:65-109]()

### Active Graph Filtering

The `get_active_graph()` function removes frozen stages from the execution plan:

```mermaid
graph LR
    subgraph "Original Graph"
        A1["Stage A"]
        B1["Stage B<br/>(frozen)"]
        C1["Stage C"]
        D1["Stage D"]
        
        A1 --> B1
        B1 --> C1
        B1 --> D1
    end
    
    filter["get_active_graph()<br/>[repo/reproduce.py:56-62]"]
    
    subgraph "Active Graph"
        A2["Stage A"]
        B2["Stage B<br/>(frozen)"]
        C2["Stage C"]
        D2["Stage D"]
        
        A2 -.-> B2
        B2 -.x C2
        B2 -.x D2
    end
    
    A1 --> filter
    B1 --> filter
    C1 --> filter
    D1 --> filter
    
    filter --> A2
    filter --> B2
    filter --> C2
    filter --> D2
    
    style B1 fill:#f0f0f0
    style B2 fill:#f0f0f0
    style filter fill:#fff4e1
```

Frozen stages remain in the graph but their outgoing edges are removed, preventing downstream stages from being marked for re-execution due to frozen stage changes.

Sources: [dvc/repo/reproduce.py:56-62]()

### Reproduction Execution

The `_reproduce()` function executes stages in planned order:

```mermaid
graph TB
    stages["Planned Stages"]
    
    loop["For each stage"]
    skip{"Stage in<br/>to_skip?"}
    
    reprofn["repro_fn(stage)<br/>[repo/reproduce.py:187]"]
    catch["Exception?"]
    
    handle["handle_error()<br/>[repo/reproduce.py:135-149]"]
    
    decision{"on_error?"}
    fail["Raise<br/>ReproductionError"]
    keep["Continue<br/>Mark dependents"]
    ignore["Continue<br/>No marking"]
    
    forcedown{"force_downstream<br/>and changed?"}
    markdown["Mark downstream<br/>for force execution"]
    
    result["Append to result"]
    
    stages --> loop
    loop --> skip
    skip -->|Yes| loop
    skip -->|No| reprofn
    
    reprofn --> catch
    catch -->|Yes| handle
    handle --> decision
    
    decision -->|fail| fail
    decision -->|keep-going| keep
    decision -->|ignore| ignore
    
    keep --> loop
    ignore --> loop
    
    catch -->|No| forcedown
    forcedown -->|Yes| markdown
    forcedown -->|No| result
    markdown --> result
    result --> loop
    
    style reprofn fill:#fff4e1
    style handle fill:#ffe1e1
```

**Error Handling Modes:**

| Mode | Behavior | Use Case |
|------|----------|----------|
| `fail` (default) | Stop on first error | Production pipelines |
| `keep-going` | Skip failed stage and dependents | CI/CD with partial results |
| `ignore` | Skip failed stage, continue rest | Exploratory development |

Sources: [dvc/repo/reproduce.py:158-206]()

---

## Stage Execution

### Command Execution

The `run_stage()` function orchestrates stage execution:

```mermaid
graph TB
    runstage["run_stage()<br/>[stage/run.py:166-183]"]
    
    checkforce{"force?"}
    pull["_pull_missing_deps()<br/>[stage/run.py:156-163]"]
    
    checkcache["stage_cache.restore()<br/>[stage/run.py:174]"]
    cachehit{"Cache hit?"}
    
    savedeps["stage.save_deps()<br/>[stage/run.py:179]"]
    
    cmdrun["cmd_run()<br/>[stage/run.py:139-153]"]
    
    runstage --> checkforce
    checkforce -->|No| pull
    pull --> checkcache
    
    checkcache --> cachehit
    cachehit -->|Yes| return["Return"]
    cachehit -->|No| savedeps
    
    checkforce -->|Yes| savedeps
    savedeps --> cmdrun
    
    style checkcache fill:#e1ffe1
    style cmdrun fill:#fff4e1
```

**Execution Steps:**

1. **Pull missing dependencies** (if `pull=True`) - [stage/run.py:168-169]()
2. **Check run cache** - [stage/run.py:174]()
   - If cache hit and `dry=False`, restore outputs and return
   - If cache miss or `force=True`, continue to execution
3. **Save dependency checksums** - [stage/run.py:179]()
4. **Execute command(s)** - [stage/run.py:181-182]()

Sources: [dvc/stage/run.py:166-183]()

### Command Preparation

The `cmd_run()` function prepares and executes shell commands:

```mermaid
graph LR
    subgraph "Preparation [stage/run.py:139-153]"
        enforce["_enforce_cmd_list()<br/>Convert to list"]
        kwargs["prepare_kwargs()<br/>Set cwd, env"]
        exec["get_executable()<br/>Get shell"]
        makecmd["_make_cmd()<br/>Add shell flags"]
    end
    
    subgraph "Environment"
        env["Environment:<br/>DVC_ROOT<br/>DVC_STAGE"]
        shell["Shell Options:<br/>bash: --noprofile --norc<br/>zsh: --no-rcs<br/>fish: --no-config"]
    end
    
    subgraph "Execution"
        popen["subprocess.Popen"]
        signal["Signal handling<br/>Ignore SIGINT"]
    end
    
    enforce --> kwargs
    kwargs --> env
    exec --> shell
    makecmd --> shell
    
    shell --> popen
    popen --> signal
    
    style kwargs fill:#fff4e1
    style popen fill:#e1ffe1
```

**Environment Setup:**

| Variable | Value | Purpose |
|----------|-------|---------|
| `DVC_ROOT` | Repository root | Allow scripts to locate repo |
| `DVC_STAGE` | Stage addressing | Identify current stage |
| `cwd` | Stage working directory | Command execution context |

**Shell Flags:**

The system prevents shell configuration files from interfering with commands by passing flags like `--noprofile`, `--norc`, `--no-rcs`, etc., depending on the detected shell [stage/run.py:58-70]().

Sources: [dvc/stage/run.py:78-153]()

### Repository Unlocking

The `@unlocked_repo` decorator temporarily releases the repository lock during command execution:

```mermaid
stateDiagram-v2
    [*] --> Locked: run_stage() called
    
    Locked --> CheckDry: Check dry parameter
    CheckDry --> Unlocked: dry=False
    CheckDry --> StayLocked: dry=True
    
    Unlocked --> ExecuteCmd: cmd_run()
    ExecuteCmd --> Relocked: Command complete
    
    StayLocked --> ExecuteCmd: cmd_run()
    
    Relocked --> [*]
    StayLocked --> [*]
```

This allows long-running commands to execute while other processes can interact with the repository [stage/run.py:181]().

Sources: [dvc/stage/run.py:181](), [dvc/stage/decorators.py]()

---

## Run Cache

The run cache stores stage execution results to avoid redundant computation.

### Cache Lookup

```mermaid
graph TB
    stage["Stage with<br/>deps + cmd"]
    
    hash["Compute cache key:<br/>deps checksums + cmd"]
    
    lookup["stage_cache.restore()<br/>Check cache"]
    
    found{"Cache entry<br/>exists?"}
    
    restore["Restore outputs<br/>from cache"]
    update["Update stage checksums"]
    skip["Skip execution"]
    
    exec["Execute stage"]
    save["Save to cache"]
    
    stage --> hash
    hash --> lookup
    lookup --> found
    
    found -->|Yes| restore
    restore --> update
    update --> skip
    
    found -->|No| exec
    exec --> save
    
    style lookup fill:#e1ffe1
```

**Cache Key Components:**

1. Command string(s)
2. Dependency checksums
3. Parameter values
4. Environment variables (if tracked)

**Cache Operations:**

| Operation | Function | Purpose |
|-----------|----------|---------|
| Restore | `stage_cache.restore()` | Load cached outputs |
| Save | Automatic after execution | Store execution results |
| Pull | `stage_cache.pull()` | Fetch from remote [repo/reproduce.py:239]() |

Sources: [dvc/stage/run.py:173-177](), [dvc/repo/reproduce.py:236-241]()

---

## Error Handling and Recovery

### Error Propagation

The `handle_error()` function manages failures during reproduction:

```mermaid
graph TB
    error["Exception during<br/>stage execution"]
    
    handle["handle_error()<br/>[repo/reproduce.py:135-149]"]
    
    mode{"on_error<br/>mode?"}
    
    ignore["Mode: ignore<br/>Return empty set"]
    
    checkgraph{"Graph<br/>available?"}
    
    findeps["Find dependents<br/>via DFS"]
    warn["Log warning:<br/>X stages will be skipped"]
    
    returndeps["Return dependents<br/>to skip"]
    
    error --> handle
    handle --> mode
    
    mode -->|ignore| ignore
    mode -->|fail| fail["Raise error<br/>immediately"]
    mode -->|keep-going| checkgraph
    
    checkgraph -->|No| ignore
    checkgraph -->|Yes| findeps
    
    findeps --> warn
    warn --> returndeps
    
    style handle fill:#ffe1e1
```

**Dependent Skipping:**

When `on_error="keep-going"`, DVC:
1. Logs the failure with context
2. Traverses graph in reverse to find dependents
3. Marks all dependents as skipped
4. Continues with independent stages
5. Raises `ReproductionError` at end if any failures occurred

Sources: [dvc/repo/reproduce.py:135-156]()

### Force Downstream Execution

The `force_downstream` parameter propagates forced execution:

```mermaid
graph LR
    subgraph "Pipeline"
        A["Stage A"]
        B["Stage B"]
        C["Stage C"]
        D["Stage D"]
        
        A --> B
        B --> C
        B --> D
    end
    
    subgraph "Force State Tracking"
        track["force_state dict<br/>[repo/reproduce.py:174]"]
        
        initial["A: force=True<br/>B: force=False<br/>C: force=False<br/>D: force=False"]
        
        afterb["A: force=True<br/>B: force=True<br/>C: force=True<br/>D: force=True"]
    end
    
    A --> track
    track --> initial
    B --> track
    track --> afterb
    
    style track fill:#fff4e1
```

When `force_downstream=True` and a stage is executed (either forced or changed), all downstream stages are marked for forced execution [repo/reproduce.py:197-198]().

Sources: [dvc/repo/reproduce.py:197-198]()

---

## Advanced Options

### Reproduce Parameters

| Parameter | Type | Default | Purpose |
|-----------|------|---------|---------|
| `targets` | list[str] | None | Specific stages to reproduce |
| `recursive` | bool | False | Include all stages in directory |
| `pipeline` | bool | False | Include entire pipeline(s) |
| `all_pipelines` | bool | False | Reproduce all stages in repo |
| `downstream` | bool | False | Include stages that depend on targets |
| `single_item` | bool | False | Reproduce only target, no dependencies |
| `force` | bool | False | Force execution regardless of changes |
| `force_downstream` | bool | False | Force all downstream stages |
| `on_error` | str | "fail" | Error handling: fail/keep-going/ignore |
| `pull` | bool | False | Pull missing dependencies before execution |
| `run_cache` | bool | True | Use run cache for optimization |
| `interactive` | bool | Config | Allow interactive commands |

Sources: [dvc/repo/reproduce.py:210-228]()

### Locking and SCM Context

Both `reproduce()` and `run()` use decorators for safety:

```mermaid
graph TB
    decorator1["@locked<br/>[repo/__init__.py]"]
    decorator2["@scm_context<br/>[repo/scm_context.py]"]
    
    acquire["Acquire repo lock"]
    reset1["repo._reset()<br/>Clear caches"]
    
    execute["Execute operation"]
    
    reset2["repo._reset()<br/>Prepare for external changes"]
    release["Release lock"]
    
    autostage["Auto-stage changes to Git<br/>(if autostage=True)"]
    autocommit["Auto-commit to Git<br/>(if autocommit=True)"]
    
    decorator1 --> acquire
    acquire --> reset1
    reset1 --> decorator2
    
    decorator2 --> execute
    
    execute --> reset2
    reset2 --> release
    
    execute --> autostage
    autostage --> autocommit
    
    style acquire fill:#ffe1e1
    style autostage fill:#e1f5ff
```

- `@locked`: Ensures exclusive access, prevents race conditions
- `@scm_context`: Manages Git integration (auto-staging, auto-committing)

Sources: [dvc/repo/__init__.py](), [dvc/repo/scm_context.py](), [dvc/repo/reproduce.py:208-210]()

### Stage Addressing

Stages can be addressed in multiple ways:

| Format | Example | Resolution |
|--------|---------|------------|
| Bare name | `copy-foo-bar` | Look in `dvc.yaml` in current directory |
| Colon prefix | `:copy-foo-bar` | Explicitly `dvc.yaml` in current directory |
| File path | `foo.dvc` | Load single-stage `.dvc` file |
| File + stage | `dvc.yaml:stage_name` | Specific stage in file |
| Relative path | `../dvc.yaml:stage_name` | Stage in parent directory |
| Output path | `data/output.csv` | Find stage that produces output |

Sources: [dvc/repo/stage.py:71-98](), [dvc/utils/__init__.py:parse_target]()

---

## Summary

**Key Components:**

| Component | Purpose | Location |
|-----------|---------|----------|
| `reproduce()` | Entry point for pipeline reproduction | [repo/reproduce.py:210-249]() |
| `run()` | Entry point for stage creation | [repo/run.py:16-36]() |
| `plan_repro()` | Graph-based execution planning | [repo/reproduce.py:65-109]() |
| `_reproduce()` | Execution loop with error handling | [repo/reproduce.py:158-206]() |
| `run_stage()` | Stage execution with cache checking | [stage/run.py:166-183]() |
| `cmd_run()` | Command execution | [stage/run.py:139-153]() |

**Execution Philosophy:**

DVC's reproduction system uses dependency graphs and checksums to minimize redundant computation while ensuring correctness. The run cache, graph traversal algorithms, and error handling strategies work together to provide efficient, reliable pipeline execution.

Sources: [dvc/repo/reproduce.py](), [dvc/stage/run.py](), [dvc/repo/run.py]()

---

# Page: External Repository Integration

# External Repository Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dvc/dependency/repo.py](dvc/dependency/repo.py)
- [dvc/exceptions.py](dvc/exceptions.py)
- [dvc/repo/__init__.py](dvc/repo/__init__.py)
- [dvc/repo/get.py](dvc/repo/get.py)
- [tests/func/test_external_repo.py](tests/func/test_external_repo.py)
- [tests/func/test_get.py](tests/func/test_get.py)
- [tests/func/test_import.py](tests/func/test_import.py)

</details>



## Purpose and Scope

This document describes how DVC enables access to data and outputs from external DVC and Git repositories. It covers the mechanisms for fetching files from remote repositories using `dvc get`, how external repositories are opened and managed, and how dependencies on external repositories work in the context of `dvc import` (see [Importing Data](#4.2) for details on the import operation itself).

The focus is on the infrastructure that allows DVC to treat external repositories as data sources, including repository cloning, filesystem abstraction, configuration handling, and performance optimizations.

---

## Overview

DVC provides two primary mechanisms for working with external repositories:

| Operation | Purpose | Creates Dependency | Example Use Case |
|-----------|---------|-------------------|------------------|
| `dvc get` | One-time file download | No | Downloading a model file for inference |
| `dvc import` | Tracked dependency | Yes | Creating a pipeline stage that depends on external data |

Both operations leverage a common infrastructure that:
- Opens external repositories (Git/DVC) from URLs or local paths
- Provides filesystem-like access to versioned data
- Handles authentication and remote storage configuration
- Optimizes performance through caching and cloning strategies

**Sources:** [dvc/repo/get.py:1-65](), [dvc/dependency/repo.py:1-169]()

---

## Architecture Overview

```mermaid
graph TB
    subgraph "User Operations"
        GetCmd["dvc get<br/>(one-time download)"]
        ImportCmd["dvc import<br/>(tracked dependency)"]
    end
    
    subgraph "External Repo Access"
        OpenRepo["Repo.open()<br/>open_repo()"]
        ExtRepoCtx["_external_repo()<br/>context manager"]
        RepoClones["CLONES cache<br/>(Git clones)"]
    end
    
    subgraph "Repository Layer"
        ExternalRepo["External Repo instance"]
        DVCFSExt["DVCFileSystem<br/>(subrepos=True)"]
        DataFSExt["DataFileSystem"]
    end
    
    subgraph "Dependency System"
        RepoDep["RepoDependency<br/>(for imports)"]
        DefRepo["def_repo dict<br/>{url, rev, rev_lock}"]
    end
    
    subgraph "Data Access"
        Download["download()<br/>filesystem operations"]
        Transfer["transfer()<br/>cache operations"]
    end
    
    GetCmd --> OpenRepo
    ImportCmd --> RepoDep
    
    OpenRepo --> ExtRepoCtx
    ExtRepoCtx --> RepoClones
    ExtRepoCtx --> ExternalRepo
    
    ExternalRepo --> DVCFSExt
    ExternalRepo --> DataFSExt
    
    RepoDep --> DefRepo
    RepoDep --> DVCFSExt
    
    GetCmd --> Download
    DVCFSExt --> Transfer
    DataFSExt --> Transfer
    
    style OpenRepo fill:#e1f5ff
    style RepoDep fill:#fff4e1
    style DVCFSExt fill:#ffe1e1
```

**Diagram: External Repository Integration Architecture**

The system provides two entry points: `dvc get` for one-time downloads and `dvc import` for tracked dependencies. Both use the repository opening infrastructure but differ in how they persist the relationship with the external repository.

**Sources:** [dvc/repo/__init__.py:76-100](), [dvc/repo/get.py:22-65](), [dvc/dependency/repo.py:17-169]()

---

## The `dvc get` Operation

### Basic Flow

The `get()` function in [dvc/repo/get.py:22-65]() implements a read-only operation to download files from external repositories:

```mermaid
sequenceDiagram
    participant User
    participant get
    participant Repo
    participant FS as "DVCFileSystem/DataFileSystem"
    participant download
    
    User->>get: get(url, path, out)
    get->>get: resolve_output(path, out, force)
    get->>get: Check is_valid_filename()
    get->>Repo: Repo.open(url, rev, subrepos=True)
    Repo-->>get: repo instance
    
    alt Absolute path
        get->>FS: DataFileSystem(index=repo.index.data["local"])
    else Relative path
        get->>FS: repo.dvcfs
    end
    
    get->>download: download(fs, fs_path, out, jobs)
    download-->>User: File downloaded
```

**Diagram: `dvc get` Operation Sequence**

**Sources:** [dvc/repo/get.py:22-65]()

### Key Components

| Component | Role | Code Reference |
|-----------|------|----------------|
| `resolve_output()` | Determines output path, validates force flag | [dvc/repo/get.py:37]() |
| `is_valid_filename()` | Prevents getting `.dvc` files | [dvc/repo/get.py:39-40]() |
| `Repo.open()` | Opens external repository | [dvc/repo/get.py:45-53]() |
| Filesystem selection | Chooses `DataFileSystem` or `DVCFileSystem` | [dvc/repo/get.py:58-63]() |
| `download()` | Performs actual file transfer | [dvc/repo/get.py:64]() |

### Filesystem Selection Logic

The function uses different filesystem implementations based on path type:

```mermaid
graph LR
    PathCheck{"Is path<br/>absolute?"}
    DataFS["DataFileSystem<br/>index=repo.index.data['local']"]
    DVCFS["repo.dvcfs<br/>(DVCFileSystem)"]
    
    PathCheck -->|Yes| DataFS
    PathCheck -->|No| DVCFS
```

**Diagram: Filesystem Selection in `dvc get`**

For absolute paths, `DataFileSystem` is used with the local index. For relative paths, the repository's `DVCFileSystem` is used, which handles both DVC-tracked and Git-tracked files.

**Sources:** [dvc/repo/get.py:58-64]()

### Error Handling

The `GetDVCFileError` exception [dvc/repo/get.py:15-20]() prevents users from accidentally downloading `.dvc` metafiles instead of actual data:

```python
class GetDVCFileError(DvcException):
    def __init__(self):
        super().__init__(
            "the given path is a DVC file, you must specify a data file or a directory"
        )
```

**Sources:** [dvc/repo/get.py:15-20]()

---

## External Repository Opening

### The `Repo.open()` Static Method

The `Repo` class provides a static method for opening external repositories:

**Location:** [dvc/repo/__init__.py:303-306]()

```python
@staticmethod
def open(url: Optional[str], *args, **kwargs) -> "Repo":
    from .open_repo import open_repo
    return open_repo(url, *args, **kwargs)
```

This delegates to the `open_repo()` function which implements the actual repository opening logic.

### Repository Opening Parameters

External repositories support various configuration options:

| Parameter | Purpose | Used By |
|-----------|---------|---------|
| `url` | Repository URL or path | All operations |
| `rev` | Git revision (branch, tag, commit) | Version pinning |
| `subrepos` | Enable subrepo traversal | `dvc get`, `dvc import` |
| `config` | Custom configuration dict or path | Remote override |
| `remote` | Specific remote to use | Data access |
| `remote_config` | Remote configuration override | Authentication |

**Sources:** [dvc/repo/__init__.py:135-149](), [dvc/repo/get.py:22-32]()

### Clone Caching Strategy

External repositories are cloned and cached to avoid repeated network operations. The `CLONES` cache in the `open_repo` module tracks cloned repositories:

```mermaid
graph TB
    Request["Repository access request<br/>(url, rev)"]
    CacheCheck{"CLONES<br/>cache hit?"}
    Reuse["Reuse existing clone<br/>fetch if needed"]
    Clone["Git.clone()<br/>(shallow if rev specified)"]
    UpdateCache["Update CLONES[url]"]
    ReturnRepo["Return Repo instance"]
    
    Request --> CacheCheck
    CacheCheck -->|Hit| Reuse
    CacheCheck -->|Miss| Clone
    Clone --> UpdateCache
    Reuse --> ReturnRepo
    UpdateCache --> ReturnRepo
```

**Diagram: Clone Caching Strategy**

Shallow cloning is used when a specific revision is requested, reducing download time and disk usage.

**Sources:** [tests/func/test_external_repo.py:126-178]()

---

## Repository Dependencies (RepoDependency)

### Overview

The `RepoDependency` class [dvc/dependency/repo.py:17-169]() represents a dependency on a file or directory in an external repository. This is used by `dvc import` to track the relationship between the current repository and the external source.

```mermaid
classDiagram
    class Dependency {
        +stage: Stage
        +def_path: str
        +hash_info: HashInfo
        +download()
        +save()
    }
    
    class RepoDependency {
        +def_repo: dict
        +fs: DVCFileSystem
        +fs_path: str
        +PARAM_URL: str
        +PARAM_REV: str
        +PARAM_REV_LOCK: str
        +PARAM_CONFIG: str
        +PARAM_REMOTE: str
        +_make_fs()
        +workspace_status()
        +update()
        +download()
    }
    
    class DVCFileSystem {
        +repo: Repo
        +subrepos: bool
    }
    
    Dependency <|-- RepoDependency
    RepoDependency --> DVCFileSystem
    RepoDependency --> "def_repo dict"
```

**Diagram: RepoDependency Class Structure**

**Sources:** [dvc/dependency/repo.py:17-169]()

### Definition Structure (def_repo)

The `def_repo` dictionary captures the external repository specification:

| Field | Required | Purpose | Example |
|-------|----------|---------|---------|
| `url` | Yes | Repository location | `/path/to/repo` or `https://github.com/user/repo` |
| `rev` | No | Desired revision | `main`, `v1.0.0` |
| `rev_lock` | Auto | Resolved commit SHA | `abc123...` |
| `config` | No | Configuration override | `{"cache": {...}}` or `/path/to/config` |
| `remote` | No | Remote name or config | `"myremote"` or `{"url": "s3://..."}` |

**Sources:** [dvc/dependency/repo.py:18-33]()

### Schema Definition

The `REPO_SCHEMA` validates the structure of external repository dependencies:

**Location:** [dvc/dependency/repo.py:25-33]()

```python
REPO_SCHEMA: ClassVar[dict] = {
    PARAM_REPO: {
        vol.Required(PARAM_URL): str,
        PARAM_REV: str,
        PARAM_REV_LOCK: str,
        PARAM_CONFIG: vol.Any(str, dict),
        PARAM_REMOTE: vol.Any(str, dict),
    }
}
```

### Filesystem Creation

The `_make_fs()` method [dvc/dependency/repo.py:129-164]() creates a `DVCFileSystem` for the external repository:

```mermaid
graph TB
    MakeFS["_make_fs(rev, locked)"]
    ParseRemote{"remote<br/>type?"}
    RemoteDict["remote = None<br/>remote_config = dict"]
    RemoteStr["remote = str<br/>remote_config = None"]
    ParseConfig{"config<br/>type?"}
    LoadConfig["Config.load_file(config)"]
    ConfigDict["config = dict"]
    SetupCache["Setup cache to use<br/>local repo's cache"]
    CreateDVCFS["DVCFileSystem(<br/>url, rev, config,<br/>remote, remote_config)"]
    
    MakeFS --> ParseRemote
    ParseRemote -->|dict| RemoteDict
    ParseRemote -->|str| RemoteStr
    RemoteDict --> ParseConfig
    RemoteStr --> ParseConfig
    ParseConfig -->|str path| LoadConfig
    ParseConfig -->|dict| ConfigDict
    LoadConfig --> SetupCache
    ConfigDict --> SetupCache
    SetupCache --> CreateDVCFS
```

**Diagram: DVCFileSystem Creation for External Repository**

**Key behavior:** The method overrides the external repository's cache configuration to use the local repository's cache [dvc/dependency/repo.py:154-155](). This ensures that data is not re-downloaded when the same files are accessed from multiple external repositories.

**Sources:** [dvc/dependency/repo.py:129-164]()

### Revision Locking

The `save()` method [dvc/dependency/repo.py:64-67]() locks the revision to the current commit:

```python
def save(self):
    rev = self.fs.repo.get_rev()
    if self.def_repo.get(self.PARAM_REV_LOCK) is None:
        self.def_repo[self.PARAM_REV_LOCK] = rev
```

This ensures reproducibility: when a stage is first created, the exact commit SHA is recorded, even if the user specified a branch name.

### Update Detection

The `workspace_status()` method [dvc/dependency/repo.py:52-59]() checks if updates are available:

```python
def workspace_status(self):
    current = self._make_fs(locked=True).repo.get_rev()
    updated = self._make_fs(locked=False).repo.get_rev()
    
    if current != updated:
        return {str(self): "update available"}
    
    return {}
```

It compares the locked revision against the latest revision to determine if `dvc update` would fetch new changes.

**Sources:** [dvc/dependency/repo.py:52-67]()

### Download with State Preservation

The `download()` method [dvc/dependency/repo.py:96-115]() downloads files and preserves hash information:

```mermaid
sequenceDiagram
    participant RepoDep as RepoDependency
    participant Base as Dependency.download()
    participant Cache as CacheManager
    participant State as StateBase
    
    RepoDep->>Base: super().download(to, jobs)
    Base-->>RepoDep: files list
    
    loop For each file
        RepoDep->>RepoDep: Extract hash_info from dvc_info
        alt Has hash_info
            RepoDep->>RepoDep: Collect (path, hash, info)
        end
    end
    
    RepoDep->>Cache: Get cache instance
    RepoDep->>State: state.save_many(hashes, fs)
    Note over State: Avoids re-hashing<br/>on future operations
```

**Diagram: Download with Hash State Preservation**

This optimization saves the hash information directly to the state database, avoiding the need to re-hash files after download.

**Sources:** [dvc/dependency/repo.py:96-115]()

---

## DVCFileSystem and External Repos

### Subrepo Support

When `subrepos=True` is specified, the `DVCFileSystem` traverses Git submodules and DVC subrepos within the external repository:

```mermaid
graph TB
    RootRepo["Root External Repo"]
    Subrepo1["Subrepo A<br/>(Git submodule)"]
    Subrepo2["Subrepo B<br/>(Nested DVC repo)"]
    File1["foo.txt<br/>(DVC-tracked)"]
    File2["bar.txt<br/>(Git-tracked)"]
    File3["baz.txt<br/>(DVC-tracked in subrepo)"]
    
    RootRepo --> File1
    RootRepo --> File2
    RootRepo --> Subrepo1
    RootRepo --> Subrepo2
    Subrepo2 --> File3
    
    DVCFSAccess["DVCFileSystem<br/>(subrepos=True)"]
    DVCFSAccess -.-> File1
    DVCFSAccess -.-> File2
    DVCFSAccess -.-> File3
    DVCFSAccess -.Traverses.-> Subrepo1
    DVCFSAccess -.Traverses.-> Subrepo2
```

**Diagram: Subrepo Traversal in DVCFileSystem**

The filesystem transparently handles files in subrepos, making them accessible as if they were in a flat structure.

**Sources:** [tests/func/test_import.py:486-520](), [tests/func/test_external_repo.py:180-230]()

### Path Resolution

External repository paths can be:
- **Relative paths**: Resolved within the repository structure (e.g., `data/train.csv`)
- **Absolute paths**: Treated as workspace paths using `DataFileSystem`
- **Subrepo paths**: Automatically resolved through subrepo traversal (e.g., `subrepo/data/file.txt`)

**Sources:** [dvc/repo/get.py:58-64]()

---

## Configuration and Remote Handling

### Configuration Options

External repositories can be accessed with custom configuration in three ways:

1. **Config Dictionary:** Pass a dictionary with configuration overrides
2. **Config File Path:** Pass a path to a configuration file
3. **Remote Configuration:** Specify remote name or inline remote config

```mermaid
graph TB
    ConfigOpts["Configuration Options"]
    
    ConfigDict["config={<br/>'cache': {...},<br/>'remote': {...}<br/>}"]
    ConfigFile["config='/path/to/config'"]
    RemoteInline["remote_config={<br/>'url': 's3://...',<br/>'access_key': '...'<br/>}"]
    RemoteName["remote='myremote'"]
    
    ConfigOpts --> ConfigDict
    ConfigOpts --> ConfigFile
    ConfigOpts --> RemoteInline
    ConfigOpts --> RemoteName
    
    Merge["Configuration Merging"]
    ConfigDict --> Merge
    ConfigFile --> Merge
    RemoteInline --> Merge
    RemoteName --> Merge
    
    Merge --> FinalConfig["Final DVCFileSystem<br/>configuration"]
```

**Diagram: Configuration Options for External Repositories**

**Sources:** [dvc/dependency/repo.py:129-164](), [tests/func/test_import.py:661-728]()

### Remote and Config Validation

The system validates that incompatible configuration options are not used together:

**Location:** [tests/func/test_import.py:711-728]()

The test verifies that passing both a `config` file path and both `remote` and `remote_config` raises a `ValueError`, preventing ambiguous configuration.

### Cache Override Strategy

For external repositories, the cache configuration is overridden to use the local repository's cache:

**Location:** [dvc/dependency/repo.py:154-155]()

```python
config["cache"] = self.repo.config["cache"]
config["cache"]["dir"] = self.repo.cache.local_cache_dir
```

This ensures:
- **No duplicate downloads:** Files already in the local cache are reused
- **Consistent storage:** All data uses the local cache directory
- **Remote access:** The external repo's remote configuration is still used for fetching

**Sources:** [dvc/dependency/repo.py:152-155]()

---

## Data Transfer and Optimization

### Hash-Based Optimization

When importing or getting files from external repositories, DVC uses existing hash information to avoid re-hashing:

```mermaid
sequenceDiagram
    participant User
    participant Get as "get() / import()"
    participant DVCFS as DVCFileSystem
    participant Transfer as "transfer()"
    participant LocalCache as "Local Cache"
    
    User->>Get: Request file from external repo
    Get->>DVCFS: Access file with dvc_info
    DVCFS-->>Get: File info with hash_info
    
    alt Hash info available
        Get->>LocalCache: Check if hash exists
        alt Hash in cache
            Get->>LocalCache: Link/copy from cache
            Note over Get,LocalCache: No download needed
        else Hash not in cache
            Get->>Transfer: Transfer using hash_info
        end
    else No hash info
        Get->>Transfer: Download and hash
    end
    
    Transfer-->>User: File downloaded
```

**Diagram: Hash-Based Transfer Optimization**

This optimization is particularly effective for:
- Files previously downloaded from the same or different external repos
- Files shared across multiple import operations
- Chained imports (importing from a repo that itself imported data)

**Sources:** [dvc/dependency/repo.py:103-115](), [tests/func/test_import.py:746-767]()

### Chained Import Optimization

DVC supports chained imports where repository B imports from repository A, and repository C imports from repository B:

**Test case:** [tests/func/test_import.py:598-629]()

The system ensures that:
1. Files are fetched from the original upstream remote (A's remote)
2. Intermediate repository (B) cache is not required
3. No duplicate downloads occur if cache is populated

**Sources:** [tests/func/test_import.py:598-629]()

---

## Exception Handling

### External Repository Exceptions

DVC defines specific exceptions for external repository operations:

| Exception | When Raised | Code Location |
|-----------|-------------|---------------|
| `NoRemoteInExternalRepoError` | External repo has no configured remote | [dvc/exceptions.py:264-267]() |
| `NoOutputInExternalRepoError` | Requested path not found as DVC output | [dvc/exceptions.py:269-277]() |
| `PathMissingError` | Path doesn't exist as DVC output or Git file | [dvc/exceptions.py:284-297]() |
| `GetDVCFileError` | User tries to get `.dvc` metafile | [dvc/repo/get.py:15-20]() |
| `FileExistsLocallyError` | Output path already exists (without force) | [dvc/exceptions.py:208-218]() |

### Error Context

The exceptions provide detailed context:

**Example:** `NoOutputInExternalRepoError` [dvc/exceptions.py:269-277]()

```python
def __init__(self, path, external_repo_path, external_repo_url):
    from dvc.utils import relpath
    
    super().__init__(
        f"Output {relpath(path, external_repo_path)!r} "
        f"not found in target repository '{external_repo_url}'"
    )
```

This includes both the relative path and the repository URL, helping users understand exactly what went wrong.

**Sources:** [dvc/exceptions.py:208-302]()

---

## Usage Patterns

### Pattern 1: Simple Get

Download a specific file or directory from an external repository:

```python
Repo.get(url="https://github.com/user/repo", path="data/model.pkl", out="model.pkl")
```

**Sources:** [tests/func/test_get.py:16-24]()

### Pattern 2: Get with Revision

Download from a specific Git revision:

```python
Repo.get(url=repo_url, path="data/train.csv", out="train.csv", rev="v1.0.0")
```

**Sources:** [tests/func/test_get.py:126-132]()

### Pattern 3: Import with Tracking

Create a dependency that tracks an external source:

```python
dvc.imp(url=repo_url, path="data/dataset.csv", out="imported_dataset.csv")
```

This creates a `.dvc` file with the external repository dependency recorded.

**Sources:** [tests/func/test_import.py:21-35]()

### Pattern 4: Import with Custom Configuration

Import with specific remote configuration:

```python
dvc.imp(
    url=repo_url,
    path="data/file",
    out="output",
    config={"remote": {"myremote": {"url": "s3://bucket"}}},
)
```

**Sources:** [tests/func/test_import.py:699-708]()

### Pattern 5: Import from Subrepo

Import from a file within a subrepo:

```python
dvc.imp(url=repo_url, path="subrepo/dir/file.txt", out="file.txt")
```

The `subrepos=True` flag in the repository opening ensures subrepos are traversed.

**Sources:** [tests/func/test_import.py:506-520]()

---

## Performance Considerations

### Clone Caching

External repositories are cloned once per URL and reused across operations. The `CLONES` cache maintains:

| Information | Purpose |
|-------------|---------|
| Clone directory path | Where the repository is stored |
| Shallow flag | Whether the clone is shallow |

Subsequent operations with different revisions may trigger a `fetch(unshallow=True)` if needed.

**Sources:** [tests/func/test_external_repo.py:126-178]()

### State Database Optimization

Downloaded files have their hashes saved to the state database [dvc/dependency/repo.py:114-115](), avoiding re-hashing on:
- Future `dvc status` checks
- Pipeline reproduction
- Cache operations

### Jobs Parameter

Both `get()` and `imp()` accept a `jobs` parameter for parallel file transfers:

**Location:** [dvc/repo/get.py:27]()

This is passed through to the underlying transfer operations for downloading multiple files concurrently.

**Sources:** [tests/func/test_import.py:575-596]()

---

## Summary

External repository integration in DVC provides a robust foundation for:

1. **One-time access:** Using `dvc get` for read-only file downloads
2. **Tracked dependencies:** Using `dvc import` to create reproducible pipeline dependencies
3. **Version control:** Pinning to specific Git revisions with automatic locking
4. **Optimization:** Reusing clones and cache entries across operations
5. **Flexibility:** Supporting custom configurations, remotes, and subrepos

The system abstracts the complexity of working with external repositories through:
- The `RepoDependency` class for dependency tracking
- The `DVCFileSystem` for transparent data access
- Smart caching strategies for clones and data
- Hash preservation to avoid redundant operations

**Sources:** [dvc/repo/get.py:1-65](), [dvc/dependency/repo.py:1-169](), [dvc/repo/__init__.py:303-306]()

---

# Page: Experiment Management

# Experiment Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dvc/commands/experiments/show.py](dvc/commands/experiments/show.py)
- [dvc/repo/experiments/__init__.py](dvc/repo/experiments/__init__.py)
- [dvc/repo/experiments/collect.py](dvc/repo/experiments/collect.py)
- [dvc/repo/experiments/executor/base.py](dvc/repo/experiments/executor/base.py)
- [dvc/repo/experiments/show.py](dvc/repo/experiments/show.py)
- [tests/func/experiments/test_experiments.py](tests/func/experiments/test_experiments.py)
- [tests/func/experiments/test_show.py](tests/func/experiments/test_show.py)
- [tests/unit/command/test_experiments.py](tests/unit/command/test_experiments.py)
- [tests/unit/repo/experiments/test_collect.py](tests/unit/repo/experiments/test_collect.py)

</details>



## Purpose and Scope

This document provides an overview of DVC's experiment management system, which enables ML practitioners to track, compare, and manage multiple experimental runs. The system provides commands for running experiments (`dvc exp run`), queuing them for later execution, comparing results, and sharing experiments across teams.

For details on the queue system and executors, see [Queue System and Executors](#5.2). For information about experiment storage and data collection mechanisms, see [Experiment Storage and Collection](#5.3).

## System Overview

The experiment management system is built around the `Experiments` class, which coordinates experiment execution, storage, and retrieval. Experiments are stored as Git references under `refs/exps/` and can be executed in different environments (workspace, isolated temp directories, or asynchronously via Celery workers).

**Architecture: Experiment Management Components**

```mermaid
graph TB
    subgraph "User Interface"
        ExpRun["dvc.repo.experiments.run.run()"]
        ExpShow["dvc.repo.experiments.show.show()"]
        ExpApply["dvc.repo.experiments.apply.apply()"]
        ExpPush["dvc.repo.experiments.push.push()"]
    end
    
    subgraph "Core Management"
        Experiments["Experiments class<br/>dvc/repo/experiments/__init__.py:43-390"]
        ExpCache["ExpCache<br/>dvc/repo/experiments/cache.py"]
    end
    
    subgraph "Queue Backends"
        WorkspaceQueue["WorkspaceQueue<br/>workspace.py"]
        TempDirQueue["TempDirQueue<br/>tempdir.py"]
        CeleryQueue["LocalCeleryQueue<br/>celery.py"]
    end
    
    subgraph "Storage Layer"
        GitRefs["Git Refs<br/>refs/exps/<baseline>/<name>"]
        Stashes["Stash System<br/>WORKSPACE_STASH<br/>CELERY_STASH"]
        ApplyStash["ApplyStash<br/>APPLY_STASH"]
    end
    
    subgraph "Execution"
        BaseExecutor["BaseExecutor<br/>executor/base.py:110"]
        WorkspaceExecutor["WorkspaceExecutor"]
        TempDirExecutor["TempDirExecutor"]
    end
    
    subgraph "Data Collection"
        Collect["collect()<br/>collect.py:268"]
        CollectRev["collect_rev()<br/>collect.py:27"]
        SerializableExp["SerializableExp"]
    end
    
    ExpRun --> Experiments
    ExpShow --> Experiments
    ExpApply --> Experiments
    ExpPush --> Experiments
    
    Experiments --> WorkspaceQueue
    Experiments --> TempDirQueue
    Experiments --> CeleryQueue
    Experiments --> ExpCache
    
    WorkspaceQueue --> WorkspaceExecutor
    TempDirQueue --> TempDirExecutor
    CeleryQueue --> BaseExecutor
    
    BaseExecutor --> GitRefs
    WorkspaceQueue --> Stashes
    CeleryQueue --> Stashes
    
    ExpShow --> Collect
    Collect --> CollectRev
    CollectRev --> ExpCache
    CollectRev --> SerializableExp
    
    Experiments --> ApplyStash
```

Sources: [dvc/repo/experiments/__init__.py:1-390](), [dvc/repo/experiments/collect.py:1-348](), [dvc/repo/experiments/executor/base.py:1-838]()

## The Experiments Class

The `Experiments` class is the primary interface for experiment management, instantiated as `repo.experiments` on every `Repo` object. It requires an SCM (Git) backend and will raise `NoSCMError` if the repository is configured with `no_scm=True`.

**Key Properties and Methods**

| Property/Method | Purpose | File Reference |
|----------------|---------|----------------|
| `workspace_queue` | Immediate execution in current workspace | [dvc/repo/experiments/__init__.py:79-83]() |
| `tempdir_queue` | Isolated execution in temporary directory | [dvc/repo/experiments/__init__.py:85-91]() |
| `celery_queue` | Asynchronous execution via Celery workers | [dvc/repo/experiments/__init__.py:93-97]() |
| `cache` | Performance cache for experiment data | [dvc/repo/experiments/__init__.py:103-105]() |
| `stash_revs` | Dict of stashed experiment entries | [dvc/repo/experiments/__init__.py:107-112]() |
| `run()` | Run experiments synchronously or queue them | [dvc/repo/experiments/__init__.py:351-354]() |
| `show()` | Display experiment results in table format | [dvc/repo/experiments/__init__.py:346-349]() |
| `apply()` | Apply experiment changes to workspace | [dvc/repo/experiments/__init__.py:331-334]() |

Sources: [dvc/repo/experiments/__init__.py:43-105]()

**Initialization and SCM Requirements**

```mermaid
graph LR
    Repo["Repo instance"]
    Experiments["Experiments<br/>__init__(repo)"]
    SCMCheck{"config['core']<br/>['no_scm']?"}
    NoSCMError["raise NoSCMError"]
    ValidSCM["self.scm<br/>property"]
    EmptyCheck{"scm.no_commits?"}
    SCMError["raise SCMError"]
    Ready["Experiments Ready"]
    
    Repo --> Experiments
    Experiments --> SCMCheck
    SCMCheck -->|"True"| NoSCMError
    SCMCheck -->|"False"| ValidSCM
    ValidSCM --> EmptyCheck
    EmptyCheck -->|"True"| SCMError
    EmptyCheck -->|"False"| Ready
```

Sources: [dvc/repo/experiments/__init__.py:52-67]()

## Experiment Creation and Execution

Experiments are created by calling the `new()` method, which validates the experiment name, checks for conflicts, and enqueues the experiment to the appropriate queue backend. The execution flow depends on whether the experiment is run immediately or queued for later.

**Experiment Creation Flow**

```mermaid
graph TB
    Start["reproduce_one() or<br/>queue_one()"]
    New["new(queue, **kwargs)"]
    NameCheck{"name<br/>provided?"}
    CheckRef["check_ref_format()<br/>ExpRefInfo validation"]
    ForceCheck{"force=True<br/>or ref not exists?"}
    ExistError["raise<br/>ExperimentExistsError"]
    QueuePut["queue.put(*args, **kwargs)"]
    Entry["QueueEntry created"]
    
    Start --> New
    New --> NameCheck
    NameCheck -->|"Yes"| CheckRef
    NameCheck -->|"No"| QueuePut
    CheckRef --> ForceCheck
    ForceCheck -->|"No, exists"| ExistError
    ForceCheck -->|"Yes"| QueuePut
    QueuePut --> Entry
```

Sources: [dvc/repo/experiments/__init__.py:202-218]()

**Execution Modes**

The system supports three execution modes, each with different isolation and concurrency characteristics:

| Mode | Queue Class | Execution Location | Use Case |
|------|-------------|-------------------|----------|
| Workspace | `WorkspaceQueue` | Current working directory | Quick iterations, immediate feedback |
| TempDir | `TempDirQueue` | Isolated temporary directory | Safe execution without modifying workspace |
| Celery | `LocalCeleryQueue` | Background workers | Multiple parallel experiments |

Sources: [dvc/repo/experiments/__init__.py:79-97]()

**Workspace Execution Example**

```mermaid
sequenceDiagram
    participant User
    participant Experiments
    participant WorkspaceQueue
    participant WorkspaceExecutor
    participant Git
    participant DVC
    
    User->>Experiments: run(targets, tmp_dir=False)
    Experiments->>Experiments: queue_one(workspace_queue)
    Experiments->>WorkspaceQueue: put(**kwargs)
    Experiments->>Experiments: _reproduce_queue(workspace_queue)
    Experiments->>WorkspaceQueue: reproduce()
    WorkspaceQueue->>WorkspaceExecutor: init_git() & reproduce()
    WorkspaceExecutor->>DVC: dvc.reproduce(*args, **kwargs)
    WorkspaceExecutor->>Git: commit results to EXEC_BRANCH
    WorkspaceExecutor-->>Experiments: ExecutorResult(exp_hash, ref_info)
    Experiments->>User: results dict {exp_rev: exp_hash}
```

Sources: [dvc/repo/experiments/__init__.py:114-133](), [dvc/repo/experiments/executor/base.py:449-539]()

## Experiment Storage

Experiments are stored using Git's reference mechanism under the `refs/exps/` namespace. Each experiment is a Git commit that can be independently tracked, compared, and shared. The reference structure encodes the baseline commit and experiment name.

**Reference Structure**

```mermaid
graph TB
    RefsExps["refs/exps/"]
    BaselineRev["<baseline_sha>/"]
    ExpName["<experiment_name>"]
    ExpCommit["Git Commit<br/>experiment data"]
    
    RefsExps --> BaselineRev
    BaselineRev --> ExpName
    ExpName --> ExpCommit
    
    ExecNamespace["refs/exps/exec/"]
    ExecBaseline["EXEC_BASELINE<br/>baseline reference"]
    ExecBranch["EXEC_BRANCH<br/>active experiment"]
    ExecApply["EXEC_APPLY<br/>last applied exp"]
    
    ExecNamespace --> ExecBaseline
    ExecNamespace --> ExecBranch
    ExecNamespace --> ExecApply
```

Sources: [dvc/repo/experiments/refs.py]() (referenced in imports)

**ExpRefInfo Class**

The `ExpRefInfo` class encapsulates experiment reference information, providing methods to construct and parse experiment references:

```mermaid
classDiagram
    class ExpRefInfo {
        +baseline_sha: str
        +name: str
        +from_ref(ref: str) ExpRefInfo
        +__str__() str
    }
    
    class ExpReferences {
        EXPS_NAMESPACE = "refs/exps"
        EXEC_NAMESPACE = "refs/exps/exec"
        EXEC_BASELINE = "refs/exps/exec/EXEC_BASELINE"
        EXEC_BRANCH = "refs/exps/exec/EXEC_BRANCH"
        EXEC_APPLY = "refs/exps/exec/EXEC_APPLY"
    }
    
    ExpRefInfo --> ExpReferences: uses constants
```

Sources: [dvc/repo/experiments/refs.py:20-28]() (referenced in imports), [dvc/repo/experiments/__init__.py:20-29]()

**Stash System**

For queued and temporary experiments, DVC uses a Git stash-based system. Different stash references are used for different purposes:

| Stash Reference | Purpose | Location |
|----------------|---------|----------|
| `WORKSPACE_STASH` | Workspace and tempdir experiments (shared) | [dvc/repo/experiments/refs.py]() |
| `CELERY_STASH` | Queued Celery experiments | [dvc/repo/experiments/refs.py]() |
| `CELERY_FAILED_STASH` | Failed Celery experiments | [dvc/repo/experiments/refs.py]() |
| `APPLY_STASH` | Experiment apply operations | [dvc/repo/experiments/refs.py]() |

Sources: [dvc/repo/experiments/__init__.py:21-30]()

## Experiment Collection and Display

The collection system gathers experiment data from multiple sources (Git refs, stashes, caches) and presents it in a unified view. The `collect()` function is the entry point for gathering experiment states.

**Collection Architecture**

```mermaid
graph TB
    Collect["collect(repo, revs, ...)<br/>collect.py:268"]
    IterRevs["iter_revs()<br/>determine baseline commits"]
    
    CollectWorkspace["collect_rev(repo, 'workspace')"]
    CollectQueued["collect_queued(repo, baseline_revs)"]
    CollectActive["collect_active(repo, baseline_revs)"]
    CollectFailed["collect_failed(repo, baseline_revs)"]
    CollectSuccessful["collect_successful(repo, baseline_revs)"]
    
    ExpState["ExpState objects"]
    
    Collect --> IterRevs
    Collect --> CollectWorkspace
    Collect --> CollectQueued
    Collect --> CollectActive
    Collect --> CollectFailed
    Collect --> CollectSuccessful
    
    CollectWorkspace --> ExpState
    CollectQueued --> ExpState
    CollectActive --> ExpState
    CollectFailed --> ExpState
    CollectSuccessful --> ExpState
```

Sources: [dvc/repo/experiments/collect.py:268-334]()

**ExpState and SerializableExp**

Experiment data is represented using two key data structures:

```mermaid
classDiagram
    class ExpState {
        +rev: str
        +name: Optional[str]
        +data: Optional[SerializableExp]
        +error: Optional[SerializableError]
        +experiments: Optional[list[ExpRange]]
        +dumpd() dict
    }
    
    class SerializableExp {
        +rev: str
        +timestamp: Optional[datetime]
        +params: dict
        +metrics: dict
        +deps: dict
        +outs: dict
        +meta: dict
        +from_repo(repo, rev, ...) SerializableExp
        +contains_error: bool
    }
    
    class ExpRange {
        +revs: list[ExpState]
        +name: Optional[str]
        +executor: Optional[ExecutorState]
    }
    
    ExpState --> SerializableExp: contains
    ExpState --> ExpRange: may have children
    ExpRange --> ExpState: contains list of
```

Sources: [dvc/repo/experiments/serialize.py]() (referenced in imports), [dvc/repo/experiments/collect.py:1-68]()

**Collection Process with Caching**

```mermaid
graph TB
    CollectRev["collect_rev(repo, rev)"]
    WorkspaceCheck{"rev == 'workspace'<br/>or force?"}
    CacheCheck["cache.get(rev)"]
    CacheHit{"cached?"}
    ReturnCached["return ExpState<br/>with cached data"]
    
    CollectRevInner["_collect_rev(repo, rev)<br/>switch to rev and collect"]
    SerializeExp["SerializableExp.from_repo()"]
    CachePut["cache.put(data)"]
    ReturnFresh["return ExpState<br/>with fresh data"]
    
    CollectRev --> WorkspaceCheck
    WorkspaceCheck -->|"No"| CacheCheck
    WorkspaceCheck -->|"Yes"| CollectRevInner
    CacheCheck --> CacheHit
    CacheHit -->|"Yes"| ReturnCached
    CacheHit -->|"No"| CollectRevInner
    CollectRevInner --> SerializeExp
    SerializeExp --> CachePut
    CachePut --> ReturnFresh
```

Sources: [dvc/repo/experiments/collect.py:27-88]()

## Show and Tabulate Operations

The `show()` function displays experiments in tabular format, supporting filtering, sorting, and multiple output formats (table, CSV, JSON, Markdown).

**Show Operation Flow**

```mermaid
graph TB
    ShowCmd["dvc exp show"]
    ShowFunc["show(repo, ...)<br/>show.py:24"]
    CollectFunc["collect(repo, ...)<br/>collect.py:268"]
    ExpStates["list[ExpState]"]
    
    OutputCheck{"output format?"}
    TabulateFunc["tabulate(exp_states)<br/>show.py:52"]
    TabularData["TabularData + headers"]
    ShowExperiments["show_experiments()<br/>format and render"]
    TableDisplay["Rich table or CSV"]
    
    JSONFormat["format as JSON"]
    JSONOutput["JSON output"]
    
    ShowCmd --> ShowFunc
    ShowFunc --> CollectFunc
    CollectFunc --> ExpStates
    ExpStates --> OutputCheck
    OutputCheck -->|"table/csv"| TabulateFunc
    OutputCheck -->|"json"| JSONFormat
    TabulateFunc --> TabularData
    TabularData --> ShowExperiments
    ShowExperiments --> TableDisplay
    JSONFormat --> JSONOutput
```

Sources: [dvc/repo/experiments/show.py:24-49](), [dvc/commands/experiments/show.py:142-194]()

**Tabulate Process**

The `tabulate()` function converts experiment states into a tabular format with metrics, parameters, and dependencies:

```mermaid
graph LR
    ExpStates["ExpState list"]
    CollectNames["_collect_names()<br/>gather all metric/param names"]
    NormalizeHeaders["_normalize_headers()<br/>handle name collisions"]
    BuildRows["_build_rows()<br/>populate table cells"]
    TabularData["TabularData object"]
    DataHeaders["headers dict"]
    
    ExpStates --> CollectNames
    CollectNames --> NormalizeHeaders
    NormalizeHeaders --> BuildRows
    BuildRows --> TabularData
    NormalizeHeaders --> DataHeaders
```

Sources: [dvc/repo/experiments/show.py:52-109]()

**Table Structure**

| Column Category | Headers | Source |
|----------------|---------|--------|
| Metadata | Experiment, rev, typ, Created, parent, State, Executor | Fixed columns |
| Metrics | `metrics.yaml:metric_name` or `metric_name` | From experiment data |
| Parameters | `params.yaml:param_name` or `param_name` | From experiment data |
| Dependencies | Dependency file paths with hash values | From experiment data |

Sources: [dvc/repo/experiments/show.py:73-89]()

## Experiment Lifecycle Operations

**Common Operations Mapping**

| Operation | Entry Point | Purpose |
|-----------|-------------|---------|
| Run experiment | `experiments.run()` → `run.run()` | Execute pipeline with modified parameters |
| Queue experiment | `experiments.run(queue=True)` | Add experiment to queue for later execution |
| Show experiments | `experiments.show()` → `show.show()` | Display experiment comparison table |
| Apply experiment | `experiments.apply()` → `apply.apply()` | Apply experiment changes to workspace |
| Branch experiment | `experiments.branch()` → `branch.branch()` | Convert experiment to Git branch |
| Push experiments | `experiments.push()` → `push.push()` | Share experiments to Git remote |
| Pull experiments | `experiments.pull()` → `pull.pull()` | Fetch experiments from Git remote |
| Diff experiments | `experiments.diff()` → `diff.diff()` | Compare two experiments |
| Remove experiments | `experiments.remove()` → `remove.remove()` | Delete experiment references |

Sources: [dvc/repo/experiments/__init__.py:331-389]()

**Baseline Tracking**

Each experiment tracks its baseline commit (the commit from which it was derived):

```mermaid
graph TB
    GetBaseline["get_baseline(rev)"]
    CheckStash{"rev in<br/>stash_revs?"}
    ReturnStashBaseline["return entry.baseline_rev"]
    
    ExpRefsByRev["exp_refs_by_rev(scm, rev)"]
    CheckExpRef{"found exp ref?"}
    ReturnRefBaseline["return ref_info.baseline_sha"]
    
    ReturnNone["return None"]
    
    GetBaseline --> CheckStash
    CheckStash -->|"Yes"| ReturnStashBaseline
    CheckStash -->|"No"| ExpRefsByRev
    ExpRefsByRev --> CheckExpRef
    CheckExpRef -->|"Yes"| ReturnRefBaseline
    CheckExpRef -->|"No"| ReturnNone
```

Sources: [dvc/repo/experiments/__init__.py:271-289]()

## Error Handling and Failed Experiments

The system tracks failed experiments separately and can display them in experiment listings:

**Failed Experiment Tracking**

```mermaid
graph TB
    ExpExecution["Experiment execution"]
    Success{"execution<br/>successful?"}
    SuccessRef["commit to refs/exps/<baseline>/<name>"]
    SuccessStorage["Stored as successful"]
    
    FailedStash["CELERY_FAILED_STASH"]
    FailedStorage["Stored as failed"]
    CollectFailed["collect_failed()<br/>retrieves failed experiments"]
    
    ExpExecution --> Success
    Success -->|"Yes"| SuccessRef
    SuccessRef --> SuccessStorage
    Success -->|"No"| FailedStash
    FailedStash --> FailedStorage
    FailedStorage --> CollectFailed
```

Sources: [dvc/repo/experiments/collect.py:190-206](), [tests/func/experiments/test_show.py:216-243]()

**ExecutorInfo Status Tracking**

The `ExecutorInfo` class tracks experiment execution status through the `TaskStatus` enum:

| Status | Value | Meaning |
|--------|-------|---------|
| `PENDING` | 0 | Queued but not started |
| `PREPARING` | 1 | Setting up execution environment |
| `RUNNING` | 2 | Currently executing |
| `SUCCESS` | 3 | Completed successfully |
| `FAILED` | 4 | Execution failed |
| `CANCELED` | 5 | Execution canceled by user |
| `FINISHED` | 6 | Execution completed (legacy status) |

Sources: [dvc/repo/experiments/executor/base.py:53-61](), [dvc/repo/experiments/executor/base.py:63-108]()

---

# Page: Experiment Lifecycle

# Experiment Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dvc/commands/experiments/show.py](dvc/commands/experiments/show.py)
- [dvc/repo/experiments/__init__.py](dvc/repo/experiments/__init__.py)
- [dvc/repo/experiments/collect.py](dvc/repo/experiments/collect.py)
- [dvc/repo/experiments/executor/base.py](dvc/repo/experiments/executor/base.py)
- [dvc/repo/experiments/show.py](dvc/repo/experiments/show.py)
- [tests/func/experiments/test_experiments.py](tests/func/experiments/test_experiments.py)
- [tests/func/experiments/test_show.py](tests/func/experiments/test_show.py)
- [tests/unit/command/test_experiments.py](tests/unit/command/test_experiments.py)
- [tests/unit/repo/experiments/test_collect.py](tests/unit/repo/experiments/test_collect.py)

</details>



## Purpose and Scope

This document describes the complete lifecycle of experiments in DVC, from creation through execution to completion. It covers how experiments are initiated, queued, executed, and managed through various operations. For details on the queue system and executor implementations, see [Queue System and Executors](#5.2). For information about how experiments are stored and collected for display, see [Experiment Storage and Collection](#5.3).

## Overview

DVC experiments progress through a well-defined lifecycle from creation to completion. The `Experiments` class [dvc/repo/experiments/__init__.py:43-390]() serves as the central coordinator for all experiment operations, managing different execution queues and providing methods for creating, running, and manipulating experiments.

### Experiment Lifecycle Diagram

```mermaid
stateDiagram-v2
    [*] --> Created: "new() or run()"
    Created --> Queued: "queue=True"
    Created --> Preparing: "immediate execution"
    
    Queued --> Preparing: "reproduce_celery()"
    
    Preparing --> Running: "executor.reproduce()"
    
    Running --> Success: "execution completes"
    Running --> Failed: "execution error"
    
    Success --> Committed: "commit experiment"
    Committed --> Applied: "apply()"
    Committed --> Branched: "branch()"
    
    Failed --> [*]
    Applied --> [*]
    Branched --> [*]
    
    note right of Created
        Workspace or stash entry created
        via new() method
    end note
    
    note right of Queued
        Stored in celery_queue
        or workspace_queue
    end note
    
    note right of Running
        BaseExecutor.reproduce()
        executes pipeline
    end note
```

**Sources:** [dvc/repo/experiments/__init__.py:43-390](), [dvc/repo/experiments/executor/base.py:53-61](), [tests/func/experiments/test_experiments.py:34-59]()

## Experiment States

Experiments transition through distinct states tracked by `TaskStatus` enumeration. Each state represents a phase in the experiment's execution lifecycle.

| State | Value | Description |
|-------|-------|-------------|
| `PENDING` | 0 | Experiment created but not yet started |
| `PREPARING` | 1 | Setting up execution environment |
| `RUNNING` | 2 | Actively executing pipeline |
| `SUCCESS` | 3 | Completed successfully |
| `FAILED` | 4 | Execution encountered error |
| `CANCELED` | 5 | Manually canceled by user |
| `FINISHED` | 6 | Fully collected and processed |

**Sources:** [dvc/repo/experiments/executor/base.py:53-61]()

## The Experiments Class

The `Experiments` class provides the primary interface for experiment lifecycle management:

```mermaid
classDiagram
    class Experiments {
        +Repo repo
        +WorkspaceQueue workspace_queue
        +TempDirQueue tempdir_queue
        +LocalCeleryQueue celery_queue
        +ApplyStash apply_stash
        +ExpCache cache
        +new(queue, **kwargs) QueueEntry
        +reproduce_one(**kwargs) dict
        +reproduce_celery(entries, **kwargs) dict
        +run(*args, **kwargs)
        +apply(*args, **kwargs)
        +branch(*args, **kwargs)
        +show(*args, **kwargs)
        +diff(*args, **kwargs)
    }
    
    class WorkspaceQueue {
        +put(**kwargs) QueueEntry
        +reproduce() dict
    }
    
    class TempDirQueue {
        +put(**kwargs) QueueEntry
        +reproduce() dict
    }
    
    class LocalCeleryQueue {
        +put(**kwargs) QueueEntry
        +start_workers(count)
        +wait_for_start(entry)
        +follow(entry)
        +get_result(entry)
    }
    
    Experiments --> WorkspaceQueue
    Experiments --> TempDirQueue
    Experiments --> LocalCeleryQueue
```

**Sources:** [dvc/repo/experiments/__init__.py:43-106]()

### Key Properties

- **`workspace_queue`** [dvc/repo/experiments/__init__.py:79-83](): Handles immediate execution in the current workspace
- **`tempdir_queue`** [dvc/repo/experiments/__init__.py:85-91](): Executes experiments in isolated temporary directories
- **`celery_queue`** [dvc/repo/experiments/__init__.py:93-97](): Manages queued experiments for asynchronous execution
- **`stash_revs`** [dvc/repo/experiments/__init__.py:107-112](): Returns dictionary of stashed (queued) experiment revisions

## Creating Experiments

### The `new()` Method

Experiments are created through the `new()` method [dvc/repo/experiments/__init__.py:202-218](), which validates the experiment name, checks for conflicts, and enqueues the experiment:

```mermaid
sequenceDiagram
    participant User
    participant Experiments
    participant BaseStashQueue
    participant SCM
    
    User->>Experiments: "new(queue, name='exp-1', params=['foo=2'])"
    Experiments->>Experiments: "get baseline_sha from scm"
    
    alt name provided
        Experiments->>SCM: "check_ref_format(exp_ref)"
        Experiments->>SCM: "check if ref exists"
        alt ref exists and not force
            Experiments-->>User: "raise ExperimentExistsError"
        end
    end
    
    Experiments->>BaseStashQueue: "put(**kwargs)"
    BaseStashQueue->>BaseStashQueue: "create stash entry"
    BaseStashQueue-->>Experiments: "QueueEntry"
    Experiments-->>User: "QueueEntry"
```

**Sources:** [dvc/repo/experiments/__init__.py:202-218](), [tests/func/experiments/test_experiments.py:61-91]()

### Experiment Naming

Experiments can be named explicitly or auto-generated [dvc/repo/experiments/__init__.py:208-216]():

- **Named experiments**: User provides `name` parameter, validated for Git ref format
- **Auto-named experiments**: Generated as `exp-{exp_hash[:5]}` if no name provided [dvc/repo/experiments/executor/base.py:760]()
- **Name conflicts**: Raising `ExperimentExistsError` unless `force=True` is specified

**Sources:** [dvc/repo/experiments/__init__.py:202-218](), [tests/func/experiments/test_experiments.py:61-91]()

## Running Experiments

### Immediate Execution

The `reproduce_one()` method [dvc/repo/experiments/__init__.py:114-132]() executes a single experiment immediately:

```mermaid
graph TB
    A["reproduce_one(tmp_dir, copy_paths, message, **kwargs)"] --> B{"tmp_dir flag?"}
    B -->|"True"| C["tempdir_queue"]
    B -->|"False"| D["workspace_queue"]
    
    C --> E["queue_one()"]
    D --> E
    
    E --> F["_reproduce_queue()"]
    F --> G["queue.reproduce()"]
    G --> H["BaseExecutor.reproduce()"]
    H --> I["dvc.reproduce()"]
    I --> J["commit experiment"]
    J --> K["return results"]
    K --> L["_log_reproduced()"]
```

**Sources:** [dvc/repo/experiments/__init__.py:114-132](), [dvc/repo/experiments/__init__.py:232-254]()

### Asynchronous Execution

The `reproduce_celery()` method [dvc/repo/experiments/__init__.py:138-184]() handles queued experiment execution:

1. **Start workers**: Launch Celery worker processes [dvc/repo/experiments/__init__.py:152]()
2. **Wait for start**: Monitor each entry until execution begins [dvc/repo/experiments/__init__.py:161]()
3. **Follow logs**: Stream execution logs to user [dvc/repo/experiments/__init__.py:162]()
4. **Collect results**: Retrieve experiment results after completion [dvc/repo/experiments/__init__.py:165]()
5. **Handle failures**: Track and report failed experiments [dvc/repo/experiments/__init__.py:169-181]()

**Sources:** [dvc/repo/experiments/__init__.py:138-184](), [tests/func/experiments/test_experiments.py:464-481]()

## Executor Information

The `ExecutorInfo` dataclass [dvc/repo/experiments/executor/base.py:63-108]() tracks the state and results of experiment execution:

### ExecutorInfo Structure

| Field | Type | Description |
|-------|------|-------------|
| `git_url` | str | URL of the Git repository |
| `baseline_rev` | str | Baseline commit SHA |
| `location` | str | Execution location (workspace/tempdir) |
| `root_dir` | str | Repository root directory |
| `dvc_dir` | str | DVC directory path |
| `name` | Optional[str] | Experiment name |
| `wdir` | Optional[str] | Working directory |
| `result_hash` | Optional[str] | Result experiment hash |
| `result_ref` | Optional[str] | Result Git ref |
| `result_force` | bool | Whether to force overwrite |
| `status` | TaskStatus | Current execution status |

**Sources:** [dvc/repo/experiments/executor/base.py:63-108]()

### ExecutorResult

The `ExecutorResult` named tuple [dvc/repo/experiments/executor/base.py:47-51]() encapsulates the outcome of experiment execution:

```python
ExecutorResult(
    exp_hash: Optional[str],      # Experiment hash or None on failure
    ref_info: Optional[ExpRefInfo],  # Experiment reference information
    force: bool                    # Whether to force overwrite existing
)
```

**Sources:** [dvc/repo/experiments/executor/base.py:47-51](), [dvc/repo/experiments/executor/base.py:269-337]()

## Managing Experiments

### Key Management Operations

The `Experiments` class delegates to specialized modules for different management operations:

```mermaid
graph LR
    Experiments["Experiments"]
    
    Experiments --> Apply["apply()"]
    Experiments --> Branch["branch()"]
    Experiments --> Diff["diff()"]
    Experiments --> Show["show()"]
    Experiments --> Push["push()"]
    Experiments --> Pull["pull()"]
    Experiments --> Remove["remove()"]
    Experiments --> Rename["rename()"]
    
    Apply -.-> ApplyModule["dvc.repo.experiments.apply"]
    Branch -.-> BranchModule["dvc.repo.experiments.branch"]
    Diff -.-> DiffModule["dvc.repo.experiments.diff"]
    Show -.-> ShowModule["dvc.repo.experiments.show"]
    Push -.-> PushModule["dvc.repo.experiments.push"]
    Pull -.-> PullModule["dvc.repo.experiments.pull"]
    Remove -.-> RemoveModule["dvc.repo.experiments.remove"]
    Rename -.-> RenameModule["dvc.repo.experiments.rename"]
```

**Sources:** [dvc/repo/experiments/__init__.py:331-384]()

### Apply Operation

Applies an experiment's changes to the workspace [dvc/repo/experiments/__init__.py:331-334]():

```python
def apply(self, *args, **kwargs):
    from dvc.repo.experiments.apply import apply
    return apply(self.repo, *args, **kwargs)
```

### Branch Operation

Creates a Git branch from an experiment [dvc/repo/experiments/__init__.py:336-339]():

- Validates experiment reference exists
- Checks for branch name conflicts
- Creates branch at experiment commit

**Sources:** [dvc/repo/experiments/__init__.py:336-339](), [tests/func/experiments/test_experiments.py:240-273]()

### Show Operation

Collects and displays experiment data [dvc/repo/experiments/__init__.py:346-349]():

- Delegates to `show()` function from `dvc.repo.experiments.show`
- Returns list of `ExpState` objects representing experiments
- See [Experiment Storage and Collection](#5.3) for details

**Sources:** [dvc/repo/experiments/__init__.py:346-349](), [dvc/repo/experiments/show.py:24-49]()

## Experiment Retrieval

### Baseline Management

The `check_baseline()` method [dvc/repo/experiments/__init__.py:256-269]() validates that an experiment's baseline matches the current HEAD:

```mermaid
sequenceDiagram
    participant Caller
    participant Experiments
    participant SCM
    
    Caller->>Experiments: "check_baseline(exp_rev)"
    Experiments->>SCM: "get_rev() # current HEAD"
    
    alt exp_rev == baseline_sha
        Experiments-->>Caller: "return exp_rev"
    end
    
    Experiments->>Experiments: "_get_baseline(exp_rev)"
    
    alt exp_baseline == baseline_sha
        Experiments-->>Caller: "return exp_baseline"
    else mismatch
        Experiments-->>Caller: "raise BaselineMismatchError"
    end
```

**Sources:** [dvc/repo/experiments/__init__.py:256-269](), [tests/func/experiments/test_experiments.py:114-137]()

### Getting Experiment Names

The `get_exact_name()` method [dvc/repo/experiments/__init__.py:305-329]() retrieves preferred names for experiment revisions:

1. **Check Git refs**: Look for experiment branches/tags [dvc/repo/experiments/__init__.py:312-320]()
2. **Check stash**: Query stashed experiments [dvc/repo/experiments/__init__.py:322-323]()
3. **Check failed stash**: Query failed experiment queue [dvc/repo/experiments/__init__.py:325-327]()
4. **Return name or None**: Extract name from `ExpRefInfo` or return None

**Sources:** [dvc/repo/experiments/__init__.py:305-329]()

### Branch Retrieval

The `get_branch_by_rev()` method [dvc/repo/experiments/__init__.py:291-303]() finds the experiment branch containing a specific revision:

- Uses `exp_refs_by_rev()` to find matching experiment references
- Handles multiple branches with `allow_multiple` flag
- Raises `MultipleBranchError` if multiple branches found and not allowed

**Sources:** [dvc/repo/experiments/__init__.py:291-303]()

## Logging and User Feedback

### Reproduction Logging

The `_log_reproduced()` method [dvc/repo/experiments/__init__.py:186-200]() provides user feedback after experiment execution:

```python
# Displays experiment names or short SHAs
ui.write("\nRan experiment(s): {}".format(", ".join(names)))

# Provides different messages for workspace vs isolated execution
if tmp_dir:
    ui.write("To apply the results of an experiment to your workspace run:\n\n"
             "\tdvc exp apply <exp>")
else:
    ui.write("Experiment results have been applied to your workspace.")
```

**Sources:** [dvc/repo/experiments/__init__.py:186-200]()

## Integration with Git

Experiments leverage Git for version control and reference management:

### Git References

- **Experiment refs**: Stored under `refs/exps/` namespace [dvc/repo/experiments/__init__.py:26]()
- **Execution refs**: Track active execution state [dvc/repo/experiments/__init__.py:24-25]()
- **Stash refs**: Store queued experiments [dvc/repo/experiments/__init__.py:21-23]()

### SCM Integration

The `scm` property [dvc/repo/experiments/__init__.py:60-67]() provides access to Git operations:

```python
@property
def scm(self):
    from dvc.scm import SCMError
    
    if self.repo.scm.no_commits:
        raise SCMError("Empty Git repo. Add a commit to use experiments.")
    
    return self.repo.scm
```

**Sources:** [dvc/repo/experiments/__init__.py:60-67](), [tests/func/experiments/test_experiments.py:675-689]()

## Lifecycle Completion Flow

```mermaid
graph TB
    Start["Experiment Created"] --> Queue{"Execution Mode?"}
    
    Queue -->|"immediate"| WS["Workspace/TempDir Queue"]
    Queue -->|"queued"| CQ["Celery Queue"]
    
    WS --> WE["WorkspaceExecutor<br/>or TempDirExecutor"]
    CQ --> CE["CeleryExecutor"]
    
    WE --> Repro["BaseExecutor.reproduce()"]
    CE --> Repro
    
    Repro --> Checkout["dvc.checkout()"]
    Checkout --> Execute["dvc.reproduce()"]
    Execute --> Hash["hash_exp(stages)"]
    Hash --> Commit["commit()"]
    
    Commit --> Fetch["fetch_exps()"]
    Fetch --> Success["TaskStatus.SUCCESS"]
    
    Execute -.->|"error"| Failed["TaskStatus.FAILED"]
    
    Success --> Result["ExecutorResult"]
    Failed --> Result
    
    Result --> End["Experiment Complete"]
```

**Sources:** [dvc/repo/experiments/__init__.py:114-254](), [dvc/repo/experiments/executor/base.py:449-539]()

---

# Page: Queue System and Executors

# Queue System and Executors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dvc/commands/experiments/show.py](dvc/commands/experiments/show.py)
- [dvc/repo/experiments/__init__.py](dvc/repo/experiments/__init__.py)
- [dvc/repo/experiments/collect.py](dvc/repo/experiments/collect.py)
- [dvc/repo/experiments/executor/base.py](dvc/repo/experiments/executor/base.py)
- [dvc/repo/experiments/show.py](dvc/repo/experiments/show.py)
- [tests/func/experiments/test_experiments.py](tests/func/experiments/test_experiments.py)
- [tests/func/experiments/test_show.py](tests/func/experiments/test_show.py)
- [tests/unit/command/test_experiments.py](tests/unit/command/test_experiments.py)
- [tests/unit/repo/experiments/test_collect.py](tests/unit/repo/experiments/test_collect.py)

</details>



## Purpose and Scope

This document describes DVC's queue system and executor architecture for running experiments. The queue system manages experiment execution through three different execution modes (workspace, isolated temporary directory, and asynchronous task queue), each with its corresponding executor implementation. For information about experiment lifecycle management and storage, see [5.1 Experiment Lifecycle](#5.1) and [5.3 Experiment Storage and Collection](#5.3).

---

## Queue Architecture Overview

DVC provides three queue implementations that manage how experiments are executed:

| Queue Type | Executor | Execution Mode | Use Case |
|------------|----------|----------------|----------|
| `WorkspaceQueue` | `WorkspaceExecutor` | In-place in current workspace | Quick experiments, immediate feedback |
| `TempDirQueue` | `TempDirExecutor` | Isolated temporary directory | Safe experiments without affecting workspace |
| `LocalCeleryQueue` | `CeleryExecutor` | Asynchronous background tasks | Queued experiments, parallel execution |

All queues inherit from `BaseStashQueue` and use Git stashes to store experiment specifications before execution.

**Queue and Executor Architecture**

```mermaid
graph TB
    subgraph "Queue Layer"
        WQ["WorkspaceQueue<br/>(WORKSPACE_STASH)"]
        TQ["TempDirQueue<br/>(WORKSPACE_STASH)"]
        CQ["LocalCeleryQueue<br/>(CELERY_STASH)"]
        BSQ["BaseStashQueue<br/>(abstract)"]
    end
    
    subgraph "Executor Layer"
        WE["WorkspaceExecutor<br/>(location: 'workspace')"]
        TE["TempDirExecutor<br/>(location: 'tempdir')"]
        CE["CeleryExecutor<br/>(location: 'celery')"]
        BE["BaseExecutor<br/>(abstract)"]
    end
    
    subgraph "Storage"
        WS["Git Stash:<br/>WORKSPACE_STASH"]
        CS["Git Stash:<br/>CELERY_STASH"]
        FS["Git Stash:<br/>CELERY_FAILED_STASH"]
    end
    
    WQ --> WE
    TQ --> TE
    CQ --> CE
    
    WQ -.inherits.-> BSQ
    TQ -.inherits.-> BSQ
    CQ -.inherits.-> BSQ
    
    WE -.inherits.-> BE
    TE -.inherits.-> BE
    CE -.inherits.-> BE
    
    WQ --> WS
    TQ --> WS
    CQ --> CS
    CQ --> FS
```

Sources: [dvc/repo/experiments/__init__.py:79-97](), [dvc/repo/experiments/executor/base.py:110-126]()

---

## Queue Implementations

### Queue Instantiation

The `Experiments` class manages all three queues as cached properties:

```python
# WorkspaceQueue: immediate execution in current workspace
@cached_property
def workspace_queue(self) -> "WorkspaceQueue":
    from .queue.workspace import WorkspaceQueue
    return WorkspaceQueue(self.repo, WORKSPACE_STASH)

# TempDirQueue: execution in isolated temporary directory
# Note: shares WORKSPACE_STASH with workspace_queue
@cached_property
def tempdir_queue(self) -> "TempDirQueue":
    from .queue.tempdir import TempDirQueue
    return TempDirQueue(self.repo, WORKSPACE_STASH)

# LocalCeleryQueue: asynchronous task queue
@cached_property
def celery_queue(self) -> "LocalCeleryQueue":
    from .queue.celery import LocalCeleryQueue
    return LocalCeleryQueue(self.repo, CELERY_STASH, CELERY_FAILED_STASH)
```

Sources: [dvc/repo/experiments/__init__.py:79-97]()

### Queue Selection Logic

**Queue Selection Decision Flow**

```mermaid
graph TD
    Start["dvc.experiments.run()"]
    
    CheckQueue{"queue=True?"}
    CheckTmpDir{"tmp_dir=True?"}
    CheckRunAll{"run_all=True?"}
    
    UseCelery["Use LocalCeleryQueue<br/>Queue experiment for<br/>async execution"]
    UseTempDir["Use TempDirQueue<br/>Execute in isolated<br/>temp directory"]
    UseWorkspace["Use WorkspaceQueue<br/>Execute in current<br/>workspace"]
    RunCelery["reproduce_celery()<br/>Execute all queued<br/>experiments"]
    
    Start --> CheckQueue
    CheckQueue -->|Yes| UseCelery
    CheckQueue -->|No| CheckRunAll
    CheckRunAll -->|Yes| RunCelery
    CheckRunAll -->|No| CheckTmpDir
    CheckTmpDir -->|Yes| UseTempDir
    CheckTmpDir -->|No| UseWorkspace
```

Sources: [dvc/repo/experiments/__init__.py:114-132](), [dvc/repo/experiments/__init__.py:138-184]()

### WorkspaceQueue and TempDirQueue

Both `WorkspaceQueue` and `TempDirQueue` share the `WORKSPACE_STASH` reference because they operate immediately (push → execute → pop). The stash is only used transiently to store experiment parameters.

- **WorkspaceQueue**: Executes experiments directly in the current workspace, modifying files in place
- **TempDirQueue**: Creates an isolated temporary directory, executes there, and collects results without affecting the workspace

Sources: [dvc/repo/experiments/__init__.py:80-91]()

### LocalCeleryQueue

The `LocalCeleryQueue` uses separate stash references:
- `CELERY_STASH`: Stores queued experiments waiting for execution
- `CELERY_FAILED_STASH`: Stores failed experiments for inspection

The celery queue supports:
- Multiple queued experiments (`iter_queued()`)
- Active running experiments (`iter_active()`)
- Worker management (`start_workers()`, `shutdown()`)
- Result collection (`get_result()`)
- Log following (`follow()`)

Sources: [dvc/repo/experiments/__init__.py:93-97](), [dvc/repo/experiments/__init__.py:138-184]()

---

## Executor Architecture

### BaseExecutor Abstract Class

All executors inherit from `BaseExecutor`, which defines the common interface and execution logic.

**Key Attributes**

| Attribute | Type | Description |
|-----------|------|-------------|
| `root_dir` | `str` | Path to SCM root |
| `dvc_dir` | `str` | Path to .dvc dir relative to SCM root |
| `baseline_rev` | `str` | Experiment baseline revision |
| `wdir` | `Optional[str]` | Working directory relative to SCM root |
| `name` | `Optional[str]` | Experiment name |
| `location` | `str` | Executor location identifier |
| `status` | `TaskStatus` | Current task status |
| `result` | `Optional[ExecutorResult]` | Execution result (hash, ref, force) |

Sources: [dvc/repo/experiments/executor/base.py:127-146]()

**Abstract Methods**

Each executor subclass must implement:

```python
@abstractmethod
def init_git(self, repo, scm, stash_rev, entry, infofile, branch=None):
    """Initialize git repo and populate from exp refs"""

@property
@abstractmethod
def git_url(self) -> str:
    """Return git URL for this executor"""

@abstractmethod
def init_cache(self, repo, rev, run_cache=True):
    """Initialize DVC cache"""

@abstractmethod
def collect_cache(self, repo, exp_ref, run_cache=True):
    """Collect DVC cache after execution"""
```

Sources: [dvc/repo/experiments/executor/base.py:148-175]()

### ExecutorInfo Data Class

The `ExecutorInfo` dataclass serializes executor state to JSON files for tracking:

```python
@dataclass
class ExecutorInfo:
    git_url: str
    baseline_rev: str
    location: str
    root_dir: str
    dvc_dir: str
    name: Optional[str] = None
    wdir: Optional[str] = None
    result_hash: Optional[str] = None
    result_ref: Optional[str] = None
    result_force: bool = False
    status: TaskStatus = TaskStatus.PENDING
```

This information is persisted to `.run` files during execution for status tracking and recovery.

Sources: [dvc/repo/experiments/executor/base.py:63-107]()

---

## Task Status Lifecycle

### TaskStatus Enumeration

```python
class TaskStatus(IntEnum):
    PENDING = 0      # Experiment queued, not started
    PREPARING = 1    # Setting up execution environment
    RUNNING = 2      # Actively executing
    SUCCESS = 3      # Completed successfully
    FAILED = 4       # Failed with error
    CANCELED = 5     # Canceled by user
    FINISHED = 6     # Execution complete (may be success or fail)
```

**Task Status State Machine**

```mermaid
stateDiagram-v2
    [*] --> PENDING: Experiment queued
    
    PENDING --> PREPARING: Executor initialized
    PENDING --> CANCELED: User cancels
    
    PREPARING --> RUNNING: Environment ready
    PREPARING --> FAILED: Setup error
    PREPARING --> CANCELED: User cancels
    
    RUNNING --> SUCCESS: Execution completes
    RUNNING --> FAILED: Execution error
    RUNNING --> CANCELED: User cancels
    
    SUCCESS --> FINISHED: Result collected
    FAILED --> FINISHED: Error handled
    CANCELED --> FINISHED: Cleanup complete
    
    FINISHED --> [*]
```

Sources: [dvc/repo/experiments/executor/base.py:53-61]()

---

## Execution Flow

### Queueing an Experiment

The `new()` method creates and enqueues experiments:

```python
def new(self, queue: "BaseStashQueue", *args, **kwargs) -> "QueueEntry":
    """Create and enqueue a new experiment derived from current workspace."""
    name = kwargs.get("name")
    baseline_sha = kwargs.get("baseline_rev") or self.repo.scm.get_rev()
    
    # Check for name conflicts
    if name:
        exp_ref = ExpRefInfo(baseline_sha=baseline_sha, name=name)
        check_ref_format(self.scm, exp_ref)
        force = kwargs.get("force", False)
        if self.scm.get_ref(str(exp_ref)) and not force:
            raise ExperimentExistsError(exp_ref.name)
    
    return queue.put(*args, **kwargs)
```

Sources: [dvc/repo/experiments/__init__.py:202-218]()

### Reproducing One Experiment

**Experiment Reproduction Flow**

```mermaid
sequenceDiagram
    participant User
    participant Experiments
    participant Queue as "Queue<br/>(Workspace/TempDir)"
    participant Executor as "Executor"
    participant Git
    participant DVC
    
    User->>Experiments: reproduce_one(tmp_dir, params)
    Experiments->>Experiments: Select queue<br/>(workspace or tempdir)
    Experiments->>Queue: queue_one(**kwargs)
    Queue->>Queue: Stash experiment spec
    Queue->>Queue: put() -> QueueEntry
    
    Experiments->>Queue: reproduce()
    Queue->>Executor: from_stash_entry()
    Executor->>Git: init_git()<br/>Setup git refs
    Executor->>DVC: init_cache()<br/>Link cache
    
    Executor->>DVC: reproduce()<br/>Execute pipeline
    DVC-->>Executor: stages
    
    Executor->>Executor: hash_exp(stages)
    Executor->>Git: commit()<br/>Create exp commit
    Executor->>DVC: collect_cache()<br/>Collect outputs
    
    Executor-->>Queue: ExecutorResult
    Queue-->>Experiments: results dict
    Experiments-->>User: experiment rev
```

Sources: [dvc/repo/experiments/__init__.py:114-132](), [dvc/repo/experiments/executor/base.py:448-539]()

### Reproducing Celery Queue

For async execution with the celery queue:

```python
def reproduce_celery(self, entries=None, **kwargs) -> dict[str, str]:
    """Execute queued experiments using celery workers."""
    results = {}
    if entries is None:
        entries = list(chain(
            self.celery_queue.iter_active(),
            self.celery_queue.iter_queued()
        ))
    
    if not entries:
        return results
    
    # Start worker processes
    self.celery_queue.start_workers(count=kwargs.get("jobs", 1))
    
    failed = []
    try:
        for entry in entries:
            # Wait for execution to start
            self.celery_queue.wait_for_start(entry, sleep_interval=1)
            # Follow logs
            self.celery_queue.follow(entry)
            # Collect result
            result = self.celery_queue.get_result(entry)
            if result and result.exp_hash:
                exp_rev = self.scm.get_ref(str(result.ref_info))
                results[exp_rev] = result.exp_hash
            else:
                failed.append(entry.name or entry.stash_rev[:7])
    except KeyboardInterrupt:
        # Workers continue in background
        pass
    
    return results
```

Sources: [dvc/repo/experiments/__init__.py:138-184]()

### BaseExecutor.reproduce() Method

The core execution logic is implemented in `BaseExecutor.reproduce()`:

**Execution Steps:**

1. **Setup**: Status set to `RUNNING`, info dumped to file
2. **Environment**: Change to working directory, copy paths if specified
3. **Arguments**: Unpack repro arguments from `PACKED_ARGS_FILE`
4. **Checkout**: Checkout dependencies and inputs
5. **Reproduce**: Execute `dvc.reproduce()` with custom `repro_fn`
6. **Commit**: Commit experiment with auto-push if enabled
7. **Result**: Return `ExecutorResult(exp_hash, exp_ref, force)`

Sources: [dvc/repo/experiments/executor/base.py:448-539]()

### The save() Method

For non-pipeline experiments (created with `dvc exp save`), the `save()` class method is used:

```python
@classmethod
def save(cls, info, targets=None, recursive=False, force=False, 
         include_untracked=None, message=None) -> ExecutorResult:
    """Save experiment by committing current state."""
    dvc = Repo(os.path.join(info.root_dir, info.dvc_dir))
    
    try:
        # Commit DVC-tracked outputs
        stages = dvc.commit(targets, recursive=recursive, force=True)
        exp_hash = cls.hash_exp(stages)
        
        # Stage untracked files (metrics, params, plots)
        if include_untracked:
            add_no_submodules(dvc.scm, include_untracked, force=True)
        
        # Auto-push if configured
        with cls.auto_push(dvc):
            cls.commit(dvc.scm, exp_hash, exp_name=info.name, 
                      force=force, message=message)
        
        ref = dvc.scm.get_ref(EXEC_BRANCH, follow=False)
        exp_ref = ExpRefInfo.from_ref(ref) if ref else None
        
        return ExecutorResult(ref, exp_ref, False)
    finally:
        dvc.close()
```

Sources: [dvc/repo/experiments/executor/base.py:260-337]()

---

## Data Collection from Queues

The collect module gathers experiment information from all queue types for display and comparison.

### Collection Functions

**Queue Data Collection Flow**

```mermaid
graph TB
    subgraph "Collection Entry Points"
        CQ["collect_queued()<br/>Queued experiments"]
        CA["collect_active()<br/>Running experiments"]
        CF["collect_failed()<br/>Failed experiments"]
        CS["collect_successful()<br/>Completed experiments"]
    end
    
    subgraph "Queue Queries"
        WQ_A["workspace_queue<br/>.collect_active_data()"]
        TQ_A["tempdir_queue<br/>.collect_active_data()"]
        CQ_A["celery_queue<br/>.collect_active_data()"]
        CQ_Q["celery_queue<br/>.collect_queued_data()"]
        CQ_F["celery_queue<br/>.collect_failed_data()"]
        CQ_S["celery_queue<br/>.collect_success_executors()"]
    end
    
    subgraph "Result Types"
        ER["ExpRange<br/>(name, revs, executor)"]
        ES["ExpState<br/>(rev, name, data, error)"]
    end
    
    CQ --> CQ_Q
    CA --> WQ_A
    CA --> TQ_A
    CA --> CQ_A
    CF --> CQ_F
    CS --> CQ_S
    
    CQ_Q --> ER
    WQ_A --> ER
    TQ_A --> ER
    CQ_A --> ER
    CQ_F --> ER
    CQ_S --> ER
    
    ER --> ES
```

Sources: [dvc/repo/experiments/collect.py:126-227]()

### collect_active() Function

```python
def collect_active(repo, baseline_revs, **kwargs) -> dict[str, list[ExpRange]]:
    """Collect active (running) experiments from all queues."""
    if not baseline_revs:
        return {}
    
    result = {}
    exps = repo.experiments
    
    # Query all three queue types
    for queue in (exps.workspace_queue, exps.tempdir_queue, exps.celery_queue):
        for baseline, active_exps in queue.collect_active_data(baseline_revs, **kwargs).items():
            if baseline in result:
                result[baseline].extend(active_exps)
            else:
                result[baseline] = list(active_exps)
    
    return result
```

This function aggregates running experiments from all three queue implementations, allowing `dvc exp show` to display active executions regardless of queue type.

Sources: [dvc/repo/experiments/collect.py:161-188]()

### Integration with exp show

The collected data is used by `dvc exp show` to display experiment status:

```python
# From collect.py
queued = collect_queued(repo, baseline_revs) if not hide_queued else {}
active = collect_active(repo, baseline_revs)
failed = collect_failed(repo, baseline_revs) if not hide_failed else {}
successful = collect_successful(repo, baseline_revs)

# Combine all experiment types
for baseline_rev in baseline_revs:
    experiments = list(itertools.chain.from_iterable(
        _sorted_ranges(collected.get(baseline_rev, []))
        for collected in (active, successful, queued, failed)
    ))
```

The experiments are displayed with executor state information (queued, running, failed, success) in the output table.

Sources: [dvc/repo/experiments/collect.py:312-324]()

---

## Key Patterns and Constants

### Packed Arguments

Experiment parameters are serialized to `PACKED_ARGS_FILE = "repro.dat"` in the repo's temporary directory:

```python
# Pack arguments
BaseExecutor.pack_repro_args(
    path=args_file,
    *args,
    **kwargs,
    fs=None,
    extra=extra_data
)

# Unpack arguments during execution
args, kwargs = BaseExecutor.unpack_repro_args(args_path)
```

This allows experiment parameters to be preserved across process boundaries and Git operations.

Sources: [dvc/repo/experiments/executor/base.py:358-377](), [dvc/repo/experiments/__init__.py:73-77]()

### Stash References

Git stash references used by the queue system:

| Constant | Value | Usage |
|----------|-------|-------|
| `WORKSPACE_STASH` | `"refs/exps/exec/EXEC_*"` | Workspace and tempdir queues |
| `CELERY_STASH` | `"refs/exps/celery"` | Celery queued experiments |
| `CELERY_FAILED_STASH` | `"refs/exps/celery_failed"` | Celery failed experiments |
| `APPLY_STASH` | `"refs/exps/apply"` | Apply operation stash |

Sources: [dvc/repo/experiments/__init__.py:21-29]()

### Default Location

Each executor type has a default location identifier:

- `BaseExecutor.DEFAULT_LOCATION = "workspace"`
- Workspace executors use `"workspace"`
- Tempdir executors use `"tempdir"`
- Celery executors use `"celery"`

This identifier is stored in `ExecutorInfo` and used for tracking and display purposes.

Sources: [dvc/repo/experiments/executor/base.py:125](), [dvc/repo/experiments/executor/base.py:189-198]()

---

# Page: Experiment Storage and Collection

# Experiment Storage and Collection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dvc/commands/experiments/show.py](dvc/commands/experiments/show.py)
- [dvc/repo/experiments/__init__.py](dvc/repo/experiments/__init__.py)
- [dvc/repo/experiments/collect.py](dvc/repo/experiments/collect.py)
- [dvc/repo/experiments/executor/base.py](dvc/repo/experiments/executor/base.py)
- [dvc/repo/experiments/show.py](dvc/repo/experiments/show.py)
- [tests/func/experiments/test_experiments.py](tests/func/experiments/test_experiments.py)
- [tests/func/experiments/test_show.py](tests/func/experiments/test_show.py)
- [tests/unit/command/test_experiments.py](tests/unit/command/test_experiments.py)
- [tests/unit/repo/experiments/test_collect.py](tests/unit/repo/experiments/test_collect.py)

</details>



## Purpose and Scope

This document describes how DVC stores experiment data and metadata, and how it collects and retrieves this information for display and manipulation. The storage system uses Git's native mechanisms (refs and stashes) combined with a performance cache layer. For information about running and executing experiments, see [Experiment Lifecycle](#5.1) and [Queue System and Executors](#5.2).

## Storage Architecture Overview

DVC uses a multi-tiered storage approach for experiments:

```mermaid
graph TB
    subgraph "Persistent Storage"
        GitRefs["Git Refs<br/>refs/exps/{baseline}/{name}"]
        GitStashes["Git Stashes<br/>WORKSPACE_STASH<br/>CELERY_STASH<br/>CELERY_FAILED_STASH"]
        ExecutorFiles["Executor Info Files<br/>.dvc/tmp/exps/run/*.run"]
    end
    
    subgraph "Cache Layer"
        ExpCache["ExpCache<br/>Performance cache"]
    end
    
    subgraph "Collection API"
        CollectFunc["collect()<br/>Main entry point"]
        CollectRev["collect_rev()<br/>Single revision"]
        CollectBranch["collect_branch()<br/>Git branch"]
        CollectQueued["collect_queued()<br/>Queued experiments"]
        CollectActive["collect_active()<br/>Running experiments"]
        CollectFailed["collect_failed()<br/>Failed experiments"]
        CollectSuccessful["collect_successful()<br/>Completed experiments"]
    end
    
    subgraph "Data Structures"
        ExpState["ExpState<br/>Single experiment"]
        ExpRange["ExpRange<br/>Experiment group"]
        SerializableExp["SerializableExp<br/>Cached data"]
        ExecutorInfo["ExecutorInfo<br/>Execution metadata"]
    end
    
    CollectFunc --> CollectQueued
    CollectFunc --> CollectActive
    CollectFunc --> CollectFailed
    CollectFunc --> CollectSuccessful
    
    CollectSuccessful --> CollectBranch
    CollectBranch --> CollectRev
    
    CollectRev --> ExpCache
    ExpCache --> SerializableExp
    
    CollectQueued --> GitStashes
    CollectActive --> ExecutorFiles
    CollectFailed --> GitStashes
    CollectSuccessful --> GitRefs
    
    CollectRev --> ExpState
    CollectBranch --> ExpState
    CollectSuccessful --> ExpRange
    CollectQueued --> ExpRange
```

**Storage Hierarchy**

Sources: [dvc/repo/experiments/__init__.py:1-112](), [dvc/repo/experiments/collect.py:1-348]()

## Git-Based Storage

### Experiment Refs

Successful experiments are stored as Git references under the `EXPS_NAMESPACE`:

| Component | Value | Description |
|-----------|-------|-------------|
| Namespace | `refs/exps/` | Base namespace for all experiments |
| Pattern | `refs/exps/{baseline_sha}/{exp_name}` | Full ref format |
| Example | `refs/exps/abc1234/my-exp` | Experiment "my-exp" based on commit abc1234 |

The `ExpRefInfo` class encapsulates this structure:

```mermaid
classDiagram
    class ExpRefInfo {
        +baseline_sha: str
        +name: str
        +from_ref(ref: str) ExpRefInfo
        +__str__() str
    }
    
    class Experiments {
        +scm: Git
        +get_branch_by_rev(rev: str) str
        +get_exact_name(revs) dict
        +stash_revs: dict
    }
    
    class Git {
        +iter_refs(base: str) Iterator
        +get_ref(ref: str) str
        +set_ref(ref: str, rev: str)
        +describe(revs, base, exclude)
    }
    
    Experiments --> ExpRefInfo
    Experiments --> Git
    ExpRefInfo --> Git
```

Sources: [dvc/repo/experiments/__init__.py:20-29](), [dvc/repo/experiments/__init__.py:291-303](), [dvc/repo/experiments/__init__.py:305-329]()

### Stash-Based Storage

Experiments that are queued, running, or failed are stored in Git stashes:

```mermaid
graph LR
    subgraph "Stash Types"
        WS["WORKSPACE_STASH<br/>Immediate execution"]
        CS["CELERY_STASH<br/>Queued experiments"]
        CFS["CELERY_FAILED_STASH<br/>Failed experiments"]
        AS["APPLY_STASH<br/>Apply operations"]
    end
    
    subgraph "Queue Access"
        WorkspaceQ["workspace_queue"]
        TempDirQ["tempdir_queue"]
        CeleryQ["celery_queue"]
    end
    
    subgraph "Stash API"
        StashRevs["stash_revs property<br/>Dict[str, ExpStashEntry]"]
    end
    
    WorkspaceQ --> WS
    TempDirQ --> WS
    CeleryQ --> CS
    CeleryQ --> CFS
    
    WS --> StashRevs
    CS --> StashRevs
    CFS --> StashRevs
```

The `stash_revs` property aggregates experiments from all stashes:

Sources: [dvc/repo/experiments/__init__.py:79-102](), [dvc/repo/experiments/__init__.py:108-112]()

### Executor Info Files

During execution, executor state is persisted to JSON files:

| File Location | Content | Purpose |
|--------------|---------|----------|
| `.dvc/tmp/exps/run/{location}/{name}.run` | `ExecutorInfo` JSON | Active execution state |
| `.dvc/tmp/exps/pid/{location}/*` | Process info | Running process tracking |

The `ExecutorInfo` dataclass stores:

Sources: [dvc/repo/experiments/executor/base.py:63-108]()

## Experiment Cache System

### Cache Architecture

The `ExpCache` provides performance optimization by caching expensive data collection:

```mermaid
graph TB
    subgraph "Collection Flow"
        Request["collect_rev(repo, rev)"]
        CheckWS{"rev == 'workspace'<br/>or force?"}
        CheckCache["cache.get(rev)"]
        HitCache{"Cache hit?"}
        CollectData["_collect_rev()<br/>Expensive collection"]
        PutCache["cache.put(data)"]
        Return["Return ExpState"]
    end
    
    Request --> CheckWS
    CheckWS -->|No| CheckCache
    CheckWS -->|Yes| CollectData
    CheckCache --> HitCache
    HitCache -->|Yes| Return
    HitCache -->|No| CollectData
    CollectData --> PutCache
    PutCache --> Return
    
    subgraph "Cache Storage"
        SerializedData["SerializableExp<br/>params, metrics, deps, etc."]
        ErrorData["SerializableError<br/>Exception info"]
    end
    
    HitCache -.-> SerializedData
    HitCache -.-> ErrorData
```

Key caching behaviors:

- **Workspace is never cached**: Always collected fresh
- **Force flag bypasses cache**: Allows refreshing stale data
- **Errors are cached**: Failed collections stored to avoid repeated failures
- **Param deps mode skips cache**: Parameter dependency filtering happens after collection

Sources: [dvc/repo/experiments/collect.py:27-68]()

### Cache Property

The cache is lazily initialized as a cached property:

Sources: [dvc/repo/experiments/__init__.py:103-105](), [dvc/repo/experiments/cache.py:1-100]() (inferred)

## Collection System

### Main Collection Flow

The `collect()` function orchestrates gathering experiments from all sources:

```mermaid
graph TB
    Start["collect(repo, revs, ...)"]
    ResolveBaselines["iter_revs()<br/>Resolve baseline commits"]
    CollectWS["collect_rev('workspace')"]
    CollectQueued["collect_queued()<br/>From stashes"]
    CollectActive["collect_active()<br/>From executor files"]
    CollectFailed["collect_failed()<br/>From failed stash"]
    CollectSuccessful["collect_successful()<br/>From Git refs"]
    
    BuildResults["Build ExpState list<br/>with experiments"]
    
    Start --> ResolveBaselines
    ResolveBaselines --> CollectWS
    CollectWS --> CollectQueued
    CollectQueued --> CollectActive
    CollectActive --> CollectFailed
    CollectFailed --> CollectSuccessful
    CollectSuccessful --> BuildResults
    
    subgraph "For Each Baseline"
        LoopStart["collect_rev(baseline)"]
        ChainRanges["Chain active, successful,<br/>queued, failed"]
        SortRanges["_sorted_ranges()<br/>By timestamp"]
        CreateExpState["ExpState with<br/>experiments list"]
    end
    
    BuildResults --> LoopStart
    LoopStart --> ChainRanges
    ChainRanges --> SortRanges
    SortRanges --> CreateExpState
```

Sources: [dvc/repo/experiments/collect.py:268-334]()

### Collection by State

Different experiment states require different collection strategies:

**Successful Experiments** (`collect_successful`)

- Iterates Git refs under `refs/exps/{baseline}/`
- For each ref, collects the full branch up to baseline
- Groups experiments into `ExpRange` objects

Sources: [dvc/repo/experiments/collect.py:209-266]()

**Queued Experiments** (`collect_queued`)

- Retrieves from celery queue's stash
- Filters by baseline revisions
- Returns partial data (no metrics, only params)

Sources: [dvc/repo/experiments/collect.py:126-158]()

**Active Experiments** (`collect_active`)

- Polls workspace, tempdir, and celery queues
- Reads executor info files from `.dvc/tmp/exps/run/`
- Includes execution state (running, preparing, etc.)

Sources: [dvc/repo/experiments/collect.py:161-187]()

**Failed Experiments** (`collect_failed`)

- Retrieves from celery failed stash
- Includes error information

Sources: [dvc/repo/experiments/collect.py:190-206]()

### Branch Collection

Collecting along a Git branch traverses commits in reverse:

```mermaid
graph LR
    Tip["Branch Tip<br/>(exp_rev)"] --> C1["Commit 1"]
    C1 --> C2["Commit 2"]
    C2 --> C3["Commit 3"]
    C3 --> Baseline["Baseline<br/>(end_rev)"]
    
    Tip -.->|"collect_branch()"| Stop["Stop at baseline<br/>(exclusive)"]
```

For each commit, `collect_rev()` is called to gather data. The baseline commit itself is not included in the results.

Sources: [dvc/repo/experiments/collect.py:91-110](), [dvc/repo/experiments/collect.py:113-123]()

## Data Structures

### ExpState

Represents the state of a single experiment or baseline commit:

| Field | Type | Description |
|-------|------|-------------|
| `rev` | `str` | Git SHA or "workspace" |
| `name` | `Optional[str]` | Experiment or branch name |
| `data` | `Optional[SerializableExp]` | Collected experiment data |
| `error` | `Optional[SerializableError]` | Error if collection failed |
| `experiments` | `Optional[list[ExpRange]]` | Child experiments (for baselines) |

Sources: [dvc/repo/experiments/serialize.py:1-100]() (inferred from usage)

### ExpRange

Groups related experiments, typically from a single execution:

| Field | Type | Description |
|-------|------|-------------|
| `revs` | `list[ExpState]` | Experiments in this range |
| `name` | `Optional[str]` | Name of the experiment group |
| `executor` | `Optional[ExecutorState]` | Execution state information |

For legacy checkpoint experiments, `revs` contains multiple commits. For modern experiments, it typically contains one.

Sources: [dvc/repo/experiments/serialize.py:1-100]() (inferred), [dvc/repo/experiments/collect.py:229-266]()

### SerializableExp

Cached experiment data structure containing:

- **rev**: Git commit SHA
- **timestamp**: Commit timestamp
- **params**: Parameter values from params files
- **metrics**: Metric values from metrics files
- **deps**: Dependency hashes
- **outs**: Output hashes
- **meta**: Additional metadata

This structure is what gets stored in `ExpCache` and loaded to avoid re-collection.

Sources: [dvc/repo/experiments/collect.py:70-88](), [dvc/repo/experiments/serialize.py:1-100]() (inferred)

### ExecutorInfo

Stores execution metadata for running/completed experiments:

```mermaid
classDiagram
    class ExecutorInfo {
        +git_url: str
        +baseline_rev: str
        +location: str
        +root_dir: str
        +dvc_dir: str
        +name: Optional[str]
        +wdir: Optional[str]
        +result_hash: Optional[str]
        +result_ref: Optional[str]
        +result_force: bool
        +status: TaskStatus
        +from_dict(d) ExecutorInfo
        +asdict() dict
        +dump_json(filename)
        +load_json(filename) ExecutorInfo
    }
    
    class TaskStatus {
        <<enumeration>>
        PENDING
        PREPARING
        RUNNING
        SUCCESS
        FAILED
        CANCELED
        FINISHED
    }
    
    ExecutorInfo --> TaskStatus
```

Sources: [dvc/repo/experiments/executor/base.py:53-108]()

## Integration with Show and Display

The collection system feeds directly into the `show()` command:

```mermaid
sequenceDiagram
    participant CLI as dvc exp show
    participant Show as show()
    participant Collect as collect()
    participant Cache as ExpCache
    participant Tabulate as tabulate()
    
    CLI->>Show: show(repo, revs, ...)
    Show->>Collect: collect(repo, revs, ...)
    
    loop For each revision
        Collect->>Cache: get(rev)
        alt Cache hit
            Cache-->>Collect: SerializableExp
        else Cache miss
            Collect->>Collect: _collect_rev()
            Collect->>Cache: put(data)
        end
    end
    
    Collect-->>Show: list[ExpState]
    Show->>Tabulate: tabulate(states)
    Tabulate-->>CLI: TabularData
```

The `show()` function is a thin wrapper that calls `collect()` and returns the raw data structures. The CLI command then formats this data for display.

Sources: [dvc/repo/experiments/show.py:24-49](), [dvc/commands/experiments/show.py:142-194]()

## Name Resolution

Experiment names are resolved from multiple sources with priority:

1. **Git refs**: Branch, tag, or experiment ref names
2. **Stash entries**: Names from queued experiments
3. **Failed stash**: Names from failed experiments

The `get_exact_name()` method handles this resolution:

Sources: [dvc/repo/experiments/__init__.py:305-329]()

## Sorting and Ordering

Experiments are sorted by timestamp when displayed:

```mermaid
graph LR
    Unsorted["List[ExpRange]<br/>Unordered"] --> Sort["_sorted_ranges()"]
    Sort --> Key["Sort key:<br/>(timestamp, rev)"]
    Key --> Sorted["List[ExpRange]<br/>Newest first"]
```

This ensures deterministic ordering even when experiments have identical timestamps.

Sources: [dvc/repo/experiments/collect.py:337-347](), [tests/unit/repo/experiments/test_collect.py:10-66]()

## Collection Performance

The collection system uses several optimizations:

| Optimization | Implementation | Benefit |
|-------------|----------------|---------|
| Cache layer | `ExpCache.get()/put()` | Avoid re-collecting expensive data |
| Cached refs | `list(scm.iter_refs())` once | Single Git operation for all refs |
| Selective collection | `hide_queued`, `hide_failed` flags | Skip unnecessary work |
| Force refresh | `force=True` flag | Override cache when needed |

The cache is particularly important for large repositories with many experiments, as collecting metrics, parameters, and dependencies from Git commits is expensive.

Sources: [dvc/repo/experiments/collect.py:27-68](), [dvc/repo/experiments/collect.py:289-314]()

---

# Page: Visualization and Metrics

# Visualization and Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [dvc/commands/plots.py](dvc/commands/plots.py)
- [dvc/output.py](dvc/output.py)
- [dvc/render/converter/__init__.py](dvc/render/converter/__init__.py)
- [dvc/render/match.py](dvc/render/match.py)
- [dvc/repo/collect.py](dvc/repo/collect.py)
- [dvc/repo/index.py](dvc/repo/index.py)
- [dvc/repo/plots/__init__.py](dvc/repo/plots/__init__.py)
- [dvc/stage/__init__.py](dvc/stage/__init__.py)
- [dvc/utils/plots.py](dvc/utils/plots.py)
- [pyproject.toml](pyproject.toml)
- [tests/func/plots/test_show.py](tests/func/plots/test_show.py)
- [tests/func/test_repo_index.py](tests/func/test_repo_index.py)
- [tests/integration/plots/test_plots.py](tests/integration/plots/test_plots.py)
- [tests/unit/command/test_plots.py](tests/unit/command/test_plots.py)
- [tests/unit/render/test_match.py](tests/unit/render/test_match.py)
- [tests/unit/utils/test_plots.py](tests/unit/utils/test_plots.py)

</details>



## Purpose and Scope

This document covers DVC's visualization and metrics tracking system, which enables tracking, comparing, and visualizing ML experiment results across different revisions. The system handles both structured data plots (JSON, YAML, CSV, TSV) and image-based visualizations (PNG, JPG, SVG).

For information about experiment management and execution, see [Experiment Management](#5). For pipeline definition and execution, see [Pipeline Operations](#4).

## Core Concepts

### Metrics and Plots

DVC distinguishes between two types of output decorations:

| Type | Purpose | Storage | Visualization |
|------|---------|---------|---------------|
| **Metrics** | Scalar/structured performance values | Text files (JSON, YAML) | Tables, comparison views |
| **Plots** | Visual data representations | Data files or images | Interactive charts, images |

Both are defined as properties on `Output` objects and tracked in `.dvc` or `dvc.yaml` files.

**Sources:**
- [dvc/output.py:281-303]()
- [dvc/stage/__init__.py:202-204]()

### Output Decoration Properties

Outputs can be marked with special properties in pipeline definitions:

```yaml
stages:
  train:
    cmd: python train.py
    outs:
      - model.pkl
    metrics:
      - metrics.json
    plots:
      - plots/confusion.json:
          template: confusion
          x: actual
          y: predicted
```

**Sources:**
- [dvc/output.py:287-302]()
- [dvc/repo/plots/__init__.py:569-579]()

## Architecture Overview

```mermaid
graph TB
    subgraph "User Interface"
        CLI["CLI Commands<br/>(CmdPlotsShow, CmdPlotsDiff)"]
        API["Python API<br/>repo.plots"]
    end
    
    subgraph "Collection Layer"
        Plots["Plots Class<br/>dvc/repo/plots/__init__.py"]
        Collect["collect()<br/>Gather definitions & sources"]
        Index["Index<br/>metrics, plots properties"]
    end
    
    subgraph "Data Sources"
        OutputPlots["Plot Outputs<br/>from stages"]
        PipelineDefs["Pipeline Definitions<br/>dvc.yaml plots section"]
        Files["File Targets<br/>ad-hoc files"]
    end
    
    subgraph "Processing Layer"
        PlotsData["PlotsData<br/>Organize by revision"]
        Parse["parse()<br/>Load file data"]
        Converters["Converters<br/>VegaConverter, ImageConverter"]
    end
    
    subgraph "Rendering Layer"
        Match["match_defs_renderers()<br/>Create renderers"]
        Renderers["Renderers<br/>VegaRenderer, ImageRenderer"]
        Output["HTML/JSON Output<br/>dvc_render.render_html()"]
    end
    
    CLI --> Plots
    API --> Plots
    Plots --> Collect
    Collect --> Index
    Collect --> OutputPlots
    Collect --> PipelineDefs
    Collect --> Files
    
    OutputPlots --> PlotsData
    PipelineDefs --> PlotsData
    Files --> Parse
    Parse --> PlotsData
    
    PlotsData --> Match
    Match --> Converters
    Converters --> Renderers
    Renderers --> Output
    
    style Plots fill:#e1f5ff
    style Match fill:#fff4e1
    style Renderers fill:#e1ffe1
```

**Sources:**
- [dvc/repo/plots/__init__.py:70-273]()
- [dvc/commands/plots.py:53-154]()
- [dvc/render/match.py:68-132]()

## Plot Collection System

### Collection Architecture

The `Plots` class coordinates plot collection through a multi-stage process:

```mermaid
graph LR
    subgraph "Stage 1: Collect Definitions"
        CollectDefs["_collect_definitions()"]
        OutputPlotsDef["_collect_output_plots()"]
        PipelineDef["_collect_pipeline_files()"]
    end
    
    subgraph "Stage 2: Resolve Data"
        DataSources["_collect_data_sources()"]
        UnpackDir["unpack_if_dir()"]
        ParseFn["parse() callable"]
    end
    
    subgraph "Stage 3: Load Data"
        Resolve["_resolve_data_sources()"]
        ThreadPool["ThreadPoolExecutor"]
    end
    
    CollectDefs --> OutputPlotsDef
    CollectDefs --> PipelineDef
    CollectDefs --> DataSources
    
    DataSources --> UnpackDir
    DataSources --> ParseFn
    
    ParseFn --> Resolve
    Resolve --> ThreadPool
```

**Sources:**
- [dvc/repo/plots/__init__.py:74-156]()
- [dvc/repo/plots/__init__.py:507-528]()
- [dvc/repo/plots/__init__.py:280-314]()

### Collection Methods

#### From Pipeline Outputs

Plots marked in stage outputs are collected via the `Index`:

```python
# In dvc/repo/plots/__init__.py
for plot in repo.index.plots:
    plot_props = _plot_props(plot)
    dvcfile = plot.stage.dvcfile
    config_path = _relpath(fs, dvcfile.path)
```

**Sources:**
- [dvc/repo/plots/__init__.py:394-411]()
- [dvc/repo/index.py:456-459]()

#### From Pipeline Definitions

Top-level plot definitions in `dvc.yaml`:

```python
# Structure: repo.index._plots = {dvcfile_path: [plot_definitions]}
top_plots = repo.index._plots
for dvcfile, plots_def in top_plots.items():
    dvcfile_defs_dict = {}
    for elem in plots_def:
        if isinstance(elem, str):
            dvcfile_defs_dict[elem] = None
        else:
            k, v = next(iter(elem.items()))
            dvcfile_defs_dict[k] = v
```

**Sources:**
- [dvc/repo/plots/__init__.py:486-504]()
- [dvc/repo/index.py:300-301]()

#### From File Targets

Direct file targets without stage association:

```python
for target in targets:
    if not result or fs.exists(target):
        unpacked = unpack_if_dir(fs, target, props=props, onerror=onerror)
        dpath.merge(result[""], unpacked)
```

**Sources:**
- [dvc/repo/plots/__init__.py:523-526]()
- [dvc/repo/plots/__init__.py:531-544]()

### Data Source Resolution

Plot data is loaded lazily via callable data sources:

```python
res[fs_path] = {
    "props": joined_props,
    "data_source": partial(
        parse,
        fs,
        fs_path,
        props=joined_props,
        onerror=onerror,
    )
}
```

The `parse()` function handles multiple formats:

| Format | Extension | Handler |
|--------|-----------|---------|
| JSON | `.json` | `PARSERS["json"]` |
| YAML | `.yaml`, `.yml` | `PARSERS["yaml"]` |
| CSV | `.csv` | `_load_sv()` with `,` delimiter |
| TSV | `.tsv` | `_load_sv()` with `\t` delimiter |
| Images | `.jpg`, `.png`, `.svg` | Binary read |

**Sources:**
- [dvc/repo/plots/__init__.py:159-187]()
- [dvc/repo/plots/__init__.py:548-566]()
- [dvc/repo/plots/__init__.py:582-592]()

## Metrics Tracking

### Metrics Collection

Metrics are accessed through the `Index` class:

```python
# In Index class
@property
def metrics(self) -> Iterator["Output"]:
    for output in self.outs:
        if output.is_metric:
            yield output
```

The `Index.metric_keys` property provides data index keys for metrics:

```python
@cached_property
def metric_keys(self) -> dict[str, set["DataIndexKey"]]:
    by_workspace = defaultdict(set)
    by_workspace["repo"] = set()
    
    for out in self.outs:
        if not out.metric:
            continue
        workspace, key = out.index_key
        by_workspace[workspace].add(key)
    
    # Also collect top-level metrics not in stages
    for path in _collect_top_level_metrics(self.repo):
        key = self.repo.fs.relparts(path, self.repo.root_dir)
        by_workspace["repo"].add(key)
    
    return dict(by_workspace)
```

**Sources:**
- [dvc/repo/index.py:450-453]()
- [dvc/repo/index.py:498-516]()

### Metric Verification

Outputs marked as metrics undergo validation:

```python
def verify_metric(self):
    if self.fs.protocol != "local":
        raise DvcException(f"verify metric is not supported for {self.protocol}")
    if not self.metric:
        return
    
    if not os.path.exists(self.fs_path):
        return
    
    if os.path.isdir(self.fs_path):
        msg = "directory '%s' cannot be used as %s."
        logger.debug(msg, str(self), "metrics")
        return
    
    if not istextfile(self.fs_path, self.fs):
        raise DvcException(
            f"binary file '{self.fs_path}' cannot be used as metrics."
        )
```

**Sources:**
- [dvc/output.py:893-910]()
- [dvc/output.py:702-703]()

### Metrics vs Plots Output Properties

Both are stored as properties on `Output` objects:

```python
# In Output.__init__()
self.metric = False if self.IS_DEPENDENCY else metric
self.plot = False if self.IS_DEPENDENCY else plot

# In dumpd() - serialization
if self.metric:
    ret[self.PARAM_METRIC] = self.metric

if self.plot:
    ret[self.PARAM_PLOT] = self.plot
```

**Sources:**
- [dvc/output.py:388-389]()
- [dvc/output.py:868-872]()

## Rendering System

### Renderer Matching

The `match_defs_renderers()` function converts collected data into renderers:

```mermaid
graph TB
    PlotsData["PlotsData<br/>Organized by revision"]
    GroupDefs["group_definitions()<br/>Group by plot_id"]
    
    subgraph "Per Plot ID"
        SquashProps["_squash_plots_properties()<br/>Merge properties"]
        InferSources["infer_data_sources()<br/>Determine files"]
        GetData["get_definition_data()<br/>Load from sources"]
        Converter["Converter<br/>VegaConverter or ImageConverter"]
        FlatDP["flat_datapoints()<br/>Format data"]
    end
    
    CreateRenderer["Create Renderer<br/>VegaRenderer or ImageRenderer"]
    RenderWithErrors["RendererWithErrors<br/>(renderer, src_errors, def_errors)"]
    
    PlotsData --> GroupDefs
    GroupDefs --> SquashProps
    GroupDefs --> InferSources
    InferSources --> GetData
    GetData --> Converter
    Converter --> FlatDP
    SquashProps --> CreateRenderer
    FlatDP --> CreateRenderer
    CreateRenderer --> RenderWithErrors
```

**Sources:**
- [dvc/render/match.py:68-132]()
- [dvc/render/match.py:31-60]()
- [dvc/render/match.py:23-28]()

### Renderer Types

DVC uses two primary renderer types from `dvc-render`:

```python
if ImageRenderer.matches(inner_id, None):
    renderer_cls = ImageRenderer
    renderer_id = inner_id
else:
    renderer_cls = VegaRenderer
    renderer_id = plot_id

converter = _get_converter(renderer_cls, inner_id, props, definitions_data)
```

**Image Renderer**: For binary image files (`.jpg`, `.png`, `.svg`)
- Data stored as raw bytes
- No conversion needed
- Displayed directly in HTML

**Vega Renderer**: For structured data files
- Converts data to Vega-Lite specification
- Supports interactive charts
- Uses templates (linear, scatter, confusion matrix, etc.)

**Sources:**
- [dvc/render/match.py:97-104]()
- [dvc/repo/plots/__init__.py:39]()

### Converter System

Converters transform raw data into renderer-compatible formats:

```python
class Converter:
    def __init__(
        self,
        plot_id: str,
        data: Optional[dict[str, Any]] = None,
        properties: Optional[dict] = None,
    ):
        self.plot_id = plot_id
        self.properties = properties or {}
        self.data = data or {}
    
    def flat_datapoints(self, revision: str) -> tuple[list[dict], dict]:
        raise NotImplementedError
```

The `VegaConverter` adds revision and field metadata to datapoints:

```python
plot_datapoints = []
for rev, inner_id, plot_definition in group:
    dps, rev_props = converter.flat_datapoints(rev)
    if dps and rev not in revs:
        revs.append(rev)
    plot_datapoints.extend(dps)
```

**Sources:**
- [dvc/render/converter/__init__.py:4-20]()
- [dvc/render/match.py:111-121]()

### Output Generation

Final output is generated based on user request:

```python
# HTML output
render_html(
    renderers=renderers,
    output_file=output_file,
    html_template=self._html_template_path(),
)

# JSON output
_show_json(renderers_with_errors, self.args.split, errors=errors)

# Vega specification output
renderer = first(filter(lambda r: r.TYPE == "vega", renderers))
if renderer:
    ui.write_json(renderer.get_filled_template())
```

**Sources:**
- [dvc/commands/plots.py:131-138]()
- [dvc/commands/plots.py:112-119]()
- [dvc/commands/plots.py:123-126]()

## CLI Commands

### Command Structure

```mermaid
graph TB
    PlotsCmd["plots<br/>Base command"]
    
    Show["show<br/>CmdPlotsShow"]
    Diff["diff<br/>CmdPlotsDiff"]
    Modify["modify<br/>CmdPlotsModify"]
    Templates["templates<br/>CmdPlotsTemplates"]
    
    ShowFunc["repo.plots.show()"]
    DiffFunc["repo.plots.diff()"]
    ModifyFunc["repo.plots.modify()"]
    
    PlotsCmd --> Show
    PlotsCmd --> Diff
    PlotsCmd --> Modify
    PlotsCmd --> Templates
    
    Show --> ShowFunc
    Diff --> DiffFunc
    Modify --> ModifyFunc
```

**Sources:**
- [dvc/commands/plots.py:206-321]()
- [dvc/commands/plots.py:156-173]()

### Command Details

#### plots show

Visualizes plots from the current workspace:

```python
class CmdPlotsShow(CmdPlots):
    UNINITIALIZED = True
    
    def _func(self, *args, **kwargs):
        return self.repo.plots.show(*args, **kwargs)
```

Options:
- `targets`: Specific files or plot IDs to show
- `-t/--template`: Vega template to use
- `-x/-y`: Field names for axes
- `--title`, `--x-label`, `--y-label`: Display properties
- `--show-vega`: Output Vega spec instead of HTML
- `--json`: Output JSON format

**Sources:**
- [dvc/commands/plots.py:156-160]()
- [dvc/commands/plots.py:222-243]()

#### plots diff

Compares plots across multiple revisions:

```python
class CmdPlotsDiff(CmdPlots):
    UNINITIALIZED = True
    
    def _func(self, *args, **kwargs):
        return self.repo.plots.diff(
            *args,
            revs=self.args.revisions,
            experiment=self.args.experiment,
            **kwargs,
        )
```

Options:
- `revisions`: Git commits or experiment names to compare
- `--targets`: Specific plots to visualize
- All properties options from `show`

**Sources:**
- [dvc/commands/plots.py:163-172]()
- [dvc/commands/plots.py:245-278]()

#### plots modify

Updates plot properties in stage definitions:

```python
def modify(self, path, props=None, unset=None):
    props = props or {}
    template = props.get("template")
    if template:
        get_template(template, self.templates_dir)
    
    (out,) = self.repo.find_outs_by_path(path)
    if not out.plot and unset is not None:
        raise NotAPlotError(out)
    
    if not isinstance(out.plot, dict):
        out.plot = {}
    
    if unset:
        self._unset(out, unset)
    
    out.plot.update(props)
    out.verify_metric()
    out.stage.dump(update_lock=False)
```

**Sources:**
- [dvc/repo/plots/__init__.py:241-267]()
- [dvc/commands/plots.py:175-180]()

#### plots templates

Lists available Vega templates or shows template specification:

```python
class CmdPlotsTemplates(CmdBase):
    def run(self):
        from dvc_render.vega_templates import TEMPLATES
        
        target = self.args.template
        if target:
            for template in TEMPLATES:
                if target == template.DEFAULT_NAME:
                    ui.write_json(template.DEFAULT_CONTENT)
                    return 0
            raise InvalidArgumentError(f"Unexpected template: {target}.")
        
        for template in TEMPLATES:
            ui.write(template.DEFAULT_NAME)
```

**Sources:**
- [dvc/commands/plots.py:183-203]()
- [dvc/commands/plots.py:304-321]()

## Data Flow

### End-to-End Plot Generation Flow

```mermaid
sequenceDiagram
    participant User
    participant CLI as CLI Command
    participant Plots as Plots Class
    participant Index
    participant Collect as Collection
    participant Parse as Parser
    participant Match as Matcher
    participant Renderer
    participant Output as Output Files
    
    User->>CLI: dvc plots show
    CLI->>Plots: plots.show(targets, props)
    
    Plots->>Index: Access repo.index
    Index->>Index: Get plots, metrics properties
    
    Plots->>Collect: collect(targets, revs)
    
    loop For each revision
        Collect->>Index: Get pipeline definitions
        Collect->>Index: Get output plots
        Collect->>Collect: Collect file targets
        
        Collect->>Parse: Create data_source callables
        Note over Parse: Lazy loading via partial()
    end
    
    Collect-->>Plots: Return plot data structure
    
    Plots->>Plots: _resolve_data_sources()
    Plots->>Parse: Execute data_source callables
    Parse-->>Plots: Loaded data
    
    Plots->>Match: match_defs_renderers(data)
    
    loop For each plot_id
        Match->>Match: group_definitions()
        Match->>Match: _squash_plots_properties()
        Match->>Match: infer_data_sources()
        Match->>Match: get_definition_data()
        Match->>Renderer: Create VegaRenderer/ImageRenderer
    end
    
    Match-->>Plots: List of RendererWithErrors
    
    Plots->>Output: render_html(renderers)
    Output-->>User: HTML visualization file
```

**Sources:**
- [dvc/repo/plots/__init__.py:189-223]()
- [dvc/repo/plots/__init__.py:280-314]()
- [dvc/render/match.py:68-132]()
- [dvc/commands/plots.py:75-148]()

### Error Handling

The system tracks errors at multiple levels:

```python
class RendererWithErrors(NamedTuple):
    renderer: "Renderer"
    source_errors: dict[str, dict[str, Exception]]  # {rev: {source: error}}
    definition_errors: dict[str, Exception]          # {rev: error}
```

Errors are collected during:
1. **Data source loading**: File not found, encoding errors, parse errors
2. **Definition processing**: Invalid plot configuration, missing files
3. **Conversion**: Data format mismatches, template errors

**Sources:**
- [dvc/render/match.py:62-66]()
- [dvc/render/match.py:84-117]()
- [dvc/repo/plots/__init__.py:34-36]()

## Index Integration

### Data Keys for Filtering

The `Index` class provides specialized key collections for metrics, plots, and params:

```python
@cached_property
def metric_keys(self) -> dict[str, set["DataIndexKey"]]:
    # Keys for all metric outputs
    
@cached_property
def plot_keys(self) -> dict[str, set["DataIndexKey"]]:
    # Keys for all plot outputs + plot sources
    
@cached_property
def param_keys(self) -> dict[str, set["DataIndexKey"]]:
    # Keys for all param files
```

These are used for filtered views and targeted operations:

```python
def _types_filter(self, types, out):
    ws, okey = out.index_key
    for typ in types:
        if typ == "plots":
            keys = self.plot_keys
        elif typ == "metrics":
            keys = self.metric_keys
        elif typ == "params":
            keys = self.param_keys
```

**Sources:**
- [dvc/repo/index.py:498-553]()
- [dvc/repo/index.py:653-671]()

### Plot Sources Collection

Plot sources are collected from pipeline definitions:

```python
@cached_property
def _plot_sources(self) -> list[str]:
    from dvc.repo.plots import _collect_pipeline_files
    
    sources: list[str] = []
    for data in _collect_pipeline_files(self.repo, [], {}).values():
        for plot_id, props in data.get("data", {}).items():
            if isinstance(props.get("y"), dict):
                sources.extend(props["y"])
                if isinstance(props.get("x"), dict):
                    sources.extend(props["x"])
            else:
                sources.append(plot_id)
    return sources
```

**Sources:**
- [dvc/repo/index.py:467-479]()
- [dvc/repo/index.py:537-552]()

---

# Page: Plots System

# Plots System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dvc/commands/plots.py](dvc/commands/plots.py)
- [dvc/render/converter/__init__.py](dvc/render/converter/__init__.py)
- [dvc/render/match.py](dvc/render/match.py)
- [dvc/repo/collect.py](dvc/repo/collect.py)
- [dvc/repo/plots/__init__.py](dvc/repo/plots/__init__.py)
- [dvc/utils/plots.py](dvc/utils/plots.py)
- [tests/func/plots/test_show.py](tests/func/plots/test_show.py)
- [tests/integration/plots/test_plots.py](tests/integration/plots/test_plots.py)
- [tests/unit/command/test_plots.py](tests/unit/command/test_plots.py)
- [tests/unit/render/test_match.py](tests/unit/render/test_match.py)
- [tests/unit/utils/test_plots.py](tests/unit/utils/test_plots.py)

</details>



The Plots System provides visualization and comparison capabilities for ML experiment results and data artifacts. It supports tracking plots as DVC outputs, defining custom visualizations in `dvc.yaml`, and comparing plots across Git revisions or experiments.

For experiment-specific plotting functionality, see [Experiment Management](#5). For metrics tracking without visualization, see [Metrics and Parameters](#6.2).

## Overview

The Plots System handles two types of plots:

1. **Output Plots**: Data files tracked as plot-type outputs in pipeline stages
2. **Definition Plots**: Custom visualizations configured in the `plots` section of `dvc.yaml`

The system collects plot definitions and data sources, resolves them across revisions, and generates HTML visualizations using Vega templates or displays images directly.

**Sources:** [dvc/repo/plots/__init__.py:70-273]()

## Core Components

```mermaid
graph TB
    subgraph "User Interface"
        CmdShow["CmdPlotsShow"]
        CmdDiff["CmdPlotsDiff"]
        CmdModify["CmdPlotsModify"]
    end
    
    subgraph "Plots Class"
        Plots["Plots<br/>Main coordinator"]
        collect["collect()<br/>Gather definitions & sources"]
        show["show()<br/>Display plots"]
        diff["diff()<br/>Compare revisions"]
        modify["modify()<br/>Update properties"]
    end
    
    subgraph "Collection System"
        _collect_definitions["_collect_definitions()<br/>From dvc.yaml"]
        _collect_plots["_collect_plots()<br/>From outputs"]
        _collect_data_sources["_collect_data_sources()<br/>Load data"]
        parse["parse()<br/>Parse data files"]
    end
    
    subgraph "Rendering System"
        match_defs_renderers["match_defs_renderers()<br/>Create renderers"]
        PlotsData["PlotsData<br/>Group definitions"]
        VegaRenderer["VegaRenderer<br/>Data plots"]
        ImageRenderer["ImageRenderer<br/>Image plots"]
    end
    
    CmdShow --> show
    CmdDiff --> diff
    CmdModify --> modify
    
    Plots --> collect
    show --> collect
    diff --> collect
    
    collect --> _collect_definitions
    collect --> _collect_data_sources
    _collect_data_sources --> _collect_plots
    _collect_data_sources --> parse
    
    show --> match_defs_renderers
    diff --> match_defs_renderers
    
    match_defs_renderers --> PlotsData
    match_defs_renderers --> VegaRenderer
    match_defs_renderers --> ImageRenderer
```

**Sources:** [dvc/repo/plots/__init__.py:1-593](), [dvc/commands/plots.py:1-395](), [dvc/render/match.py:1-133]()

### Plots Class

The `Plots` class is the main coordinator for all plot operations, instantiated as `repo.plots`.

| Method | Purpose |
|--------|---------|
| `collect()` | Collects plot definitions and data sources across revisions |
| `show()` | Generates plot visualizations for the workspace |
| `diff()` | Compares plots across multiple revisions |
| `modify()` | Updates display properties for plot outputs |

**Sources:** [dvc/repo/plots/__init__.py:70-273]()

### CLI Commands

```mermaid
graph LR
    subgraph "Plot Commands"
        show_cmd["dvc plots show<br/>CmdPlotsShow"]
        diff_cmd["dvc plots diff<br/>CmdPlotsDiff"]
        modify_cmd["dvc plots modify<br/>CmdPlotsModify"]
        templates_cmd["dvc plots templates<br/>CmdPlotsTemplates"]
    end
    
    subgraph "Shared Logic"
        _func["_func()<br/>Call repo method"]
        _props["_props()<br/>Extract properties"]
        run["run()<br/>Execute & render"]
    end
    
    show_cmd --> run
    diff_cmd --> run
    modify_cmd -.-> modify
    templates_cmd -.-> list_templates
    
    run --> _func
    run --> _props
    
    _func --> repo_plots["repo.plots.show/diff"]
```

**Sources:** [dvc/commands/plots.py:53-204]()

## Data Collection Architecture

The collection system gathers plot information in a hierarchical structure across revisions.

### Collection Data Structure

The `collect()` method yields dictionaries with this structure:

```
{
    "revision": {
        "definitions": {
            "data": {
                "config_file": {
                    "data": {
                        "plot_id": {
                            plot_properties
                        }
                    }
                }
            }
        },
        "sources": {
            "data": {
                "filename": {
                    "data_source": callable,
                    "props": properties
                }
            }
        }
    }
}
```

**Sources:** [dvc/repo/plots/__init__.py:82-118]()

### Collection Flow

```mermaid
graph TB
    collect_start["collect(targets, revs)"]
    
    subgraph "Per Revision"
        switch["switch_repo(rev)"]
        collect_defs["_collect_definitions()"]
        get_targets["_get_data_targets()"]
        collect_sources["_collect_data_sources()"]
    end
    
    subgraph "_collect_definitions()"
        pipeline_files["_collect_pipeline_files()<br/>Top-level plots"]
        output_plots["_collect_output_plots()<br/>Stage outputs"]
        direct_targets["Direct file targets"]
    end
    
    subgraph "_collect_data_sources()"
        collect_plots["_collect_plots()<br/>Output filter"]
        create_parsers["Create parse() callables"]
    end
    
    collect_start --> switch
    switch --> collect_defs
    collect_defs --> get_targets
    get_targets --> collect_sources
    
    collect_defs --> pipeline_files
    collect_defs --> output_plots
    collect_defs --> direct_targets
    
    collect_sources --> collect_plots
    collect_sources --> create_parsers
```

**Sources:** [dvc/repo/plots/__init__.py:74-187](), [dvc/repo/plots/__init__.py:507-528]()

### Plot Definition Collection

Plot definitions come from three sources:

1. **Pipeline Files** (`_collect_pipeline_files`): Top-level `plots` sections in `dvc.yaml`
2. **Output Plots** (`_collect_output_plots`): Stage outputs marked as plots
3. **Direct Targets**: Explicit file paths provided by the user

```mermaid
graph TB
    _collect_definitions["_collect_definitions()"]
    
    subgraph "Pipeline Files"
        index_plots["repo.index._plots"]
        resolve_defs["_resolve_definitions()"]
        unpack_dir["unpack_if_dir()"]
    end
    
    subgraph "Output Plots"
        index_plots_out["repo.index.plots"]
        _is_plot["_is_plot(out)"]
        plot_props["_plot_props(out)"]
    end
    
    subgraph "Direct Targets"
        targets["User-provided paths"]
        exists_check["fs.exists(target)"]
    end
    
    _collect_definitions --> index_plots
    _collect_definitions --> index_plots_out
    _collect_definitions --> targets
    
    index_plots --> resolve_defs
    resolve_defs --> unpack_dir
    
    index_plots_out --> _is_plot
    _is_plot --> plot_props
    plot_props --> unpack_dir
    
    targets --> exists_check
    exists_check --> unpack_dir
```

**Sources:** [dvc/repo/plots/__init__.py:486-528](), [dvc/repo/plots/__init__.py:394-411]()

## Plot Types and Properties

### Output Plots

Output plots are defined in stage outputs with `plot: true` or `plot: {properties}`.

```python
# Example from dvc.yaml
stages:
  train:
    cmd: python train.py
    plots:
      - metrics.json:
          x: epoch
          y: loss
```

The system extracts properties using `_plot_props()`:

**Sources:** [dvc/repo/plots/__init__.py:569-579](), [dvc/schema.py]()

### Definition Plots

Top-level plot definitions in `dvc.yaml` support advanced configurations:

```yaml
plots:
  - metrics.json  # Simple path-based plot
  - comparison:  # Named plot with custom sources
      x: {train.json: epoch}
      y: {train.json: loss, test.json: loss}
      template: linear
```

The `_resolve_definitions()` function handles both simple paths and complex multi-source plots:

**Sources:** [dvc/repo/plots/__init__.py:438-473]()

### Plot Properties

| Property | Description |
|----------|-------------|
| `x` | X-axis field or source mapping |
| `y` | Y-axis field or source mapping |
| `template` | Vega template to use |
| `title` | Plot title |
| `x_label` | X-axis label |
| `y_label` | Y-axis label |
| `header` | Whether CSV/TSV has header row |

**Sources:** [dvc/commands/plots.py:324-354]()

## Data Parsing and Loading

### Supported Formats

The `parse()` function handles multiple data formats:

| Format | Extensions | Parser |
|--------|-----------|--------|
| Images | `.jpg`, `.svg`, `.png`, etc. | Binary read |
| JSON | `.json` | `PARSERS[".json"]` |
| YAML | `.yaml`, `.yml` | `PARSERS[".yaml"]` |
| CSV | `.csv` | `_load_sv()` with comma delimiter |
| TSV | `.tsv` | `_load_sv()` with tab delimiter |

**Sources:** [dvc/repo/plots/__init__.py:547-566](), [dvc/repo/plots/__init__.py:39](), [dvc/repo/plots/__init__.py:582-592]()

### Data Source Resolution

Data sources are lazily loaded using callables created by `_collect_data_sources()`:

```mermaid
graph LR
    collect_sources["_collect_data_sources()"]
    create_partial["partial(parse, fs, path)"]
    resolve["_resolve_data_sources()"]
    parallel["ThreadPoolExecutor"]
    
    collect_sources --> create_partial
    create_partial --> resolve
    resolve --> parallel
    parallel --> parse["parse() for each source"]
```

The `_resolve_data_sources()` function uses parallel execution to load multiple data sources efficiently:

**Sources:** [dvc/repo/plots/__init__.py:158-187](), [dvc/repo/plots/__init__.py:280-314]()

## Rendering Pipeline

### Renderer Creation

The `match_defs_renderers()` function creates renderer objects from collected plot data:

```mermaid
graph TB
    match["match_defs_renderers(data)"]
    
    subgraph "PlotsData Processing"
        group["group_definitions()<br/>By plot_id"]
        squash["_squash_plots_properties()<br/>Merge properties"]
    end
    
    subgraph "Per Plot Group"
        infer["infer_data_sources()<br/>Extract source files"]
        get_data["get_definition_data()<br/>Load from sources"]
        converter["_get_converter()<br/>VegaConverter/ImageConverter"]
        flat["flat_datapoints()<br/>Format for renderer"]
    end
    
    subgraph "Renderer Creation"
        determine_type["ImageRenderer.matches()?"]
        create_renderer["VegaRenderer or ImageRenderer"]
        wrap["RendererWithErrors"]
    end
    
    match --> group
    group --> squash
    squash --> infer
    infer --> get_data
    get_data --> converter
    converter --> flat
    flat --> determine_type
    determine_type --> create_renderer
    create_renderer --> wrap
```

**Sources:** [dvc/render/match.py:68-132]()

### PlotsData Class

The `PlotsData` class provides methods to process and group plot definitions:

| Method | Purpose |
|--------|---------|
| `group_definitions()` | Groups plots by ID, handling conflicts across config files |
| `get_definition_data()` | Retrieves data for specific source files in a revision |

When multiple config files define plots with the same ID, the system namespaces them using the pattern `config_file::plot_id`.

**Sources:** [dvc/render/match.py:31-59](), [dvc/utils/plots.py:4-35]()

### Renderer Types

```mermaid
graph TB
    subgraph "Renderer Hierarchy"
        base["Renderer<br/>(from dvc-render)"]
        vega["VegaRenderer<br/>Data visualizations"]
        image["ImageRenderer<br/>Binary images"]
    end
    
    subgraph "Converter Layer"
        converter["Converter"]
        vega_conv["VegaConverter"]
        image_conv["ImageConverter"]
    end
    
    base --> vega
    base --> image
    
    converter --> vega_conv
    converter --> image_conv
    
    vega_conv -.-> vega
    image_conv -.-> image
```

**Sources:** [dvc/render/match.py:73-132](), [dvc/render/converter/__init__.py:4-19]()

## Error Handling

The system uses the `RendererWithErrors` named tuple to track errors during collection and rendering:

```python
class RendererWithErrors(NamedTuple):
    renderer: Renderer
    source_errors: dict[str, dict[str, Exception]]  # {rev: {source: error}}
    definition_errors: dict[str, Exception]  # {rev: error}
```

Errors are categorized:
- **Source errors**: File not found, encoding errors, parse errors
- **Definition errors**: Invalid plot configuration, converter failures

The `onerror_collect()` callback captures exceptions during data collection without stopping the entire operation:

**Sources:** [dvc/render/match.py:62-65](), [dvc/repo/plots/__init__.py:34-36](), [dvc/repo/plots/__init__.py:214-221]()

## Show vs Diff Operations

### Show Operation

`Plots.show()` displays plots from specified revisions (defaults to workspace):

```mermaid
graph LR
    show["show(targets, revs, props)"]
    collect_iter["collect() iterator"]
    resolve["_resolve_data_sources()"]
    result["Combined result dict"]
    
    show --> collect_iter
    collect_iter --> resolve
    resolve --> result
```

**Sources:** [dvc/repo/plots/__init__.py:189-223]()

### Diff Operation

`Plots.diff()` compares plots across revisions, with experiment-aware branching:

```mermaid
graph TB
    diff["diff(targets, revs)"]
    brancher["Experiment brancher"]
    collect_all["collect(revs)"]
    match["match_defs_renderers()"]
    overlay["Overlay data by revision"]
    
    diff --> brancher
    brancher --> collect_all
    collect_all --> match
    match --> overlay
```

The diff implementation delegates to a separate module for experiment-aware revision handling:

**Sources:** [dvc/repo/plots/__init__.py:225-228](), [dvc/repo/plots/diff.py]()

## Modify Operation

The `modify()` method updates plot properties for stage outputs:

```mermaid
graph TB
    modify["modify(path, props, unset)"]
    find["find_outs_by_path(path)"]
    check["Check if already plot"]
    validate_template["get_template(template)"]
    update_props["Update out.plot dict"]
    verify["verify_metric()"]
    dump["stage.dump()"]
    
    modify --> find
    find --> check
    check --> validate_template
    validate_template --> update_props
    update_props --> verify
    verify --> dump
```

Properties are stored in the output's `plot` attribute and persisted to `dvc.yaml`/`dvc.lock`:

**Sources:** [dvc/repo/plots/__init__.py:241-267]()

## Templates System

DVC supports Vega templates for consistent plot styling. The templates directory is configurable:

```python
@cached_property
def templates_dir(self) -> Optional[str]:
    if self.repo.dvc_dir:
        return os.path.join(self.repo.dvc_dir, "plots")
    return None
```

The `CmdPlotsTemplates` command lists available templates or displays a specific template's JSON specification:

**Sources:** [dvc/repo/plots/__init__.py:269-273](), [dvc/commands/plots.py:183-203]()

## Integration with Index System

The Plots System integrates with the repository index to access plot definitions and outputs:

| Index Property | Usage |
|---------------|-------|
| `repo.index._plots` | Top-level plot definitions from all dvcfiles |
| `repo.index.plots` | All outputs with `plot` property |

The `_collect_plots()` helper function uses the collect system to filter outputs:

**Sources:** [dvc/repo/plots/__init__.py:317-335](), [dvc/repo/collect.py:62-80]()

## Output Formats

### HTML Output

By default, commands generate HTML visualizations using `dvc_render.render_html()`:

```mermaid
graph LR
    renderers["List of renderers"]
    render_html["render_html()"]
    output_file["index.html"]
    auto_open["Browser auto-open"]
    
    renderers --> render_html
    render_html --> output_file
    output_file -.-> auto_open
```

**Sources:** [dvc/commands/plots.py:129-147]()

### JSON Output

The `--json` flag outputs structured data for programmatic consumption:

```python
{
    "data": {
        "plot_id": [
            {
                "type": "vega",
                "content": {...},
                "revisions": ["rev1", "rev2"]
            }
        ]
    },
    "errors": [
        {"rev": "...", "source": "...", "type": "...", "msg": "..."}
    ]
}
```

**Sources:** [dvc/commands/plots.py:22-50](), [dvc/commands/plots.py:112-119]()

### Vega Spec Output

The `--show-vega` flag displays raw Vega specifications for a single plot:

**Sources:** [dvc/commands/plots.py:81-92](), [dvc/commands/plots.py:123-127]()

## Configuration

Plot-related configuration options:

| Config Key | Default | Description |
|-----------|---------|-------------|
| `plots.out_dir` | `"dvc_plots"` | Output directory for HTML files |
| `plots.auto_open` | `false` | Auto-open browser after generation |
| `plots.html_template` | `None` | Custom HTML template path |

**Sources:** [dvc/commands/plots.py:64-73](), [dvc/commands/plots.py:102-104](), [dvc/commands/plots.py:139-147]()

---

# Page: Metrics and Parameters

# Metrics and Parameters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [dvc/commands/plots.py](dvc/commands/plots.py)
- [dvc/output.py](dvc/output.py)
- [dvc/render/converter/__init__.py](dvc/render/converter/__init__.py)
- [dvc/render/match.py](dvc/render/match.py)
- [dvc/repo/collect.py](dvc/repo/collect.py)
- [dvc/repo/index.py](dvc/repo/index.py)
- [dvc/repo/plots/__init__.py](dvc/repo/plots/__init__.py)
- [dvc/stage/__init__.py](dvc/stage/__init__.py)
- [dvc/utils/plots.py](dvc/utils/plots.py)
- [pyproject.toml](pyproject.toml)
- [tests/func/plots/test_show.py](tests/func/plots/test_show.py)
- [tests/func/test_repo_index.py](tests/func/test_repo_index.py)
- [tests/integration/plots/test_plots.py](tests/integration/plots/test_plots.py)
- [tests/unit/command/test_plots.py](tests/unit/command/test_plots.py)
- [tests/unit/render/test_match.py](tests/unit/render/test_match.py)
- [tests/unit/utils/test_plots.py](tests/unit/utils/test_plots.py)

</details>



## Purpose and Scope

This document describes DVC's metrics and parameters tracking system. **Metrics** are output files containing performance measurements (accuracy, loss, etc.), while **parameters** are configuration values (hyperparameters, model settings) that influence pipeline execution. Together, they enable experiment tracking and comparison.

For plot visualization of metrics, see [Plots System](#6.1). For experiment management that uses metrics and parameters, see [Experiment Management](#5).

---

## Metrics System

### Overview

Metrics in DVC are specialized outputs marked with the `metric` flag. They track quantitative measurements from model training or evaluation and must be text-based files (JSON, YAML, CSV, TSV).

```mermaid
graph TB
    Output["Output<br/>(dvc/output.py)"]
    Stage["Stage<br/>(dvc/stage/__init__.py)"]
    Index["Index<br/>(dvc/repo/index.py)"]
    MetricFiles["Metric Files<br/>(JSON, YAML, CSV)"]
    
    Output -->|"metric: bool/dict"| Stage
    Stage -->|"stage.metrics property"| Index
    Index -->|"index.metrics property"| MetricFiles
    MetricFiles -->|"verify_metric()"| Output
    
    Output -.->|"PARAM_METRIC<br/>PARAM_METRIC_TYPE<br/>PARAM_METRIC_XPATH"| Constants["Serialization<br/>Constants"]
```

**Diagram: Metrics Flow Through DVC Components**

Sources: [dvc/output.py:287-302](), [dvc/stage/__init__.py:202-204](), [dvc/repo/index.py:449-453]()

### Output-Level Metric Configuration

Metrics are defined on the `Output` class with the `metric` attribute, which can be either a boolean or a dictionary containing metric-specific properties.

| Property | Type | Description |
|----------|------|-------------|
| `PARAM_METRIC` | `str` | Key for metric flag in output definition (`"metric"`) |
| `PARAM_METRIC_TYPE` | `str` | Metric file type (for parsing) (`"type"`) |
| `PARAM_METRIC_XPATH` | `str` | XPath expression for XML metrics (`"xpath"`) |

The `metric` attribute is initialized during `Output.__init__()` and defaults to `False` for regular outputs:

[dvc/output.py:310-332]()

Metric outputs are distinguished from regular outputs by the `IS_DEPENDENCY` flag and the `metric` parameter:

[dvc/output.py:387-389]()

Sources: [dvc/output.py:287-302](), [dvc/output.py:310-389]()

### Metric Verification

DVC enforces that metric files must be text-based (not binary) and cannot be directories. This validation occurs during the `save()` operation:

```mermaid
graph LR
    Save["Output.save()"]
    CheckMetric["self.metric check"]
    VerifyMetric["verify_metric()"]
    CheckFile["Check file exists<br/>and is not dir"]
    CheckText["istextfile() check"]
    Raise["Raise DvcException<br/>if binary"]
    
    Save --> CheckMetric
    CheckMetric -->|"if metric"| VerifyMetric
    VerifyMetric --> CheckFile
    CheckFile --> CheckText
    CheckText -->|"binary file"| Raise
```

**Diagram: Metric Verification Process**

Implementation:

[dvc/output.py:893-911]()

The verification ensures that:
1. The file exists on the filesystem
2. The file is not a directory
3. The file contains text data (checked using `istextfile()`)

Sources: [dvc/output.py:702-703](), [dvc/output.py:893-911]()

### Metric Collection via Index

The `Index` class provides centralized access to all metrics across stages through the `metrics` property:

[dvc/repo/index.py:449-453]()

This property filters all outputs where the `is_metric` attribute is `True`. The `is_metric` property is defined on the `Output` class and checks whether the `metric` attribute is truthy.

The `metric_keys` property provides a more detailed view, collecting data index keys for all metrics including top-level metrics not defined in stages:

[dvc/repo/index.py:497-516]()

This method:
1. Creates a workspace-keyed dictionary
2. Iterates through all outputs where `out.metric` is True
3. Collects their data index keys
4. Calls `_collect_top_level_metrics()` to find metrics not in pipeline stages
5. Converts file paths to data index keys

Sources: [dvc/repo/index.py:449-453](), [dvc/repo/index.py:497-516]()

### Metric Serialization

When serializing stages to `dvc.yaml` or `dvc.lock`, metrics are written differently from regular outputs:

[dvc/output.py:862-873]()

The serialization logic:
- Removes empty `xpath` values if present
- Writes the `metric` key with boolean or dict value
- Skips the `metric` key entirely if the output is a dependency

Sources: [dvc/output.py:822-891]()

---

## Parameters System

### Overview

Parameters are configuration values stored in files (typically `params.yaml`) that stages depend on. They are represented by `ParamsDependency` objects, which are a specialized type of dependency.

```mermaid
graph TB
    ParamsDependency["ParamsDependency<br/>(dvc/dependency.py)"]
    Dependency["Dependency<br/>(base class)"]
    Stage["Stage<br/>(dvc/stage/__init__.py)"]
    Index["Index<br/>(dvc/repo/index.py)"]
    ParamsFile["params.yaml<br/>(default)"]
    
    Dependency -->|"extends"| ParamsDependency
    ParamsDependency -->|"reads from"| ParamsFile
    ParamsDependency -->|"stage.deps list"| Stage
    Stage -->|"stage.params property"| Index
    Index -->|"index.params property"| ParamsDependency
    
    ParamsDependency -.->|"DEFAULT_PARAMS_FILE"| DefaultConst["'params.yaml'"]
```

**Diagram: Parameters System Architecture**

Sources: [dvc/repo/index.py:414-420](), [dvc/stage/__init__.py:197-200]()

### ParamsDependency Class

Parameters are handled through the `ParamsDependency` class, which extends the base `Dependency` class. The key characteristics:

- Has a `DEFAULT_PARAMS_FILE` constant (typically `"params.yaml"`)
- Stores structured data (YAML, JSON, TOML, Python files)
- Can specify specific keys within parameter files
- Tracked as dependencies in the stage graph

The `Stage` class provides convenient access to parameter dependencies:

[dvc/stage/__init__.py:197-200]()

This filters the stage's dependencies to return only `ParamsDependency` instances.

Sources: [dvc/stage/__init__.py:197-200](), [dvc/dependency.py]() (referenced but not provided)

### Parameter Collection via Index

Similar to metrics, the `Index` class provides centralized access to parameters:

[dvc/repo/index.py:414-420]()

The `param_keys` property collects data index keys for all parameter files:

[dvc/repo/index.py:518-534]()

This method:
1. Calls `_collect_top_level_params()` to find parameter files not in pipeline stages
2. Checks for the default `params.yaml` file in the repository root
3. Converts each parameter file path to a data index key
4. Returns a workspace-keyed dictionary

The default params file check:

[dvc/repo/index.py:526-528]()

Sources: [dvc/repo/index.py:414-420](), [dvc/repo/index.py:518-534]()

### Top-Level Parameters

Parameters can exist outside of pipeline stages. These "top-level" parameters are discovered through `_collect_top_level_params()`:

[dvc/repo/index.py:525]()

This function (defined in `dvc/repo/params/show.py`) scans for parameter files that exist in the repository but aren't explicitly referenced by any stage.

Sources: [dvc/repo/index.py:525-528]()

---

## Index Integration

### Data Index Keys

Both metrics and parameters are integrated into DVC's data indexing system through `data_keys`, `metric_keys`, and `param_keys` properties:

```mermaid
graph TB
    Index["Index<br/>(dvc/repo/index.py)"]
    
    subgraph "Key Collections"
        DataKeys["data_keys<br/>(all cached outputs)"]
        MetricKeys["metric_keys<br/>(metrics only)"]
        ParamKeys["param_keys<br/>(parameters only)"]
        PlotKeys["plot_keys<br/>(plots only)"]
    end
    
    subgraph "Data Sources"
        Outputs["index.outs"]
        Metrics["metric outputs"]
        Params["param dependencies"]
        TopLevelMetrics["_collect_top_level_metrics()"]
        TopLevelParams["_collect_top_level_params()"]
    end
    
    Index --> DataKeys
    Index --> MetricKeys
    Index --> ParamKeys
    Index --> PlotKeys
    
    Outputs --> DataKeys
    Metrics --> MetricKeys
    Params --> ParamKeys
    TopLevelMetrics --> MetricKeys
    TopLevelParams --> ParamKeys
```

**Diagram: Index Key Collection System**

Sources: [dvc/repo/index.py:481-554]()

### Workspace-Keyed Storage

All key collections use a workspace-keyed dictionary structure:

```python
{
    "repo": {key1, key2, ...},  # Local workspace files
    "local": {...},              # Local cache
    "s3": {...},                 # Remote storage
    # ... other workspaces
}
```

Each key is a tuple representing the file path components:

[dvc/repo/index.py:513-514]()

This creates keys like `("metrics", "accuracy.json")` for a file at `metrics/accuracy.json`.

Sources: [dvc/repo/index.py:497-534]()

### Decorated Outputs

The Index provides a `decorated_outs` property that returns all outputs with special properties (metrics or plots):

[dvc/repo/index.py:443-447]()

An output is considered "decorated" if it has the `is_decorated` attribute set to `True`. This typically includes both metrics and plots.

Sources: [dvc/repo/index.py:443-447]()

---

## File Format and Serialization

### DVC.yaml Format

Metrics and parameters are defined in `dvc.yaml` files with different syntax:

**Metrics Output:**
```yaml
stages:
  train:
    cmd: python train.py
    metrics:
      - metrics/accuracy.json
      - metrics/loss.json:
          type: json
          xpath: //loss
```

**Parameters Dependency:**
```yaml
stages:
  train:
    cmd: python train.py
    params:
      - learning_rate
      - epochs
      - params.yaml:
          - model.layers
          - model.dropout
```

### Output Parameters Table

| Parameter | Type | Applies To | Description |
|-----------|------|-----------|-------------|
| `cache` | `bool` | Both | Whether to cache the file (default: True for outputs, False for metrics/params) |
| `metric` | `bool/dict` | Outputs | Marks output as metric |
| `plot` | `bool/dict` | Outputs | Marks output as plot |
| `type` | `str` | Metrics | File format hint (json, yaml, csv, tsv) |
| `xpath` | `str` | Metrics | XPath for XML metrics |

Sources: [dvc/output.py:284-303](), [dvc/output.py:822-891]()

### Loading from Pipeline

When loading outputs from pipeline files, the `load_from_pipeline()` function distinguishes between regular outputs, metrics, and plots:

[dvc/output.py:169-198]()

This function:
1. Accepts output type (`"outs"`, `"metrics"`, or `"plots"`)
2. Merges data from different formats
3. Extracts plot-specific properties if the type is plots
4. Creates `Output` objects with appropriate flags

Sources: [dvc/output.py:169-198]()

---

## Integration with Experiments

### Metrics in Experiment Tracking

Metrics are a core component of experiment tracking. When experiments run, their metrics are collected and stored for comparison:

[dvc/repo/index.py:499-514]()

The experiment system uses these metric keys to:
1. Track which metrics changed between experiments
2. Display metric comparisons in `dvc exp show`
3. Filter experiments by metric values
4. Generate plots comparing metrics across experiments

Sources: [dvc/repo/index.py:497-516]()

### Parameters in Experiment Tracking

Similarly, parameters are tracked to understand how configuration changes affect outcomes:

[dvc/repo/index.py:520-533]()

The experiment system uses parameter keys to:
1. Track which parameters changed between experiments
2. Display parameter values in experiment tables
3. Queue experiments with modified parameters
4. Generate grid searches across parameter spaces

Sources: [dvc/repo/index.py:518-534]()

---

## Summary

The metrics and parameters system in DVC provides:

1. **Typed Dependencies**: `ParamsDependency` for configuration values
2. **Typed Outputs**: Metrics flag on `Output` objects
3. **Validation**: Text-file enforcement for metrics via `verify_metric()`
4. **Centralized Access**: `Index.metrics` and `Index.params` properties
5. **Data Indexing**: `metric_keys` and `param_keys` for efficient lookup
6. **Top-Level Support**: Files can be tracked outside pipeline stages
7. **Experiment Integration**: Both feed into experiment tracking and comparison

Key classes and methods:
- `Output.metric` - marks outputs as metrics
- `ParamsDependency` - dependency type for parameters
- `Index.metrics` - all metric outputs
- `Index.params` - all parameter dependencies  
- `Index.metric_keys` - data index keys for metrics
- `Index.param_keys` - data index keys for parameters
- `verify_metric()` - validates metric files are text-based

Sources: [dvc/output.py](), [dvc/stage/__init__.py](), [dvc/repo/index.py]()

---

# Page: DAG Visualization

# DAG Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dvc/dagascii.py](dvc/dagascii.py)

</details>



## Purpose and Scope

This document describes DVC's ASCII-based DAG (Directed Acyclic Graph) visualization system, which renders pipeline dependency graphs in the terminal using ASCII characters. The system is implemented in the `dagascii` module and uses the Sugiyama layout algorithm to produce hierarchical, aesthetically-pleasing visualizations.

For information about the pipeline graph structure itself, see [Index and Graph System](#2.3). For metrics and plots visualization, see [Plots System](#6.1) and [Metrics and Parameters](#6.2).

## Overview

The DAG visualization system converts a list of vertices and edges into an ASCII art representation that can be displayed in the terminal. It uses the `grandalf` library for graph layout and implements custom rendering logic to draw boxes, lines, and text on an ASCII canvas.

The visualization shows:
- **Vertices**: Rendered as boxes with labels inside
- **Edges**: Rendered as lines connecting vertices using asterisks (`*`)
- **Layout**: Hierarchical top-to-bottom arrangement optimized for readability

**Sources:** [dvc/dagascii.py:1-13]()

## System Architecture

```mermaid
graph TB
    subgraph "Input"
        Vertices["Vertices List<br/>(stage names)"]
        Edges["Edges List<br/>(dependencies)"]
    end
    
    subgraph "Graph Layout"
        Grandalf["Grandalf Library<br/>Graph, Vertex, Edge"]
        Sugiyama["SugiyamaLayout<br/>Hierarchical layout"]
        VertexViewer["VertexViewer<br/>Box boundaries"]
        EdgeViewer["EdgeViewer<br/>Edge routing"]
    end
    
    subgraph "Rendering"
        AsciiCanvas["AsciiCanvas<br/>2D character grid"]
        DrawEdges["Draw edges with *"]
        DrawBoxes["Draw vertex boxes"]
        DrawText["Draw vertex labels"]
    end
    
    subgraph "Output"
        ASCIIString["ASCII String<br/>Terminal output"]
    end
    
    Vertices --> Grandalf
    Edges --> Grandalf
    
    Grandalf --> VertexViewer
    Grandalf --> EdgeViewer
    Grandalf --> Sugiyama
    
    Sugiyama --> AsciiCanvas
    
    AsciiCanvas --> DrawEdges
    DrawEdges --> DrawBoxes
    DrawBoxes --> DrawText
    DrawText --> ASCIIString
```

**Sources:** [dvc/dagascii.py:1-299]()

## Core Components

### AsciiCanvas Class

The `AsciiCanvas` class provides a 2D character grid for drawing ASCII graphics. It maintains a canvas as a list of character lists and provides primitive drawing operations.

```mermaid
classDiagram
    class AsciiCanvas {
        +int cols
        +int lines
        +list canvas
        +TIMEOUT: int = 10
        +__init__(cols, lines)
        +draw() str
        +point(x, y, char)
        +line(x0, y0, x1, y1, char)
        +text(x, y, text)
        +box(x0, y0, width, height)
    }
```

| Method | Purpose | Parameters |
|--------|---------|------------|
| `__init__(cols, lines)` | Initialize canvas with specified dimensions | cols, lines > 1 |
| `point(x, y, char)` | Draw single character at coordinates | Single character |
| `line(x0, y0, x1, y1, char)` | Draw line using Bresenham-like algorithm | Start/end coordinates, character |
| `text(x, y, text)` | Draw text string starting at coordinates | Text string |
| `box(x0, y0, width, height)` | Draw box with borders using +, -, \| | Width, height > 1 |
| `draw()` | Convert canvas to string with line separators | Returns formatted string |

The canvas uses a coordinate system where:
- **X-axis**: Horizontal, increases to the right (columns)
- **Y-axis**: Vertical, increases downward (lines)
- **Origin**: Top-left corner (0, 0)

**Sources:** [dvc/dagascii.py:40-162]()

### VertexViewer Class

The `VertexViewer` class defines the visual boundaries of vertex boxes for graph layout calculations. It specifies the width and height needed to render each vertex label.

```mermaid
classDiagram
    class VertexViewer {
        +HEIGHT: int = 3
        -int _h
        -int _w
        +__init__(name)
        +h() int
        +w() int
    }
    
    note for VertexViewer "Height = 3 (top border + text + bottom border)<br/>Width = len(name) + 2 (borders + text)"
```

**Key Properties:**
- **HEIGHT**: Fixed at 3 lines (top border, text line, bottom border)
- **Width**: Calculated as `len(name) + 2` to accommodate borders and label
- **Purpose**: Tells Sugiyama layout algorithm the space needed for each vertex

**Sources:** [dvc/dagascii.py:15-38]()

### EdgeViewer Integration

The `EdgeViewer` class from grandalf is used for edge routing. It stores the route points for drawing edges as polylines.

**Sources:** [dvc/dagascii.py:8, 188]()

## Graph Layout Process

The layout process transforms a logical graph structure into positioned visual elements ready for rendering.

```mermaid
graph LR
    subgraph "Input Processing"
        A["vertices list<br/>edges list"]
        B["Create Vertex objects<br/>with labels"]
        C["Create Edge objects<br/>(reversed)"]
        D["Build Graph"]
    end
    
    subgraph "View Assignment"
        E["Attach VertexViewer<br/>to each vertex"]
        F["Attach EdgeViewer<br/>to each edge"]
    end
    
    subgraph "Layout Calculation"
        G["Initialize SugiyamaLayout"]
        H["Find root nodes<br/>(no incoming edges)"]
        I["Run layout algorithm<br/>init_all()"]
        J["Set spacing<br/>xspace, yspace"]
        K["Route edges<br/>route_with_lines"]
        L["Calculate positions<br/>draw()"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    I --> J
    J --> K
    K --> L
```

**Sources:** [dvc/dagascii.py:164-202]()

### Sugiyama Layout Algorithm

The `_build_sugiyama_layout()` function sets up and executes the Sugiyama hierarchical layout algorithm:

1. **Vertex Creation**: Each vertex name is wrapped with spaces and converted to a `Vertex` object
2. **Edge Reversal**: Edges are reversed (`[Edge(vertices[e], vertices[s]) for s, e in edges]`) to correctly orient the graph
3. **Graph Construction**: A `Graph` object is created from vertices and edges
4. **View Assignment**: Each vertex gets a `VertexViewer`, each edge gets an `EdgeViewer`
5. **Spacing Configuration**: 
   - `yspace = VertexViewer.HEIGHT` (vertical spacing between layers)
   - `xspace = minw` (horizontal spacing based on minimum box width)
6. **Root Finding**: Nodes with no incoming edges become roots
7. **Layout Execution**: `init_all(roots=roots, optimize=True)` positions all elements
8. **Edge Routing**: `route_with_lines` creates polyline paths for edges

**Sources:** [dvc/dagascii.py:164-202]()

## Rendering Algorithm

The `draw()` function orchestrates the complete rendering pipeline:

```mermaid
graph TB
    subgraph "Coordinate Transformation"
        A["Collect all coordinates<br/>from vertices and edges"]
        B["Find min/max X, Y"]
        C["Calculate canvas size"]
        D["Shift to positive plane<br/>(subtract min values)"]
    end
    
    subgraph "Drawing Order"
        E["Create AsciiCanvas"]
        F["Draw edges first<br/>(using asterisks)"]
        G["Draw vertex boxes<br/>(overwrite edges)"]
        H["Draw vertex labels"]
    end
    
    subgraph "Output"
        I["Convert canvas to string"]
        J["Return ASCII art"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    I --> J
```

**Sources:** [dvc/dagascii.py:205-299]()

### Coordinate Transformation

The layout algorithm may produce negative coordinates, so all coordinates are shifted to ensure they fall within the positive plane:

1. **Collection**: Gather all X and Y coordinates from:
   - Vertex box corners: `vertex.view.xy[0] ± vertex.view.w/2`, `vertex.view.xy[1]` and `+h`
   - Edge route points: `edge.view._pts`

2. **Bounds Calculation**: Find `minx`, `miny`, `maxx`, `maxy`

3. **Canvas Sizing**:
   - `canvas_cols = ceil(ceil(maxx) - floor(minx)) + 1`
   - `canvas_lines = round(maxy - miny)`

4. **Coordinate Shift**: Subtract `minx` from all X coordinates, `miny` from all Y coordinates

**Sources:** [dvc/dagascii.py:237-264]()

### Drawing Order

The rendering follows a specific order to ensure correct layering:

1. **Edges First**: Draw all edge polylines using `canvas.line()` with `*` character
   - Iterate through edge points in `edge.view._pts`
   - Draw line segments between consecutive points
   - Edges drawn first so boxes can overwrite them at intersection points

2. **Vertex Boxes**: Draw box borders using `canvas.box()`
   - Uses `+` for corners, `-` for horizontal edges, `|` for vertical edges
   - Overwrites any edge characters at intersection points

3. **Vertex Labels**: Draw text inside boxes using `canvas.text()`
   - Positioned at `x + 1, y + 1` (offset for border)

**Sources:** [dvc/dagascii.py:266-298]()

## Usage Example

The `draw()` function is the main entry point:

```python
def draw(vertices, edges):
    """Build a DAG and draw it in ASCII.
    
    Args:
        vertices (list): list of graph vertices.
        edges (list): list of graph edges.
    
    Returns:
        str: ASCII representation
    """
```

**Example Input/Output:**

```python
vertices = [1, 2, 3, 4]
edges = [(1, 2), (2, 3), (2, 4), (1, 4)]
```

Produces:
```
+---+     +---+
| 3 |     | 4 |
+---+    *+---+
  *    **   *
  *  **     *
  * *       *
+---+       *
| 2 |      *
+---+     *
     *    *
      *  *
       **
     +---+
     | 1 |
     +---+
```

**Sources:** [dvc/dagascii.py:215-234]()

## Integration with DVC

The DAG visualization system is used throughout DVC to display pipeline dependency graphs. The module provides a standalone function that accepts generic vertex and edge lists, making it reusable across different contexts.

**Typical usage pattern:**
1. Extract stage names from pipeline (vertices)
2. Extract stage dependencies (edges)
3. Call `dagascii.draw(vertices, edges)`
4. Display resulting ASCII art in terminal

The module is imported and used by CLI commands that need to visualize pipeline structure, providing users with a quick visual understanding of their computational workflows without requiring external visualization tools.

**Sources:** [dvc/dagascii.py:1-11]()

## Technical Details

### Line Drawing Algorithm

The `AsciiCanvas.line()` method implements a Bresenham-style line drawing algorithm adapted for ASCII:

- Handles all octants (directions) of line drawing
- Uses floating-point arithmetic with rounding for smoother diagonals
- Normalizes line direction (ensures `x0 <= x1` before processing)
- Chooses iteration axis based on line slope (`abs(dx) >= abs(dy)`)

**Sources:** [dvc/dagascii.py:83-122]()

### Layout Optimization

The Sugiyama layout is initialized with `optimize=True`, which enables grandalf's internal optimization algorithms to:
- Minimize edge crossings
- Balance node distribution across layers
- Reduce total edge length
- Improve overall aesthetic quality

**Sources:** [dvc/dagascii.py:194]()

### Dependencies

External dependencies used:
- **grandalf**: Graph layout library providing `Graph`, `Vertex`, `Edge`, `SugiyamaLayout`
- **grandalf.routing**: Provides `route_with_lines` for polyline edge routing
- **math**: For coordinate calculations (`ceil`, `floor`, `round`)
- **os**: For platform-specific line separators (`os.linesep`)

**Sources:** [dvc/dagascii.py:3-8]()

---

# Page: Utilities and Infrastructure

# Utilities and Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dvc/analytics.py](dvc/analytics.py)
- [dvc/daemon.py](dvc/daemon.py)
- [dvc/env.py](dvc/env.py)
- [dvc/ui/pager.py](dvc/ui/pager.py)
- [dvc/updater.py](dvc/updater.py)
- [dvc/utils/__init__.py](dvc/utils/__init__.py)
- [dvc/utils/fs.py](dvc/utils/fs.py)
- [tests/func/test_analytics.py](tests/func/test_analytics.py)
- [tests/func/test_state.py](tests/func/test_state.py)
- [tests/func/test_utils.py](tests/func/test_utils.py)
- [tests/unit/test_analytics.py](tests/unit/test_analytics.py)
- [tests/unit/test_daemon.py](tests/unit/test_daemon.py)
- [tests/unit/test_prompt.py](tests/unit/test_prompt.py)
- [tests/unit/test_updater.py](tests/unit/test_updater.py)
- [tests/unit/utils/test_fs.py](tests/unit/utils/test_fs.py)
- [tests/unit/utils/test_utils.py](tests/unit/utils/test_utils.py)

</details>



## Purpose and Scope

This page documents DVC's supporting infrastructure and utility systems that enable core functionality. It covers common utility functions, background services (analytics and update checking), daemon process management, and terminal UI utilities. These systems provide cross-cutting concerns like hashing, path resolution, telemetry collection, version checking, and process management.

For information about repository-level locking mechanisms, see [Concurrency and Locking](#7.3). For CLI entry points and package initialization, see [Package Structure and Entry Points](#8).

---

## Core Utility Functions

DVC provides a comprehensive set of utility functions in [dvc/utils/__init__.py]() that handle common operations throughout the codebase. These utilities fall into several categories:

### Hashing and Content-Addressing

| Function | Purpose | Implementation |
|----------|---------|----------------|
| `bytes_hash(byts, typ)` | Hash bytes using specified algorithm | Uses `hashlib` with `usedforsecurity=False` for FIPS compliance |
| `dict_hash(d, typ, exclude)` | Hash dictionary with sorting and exclusions | JSON serialization with sorted keys + byte hashing |
| `dict_md5(d, **kwargs)` | MD5 hash of dictionary | Convenience wrapper for `dict_hash` with MD5 |
| `dict_sha256(d, **kwargs)` | SHA256 hash of dictionary | Convenience wrapper for `dict_hash` with SHA256 |

The hashing functions support filtering keys via the `exclude` parameter using [dvc/utils/__init__.py:27-37]() `dict_filter`, which recursively removes specified keys from nested dictionaries and lists.

```mermaid
graph TB
    subgraph "Hashing Pipeline"
        Input["dict or bytes"]
        Filter["dict_filter()"]
        JSONify["json.dumps(sort_keys=True)"]
        Encode["encode('utf-8')"]
        Hash["hashlib.md5/sha256(usedforsecurity=False)"]
        Output["hexdigest()"]
    end
    
    Input --> Filter
    Filter --> JSONify
    JSONify --> Encode
    Encode --> Hash
    Hash --> Output
    
    Note["Used for stage checksums,<br/>run cache keys,<br/>experiment IDs"]
    Output -.-> Note
```

**Sources:** [dvc/utils/__init__.py:21-51]()

### Path Resolution and Manipulation

```mermaid
graph LR
    subgraph "Path Utilities"
        relpath["relpath(path, start)"]
        as_posix["as_posix(path)"]
        resolve_output["resolve_output(inp, out, force)"]
        resolve_paths["resolve_paths(repo, out, always_local)"]
        parse_target["parse_target(target, default, isa_glob)"]
    end
    
    subgraph "Use Cases"
        UC1["Cross-platform<br/>relative paths"]
        UC2["Windows to POSIX<br/>conversion"]
        UC3["File conflict<br/>resolution"]
        UC4[".dvc file path<br/>calculation"]
        UC5["Stage target<br/>parsing"]
    end
    
    relpath --> UC1
    as_posix --> UC2
    resolve_output --> UC3
    resolve_paths --> UC4
    parse_target --> UC5
```

#### Target Parsing

The `parse_target` function [dvc/utils/__init__.py:323-360]() parses DVC target specifications with the format `[path][:name]` or `[:name@params]`:

- `"dvc.yaml:stage_name"` → `("dvc.yaml", "stage_name")`
- `":stage_name"` → `("dvc.yaml", "stage_name")` (uses default)
- `"file.dvc"` → `("file.dvc", None)`
- `"stage_name"` → `(None, "stage_name")`

The function uses [dvc/utils/__init__.py:18]() `TARGET_REGEX` to parse the path and name components, supporting complex stage names including those with parametrization syntax (`stage@{'param': value}`).

**Sources:** [dvc/utils/__init__.py:222-382]()

### Environment and Binary Detection

```mermaid
graph TB
    subgraph "Environment Utilities"
        is_binary["is_binary()"]
        fix_env["fix_env(env)"]
        env2bool["env2bool(var, undefined)"]
    end
    
    subgraph "Detection Logic"
        frozen["sys.frozen?"]
        pyinstaller["PyInstaller bundle"]
        pyenv["pyenv detection"]
        ld_lib["LD_LIBRARY_PATH restore"]
        path_clean["PATH cleaning"]
    end
    
    subgraph "Applications"
        daemon_spawn["Daemon spawning"]
        subprocess_exec["Subprocess execution"]
        config_read["Config boolean parsing"]
    end
    
    is_binary --> frozen
    frozen --> pyinstaller
    
    fix_env --> ld_lib
    fix_env --> pyenv
    fix_env --> path_clean
    
    pyinstaller --> daemon_spawn
    ld_lib --> subprocess_exec
    path_clean --> subprocess_exec
    
    env2bool --> config_read
```

The `fix_env` function [dvc/utils/__init__.py:67-134]() handles environment modifications made by PyInstaller and pyenv:
- Restores original `LD_LIBRARY_PATH` from `LD_LIBRARY_PATH_ORIG` for PyInstaller bundles
- Removes pyenv-injected PATH entries by detecting `PYENV_ROOT`, `PYENV_DIR`, `PYENV_HOOK_PATH`, and `PYENV_VERSION`
- Ensures clean environment for spawned subprocesses

**Sources:** [dvc/utils/__init__.py:63-134](), [dvc/utils/__init__.py:240-248]()

### Terminal Formatting

```mermaid
graph LR
    subgraph "Formatting Functions"
        colorize["colorize(message, color, style)"]
        boxify["boxify(message, border_color)"]
        format_link["format_link(link)"]
        error_link["error_link(name)"]
    end
    
    subgraph "Colorama Integration"
        Fore["colorama.Fore"]
        Style["colorama.Style"]
        Reset["colorama.Style.RESET_ALL"]
    end
    
    subgraph "Output Types"
        CLI["CLI error messages"]
        Box["Boxed notifications"]
        Links["Clickable URLs"]
        Errors["Error documentation links"]
    end
    
    colorize --> Fore
    colorize --> Style
    colorize --> Reset
    
    boxify --> colorize
    format_link --> colorize
    
    colorize --> CLI
    boxify --> Box
    format_link --> Links
    error_link --> Errors
```

The `boxify` function [dvc/utils/__init__.py:161-203]() creates ASCII art boxes around messages with optional colored borders, using `_visual_width` to handle ANSI escape sequences when calculating centering.

**Sources:** [dvc/utils/__init__.py:137-220](), [dvc/utils/__init__.py:313-321]()

---

## Background Services Architecture

DVC runs background services for analytics and update checking using a daemon process architecture. These services execute in detached processes to avoid blocking the main CLI.

```mermaid
sequenceDiagram
    participant CLI as "CLI Command"
    participant Main as "Main Process"
    participant Daemon as "daemon()"
    participant Spawn as "_spawn()"
    participant Detached as "Detached Process"
    participant Service as "Service Handler"
    
    CLI->>Main: Execute command
    Main->>Daemon: daemon(["analytics", report_file])
    
    alt Log Level Debug/Trace
        Daemon->>Daemon: Add -v or -vv flag
    end
    
    Daemon->>Spawn: _spawn(["daemon", "analytics", ...])
    Spawn->>Spawn: fix_env() + DVC_DAEMON=1
    
    alt Windows
        Spawn->>Detached: _win_detached_subprocess()
        Note over Detached: CREATE_NEW_PROCESS_GROUP<br/>CREATE_NO_WINDOW
    else POSIX
        Spawn->>Detached: _posix_detached_subprocess()
        Note over Detached: Double fork<br/>setsid()<br/>disconnect stdio
    end
    
    Main-->>CLI: Return immediately (non-blocking)
    
    Detached->>Service: Execute "dvc daemon analytics"
    Service->>Service: analytics.send(report_file)
    Service-->>Detached: Exit
```

**Sources:** [dvc/daemon.py:135-184]()

### Daemon Process Management

The daemon module [dvc/daemon.py]() provides cross-platform detached process spawning with different strategies for Windows and POSIX systems.

#### Process Spawning Strategies

| Platform | Implementation | Mechanism |
|----------|----------------|-----------|
| Windows | `_win_detached_subprocess()` [dvc/daemon.py:31-56]() | `CREATE_NEW_PROCESS_GROUP` + `CREATE_NO_WINDOW` flags |
| POSIX | `_posix_detached_subprocess()` [dvc/daemon.py:100-117]() | Double fork + `setsid()` + stdio redirection |

```mermaid
graph TB
    subgraph "Windows Detached Process"
        Win_Args["Command args"]
        Win_Flags["creationflags:<br/>CREATE_NEW_PROCESS_GROUP<br/>CREATE_NO_WINDOW"]
        Win_StartupInfo["STARTUPINFO with<br/>STARTF_USESHOWWINDOW"]
        Win_Popen["subprocess.Popen()"]
        Win_Suppress["_suppress_resource_warning()"]
        Win_PID["Return PID"]
        
        Win_Args --> Win_Popen
        Win_Flags --> Win_Popen
        Win_StartupInfo --> Win_Popen
        Win_Popen --> Win_Suppress
        Win_Suppress --> Win_PID
    end
    
    subgraph "POSIX Detached Process"
        Posix_Pipe["os.pipe()"]
        Posix_Fork1["os.fork()"]
        Posix_Setsid["os.setsid()"]
        Posix_Fork2["os.fork()"]
        Posix_Devnull["Redirect to /dev/null"]
        Posix_Popen["subprocess.Popen()"]
        Posix_Communicate["Write PID to pipe"]
        Posix_Exit["os._exit(exit_code)"]
        
        Posix_Pipe --> Posix_Fork1
        Posix_Fork1 -->|"Child"| Posix_Setsid
        Posix_Setsid --> Posix_Fork2
        Posix_Fork2 -->|"Grandchild"| Posix_Devnull
        Posix_Devnull --> Posix_Popen
        Posix_Popen --> Posix_Communicate
        Posix_Communicate --> Posix_Exit
        Posix_Fork1 -->|"Parent"| Posix_Exit
    end
```

The double-fork technique on POSIX [dvc/daemon.py:68-97]() ensures:
1. First fork creates child process
2. Child calls `setsid()` to become session leader
3. Second fork creates grandchild that cannot reacquire controlling terminal
4. Parent reads grandchild PID from pipe and exits
5. Grandchild continues as daemon

**Sources:** [dvc/daemon.py:24-128]()

#### Environment Setup

The `daemonize` function [dvc/daemon.py:167-184]() prepares the environment:

```python
env = fix_env()                    # Clean PyInstaller/pyenv modifications
env[DVC_DAEMON] = "1"              # Mark as daemon to prevent recursion
if not is_binary():
    env["PYTHONPATH"] = dvc_dir    # Set Python path for source installs
```

The `DVC_DAEMON` environment variable prevents recursive daemon spawning [dvc/daemon.py:171-173]().

**Sources:** [dvc/daemon.py:146-184](), [dvc/env.py:2]()

---

## Analytics System

DVC collects anonymous usage analytics to improve the tool. The system is opt-out via configuration or the `DVC_NO_ANALYTICS` environment variable.

```mermaid
graph TB
    subgraph "Analytics Collection Flow"
        Command["CLI Command Execution"]
        Check["is_enabled()?"]
        Collect["collect_and_send_report()"]
        TempFile["Create temp JSON file"]
        Daemon["daemon(['analytics', file])"]
        Send["analytics.send(file)"]
        Post["POST to analytics endpoint"]
        Remove["os.remove(file)"]
    end
    
    Command --> Check
    Check -->|"Enabled"| Collect
    Collect --> TempFile
    TempFile --> Daemon
    
    Daemon -.->|"Async"| Send
    Send --> Post
    Post --> Remove
    
    Check -->|"Disabled"| Skip["Skip analytics"]
    
    subgraph "Configuration Sources"
        Config["config['core']['analytics']"]
        EnvVar["DVC_NO_ANALYTICS env"]
        Test["DVC_TEST env"]
    end
    
    Config -.-> Check
    EnvVar -.-> Check
    Test -.-> Check
```

**Sources:** [dvc/analytics.py:15-63]()

### Report Structure

The analytics report contains runtime and command information assembled in `_runtime_info()` [dvc/analytics.py:155-191]():

| Field | Source | Purpose |
|-------|--------|---------|
| `cmd_class` | `args.func.__name__` | Command being executed (e.g., "CmdAdd") |
| `cmd_return_code` | Return code | Success/failure status |
| `dvc_version` | `__version__` | DVC version string |
| `is_binary` | `is_binary()` | Whether running from PyInstaller bundle |
| `scm_class` | `type(scm).__name__` | SCM type: "Git", "NoSCM", or None |
| `system_info` | `_system_info()` | OS, version, distro details |
| `user_id` | `find_or_create_user_id()` | Anonymous user identifier |
| `group_id` | `_generate_ci_id()` | CI environment grouping |
| `remotes` | `_get_remotes(config)` | Remote storage types in use |
| `git_remote_hash` | `_git_remote_path_hash(scm)` | Hashed git remote path |

```mermaid
graph LR
    subgraph "System Info Collection (_system_info)"
        Platform["platform.system()"]
        
        Windows["Windows"]
        Mac["Darwin"]
        Linux["Linux"]
        
        Win_Ver["sys.getwindowsversion()"]
        Mac_Ver["platform.mac_ver()"]
        Distro["distro.id/like/version()"]
    end
    
    Platform --> Windows
    Platform --> Mac
    Platform --> Linux
    
    Windows --> Win_Ver
    Mac --> Mac_Ver
    Linux --> Distro
    
    Win_Ver --> Report["Analytics Report"]
    Mac_Ver --> Report
    Distro --> Report
```

**Sources:** [dvc/analytics.py:193-224]()

### Git Remote Hashing

For privacy, git remote URLs are hashed before transmission [dvc/analytics.py:141-153]():

```mermaid
graph LR
    Remote["Git Remote URL"]
    Parse["_parse_git_remote_path()"]
    Extract["Extract path component"]
    Hash["MD5 hash (FIPS-safe)"]
    Result["Hashed remote path"]
    
    Remote --> Parse
    Parse --> Extract
    Extract --> Hash
    Hash --> Result
    
    Examples["Examples:<br/>git@github.com:user/repo.git → user/repo.git<br/>https://github.com/user/repo.git → user/repo.git"]
    Extract -.-> Examples
```

The `_parse_git_remote_path` function [dvc/analytics.py:121-138]() handles various URL formats:
- HTTP/HTTPS: Extracts path from `urlparse()`
- SSH: Handles `git@host:path` SCP-style syntax
- Local paths: Returns as-is

**Sources:** [dvc/analytics.py:97-153]()

### Configuration

Analytics can be disabled through multiple mechanisms:

1. **Environment variable**: `DVC_NO_ANALYTICS=1` [dvc/env.py:10]()
2. **Config file**: `core.analytics = false` [dvc/analytics.py:54-58]()
3. **Test mode**: `DVC_TEST` environment variable [dvc/analytics.py:51-52]()

**Sources:** [dvc/analytics.py:47-62](), [dvc/env.py:1-10]()

---

## Update Checking System

The `Updater` class [dvc/updater.py:17-180]() periodically checks for new DVC versions and notifies users in interactive terminals.

```mermaid
graph TB
    subgraph "Update Check Lifecycle"
        Entry["Updater.check()"]
        Enabled["is_enabled()?"]
        Lock["Lock updater_file.lock"]
        FileCheck["updater_file exists?"]
        Outdated["_is_outdated_file()?"]
        Fetch["fetch()"]
        Read["Read JSON from file"]
        Compare["Compare versions"]
        Notify["_notify(latest)"]
    end
    
    Entry --> Enabled
    Enabled -->|"Disabled"| Skip["Skip check"]
    Enabled -->|"Enabled"| Lock
    Lock --> FileCheck
    FileCheck -->|"No"| Fetch
    FileCheck -->|"Yes"| Outdated
    Outdated -->|"Yes (>24h)"| Fetch
    Outdated -->|"No"| Read
    Read --> Compare
    Compare -->|"Behind"| Notify
    Compare -->|"Up to date"| Return["Return"]
    
    Fetch -.->|"Async daemon"| FetchDaemon["daemon(['updater'])"]
    FetchDaemon -.-> GET["GET updater.dvc.org"]
```

**Sources:** [dvc/updater.py:56-96]()

### Update File Management

The updater maintains a cached JSON file with version information:

| Property | Value | Purpose |
|----------|-------|---------|
| File location | `{tmp_dir}/updater` | Persistent cache |
| Lock file | `{tmp_dir}/updater.lock` | Prevent concurrent checks |
| Timeout | 24 hours (86400s) | Check frequency |
| Network timeout | 10 seconds | HTTP request timeout |

```mermaid
sequenceDiagram
    participant Check as "check()"
    participant Lock as "lock.acquire()"
    participant File as "updater file"
    participant Daemon as "Daemon Process"
    participant API as "updater.dvc.org"
    
    Check->>Lock: Acquire lock
    Lock->>Check: Lock acquired
    Check->>File: Check mtime
    
    alt File missing or >24h old
        Check->>Daemon: daemon(["updater"])
        Daemon->>API: GET /
        API-->>Daemon: {"version": "X.Y.Z"}
        Daemon->>File: Write JSON
    else File fresh
        Check->>File: Read JSON
        Check->>Check: Parse version
        alt current < latest
            Check->>Check: _notify(latest)
        end
    end
    
    Check->>Lock: Release lock
```

**Sources:** [dvc/updater.py:35-117]()

### Notification Messages

The `_notify` method [dvc/updater.py:119-146]() displays update messages only in interactive terminals (`ui.isatty()`). Message content varies by installation method:

```mermaid
graph TD
    Notify["_notify(latest)"]
    IsATTY["ui.isatty()?"]
    GetMsg["_get_message(latest, pkg)"]
    Instruction["_get_update_instructions(pkg)"]
    Display["ui.error_write()"]
    
    Notify --> IsATTY
    IsATTY -->|"No"| Return["Return None"]
    IsATTY -->|"Yes"| GetMsg
    GetMsg --> Instruction
    
    Instruction --> Pip["pip: 'pip install --upgrade dvc'"]
    Instruction --> RPM["rpm: 'yum update dvc'"]
    Instruction --> Brew["brew: 'brew upgrade dvc'"]
    Instruction --> Deb["deb: 'apt-get install --only-upgrade dvc'"]
    Instruction --> Conda["conda: 'conda update dvc'"]
    Instruction --> Binary["binary/exe/osxpkg: Uninstall and reinstall"]
    Instruction --> Other["Other: GitHub releases link"]
    
    Pip --> Display
    RPM --> Display
    Brew --> Display
    Deb --> Display
    Conda --> Display
    Binary --> Display
    Other --> Display
```

**Sources:** [dvc/updater.py:119-180]()

---

## Environment Variables

DVC uses environment variables for configuration and internal coordination. The [dvc/env.py]() module defines all environment variable constants:

### User-Facing Configuration

| Variable | Purpose | Used By |
|----------|---------|---------|
| `DVC_NO_ANALYTICS` | Disable analytics collection | `analytics.is_enabled()` |
| `DVC_PAGER` | Override terminal pager (default: less) | `ui.pager` |
| `DVC_SHOW_TRACEBACK` | Show full tracebacks on errors | Error handling |
| `DVC_IGNORE_ISATTY` | Force interactive mode | UI rendering |
| `DVC_GLOBAL_CONFIG_DIR` | Override global config location | `Config` |
| `DVC_SYSTEM_CONFIG_DIR` | Override system config location | `Config` |
| `DVC_SITE_CACHE_DIR` | Override site cache location | Cache management |

### Internal Coordination

| Variable | Purpose | Used By |
|----------|---------|---------|
| `DVC_DAEMON` | Mark process as daemon (prevent recursion) | `daemon.daemonize()` |
| `DVC_DAEMON_LOGFILE` | Redirect daemon logs to file | `daemon._spawn()` |
| `DVC_ROOT` | DVC repository root path | Repository operations |
| `DVC_STAGE` | Current stage name (during execution) | Pipeline execution |

### Experiment-Specific

| Variable | Purpose | Used By |
|----------|---------|---------|
| `DVC_EXP_BASELINE_REV` | Baseline revision for experiment | Experiment tracking |
| `DVC_EXP_NAME` | Experiment name | Experiment tracking |
| `DVC_EXP_GIT_REMOTE` | Git remote for experiment push | Experiment sync |
| `DVC_EXP_AUTO_PUSH` | Automatically push experiments | Experiment workflow |

### Service Endpoints

| Variable | Purpose | Default |
|----------|---------|---------|
| `DVC_ANALYTICS_ENDPOINT` | Analytics server URL | `https://analytics.dvc.org` |
| `DVC_UPDATER_ENDPOINT` | Update check URL | `https://updater.dvc.org` |

**Sources:** [dvc/env.py:1-23]()

---

## Filesystem Utilities

The [dvc/utils/fs.py]() module provides low-level filesystem operations with special handling for symlinks, permissions, and cross-platform compatibility.

```mermaid
graph TB
    subgraph "Filesystem Utilities"
        contains_symlink["contains_symlink_up_to(path, base)"]
        remove["remove(path)"]
        path_isin["path_isin(child, parent)"]
    end
    
    subgraph "Symlink Detection"
        Recursive["Recursive directory traversal"]
        IsSymlink["system.is_symlink() checks"]
        BaseCheck["Stop at base_path"]
        
        contains_symlink --> Recursive
        Recursive --> IsSymlink
        IsSymlink --> BaseCheck
    end
    
    subgraph "Remove Implementation"
        TypeCheck["os.path.isdir()?"]
        RmTree["shutil.rmtree(onerror=_chmod)"]
        Unlink["os.unlink() via _unlink"]
        ChmodFix["_chmod() - Add S_IWRITE"]
        
        remove --> TypeCheck
        TypeCheck -->|"Directory"| RmTree
        TypeCheck -->|"File"| Unlink
        RmTree --> ChmodFix
        Unlink --> ChmodFix
    end
    
    subgraph "Path Containment"
        Normalize["os.path.normcase/normpath"]
        Prefix["Check prefix with trailing /"]
        Exclude["Exclude exact matches"]
        
        path_isin --> Normalize
        Normalize --> Prefix
        Prefix --> Exclude
    end
```

**Sources:** [dvc/utils/fs.py:1-84]()

### Symlink Detection

The `contains_symlink_up_to` function [dvc/utils/fs.py:23-38]() recursively checks for symlinks in a path hierarchy:

1. Validates that `base_path` is a prefix of `path`
2. Returns `False` if `path == base_path` (don't check base itself)
3. Returns `True` if `path` is a symlink
4. Recursively checks parent directory

This is used in [dvc/utils/__init__.py:291-293]() to prevent adding files inside symlinked directories to DVC, as this can cause unexpected behavior.

**Sources:** [dvc/utils/fs.py:23-38](), [dvc/utils/__init__.py:270-310]()

### Permission Handling

The `_chmod` function [dvc/utils/fs.py:41-52]() serves as an error handler for `shutil.rmtree`, adding write permissions to files before deletion. This handles:
- Read-only files (add `S_IWRITE` permission)
- Broken symlinks (catch `ENOENT`)
- Permission denied (catch `EPERM`)

**Sources:** [dvc/utils/fs.py:41-73]()

---

## Terminal Pager

The pager module [dvc/ui/pager.py]() provides scrollable terminal output for long content, with special handling for ANSI escape sequences.

```mermaid
graph TB
    subgraph "Pager Selection"
        Entry["find_pager()"]
        TTY["Console.isatty()?"]
        DVCPager["DVC_PAGER env"]
        SystemPager["PAGER env"]
        LessCheck["Check for 'less'"]
        DefaultPager["prepare_default_pager()"]
    end
    
    Entry --> TTY
    TTY -->|"No"| None["Return None"]
    TTY -->|"Yes"| DVCPager
    DVCPager -->|"Not set"| SystemPager
    SystemPager -->|"Not set"| LessCheck
    LessCheck -->|"Found"| DefaultPager
    LessCheck -->|"Not found"| Warn["Log warning"]
    
    DVCPager -->|"Set"| Check["Check if 'less'"]
    SystemPager -->|"Set"| Check
    
    Check -->|"Is 'less'"| DefaultPager
    Check -->|"Other"| Return["Return as-is"]
    
    subgraph "Default Pager Flags"
        DefaultPager --> Flags["--quit-if-one-screen (-F)<br/>--RAW-CONTROL-CHARS (-R)<br/>--chop-long-lines (-S)<br/>--no-init (-X)"]
    end
```

**Sources:** [dvc/ui/pager.py:53-84]()

### Configuration Priority

The pager selection follows this priority order:
1. `DVC_PAGER` environment variable [dvc/env.py:11]()
2. `PAGER` environment variable
3. `less` if available in PATH
4. Plain output (no pager)

### Less Configuration

When using `less` as the pager, DVC applies specific flags [dvc/ui/pager.py:72-82]():

| Flag | Option | Purpose |
|------|--------|---------|
| `-F` | `quit_if_one_screen` | Auto-exit if content fits on screen |
| `-R` | `RAW_CONTROL_CHARS` | Render ANSI escape sequences (colors) |
| `-S` | `chop_long_lines` | Enable horizontal scrolling |
| `-X` | `no_init` | Don't clear screen on exit |

These defaults are overridden if `$LESS` environment variable is already set.

**Sources:** [dvc/ui/pager.py:20-96]()

---

## Integration with Core Systems

The utilities and infrastructure connect to DVC's core systems in several ways:

```mermaid
graph TB
    subgraph "Repo Operations"
        Repo["Repo class"]
        Config["Config system"]
        Lock["Lock system"]
    end
    
    subgraph "Utilities"
        Utils["dvc/utils/"]
        HashFuncs["Hashing functions"]
        PathFuncs["Path utilities"]
        EnvVars["Environment variables"]
    end
    
    subgraph "Background Services"
        Analytics["Analytics"]
        Updater["Updater"]
        Daemon["Daemon"]
    end
    
    subgraph "CLI Layer"
        CLI["CLI commands"]
        UI["Terminal UI"]
        Pager["Pager"]
    end
    
    Repo --> HashFuncs
    Repo --> PathFuncs
    Config --> EnvVars
    Lock --> Daemon
    
    CLI --> Analytics
    CLI --> Updater
    UI --> Pager
    
    Analytics --> Daemon
    Updater --> Daemon
    
    HashFuncs -.->|"Stage checksums"| Repo
    PathFuncs -.->|"Path resolution"| Repo
    EnvVars -.->|"Configuration"| Config
```

### Hash Function Usage

The hashing utilities are used throughout DVC for content-addressing:

| System | Hash Function | Purpose |
|--------|---------------|---------|
| Stage checksums | `dict_md5()` | Pipeline change detection |
| Run cache | `dict_sha256()` | Caching command results |
| Experiment IDs | `dict_md5()` | Experiment identification |
| Analytics | `hashlib.md5()` | Git remote path hashing |

### Path Resolution Integration

Path utilities integrate with repository operations:

| Function | Used In | Purpose |
|----------|---------|---------|
| `resolve_paths()` | `dvc add`, `dvc run` | Calculate .dvc file locations |
| `parse_target()` | `dvc repro`, `dvc status` | Parse stage targets |
| `relpath()` | Path display | Cross-platform relative paths |

**Sources:** [dvc/utils/__init__.py](), [dvc/analytics.py](), [dvc/updater.py](), [dvc/daemon.py]()

---

# Page: Utility Functions

# Utility Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dvc/utils/__init__.py](dvc/utils/__init__.py)
- [dvc/utils/fs.py](dvc/utils/fs.py)
- [tests/func/test_state.py](tests/func/test_state.py)
- [tests/func/test_utils.py](tests/func/test_utils.py)
- [tests/unit/utils/test_fs.py](tests/unit/utils/test_fs.py)
- [tests/unit/utils/test_utils.py](tests/unit/utils/test_utils.py)

</details>



## Purpose and Scope

This document covers the common utility functions provided in the `dvc/utils/` module that support DVC's core operations. These utilities handle cross-cutting concerns including hashing, path resolution, environment manipulation, text formatting, and target parsing.

For background services like analytics and daemon processes, see [Background Services](#7.2). For concurrency control utilities, see [Concurrency and Locking](#7.3).

---

## Utility Module Organization

The utility functions are organized into two primary modules with distinct responsibilities:

```mermaid
graph TB
    subgraph "dvc.utils Package"
        UtilsInit["dvc/utils/__init__.py<br/>General utilities"]
        UtilsFS["dvc/utils/fs.py<br/>Filesystem operations"]
    end
    
    subgraph "Hashing Functions"
        BytesHash["bytes_hash()"]
        DictHash["dict_hash()"]
        DictMD5["dict_md5()"]
        DictSHA256["dict_sha256()"]
    end
    
    subgraph "Path Functions"
        Relpath["relpath()"]
        AsPosix["as_posix()"]
        ResolveOutput["resolve_output()"]
        ResolvePaths["resolve_paths()"]
        PathIsin["path_isin()"]
        ContainsSymlink["contains_symlink_up_to()"]
    end
    
    subgraph "Environment Functions"
        IsBinary["is_binary()"]
        FixEnv["fix_env()"]
        Env2Bool["env2bool()"]
    end
    
    subgraph "Formatting Functions"
        Colorize["colorize()"]
        Boxify["boxify()"]
        FormatLink["format_link()"]
        ErrorLink["error_link()"]
    end
    
    subgraph "Target Parsing"
        ParseTarget["parse_target()"]
        GlobTargets["glob_targets()"]
    end
    
    subgraph "Error Handling"
        ErrorHandler["error_handler()"]
        ErroredRevisions["errored_revisions()"]
        Isatty["isatty()"]
    end
    
    UtilsInit --> Hashing
    UtilsInit --> Path
    UtilsInit --> Environment
    UtilsInit --> Formatting
    UtilsInit --> Target
    UtilsInit --> Error
    UtilsFS --> PathFS["Path Operations"]
    
    Hashing --> BytesHash
    Hashing --> DictHash
    Hashing --> DictMD5
    Hashing --> DictSHA256
    
    Path --> Relpath
    Path --> AsPosix
    Path --> ResolveOutput
    Path --> ResolvePaths
    
    PathFS --> PathIsin
    PathFS --> ContainsSymlink
    
    Environment --> IsBinary
    Environment --> FixEnv
    Environment --> Env2Bool
    
    Formatting --> Colorize
    Formatting --> Boxify
    Formatting --> FormatLink
    Formatting --> ErrorLink
    
    Target --> ParseTarget
    Target --> GlobTargets
    
    Error --> ErrorHandler
    Error --> ErroredRevisions
    Error --> Isatty
```

**Sources:** [dvc/utils/__init__.py:1-415](), [dvc/utils/fs.py:1-84]()

---

## Hashing Utilities

DVC uses content-addressable storage, requiring robust hashing functions for files, directories, and structured data. The hashing utilities provide consistent hash computation across different data types.

### Core Hashing Functions

| Function | Purpose | Hash Type |
|----------|---------|-----------|
| `bytes_hash(byts, typ)` | Hash raw bytes | Configurable (md5, sha256, etc.) |
| `dict_hash(d, typ, exclude=())` | Hash dictionary to hex string | Configurable |
| `dict_md5(d, **kwargs)` | Hash dictionary using MD5 | MD5 |
| `dict_sha256(d, **kwargs)` | Hash dictionary using SHA256 | SHA256 |

### Hashing Flow

```mermaid
flowchart LR
    Input["Input Data"]
    DictFilter["dict_filter()<br/>Remove excluded keys"]
    JSONSerialize["json.dumps()<br/>sort_keys=True"]
    ByteConvert["encode('utf-8')"]
    HashlibHash["hashlib.{typ}()<br/>usedforsecurity=False"]
    HexDigest["hexdigest()"]
    Output["Hash String"]
    
    Input --> DictFilter
    DictFilter --> JSONSerialize
    JSONSerialize --> ByteConvert
    ByteConvert --> HashlibHash
    HashlibHash --> HexDigest
    HexDigest --> Output
```

**Sources:** [dvc/utils/__init__.py:21-51]()

### Dictionary Filtering

The `dict_filter` function recursively removes specified keys from nested dictionaries, ensuring consistent hashing when certain fields should be excluded (e.g., timestamps, metadata):

```python
dict_filter(d, exclude=())
```

This function handles:
- Nested dictionaries (recursive filtering)
- Lists of dictionaries (filters each element)
- Non-dict/list values (returns unchanged)

**Sources:** [dvc/utils/__init__.py:27-37]()

### Implementation Details

The `bytes_hash` function uses Python's `hashlib` module with `usedforsecurity=False` parameter to avoid OpenSSL FIPS mode restrictions:

```python
def bytes_hash(byts, typ):
    hasher = getattr(hashlib, typ)(usedforsecurity=False)
    hasher.update(byts)
    return hasher.hexdigest()
```

The `dict_hash` function ensures deterministic hashing by sorting dictionary keys during JSON serialization:

```python
def dict_hash(d, typ, exclude=()):
    filtered = dict_filter(d, exclude)
    byts = json.dumps(filtered, sort_keys=True).encode("utf-8")
    return bytes_hash(byts, typ)
```

**Sources:** [dvc/utils/__init__.py:21-43]()

---

## Path and Filesystem Utilities

Path utilities handle cross-platform path operations, symlink detection, and path validation essential for DVC's data tracking.

### Path Resolution Functions

```mermaid
graph TB
    subgraph "Path Resolution Pipeline"
        Input["Input Path<br/>URL or local"]
        ResolveOutput["resolve_output()"]
        ResolvePaths["resolve_paths()"]
        OutputPath["Final Path"]
    end
    
    subgraph "Path Validation"
        CheckScheme["Check URL scheme"]
        CheckSymlink["contains_symlink_up_to()"]
        CheckInRepo["Check if in repo"]
        DetermineWdir["Determine working dir"]
    end
    
    subgraph "Path Manipulation"
        Relpath["relpath()"]
        AsPosix["as_posix()"]
        PathIsin["path_isin()"]
    end
    
    Input --> ResolveOutput
    ResolveOutput --> ResolvePaths
    ResolvePaths --> CheckScheme
    CheckScheme --> CheckInRepo
    CheckInRepo --> CheckSymlink
    CheckSymlink --> DetermineWdir
    DetermineWdir --> OutputPath
    
    OutputPath --> Relpath
    OutputPath --> AsPosix
    OutputPath --> PathIsin
```

**Sources:** [dvc/utils/__init__.py:250-310](), [dvc/utils/fs.py:23-83]()

### resolve_output Function

Resolves output paths from input URLs or paths, handling directory targets and file naming:

| Input | Output Param | Result |
|-------|--------------|--------|
| `target` | `None` | `target` (basename) |
| `target` | `dir` (is directory) | `dir/target` |
| `target` | `file_target` | `file_target` |

The function raises `FileExistsLocallyError` if the target exists unless `force=True`:

**Sources:** [dvc/utils/__init__.py:250-267]()

### resolve_paths Function

Resolves paths relative to the repository root, returning a tuple of `(dvc_file_path, working_dir, output_path)`:

```python
def resolve_paths(repo, out, always_local=False):
    # Returns: (path, wdir, out)
    # path: .dvc file path
    # wdir: working directory
    # out: output path relative to wdir
```

This function:
1. Checks if the path contains symlinks (not allowed)
2. Determines if the path is inside the repository
3. Computes the working directory and relative output path
4. Constructs the `.dvc` file path

**Sources:** [dvc/utils/__init__.py:270-310]()

### Symlink Detection

The `contains_symlink_up_to` function recursively checks if any component in a path is a symlink:

```mermaid
flowchart TD
    Start["contains_symlink_up_to(path, base_path)"]
    CheckBase{"path == base_path?"}
    CheckSymlink{"is_symlink(path)?"}
    CheckDirname{"dirname(path) == path?"}
    Recurse["Recurse on parent"]
    ReturnFalse["Return False"]
    ReturnTrue["Return True"]
    RaiseError["Raise BasePathNotInCheckedPathException"]
    
    Start --> CheckBase
    CheckBase -->|Yes| ReturnFalse
    CheckBase -->|No| CheckSymlink
    CheckSymlink -->|Yes| ReturnTrue
    CheckSymlink -->|No| CheckDirname
    CheckDirname -->|Yes| ReturnFalse
    CheckDirname -->|No| Recurse
    Recurse --> Start
    
    Start -.->|base_path not in path| RaiseError
```

**Sources:** [dvc/utils/fs.py:23-38]()

### Cross-Platform Path Utilities

#### relpath Function

Computes relative paths with Windows drive letter support:

```python
def relpath(path, start=os.curdir):
    path = os.path.abspath(os.fspath(path))
    start = os.path.abspath(os.fspath(start))
    
    # Windows: different drives have no relpath
    if os.name == "nt" and not os.path.commonprefix([start, path]):
        return path
    
    return os.path.relpath(path, start)
```

**Sources:** [dvc/utils/__init__.py:222-230]()

#### as_posix Function

Converts Windows paths to POSIX format for cross-platform compatibility:

```python
def as_posix(path: str) -> str:
    return path.replace(ntpath.sep, posixpath.sep)
```

**Sources:** [dvc/utils/__init__.py:233-237]()

#### path_isin Function

Checks if a child path is contained within a parent path, with proper normalization:

```python
def path_isin(child: "StrPath", parent: "StrPath") -> bool:
    parent = os.path.join(normalize_path(parent), "")
    child = normalize_path(child)
    return child != parent and child.startswith(parent)
```

**Sources:** [dvc/utils/fs.py:75-83]()

### Safe File Removal

The `remove` function safely deletes files and directories, handling permission issues:

```python
def remove(path):
    if os.path.isdir(path):
        shutil.rmtree(path, onerror=_chmod)
    else:
        _unlink(path, _chmod)
```

The `_chmod` error handler attempts to fix permissions before retrying removal.

**Sources:** [dvc/utils/fs.py:62-72](), [dvc/utils/fs.py:41-52]()

---

## Environment Utilities

Environment utilities handle runtime environment detection and manipulation, particularly for PyInstaller bundles and pyenv installations.

### Binary Detection

The `is_binary` function detects if DVC is running as a PyInstaller bundle:

```python
def is_binary():
    return getattr(sys, "frozen", False)
```

**Sources:** [dvc/utils/__init__.py:63-64]()

### Environment Fixing

The `fix_env` function restores original environment variables modified by PyInstaller and pyenv:

```mermaid
flowchart TD
    Start["fix_env(env)"]
    CopyEnv["env = env.copy()"]
    CheckBinary{"is_binary()?"}
    FixLDPath["Restore LD_LIBRARY_PATH<br/>from _ORIG backup"]
    CheckPyenv{"pyenv detected?"}
    FixPath["Remove pyenv paths<br/>from PATH"]
    Return["Return env"]
    
    Start --> CopyEnv
    CopyEnv --> CheckBinary
    CheckBinary -->|Yes| FixLDPath
    CheckBinary -->|No| CheckPyenv
    FixLDPath --> CheckPyenv
    CheckPyenv -->|Yes| FixPath
    CheckPyenv -->|No| Return
    FixPath --> Return
```

**Sources:** [dvc/utils/__init__.py:67-134]()

#### PyInstaller Environment Fix

PyInstaller modifies `LD_LIBRARY_PATH` and stores the original in `LD_LIBRARY_PATH_ORIG`:

```python
if is_binary():
    lp_key = "LD_LIBRARY_PATH"
    lp_orig = env.get(lp_key + "_ORIG", None)
    if lp_orig is not None:
        env[lp_key] = lp_orig
    else:
        env.pop(lp_key, None)
```

**Sources:** [dvc/utils/__init__.py:77-83]()

#### Pyenv Environment Fix

Pyenv modifies `PATH` by prepending several directories. The fix removes these entries by detecting:
- `PYENV_DIR`, `PYENV_HOOK_PATH`, `PYENV_VERSION`, `PYENV_ROOT` environment variables
- `libexec` in the second PATH component
- Plugin paths starting with `$PYENV_ROOT/plugins`

**Sources:** [dvc/utils/__init__.py:85-132]()

### Boolean Environment Variables

The `env2bool` function parses boolean environment variables:

```python
def env2bool(var, undefined=False):
    var = os.getenv(var, None)
    if var is None:
        return undefined
    return bool(re.search("1|y|yes|true", var, flags=re.IGNORECASE))
```

Accepted truthy values: `1`, `y`, `yes`, `true` (case-insensitive)

**Sources:** [dvc/utils/__init__.py:240-247]()

---

## Formatting and Display Utilities

Formatting utilities provide terminal output colorization and message decoration for improved user experience.

### Color Support

The `colorize` function adds ANSI color codes to text:

```python
def colorize(message, color=None, style=None):
    colors = {
        "green": colorama.Fore.GREEN,
        "yellow": colorama.Fore.YELLOW,
        "blue": colorama.Fore.BLUE,
        "red": colorama.Fore.RED,
        "magenta": colorama.Fore.MAGENTA,
        "cyan": colorama.Fore.CYAN,
    }
    styles = {
        "dim": colorama.Style.DIM,
        "bold": colorama.Style.BRIGHT
    }
```

**Sources:** [dvc/utils/__init__.py:137-158]()

### Box Drawing

The `boxify` function creates ASCII box decorations around messages:

```
+-----------------+
|                 |
|     message     |
|                 |
+-----------------+
```

The function:
1. Calculates maximum line width using `_visual_width`
2. Centers each line using `_visual_center`
3. Adds horizontal and vertical padding
4. Optionally colorizes borders

**Sources:** [dvc/utils/__init__.py:161-203]()

### Visual Width Calculation

The `_visual_width` function computes display width by removing ANSI escape sequences:

```python
def _visual_width(line):
    return len(re.sub(AnsiToWin32.ANSI_CSI_RE, "", line))
```

This ensures proper alignment even when text contains color codes.

**Sources:** [dvc/utils/__init__.py:206-209]()

### Link Formatting

#### format_link Function

Formats URLs with cyan color for terminal output:

```python
def format_link(link):
    return f"<{colorama.Fore.CYAN}{link}{colorama.Fore.RESET}>"
```

**Sources:** [dvc/utils/__init__.py:313-316]()

#### error_link Function

Generates links to DVC error documentation:

```python
def error_link(name):
    return format_link(f"https://error.dvc.org/{name}")
```

**Sources:** [dvc/utils/__init__.py:319-320]()

---

## Target Parsing Utilities

Target parsing utilities handle the complex task of parsing DVC target specifications like `dvc.yaml:stage_name` or `path/to/file.dvc:output`.

### Target Specification Format

DVC targets follow the pattern: `[path][:name][@key]`

```mermaid
graph LR
    Target["Target String"]
    ParseTarget["parse_target()"]
    PathPart["Path Component"]
    NamePart["Name Component"]
    KeyPart["Key Component<br/>(for dict params)"]
    
    Target --> ParseTarget
    ParseTarget --> PathPart
    ParseTarget --> NamePart
    ParseTarget --> KeyPart
    
    Examples["Examples:<br/>dvc.yaml:train<br/>:build@15<br/>stage.dvc<br/>build@{'level': 35}"]
    
    Examples -.-> Target
```

**Sources:** [dvc/utils/__init__.py:323-361]()

### parse_target Function

```python
def parse_target(
    target: str, 
    default: Optional[str] = None, 
    isa_glob: bool = False
) -> tuple[Optional[str], Optional[str]]:
```

Returns: `(path, name)` tuple

#### Parsing Logic

1. **Glob Mode**: If `isa_glob=True`, splits on the last `:`
2. **Regular Mode**: 
   - Splits on first `@` (JOIN character) to handle dict parameters
   - Applies `TARGET_REGEX` pattern: `(?P<path>.*?)(:(?P<name>[^\\/:]*))??$`
   - Returns `(path or default, name)`

#### Special Cases

| Input | Default | Result |
|-------|---------|--------|
| `dvc.yaml:train` | `dvc.yaml` | `("dvc.yaml", "train")` |
| `:train` | `dvc.yaml` | `("dvc.yaml", "train")` |
| `stage.dvc` | `dvc.yaml` | `("stage.dvc", None)` |
| `train` | `dvc.yaml` | `(None, "train")` |
| `build@15` | `dvc.yaml` | `(None, "build@15")` |
| `dvc.yaml:build@{'level': 35}` | `dvc.yaml` | `("dvc.yaml", "build@{'level': 35}")` |

**Lock File Detection**: Raises an error if target ends with `.lock:name`, suggesting `.yaml:name` instead.

**Sources:** [dvc/utils/__init__.py:323-360](), [tests/unit/utils/test_utils.py:77-126]()

### glob_targets Function

Expands glob patterns in target lists:

```python
def glob_targets(targets, glob=True, recursive=True):
    from glob import iglob
    
    results = [
        exp_target
        for target in targets
        for exp_target in iglob(target, recursive=recursive)
    ]
    
    if not results:
        raise DvcException(f"Glob {targets} has no matches.")
    
    return results
```

**Sources:** [dvc/utils/__init__.py:363-381]()

---

## Error Handling Utilities

Error handling utilities provide decorators and helpers for consistent error handling across DVC operations.

### error_handler Decorator

The `error_handler` decorator wraps functions to catch exceptions and invoke custom error handlers:

```python
def error_handler(func):
    def wrapper(*args, **kwargs):
        onerror = kwargs.get("onerror")
        result = {}
        
        try:
            vals = func(*args, **kwargs)
            if vals:
                result["data"] = vals
        except Exception as e:
            if onerror is not None:
                onerror(result, e, **kwargs)
        return result
    
    return wrapper
```

This pattern allows callers to provide custom error handling logic via the `onerror` parameter.

**Sources:** [dvc/utils/__init__.py:384-398]()

### errored_revisions Function

Identifies revisions with errors in experiment/revision data:

```python
def errored_revisions(rev_data: dict) -> list:
    from dvc.utils.collections import nested_contains
    
    result = []
    for revision, data in rev_data.items():
        if nested_contains(data, "error"):
            result.append(revision)
    return result
```

Uses `nested_contains` to recursively search for error keys in nested dictionaries.

**Sources:** [dvc/utils/__init__.py:401-408]()

### isatty Function

Checks if a stream is connected to a terminal:

```python
def isatty(stream: "Optional[TextIO]") -> bool:
    if stream is None:
        return False
    return stream.isatty()
```

This is used to determine whether to use colored output or progress bars.

**Sources:** [dvc/utils/__init__.py:411-414]()

---

## Constants and Configuration

### LARGE_DIR_SIZE Constant

Defines the threshold for "large directory" handling:

```python
LARGE_DIR_SIZE = 100
```

Directories with more than 100 entries may trigger special handling or warnings.

**Sources:** [dvc/utils/__init__.py:17]()

### TARGET_REGEX Pattern

The compiled regex pattern for parsing target specifications:

```python
TARGET_REGEX = re.compile(r"(?P<path>.*?)(:(?P<name>[^\\/:]*))??$")
```

Pattern breakdown:
- `(?P<path>.*?)`: Non-greedy capture of path
- `:`: Separator
- `(?P<name>[^\\/:]*)`: Name component (excludes backslash, forward slash, colon)
- `??`: Non-greedy optional modifier

**Sources:** [dvc/utils/__init__.py:18]()

---

## Utility Function Usage Patterns

### Common Integration Points

```mermaid
graph TB
    subgraph "Core DVC Operations"
        Add["dvc add"]
        Run["dvc run"]
        Import["dvc import"]
        Checkout["dvc checkout"]
    end
    
    subgraph "Utility Usage"
        HashingOps["Hashing<br/>dict_md5, dict_sha256"]
        PathOps["Path Resolution<br/>resolve_paths, relpath"]
        TargetOps["Target Parsing<br/>parse_target"]
        DisplayOps["Display<br/>colorize, boxify"]
    end
    
    subgraph "Examples"
        StageHash["Stage hashing<br/>for change detection"]
        OutputPath["Output path<br/>resolution"]
        TargetSpec["Target specification<br/>parsing"]
        ErrorMsg["Error message<br/>formatting"]
    end
    
    Add --> PathOps
    Add --> HashingOps
    Run --> PathOps
    Run --> TargetOps
    Import --> PathOps
    Checkout --> PathOps
    
    PathOps --> OutputPath
    HashingOps --> StageHash
    TargetOps --> TargetSpec
    DisplayOps --> ErrorMsg
```

**Sources:** [dvc/utils/__init__.py:1-415](), [dvc/utils/fs.py:1-84]()

### Split Helper

The `_split` helper function chunks lists into fixed-size batches:

```python
def _split(list_to_split, chunk_size):
    return [
        list_to_split[i : i + chunk_size]
        for i in range(0, len(list_to_split), chunk_size)
    ]
```

This is used for batch processing operations like pushing/pulling objects.

**Sources:** [dvc/utils/__init__.py:54-58]()

---

## Summary

The utility module provides essential cross-cutting functionality organized into several categories:

| Category | Key Functions | Purpose |
|----------|---------------|---------|
| **Hashing** | `dict_md5`, `dict_sha256`, `bytes_hash` | Content-addressable storage |
| **Paths** | `resolve_paths`, `relpath`, `path_isin` | Cross-platform path handling |
| **Environment** | `fix_env`, `is_binary`, `env2bool` | Runtime environment detection |
| **Formatting** | `colorize`, `boxify`, `format_link` | Terminal output enhancement |
| **Target Parsing** | `parse_target`, `glob_targets` | DVC target specification |
| **Error Handling** | `error_handler`, `errored_revisions` | Consistent error management |

These utilities are used extensively throughout DVC's codebase to ensure consistent behavior across different platforms and environments.

**Sources:** [dvc/utils/__init__.py:1-415](), [dvc/utils/fs.py:1-84]()

---

# Page: Background Services

# Background Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dvc/analytics.py](dvc/analytics.py)
- [dvc/daemon.py](dvc/daemon.py)
- [dvc/env.py](dvc/env.py)
- [dvc/ui/pager.py](dvc/ui/pager.py)
- [dvc/updater.py](dvc/updater.py)
- [tests/func/test_analytics.py](tests/func/test_analytics.py)
- [tests/unit/test_analytics.py](tests/unit/test_analytics.py)
- [tests/unit/test_daemon.py](tests/unit/test_daemon.py)
- [tests/unit/test_prompt.py](tests/unit/test_prompt.py)
- [tests/unit/test_updater.py](tests/unit/test_updater.py)

</details>



## Purpose and Scope

This document describes DVC's background service infrastructure, which handles asynchronous tasks that should not block the main command execution. The three primary background services are:

1. **Analytics Collection** - Telemetry data gathering and transmission
2. **Update Checking** - Periodic version update notifications
3. **Daemon Process Management** - Infrastructure for running detached background processes

These services operate independently of the main DVC workflow and are designed to be non-intrusive to user operations. For information about concurrency control within the main repository operations, see [Concurrency and Locking](#7.3).

---

## System Architecture

The background services architecture separates task collection from task execution using an inter-process communication pattern based on temporary files and daemon processes.

### Background Services Overview

```mermaid
graph TB
    subgraph "Main Process"
        CLI["CLI Command<br/>main()"]
        Analytics["analytics.py<br/>collect_and_send_report()"]
        Updater["updater.py<br/>Updater.check()"]
    end
    
    subgraph "Daemon Infrastructure"
        DaemonFunc["daemon.daemon()"]
        Daemonize["daemon.daemonize()"]
        Spawn["daemon._spawn()"]
    end
    
    subgraph "Daemon Process"
        AnalyticsSend["analytics.send()"]
        UpdaterFetch["Updater._get_latest_version()"]
    end
    
    subgraph "External Services"
        AnalyticsEndpoint["analytics.dvc.org"]
        UpdaterEndpoint["updater.dvc.org"]
    end
    
    subgraph "File System"
        TempReport["Temporary Report File<br/>/tmp/report.json"]
        UpdaterFile["Updater Cache<br/>tmp_dir/updater"]
        LockFile["updater.lock"]
    end
    
    CLI --> Analytics
    CLI --> Updater
    
    Analytics --> TempReport
    Analytics --> DaemonFunc
    
    Updater --> UpdaterFile
    Updater --> LockFile
    Updater --> DaemonFunc
    
    DaemonFunc --> Daemonize
    Daemonize --> Spawn
    
    Spawn --> AnalyticsSend
    Spawn --> UpdaterFetch
    
    AnalyticsSend --> TempReport
    AnalyticsSend --> AnalyticsEndpoint
    
    UpdaterFetch --> UpdaterFile
    UpdaterFetch --> UpdaterEndpoint
```

**Sources:** [dvc/analytics.py:15-44](), [dvc/updater.py:17-33](), [dvc/daemon.py:135-184]()

---

## Analytics System

The analytics system collects usage statistics and environmental information to help improve DVC. Data collection happens synchronously, but transmission occurs asynchronously in a daemon process to avoid blocking command execution.

### Analytics Data Flow

```mermaid
sequenceDiagram
    participant CLI as "CLI main()"
    participant CollectFunc as "collect_and_send_report()"
    participant TempFile as "Temp Report File"
    participant DaemonFunc as "daemon()"
    participant DaemonProc as "Daemon Process"
    participant SendFunc as "send()"
    participant Endpoint as "Analytics Endpoint"
    
    CLI->>CollectFunc: args, return_code
    CollectFunc->>CollectFunc: Build report dict
    CollectFunc->>TempFile: Write JSON report
    CollectFunc->>DaemonFunc: ["analytics", file_path]
    DaemonFunc->>DaemonProc: Spawn detached process
    CollectFunc-->>CLI: Return immediately
    
    DaemonProc->>SendFunc: file_path
    SendFunc->>TempFile: Read JSON report
    SendFunc->>SendFunc: Add _runtime_info()
    SendFunc->>Endpoint: POST request
    SendFunc->>TempFile: Remove file
```

**Sources:** [dvc/analytics.py:15-94]()

### Analytics Report Structure

The analytics system collects two types of information: command execution data and runtime environment data.

| Report Field | Source | Description |
|--------------|--------|-------------|
| `cmd_class` | Command args | Name of the command function executed |
| `cmd_return_code` | Execution result | Exit code of the command |
| `dvc_version` | `__version__` | Current DVC version |
| `is_binary` | `utils.is_binary()` | Whether DVC is running from binary |
| `scm_class` | `Repo.scm` | Type of SCM in use (Git, NoSCM) |
| `system_info` | `_system_info()` | OS and version details |
| `user_id` | `iterative_telemetry` | Anonymous user identifier |
| `group_id` | CI detection | CI build identifier if applicable |
| `remotes` | `Repo.config` | List of remote storage types configured |
| `git_remote_hash` | Git remote URL | Hashed Git remote path |

**Sources:** [dvc/analytics.py:155-191]()

### Analytics Configuration

Analytics can be controlled through configuration and environment variables:

```mermaid
graph LR
    Check["is_enabled()"]
    EnvTest["DVC_TEST env"]
    EnvNoAnalytics["DVC_NO_ANALYTICS env"]
    ConfigAnalytics["core.analytics config"]
    Result["Enabled/Disabled"]
    
    Check --> EnvTest
    EnvTest -->|set| Result
    EnvTest -->|not set| EnvNoAnalytics
    EnvNoAnalytics -->|set| Result
    EnvNoAnalytics -->|not set| ConfigAnalytics
    ConfigAnalytics --> Result
```

**Configuration Options:**
- **Environment Variable:** `DVC_NO_ANALYTICS` - If set to any value, disables analytics
- **Config Setting:** `core.analytics` - Boolean setting (default: `true`)
- **Test Mode:** `DVC_TEST` - Automatically disables analytics during testing

**Sources:** [dvc/analytics.py:47-62](), [dvc/env.py:1-10]()

### Key Functions

#### `collect_and_send_report(args=None, return_code=None)`

Collects command execution information and initiates asynchronous sending via daemon process.

**Process:**
1. Creates report dictionary with command class and return code (if available)
2. Writes report to temporary JSON file
3. Calls `daemon(["analytics", filepath])` to spawn background process
4. Returns immediately without blocking

**Sources:** [dvc/analytics.py:15-44]()

#### `send(path)`

Executed in the daemon process to send the analytics report.

**Process:**
1. Reads report from temporary file
2. Enriches with runtime information via `_runtime_info()`
3. POSTs to analytics endpoint (5-second timeout)
4. Removes temporary file
5. Logs errors without raising exceptions

**Sources:** [dvc/analytics.py:65-94]()

#### `_runtime_info()`

Gathers comprehensive environment and repository information:

- DVC version and binary status
- SCM type (Git/NoSCM)
- System information (OS, distribution, version)
- User and group IDs for telemetry
- Configured remote types
- Hashed Git remote path (for privacy)

**Sources:** [dvc/analytics.py:155-191]()

#### `_system_info()`

Platform-specific system information collector:

| Platform | Information Collected |
|----------|----------------------|
| Windows | Version build, major, minor, service pack |
| macOS | macOS version |
| Linux | Distribution ID, like field, version |

**Sources:** [dvc/analytics.py:193-224]()

---

## Update Checking System

The `Updater` class periodically checks for new DVC versions and notifies users when updates are available. It uses file-based caching and locking to coordinate checks across concurrent DVC processes.

### Updater Architecture

```mermaid
graph TB
    subgraph "Entry Points"
        NotifyFunc["notify_updates()"]
        CheckMethod["Updater.check()"]
    end
    
    subgraph "Checking Logic"
        CheckInternal["Updater._check()"]
        IsOutdated["_is_outdated_file()"]
        Fetch["Updater.fetch()"]
    end
    
    subgraph "Fetching Logic"
        GetLatest["Updater._get_latest_version()"]
        DaemonFetch["daemon(['updater'])"]
    end
    
    subgraph "Notification"
        NotifyMethod["Updater._notify()"]
        GetMessage["Updater._get_message()"]
    end
    
    subgraph "File System"
        UpdaterFile["tmp_dir/updater"]
        LockFile["updater.lock"]
    end
    
    subgraph "Configuration"
        IsEnabled["Updater.is_enabled()"]
        CoreConfig["core.check_update"]
    end
    
    NotifyFunc --> CheckMethod
    CheckMethod --> IsEnabled
    IsEnabled -->|enabled| CheckInternal
    CheckMethod --> LockFile
    
    CheckInternal --> UpdaterFile
    CheckInternal --> IsOutdated
    IsOutdated -->|outdated| Fetch
    IsOutdated -->|fresh| NotifyMethod
    
    Fetch -->|detach=True| DaemonFetch
    Fetch -->|detach=False| GetLatest
    
    GetLatest --> UpdaterFile
    NotifyMethod --> GetMessage
```

**Sources:** [dvc/updater.py:17-191]()

### Update Check Flow

The update checking process follows a coordinated flow with locking and caching:

```mermaid
sequenceDiagram
    participant Repo as "Repo.close()"
    participant Notify as "notify_updates()"
    participant Updater as "Updater"
    participant Lock as "Lock"
    participant File as "updater file"
    participant Daemon as "Daemon Process"
    participant Endpoint as "updater.dvc.org"
    
    Repo->>Notify: On CLI exit
    Notify->>Updater: check()
    Updater->>Updater: is_enabled()
    Updater->>Lock: Acquire
    
    alt File doesn't exist or is outdated
        Updater->>Daemon: fetch(detach=True)
        Daemon->>Endpoint: GET version info
        Daemon->>File: Write JSON
    else File exists and fresh
        Updater->>File: Read version
        alt Current < Latest
            Updater->>Notify: Display message
        end
    end
    
    Updater->>Lock: Release
```

**Sources:** [dvc/updater.py:56-88](), [dvc/updater.py:182-191]()

### Updater Class

The `Updater` class manages version checking with these key attributes:

| Attribute | Value | Description |
|-----------|-------|-------------|
| `URL` | `"https://updater.dvc.org"` | Default update endpoint |
| `UPDATER_FILE` | `"updater"` | Cache filename |
| `TIMEOUT` | `86400` (24 hours) | Cache validity period |
| `TIMEOUT_GET` | `10` seconds | HTTP request timeout |

**Sources:** [dvc/updater.py:17-33]()

### Configuration and Control

Update checking is controlled by:

1. **Environment Variables:**
   - `CI` - Disables checks in CI environments
   - `DVC_TEST` - Disables checks during testing
   - `DVC_UPDATER_ENDPOINT` - Override default endpoint

2. **Configuration:**
   - `core.check_update` - Boolean (default: `true`)

3. **Package Type:**
   - `PKG == "snap"` - Disables checks for Snap packages

**Sources:** [dvc/updater.py:56-67](), [dvc/updater.py:172-179]()

### Update Notification Messages

The notification system provides package-specific upgrade instructions:

| Package Type | Instruction |
|--------------|-------------|
| `pip` | `pip install --upgrade dvc` |
| `conda` | `conda update dvc` |
| `brew` | `brew upgrade dvc` |
| `deb` | `apt-get install --only-upgrade dvc` |
| `rpm` | `yum update dvc` |
| `choco` | `choco upgrade dvc` |
| `osxpkg`, `exe`, `binary` | Reinstall from dvc.org |
| Other | Link to GitHub releases |

**Sources:** [dvc/updater.py:147-170]()

### Thread Safety

The updater uses a file-based lock to prevent concurrent checks:

```python
self.lock = make_lock(
    self.updater_file + ".lock",
    tmp_dir=tmp_dir,
    friendly=friendly,
    hardlink_lock=hardlink_lock,
)
```

The `_with_lock()` method handles lock acquisition failures gracefully, logging but not failing if the lock cannot be acquired.

**Sources:** [dvc/updater.py:23-32](), [dvc/updater.py:42-54]()

---

## Daemon Infrastructure

The daemon system provides cross-platform infrastructure for spawning detached background processes. These processes run independently of the parent process and survive its termination.

### Daemon Process Creation

```mermaid
graph TB
    DaemonEntry["daemon(args)"]
    Daemonize["daemonize(args, executable)"]
    CheckEnv["Check DVC_DAEMON env"]
    FixEnv["fix_env()"]
    Spawn["_spawn()"]
    
    subgraph "Platform-Specific"
        CheckOS["Check os.name"]
        WinSubproc["_win_detached_subprocess()"]
        PosixSubproc["_posix_detached_subprocess()"]
        ForkProcess["_fork_process()"]
    end
    
    subgraph "Process Configuration"
        GetDVCArgs["_get_dvc_args()"]
        SetEnv["Set DVC_DAEMON=1"]
        SetPythonPath["Set PYTHONPATH"]
        LogFile["DVC_DAEMON_LOGFILE"]
    end
    
    DaemonEntry --> Daemonize
    Daemonize --> CheckEnv
    CheckEnv -->|not set| FixEnv
    CheckEnv -->|set| Return["Return early"]
    
    FixEnv --> SetEnv
    SetEnv --> SetPythonPath
    SetPythonPath --> Spawn
    
    Spawn --> CheckOS
    CheckOS -->|Windows| WinSubproc
    CheckOS -->|POSIX| PosixSubproc
    
    PosixSubproc --> ForkProcess
    ForkProcess --> ForkProcess
    
    Spawn --> LogFile
    Spawn --> GetDVCArgs
```

**Sources:** [dvc/daemon.py:1-184]()

### Platform-Specific Implementations

#### Windows: `_win_detached_subprocess()`

Creates a detached process on Windows using:
- `CREATE_NEW_PROCESS_GROUP` - New process group
- `CREATE_NO_WINDOW` - No console window
- `STARTF_USESHOWWINDOW` - Control window display

**Sources:** [dvc/daemon.py:31-56]()

#### POSIX: `_posix_detached_subprocess()`

Implements the classic double-fork technique:

```mermaid
sequenceDiagram
    participant Parent as "Parent Process"
    participant Child1 as "First Child"
    participant Child2 as "Second Child"
    participant Daemon as "Daemon Process"
    
    Parent->>Child1: fork()
    Child1->>Child1: setsid()
    Child1->>Child2: fork()
    Child2->>Daemon: subprocess.Popen()
    Child2->>Parent: Write daemon PID via pipe
    Child2->>Child2: wait() for daemon
    Child2->>Child2: os._exit()
    Child1->>Child1: os._exit()
    Parent->>Parent: Read daemon PID
    Parent->>Parent: Continue
```

**Double-Fork Process:**
1. First fork creates intermediate process
2. `setsid()` creates new session (detaches from terminal)
3. Second fork ensures process cannot reacquire terminal
4. Parent reads daemon PID via pipe
5. Both intermediate processes exit
6. Daemon continues independently

**Sources:** [dvc/daemon.py:68-117](), [dvc/daemon.py:100-117]()

### Environment Setup

The daemon system carefully manages the execution environment:

| Environment Variable | Purpose |
|---------------------|---------|
| `DVC_DAEMON` | Set to "1" to mark daemon process and prevent recursive spawning |
| `PYTHONPATH` | Set to DVC package directory for non-binary installations |
| `DVC_DAEMON_LOGFILE` | Optional file path for daemon output redirection |

**Sources:** [dvc/daemon.py:167-184](), [dvc/env.py:2-3]()

### File Descriptor Management

Daemon processes disconnect from the terminal by redirecting file descriptors:

```python
# Redirect stdin, stdout, stderr to /dev/null
fd = os.open(os.devnull, os.O_RDWR)
for fd2 in range(3):
    os.dup2(fd, fd2)
os.close(fd)
```

If `DVC_DAEMON_LOGFILE` is specified, stdout and stderr are redirected to that file instead.

**Sources:** [dvc/daemon.py:93-96](), [dvc/daemon.py:152-156]()

### Executable Resolution

The system determines the appropriate executable for daemon processes:

```python
def _get_dvc_args() -> list[str]:
    args = [sys.executable]
    if not is_binary():
        root_dir = os.path.abspath(os.path.dirname(__file__))
        main_entrypoint = os.path.join(root_dir, "__main__.py")
        args.append(main_entrypoint)
    return args
```

- **Binary Installation:** Uses `sys.executable` directly
- **Source Installation:** Uses `python __main__.py` approach

**Sources:** [dvc/daemon.py:59-65]()

---

## Integration with CLI

Background services integrate with the DVC CLI at specific lifecycle points to ensure non-blocking operation.

### CLI Integration Points

```mermaid
graph TB
    subgraph "CLI Lifecycle"
        Main["main(args)"]
        ParseArgs["parse_args()"]
        Command["command.run()"]
        Analytics["collect_and_send_report()"]
        Notify["notify_updates()"]
    end
    
    subgraph "Checks"
        IsAnalyticsEnabled["analytics.is_enabled()"]
        IsUpdaterEnabled["Updater.is_enabled()"]
    end
    
    Main --> ParseArgs
    ParseArgs --> Command
    Command -->|success or error| Analytics
    Command -->|on repo close| Notify
    
    Analytics --> IsAnalyticsEnabled
    Notify --> IsUpdaterEnabled
    
    IsAnalyticsEnabled -->|true| DaemonAnalytics["daemon(['analytics', file])"]
    IsUpdaterEnabled -->|true| DaemonUpdater["Updater.check()"]
```

**Analytics Integration:**
Analytics collection occurs after command execution, regardless of success or failure. The `collect_and_send_report()` function is called with the parsed arguments and return code.

**Updater Integration:**
The `notify_updates()` function is called when a `Repo` context manager exits. It checks for updates in the background without blocking.

**Sources:** [dvc/analytics.py:15-44](), [dvc/updater.py:182-191]()

---

## Testing and Debugging

### Environment Variables for Testing

| Variable | Effect |
|----------|--------|
| `DVC_TEST` | Disables analytics and updater |
| `DVC_NO_ANALYTICS` | Disables analytics only |
| `DVC_DAEMON` | Prevents recursive daemon spawning |
| `DVC_DAEMON_LOGFILE` | Redirects daemon output to file for debugging |

**Sources:** [dvc/env.py:1-23](), [dvc/daemon.py:171-182]()

### Testing Strategies

The test suite uses several strategies to test background services:

1. **Mocking Daemon Spawn:**
   ```python
   mock_daemon = mocker.patch("dvc.daemon._spawn")
   ```
   Prevents actual process creation during tests.

2. **Synchronous Execution:**
   ```python
   updater.fetch(detach=False)
   ```
   Runs operations synchronously for deterministic testing.

3. **Mock Endpoints:**
   Environment variables override endpoints to prevent external calls:
   - `DVC_ANALYTICS_ENDPOINT`
   - `DVC_UPDATER_ENDPOINT`

**Sources:** [tests/unit/test_analytics.py:24-42](), [tests/unit/test_updater.py:37-53](), [tests/unit/test_daemon.py:7-28]()

### Logging

All background services use structured logging:

```python
logger = logger.getChild(__name__)
```

Log levels:
- `DEBUG` - Configuration and lifecycle events
- `TRACE` - Detailed execution flow and payloads
- `ERROR` - Network failures and exceptions

**Sources:** [dvc/analytics.py:5-12](), [dvc/updater.py:9-14](), [dvc/daemon.py:12-21]()

---

## Error Handling and Resilience

Background services are designed to fail gracefully without impacting the main DVC workflow.

### Failure Handling Patterns

| Service | Error Scenario | Handling |
|---------|---------------|----------|
| Analytics | Network failure | Log error, delete report file, continue |
| Analytics | Malformed report | Log error, continue |
| Updater | Network failure | Log error, keep cache file |
| Updater | Corrupted cache | Trigger new fetch |
| Updater | Lock acquisition failure | Skip check, log debug message |
| Daemon | Fork failure | Log exception, exit child process |

**Analytics Error Handling:**
```python
try:
    requests.post(url, json=report, headers=headers, timeout=5)
except RequestException as e:
    logger.trace("", exc_info=True)
    logger.debug("failed to send analytics report %s", str(e))
```

**Updater Error Handling:**
```python
except RequestException as exc:
    logger.trace("", exc_info=True)
    logger.debug("Failed to retrieve latest version: %s", exc)
    return
```

Both systems log errors at debug/trace level and continue operation, ensuring they never interrupt the user's workflow.

**Sources:** [dvc/analytics.py:87-94](), [dvc/updater.py:106-112](), [dvc/daemon.py:78-90]()

---

# Page: Concurrency and Locking

# Concurrency and Locking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [dvc/dependency/repo.py](dvc/dependency/repo.py)
- [dvc/exceptions.py](dvc/exceptions.py)
- [dvc/output.py](dvc/output.py)
- [dvc/repo/__init__.py](dvc/repo/__init__.py)
- [dvc/repo/get.py](dvc/repo/get.py)
- [dvc/repo/index.py](dvc/repo/index.py)
- [dvc/stage/__init__.py](dvc/stage/__init__.py)
- [pyproject.toml](pyproject.toml)
- [tests/func/test_external_repo.py](tests/func/test_external_repo.py)
- [tests/func/test_get.py](tests/func/test_get.py)
- [tests/func/test_import.py](tests/func/test_import.py)
- [tests/func/test_repo_index.py](tests/func/test_repo_index.py)

</details>



## Purpose and Scope

This document describes DVC's concurrency control mechanisms that ensure safe concurrent access to repository resources. The locking system prevents race conditions and maintains data consistency when multiple operations access or modify the repository state.

This page covers:
- Repository-wide locking with the `@locked` decorator
- Reentrant locking for nested operations
- Cache invalidation and the `_reset()` mechanism
- Lock implementations for different filesystem types
- Read-write locking for stage operations

For information about the repository state tracking system, see [State Tracking](#3.4). For data cache management, see [Cache and Object Database](#3.2).

## Repository-Wide Locking

### The Lock Acquisition Pattern

DVC uses a repository-wide lock to serialize operations that modify repository state. The primary mechanism is the `@locked` decorator, which wraps repository methods to ensure they execute with exclusive access.

```mermaid
stateDiagram-v2
    [*] --> Unlocked
    Unlocked --> Acquiring: "Operation starts"
    Acquiring --> Locked: "lock.acquire()"
    
    state Locked {
        [*] --> Reset1
        Reset1: "Call _reset()"
        Reset1 --> ClearCache
        ClearCache: "Invalidate cached properties"
        ClearCache --> Execute
        Execute: "Perform operation"
        Execute --> Reset2
        Reset2: "Call _reset()"
        Reset2 --> Release
        Release: "lock.release()"
    }
    
    Locked --> Unlocked: "Operation complete"
    Unlocked --> [*]
```

**Diagram: Lock Acquisition and Release Cycle**

Sources: [dvc/repo/__init__.py:37-53]()

### Lock Decorator Implementation

The `@locked` decorator provides a simple interface for operations that need exclusive repository access:

```python
@locked
def some_operation(repo, *args, **kwargs):
    # Operation executes with lock held
    # _reset() called before and after
    pass
```

The decorator delegates to the `lock_repo()` context manager, which manages the lock lifecycle and cache invalidation.

Sources: [dvc/repo/__init__.py:55-61]()

### Lock Context Manager

The `lock_repo()` context manager implements the core locking logic:

| Component | Description |
|-----------|-------------|
| **Lock Depth Tracking** | Maintains `repo._lock_depth` counter for reentrant locking |
| **Conditional Acquisition** | Only acquires lock if depth is 0 (not already held) |
| **Cache Invalidation** | Calls `_reset()` before and after the operation |
| **Lock Release** | Restores depth counter on exit |

```mermaid
graph TB
    Start["lock_repo(repo)"]
    CheckDepth{"depth > 0?"}
    IncrDepth["depth += 1"]
    AcquireLock["repo.lock.acquire()"]
    Reset1["repo._reset()"]
    Yield["yield (execute operation)"]
    Reset2["repo._reset()"]
    ReleaseLock["repo.lock.release()"]
    RestoreDepth["depth = original"]
    End["return"]
    
    Start --> CheckDepth
    CheckDepth -->|"Yes (nested)"| IncrDepth
    CheckDepth -->|"No (first)"| AcquireLock
    IncrDepth --> Yield
    AcquireLock --> Reset1
    Reset1 --> Yield
    Yield --> CheckDepth2{"depth was 0?"}
    CheckDepth2 -->|"Yes"| Reset2
    CheckDepth2 -->|"No"| RestoreDepth
    Reset2 --> ReleaseLock
    ReleaseLock --> RestoreDepth
    RestoreDepth --> End
```

**Diagram: Lock Context Manager Flow**

Sources: [dvc/repo/__init__.py:37-53]()

## Lock Implementation Types

DVC uses different lock implementations based on the filesystem type and repository configuration. The lock instance is created during `Repo` initialization.

### Lock Type Selection

```mermaid
graph TD
    Init["Repo.__init__"]
    CheckFS{"fs type?"}
    GitFS["GitFileSystem?"]
    NoDvcDir{"dvc_dir exists?"}
    LocalFS["LocalFileSystem?"]
    
    UseLockNoop["lock = LockNoop()"]
    MakeLock["lock = make_lock()"]
    
    Init --> CheckFS
    CheckFS --> GitFS
    CheckFS --> LocalFS
    CheckFS --> NoDvcDir
    
    GitFS --> UseLockNoop
    NoDvcDir -->|"No"| UseLockNoop
    LocalFS --> MakeLock
    NoDvcDir -->|"Yes"| CheckFS
```

**Diagram: Lock Type Selection During Initialization**

| Filesystem Type | Lock Type | Description |
|----------------|-----------|-------------|
| **LocalFileSystem** | `make_lock()` | File-based lock with configurable type (hardlink, etc.) |
| **GitFileSystem** | `LockNoop()` | No-op lock for read-only Git filesystems |
| **No dvc_dir** | `LockNoop()` | No-op lock for uninitialized repositories |

Sources: [dvc/repo/__init__.py:193-221]()

### Lock Configuration

For local filesystem repositories, the lock can be configured via the `core.hardlink_lock` configuration option:

```python
# In .dvc/config
[core]
    hardlink_lock = true
```

The lock is created with these parameters:
- **Path**: `{tmp_dir}/lock` 
- **tmp_dir**: Repository's temporary directory
- **hardlink_lock**: Whether to use hardlink-based locking
- **friendly**: Human-readable lock names
- **wait**: Whether to wait for lock (`_wait_for_lock` parameter)

Sources: [dvc/repo/__init__.py:205-211]()

## Reentrant Locking

DVC supports reentrant locking, allowing a thread that already holds the lock to acquire it again without deadlocking. This is essential for operations that call other locked operations.

### Lock Depth Counter

The `_lock_depth` counter tracks the nesting level of lock acquisitions:

```mermaid
sequenceDiagram
    participant Op1 as "Operation 1 (@locked)"
    participant LockMgr as "lock_repo()"
    participant Op2 as "Operation 2 (@locked)"
    
    Op1->>LockMgr: Enter (depth=0)
    LockMgr->>LockMgr: depth = 1
    LockMgr->>LockMgr: Acquire lock
    LockMgr->>LockMgr: _reset()
    LockMgr->>Op1: Proceed
    
    Op1->>Op2: Call nested operation
    Op2->>LockMgr: Enter (depth=1)
    LockMgr->>LockMgr: depth = 2
    Note over LockMgr: Skip lock acquisition<br/>(already held)
    LockMgr->>Op2: Proceed
    
    Op2->>LockMgr: Exit
    LockMgr->>LockMgr: depth = 1
    
    Op1->>LockMgr: Exit
    LockMgr->>LockMgr: _reset()
    LockMgr->>LockMgr: Release lock
    LockMgr->>LockMgr: depth = 0
```

**Diagram: Reentrant Lock Acquisition Sequence**

The algorithm:
1. Save current depth value
2. Increment depth counter
3. If depth was 0, acquire lock and call `_reset()`
4. Execute operation
5. If depth was 0, call `_reset()` and release lock
6. Restore depth to saved value

Sources: [dvc/repo/__init__.py:37-53]()

### Initialization

The lock depth counter is initialized in the `Repo` constructor:

| Attribute | Initial Value | Purpose |
|-----------|---------------|---------|
| `_lock_depth` | `0` | Tracks lock acquisition nesting level |

Sources: [dvc/repo/__init__.py:238]()

## Cache Invalidation with _reset()

The `_reset()` method is called before and after locked operations to invalidate cached properties. This ensures that operations see fresh state and that external changes are visible after the lock is released.

### Reset Timing

```mermaid
graph LR
    subgraph "Lock Acquisition"
        Acquire["lock.acquire()"]
        Reset1["_reset()"]
        Acquire --> Reset1
    end
    
    subgraph "Operation Execution"
        Execute["Execute operation"]
        Reset1 --> Execute
    end
    
    subgraph "Lock Release"
        Reset2["_reset()"]
        Release["lock.release()"]
        Execute --> Reset2
        Reset2 --> Release
    end
```

**Diagram: Reset Timing in Lock Lifecycle**

Sources: [dvc/repo/__init__.py:37-53]()

### Properties Cleared

The `_reset()` method invalidates multiple cached properties to ensure consistency:

```python
def _reset(self):
    self.scm._reset()
    self.datasets._reset()
    self.state.close()
    
    if "dvcfs" in self.__dict__:
        self.dvcfs.close()
    
    # Clear cached properties
    self.__dict__.pop("index", None)
    self.__dict__.pop("dvcignore", None)
    self.__dict__.pop("dvcfs", None)
    self.__dict__.pop("datafs", None)
    self.__dict__.pop("config", None)
```

| Cleared Property | Type | Reason for Invalidation |
|-----------------|------|-------------------------|
| `index` | `@cached_property` | Stage and output collection may change |
| `dvcignore` | `@cached_property` | Ignore patterns may be modified |
| `dvcfs` | `@cached_property` | Filesystem view may be stale |
| `datafs` | `@cached_property` | Data index may be modified |
| `config` | `@cached_property` | Configuration may be updated |

The method also closes resources (state database, filesystems) to ensure clean state.

Sources: [dvc/repo/__init__.py:664-675]()

### Why Reset Before and After?

| Reset Point | Purpose |
|-------------|---------|
| **Before operation** | Ensures operation sees current state, not stale cached values |
| **After operation** | Prepares for potential external changes by other processes |

This pattern is critical for correctness when multiple processes may access the repository.

## Read-Write Locking for Stages

In addition to repository-wide locking, DVC implements read-write locking for fine-grained access control to stage attributes like dependencies and outputs.

### The @rwlocked Decorator

The `@rwlocked` decorator from `dvc.stage.decorators` provides attribute-level locking:

```python
@rwlocked(read=["deps"])
def _changed_deps(self, ...):
    # Read-only access to self.deps
    for dep in self.deps:
        # ...
```

```python
@rwlocked(write=["outs"])
def remove_outs(self, ...):
    # Write access to self.outs
    for out in self.outs:
        # ...
```

Sources: [dvc/stage/__init__.py:18](), [dvc/stage/__init__.py:312](), [dvc/stage/__init__.py:337]()

### Access Patterns

```mermaid
graph TB
    subgraph "Read Operations"
        ChangedDeps["@rwlocked(read=['deps'])<br/>_changed_deps()"]
        ChangedOuts["@rwlocked(read=['outs'])<br/>changed_outs()"]
        Changed["@rwlocked(read=['deps','outs'])<br/>changed()"]
    end
    
    subgraph "Write Operations"
        RemoveOuts["@rwlocked(write=['outs'])<br/>remove_outs()"]
        Commit["@rwlocked(write=['outs'])<br/>commit()"]
        AddOuts["@rwlocked(write=['outs'])<br/>add_outs()"]
        Run["@rwlocked(read=['deps','outs'])<br/>run()"]
    end
    
    subgraph "Protected Attributes"
        Deps["self.deps"]
        Outs["self.outs"]
    end
    
    ChangedDeps -.->|"read"| Deps
    ChangedOuts -.->|"read"| Outs
    Changed -.->|"read"| Deps
    Changed -.->|"read"| Outs
    
    RemoveOuts -.->|"write"| Outs
    Commit -.->|"write"| Outs
    AddOuts -.->|"write"| Outs
    Run -.->|"read"| Deps
    Run -.->|"read"| Outs
```

**Diagram: Read-Write Access Patterns in Stage Operations**

Sources: [dvc/stage/__init__.py:312-336](), [dvc/stage/__init__.py:337-352](), [dvc/stage/__init__.py:360-373](), [dvc/stage/__init__.py:375-384](), [dvc/stage/__init__.py:547-561](), [dvc/stage/__init__.py:563-583](), [dvc/stage/__init__.py:585-623]()

### Common Lock Patterns

| Pattern | Decorator | Use Case |
|---------|-----------|----------|
| `@rwlocked(read=["deps"])` | Read-only deps | Checking if dependencies changed |
| `@rwlocked(read=["outs"])` | Read-only outs | Checking if outputs changed |
| `@rwlocked(read=["deps", "outs"])` | Read both | Checking overall stage status |
| `@rwlocked(write=["outs"])` | Write outs | Modifying, removing, or committing outputs |

The read-write locking allows multiple readers or a single writer, preventing concurrent modification issues while allowing parallelism for read operations.

## Lock Dependencies

DVC's locking implementation depends on external libraries:

| Library | Purpose | Configuration |
|---------|---------|---------------|
| `flufl.lock` | Lock file management | Version: `>=8.1.0,<9` |
| `zc.lockfile` | Alternative lock implementation | Version: `>=1.2.1` |

Sources: [pyproject.toml:51](), [pyproject.toml:78]()

## Summary

DVC's concurrency control system ensures safe repository operations through:

1. **Repository-wide locking** via the `@locked` decorator that serializes operations
2. **Reentrant locking** using a depth counter to support nested operations
3. **Cache invalidation** with `_reset()` before and after operations to maintain consistency
4. **Filesystem-appropriate locks** with `LockNoop` for read-only systems and file locks for local repositories
5. **Fine-grained read-write locking** on stage attributes for parallel read access

This multi-layered approach balances consistency, performance, and flexibility across different deployment scenarios.

---

# Page: Package Structure and Entry Points

# Package Structure and Entry Points

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [dvc/__init__.py](dvc/__init__.py)
- [dvc/output.py](dvc/output.py)
- [dvc/repo/index.py](dvc/repo/index.py)
- [dvc/stage/__init__.py](dvc/stage/__init__.py)
- [dvc/version.py](dvc/version.py)
- [pyproject.toml](pyproject.toml)
- [tests/func/test_repo_index.py](tests/func/test_repo_index.py)

</details>



This document describes the DVC package structure, initialization process, and external integration points. It covers how the package is built, how it exposes functionality through entry points, and how it integrates with external tools.

For information about CLI command implementation, see [CLI Commands](#8.2). For repository initialization and lifecycle management, see [Repository Management](#2.1).

---

## Package Configuration and Build System

DVC uses a modern Python packaging approach with `pyproject.toml` as the central configuration file.

### Build System Configuration

The build system is configured using `setuptools` with dynamic versioning through `setuptools_scm`:

| Configuration Aspect | Value | Purpose |
|---------------------|-------|---------|
| Build backend | `setuptools.build_meta` | PEP 517 compliant build system |
| Build requirements | `setuptools>=77`, `setuptools_scm[toml]>=8` | Build-time dependencies |
| Package name | `dvc` | PyPI package identifier |
| Python requirement | `>=3.9` | Minimum Python version |
| Version source | Dynamic via `setuptools_scm` | Git-based versioning |

The version is automatically generated from Git tags and written to `dvc/_version.py`:

```mermaid
graph LR
    GitTags["Git Tags<br/>(e.g., 3.0.0)"]
    SetuptoolsSCM["setuptools_scm"]
    VersionFile["dvc/_version.py"]
    VersionModule["dvc.version module"]
    
    GitTags --> SetuptoolsSCM
    SetuptoolsSCM --> VersionFile
    VersionFile --> VersionModule
    
    VersionModule --> __version__["__version__ string"]
    VersionModule --> version_tuple["version_tuple"]
```

**Sources:** [pyproject.toml:1-160](), [dvc/version.py:1-7]()

---

## Package Initialization Flow

When DVC is imported, the package initialization follows a specific sequence:

```mermaid
sequenceDiagram
    participant User as "Python Runtime"
    participant Init as "dvc/__init__.py"
    participant Logger as "dvc.logger"
    participant Version as "dvc.version"
    participant Build as "dvc.build"
    
    User->>Init: import dvc
    Init->>Logger: import dvc.logger
    Init->>Build: from dvc.build import PKG
    Init->>Version: from dvc.version import __version__, version_tuple
    Init->>Logger: dvc.logger.setup()
    Note over Logger: Configure logging infrastructure
    Init-->>User: Package ready
```

The initialization module [dvc/__init__.py:1-12]() performs three key operations:

1. **Imports dvc.logger** - Sets up the logging infrastructure
2. **Imports package metadata** - Makes `PKG`, `__version__`, and `version_tuple` available
3. **Calls `dvc.logger.setup()`** - Configures the logging system for the entire package

**Sources:** [dvc/__init__.py:1-12]()

---

## Entry Points Architecture

DVC registers multiple entry points to integrate with external systems and tools. These are declared in `pyproject.toml` under `[project.entry-points]` and `[project.scripts]`.

```mermaid
graph TB
    subgraph "External Integrations"
        CLI["Command Line<br/>$ dvc ..."]
        FSSpec["fsspec library<br/>fs = fsspec.filesystem('dvc')"]
        UPath["universal_pathlib<br/>DVCPath('dvc://...')"]
        PyInstaller["PyInstaller<br/>Packaging"]
    end
    
    subgraph "Entry Point Registration"
        CLIEntry["[project.scripts]<br/>dvc = dvc.cli:main"]
        FSSpecEntry["[fsspec.specs]<br/>dvc = dvc.api:DVCFileSystem"]
        UPathEntry["[universal_pathlib]<br/>dvc = dvc.fs.dvc_path:DVCPath"]
        PyIEntry["[pyinstaller40]<br/>hook-dirs, tests"]
    end
    
    subgraph "DVC Implementation"
        CLIMain["dvc.cli:main()"]
        DVCFileSystem["dvc.api.DVCFileSystem"]
        DVCPath["dvc.fs.dvc_path.DVCPath"]
        PyIHooks["dvc.__pyinstaller"]
    end
    
    CLI --> CLIEntry --> CLIMain
    FSSpec --> FSSpecEntry --> DVCFileSystem
    UPath --> UPathEntry --> DVCPath
    PyInstaller --> PyIEntry --> PyIHooks
```

**Sources:** [pyproject.toml:136-152]()

### Console Script Entry Point

The primary user-facing entry point is the `dvc` command-line tool:

```toml
[project.scripts]
dvc = "dvc.cli:main"
```

This creates an executable `dvc` command that invokes the `main()` function in the `dvc.cli` module.

**Sources:** [pyproject.toml:136-137]()

### fsspec Integration

DVC registers itself as a filesystem protocol with `fsspec`, enabling uniform filesystem access:

```toml
[project.entry-points."fsspec.specs"]
dvc = "dvc.api:DVCFileSystem"
```

This allows users and tools to access DVC-tracked data using fsspec's uniform API:
```python
import fsspec
fs = fsspec.filesystem('dvc')
```

**Sources:** [pyproject.toml:139-140]()

### universal_pathlib Integration

DVC provides `pathlib`-style access through universal_pathlib:

```toml
[project.entry-points."universal_pathlib.implementations"]
dvc = "dvc.fs.dvc_path:DVCPath"
"dvc+http" = "dvc.fs.dvc_path:DVCPath"
"dvc+https" = "dvc.fs.dvc_path:DVCPath"
"dvc+ssh" = "dvc.fs.dvc_path:DVCPath"
```

This enables path-like operations on DVC URLs:
```python
from upath import UPath
path = UPath("dvc://repo/path/to/data")
```

Multiple URL schemes are supported for chained protocols (e.g., `dvc+https://...`).

**Sources:** [pyproject.toml:142-148]()

### PyInstaller Hooks

DVC provides hooks for PyInstaller to properly package the application:

```toml
[project.entry-points."pyinstaller40"]
hook-dirs = "dvc.__pyinstaller:get_hook_dirs"
tests = "dvc.__pyinstaller:get_PyInstaller_tests"
```

These hooks ensure that DVC can be bundled into standalone executables with all necessary dependencies and data files.

**Sources:** [pyproject.toml:150-152]()

---

## Version Resolution

Version information is resolved dynamically at build time from Git tags:

```mermaid
flowchart TD
    Build["Package Build"]
    SCM["setuptools_scm"]
    GitInfo["Git Repository Info"]
    VersionFile["dvc/_version.py<br/>(generated)"]
    VersionModule["dvc.version module"]
    
    Build --> SCM
    SCM --> GitInfo
    GitInfo --> VersionFile
    
    VersionFile --> VersionModule
    
    VersionModule --> CheckImport{"_version module<br/>importable?"}
    CheckImport -->|Yes| UseGenerated["Use generated version"]
    CheckImport -->|No| UseFallback["Use UNKNOWN fallback"]
    
    UseGenerated --> Exports["__version__<br/>version_tuple"]
    UseFallback --> Exports
```

The version resolution logic in [dvc/version.py:1-7]() implements a fallback mechanism:

```python
try:
    from ._version import version as __version__
    from ._version import version_tuple
except ImportError:
    __version__ = "UNKNOWN"
    version_tuple = (0, 0, __version__)
```

This ensures DVC can be imported even if the version file hasn't been generated (e.g., during development from source).

**Sources:** [dvc/version.py:1-7](), [pyproject.toml:158-159]()

---

## Dependency Management

DVC uses a layered dependency structure with core dependencies and optional feature groups.

### Core Dependencies

The package requires a substantial set of core dependencies defined in [pyproject.toml:36-79](). Key dependency categories include:

| Category | Key Dependencies | Purpose |
|----------|-----------------|---------|
| Data Management | `dvc-data`, `dvc-objects`, `dvc-http` | Content-addressed storage and data operations |
| Task Execution | `celery`, `kombu`, `dvc-task` | Background task processing and queuing |
| Configuration | `configobj`, `omegaconf`, `hydra-core` | Multi-level configuration management |
| Graph/Pipeline | `networkx`, `grandalf`, `pydot` | DAG representation and visualization |
| Remote Storage | `fsspec`, plugin packages | Filesystem abstraction |
| UI/Reporting | `rich`, `tqdm`, `tabulate` | Terminal output and progress reporting |
| Git Integration | `dulwich`, `scmrepo` | Git operations |
| Studio Integration | `dvc-studio-client`, `dvc-render` | DVC Studio connectivity and rendering |

### Optional Dependencies

Optional dependencies are organized into feature groups:

```mermaid
graph TB
    Base["dvc[base]"]
    
    Base --> S3["dvc[s3]<br/>AWS S3 support"]
    Base --> GS["dvc[gs]<br/>Google Cloud Storage"]
    Base --> Azure["dvc[azure]<br/>Azure Blob Storage"]
    Base --> SSH["dvc[ssh]<br/>SSH remote storage"]
    Base --> HDFS["dvc[hdfs]<br/>Hadoop HDFS"]
    Base --> WebDAV["dvc[webdav]<br/>WebDAV support"]
    Base --> GDrive["dvc[gdrive]<br/>Google Drive"]
    Base --> OSS["dvc[oss]<br/>Alibaba OSS"]
    
    All["dvc[all]"]
    All --> S3
    All --> GS
    All --> Azure
    All --> SSH
    All --> HDFS
    All --> WebDAV
    All --> GDrive
    All --> OSS
    
    Dev["dvc[dev]"]
    Dev --> All
    Dev --> Lint["Linting tools"]
    Dev --> Tests["Test dependencies"]
```

Each remote storage backend is packaged as a separate optional dependency (e.g., `dvc-s3`, `dvc-azure`) to minimize installation size for users who don't need all backends.

**Sources:** [pyproject.toml:81-129]()

---

## Package Structure

The DVC package follows a standard Python package layout:

```mermaid
graph TB
    Root["dvc/<br/>(package root)"]
    
    Root --> Init["__init__.py<br/>(initialization)"]
    Root --> Version["version.py<br/>(version access)"]
    Root --> Build["build.py<br/>(build metadata)"]
    Root --> Logger["logger.py<br/>(logging setup)"]
    
    Root --> CLI["cli/<br/>(command-line interface)"]
    Root --> Repo["repo/<br/>(repository operations)"]
    Root --> Commands["commands/<br/>(command implementations)"]
    Root --> FS["fs/<br/>(filesystem abstraction)"]
    Root --> API["api/<br/>(public API)"]
    Root --> Utils["utils/<br/>(utility functions)"]
    Root --> Stage["stage/<br/>(stage definitions)"]
    Root --> Cache["cachemgr.py<br/>(cache management)"]
    Root --> Output["output.py<br/>(output handling)"]
    Root --> Dependency["dependency/<br/>(dependency tracking)"]
    
    Root --> PyInstaller["__pyinstaller/<br/>(packaging hooks)"]
    Root --> Testing["testing/<br/>(test utilities)"]
    
    Root --> VersionGen["_version.py<br/>(generated at build)"]
    
    style VersionGen stroke-dasharray: 5 5
```

The package excludes tests from distribution via [pyproject.toml:154-156]():
```toml
[tool.setuptools.packages.find]
exclude = ["tests", "tests.*"]
namespaces = false
```

**Sources:** [pyproject.toml:154-156](), [dvc/__init__.py:1-12](), [.gitignore:46]()

---

## Git Integration and Pre-commit Hooks

DVC integrates with Git through pre-commit hooks for automatic data and pipeline tracking.

### Pre-commit Hook Configuration

DVC provides Git hooks through the `.pre-commit-config.yaml` file:

```mermaid
graph LR
    GitOp["Git Operation"]
    
    GitOp --> PreCommit["pre-commit hook"]
    GitOp --> PrePush["pre-push hook"]
    GitOp --> PostCheckout["post-checkout hook"]
    
    PreCommit --> DVCPreCommit["dvc git-hook pre-commit"]
    PrePush --> DVCPrePush["dvc git-hook pre-push"]
    PostCheckout --> DVCPostCheckout["dvc git-hook post-checkout"]
    
    DVCPreCommit --> StatusCheck["Check for uncommitted<br/>pipeline/data changes"]
    DVCPrePush --> DataSync["Ensure data is pushed<br/>to remote storage"]
    DVCPostCheckout --> Checkout["Checkout correct<br/>data version"]
```

The hook configuration in [.pre-commit-config.yaml:44-78]() defines three DVC-specific hooks:

1. **pre-commit** (`dvc git-hook pre-commit`): Runs before `git commit` to ensure DVC files are tracked
2. **pre-push** (`dvc git-hook pre-push`): Runs before `git push` to verify data availability
3. **post-checkout** (`dvc git-hook post-checkout`): Runs after `git checkout` to sync data

All hooks use `require_serial: true` to prevent concurrent execution, which could cause conflicts.

**Sources:** [.pre-commit-config.yaml:44-78]()

---

## Build and Release Configuration

### Coverage Configuration

Test coverage is configured to track both the main package and test code:

| Configuration | Value |
|---------------|-------|
| Branch coverage | Enabled |
| Source paths | `["dvc", "tests"]` |
| Excluded patterns | Type checking blocks, main guards, abstract methods |

**Sources:** [pyproject.toml:187-204]()

### Type Checking Configuration

MyPy is configured for strict type checking across the DVC package:

| Setting | Value | Purpose |
|---------|-------|---------|
| `check_untyped_defs` | `true` | Check function bodies without type annotations |
| `strict_equality` | `true` | Enforce strict equality checks |
| `warn_unreachable` | `true` | Warn about unreachable code |
| Target files | `["dvc"]` | Only check main package, not tests |

**Sources:** [pyproject.toml:206-220]()

### Test Configuration

Pytest is configured with specific test markers and filters:

```toml
[tool.pytest.ini_options]
markers = [
    "needs_internet: Might need network access for the tests",
    "studio: Tests verifying contract between DVC and Studio",
    "vscode: Tests verifying contract between DVC and VSCode plugin",
]
```

These markers help categorize tests based on their external dependencies and integration requirements.

**Sources:** [pyproject.toml:161-185]()

---

## Entry Point Usage Examples

### Command-Line Entry Point

When installed via pip, the `dvc` command becomes available:

```bash
# Directly invokes dvc.cli:main()
$ dvc add data.csv
$ dvc repro
$ dvc push
```

### fsspec Integration Example

External tools can access DVC-tracked data through fsspec:

```python
import fsspec

# Access DVC filesystem
fs = fsspec.filesystem('dvc', rev='main')

# Read DVC-tracked file
with fs.open('data/train.csv', 'r') as f:
    data = f.read()
```

### universal_pathlib Integration Example

Path-like operations on DVC URLs:

```python
from upath import UPath

# Create DVC path
path = UPath('dvc://myrepo/path/to/data.csv')

# Path operations work seamlessly
if path.exists():
    content = path.read_text()
```

**Sources:** [pyproject.toml:139-148]()

---

## Summary

The DVC package structure provides:

1. **Modular build system** using modern Python packaging standards
2. **Multiple integration points** through entry points (CLI, fsspec, universal_pathlib, PyInstaller)
3. **Dynamic versioning** from Git tags
4. **Flexible dependencies** with optional remote storage backends
5. **Git integration** through pre-commit hooks
6. **Comprehensive testing and type checking** configuration

This architecture allows DVC to integrate seamlessly with the Python ecosystem while maintaining modularity and extensibility for different storage backends and use cases.

**Sources:** [pyproject.toml:1-317](), [dvc/__init__.py:1-12](), [dvc/version.py:1-7](), [.pre-commit-config.yaml:1-79]()

---

# Page: Package Initialization

# Package Initialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [dvc/__init__.py](dvc/__init__.py)
- [dvc/version.py](dvc/version.py)

</details>



## Purpose and Scope

This document describes how the DVC package initializes when imported, covering version resolution, logging setup, and build metadata loading. This initialization process occurs before any DVC commands or API calls are executed.

For information about CLI entry points and fsspec integration, see [Entry Points and Integrations](#8.2). For information about the Repo class initialization, see [Repository Management](#2.1).

## Package Initialization Flow

When Python imports the `dvc` package, the `dvc/__init__.py` module executes automatically, performing a series of initialization steps in a specific order.

### Initialization Sequence

```mermaid
graph TB
    Import["import dvc"]
    ImportLogger["import dvc.logger"]
    ImportBuild["from dvc.build import PKG"]
    ImportVersion["from dvc.version import __version__, version_tuple"]
    LoggerSetup["dvc.logger.setup()"]
    VersionImport["dvc.version module execution"]
    TryVersion["Try: from ._version import version"]
    VersionSuccess["Success: __version__ = version<br/>version_tuple = tuple"]
    VersionFail["Except ImportError:<br/>__version__ = 'UNKNOWN'<br/>version_tuple = (0, 0, 'UNKNOWN')"]
    Complete["DVC Package Ready"]
    
    Import --> ImportLogger
    ImportLogger --> ImportBuild
    ImportBuild --> ImportVersion
    ImportVersion --> VersionImport
    VersionImport --> TryVersion
    TryVersion -->|"_version.py exists"| VersionSuccess
    TryVersion -->|"_version.py missing"| VersionFail
    VersionSuccess --> LoggerSetup
    VersionFail --> LoggerSetup
    LoggerSetup --> Complete
    
    style Import fill:#e1f5ff
    style Complete fill:#e1ffe1
```

**Initialization Sequence Diagram**

The initialization follows a strict order defined in [dvc/__init__.py:1-11]():

1. The `dvc.logger` module is imported
2. The `PKG` build metadata object is imported from `dvc.build`
3. Version information (`__version__` and `version_tuple`) is imported from `dvc.version`
4. The logger is configured with `dvc.logger.setup()`

Sources: [dvc/__init__.py:1-11]()

## Version Resolution System

DVC uses a two-tier version resolution system to handle both installed and development environments.

### Version Import Mechanism

```mermaid
graph LR
    subgraph "dvc.version Module"
        TryBlock["try block"]
        ImportVersion["from ._version import version"]
        ImportTuple["from ._version import version_tuple"]
        Success["__version__ = version<br/>version_tuple = tuple"]
    end
    
    subgraph "Fallback Mechanism"
        ExceptBlock["except ImportError"]
        FallbackVersion["__version__ = 'UNKNOWN'"]
        FallbackTuple["version_tuple = (0, 0, 'UNKNOWN')"]
    end
    
    subgraph "Generated File"
        VersionPy["dvc/_version.py"]
        GeneratedBy["Created by setuptools_scm<br/>during build/install"]
    end
    
    TryBlock --> ImportVersion
    ImportVersion --> ImportTuple
    ImportTuple --> Success
    ImportVersion -.->|"File not found"| ExceptBlock
    ExceptBlock --> FallbackVersion
    FallbackVersion --> FallbackTuple
    
    ImportVersion -.->|"reads from"| VersionPy
    GeneratedBy --> VersionPy
    
    style Success fill:#e1ffe1
    style FallbackVersion fill:#ffe1e1
```

**Version Resolution Flow**

The version resolution logic in [dvc/version.py:1-6]() attempts to import from `dvc/_version.py`, which is a generated file created during the build or installation process. The module uses a try-except pattern:

| Scenario | `__version__` Value | `version_tuple` Value | Description |
|----------|-------------------|---------------------|-------------|
| Installed Package | Actual version (e.g., "2.45.1") | Parsed tuple (e.g., (2, 45, 1)) | Normal production use |
| Development Environment | "UNKNOWN" | (0, 0, "UNKNOWN") | When running from source without build |

### Version Module Structure

The [dvc/version.py:1-7]() module exports two primary symbols:

- **`__version__`**: String representation of the DVC version
- **`version_tuple`**: Tuple representation for programmatic version comparison

These symbols are re-exported from [dvc/__init__.py:9]() to make them available at the package level (`dvc.__version__`).

Sources: [dvc/version.py:1-7](), [dvc/__init__.py:9]()

## Logging Configuration

The DVC package configures logging immediately after importing version information through the `dvc.logger.setup()` call.

```mermaid
graph TB
    InitPy["dvc/__init__.py"]
    ImportLogger["import dvc.logger<br/>(line 7)"]
    LoggerModule["dvc.logger module"]
    SetupCall["dvc.logger.setup()<br/>(line 11)"]
    ConfigureLogging["Configure Python logging:<br/>- Set log levels<br/>- Configure handlers<br/>- Set formatters"]
    Ready["Logging Ready"]
    
    InitPy --> ImportLogger
    ImportLogger --> LoggerModule
    LoggerModule --> SetupCall
    SetupCall --> ConfigureLogging
    ConfigureLogging --> Ready
    
    style SetupCall fill:#e1f5ff
```

**Logging Setup Sequence**

The logger setup occurs at [dvc/__init__.py:11]() and configures the Python logging infrastructure before any DVC operations execute. This ensures that all subsequent imports and operations can properly log messages.

Sources: [dvc/__init__.py:7](), [dvc/__init__.py:11]()

## Build Metadata

DVC imports build-time metadata through the `PKG` object from `dvc.build`.

```mermaid
graph LR
    BuildModule["dvc.build module"]
    PKGObject["PKG object"]
    InitModule["dvc/__init__.py"]
    Metadata["Build Metadata:<br/>- Package name<br/>- Installation info<br/>- Build flags"]
    
    BuildModule --> PKGObject
    PKGObject --> InitModule
    PKGObject --> Metadata
    
    InitModule -->|"from dvc.build import PKG"| PKGObject
```

**Build Metadata Import**

The `PKG` object is imported at [dvc/__init__.py:8]() and made available at the package level. This object typically contains metadata about how DVC was built and installed, which can be used for debugging and feature detection.

Sources: [dvc/__init__.py:8]()

## Generated Files

DVC uses generated files that are created during the build process and excluded from version control.

### Version Generation

| File | Status | Generated By | Purpose |
|------|--------|--------------|---------|
| `dvc/_version.py` | Generated | setuptools_scm | Contains actual version information from Git tags |

The file `dvc/_version.py` is listed in [.gitignore:46]() and is automatically generated during package builds. This approach ensures:

1. **Development flexibility**: Developers can run from source without the generated file
2. **Build consistency**: Installed packages always have accurate version information
3. **Git tag integration**: Version numbers are derived from Git tags during build

### Typical Generated Content

When `dvc/_version.py` is generated by the build system, it typically contains:

- A `version` string variable with the full semantic version
- A `version_tuple` with parsed version components
- Additional build metadata (commit hash, dirty state, etc.)

The fallback mechanism in [dvc/version.py:4-6]() ensures DVC can still be imported even when this file is missing, which is common in development environments.

Sources: [.gitignore:46](), [dvc/version.py:1-6]()

## Package-Level Exports

After initialization completes, the DVC package exports several symbols at the top level:

| Symbol | Type | Source | Description |
|--------|------|--------|-------------|
| `__version__` | str | `dvc.version` | Package version string |
| `version_tuple` | tuple | `dvc.version` | Parsed version tuple |
| `PKG` | object | `dvc.build` | Build metadata object |

These symbols are accessible directly from the `dvc` module after import:

```python
import dvc
print(dvc.__version__)       # "2.45.1" or "UNKNOWN"
print(dvc.version_tuple)     # (2, 45, 1) or (0, 0, "UNKNOWN")
print(dvc.PKG)               # Build metadata object
```

The package does not export the `Repo` class or other main APIs at the top level, keeping the initialization lightweight and avoiding circular import issues.

Sources: [dvc/__init__.py:1-11]()

## Error Handling

The package initialization is designed to be robust and fail gracefully:

```mermaid
graph TB
    Start["Package Import Begins"]
    LoggerImport["Import dvc.logger"]
    LoggerFail["Logger Import Fails"]
    BuildImport["Import dvc.build"]
    BuildFail["Build Import Fails"]
    VersionImport["Import dvc.version"]
    VersionMissing["_version.py Missing"]
    LoggerSetup["dvc.logger.setup()"]
    SetupFail["Setup Fails"]
    Complete["Import Complete"]
    PropagateError["Exception Propagates<br/>to Caller"]
    
    Start --> LoggerImport
    LoggerImport -->|"Success"| BuildImport
    LoggerImport -->|"Exception"| LoggerFail
    LoggerFail --> PropagateError
    
    BuildImport -->|"Success"| VersionImport
    BuildImport -->|"Exception"| BuildFail
    BuildFail --> PropagateError
    
    VersionImport -->|"Success or Fallback"| LoggerSetup
    VersionImport -.->|"_version.py missing"| VersionMissing
    VersionMissing -.->|"Handled by try/except"| LoggerSetup
    
    LoggerSetup -->|"Success"| Complete
    LoggerSetup -->|"Exception"| SetupFail
    SetupFail --> PropagateError
    
    style Complete fill:#e1ffe1
    style PropagateError fill:#ffe1e1
```

**Error Handling Flow**

The only error handling within the package initialization itself is in the version resolution at [dvc/version.py:1-6](). The `ImportError` for the missing `_version.py` file is caught and handled gracefully with fallback values.

Other import errors (from `dvc.logger` or `dvc.build`) are not caught and will propagate to the caller, preventing DVC from being used if these critical modules are missing or broken.

Sources: [dvc/version.py:1-6](), [dvc/__init__.py:1-11]()

---

# Page: Entry Points and Integrations

# Entry Points and Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [dvc/fs/__init__.py](dvc/fs/__init__.py)
- [dvc/output.py](dvc/output.py)
- [dvc/repo/index.py](dvc/repo/index.py)
- [dvc/stage/__init__.py](dvc/stage/__init__.py)
- [pyproject.toml](pyproject.toml)
- [tests/func/test_repo_index.py](tests/func/test_repo_index.py)
- [tests/unit/fs/test_fs.py](tests/unit/fs/test_fs.py)
- [tests/unit/output/test_load.py](tests/unit/output/test_load.py)
- [tests/unit/remote/test_remote.py](tests/unit/remote/test_remote.py)
- [tests/unit/remote/test_webdav.py](tests/unit/remote/test_webdav.py)
- [tests/unit/remote/test_webhdfs.py](tests/unit/remote/test_webhdfs.py)

</details>



## Purpose and Scope

This page documents how DVC exposes itself as a library and integrates with external tools and ecosystems. It covers the formal entry points registered by the package, plugin architecture for extending storage backends, and integration points with development tools.

For information about package initialization and version management, see [Package Initialization](#8.1). For details on the filesystem abstraction layer that enables these integrations, see [Filesystem Abstraction](#3.1).

## Entry Point Registration Overview

DVC registers several entry points in [pyproject.toml](pyproject.toml) that allow other tools to discover and use DVC functionality:

| Entry Point Type | Name | Target | Purpose |
|-----------------|------|--------|---------|
| `console_scripts` | `dvc` | `dvc.cli:main` | CLI command |
| `fsspec.specs` | `dvc` | `dvc.api:DVCFileSystem` | fsspec filesystem |
| `universal_pathlib.implementations` | `dvc`, `dvc+http`, `dvc+https`, `dvc+ssh` | `dvc.fs.dvc_path:DVCPath` | Path library support |
| `pyinstaller40` | `hook-dirs`, `tests` | `dvc.__pyinstaller:get_hook_dirs`, `dvc.__pyinstaller:get_PyInstaller_tests` | PyInstaller packaging |

**Sources:** [pyproject.toml:136-152]()

```mermaid
graph TB
    subgraph "Package Entry Points"
        CLI["console_scripts<br/>dvc = dvc.cli:main"]
        FSSpec["fsspec.specs<br/>dvc = dvc.api:DVCFileSystem"]
        UPath["universal_pathlib<br/>dvc = dvc.fs.dvc_path:DVCPath"]
        PyInst["pyinstaller40<br/>hook-dirs, tests"]
    end
    
    subgraph "External Tools"
        Terminal["Terminal/Shell"]
        FSSpecUser["fsspec-compatible tools"]
        UPathUser["universal_pathlib users"]
        PyInstaller["PyInstaller"]
    end
    
    Terminal --> CLI
    FSSpecUser --> FSSpec
    UPathUser --> UPath
    PyInstaller --> PyInst
    
    CLI --> MainFunc["dvc.cli.main()"]
    FSSpec --> DVCFileSystem["dvc.api.DVCFileSystem"]
    UPath --> DVCPath["dvc.fs.dvc_path.DVCPath"]
    PyInst --> Hooks["dvc.__pyinstaller"]
```

**Sources:** [pyproject.toml:136-152]()

## CLI Entry Point

The primary user interface to DVC is through the command-line interface, registered as a console script entry point.

### Console Script Registration

```toml
[project.scripts]
dvc = "dvc.cli:main"
```

This entry point allows users to run `dvc` commands after installing the package. The `main` function in `dvc.cli` serves as the entry point that parses arguments and dispatches to appropriate command handlers.

**Sources:** [pyproject.toml:136-137]()

## Filesystem Integration (fsspec)

DVC integrates with the Python `fsspec` (Filesystem Spec) ecosystem by registering `DVCFileSystem` as a filesystem implementation. This allows any fsspec-compatible tool to read DVC-tracked data.

### FSSpec Entry Point

```toml
[project.entry-points."fsspec.specs"]
dvc = "dvc.api:DVCFileSystem"
```

When tools query fsspec for the `dvc://` protocol handler, they receive the `DVCFileSystem` class, enabling transparent access to DVC-tracked files without requiring explicit DVC API calls.

### DVCFileSystem Registration

The `DVCFileSystem` class is exposed through `dvc.api` and is also available in `dvc.fs.dvc`. The filesystem is registered with fsspec through the `known_implementations` registry:

```python
known_implementations.update(
    {
        "dvc": {
            "class": "dvc.fs.dvc.DVCFileSystem",
            "err": "dvc is supported, but requires 'dvc' to be installed",
        },
        "git": {
            "class": "dvc.fs.git.GitFileSystem",
            "err": "git is supported, but requires 'dvc' to be installed",
        },
    }
)
```

**Sources:** [pyproject.toml:139-140](), [dvc/fs/__init__.py:35-46]()

```mermaid
graph LR
    subgraph "fsspec Ecosystem"
        FSSpecRegistry["fsspec.registry"]
        FSSpecUser["Tool using fsspec"]
    end
    
    subgraph "DVC Implementation"
        EntryPoint["entry-points.fsspec.specs.dvc"]
        DVCFileSystem["dvc.api.DVCFileSystem"]
        DVCFSImpl["dvc.fs.dvc.DVCFileSystem"]
    end
    
    FSSpecUser -->|"open('dvc://...')"| FSSpecRegistry
    FSSpecRegistry -->|"discover"| EntryPoint
    EntryPoint --> DVCFileSystem
    DVCFileSystem --> DVCFSImpl
```

**Sources:** [pyproject.toml:139-140](), [dvc/fs/__init__.py:35-46]()

## Path Library Integration (universal_pathlib)

DVC provides integration with `universal_pathlib` (UPath) by registering a path implementation for DVC-tracked files.

### UPath Entry Points

```toml
[project.entry-points."universal_pathlib.implementations"]
dvc = "dvc.fs.dvc_path:DVCPath"
# universal_pathlib does not support fsspec url chaining yet.
# see https://github.com/fsspec/universal_pathlib/issues/28.
"dvc+http" = "dvc.fs.dvc_path:DVCPath"
"dvc+https" = "dvc.fs.dvc_path:DVCPath"
"dvc+ssh" = "dvc.fs.dvc_path:DVCPath"
```

This registration allows users to construct path objects using `UPath("dvc://...")` syntax. The multiple protocol registrations (`dvc+http`, `dvc+https`, `dvc+ssh`) provide workarounds for URL chaining limitations in universal_pathlib.

**Sources:** [pyproject.toml:142-148]()

## PyInstaller Integration

DVC provides hooks for PyInstaller to properly package DVC applications into standalone executables.

### PyInstaller Entry Points

```toml
[project.entry-points."pyinstaller40"]
hook-dirs = "dvc.__pyinstaller:get_hook_dirs"
tests = "dvc.__pyinstaller:get_PyInstaller_tests"
```

These entry points allow PyInstaller to:
- Discover additional hook directories through `get_hook_dirs()`
- Run package-specific tests through `get_PyInstaller_tests()`

**Sources:** [pyproject.toml:150-152]()

## Remote Storage Plugin Architecture

DVC uses a plugin architecture for supporting different storage backends. Storage plugins are separate packages that provide filesystem implementations for specific cloud providers.

### Plugin Packages

DVC defines optional dependencies for various storage backends:

| Plugin Package | Protocols | Filesystem Class |
|---------------|-----------|------------------|
| `dvc-s3` | `s3://` | `S3FileSystem` |
| `dvc-gs` | `gs://` | `GSFileSystem` |
| `dvc-azure` | `azure://` | `AzureFileSystem` |
| `dvc-ssh` | `ssh://` | `SSHFileSystem` |
| `dvc-hdfs` | `hdfs://` | `HDFSFileSystem` |
| `dvc-webdav` | `webdav://`, `webdavs://` | `WebDAVFileSystem` |
| `dvc-webhdfs` | `webhdfs://` | `WebHDFSFileSystem` |
| `dvc-oss` | `oss://` | `OSSFileSystem` |
| `dvc-gdrive` | `gdrive://` | `GDriveFileSystem` |
| `dvc-http` | `http://`, `https://` | `HTTPFileSystem`, `HTTPSFileSystem` |

**Sources:** [pyproject.toml:82-128]()

```mermaid
graph TB
    subgraph "DVC Core"
        GetCloudFS["get_cloud_fs()"]
        GetFSCls["get_fs_cls()"]
        RemoteConfig["Remote Configuration"]
    end
    
    subgraph "Plugin Packages"
        DVCS3["dvc-s3<br/>S3FileSystem"]
        DVCGS["dvc-gs<br/>GSFileSystem"]
        DVCAzure["dvc-azure<br/>AzureFileSystem"]
        DVCSSH["dvc-ssh<br/>SSHFileSystem"]
        DVCHDFS["dvc-hdfs<br/>HDFSFileSystem"]
        DVCWebDAV["dvc-webdav<br/>WebDAVFileSystem"]
        DVCHTTP["dvc-http<br/>HTTPFileSystem"]
    end
    
    subgraph "fsspec Registry"
        Registry["fsspec.registry<br/>known_implementations"]
    end
    
    RemoteConfig -->|"url, config"| GetCloudFS
    GetCloudFS --> GetFSCls
    GetFSCls --> Registry
    Registry -.-> DVCS3
    Registry -.-> DVCGS
    Registry -.-> DVCAzure
    Registry -.-> DVCSSH
    Registry -.-> DVCHDFS
    Registry -.-> DVCWebDAV
    Registry -.-> DVCHTTP
```

**Sources:** [pyproject.toml:82-128](), [dvc/fs/__init__.py:99-173]()

### Plugin Discovery and Configuration

The `get_cloud_fs()` function in [dvc/fs/__init__.py:146-173]() orchestrates plugin discovery and configuration:

1. **Configuration Resolution**: Resolves remote configuration including remote references and URL parsing
2. **Schema Validation**: Validates configuration against the schema defined in `dvc.config_schema`
3. **Filesystem Class Selection**: Uses `get_fs_cls()` to select appropriate filesystem based on URL protocol
4. **Configuration Merging**: Merges URL-extracted configuration with explicit remote configuration
5. **Instantiation**: Returns the filesystem class, configuration dict, and resolved path

**Example plugin configuration flow:**

```mermaid
sequenceDiagram
    participant User
    participant GetCloudFS as "get_cloud_fs()"
    participant GetFSConfig as "get_fs_config()"
    participant Schema as "SCHEMA validation"
    participant GetFSCls as "get_fs_cls()"
    participant FSPlugin as "S3FileSystem"
    
    User->>GetCloudFS: url="s3://bucket/path"
    GetCloudFS->>GetFSConfig: resolve config
    GetFSConfig-->>GetCloudFS: remote_conf
    GetCloudFS->>Schema: validate
    Schema-->>GetCloudFS: validated config
    GetCloudFS->>GetFSCls: get filesystem class
    GetFSCls-->>GetCloudFS: S3FileSystem
    GetCloudFS->>GetCloudFS: extract path from URL
    GetCloudFS-->>User: (cls, config, path)
    User->>FSPlugin: instantiate with config
```

**Sources:** [dvc/fs/__init__.py:146-173](), [dvc/fs/__init__.py:99-110]()

### Remote Reference Chaining

DVC supports cross-referencing remotes using the `remote://` protocol, allowing one remote configuration to build upon another:

```python
def _resolve_remote_refs(config, remote_conf):
    parsed = urlparse(remote_conf["url"])
    if parsed.scheme != "remote":
        return remote_conf
    
    base = get_fs_config(config, name=parsed.netloc)
    cls, _, _ = get_cloud_fs(config, **base)
    relpath = parsed.path.lstrip("/").replace("/", cls.sep)
    url = cls.sep.join((base["url"], relpath))
    return {**base, **remote_conf, "url": url}
```

This allows configurations like:
```yaml
remote:
  base:
    url: ssh://server/data
    user: root
  images:
    url: remote://base/images
    user: alice
```

**Sources:** [dvc/fs/__init__.py:113-143]()

## Version Control Integration

DVC integrates with Git through pre-commit hooks that automatically update tracked files during Git operations.

### Git Hooks via Pre-Commit

The `.pre-commit-config.yaml` file defines DVC hooks for Git lifecycle events:

```yaml
- hooks:
    - args:
        - git-hook
        - pre-commit
      entry: dvc
      id: dvc-pre-commit
      language: system
      name: DVC pre-commit
      stages:
        - pre-commit
      verbose: true
      require_serial: true
    - args:
        - git-hook
        - pre-push
      entry: dvc
      id: dvc-pre-push
      language: system
      name: DVC pre-push
      stages:
        - pre-push
      require_serial: true
    - always_run: true
      args:
        - git-hook
        - post-checkout
      entry: dvc
      id: dvc-post-checkout
      language: system
      minimum_pre_commit_version: 2.2.0
      name: DVC post-checkout
      stages:
        - post-checkout
      require_serial: true
```

**Hook Purposes:**

| Hook | Stage | Purpose |
|------|-------|---------|
| `dvc-pre-commit` | pre-commit | Validates DVC files before commit |
| `dvc-pre-push` | pre-push | Ensures tracked data is pushed |
| `dvc-post-checkout` | post-checkout | Updates workspace after branch switch |

**Sources:** [.pre-commit-config.yaml:44-77]()

```mermaid
graph LR
    subgraph "Git Workflow"
        Commit["git commit"]
        Push["git push"]
        Checkout["git checkout"]
    end
    
    subgraph "DVC Hooks"
        PreCommit["dvc git-hook pre-commit"]
        PrePush["dvc git-hook pre-push"]
        PostCheckout["dvc git-hook post-checkout"]
    end
    
    subgraph "DVC Operations"
        ValidateFiles["Validate .dvc files"]
        CheckCache["Check cache status"]
        UpdateWorkspace["Update workspace files"]
    end
    
    Commit -->|"triggers"| PreCommit
    Push -->|"triggers"| PrePush
    Checkout -->|"triggers"| PostCheckout
    
    PreCommit --> ValidateFiles
    PrePush --> CheckCache
    PostCheckout --> UpdateWorkspace
```

**Sources:** [.pre-commit-config.yaml:44-77]()

## Output and Dependency Integration

DVC's `Output` and `Dependency` classes integrate with various external packages for data handling:

### External Package Imports

The [dvc/output.py](dvc/output.py) file demonstrates integration with key packages:

- **dvc-data**: `HashFileDB`, `build`, `checkout`, `transfer` functions for content-addressed storage
- **dvc-objects**: Object storage abstractions and error handling
- **fsspec**: Filesystem abstraction layer
- **voluptuous**: Schema validation for output definitions

**Key Integration Points:**

| Package | Module | Purpose |
|---------|--------|---------|
| `dvc-data` | `dvc_data.hashfile.*` | Content-addressed file operations |
| `dvc-objects` | `dvc_objects.errors` | Object format error handling |
| `fsspec` | Via `dvc.fs` | Filesystem protocol abstraction |
| `voluptuous` | `voluptuous` | Configuration schema validation |

**Sources:** [dvc/output.py:1-52]()

### Filesystem Selection

The `Output` class uses `get_cloud_fs()` to select the appropriate filesystem based on the output path:

```python
fs_cls, fs_config, fs_path = get_cloud_fs(
    self.repo.config if self.repo else {},
    url=path,
    **fs_kwargs,
)
self.fs = fs_cls(**fs_config)
```

This allows outputs to seamlessly work with local files, remote storage, or external repositories.

**Sources:** [dvc/output.py:346-351]()

## Index and Data Management Integration

The `Index` class integrates with `dvc-data` for managing repository state and data tracking.

### DataIndex Integration

The repository index builds data indexes for efficient workspace management:

```python
from dvc_data.index import DataIndex, DataIndexEntry, Meta
from dvc_data.index.build import build_entries, build_entry
from dvc_data.index.save import build_tree
```

The `data` property returns workspace-specific data indexes that integrate with the storage map:

```python
@cached_property
def data(self) -> "dict[str, DataIndex]":
    # Build data index from outputs
    prefix = ("tree", self.data_tree.hash_info.value)
    _load_data_from_outs(index, prefix, self.outs)
    
    # Create views per workspace
    by_workspace["repo"] = index.view((*prefix, "repo"))
    by_workspace["local"] = index.view((*prefix, "local"))
    
    # Load storage mappings
    for out in self.outs:
        _load_storage_from_out(data_index.storage_map, key, out)
```

**Sources:** [dvc/repo/index.py:559-591]()

### Storage Mapping

The `_load_storage_from_out()` function connects outputs to their storage backends:

- **Cache Storage**: Links to local or legacy ODB
- **Remote Storage**: Connects to cloud storage with version awareness
- **Import Storage**: Manages storage for imported data from external sources

**Sources:** [dvc/repo/index.py:222-257]()

## Test Infrastructure for Integrations

DVC includes comprehensive tests for verifying remote storage integrations.

### Remote Storage Tests

Test files verify correct configuration and behavior for each storage backend:

- **S3**: [tests/unit/remote/test_remote.py](tests/unit/remote/test_remote.py) - Tests hash jobs, job configuration, and bucket operations
- **WebDAV**: [tests/unit/remote/test_webdav.py](tests/unit/remote/test_webdav.py) - Tests authentication methods, SSL verification, custom headers
- **WebHDFS**: [tests/unit/remote/test_webhdfs.py](tests/unit/remote/test_webhdfs.py) - Tests Kerberos authentication, proxy settings, SSL verification

### Configuration Testing Pattern

Tests verify that `get_cloud_fs()` correctly processes remote configurations:

```python
def test_remote_with_hash_jobs(dvc):
    dvc.config["remote"]["with_hash_jobs"] = {
        "url": "s3://bucket/name",
        "checksum_jobs": 100,
    }
    dvc.config["core"]["checksum_jobs"] = 200
    
    cls, config, _ = get_cloud_fs(dvc.config, name="with_hash_jobs")
    fs = cls(**config)
    assert fs.hash_jobs == 100
```

**Sources:** [tests/unit/remote/test_remote.py:8-17](), [tests/unit/remote/test_webdav.py:15-58](), [tests/unit/remote/test_webhdfs.py:32-42]()

## Plugin Extension Points

```mermaid
graph TB
    subgraph "Core Extension Points"
        FSSpec["fsspec.registry"]
        UPath["universal_pathlib"]
        PyInst["PyInstaller hooks"]
        PreCommit["pre-commit hooks"]
    end
    
    subgraph "Storage Extensions"
        S3["dvc-s3"]
        GS["dvc-gs"]
        Azure["dvc-azure"]
        SSH["dvc-ssh"]
        HDFS["dvc-hdfs"]
        WebDAV["dvc-webdav"]
        HTTP["dvc-http"]
    end
    
    subgraph "DVC Core API"
        GetCloudFS["get_cloud_fs()"]
        DVCFileSystem["DVCFileSystem"]
        Output["Output class"]
        Remote["Remote class"]
    end
    
    FSSpec --> DVCFileSystem
    UPath --> DVCPath["DVCPath"]
    
    GetCloudFS --> FSSpec
    Output --> GetCloudFS
    Remote --> GetCloudFS
    
    FSSpec -.-> S3
    FSSpec -.-> GS
    FSSpec -.-> Azure
    FSSpec -.-> SSH
    FSSpec -.-> HDFS
    FSSpec -.-> WebDAV
    FSSpec -.-> HTTP
```

**Sources:** [pyproject.toml:82-152](), [dvc/fs/__init__.py:35-173]()

---

# Page: Development and CI/CD

# Development and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/benchmarks.yaml](.github/workflows/benchmarks.yaml)
- [.github/workflows/build.yaml](.github/workflows/build.yaml)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/plugin_tests.yaml](.github/workflows/plugin_tests.yaml)
- [.github/workflows/tests.yaml](.github/workflows/tests.yaml)
- [CITATION.cff](CITATION.cff)
- [README.rst](README.rst)
- [dvc/commands/init.py](dvc/commands/init.py)
- [dvc/repo/init.py](dvc/repo/init.py)

</details>



## Purpose and Scope

This document describes DVC's development workflows, continuous integration, and continuous deployment infrastructure. It covers the automated testing matrix, build processes, package publication, and development environment setup. For information about the package structure and entry points that result from the build process, see [Package Structure and Entry Points](#8).

## CI/CD Architecture Overview

DVC uses GitHub Actions for all continuous integration and deployment tasks. The CI/CD pipeline consists of multiple specialized workflows that run on different triggers (push, pull request, release, schedule).

```mermaid
graph TB
    subgraph "Triggers"
        Push["Push to main"]
        PR["Pull Request"]
        Release["Release published"]
        Schedule["Scheduled (daily)"]
        Manual["workflow_dispatch"]
    end
    
    subgraph "Workflows"
        Tests["tests.yaml<br/>Main test suite"]
        Build["build.yaml<br/>Package building"]
        Bench["benchmarks.yaml<br/>Performance testing"]
        Plugin["plugin_tests.yaml<br/>Plugin compatibility"]
        CodeQL["codeql.yml<br/>Security analysis"]
    end
    
    subgraph "Outputs"
        Coverage["codecov.io<br/>Coverage reports"]
        TestPyPI["test.pypi.org<br/>Development packages"]
        PyPI["pypi.org<br/>Release packages"]
        Slack["Slack notifications<br/>Failure alerts"]
    end
    
    Push --> Tests
    Push --> Build
    PR --> Tests
    PR --> Bench
    PR --> Plugin
    PR --> CodeQL
    Release --> Build
    Schedule --> Tests
    Schedule --> CodeQL
    Manual --> Tests
    Manual --> Bench
    Manual --> Plugin
    Manual --> Build
    
    Tests --> Coverage
    Tests --> Slack
    Build --> TestPyPI
    Build --> PyPI
```

**Sources:** [.github/workflows/tests.yaml:1-180](), [.github/workflows/build.yaml:1-96](), [.github/workflows/benchmarks.yaml:1-45](), [.github/workflows/plugin_tests.yaml:1-56](), [.github/workflows/codeql.yml:1-41]()

### Workflow Triggers and Concurrency

All workflows implement concurrency control to prevent resource waste when new commits are pushed to a PR:

| Workflow | Concurrency Group | Cancel In Progress |
|----------|------------------|-------------------|
| `tests.yaml` | `${{ github.workflow }}-${{ github.head_ref \|\| github.run_id }}` | Yes |
| `benchmarks.yaml` | `${{ github.workflow }}-${{ github.head_ref \|\| github.run_id }}` | Yes |
| `plugin_tests.yaml` | `${{ github.workflow }}-${{ github.head_ref \|\| github.run_id }}` | Yes |

This pattern ensures that when a new commit is pushed to a PR, previous CI runs for that PR are cancelled automatically.

**Sources:** [.github/workflows/tests.yaml:11-13](), [.github/workflows/benchmarks.yaml:4-6](), [.github/workflows/plugin_tests.yaml:7-9]()

## Testing Infrastructure

### Main Test Suite Architecture

The `tests.yaml` workflow executes the comprehensive test suite across multiple operating systems and Python versions. The workflow consists of three main jobs: `lint`, `tests`, and `check`.

```mermaid
graph LR
    subgraph "lint Job"
        LintSetup["Setup<br/>Python 3.14<br/>uv package manager"]
        LintCache["Cache mypy results"]
        PreCommit["pre-commit/action@v3.0.1<br/>Run all pre-commit hooks"]
        
        LintSetup --> LintCache
        LintCache --> PreCommit
    end
    
    subgraph "tests Job"
        TestSetup["Setup<br/>Python 3.9-3.14<br/>Matrix strategy"]
        InstallDeps["uv pip install<br/>-e '.[dev]' pytest-split"]
        RunTests["pytest<br/>-n=logical --dist=worksteal<br/>--cov --timeout=300"]
        UploadCov["Upload to<br/>codecov.io"]
        
        TestSetup --> InstallDeps
        InstallDeps --> RunTests
        RunTests --> UploadCov
    end
    
    subgraph "check Job"
        AllsGreen["re-actors/alls-green<br/>Verify all tests passed"]
    end
    
    subgraph "notify Job"
        SlackNotify["Slack notification<br/>On main branch failure"]
    end
    
    LintSetup --> TestSetup
    TestSetup --> AllsGreen
    TestSetup --> SlackNotify
```

**Sources:** [.github/workflows/tests.yaml:19-180]()

### Test Matrix Configuration

The test matrix uses different strategies for different operating systems to optimize CI resource usage:

| Operating System | Python Versions | Test Splitting |
|-----------------|----------------|----------------|
| `ubuntu-latest` | 3.9, 3.10, 3.11, 3.12, 3.13, 3.14 | No (runs all tests) |
| `macos-latest` | 3.9, 3.10, 3.11, 3.12, 3.13, 3.14 | No (runs all tests) |
| `windows-latest` | 3.9, 3.10, 3.11, 3.12, 3.13, 3.14 | Yes (4 groups per version) |

Windows tests are split into 4 parallel groups using `pytest-split` with the `least_duration` algorithm. Each Python version on Windows spawns 4 separate jobs, each running a different test group:

```mermaid
graph TB
    WindowsPy39["windows-latest<br/>Python 3.9"]
    WindowsPy310["windows-latest<br/>Python 3.10"]
    WindowsPy314["windows-latest<br/>Python 3.14"]
    
    Win39G1["Group 1<br/>--splits 4 --group 1"]
    Win39G2["Group 2<br/>--splits 4 --group 2"]
    Win39G3["Group 3<br/>--splits 4 --group 3"]
    Win39G4["Group 4<br/>--splits 4 --group 4"]
    
    WindowsPy39 --> Win39G1
    WindowsPy39 --> Win39G2
    WindowsPy39 --> Win39G3
    WindowsPy39 --> Win39G4
    
    Note["Similar splitting<br/>for other Python versions"]
    WindowsPy310 -.-> Note
    WindowsPy314 -.-> Note
```

This splitting strategy reduces Windows CI time by running tests in parallel. Test durations are cached in `.github/.test_durations` to optimize group distribution.

**Sources:** [.github/workflows/tests.yaml:54-131](), [.github/workflows/tests.yaml:156]()

### Test Execution Configuration

Tests are executed with the following pytest configuration:

```
pytest ${{ matrix.pytestargs }} \
  -n=logical \                    # Parallel execution using logical CPU count
  --dist=worksteal \              # Dynamic work distribution
  --timeout=300 \                 # 5-minute timeout per test
  --durations=0 \                 # Report all test durations
  --cov \                         # Coverage measurement
  --cov-report=xml \              # XML coverage report for codecov
  --cov-report=term \             # Terminal coverage report
  --durations-path=./.github/.test_durations  # Duration cache for splitting
```

The test environment sets:
- `COVERAGE_CORE=sysmon` - Uses system monitoring for coverage
- `PYTHONUTF8=1` - Ensures UTF-8 encoding on Windows
- `DVC_NO_ANALYTICS=true` - Disables analytics during testing (lint job)

**Sources:** [.github/workflows/tests.yaml:149-157](), [.github/workflows/tests.yaml:22-23]()

### Lint Job Configuration

The lint job runs pre-commit hooks across all platforms to ensure code quality:

1. **Python 3.14** is used for linting (latest version)
2. **uv** package manager installs development dependencies
3. **mypy cache** is preserved across runs using GitHub Actions cache
4. **pre-commit hooks** are executed via `pre-commit/action@v3.0.1`

The mypy cache key includes the OS, Python location, and `pyproject.toml` hash to ensure proper cache invalidation:

```
key: mypy-${{ runner.os }}-${{ env.pythonLocation }}-${{ hashFiles('pyproject.toml') }}
```

**Sources:** [.github/workflows/tests.yaml:19-49]()

## Benchmark Testing

The benchmarks workflow compares performance between the PR branch and the base branch to detect performance regressions.

```mermaid
sequenceDiagram
    participant GH as GitHub Actions
    participant Base as Base Branch
    participant PR as PR Branch
    participant PyTest as pytest-benchmark
    
    GH->>Base: Checkout base branch SHA
    GH->>Base: Install dependencies
    Base->>PyTest: Run benchmarks --benchmark-autosave
    PyTest->>PyTest: Save baseline results
    
    GH->>PR: Checkout PR branch
    GH->>PR: Install dependencies (clean=false)
    PR->>PyTest: Run benchmarks --benchmark-compare
    PyTest->>PyTest: Compare with baseline
    PyTest->>GH: Fail if >5% regression (min:5%)
```

The benchmark workflow executes two specific benchmark tests:
- `test_init` - Repository initialization performance
- `test_help` - CLI help command performance

Benchmarks are grouped by name and compared with a 5% minimum threshold using `--benchmark-compare-fail=min:5%`. This means the build fails if any benchmark regresses by more than 5%.

**Sources:** [.github/workflows/benchmarks.yaml:1-45]()

## Plugin Compatibility Testing

The `plugin_tests.yaml` workflow verifies compatibility between DVC and its storage plugins by testing plugin test suites against the current DVC PR.

```mermaid
graph TB
    Checkout1["Checkout DVC PR<br/>to ./dvc"]
    Checkout2["Checkout plugin repo<br/>to ./$plugin"]
    Install["Install DVC@PR + plugin<br/>uv pip install ./dvc[testing]<br/>uv pip install -e ./$plugin[tests]"]
    RunTests["Run plugin tests<br/>pytest -v -n=auto<br/>working-directory: $plugin"]
    
    Checkout1 --> Checkout2
    Checkout2 --> Install
    Install --> RunTests
```

Currently configured plugins:
- **dvc-s3** - Amazon S3 storage backend

The workflow clones both the DVC repository and the plugin repository, installs DVC from the PR branch along with the plugin's test dependencies, then runs the plugin's test suite. This ensures that DVC changes don't break plugin functionality.

**Sources:** [.github/workflows/plugin_tests.yaml:1-56]()

## Security Analysis

CodeQL performs static security analysis on the Python codebase:

| Configuration | Value |
|--------------|-------|
| Language | `python` |
| Queries | `security-extended` |
| Schedule | Weekly (Tuesday 19:32 UTC) |
| Triggers | Push to main, PR to main, manual dispatch |

The workflow runs CodeQL initialization, analysis, and uploads results to GitHub Security tab for review.

**Sources:** [.github/workflows/codeql.yml:1-41]()

## Build and Release Process

### Package Building Workflow

The `build.yaml` workflow handles package creation and distribution to PyPI repositories.

```mermaid
graph TB
    subgraph "Build Job"
        Checkout["Checkout with<br/>fetch-depth: 0"]
        SetupPy["Setup Python 3.14<br/>Setup uv"]
        VersionOverride["Conditional:<br/>Set SETUPTOOLS_SCM_OVERRIDES_FOR_DVC<br/>if push to main"]
        BuildPkg["Build package<br/>echo 'PKG = \"pip\"' > dvc/_build.py<br/>uv build"]
        CheckDist["uv tool run twine check<br/>--strict dist/*"]
        UploadArtifact["Upload artifact<br/>name: Packages"]
        
        Checkout --> SetupPy
        SetupPy --> VersionOverride
        VersionOverride --> BuildPkg
        BuildPkg --> CheckDist
        CheckDist --> UploadArtifact
    end
    
    subgraph "test-pypi-publish Job"
        DownloadTest["Download Packages artifact"]
        PublishTest["pypa/gh-action-pypi-publish<br/>repository-url: test.pypi.org<br/>skip-existing: true"]
        
        DownloadTest --> PublishTest
    end
    
    subgraph "pypi-publish Job"
        DownloadProd["Download Packages artifact"]
        PublishProd["pypa/gh-action-pypi-publish<br/>Production PyPI"]
        
        DownloadProd --> PublishProd
    end
    
    UploadArtifact --> DownloadTest
    UploadArtifact --> DownloadProd
```

**Sources:** [.github/workflows/build.yaml:1-96]()

### Version Management

DVC uses `setuptools-scm` for automatic version management based on Git tags. The version scheme varies by context:

| Context | Version Scheme | Environment Variable |
|---------|---------------|---------------------|
| Release (tagged) | Standard semantic version (e.g., `1.2.3`) | None |
| Development (main) | Version with local scheme omitted | `SETUPTOOLS_SCM_OVERRIDES_FOR_DVC='{local_scheme="no-local-version"}'` |

For pushes to main (development builds), the local version scheme is disabled to allow uploads to Test PyPI. This is configured at [.github/workflows/build.yaml:32-34]().

Before building, the workflow creates `dvc/_build.py` with `PKG = "pip"` to indicate the package manager used for installation. This file is used by DVC's analytics system.

**Sources:** [.github/workflows/build.yaml:32-39]()

### Publishing Strategy

The build workflow implements a multi-stage publishing strategy with environment protection:

```mermaid
graph LR
    Build["build job<br/>Always runs"]
    
    TestPyPI["test-pypi-publish<br/>Environment: test-pypi<br/>Condition: push to main OR release"]
    
    PyPI["pypi-publish<br/>Environment: pypi<br/>Condition: release only"]
    
    Build --> TestPyPI
    Build --> PyPI
    
    TestPyPI -.->|"skip-existing: true"| TestPyPIRepo[("test.pypi.org")]
    PyPI --> PyPIRepo[("pypi.org")]
```

Publishing conditions:
- **test-pypi-publish**: Runs on release published OR (repository is 'treeverse/dvc' AND push to main)
- **pypi-publish**: Runs only on release published

Both publishing jobs use trusted publishing with `id-token: write` permissions for secure authentication without API tokens.

**Sources:** [.github/workflows/build.yaml:50-96]()

## Development Environment Setup

### Installing for Development

To set up a development environment:

1. **Clone the repository:**
   ```bash
   git clone https://github.com/treeverse/dvc
   cd dvc
   ```

2. **Install with development dependencies:**
   ```bash
   uv pip install -e ".[dev]" --system
   ```
   
   The `[dev]` extra includes all testing and development dependencies defined in `pyproject.toml`.

3. **Install pre-commit hooks:**
   ```bash
   pre-commit install
   ```

The CI workflows use `uv` as the package manager for fast, reliable dependency installation. On Windows, symlinks are used instead of hardlinks:
```
UV_LINK_MODE: ${{ runner.os == 'Windows' && 'symlink' || 'hardlink' }}
```

**Sources:** [.github/workflows/tests.yaml:40-42](), [README.rst:166-170]()

### Running Tests Locally

To run the test suite locally with the same configuration as CI:

```bash
# Run all tests with coverage
pytest -n=logical --dist=worksteal --timeout=300 --cov --cov-report=term

# Run specific test module
pytest tests/unit/test_config.py -v

# Run with benchmark comparison
pytest --benchmark-compare --benchmark-compare-fail=min:5% dvc/testing/benchmarks/
```

The test suite uses:
- `pytest-xdist` for parallel execution (`-n=logical`)
- `pytest-timeout` for test timeouts (`--timeout=300`)
- `pytest-cov` for coverage measurement (`--cov`)
- `pytest-split` for test group splitting (Windows CI only)

**Sources:** [.github/workflows/tests.yaml:154-156](), [.github/workflows/benchmarks.yaml:41-44]()

### Repository Initialization for Testing

The test suite frequently initializes temporary DVC repositories using the `init` function from `dvc.repo.init`. The initialization process:

1. Creates `.dvc` directory structure
2. Initializes configuration via `Config.init(dvc_dir)`
3. Creates `.dvcignore` file via `init_dvcignore(root_dir)`
4. Tracks DVC files in SCM via `scm_context`

The `init` function supports several modes:
- **`no_scm=True`**: Initialize without SCM (sets `core.no_scm` config)
- **`force=True`**: Override existing `.dvc` directory
- **`subdir=True`**: Initialize in subdirectory of parent SCM repo

**Sources:** [dvc/repo/init.py:15-96](), [dvc/commands/init.py:38-56]()

## Continuous Feedback Mechanisms

### Failure Notifications

The test workflow includes a notification job that alerts the team when tests fail on the main branch:

```mermaid
graph LR
    TestsFail["tests job<br/>Fails on main"]
    CheckNeeds["notify job<br/>if: github.ref == 'refs/heads/main' && failure()"]
    Slack["rtCamp/action-slack-notify<br/>Message: 'CI Failed on main :boom:'"]
    
    TestsFail --> CheckNeeds
    CheckNeeds --> Slack
```

The Slack notification includes:
- **Webhook**: `${{ secrets.SLACK_WEBHOOK }}`
- **Color**: Determined by job status
- **Username**: `DVC-CI`

**Sources:** [.github/workflows/tests.yaml:167-179]()

### Coverage Reporting

Test coverage is automatically uploaded to codecov.io after each test run:

```yaml
- name: upload coverage report
  uses: codecov/codecov-action@v5
```

Coverage badges are displayed in the README showing current test coverage percentage.

**Sources:** [.github/workflows/tests.yaml:157-158](), [README.rst:255-257]()

### Status Checks

The `check` job uses the `re-actors/alls-green` action to provide a single status check that summarizes all test results:

```yaml
check:
  if: always()
  needs: [tests]
  runs-on: ubuntu-latest
  steps:
    - uses: re-actors/alls-green@release/v1
      with:
        jobs: ${{ toJSON(needs) }}
```

This creates a single required status check that passes only if all matrix jobs pass, simplifying branch protection rules.

**Sources:** [.github/workflows/tests.yaml:159-166]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/benchmarks.yaml](.github/workflows/benchmarks.yaml)
- [.github/workflows/build.yaml](.github/workflows/build.yaml)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/plugin_tests.yaml](.github/workflows/plugin_tests.yaml)
- [.github/workflows/tests.yaml](.github/workflows/tests.yaml)
- [CITATION.cff](CITATION.cff)
- [README.rst](README.rst)
- [dvc/commands/init.py](dvc/commands/init.py)
- [dvc/repo/init.py](dvc/repo/init.py)

</details>



## Purpose and Scope

This document describes DVC's automated testing infrastructure, including CI/CD workflows, test execution strategies, coverage reporting, and quality assurance processes. It covers the GitHub Actions workflows that ensure code quality, compatibility across platforms and Python versions, and performance benchmarks.

For information about building and packaging DVC for distribution, see [Building and Packaging](#9.2).

---

## Test Workflow Architecture

DVC's testing infrastructure is implemented as a suite of GitHub Actions workflows that run automatically on pushes, pull requests, and scheduled intervals.

### CI/CD Workflow Overview

```mermaid
graph TB
    subgraph "Trigger Events"
        Push["Push to main"]
        PR["Pull Request"]
        Schedule["Daily Cron<br/>(01:05 UTC)"]
        Manual["workflow_dispatch"]
    end
    
    subgraph "Test Workflows"
        TestsWorkflow["tests.yaml<br/>Main test suite"]
        BuildWorkflow["build.yaml<br/>Package building"]
        BenchWorkflow["benchmarks.yaml<br/>Performance tests"]
        PluginWorkflow["plugin_tests.yaml<br/>Plugin compatibility"]
        CodeQLWorkflow["codeql.yml<br/>Security analysis"]
    end
    
    subgraph "Test Jobs"
        LintJob["lint<br/>Code quality checks"]
        TestsJob["tests<br/>Unit/integration tests"]
        CheckJob["check<br/>Results aggregation"]
        NotifyJob["notify<br/>Slack alerts"]
    end
    
    subgraph "Outputs"
        CodeCov["codecov.io<br/>Coverage reports"]
        TestPyPI["test.pypi.org<br/>Dev packages"]
        PyPI["pypi.org<br/>Release packages"]
        Slack["Slack notifications"]
    end
    
    Push --> TestsWorkflow
    Push --> BuildWorkflow
    PR --> TestsWorkflow
    PR --> BenchWorkflow
    PR --> PluginWorkflow
    PR --> CodeQLWorkflow
    Schedule --> TestsWorkflow
    Manual --> TestsWorkflow
    Manual --> BenchWorkflow
    
    TestsWorkflow --> LintJob
    TestsWorkflow --> TestsJob
    TestsJob --> CheckJob
    CheckJob --> NotifyJob
    
    LintJob --> CodeCov
    TestsJob --> CodeCov
    NotifyJob --> Slack
    BuildWorkflow --> TestPyPI
    BuildWorkflow --> PyPI
```

**Sources:** [.github/workflows/tests.yaml:1-180](), [.github/workflows/build.yaml:1-96](), [.github/workflows/benchmarks.yaml:1-45](), [.github/workflows/plugin_tests.yaml:1-56](), [.github/workflows/codeql.yml:1-41]()

---

## Test Matrix Configuration

DVC tests run across multiple operating systems and Python versions to ensure broad compatibility.

### Platform and Python Version Matrix

| Platform | Python Versions | Test Splitting | Total Jobs |
|----------|----------------|----------------|------------|
| ubuntu-latest | 3.9, 3.10, 3.11, 3.12, 3.13, 3.14 | No | 6 |
| macos-latest | 3.9, 3.10, 3.11, 3.12, 3.13, 3.14 | No | 6 |
| windows-latest | 3.9, 3.10, 3.11, 3.12, 3.13, 3.14 | 4 groups each | 24 |

**Total test jobs per run:** 36

The test matrix is defined in [.github/workflows/tests.yaml:54-131]() using GitHub Actions matrix strategy with `fail-fast: false`, ensuring all combinations run even if some fail.

### Windows Test Splitting Strategy

```mermaid
graph LR
    subgraph "Windows Test Execution"
        FullSuite["Full test suite"]
        
        subgraph "Python 3.9"
            W39G1["Group 1<br/>--splits 4 --group 1"]
            W39G2["Group 2<br/>--splits 4 --group 2"]
            W39G3["Group 3<br/>--splits 4 --group 3"]
            W39G4["Group 4<br/>--splits 4 --group 4"]
        end
        
        subgraph "Python 3.10-3.14"
            W3xG["Similar 4-group<br/>split per version"]
        end
        
        FullSuite --> W39G1
        FullSuite --> W39G2
        FullSuite --> W39G3
        FullSuite --> W39G4
        FullSuite --> W3xG
    end
    
    W39G1 --> Parallel["Parallel execution<br/>pytest-split"]
    W39G2 --> Parallel
    W39G3 --> Parallel
    W39G4 --> Parallel
```

Windows tests are split into 4 groups per Python version using the `pytest-split` plugin with the `least_duration` algorithm. This is defined in [.github/workflows/tests.yaml:60-131]() with the `pytestargs` parameter specifying `--splitting-algorithm=least_duration --splits 4 --group N` for each job.

**Sources:** [.github/workflows/tests.yaml:54-131]()

---

## Test Execution Strategy

### Pytest Configuration and Execution

The test execution uses several pytest plugins and configurations to optimize test runs:

```mermaid
graph TB
    subgraph "Test Execution Flow"
        Setup["Setup Environment<br/>uv pip install -e '[dev]'"]
        
        subgraph "Pytest Execution"
            PytestCmd["pytest command"]
            ParallelExec["Parallel execution<br/>-n=logical"]
            WorkSteal["Work stealing<br/>--dist=worksteal"]
            Timeout["Test timeout<br/>--timeout=300"]
            Coverage["Coverage tracking<br/>--cov --cov-report=xml"]
            Durations["Duration tracking<br/>--durations=0"]
        end
        
        subgraph "Test Splitting (Windows)"
            Split["pytest-split<br/>--splitting-algorithm=least_duration"]
            Groups["--splits 4 --group N"]
            DurationsFile["--durations-path=<br/>.github/.test_durations"]
        end
        
        Upload["Upload to codecov"]
    end
    
    Setup --> PytestCmd
    PytestCmd --> ParallelExec
    PytestCmd --> WorkSteal
    PytestCmd --> Timeout
    PytestCmd --> Coverage
    PytestCmd --> Durations
    PytestCmd --> Split
    Split --> Groups
    Split --> DurationsFile
    Coverage --> Upload
```

The complete pytest command executed is defined in [.github/workflows/tests.yaml:154-156]():

```
pytest ${{ matrix.pytestargs }} -n=logical --dist=worksteal --timeout=300 --durations=0
  --cov --cov-report=xml --cov-report=term --durations-path=./.github/.test_durations
```

### Key Testing Features

| Feature | Configuration | Purpose |
|---------|--------------|---------|
| Parallel execution | `-n=logical` | Use one worker per CPU core |
| Work stealing | `--dist=worksteal` | Dynamically balance load across workers |
| Test timeout | `--timeout=300` | Kill tests hanging for >5 minutes |
| Coverage tracking | `--cov --cov-report=xml` | Generate coverage reports |
| Duration tracking | `--durations=0` | Record all test durations |
| Test splitting | `pytest-split` | Divide tests across multiple jobs |

**Environment Variables:**
- `COVERAGE_CORE: sysmon` - Use sysmon coverage backend [.github/workflows/tests.yaml:152]()
- `PYTHONUTF8: 1` - Enable UTF-8 mode on Windows [.github/workflows/tests.yaml:153]()
- `DVC_NO_ANALYTICS: true` - Disable analytics during testing [.github/workflows/tests.yaml:23]()

**Sources:** [.github/workflows/tests.yaml:149-157]()

---

## Linting and Code Quality

The `lint` job runs pre-commit hooks to ensure code quality across all platforms.

### Linting Pipeline

```mermaid
graph LR
    subgraph "Lint Job Setup"
        Checkout["actions/checkout@v6<br/>fetch-depth: 0"]
        SetupPy["actions/setup-python@v6<br/>Python 3.14"]
        SetupUV["astral-sh/setup-uv@v7<br/>enable-cache: true"]
        Install["uv pip install -e '[dev]'"]
    end
    
    subgraph "Pre-commit Execution"
        CacheMypy["Cache .mypy_cache<br/>actions/cache@v4"]
        PreCommit["pre-commit/action@v3.0.1"]
    end
    
    subgraph "Checks Performed"
        Mypy["mypy<br/>Type checking"]
        Formatting["Code formatting"]
        Linters["Various linters"]
    end
    
    Checkout --> SetupPy
    SetupPy --> SetupUV
    SetupUV --> Install
    Install --> CacheMypy
    CacheMypy --> PreCommit
    PreCommit --> Mypy
    PreCommit --> Formatting
    PreCommit --> Linters
```

The lint job runs on all three platforms (ubuntu-latest, macos-latest, windows-latest) with Python 3.14, defined in [.github/workflows/tests.yaml:19-49]().

### Mypy Cache Configuration

The mypy type checker cache is preserved across runs using GitHub Actions cache with the key:
```
mypy-${{ runner.os }}-${{ env.pythonLocation }}-${{ hashFiles('pyproject.toml') }}
```

This is configured in [.github/workflows/tests.yaml:44-48]().

**Sources:** [.github/workflows/tests.yaml:19-49]()

---

## Coverage Reporting

### Coverage Collection and Upload

```mermaid
graph TB
    subgraph "Coverage Generation"
        PytestCov["pytest --cov<br/>Run tests with coverage"]
        XMLReport["--cov-report=xml<br/>Generate coverage.xml"]
        TermReport["--cov-report=term<br/>Terminal output"]
    end
    
    subgraph "Upload Process"
        UploadStep["actions/codecov/codecov-action@v5"]
        CodecovIO["codecov.io<br/>Coverage dashboard"]
    end
    
    subgraph "Aggregation"
        AllJobs["36 test jobs<br/>(12 Unix + 24 Windows)"]
        Combined["Combined coverage<br/>across platforms"]
    end
    
    PytestCov --> XMLReport
    PytestCov --> TermReport
    XMLReport --> UploadStep
    UploadStep --> CodecovIO
    AllJobs --> Combined
    Combined --> CodecovIO
```

Coverage is collected using the `pytest-cov` plugin with the `sysmon` coverage backend for better performance on Python 3.12+. The configuration is in [.github/workflows/tests.yaml:151-157]():

```yaml
env:
  COVERAGE_CORE: sysmon
  PYTHONUTF8: 1
run: >
  pytest ${{ matrix.pytestargs }} -n=logical --dist=worksteal --timeout=300 --durations=0
  --cov --cov-report=xml --cov-report=term  --durations-path=./.github/.test_durations
```

Each test job uploads its coverage report to codecov.io using [.github/workflows/tests.yaml:157-158]().

**Sources:** [.github/workflows/tests.yaml:149-158]()

---

## Benchmarking System

The benchmarking workflow ensures performance regressions are detected before merging PRs.

### Benchmark Execution Flow

```mermaid
graph TB
    subgraph "Benchmark Workflow"
        Trigger["PR or workflow_dispatch"]
        
        subgraph "Base Branch Benchmarks"
            CheckoutBase["Checkout base SHA<br/>fetch-depth: 0"]
            InstallBase["uv pip install '.[tests]'"]
            RunBase["pytest --benchmark-autosave<br/>dvc/testing/benchmarks/"]
            TestsBase["test_init, test_help"]
        end
        
        subgraph "PR Branch Benchmarks"
            CheckoutPR["Checkout PR<br/>clean: false"]
            InstallPR["uv pip install '.[tests]'"]
            RunPR["pytest --benchmark-compare<br/>--benchmark-compare-fail=min:5%"]
            TestsPR["test_init, test_help"]
        end
        
        Compare["Compare results<br/>--benchmark-group-by name"]
        Fail["Fail if >5% regression"]
    end
    
    Trigger --> CheckoutBase
    CheckoutBase --> InstallBase
    InstallBase --> RunBase
    RunBase --> TestsBase
    TestsBase --> CheckoutPR
    CheckoutPR --> InstallPR
    InstallPR --> RunPR
    RunPR --> TestsPR
    TestsPR --> Compare
    Compare --> Fail
```

The benchmark workflow is defined in [.github/workflows/benchmarks.yaml:1-45]() and runs on pull requests and manual triggers. It:

1. Checks out the base branch at commit `${{ github.event.pull_request.base.sha }}`
2. Runs benchmarks with `--benchmark-autosave` to save baseline results
3. Checks out the PR branch (with `clean: false` to preserve benchmark data)
4. Runs benchmarks with `--benchmark-compare --benchmark-compare-fail=min:5%`
5. Fails the job if any benchmark regresses by more than 5%

Currently, only `test_init` and `test_help` benchmarks are run, located in `dvc/testing/benchmarks/`.

**Sources:** [.github/workflows/benchmarks.yaml:1-45]()

---

## Plugin Testing

DVC's plugin ecosystem (remote storage backends) is tested separately to ensure compatibility.

### Plugin Test Workflow

```mermaid
graph TB
    subgraph "Plugin Test Strategy"
        subgraph "Checkout Repositories"
            CheckoutDVC["Checkout DVC<br/>path: dvc"]
            CheckoutPlugin["Checkout plugin repo<br/>e.g., treeverse/dvc-s3"]
        end
        
        subgraph "Installation"
            InstallDVC["uv pip install ./dvc[testing]"]
            InstallPlugin["uv pip install -e ./$plugin[tests]"]
        end
        
        subgraph "Execution"
            RunTests["pytest -v -n=auto<br/>working-directory: $plugin"]
            Timeout["timeout-minutes: 15"]
        end
    end
    
    CheckoutDVC --> InstallDVC
    CheckoutPlugin --> InstallPlugin
    InstallDVC --> RunTests
    InstallPlugin --> RunTests
    RunTests --> Timeout
```

The plugin test workflow is defined in [.github/workflows/plugin_tests.yaml:1-56]() and:

- Runs on pull requests and manual triggers
- Currently tests `dvc-s3` plugin against the DVC PR branch
- Uses timeout of 45 minutes for the entire job
- Individual test execution times out after 15 minutes
- Runs tests with `pytest -v -n=auto` for parallel execution

The workflow matrix is configured for:
- **OS:** ubuntu-latest
- **Python:** 3.14
- **Plugins:** dvc-s3 (extensible to other plugins)

**Sources:** [.github/workflows/plugin_tests.yaml:1-56]()

---

## Security Analysis

CodeQL workflow provides automated security scanning for the DVC codebase.

### CodeQL Configuration

```mermaid
graph LR
    subgraph "CodeQL Analysis"
        Triggers["Triggers:<br/>Push to main<br/>PR to main<br/>Weekly schedule<br/>Manual dispatch"]
        
        subgraph "Analysis Steps"
            Checkout["actions/checkout@v6"]
            Initialize["codeql-action/init@v4<br/>language: python<br/>queries: security-extended"]
            Analyze["codeql-action/analyze@v4"]
        end
        
        subgraph "Security Checks"
            VulnScan["Vulnerability scanning"]
            CodeQuality["Code quality checks"]
            SecurityPatterns["Security anti-patterns"]
        end
    end
    
    Triggers --> Checkout
    Checkout --> Initialize
    Initialize --> Analyze
    Analyze --> VulnScan
    Analyze --> CodeQuality
    Analyze --> SecurityPatterns
```

The CodeQL workflow is defined in [.github/workflows/codeql.yml:1-41]() and runs:

- **On push** to the `main` branch
- **On pull requests** to the `main` branch  
- **Weekly** on a schedule (Tuesday at 19:32 UTC)
- **Manually** via workflow_dispatch

The analysis uses `security-extended` queries for comprehensive security scanning beyond the default query set.

**Permissions:**
- `actions: read` - Read workflow data
- `contents: read` - Read repository contents
- `security-events: write` - Write security alerts

**Sources:** [.github/workflows/codeql.yml:1-41]()

---

## Continuous Integration Configuration

### Job Dependencies and Gating

```mermaid
graph TB
    subgraph "Test Workflow Dependencies"
        LintJob["lint<br/>timeout: 10min"]
        TestsJob["tests<br/>timeout: 20min<br/>(40min for individual tests)"]
        CheckJob["check<br/>if: always()<br/>needs: tests"]
        NotifyJob["notify<br/>if: main && failure()<br/>needs: tests"]
    end
    
    subgraph "Check Job Logic"
        AllsGreen["re-actors/alls-green@release/v1"]
        VerifyAll["Verify all test jobs passed"]
    end
    
    subgraph "Notification"
        Slack["Slack webhook<br/>SLACK_WEBHOOK secret"]
        Message["'CI Failed on main :boom:'"]
    end
    
    LintJob -.-> CheckJob
    TestsJob --> CheckJob
    CheckJob --> AllsGreen
    AllsGreen --> VerifyAll
    TestsJob --> NotifyJob
    NotifyJob --> Slack
    Slack --> Message
```

The workflow uses a `check` job that runs regardless of test success/failure (`if: always()`) and uses the `alls-green` action to verify all required jobs passed. This is defined in [.github/workflows/tests.yaml:159-166]().

### Concurrency Control

All workflows use concurrency groups to prevent duplicate runs:

```yaml
concurrency:
  group: ${{ github.workflow }}-${{ github.head_ref || github.run_id }}
  cancel-in-progress: true
```

This configuration (seen in [.github/workflows/tests.yaml:11-13](), [.github/workflows/benchmarks.yaml:4-6](), [.github/workflows/plugin_tests.yaml:7-9]()) ensures:
- Multiple pushes to the same PR cancel previous runs
- Main branch pushes each get their own run ID

### Failure Notifications

When tests fail on the `main` branch, a Slack notification is sent:

```yaml
- name: Slack Notification
  uses: rtCamp/action-slack-notify@v2.3.3
  env:
    SLACK_WEBHOOK: ${{ secrets.SLACK_WEBHOOK }}
    SLACK_COLOR: ${{ job.status }}
    SLACK_MESSAGE: 'CI Failed on main :boom:'
    SLACK_TITLE: CI Status
    SLACK_USERNAME: DVC-CI
```

This is configured in [.github/workflows/tests.yaml:168-179]().

**Sources:** [.github/workflows/tests.yaml:11-13, 159-179](), [.github/workflows/benchmarks.yaml:4-6](), [.github/workflows/plugin_tests.yaml:7-9]()

---

## Package Management and Caching

### UV Package Manager Configuration

DVC's CI uses the `uv` package manager for fast, reproducible dependency installation.

```mermaid
graph LR
    subgraph "Package Installation"
        SetupUV["astral-sh/setup-uv@v7"]
        EnableCache["enable-cache: true"]
        CacheDep["cache-dependency-glob:<br/>pyproject.toml"]
        CacheSuffix["cache-suffix: Python version"]
        
        subgraph "Installation Commands"
            DevInstall["uv pip install -e '[dev]' --system"]
            TestsInstall["uv pip install -e '[tests]' --system"]
            LinkMode["UV_LINK_MODE:<br/>Windows: symlink<br/>Unix: hardlink"]
        end
    end
    
    SetupUV --> EnableCache
    EnableCache --> CacheDep
    CacheDep --> CacheSuffix
    CacheSuffix --> DevInstall
    CacheSuffix --> TestsInstall
    DevInstall --> LinkMode
    TestsInstall --> LinkMode
```

The uv configuration varies slightly between workflows:

**Test workflow** ([.github/workflows/tests.yaml:140-147]()):
```yaml
- uses: astral-sh/setup-uv@v7
  with:
    enable-cache: true
    cache-dependency-glob: pyproject.toml
    cache-suffix: ${{ matrix.pyv }}
- run: uv pip install -e ".[dev]" pytest-split --system
  env:
    UV_LINK_MODE: ${{ runner.os == 'Windows' && 'symlink' || 'hardlink' }}
```

**Lint workflow** ([.github/workflows/tests.yaml:36-42]()):
```yaml
- uses: astral-sh/setup-uv@v7
  with:
    enable-cache: true
    cache-dependency-glob: pyproject.toml
- run: uv pip install -e ".[dev]" --system
  env:
    UV_LINK_MODE: ${{ runner.os == 'Windows' && 'symlink' || 'hardlink' }}
```

The `UV_LINK_MODE` environment variable ensures proper file linking on Windows (which requires symlinks) versus Unix systems (which use hardlinks for better performance).

**Sources:** [.github/workflows/tests.yaml:36-42, 140-147](), [.github/workflows/benchmarks.yaml:26-30](), [.github/workflows/plugin_tests.yaml:41-45]()

---

## CI/CD Metrics and Monitoring

### Test Duration Tracking

Test durations are tracked and stored to optimize test splitting:

```
--durations=0 --durations-path=./.github/.test_durations
```

The durations file `.github/.test_durations` is used by `pytest-split` to intelligently distribute tests across groups using the `least_duration` algorithm, ensuring roughly equal execution time per group.

### Coverage Badge

The README displays a coverage badge linked to codecov.io:

```rst
|Coverage|

.. |Coverage| image:: https://codecov.io/gh/iterative/dvc/branch/main/graph/badge.svg
   :target: https://codecov.io/gh/iterative/dvc
   :alt: Codecov
```

This is defined in [README.rst:255-257]().

### CI Status Badge

The README displays the main CI status:

```rst
|CI|

.. |CI| image:: https://github.com/treeverse/dvc/actions/workflows/tests.yaml/badge.svg
   :target: https://github.com/treeverse/dvc/actions/workflows/tests.yaml
   :alt: GHA Tests
```

This is defined in [README.rst:243-245]().

**Sources:** [.github/workflows/tests.yaml:156](), [README.rst:243-245, 255-257]()

---

# Page: Building and Packaging

# Building and Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/benchmarks.yaml](.github/workflows/benchmarks.yaml)
- [.github/workflows/build.yaml](.github/workflows/build.yaml)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/plugin_tests.yaml](.github/workflows/plugin_tests.yaml)
- [.github/workflows/tests.yaml](.github/workflows/tests.yaml)
- [.gitignore](.gitignore)
- [CITATION.cff](CITATION.cff)
- [README.rst](README.rst)
- [dvc/__init__.py](dvc/__init__.py)
- [dvc/commands/init.py](dvc/commands/init.py)
- [dvc/repo/init.py](dvc/repo/init.py)
- [dvc/version.py](dvc/version.py)

</details>



This document describes DVC's build system, packaging process, and distribution mechanisms. It covers version management, the CI/CD build pipeline, PyPI publishing, and the various distribution channels through which DVC is made available to users.

For information about testing infrastructure and CI/CD testing workflows, see [Testing Infrastructure](#9.1). For details about package initialization and entry points, see [Package Initialization](#8.1) and [Entry Points and Integrations](#8.2).

## Version Management

DVC uses `setuptools-scm` for dynamic version management based on Git tags and commits. The version information is automatically generated during build and installation.

### Version Resolution

```mermaid
graph TB
    Git["Git Repository<br/>(tags and commits)"]
    SetuptoolsSCM["setuptools-scm<br/>(build-time)"]
    VersionFile["dvc/_version.py<br/>(generated)"]
    VersionModule["dvc/version.py"]
    Package["Installed Package"]
    
    Git --> SetuptoolsSCM
    SetuptoolsSCM --> VersionFile
    VersionFile --> VersionModule
    VersionModule --> Package
    
    VersionModule -->|"__version__"| API["Public API"]
    VersionModule -->|"version_tuple"| API
```

**Sources:** [dvc/version.py:1-7]()

The version module at [dvc/version.py:1-7]() attempts to import from `dvc._version`, which is generated during build. If the import fails (e.g., in development mode without a build), it falls back to `"UNKNOWN"`:

| Component | Type | Purpose |
|-----------|------|---------|
| `__version__` | str | Semantic version string (e.g., "3.0.0" or "3.0.0.dev123+gabc1234") |
| `version_tuple` | tuple | Parsed version components for programmatic comparison |
| `dvc._version` | Generated module | Created by setuptools-scm during build |

The version is made available through the main package at [dvc/__init__.py:9](), which exports both `__version__` and `version_tuple`.

**Sources:** [dvc/version.py:1-7](), [dvc/__init__.py:1-11]()

## Build Process

DVC uses a GitHub Actions workflow to build and verify packages before distribution. The build process is orchestrated through the `uv` tool for fast, modern Python packaging.

### Build Workflow

```mermaid
flowchart TD
    Trigger["Trigger Event<br/>(push/release/manual)"]
    Checkout["Checkout Repository<br/>(fetch-depth: 0)"]
    SetupPython["Setup Python 3.14"]
    SetupUV["Setup UV Tool"]
    
    CheckBranch{"Event == push<br/>AND branch == main?"}
    SetEnv["Set SETUPTOOLS_SCM_OVERRIDES_FOR_DVC<br/>local_scheme='no-local-version'"]
    
    CreateBuildFile["Create dvc/_build.py<br/>PKG = 'pip'"]
    Build["uv build"]
    Check["uv tool run twine check<br/>--strict dist/*"]
    Upload["Upload Artifact<br/>(name: Packages)"]
    
    Trigger --> Checkout
    Checkout --> SetupPython
    SetupPython --> SetupUV
    SetupUV --> CheckBranch
    
    CheckBranch -->|"Yes"| SetEnv
    CheckBranch -->|"No"| CreateBuildFile
    SetEnv --> CreateBuildFile
    
    CreateBuildFile --> Build
    Build --> Check
    Check --> Upload
```

**Sources:** [.github/workflows/build.yaml:17-48]()

### Build Steps Details

The build job at [.github/workflows/build.yaml:18-48]() performs the following operations:

1. **Repository Checkout**: Full history fetch (`fetch-depth: 0`) is required for setuptools-scm to determine the correct version from Git tags
2. **Local Version Omission**: For Test PyPI uploads from `main` branch, the local version identifier is omitted by setting `SETUPTOOLS_SCM_OVERRIDES_FOR_DVC` at [.github/workflows/build.yaml:33-34]()
3. **Build File Creation**: A `dvc/_build.py` file is created with `PKG = "pip"` at [.github/workflows/build.yaml:38](), which is imported by [dvc/__init__.py:8]()
4. **Package Build**: The `uv build` command generates both wheel and source distributions
5. **Package Verification**: `twine check --strict` validates package metadata and README rendering

**Sources:** [.github/workflows/build.yaml:18-48](), [dvc/__init__.py:8]()

## PyPI Publishing

DVC is published to two PyPI repositories: Test PyPI for development builds and production PyPI for releases.

### Publishing Workflow

```mermaid
graph TB
    BuildJob["build job<br/>(produces artifacts)"]
    
    subgraph TestPyPI["Test PyPI Publishing"]
        TestTrigger{"github.event.action == 'published'<br/>OR main branch push?"}
        TestDownload["Download Artifacts"]
        TestPublish["pypa/gh-action-pypi-publish<br/>repository-url: test.pypi.org"]
        TestPublish -->|"skip-existing: true"| TestComplete["Test PyPI Updated"]
    end
    
    subgraph PyPI["Production PyPI Publishing"]
        ProdTrigger{"github.event.action<br/>== 'published'?"}
        ProdDownload["Download Artifacts"]
        ProdPublish["pypa/gh-action-pypi-publish<br/>repository-url: pypi.org"]
        ProdPublish --> ProdComplete["PyPI Updated"]
    end
    
    BuildJob --> TestTrigger
    BuildJob --> ProdTrigger
    
    TestTrigger -->|"Yes"| TestDownload
    TestDownload --> TestPublish
    
    ProdTrigger -->|"Yes"| ProdDownload
    ProdDownload --> ProdPublish
```

**Sources:** [.github/workflows/build.yaml:50-96]()

### Publishing Jobs

| Job | Trigger Condition | Environment | Target Repository |
|-----|------------------|-------------|-------------------|
| `test-pypi-publish` | Published release OR push to `main` | `test-pypi` | `https://test.pypi.org/legacy/` |
| `pypi-publish` | Published release only | `pypi` | `https://pypi.org/simple` |

Both publishing jobs use OpenID Connect (OIDC) authentication via `id-token: write` permission at [.github/workflows/build.yaml:61]() and [.github/workflows/build.yaml:86](), eliminating the need for long-lived credentials.

The Test PyPI job includes `skip-existing: true` at [.github/workflows/build.yaml:73](), allowing repeated pushes to `main` without conflicts.

**Sources:** [.github/workflows/build.yaml:50-96]()

## Distribution Channels

DVC is distributed through multiple package managers and installation methods to support various operating systems and user preferences.

### Distribution Architecture

```mermaid
graph TB
    subgraph Source["Source Repository"]
        GitRepo["GitHub Repository<br/>treeverse/dvc"]
        Release["GitHub Release"]
    end
    
    subgraph BuildSystems["Build Systems"]
        PyPI["PyPI<br/>pip install dvc"]
        TestPyPI["Test PyPI<br/>Development builds"]
        Conda["conda-forge<br/>mamba install dvc"]
    end
    
    subgraph PlatformPackages["Platform Packages"]
        Snap["Snapcraft<br/>snap install dvc"]
        Brew["Homebrew<br/>brew install dvc"]
        Choco["Chocolatey<br/>choco install dvc"]
        DebRpm["deb/rpm packages<br/>apt/yum install dvc"]
    end
    
    subgraph Integration["Integration"]
        VSCode["VS Code Extension"]
        FSSpec["fsspec.specs entry point"]
        UPath["universal_pathlib entry point"]
    end
    
    GitRepo --> Release
    Release --> PyPI
    Release --> TestPyPI
    Release --> Conda
    Release --> Snap
    Release --> Brew
    Release --> Choco
    Release --> DebRpm
    
    PyPI --> VSCode
    PyPI --> FSSpec
    PyPI --> UPath
```

**Sources:** [README.rst:106-196]()

### Installation Methods

DVC supports the following installation channels documented in [README.rst:106-196]():

| Channel | Command | Platform | Update Mechanism |
|---------|---------|----------|------------------|
| **PyPI** | `pip install dvc` | Cross-platform | `pip install --upgrade dvc` |
| **Conda** | `mamba install -c conda-forge dvc` | Cross-platform | `mamba update dvc` |
| **Snap** | `snap install dvc --classic` | Linux | Automatic updates |
| **Homebrew** | `brew install dvc` | macOS | `brew upgrade dvc` |
| **Chocolatey** | `choco install dvc` | Windows | `choco upgrade dvc` |
| **APT** | `apt install dvc` | Debian/Ubuntu | `apt update && apt upgrade dvc` |
| **YUM** | `yum install dvc` | Fedora/CentOS | `yum update dvc` |

### Snap Distribution Channels

Snapcraft provides three release channels at [README.rst:119-122]():

- **Stable**: `snap install dvc --classic` - Latest tagged release
- **Beta**: `snap install dvc --classic --beta` - Release candidates
- **Edge**: `snap install dvc --classic --edge` - Latest `main` branch

**Sources:** [README.rst:106-196]()

## Package Build Files

The build process creates and manages several files in the package structure.

### Build Artifacts

```mermaid
graph TB
    subgraph Generated["Generated During Build"]
        BuildPy["dvc/_build.py<br/>PKG = 'pip'"]
        VersionPy["dvc/_version.py<br/>(setuptools-scm)"]
        EggInfo["dvc.egg-info/<br/>(metadata)"]
    end
    
    subgraph Ignored["Ignored by Git"]
        BuildDir["build/"]
        DistDir["dist/"]
        EggDir["*.egg-info/"]
        Eggs[".eggs"]
    end
    
    subgraph Distributed["Distributed Artifacts"]
        Wheel["dvc-X.Y.Z-py3-none-any.whl"]
        Tarball["dvc-X.Y.Z.tar.gz"]
    end
    
    BuildPy --> DistDir
    VersionPy --> DistDir
    EggInfo --> DistDir
    
    DistDir --> Wheel
    DistDir --> Tarball
    
    BuildDir -.->|".gitignore"| Ignored
    DistDir -.->|".gitignore"| Ignored
    EggDir -.->|".gitignore"| Ignored
    Eggs -.->|".gitignore"| Ignored
```

**Sources:** [.gitignore:15-19](), [.github/workflows/build.yaml:36-39]()

The `.gitignore` file at [.gitignore:15-19]() excludes build artifacts:

- `build/` - Temporary build directory
- `dist/` - Distribution packages (wheels and source distributions)
- `*.egg-info/` - Package metadata directories
- `.eggs` - Legacy egg format

Additionally, `dvc/_version.py` is ignored at [.gitignore:46]() since it's generated by setuptools-scm.

**Sources:** [.gitignore:15-19](), [.gitignore:46]()

## Release Process

The release workflow is triggered by GitHub release events and coordinates both Test PyPI and production PyPI publishing.

### Release Trigger Flow

```mermaid
sequenceDiagram
    participant Maintainer
    participant GitHub
    participant BuildJob as "build job"
    participant TestPyPI as "test-pypi-publish"
    participant PyPI as "pypi-publish"
    participant Users
    
    Maintainer->>GitHub: Create Release<br/>(tag version)
    GitHub->>BuildJob: Trigger on release.published
    
    BuildJob->>BuildJob: Checkout with full history
    BuildJob->>BuildJob: Setup Python & UV
    BuildJob->>BuildJob: Create dvc/_build.py
    BuildJob->>BuildJob: uv build
    BuildJob->>BuildJob: twine check --strict
    BuildJob->>BuildJob: Upload artifacts
    
    BuildJob->>TestPyPI: needs: build
    TestPyPI->>TestPyPI: Download artifacts
    TestPyPI->>TestPyPI: Publish to test.pypi.org
    
    BuildJob->>PyPI: needs: build
    PyPI->>PyPI: Download artifacts
    PyPI->>PyPI: Publish to pypi.org
    
    PyPI->>Users: Package available<br/>pip install dvc
```

**Sources:** [.github/workflows/build.yaml:1-96]()

### Version Scheme

The version scheme follows semantic versioning with setuptools-scm conventions:

| Build Type | Version Format | Example | Local Scheme |
|-----------|---------------|---------|--------------|
| **Tagged Release** | `MAJOR.MINOR.PATCH` | `3.0.0` | None |
| **Development (main)** | `MAJOR.MINOR.PATCH.devN+gHASH` | `3.0.1.dev42+gabc1234` | None (overridden) |
| **Development (local)** | `MAJOR.MINOR.PATCH.devN+gHASH.dirty` | `3.0.1.dev42+gabc1234.d20230101` | Node and timestamp |

For Test PyPI uploads from `main`, the environment variable `SETUPTOOLS_SCM_OVERRIDES_FOR_DVC` at [.github/workflows/build.yaml:34]() sets `local_scheme="no-local-version"` to produce version strings compatible with PyPI's requirements.

**Sources:** [.github/workflows/build.yaml:32-34]()

## Optional Dependencies

DVC packages support optional dependencies for different remote storage backends. These are specified during installation and build into separate distribution packages.

### Optional Dependency Groups

| Dependency Group | Purpose | Example Packages |
|-----------------|---------|------------------|
| `s3` | AWS S3 storage | `boto3`, `s3fs` |
| `gs` | Google Cloud Storage | `gcsfs` |
| `azure` | Azure Blob Storage | `azure-storage-blob` |
| `ssh` | SSH/SFTP remotes | `paramiko` |
| `oss` | Alibaba Cloud OSS | `ossfs` |
| `gdrive` | Google Drive | `pydrive2` |
| `hdfs` | Hadoop HDFS | `pyarrow` |
| `webdav` | WebDAV servers | `webdavclient3` |
| `all` | All remote backends | All of the above |
| `dev` | Development tools | `pytest`, `mypy`, etc. |
| `tests` | Testing dependencies | `pytest`, `pytest-cov`, etc. |

These are documented in [README.rst:152-164]() and can be installed with syntax like:
```bash
pip install 'dvc[s3]'
pip install 'dvc[s3,gs,azure]'
pip install 'dvc[all]'
```

**Sources:** [README.rst:152-164]()

## Development Installation

For development work, DVC can be installed in editable mode with development dependencies.

### Development Build Flow

```mermaid
graph LR
    Clone["git clone<br/>github.com/treeverse/dvc"]
    InstallUV["pip install uv"]
    InstallDev["uv pip install -e '.[dev]'<br/>--system"]
    
    subgraph DevTools["Development Tools Available"]
        PreCommit["pre-commit hooks"]
        Pytest["pytest"]
        Mypy["mypy"]
        Linters["ruff, pylint"]
    end
    
    Clone --> InstallUV
    InstallUV --> InstallDev
    InstallDev --> DevTools
```

**Sources:** [README.rst:166-170](), [.github/workflows/tests.yaml:40]()

The development installation command from [README.rst:166-170]():
```bash
pip install "dvc @ git+https://github.com/treeverse/dvc"
```

For local development with test dependencies, as used in CI at [.github/workflows/tests.yaml:40]():
```bash
uv pip install -e ".[dev]" --system
```

The `UV_LINK_MODE` environment variable at [.github/workflows/tests.yaml:42]() configures whether to use symlinks (Windows) or hardlinks (Unix) for package installation.

**Sources:** [README.rst:166-170](), [.github/workflows/tests.yaml:36-42]()