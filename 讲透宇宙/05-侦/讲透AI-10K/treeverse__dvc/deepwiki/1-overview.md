<!-- source: DeepWiki mcp.deepwiki.com · repo treeverse/dvc · page 1 Overview · fetched 2026-11-19 -->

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

