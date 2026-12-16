<!-- source: DeepWiki mcp.deepwiki.com · repo treeverse/dvc · page 2 Core Architecture · fetched 2026-11-19 -->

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

