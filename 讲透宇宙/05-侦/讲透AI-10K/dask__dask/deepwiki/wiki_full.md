# Page: Dask Overview

# Dask Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.rst](README.rst)
- [dask/__init__.py](dask/__init__.py)
- [dask/base.py](dask/base.py)
- [dask/dataframe/dask_expr/io/tests/test_delayed.py](dask/dataframe/dask_expr/io/tests/test_delayed.py)
- [dask/delayed.py](dask/delayed.py)
- [dask/tests/test_base.py](dask/tests/test_base.py)
- [dask/tests/test_delayed.py](dask/tests/test_delayed.py)
- [docs/release-procedure.md](docs/release-procedure.md)
- [docs/source/10-minutes-to-dask.rst](docs/source/10-minutes-to-dask.rst)
- [docs/source/best-practices.rst](docs/source/best-practices.rst)
- [docs/source/delayed-best-practices.rst](docs/source/delayed-best-practices.rst)
- [docs/source/delayed.rst](docs/source/delayed.rst)
- [docs/source/deploying-kubernetes.rst](docs/source/deploying-kubernetes.rst)
- [docs/source/gpu.rst](docs/source/gpu.rst)
- [docs/source/how-to/connect-to-remote-data.rst](docs/source/how-to/connect-to-remote-data.rst)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/install.rst](docs/source/install.rst)
- [docs/source/user-interfaces.rst](docs/source/user-interfaces.rst)

</details>



## Purpose and Scope

This document provides a high-level introduction to Dask, a parallel computing library for Python. Dask enables parallelization of existing Python code through lazy evaluation and task graph execution. This page covers the fundamental architecture, collection types, and execution model that form the foundation of the system.

For detailed information about specific subsystems, see:
- Configuration and dependencies: [Configuration and Build System](#1.1)
- Task graph internals: [Task Graph Representation](#2.1)
- DataFrame operations: [DataFrame](#3.1)
- Array operations: [Array](#3.2)
- Bag operations: [Bag](#3.3)

## What is Dask?

Dask is a flexible parallel computing library that provides:
- **Parallel collections** that mimic familiar APIs (NumPy, Pandas) [docs/source/index.rst:76-190]()
- **Lazy evaluation** through task graph construction [docs/source/delayed.rst:78-81]()
- **Multiple scheduler backends** (threads, processes, distributed clusters) [dask/base.py:18-24]()
- **Automatic optimization** of computational workflows [dask/base.py:540-599]()

The library is designed to scale from single machines to large distributed clusters while maintaining a familiar Python API [docs/source/index.rst:10-14]().

**Sources:** [dask/base.py:1-70](), [docs/source/index.rst:1-190]()

## High-Level Architecture

```mermaid
graph TB
    subgraph "User API Layer"
        DF["dask.dataframe<br/>DataFrame/Series"]
        ARR["dask.array<br/>Array"]
        BAG["dask.bag<br/>Bag"]
        DELAYED["dask.delayed<br/>@delayed decorator"]
    end
    
    subgraph "Core Infrastructure"
        BASE["dask.base<br/>DaskMethodsMixin<br/>compute/persist"]
        HLG["HighLevelGraph<br/>Layer abstraction"]
        DELAYED_CORE["dask.delayed.Delayed<br/>Lazy object"]
    end
    
    subgraph "Optimization"
        EXPR["dask._expr.Expr<br/>Logical expressions"]
        OPT["dask.base.optimize<br/>Graph simplification"]
    end
    
    subgraph "Execution"
        SCHED["dask.base.get_scheduler<br/>Scheduler selection"]
        THREADS["dask.threaded.get<br/>Thread pool"]
        LOCAL["dask.local.get_sync<br/>Synchronous"]
        DIST["distributed.Client<br/>Distributed cluster"]
    end
    
    DF --> BASE
    ARR --> BASE
    BAG --> BASE
    DELAYED --> BASE
    
    BASE --> HLG
    BASE --> EXPR
    
    HLG --> OPT
    EXPR --> OPT
    
    OPT --> SCHED
    
    SCHED --> THREADS
    SCHED --> LOCAL
    SCHED --> DIST
```

**Architecture Components**

| Layer | Purpose | Key Modules |
|-------|---------|-------------|
| User API | High-level interfaces mimicking NumPy/Pandas | `dask.dataframe`, `dask.array`, `dask.bag`, `dask.delayed` |
| Core Infrastructure | Shared functionality across collections | `dask.base`, `dask.highlevelgraph`, `dask.delayed` |
| Optimization | Graph simplification and query planning | `dask._expr`, `dask.base.optimize` |
| Execution | Task scheduling and parallel execution | `dask.threaded`, `dask.local`, `distributed` |

**Sources:** [dask/base.py:50-68](), [dask/delayed.py:48-59](), [dask/__init__.py:4-24]()

## Collection Types

Dask provides three primary collection types, each designed for different data structures and use cases:

```mermaid
graph LR
    subgraph "Collection Types [Code Entities]"
        DF["dask.dataframe.DataFrame<br/>Tabular data"]
        ARR["dask.array.Array<br/>N-dimensional arrays"]
        BAG["dask.bag.Bag<br/>Unordered collections"]
    end
    
    subgraph "Natural Language Concepts"
        TABULAR["Pandas-like<br/>CSV/Parquet/SQL"]
        NDARRAY["NumPy-like<br/>Scientific computing"]
        SEMI["Iterators<br/>JSON/Text logs"]
    end
    
    DF --- TABULAR
    ARR --- NDARRAY
    BAG --- SEMI
```

### Collection Characteristics

| Collection | Data Structure | Partitioning | Typical Operations |
|------------|----------------|--------------|-------------------|
| **DataFrame** | 2D tabular with named columns | Row-wise partitions | `groupby`, `merge`, `join` [docs/source/index.rst:76-104]() |
| **Array** | N-dimensional numeric arrays | Multi-dimensional chunks | Element-wise ops, reductions [docs/source/index.rst:116-142]() |
| **Bag** | Unordered sequences | 1D partitions | `map`, `filter`, `fold` [docs/source/index.rst:178-190]() |

### Common Interface: DaskMethodsMixin

All Dask collections inherit from `DaskMethodsMixin` [dask/base.py:255](), providing a uniform interface:

```python
# Common methods defined in dask/base.py
collection.compute()      # Trigger execution [dask/base.py:302]()
collection.persist()      # Compute and keep in memory [dask/base.py:312]()
collection.visualize()    # Display task graph [dask/base.py:354]()
```

**Sources:** [dask/base.py:255-395](), [docs/source/index.rst:74-192]()

## Lazy Evaluation and Task Graphs

Dask uses **lazy evaluation**: operations build a task graph rather than executing immediately [docs/source/delayed.rst:78-81](). Computation occurs only when requested via `compute()` or `persist()`.

```mermaid
graph TB
    subgraph "Task Graph Construction"
        HLG["dask.highlevelgraph.HighLevelGraph"]
        ML["dask.highlevelgraph.MaterializedLayer"]
        TASK["dask._task_spec.Task"]
    end
    
    subgraph "Logical Mapping"
        DELAYED_OBJ["dask.delayed.Delayed<br/>(Logical Node)"]
        GRAPH_NODE["dask.core.istask<br/>(Physical Task)"]
    end
    
    HLG --> ML
    ML --> TASK
    DELAYED_OBJ -.-> TASK
```

### Key Concepts

**HighLevelGraph**: Container for multiple `Layer` objects representing different computation stages [dask/delayed.py:36-37]().

**Task**: A unit of computation represented as a function call with arguments [dask/core.py:22]().

**Delayed**: Decorator and class that converts regular Python functions into lazy Dask operations [dask/delayed.py:48-49]().

**Sources:** [dask/delayed.py:166-191](), [dask/base.py:207-236](), [docs/source/delayed.rst:103-110]()

## The Execution Model

### Core Operations

Dask provides three primary operations for interacting with lazy computations:

- **`compute(*args, **kwargs)`**: Executes collections and returns in-memory results [dask/base.py:602]().
- **`persist(*args, **kwargs)`**: Computes collections but keeps results as Dask objects for further lazy operations [dask/base.py:312]().
- **`optimize(*args, **kwargs)`**: Returns collections with simplified task graphs without executing them [dask/base.py:540]().

**Sources:** [dask/base.py:540-782]()

### Scheduler Selection

Dask selects a scheduler based on the collection type and global configuration:

| Scheduler | Module | Description |
|-----------|--------|-------------|
| `threads` | `dask.threaded` | Default for Array/DataFrame; good for GIL-releasing code [dask/delayed.py:51]() |
| `synchronous` | `dask.local` | Single-threaded; useful for debugging [dask/__init__.py:24]() |
| `distributed` | `distributed` | Advanced scheduler for local or remote clusters [dask/base.py:35-47]() |

**Sources:** [dask/base.py:35-47](), [dask/delayed.py:51](), [dask/local.py:24]()

## Core Dependencies

Dask maintains a minimal core with optional extras for specific collections:

- **Core**: `toolz`, `fsspec`, `cloudpickle`, `packaging`, `pyyaml` [pyproject.toml:33-47]().
- **DataFrame**: `pandas`, `numpy`, `pyarrow` [pyproject.toml:55-60]().
- **Array**: `numpy` [pyproject.toml:50-53]().

For details on the build system and environment setup, see [Configuration and Build System](#1.1).

**Sources:** [pyproject.toml:33-73](), [docs/source/install.rst:40-87]()

## Configuration System

Dask uses a hierarchical configuration system accessible via `dask.config` [dask/base.py:18](). This handles settings like the default scheduler and collection-specific behaviors like `dataframe.query-planning`.

For a full list of configuration options, see [Configuration and Build System](#1.1).

**Sources:** [dask/base.py:18-20](), [docs/source/install.rst:97-128]()

---

# Page: Configuration and Build System

# Configuration and Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [conftest.py](conftest.py)
- [continuous_integration/recipe/meta.yaml](continuous_integration/recipe/meta.yaml)
- [dask/__init__.py](dask/__init__.py)
- [dask/config.py](dask/config.py)
- [dask/dask-schema.yaml](dask/dask-schema.yaml)
- [dask/dask.yaml](dask/dask.yaml)
- [dask/rewrite.py](dask/rewrite.py)
- [dask/tests/test_config.py](dask/tests/test_config.py)
- [dask/tests/test_rewrite.py](dask/tests/test_rewrite.py)
- [docs/release-procedure.md](docs/release-procedure.md)
- [docs/source/changelog.rst](docs/source/changelog.rst)
- [docs/source/configuration.rst](docs/source/configuration.rst)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/install.rst](docs/source/install.rst)
- [pyproject.toml](pyproject.toml)

</details>



This page documents the build system, dependency management, configuration infrastructure, and versioning strategies for the Dask codebase.

## Build System and Metadata

Dask uses `setuptools` as its build backend and `setuptools-scm` for dynamic version management [pyproject.toml:1-3](). The project metadata is defined in `pyproject.toml`, which specifies the package name, maintainers, and licensing (BSD-3-Clause) [pyproject.toml:5-13]().

### Build Infrastructure Diagram

```mermaid
graph LR
    subgraph "Build Tools"
        SCM["setuptools-scm"]
        Setuptools["setuptools >= 80"]
    end

    subgraph "Metadata Source"
        PyProject["pyproject.toml"]
        Git["Git Tags/Commits"]
    end

    subgraph "Output"
        VersionFile["dask/_version.py"]
        Sdist["Source Distribution"]
        Wheel["Binary Wheel"]
    end

    SCM --> |"reads"| Git
    SCM --> |"generates"| VersionFile
    Setuptools --> |"reads"| PyProject
    Setuptools --> |"reads"| VersionFile
    Setuptools --> |"produces"| Sdist
    Setuptools --> |"produces"| Wheel
```
Sources: [pyproject.toml:1-3](), [pyproject.toml:146-149]()

## Python Version Support

Dask maintains support for modern Python versions, with a minimum requirement of Python 3.10 [pyproject.toml:34]().

*   **Supported Versions:** 3.10, 3.11, 3.12, 3.13 [pyproject.toml:23-26]().
*   **Experimental Support:** Preliminary support for Python 3.14 and Free Threading (3.14t) has been introduced to track upstream development [docs/source/changelog.rst:16](), [pyproject.toml:27-28]().

## Dependencies

Dependencies are categorized into core requirements and optional extras to allow for minimal installations.

### Core Dependencies
Core dependencies are required for the basic task scheduling engine [pyproject.toml:35-51]():
*   `click >= 8.1` (CLI support)
*   `cloudpickle >= 3.0.0` (Object serialization)
*   `fsspec >= 2021.09.0` (Filesystem abstraction)
*   `packaging >= 20.0`
*   `partd >= 1.4.0` (Shuffling/Disk access)
*   `pyyaml >= 5.4.1` (Configuration parsing)
*   `toolz >= 0.12.0` (Functional utilities)

### Optional Extras
Users can install specific feature sets using the `[extra]` syntax [pyproject.toml:54-83]():
*   `array`: Requires `numpy >= 1.24`.
*   `dataframe`: Requires `pandas >= 2.0` and `pyarrow >= 16.0`.
*   `distributed`: Pins a specific version of the `distributed` library.
*   `diagnostics`: Requires `bokeh` and `jinja2`.
*   `complete`: Installs all standard collections and distributed components.

Sources: [pyproject.toml:35-83](), [docs/source/install.rst:40-66]()

## Configuration System Implementation

The configuration system in `dask/config.py` manages a global nested dictionary that controls library behavior.

### Configuration Loading Flow

```mermaid
graph TD
    Start(["Start Dask"]) --> Default["Load Hardcoded Defaults"]
    Default --> Yaml["Collect YAML Files\n(System -> User -> DASK_CONFIG)"]
    Yaml --> Env["Collect Environment Variables\n(DASK_*)"]
    Env --> Runtime["Apply Runtime dask.config.set()"]
    Runtime --> FinalConfig[("global_config dict")]

    subgraph "File Search Paths"
        P1["/etc/dask"]
        P2["sys.prefix/etc/dask"]
        P3["~/.config/dask"]
    end
    Yaml --- P1
    Yaml --- P2
    Yaml --- P3
```
Sources: [dask/config.py:21-42](), [dask/config.py:209-245](), [docs/source/configuration.rst:77-90]()

### Key Configuration Entities
*   `global_config`: The primary dictionary holding all active settings [dask/config.py:50-51]().
*   `update()`: Merges new settings into the existing config, handling nested dictionaries and key canonicalization (hyphens vs underscores) [dask/config.py:83-150]().
*   `canonical_name()`: Standardizes keys so that `temporary-directory` and `temporary_directory` are treated as the same entity [dask/config.py:60-80]().
*   `collect_env()`: Parses environment variables starting with `DASK_`, converting double underscores (e.g., `DASK_ARRAY__CHUNK_SIZE`) into nested dictionary structures [dask/config.py:247-280]().

### Important Configuration Options
| Key | Default | Description |
| :--- | :--- | :--- |
| `dataframe.query-planning` | `null` | Enables the `dask-expr` query optimizer for DataFrames [dask/dask.yaml:19](). |
| `dataframe.backend` | `"pandas"` | Specifies the underlying library for partition data [dask/dask.yaml:10](). |
| `array.chunk-size` | `"128MiB"` | The target size for Dask Array chunks [dask/dask.yaml:23](). |
| `optimization.tune.active` | `true` | Enables/disables partition fusion and tuning optimizations [dask/dask.yaml:37-38](). |

Sources: [dask/dask.yaml:1-47](), [dask/dask-schema.yaml:1-220]()

## Version Management and Release Procedure

Dask uses a calendar-based versioning scheme (e.g., `2026.3.0`).

### Implementation
The version is managed dynamically:
1.  `setuptools-scm` calculates the version based on Git tags during build [pyproject.toml:146-149]().
2.  The result is written to `dask/_version.py` [pyproject.toml:147]().
3.  `dask/__init__.py` imports `__version__` from this generated file [dask/__init__.py:6-12]().

### Release Steps
The release process involves:
1.  Updating `docs/source/changelog.rst` with highlights and PR lists [docs/release-procedure.md:12-25]().
2.  Syncing versions between `dask` and `distributed` in their respective `pyproject.toml` files [docs/release-procedure.md:26-31]().
3.  Tagging the commit and pushing to GitHub [docs/release-procedure.md:36-43]().
4.  Uploading the source distribution and wheel to PyPI using `twine` [docs/release-procedure.md:45-50]().

Sources: [dask/_version.py:1-10](), [dask/__init__.py:6-12](), [docs/release-procedure.md:5-50]()

---

# Page: Core Execution Engine

# Core Execution Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dask/_task_spec.py](dask/_task_spec.py)
- [dask/base.py](dask/base.py)
- [dask/core.py](dask/core.py)
- [dask/dataframe/dask_expr/io/tests/test_delayed.py](dask/dataframe/dask_expr/io/tests/test_delayed.py)
- [dask/delayed.py](dask/delayed.py)
- [dask/optimization.py](dask/optimization.py)
- [dask/tests/test_base.py](dask/tests/test_base.py)
- [dask/tests/test_core.py](dask/tests/test_core.py)
- [dask/tests/test_delayed.py](dask/tests/test_delayed.py)
- [dask/tests/test_optimization.py](dask/tests/test_optimization.py)
- [dask/tests/test_task_spec.py](dask/tests/test_task_spec.py)
- [dask/tests/test_utils_test.py](dask/tests/test_utils_test.py)
- [dask/utils_test.py](dask/utils_test.py)

</details>



## Purpose and Scope

This page documents Dask's core execution engine, which provides the foundation for lazy evaluation and task execution across all Dask collection types. The engine manages task graph construction, optimization, and execution through configurable schedulers.

For details on specific aspects:
- Task graph representation and layers → [Task Graph Representation](#2.1)
- Compute and persist operations → [Compute and Persist Operations](#2.2)
- Optimization strategies → [Optimization Framework](#2.3)

## Architecture Overview

The core execution engine sits between user-facing collections and the actual execution backends, coordinating graph construction, optimization, and scheduler selection.

### System Components

```mermaid
graph TB
    subgraph "User Collections"
        DF["DataFrame"]
        ARR["Array"]
        BAG["Bag"]
        DEL["Delayed"]
    end
    
    subgraph "Core Execution Layer"
        MIXIN["DaskMethodsMixin<br/>compute(), persist()"]
        HLG["HighLevelGraph<br/>Layered graph structure"]
        EXPR["collections_to_expr()<br/>Expression conversion"]
    end
    
    subgraph "Optimization"
        OPT["optimize()<br/>Graph optimization"]
        FUSE["Graph fusion"]
        CULL["Graph culling"]
    end
    
    subgraph "Execution"
        SCHED["get_scheduler()<br/>Scheduler selection"]
        SYNC["synchronous"]
        THREAD["threads"]
        PROC["processes"]
        DIST["distributed"]
    end
    
    DF --> MIXIN
    ARR --> MIXIN
    BAG --> MIXIN
    DEL --> MIXIN
    
    MIXIN --> HLG
    HLG --> EXPR
    EXPR --> OPT
    OPT --> FUSE
    OPT --> CULL
    
    OPT --> SCHED
    SCHED --> SYNC
    SCHED --> THREAD
    SCHED --> PROC
    SCHED --> DIST
```

Sources: [dask/base.py:1-1200](), [dask/highlevelgraph.py:1-1000]()

## DaskMethodsMixin: The Collection Interface

All Dask collections inherit from `DaskMethodsMixin`, which provides the standard interface for lazy evaluation and execution.

### Core Methods

The mixin defines three fundamental operations:

| Method | Purpose | Returns | Blocking |
|--------|---------|---------|----------|
| `compute()` | Execute graph, return concrete result | In-memory data (numpy array, pandas dataframe, etc.) | Yes |
| `persist()` | Execute graph, keep in lazy form | New collection with computed backing | Depends on scheduler |
| `visualize()` | Render task graph | IPython display object or file | No |

**Implementation Details:**

The `DaskMethodsMixin` class at [dask/base.py:255-395]() provides:

1. **`compute(**kwargs)`** at [dask/base.py:354-379]()
   - Calls the module-level `compute()` function with `traverse=False`
   - Converts lazy collection to in-memory result
   - All data must fit in memory

2. **`persist(**kwargs)`** at [dask/base.py:312-352]()
   - Returns a new collection backed by computed results
   - With distributed scheduler: returns immediately with Futures
   - With synchronous scheduler: blocks until complete

3. **`visualize(filename, optimize_graph=False, **kwargs)`** at [dask/base.py:260-310]()
   - Generates graphviz visualization of task graph
   - Optionally applies optimization before rendering

### Collection Lifecycle

```mermaid
graph LR
    CREATE["Collection Created<br/>(lazy)"]
    BUILD["Operations Build<br/>Task Graph"]
    PERSIST["persist()<br/>(optional)"]
    COMPUTE["compute()"]
    RESULT["In-Memory Result"]
    
    CREATE --> BUILD
    BUILD --> PERSIST
    PERSIST --> COMPUTE
    BUILD --> COMPUTE
    COMPUTE --> RESULT
```

Sources: [dask/base.py:255-395]()

## Module-Level Compute and Persist

The module-level `compute()` and `persist()` functions coordinate execution of multiple collections simultaneously, enabling shared optimization across common subgraphs.

### compute(*args, traverse=True, optimize_graph=True, scheduler=None, **kwargs)

Defined at [dask/base.py:602-688](), this function orchestrates the complete execution flow:

1. **Unpacks collections** from nested Python structures via `unpack_collections()` [dask/base.py:652]()
2. **Converts to expressions** using `collections_to_expr()` [dask/base.py:663]()
3. **Optimizes** the combined expression graph [dask/base.py:683]()
4. **Selects scheduler** via `get_scheduler()` [dask/base.py:656-660]()
5. **Executes** and **repacks** results into original structure [dask/base.py:686-688]()

### Execution Flow Diagram

```mermaid
graph TB
    INPUT["compute(a, b, c)"]
    UNPACK["unpack_collections()"]
    CONVERT["collections_to_expr()"]
    FINALIZE["FinalizeCompute(expr)"]
    OPTIMIZE["expr.optimize()"]
    SCHEDULE["get_scheduler()"]
    EXECUTE["schedule(expr, keys)"]
    REPACK["repack(results)"]
    OUTPUT["(result_a, result_b, result_c)"]
    
    INPUT --> UNPACK
    UNPACK --> CONVERT
    CONVERT --> FINALIZE
    FINALIZE --> OPTIMIZE
    OPTIMIZE --> SCHEDULE
    SCHEDULE --> EXECUTE
    EXECUTE --> REPACK
    REPACK --> OUTPUT
```

**Key Features:**

- **Shared optimization**: Multiple collections with common subgraphs are optimized together, avoiding redundant computation
- **Nested structure preservation**: Input structure (lists, dicts, tuples) is preserved in output
- **Traverse parameter**: Controls whether to search nested structures for Dask objects [dask/base.py:619-622]()

Sources: [dask/base.py:602-688](), [dask/tests/test_base.py:522-534]()

### persist(*args, traverse=True, optimize_graph=True, scheduler=None, **kwargs)

Defined at [dask/base.py:933-1030](), this function:

1. **Unpacks collections** [dask/base.py:993]()
2. **Selects scheduler** [dask/base.py:997]()
3. **Handles distributed client** specially [dask/base.py:999-1014]()
4. **Optimizes expression** [dask/base.py:1016-1017]()
5. **Executes** via scheduler [dask/base.py:1025-1026]()
6. **Rebuilds collections** using `__dask_postpersist__()` [dask/base.py:1018-1023]()

**Behavior differences by scheduler:**

| Scheduler | Behavior | Return Type |
|-----------|----------|-------------|
| `distributed` | Non-blocking, submits to cluster | Collection backed by Futures |
| `threads`, `processes` | Blocking, computes locally | Collection backed by concrete data |
| `sync` | Blocking, single-threaded | Collection backed by concrete data |

Sources: [dask/base.py:933-1030](), [dask/tests/test_base.py:690-708]()

## Scheduler Selection

The `get_scheduler()` function determines which execution backend to use through a priority-based selection process.

### Selection Priority

Defined at [dask/base.py:1050-1117](), the selection follows this priority:

```mermaid
graph TD
    START["get_scheduler()"]
    
    PARAM{"scheduler<br/>parameter?"}
    CLIENT{"Active<br/>distributed<br/>client?"}
    CONFIG{"Config<br/>scheduler<br/>set?"}
    COLLECTION{"Collection<br/>has default?"}
    DEFAULT["Return None"]
    
    START --> PARAM
    PARAM -->|Yes| RETURN_PARAM["Return scheduler"]
    PARAM -->|No| CLIENT
    CLIENT -->|Yes| RETURN_CLIENT["Return client.get"]
    CLIENT -->|No| CONFIG
    CONFIG -->|Yes| RETURN_CONFIG["Return config scheduler"]
    CONFIG -->|No| COLLECTION
    COLLECTION -->|Yes| RETURN_COLL["Return cls.__dask_scheduler__"]
    COLLECTION -->|No| DEFAULT
```

**Named Schedulers:**

The `named_schedulers` dictionary at [dask/base.py:1050-1055]() maps string names to implementations:

| Name | Implementation | Module |
|------|---------------|--------|
| `"sync"` or `"synchronous"` | `local.get_sync` | `dask.local` |
| `"threads"` | `threaded.get` | `dask.threaded` |
| `"processes"` | `multiprocessing.get` | `dask.multiprocessing` |

When a distributed client is active, it's automatically detected via [dask/base.py:36-48]().

Sources: [dask/base.py:1050-1117](), [dask/tests/test_base.py:907-916]()

## Expression Conversion

The `collections_to_expr()` function converts Dask collections into a unified expression representation for optimization.

### Conversion Process

Defined at [dask/base.py:414-453](), this function:

1. **Accepts multiple collections** as input [dask/base.py:433-436]()
2. **Detects collection types**:
   - Collections with `expr` attribute use it directly [dask/base.py:448]()
   - `Delayed` objects wrapped in `HLGExpr` [dask/base.py:445-446]()
   - Other collections wrapped in `HLGExpr.from_collection()` [dask/base.py:446]()
3. **Returns `_ExprSequence`** for multiple collections [dask/base.py:450-451]()

**Integration with compute flow:**

From [dask/base.py:661-664]():
```python
expr = collections_to_expr(collections, optimize_graph)
expr = FinalizeCompute(expr)
```

The `FinalizeCompute` wrapper ensures that collections are properly reduced to single output keys for execution.

Sources: [dask/base.py:414-453](), [dask/base.py:661-664]()

## Graph Unpacking and Repacking

The `unpack_collections()` function extracts Dask collections from nested Python structures while preserving their structure for later reconstruction.

### Unpacking Process

Defined at [dask/base.py:456-537](), the function:

1. **Traverses nested structures** (lists, tuples, dicts, sets, dataclasses, namedtuples)
2. **Extracts Dask collections** into a flat list
3. **Builds repack graph** using `_task_spec` primitives to reconstruct original structure
4. **Returns `(collections, repack_fn)`** tuple

### Structure Preservation Diagram

```mermaid
graph TB
    INPUT["{'a': dask_obj,<br/>'b': [1, 2, dask_obj2]}"]
    
    UNPACK["unpack_collections()"]
    
    COLLECTIONS["collections =<br/>[dask_obj, dask_obj2]"]
    REPACK_FN["repack(results)"]
    
    COMPUTE["Compute collections"]
    RESULTS["results = [result1, result2]"]
    
    RECONSTRUCT["repack([result1, result2])"]
    OUTPUT["{'a': result1,<br/>'b': [1, 2, result2]}"]
    
    INPUT --> UNPACK
    UNPACK --> COLLECTIONS
    UNPACK --> REPACK_FN
    COLLECTIONS --> COMPUTE
    COMPUTE --> RESULTS
    RESULTS --> RECONSTRUCT
    REPACK_FN --> RECONSTRUCT
    RECONSTRUCT --> OUTPUT
```

**Supported Structure Types:**

From [dask/base.py:505-520]():
- `list`, `tuple`, `set` - Recursively unpacked
- `dict`, `OrderedDict` - Keys and values unpacked
- `dataclasses` - Fields unpacked (except `init=False` fields)
- `namedtuple` - Elements unpacked

**Traverse Parameter:**

When `traverse=False` [dask/base.py:500-501](), nested structures are preserved as-is without searching for Dask objects. This improves performance when no Dask objects exist in nested structures.

Sources: [dask/base.py:456-537](), [dask/tests/test_base.py:106-168]()

## Annotations

The `annotate()` context manager allows attaching metadata to task graphs for scheduler hints and diagnostics.

### Annotation System

Defined at [dask/base.py:90-205](), annotations are:

1. **Context-local** - Stored in `ContextVar` [dask/base.py:71-73]()
2. **Inheritable** - Nested contexts merge annotations [dask/base.py:198-201]()
3. **Layer-level** - Attached to `HighLevelGraph` layers [dask/base.py:91]()
4. **Scheduler hints** - Used primarily by distributed scheduler

**Common Annotation Keys:**

| Key | Type | Purpose | Validation |
|-----|------|---------|------------|
| `workers` | list, str, callable | Task placement hints | [dask/base.py:141-153]() |
| `priority` | number, callable | Task prioritization | [dask/base.py:155-164]() |
| `retries` | number, callable | Retry count on failure | [dask/base.py:166-175]() |
| `resources` | dict, callable | Resource requirements (GPU, memory) | [dask/base.py:177-186]() |
| `allow_other_workers` | bool, callable | Allow task migration | [dask/base.py:188-197]() |

**Callables in Annotations:**

Annotations can be callables that receive the task key [dask/base.py:102-104]():

```python
with dask.annotate(priority=lambda k: k[1]*10 + k[2]):
    A = da.ones((1000, 1000), chunks=(100, 100))
```

Sources: [dask/base.py:90-205](), [dask/highlevelgraph.py:364-428]()

## Optimization Interface

The `optimize()` function applies graph optimizations to collections, though it materializes the graph.

### Optimization Flow

Defined at [dask/base.py:540-599](), this function:

1. **Unpacks collections** from nested structures [dask/base.py:588]()
2. **Converts to expressions** [dask/base.py:592]()
3. **Materializes optimized graph** via `__dask_graph__()` [dask/base.py:597]()
4. **Rebuilds collections** using `__dask_postpersist__()` [dask/base.py:594-597]()

**Warning:** This function materializes the graph and loses layer annotations [dask/base.py:550-553](). It's primarily for manual optimization inspection; normal execution via `compute()` handles optimization automatically without materialization.

**Collection-Specific Optimization:**

Each collection type can define its own optimization via `__dask_optimize__` [dask/base.py:410-411]():

```python
def optimization_function(x):
    return getattr(x, "__dask_optimize__", dont_optimize)
```

Sources: [dask/base.py:540-599](), [dask/base.py:410-411](), [dask/tests/test_base.py:623-660]()

## Delayed: Building Block for Custom Graphs

The `Delayed` class provides a low-level interface for building custom task graphs outside the standard collection types.

### Delayed Objects

The `Delayed` class at [dask/delayed.py:1-1000]() wraps:

- **A key** - Identifier in the task graph
- **A graph** - The `HighLevelGraph` containing the task
- **Layer information** - Which layer contains the key

**Creating Delayed Objects:**

The `delayed()` decorator/function at [dask/delayed.py:414-473]() creates `Delayed` objects:

```python
@delayed
def add(x, y):
    return x + y

result = add(1, 2)  # Delayed object
result.compute()    # Returns 3
```

**Pure Functions:**

The `pure` parameter controls key determinism [dask/delayed.py:438-442]():

```python
# Same arguments → same key
pure_add = delayed(add, pure=True)
assert pure_add(1, 2).key == pure_add(1, 2).key

# Same arguments → different keys
impure_add = delayed(add, pure=False)
assert impure_add(1, 2).key != impure_add(1, 2).key
```

Sources: [dask/delayed.py:414-473](), [dask/tests/test_delayed.py:427-474]()

### Delayed Operations

`Delayed` objects support Python operators and attribute access to build complex graphs lazily.

**Supported Operations:**

- **Arithmetic**: `+`, `-`, `*`, `/`, `**`, `//`, `%`
- **Comparison**: `>`, `<`, `>=`, `<=`, `==`, `!=`
- **Bitwise**: `&`, `|`, `^`, `>>`, `<<`
- **Indexing**: `obj[key]`
- **Attribute access**: `obj.attr`
- **Method calls**: `obj.method(args)`

All operations create new `Delayed` objects representing the computation.

Sources: [dask/delayed.py:234-272](), [dask/tests/test_delayed.py:234-272]()

## Complete Execution Flow

The complete execution flow combines all components in a coordinated sequence.

### Execution Sequence Diagram

```mermaid
sequenceDiagram
    participant User
    participant Collection
    participant compute
    participant unpack_collections
    participant collections_to_expr
    participant optimize
    participant get_scheduler
    participant scheduler
    participant repack
    
    User->>Collection: collection.compute()
    Collection->>compute: compute(self, traverse=False)
    compute->>unpack_collections: unpack_collections(*args)
    unpack_collections-->>compute: (collections, repack_fn)
    
    compute->>get_scheduler: get_scheduler(scheduler, collections)
    get_scheduler-->>compute: schedule_fn
    
    compute->>collections_to_expr: collections_to_expr(collections, optimize_graph)
    collections_to_expr-->>compute: expr
    
    compute->>optimize: expr.optimize()
    optimize-->>compute: optimized_expr
    
    compute->>scheduler: schedule(optimized_expr, keys)
    scheduler-->>compute: results
    
    compute->>repack: repack_fn(results)
    repack-->>compute: repacked_results
    compute-->>User: final_result
```

**Key Points:**

1. **Collections are unpacked** to handle nested structures
2. **Scheduler is selected** before optimization (some schedulers may have specific requirements)
3. **Optimization happens on expressions**, not raw graphs
4. **Results are repacked** to match input structure

Sources: [dask/base.py:602-688]()

## Scheduler Protocol and Implementations

All schedulers implement a common protocol for executing task graphs.

### Scheduler Interface

The scheduler protocol at [dask/base.py:1050-1055]():

```python
def scheduler(dsk, keys, **kwargs):
    """
    Parameters:
    - dsk: Task graph or HighLevelGraph
    - keys: List of keys to compute
    - **kwargs: Scheduler-specific options
    
    Returns: List of computed values
    """
```

**Available Schedulers:**

| Name | Module | Best For | Thread-Safe | Location |
|------|--------|----------|-------------|----------|
| `sync` | `dask.local` | Debugging, single-threaded | N/A | [dask/local.py]() |
| `threads` | `dask.threaded` | I/O-bound, GIL-friendly | Yes | [dask/threaded.py]() |
| `processes` | `dask.multiprocessing` | CPU-bound | No | [dask/multiprocessing.py]() |
| `distributed` | `distributed.Client` | Multi-machine, large-scale | Yes | distributed package |

**Scheduler Selection Examples:**

From tests [dask/tests/test_base.py:872-891]():

```python
# Explicit scheduler argument
x.compute(scheduler="threads")

# Global configuration
with dask.config.set(scheduler="processes"):
    x.compute()

# Active distributed client (automatic)
from distributed import Client
client = Client()
x.compute()  # Uses distributed automatically
```

Sources: [dask/base.py:1050-1117](), [dask/tests/test_base.py:872-891]()

## Integration with Other Subsystems

The core execution engine integrates with other Dask subsystems through well-defined interfaces.

### Integration Points Diagram

```mermaid
graph TB
    subgraph "Collections (Page 3)"
        DF["DataFrame<br/>Page 3.1"]
        ARR["Array<br/>Page 3.2"]
        BAG["Bag<br/>Page 3.3"]
    end
    
    subgraph "Core Engine (This Page)"
        BASE["dask.base<br/>compute/persist"]
        HLG["HighLevelGraph<br/>Page 2.1"]
        OPT["Optimization<br/>Page 2.3"]
    end
    
    subgraph "Lower Levels"
        SCHED["Schedulers"]
        WORKERS["Workers/Threads"]
    end
    
    DF --> BASE
    ARR --> BASE
    BAG --> BASE
    
    BASE --> HLG
    HLG --> OPT
    OPT --> SCHED
    SCHED --> WORKERS
```

**Key Integration Points:**

1. **Collections → Engine**: Via `DaskMethodsMixin` methods and `__dask_graph__()` protocol
2. **Engine → Task Graphs**: Via `HighLevelGraph` and `Layer` abstractions (Page 2.1)
3. **Engine → Optimization**: Via `collections_to_expr()` and expression optimization (Page 2.3)
4. **Engine → Schedulers**: Via `get_scheduler()` and scheduler protocol

Sources: [dask/base.py:1-1200](), [dask/highlevelgraph.py:364-428]()

## Key Classes and Functions

### Core Execution Components

| Entity | Location | Purpose |
|--------|----------|---------|
| `DaskMethodsMixin` | [dask/base.py:255-395]() | Base class providing compute/persist/visualize |
| `compute()` | [dask/base.py:602-688]() | Execute multiple collections together |
| `persist()` | [dask/base.py:933-1030]() | Pre-compute and keep in lazy form |
| `get_scheduler()` | [dask/base.py:1050-1117]() | Select execution backend |
| `collections_to_expr()` | [dask/base.py:414-453]() | Convert collections to expressions |
| `unpack_collections()` | [dask/base.py:456-537]() | Extract collections from nested structures |
| `annotate()` | [dask/base.py:90-205]() | Attach metadata to tasks |
| `Delayed` | [dask/delayed.py:413-800]() | Build custom task graphs |
| `is_dask_collection()` | [dask/base.py:208-252]() | Check if object is a Dask collection |

Sources: [dask/base.py:1-1200](), [dask/delayed.py:1-1000]()

---

# Page: Task Graph Representation

# Task Graph Representation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dask/_task_spec.py](dask/_task_spec.py)
- [dask/array/tests/test_atop.py](dask/array/tests/test_atop.py)
- [dask/blockwise.py](dask/blockwise.py)
- [dask/core.py](dask/core.py)
- [dask/highlevelgraph.py](dask/highlevelgraph.py)
- [dask/optimization.py](dask/optimization.py)
- [dask/task_spec.py](dask/task_spec.py)
- [dask/tests/test_core.py](dask/tests/test_core.py)
- [dask/tests/test_distributed.py](dask/tests/test_distributed.py)
- [dask/tests/test_highgraph.py](dask/tests/test_highgraph.py)
- [dask/tests/test_optimization.py](dask/tests/test_optimization.py)
- [dask/tests/test_task_spec.py](dask/tests/test_task_spec.py)
- [dask/tests/test_utils_test.py](dask/tests/test_utils_test.py)
- [dask/utils_test.py](dask/utils_test.py)
- [docs/Makefile](docs/Makefile)
- [docs/make.bat](docs/make.bat)
- [docs/source/custom-collections.rst](docs/source/custom-collections.rst)
- [docs/source/expr-system-internals.rst](docs/source/expr-system-internals.rst)
- [docs/source/graphs.rst](docs/source/graphs.rst)
- [docs/source/high-level-graphs.rst](docs/source/high-level-graphs.rst)
- [docs/source/internals.rst](docs/source/internals.rst)
- [docs/source/spec.rst](docs/source/spec.rst)

</details>



This page details how Dask represents computations as directed acyclic graphs (DAGs), the foundation of Dask's parallel execution model. Task graphs enable Dask to efficiently represent, optimize, and execute complex computations across distributed systems.

For information about the actual execution of task graphs, see [Compute and Persist Operations](#2.2). For details on graph optimization techniques, see [Optimization Framework](#2.3).

## Core Concepts

Task graphs in Dask are dictionary-like structures where:
- **Keys**: Represent the result of a computation (output). Dask keys are typically `str`, `int`, `float`, or `tuples` thereof [dask/core.py:154-170]().
- **Values**: Represent the computation itself (function and its arguments).
- **Edges**: Represent dependencies between tasks, discovered by scanning task arguments for other keys [dask/core.py:213-257]().

The simplest task graph is a Python dictionary (Legacy Graph):

```python
graph = {
    'x': 1,               # Raw data
    'y': (inc, 'x'),      # A task that depends on 'x'
    'z': (add, 'y', 10)   # A task that depends on 'y'
}
```

Sources: [dask/core.py:154-170](), [dask/core.py:213-257](), [dask/core.py:86-108]().

## Task Graph Evolution

Dask's internal task representation has evolved from simple tuples to a more sophisticated object-oriented approach in `dask._task_spec`.

Title: Task Specification Entity Mapping
```mermaid
flowchart LR
    subgraph "Natural Language Space"
        LT["Legacy Task Tuple"]
        LD["Raw Data Node"]
        LR["Key Reference"]
    end

    subgraph "Code Entity Space (dask/_task_spec.py)"
        GN["GraphNode (Abstract)"]
        T["Task Class"]
        A["Alias Class"]
        D["DataNode Class"]
        TR["TaskRef Class"]
    end

    LT -.-> T
    LD -.-> D
    LR -.-> TR
    
    T -- inherits --> GN
    A -- inherits --> GN
    D -- inherits --> GN
    TR -- inherits --> GN
```
Sources: [dask/_task_spec.py:25-56](), [dask/_task_spec.py:117-158](), [dask/_task_spec.py:203-245]().

### Task Specification (`dask._task_spec`)

The modern task graph uses specialized classes to avoid the ambiguity of nested tuples:

1.  **`Task`**: Represents a computation. It stores the `func`, `args`, and `kwargs`. It can be executed via `__call__` by providing a mapping of its dependencies [dask/_task_spec.py:51-55]().
2.  **`DataNode`**: Wraps literal values that are not results of tasks [dask/_task_spec.py:19-20]().
3.  **`Alias` / `TaskRef`**: Explicitly denotes that an argument is a key to another task rather than a literal value [dask/_task_spec.py:32-42]().
4.  **Collection Containers**: Classes like `List`, `Dict`, and `Set` allow the graph to track dependencies inside nested structures without recursive scanning during every access [dask/_task_spec.py:141-157]().

Sources: [dask/_task_spec.py:51-55](), [dask/_task_spec.py:117-158](), [dask/_task_spec.py:203-245]().

## HighLevelGraph

As Dask collections (arrays, dataframes, bags) grew more complex, Dask introduced `HighLevelGraph` — a layered representation that enables more efficient storage and optimization.

Title: HighLevelGraph Architecture
```mermaid
flowchart TB
    subgraph "HighLevelGraph (dask/highlevelgraph.py)"
        direction TB
        L["layers: Mapping[str, Layer]"]
        D["dependencies: Mapping[str, Set[str]]"]
        K["key_dependencies: Mapping[Key, Set[Key]]"]
    end

    subgraph "Layer Implementations"
        ML["MaterializedLayer"]
        BW["Blockwise"]
    end

    L --> ML
    L --> BW

    subgraph "Data Flow"
        BW -- "materialize()" --> ML
        ML -- "get_dependencies()" --> K
    end
```
Sources: [dask/highlevelgraph.py:344-400](), [dask/highlevelgraph.py:51-65]().

### Layers

A `HighLevelGraph` is composed of `Layer` objects:

1.  **`Layer`**: An abstract base class defining the protocol for graph layers. It includes metadata like `annotations` (e.g., worker restrictions) [dask/highlevelgraph.py:51-95]().
2.  **`MaterializedLayer`**: A concrete implementation wrapping a standard dictionary of tasks. It is "materialized" because every key-task pair is explicitly stored in memory [dask/highlevelgraph.py:106-108]().
3.  **`Blockwise`**: A symbolic layer representing an operation applied across many indices (chunks). It stores the operation logic once and generates individual tasks only when requested [dask/blockwise.py:464-500]().

Sources: [dask/highlevelgraph.py:51-95](), [dask/highlevelgraph.py:106-108](), [dask/blockwise.py:464-500]().

## Graph Manipulation and Optimization

Dask provides utilities to prune and combine graphs before they are sent to a scheduler:

1.  **Culling**: The `cull` function (and `Layer.cull`) removes tasks not required to compute a specific set of output keys [dask/optimization.py:20-68](), [dask/highlevelgraph.py:127-182]().
2.  **Fusion**: Linear chains of tasks (where one task is the sole consumer of another) can be fused into a single task to reduce scheduling overhead [dask/optimization.py:86-133]().
3.  **Identity and Tokenization**: Dask uses `tokenize` to generate deterministic keys based on object state, ensuring that identical computations produce the same keys for caching and sub-expression elimination [dask/base.py:14-15](), [dask/blockwise.py:14-15]().

Sources: [dask/optimization.py:20-68](), [dask/optimization.py:86-133](), [dask/highlevelgraph.py:127-182]().

## Delayed Objects

The `Delayed` class provides a high-level API for building these graphs using standard Python syntax.

- When a function decorated with `@delayed` is called, it does not execute. Instead, it creates a `Delayed` object [dask/delayed.py:406-480]().
- This object holds a `HighLevelGraph` containing the task for that function and references to the graphs of its input arguments [dask/delayed.py:480-550]().

Sources: [dask/delayed.py:406-480](), [dask/delayed.py:480-550]().

## Blockwise Operations

The `Blockwise` layer is the primary primitive for Dask Array and Dask DataFrame operations. It maps input indices to output indices using a concise symbolic representation.

Title: Blockwise Task Generation Logic
```mermaid
flowchart TD
    subgraph "Blockwise Parameters (dask/blockwise.py)"
        OUT["output: 'name'"]
        O_IND["output_indices: 'i,j'"]
        TASK["task: Task(func, TaskRef('_0'))"]
        IN["indices: [('input_name', 'i,k'), ('other_name', 'k,j')]"]
    end

    subgraph "Execution Logic"
        LOOP["itertools.product over index ranges"]
        SUBS["index_subs() maps indices to keys"]
        MAT["Materialize individual Task instances"]
    end

    OUT --> LOOP
    O_IND --> LOOP
    IN --> SUBS
    TASK --> MAT
    LOOP --> SUBS
    SUBS --> MAT
```
Sources: [dask/blockwise.py:464-580](), [dask/blockwise.py:212-218]().

### Key Components of Blockwise:
- **`BlockwiseDep`**: A base class for arguments that depend on the block index (e.g., reading a specific file part) [dask/blockwise.py:22-45]().
- **`BlockIndex`**: A specialized `BlockwiseDep` that passes the current chunk coordinates to the task function [dask/blockwise.py:177-185]().
- **Fusion**: Multiple `Blockwise` layers can be fused together into a single `Blockwise` layer, avoiding the creation of intermediate materialized graphs [dask/blockwise.py:1186-1250]().

Sources: [dask/blockwise.py:22-45](), [dask/blockwise.py:177-185](), [dask/blockwise.py:1186-1250]().

---

# Page: Compute and Persist Operations

# Compute and Persist Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dask/base.py](dask/base.py)
- [dask/dataframe/dask_expr/io/tests/test_delayed.py](dask/dataframe/dask_expr/io/tests/test_delayed.py)
- [dask/delayed.py](dask/delayed.py)
- [dask/local.py](dask/local.py)
- [dask/multiprocessing.py](dask/multiprocessing.py)
- [dask/order.py](dask/order.py)
- [dask/tests/test_base.py](dask/tests/test_base.py)
- [dask/tests/test_delayed.py](dask/tests/test_delayed.py)
- [dask/tests/test_local.py](dask/tests/test_local.py)
- [dask/tests/test_multiprocessing.py](dask/tests/test_multiprocessing.py)
- [dask/tests/test_order.py](dask/tests/test_order.py)
- [dask/tests/test_threaded.py](dask/tests/test_threaded.py)
- [dask/threaded.py](dask/threaded.py)
- [docs/source/custom-graphs.rst](docs/source/custom-graphs.rst)
- [docs/source/images/pipeline.svg](docs/source/images/pipeline.svg)
- [docs/source/scheduler-overview.rst](docs/source/scheduler-overview.rst)
- [docs/source/scheduling.rst](docs/source/scheduling.rst)

</details>



This page explains the `compute()` and `persist()` functions that trigger execution of Dask task graphs. These functions are the primary interface for converting lazy Dask collections into concrete results. For details on how task graphs are represented, see page 2.1, and for graph optimization, see page 2.3.

## Overview

Dask collections (DataFrame, Array, Bag) and Delayed objects are lazy by default—they build up task graphs without executing them. The `compute()` and `persist()` functions trigger execution of these graphs:

- **`compute()`**: Executes the task graph and returns in-memory Python objects (e.g., pandas DataFrame, NumPy array). [dask/base.py:55-55](), [dask/base.py:602-608]()
- **`persist()`**: Executes the task graph but returns a new Dask collection backed by computed data. [dask/base.py:56-56](), [dask/base.py:933-940]()

Both functions are available as:
1. Top-level functions: `dask.compute()`, `dask.persist()`. [dask/base.py:602-608](), [dask/base.py:933-940]()
2. Collection methods: `collection.compute()`, `collection.persist()`. [dask/base.py:354-379](), [dask/base.py:312-352]()

Title: **Compute vs Persist Execution Flow**

```mermaid
flowchart TD
    subgraph "Input"
        LazyCollection["Lazy Dask Collection\n(DataFrame, Array, Bag)"]
    end

    subgraph "compute() Path"
        ComputeFunc["dask.base.compute"]
        ConcreteResult["In-Memory Result\n(pandas.Series, numpy.ndarray, list)"]
    end

    subgraph "persist() Path"
        PersistFunc["dask.base.persist"]
        PersistedCollection["Dask Collection\n(backed by TaskRef/Futures)"]
    end

    LazyCollection --> ComputeFunc
    LazyCollection --> PersistFunc
    
    ComputeFunc --> |"Returns concrete data"| ConcreteResult
    PersistFunc --> |"Returns Dask collection"| PersistedCollection
```

Sources: [dask/base.py:55-56](), [dask/base.py:312-379](), [dask/base.py:602-688](), [dask/base.py:933-1030]()

## The compute() Function

The `dask.compute()` function accepts any number of Dask collections and computes them together, sharing intermediate results when possible. It returns a tuple of concrete results. [dask/base.py:602-688]()

**Function Signature**: [dask/base.py:602-608]()

```python
def compute(*args, traverse=True, optimize_graph=True, 
            scheduler=None, get=None, **kwargs):
    """Compute several dask collections at once."""
```

**Parameters**:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `*args` | Any | - | Dask collections or nested Python objects containing collections. [dask/base.py:612-615]() |
| `traverse` | bool | `True` | Whether to traverse nested structures looking for Dask collections. [dask/base.py:619-621]() |
| `optimize_graph` | bool | `True` | Whether to optimize the graph before execution. [dask/base.py:622-623]() |
| `scheduler` | str or callable | `None` | Scheduler to use: `"threads"`, `"synchronous"`, `"processes"`, or a callable. [dask/base.py:624-625]() |
| `**kwargs` | - | - | Additional arguments passed to the scheduler. [dask/base.py:628-629]() |

Title: **compute() Internal Execution Flow**

```mermaid
flowchart TD
    InputArgs["*args: Collections"]
    
    Unpack["unpack_collections()"]
    CollectionsToExpr["collections_to_expr()"]
    FinalizeCompute["FinalizeCompute(expr)"]
    OptimizeExpr["expr.optimize()"]
    GetScheduler["get_scheduler()"]
    ScheduleExec["scheduler_get(dsk, keys, **kwargs)"]
    Repack["repack(results)"]
    
    InputArgs --> Unpack
    Unpack --> |"List of collections"| CollectionsToExpr
    CollectionsToExpr --> |"Expr object"| FinalizeCompute
    FinalizeCompute --> OptimizeExpr
    OptimizeExpr --> |"Optimized expression"| GetScheduler
    GetScheduler --> |"Selected scheduler"| ScheduleExec
    ScheduleExec --> |"Raw results"| Repack
    Repack --> |"Tuple of results"| Output["Output"]
```

Sources: [dask/base.py:602-688](), [dask/base.py:456-537](), [dask/base.py:414-453](), [dask/delayed.py:115-215]()

### Collection Method: .compute()

Collections also provide a `.compute()` method for single-collection computation: [dask/base.py:354-379]()

```python
def compute(self, **kwargs):
    """Compute this dask collection"""
    (result,) = compute(self, traverse=False, **kwargs)
    return result
```

The collection's `.compute()` method calls the top-level `compute()` function internally with `traverse=False` to avoid re-traversing nested structures. [dask/base.py:378-378]()

## The persist() Function

The `dask.persist()` function computes collections but returns new Dask collections backed by the computed data, rather than concrete results. [dask/base.py:933-940]()

**Key Differences from compute()**:

| Aspect | `compute()` | `persist()` |
|--------|-------------|-------------|
| Return type | Concrete Python objects (pandas, NumPy, etc.) | Dask collections. [dask/base.py:945-947]() |
| Data location (distributed) | Client memory | Worker memory. [dask/base.py:954-955]() |
| Execution | Blocks until complete | May return immediately (with distributed). [dask/base.py:954-955]() |

Title: **persist() Execution with Different Schedulers**

```mermaid
flowchart TD
    PersistCall["dask.base.persist(collection)"]
    
    subgraph "Single-Machine Path"
        SingleMachine["Local Scheduler\n(dask.threaded.get, dask.multiprocessing.get)"]
        BlockUntilDone["Block Until Complete"]
        InMemoryData["Data in Local Memory"]
        ReturnCollection1["Return Collection\n(backed by in-memory data)"]
    end
    
    subgraph "Distributed Path"
        DistributedScheduler["distributed.Client.get"]
        SubmitToCluster["Submit Tasks to Cluster"]
        ReturnImmediate["Return Immediately"]
        DataOnWorkers["Data on Workers\n(as Futures)"]
        ReturnCollection2["Return Collection\n(backed by futures)"]
    end
    
    PersistCall --> SingleMachine
    PersistCall --> DistributedScheduler
    
    SingleMachine --> BlockUntilDone
    BlockUntilDone --> InMemoryData
    InMemoryData --> ReturnCollection1
    
    DistributedScheduler --> SubmitToCluster
    SubmitToCluster --> ReturnImmediate
    ReturnImmediate --> DataOnWorkers
    DataOnWorkers --> ReturnCollection2
```

Sources: [dask/base.py:933-1030](), [dask/base.py:999-1014](), [dask/threaded.py:62-135](), [dask/multiprocessing.py:147-213]()

### How persist() Works Internally

The `persist()` function: [dask/base.py:993-1030]()

1. Unpacks collections using `unpack_collections()`. [dask/base.py:993-993]()
2. Converts to expressions via `collections_to_expr()`. [dask/base.py:1001-1002]()
3. For each collection, extracts keys and calls `__dask_postpersist__()`. [dask/base.py:1017-1019]()
4. Executes the graph with the scheduler selected via `get_scheduler()`. [dask/base.py:1028-1028]()
5. Rebuilds collections using the rebuild function returned by `__dask_postpersist__()` with the computed results. [dask/base.py:1030-1030]()

## Scheduler Selection with get_scheduler()

The `get_scheduler()` function determines which scheduler to use for execution. It follows a priority hierarchy to select the appropriate scheduler. [dask/base.py:1047-1120]()

Title: **Scheduler Selection Priority Hierarchy**

```mermaid
flowchart TD
    Start["get_scheduler()"]
    
    CheckExplicit["scheduler parameter provided?"]
    CheckDistributedClient["Active distributed.Client?"]
    CheckConfig["dask.config.get('scheduler')?"]
    CheckCollections["Collection has __dask_scheduler__?"]
    DefaultScheduler["Use default: dask.threaded.get"]
    
    Start --> CheckExplicit
    CheckExplicit -->|"Yes"| ResolveScheduler["Resolve scheduler name/callable"]
    CheckExplicit -->|"No"| CheckDistributedClient
    
    CheckDistributedClient -->|"Yes"| DistributedGet["Use Client.get"]
    CheckDistributedClient -->|"No"| CheckConfig
    
    CheckConfig -->|"Yes"| ResolveScheduler
    CheckConfig -->|"No"| CheckCollections
    
    CheckCollections -->|"Yes"| CollectionScheduler["Use collection.__dask_scheduler__"]
    CheckCollections -->|"No"| DefaultScheduler
    
    ResolveScheduler --> Return["Return SchedulerGetCallable"]
    DistributedGet --> Return
    CollectionScheduler --> Return
    DefaultScheduler --> Return
```

Sources: [dask/base.py:1047-1120](), [dask/base.py:1072-1080](), [dask/base.py:1094-1100]()

### Available Schedulers

The `named_schedulers` dictionary maps scheduler names to functions: [dask/base.py:1050-1053]()

| Scheduler Name | Function | Module | Best For |
|----------------|----------|--------|----------|
| `"sync"` or `"synchronous"` | `dask.local.simple_get` | [dask/base.py:22]() | Debugging, single-threaded execution. [docs/source/scheduling.rst:120-137]() |
| `"threads"` or `"threading"` | `dask.threaded.get` | [dask/threaded.py]() | I/O-bound tasks, default for Array/DataFrame. [docs/source/scheduling.rst:40-65]() |
| `"processes"` or `"multiprocessing"` | `dask.multiprocessing.get` | [dask/multiprocessing.py]() | CPU-bound pure Python tasks, default for Bag. [docs/source/scheduling.rst:67-114]() |

Sources: [dask/base.py:1047-1120](), [dask/threaded.py:62-135](), [dask/multiprocessing.py:147-213](), [docs/source/scheduling.rst:1-173]()

## Static Ordering and Priority

Before execution, Dask uses `dask.order.order` to determine a total ordering over all nodes in the task graph. [dask/order.py:31-48]()

- **Tie Breaking**: This ordering serves as a tie-breaker when multiple tasks are ready. [dask/order.py:31-32]()
- **Memory Footprint**: Lower scores have higher priority to minimize the amount of data held in memory by finishing branches of the DAG. [dask/order.py:24-25](), [dask/order.py:33-34]()
- **Implementation**: The `order()` function traverses the graph as a single-threaded scheduler would. [dask/order.py:93-94]()

Sources: [dask/order.py:1-103](), [dask/local.py:123-123]()

## Execution Flow Components

| Component | Role | File |
|-----------|------|------|
| `dask.base.compute` | Entry point for multi-collection computation. | [dask/base.py:602-608]() |
| `dask.base.unpack_collections` | Normalizes input objects and extracts graphs. | [dask/base.py:456-537]() |
| `dask.base.get_scheduler` | Logic for choosing between threads, processes, or distributed. | [dask/base.py:1047-1120]() |
| `dask.local.start_state_from_dask` | Initializes the `state` dictionary (ready, waiting, running). | [dask/local.py:144-210]() |
| `dask.threaded.get` | Executes tasks using a `ThreadPoolExecutor`. | [dask/threaded.py:62-135]() |
| `dask.multiprocessing.get` | Executes tasks using a `ProcessPoolExecutor`. | [dask/multiprocessing.py:147-213]() |

Sources: [dask/base.py:1-1120](), [dask/local.py:1-210](), [dask/threaded.py:1-135](), [dask/multiprocessing.py:1-213]()

## Task Annotations

Dask allows setting HighLevelGraph Layer annotations via `dask.annotate`. [dask/base.py:90-136]() These are metadata or soft constraints that schedulers (primarily the distributed scheduler) may choose to respect. [dask/base.py:93-96]()

Common annotations include:
- `priority`: Influences task execution order. [dask/base.py:112-113]()
- `retries`: Number of times to retry on failure. [dask/base.py:112-113]()
- `workers`: Restricts tasks to specific worker nodes. [dask/base.py:140-152]()
- `resources`: Specifies hardware requirements (e.g., GPU). [dask/base.py:177-185]()

Sources: [dask/base.py:70-204]()

---

# Page: Optimization Framework

# Optimization Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [continuous_integration/recipe/meta.yaml](continuous_integration/recipe/meta.yaml)
- [dask/_task_spec.py](dask/_task_spec.py)
- [dask/array/optimization.py](dask/array/optimization.py)
- [dask/array/tests/test_optimization.py](dask/array/tests/test_optimization.py)
- [dask/optimization.py](dask/optimization.py)
- [dask/rewrite.py](dask/rewrite.py)
- [dask/tests/test_optimization.py](dask/tests/test_optimization.py)
- [dask/tests/test_rewrite.py](dask/tests/test_rewrite.py)
- [dask/tests/test_task_spec.py](dask/tests/test_task_spec.py)
- [docs/source/changelog.rst](docs/source/changelog.rst)
- [docs/source/optimize.rst](docs/source/optimize.rst)
- [pyproject.toml](pyproject.toml)

</details>



The Dask Optimization Framework is a system that transforms task graphs to improve performance before execution. It provides mechanisms to simplify computations and enhance parallelism through operations like culling unnecessary tasks, fusing related operations, and integrating high-level query planning.

## Architecture Overview

The optimization framework sits between graph creation and execution in the Dask workflow. It operates on both legacy dictionary-based graphs and modern `HighLevelGraph` structures.

### Optimization Data Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Code"]
        Plan["Logical Plan"]
        Task["Execution Tasks"]
    end

    subgraph "Code Entity Space"
        Collection["dask.base.DaskCollection"]
        Expr["dask_expr.Expr"]
        HLG["dask.highlevelgraph.HighLevelGraph"]
        Opt["dask.optimization.cull"]
        Fuse["dask.optimization.fuse"]
        Spec["dask._task_spec.Task"]
    end

    User --> Collection
    Collection -->|"collections_to_expr"| Expr
    Expr -->|"Lowering"| HLG
    HLG --> Opt
    Opt --> Fuse
    Fuse --> Spec
```
Sources: [dask/base.py:534-594](), [dask/array/optimization.py:37-65](), [dask/optimization.py:20-46]()

## Core Optimization Strategies

### Culling
Culling removes tasks from the graph that are not required to compute the requested keys. This is the first step in most optimization pipelines to reduce the search space for subsequent passes.
*   **Implementation**: `dask.optimization.cull` [dask/optimization.py:20-68]().
*   **Behavior**: It traverses the graph starting from target keys and builds a set of required dependencies.

### Linear Fusion
Fusion merges a sequence of tasks into a single task to reduce scheduler overhead and inter-task communication.
*   **Linear Fusion**: `dask.optimization.fuse` [dask/optimization.py:118-174]() identifies chains where each intermediate result is used exactly once.
*   **Task Specification Fusion**: `dask._task_spec.fuse_linear_task_spec` [dask/_task_spec.py:1145-1214]() provides a modern implementation for `Task` objects.

### Inlining
Inlining replaces a key reference with its actual value or function definition.
*   **Constant Inlining**: `dask.optimization.inline` [dask/optimization.py:247-310]() replaces keys representing small constants.
*   **Function Inlining**: `dask.optimization.inline_functions` [dask/optimization.py:313-376]() inlines specific cheap operations (like `len` or `str.split`) to avoid serialization.

## Collection-Specific Optimization

Each Dask collection implements a `__dask_optimize__` method that defines its specific optimization pipeline.

### Array Optimization
Array optimization focuses on blockwise operations and slicing efficiency.
*   **Entry Point**: `dask.array.optimization.optimize` [dask/array/optimization.py:37-65]().
*   **Slice Fusion**: `_optimize_slices` [dask/array/optimization.py:94-187]() merges repeated indexing operations (e.g., `x[5:][2:6]` becomes `x[7:11]`) using `fuse_slice` [dask/array/optimization.py:208-348]().
*   **Blockwise Fusion**: `optimize_blockwise` [dask/blockwise.py:464-827]() merges multiple `Blockwise` layers into a single operation.

### DataFrame and Query Planning
Modern Dask DataFrames utilize `dask-expr` for logical query planning.
*   **Conversion**: Collections are converted to expressions via `collections_to_expr`.
*   **Optimizations**: Includes column projection (only reading necessary columns) and predicate pushdown (filtering data at the source).
*   **Configuration**: Controlled by `dataframe.query-planning` [pyproject.toml:58-62]().

## The Task Specification (`dask._task_spec`)
Dask is transitioning from tuple-based task representations to a formal `Task` specification. This allows for more robust graph transformations.

| Class | Purpose | Source |
| :--- | :--- | :--- |
| `Task` | Represents a function call with arguments | [dask/_task_spec.py:644-712]() |
| `Alias` | Represents a direct reference to another key | [dask/_task_spec.py:541-576]() |
| `DataNode` | Represents a literal value in the graph | [dask/_task_spec.py:515-539]() |
| `TaskRef` | An explicit reference to a task's output | [dask/_task_spec.py:578-608]() |

### Task Specification Optimization Flow
```mermaid
graph LR
    Legacy["Legacy Tuple Graph"] -->|"convert_legacy_graph"| Spec["Task Spec Graph"]
    Spec -->|"fuse_linear_task_spec"| Fused["Fused Task Spec"]
    Fused -->|"resolve_aliases"| Final["Optimized Graph"]
```
Sources: [dask/_task_spec.py:1052-1114](), [dask/_task_spec.py:1145-1214](), [dask/_task_spec.py:1217-1248]()

## Configuration and Control
Optimizations can be toggled via Dask's configuration system:
*   **Global Toggle**: `optimization.fuse.active` can disable fusion entirely [dask/array/optimization.py:56-57]().
*   **Partition Fusion**: `optimization.tune.active` controls partition-level fusion [docs/source/changelog.rst:150-156]().
*   **Compute Override**: Users can pass `optimize_graph=False` to `compute()` to bypass all optimizations [dask/base.py:623-626]().

Sources:
- `dask/optimization.py`: Core logic for `cull`, `fuse`, `inline`.
- `dask/array/optimization.py`: Specialized array slice and blockwise fusion.
- `dask/_task_spec.py`: Modern task representation and spec-based fusion.
- `dask/base.py`: High-level `optimize` and `compute` entry points.
- `pyproject.toml`: Dependency management for `dask-expr`.

---

# Page: Data Collections

# Data Collections

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dask/base.py](dask/base.py)
- [dask/dataframe/__init__.py](dask/dataframe/__init__.py)
- [dask/dataframe/dask_expr/io/tests/test_delayed.py](dask/dataframe/dask_expr/io/tests/test_delayed.py)
- [dask/dataframe/io/__init__.py](dask/dataframe/io/__init__.py)
- [dask/delayed.py](dask/delayed.py)
- [dask/tests/test_base.py](dask/tests/test_base.py)
- [dask/tests/test_delayed.py](dask/tests/test_delayed.py)
- [docs/source/array-chunks.rst](docs/source/array-chunks.rst)
- [docs/source/array-creation.rst](docs/source/array-creation.rst)
- [docs/source/array.rst](docs/source/array.rst)
- [docs/source/bag-api.rst](docs/source/bag-api.rst)
- [docs/source/bag-creation.rst](docs/source/bag-creation.rst)
- [docs/source/bag.rst](docs/source/bag.rst)
- [docs/source/dataframe-api.rst](docs/source/dataframe-api.rst)
- [docs/source/dataframe-create.rst](docs/source/dataframe-create.rst)
- [docs/source/dataframe.rst](docs/source/dataframe.rst)

</details>



## Purpose and Scope

This document provides an overview of Dask's three main collection types: **DataFrame**, **Array**, and **Bag**. These collections are the primary user-facing abstractions in Dask, providing familiar APIs (Pandas-like, NumPy-like, and functional) while enabling parallel and distributed computation. 

This page introduces the common patterns and interfaces shared across all collection types. For detailed information about specific collections, see:
- [DataFrame](#3.1) — Introduction to Dask DataFrame, its Pandas-like API, and the `dask-expr` backend architecture.
- [Array](#3.2) — Introduction to Dask Array, its NumPy-like API, chunking strategy, and relationship to the blockwise primitive.
- [Bag](#3.3) — Introduction to Dask Bag for unordered collections, its use cases, and comparison to DataFrame and Array.

For information about how collections interact with the execution engine, see [Core Execution Engine](#2).

## Collection Types Overview

Dask provides three fundamental collection types, each designed for different data structures and use cases:

```mermaid
graph TB
    subgraph "User-Facing Collections"
        DF["DataFrame<br/>dask.dataframe<br/>Tabular data, Pandas-like API"]
        ARR["Array<br/>dask.array<br/>N-dimensional arrays, NumPy-like API"]
        BAG["Bag<br/>dask.bag<br/>Unordered sequences, functional API"]
    end
    
    subgraph "Common Base"
        MIXIN["DaskMethodsMixin<br/>compute(), persist(), visualize()"]
    end
    
    subgraph "Task Graph Layer"
        HLG["HighLevelGraph<br/>Layered task graph representation"]
    end
    
    subgraph "Execution"
        SCHEDULER["Schedulers<br/>threads, processes, distributed"]
    end
    
    DF --> MIXIN
    ARR --> MIXIN
    BAG --> MIXIN
    
    MIXIN --> HLG
    HLG --> SCHEDULER
```

**Sources:** [dask/base.py:51-65](), [dask/dataframe/__init__.py:75-125](), [docs/source/array.rst:23-26](), [docs/source/bag.rst:11-14]()

### Collection Type Summary

| Collection | Data Structure | API Style | Primary Use Cases |
|------------|---------------|-----------|-------------------|
| **DataFrame** | Partitioned tabular data | Pandas-like | Structured data, SQL-like operations, time series |
| **Array** | Chunked N-D arrays | NumPy-like | Numerical computing, linear algebra, scientific computing |
| **Bag** | Partitioned sequences | Functional (map/filter/fold) | Semi-structured data, ETL, text processing |

**Sources:** [docs/source/dataframe.rst:23-31](), [docs/source/array.rst:77-79](), [docs/source/bag.rst:43-46]()

## Common Collection Interface

All Dask collections share a unified interface for interacting with lazy computations, primarily defined in `dask/base.py`.

### Core Protocols and Mixins

The `DaskMethodsMixin` provides standard methods like `compute()`, `persist()`, and `visualize()`. Whether an object is a valid Dask collection is determined by the presence of the `__dask_graph__` method.

```mermaid
graph LR
    subgraph "dask.base.DaskMethodsMixin"
        COMPUTE["compute()"]
        PERSIST["persist()"]
        VISUALIZE["visualize()"]
    end
    
    subgraph "Collection Protocols"
        GRAPH["__dask_graph__()"]
        KEYS["__dask_keys__()"]
        LAYERS["__dask_layers__()"]
        POST["__dask_postcompute__()"]
    end

    subgraph "Implementation Entities"
        C1["dask.dataframe.dask_expr.DataFrame"]
        C2["dask.array.core.Array"]
        C3["dask.bag.core.Bag"]
    end

    C1 -- implements --> GRAPH
    C2 -- implements --> GRAPH
    C3 -- implements --> GRAPH
```

**Sources:** [dask/base.py:51-65](), [dask/base.py:207-236](), [dask/delayed.py:26-32]()

### Key Interface Methods

- **`__dask_graph__()`**: Returns the `HighLevelGraph` representing the computation [dask/base.py:222-231]().
- **`__dask_keys__()`**: Returns the keys representing the collection's output partitions [dask/tests/test_base.py:179-181]().
- **`__dask_tokenize__()`**: Used by `tokenize()` to create unique identifiers for collections [dask/tests/test_delayed.py:34-35]().

## Collection Creation Patterns

### DataFrame Creation
Dask DataFrames are typically created from files or existing Pandas objects. The modern implementation uses logical query planning via the `dask-expr` backend.
- `read_parquet()`: Reads Apache Parquet files [dask/dataframe/__init__.py:46]().
- `read_csv()`: Reads CSV files with optional `blocksize` for partitioning [dask/dataframe/__init__.py:58]().
- `from_pandas()`: Converts a Pandas DataFrame to a Dask DataFrame [dask/dataframe/__init__.py:37]().

For details, see [DataFrame](#3.1).

### Array Creation
Dask Arrays are created by chunking existing arrays or using lazy initialization functions.
- `from_array()`: Wraps any object supporting NumPy-style slicing [docs/source/array-creation.rst:10-13]().
- `zeros()`, `ones()`, `arange()`: Lazy initialization of standard array patterns.
- `from_delayed()`: Constructs an array from a list of `dask.delayed` objects [docs/source/array-creation.rst:97-100]().

For details, see [Array](#3.2).

### Bag Creation
Bags are ideal for semi-structured data like JSON or text.
- `read_text()`: Reads text files into a collection of lines [docs/source/bag-api.rst:16]().
- `from_sequence()`: Converts a Python iterable into a Dask Bag [docs/source/bag-api.rst:12]().

For details, see [Bag](#3.3).

## Relationship to Task Graphs

All collections serve as high-level wrappers around a `HighLevelGraph`. Operations on these collections do not execute immediately; instead, they append new layers to the graph.

```mermaid
graph TD
    subgraph "Natural Language Space"
        OP["User Operation<br/>'Filter rows where x > 0'"]
    end

    subgraph "Code Entity Space"
        COLL["dask.dataframe.DataFrame"]
        EXPR["dask._expr.Expr"]
        HLG["dask.highlevelgraph.HighLevelGraph"]
        LAYER["dask.highlevelgraph.MaterializedLayer"]
    end

    OP -->|calls| COLL
    COLL -->|creates| EXPR
    EXPR -->|optimizes to| HLG
    HLG -->|contains| LAYER
```

**Sources:** [dask/delayed.py:115-165](), [dask/base.py:200-205](), [dask/dataframe/__init__.py:25-54]()

## Compute and Persist Operations

The transition from lazy collections to concrete results is handled by two primary operations defined in `dask/base.py`:

1.  **`compute(*args, **kwargs)`**: Triggers the scheduler to execute the task graph and returns the result as a local Python object (e.g., a Pandas DataFrame or NumPy array) [dask/base.py:55]().
2.  **`persist(*args, **kwargs)`**: Triggers execution but keeps the results in distributed memory, returning a new collection that points to these materialized tasks [dask/base.py:56]().

**Sources:** [dask/base.py:50-65](), [dask/delayed.py:54-60]()

## Inter-Collection Conversions

Dask supports moving data between collection types to leverage specific API strengths (e.g., using Bag for initial text cleanup, then converting to DataFrame for tabular analysis).

| From | To | Method/Function |
|------|----|-----------------|
| **DataFrame** | **Array** | `df.to_dask_array(lengths=True)` [docs/source/array-creation.rst:189-192]() |
| **DataFrame** | **Bag** | `df.to_bag()` [dask/dataframe/__init__.py:48]() |
| **Array** | **DataFrame** | `dd.from_dask_array(arr)` [dask/dataframe/__init__.py:32]() |
| **Bag** | **DataFrame** | `bag.to_dataframe()` [docs/source/bag-api.rst:61]() |
| **Any** | **Delayed** | `collection.to_delayed()` [dask/delayed.py:166-173]() |

**Sources:** [docs/source/array-creation.rst:164-175](), [docs/source/bag-api.rst:54-64](), [dask/dataframe/__init__.py:25-54]()

## Partitioning and Metadata

Each collection maintains internal metadata to manage its partitions:
- **DataFrame**: Uses `_meta` (a schema-only Pandas object) and `divisions` (index boundaries) [docs/source/dataframe-api.rst:37-41]().
- **Array**: Uses `chunks` (a tuple of block sizes) and `dtype` [docs/source/array.rst:62-65]().
- **Bag**: Uses `npartitions` but lacks a strict schema [docs/source/bag.rst:27-28]().

**Sources:** [dask/tests/test_base.py:82-85](), [docs/source/array-creation.rst:181-184](), [docs/source/bag.rst:103-115]()

---

# Page: DataFrame

# DataFrame

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dask/dataframe/__init__.py](dask/dataframe/__init__.py)
- [dask/dataframe/backends.py](dask/dataframe/backends.py)
- [dask/dataframe/core.py](dask/dataframe/core.py)
- [dask/dataframe/dispatch.py](dask/dataframe/dispatch.py)
- [dask/dataframe/io/__init__.py](dask/dataframe/io/__init__.py)
- [dask/dataframe/partitionquantiles.py](dask/dataframe/partitionquantiles.py)
- [dask/dataframe/tests/test_dataframe.py](dask/dataframe/tests/test_dataframe.py)
- [dask/dataframe/tests/test_hashing.py](dask/dataframe/tests/test_hashing.py)
- [dask/dataframe/tests/test_utils_dataframe.py](dask/dataframe/tests/test_utils_dataframe.py)
- [dask/dataframe/utils.py](dask/dataframe/utils.py)
- [docs/source/dataframe-api.rst](docs/source/dataframe-api.rst)
- [docs/source/dataframe-create.rst](docs/source/dataframe-create.rst)

</details>



## Purpose and Scope

This document describes the Dask DataFrame system, which provides a Pandas-like API for distributed, partitioned tabular data. Dask DataFrame enables parallel and out-of-core computation on datasets that may be larger than memory by partitioning data across multiple chunks and executing operations in parallel.

For information about specific I/O formats (Parquet, CSV, HDF5, SQL), see [DataFrame I/O Operations](#3.1.6). For details on the query planning system that optimizes DataFrame operations, see [Query Planning with dask-expr](#3.1.5).

## Overview

Dask DataFrame mimics the Pandas API to allow users familiar with Pandas to scale their workflows to larger datasets with minimal code changes. Each Dask DataFrame consists of multiple Pandas DataFrames (partitions) arranged along an index, enabling embarrassingly parallel operations on the partitions.

```mermaid
graph TB
    User["User Code<br/>df.groupby('x').mean()"]
    
    subgraph "Dask DataFrame Layer"
        DF["DataFrame/Series<br/>Collection Interface"]
        EXPR["dask-expr Backend<br/>Logical Query Plan"]
        META["Metadata _meta<br/>Empty pd.DataFrame"]
        DIV["Divisions<br/>Index Boundaries"]
    end
    
    subgraph "Execution Layer"
        HLG["HighLevelGraph<br/>Task Dependencies"]
        PARTS["Partitions<br/>pd.DataFrame chunks"]
    end
    
    subgraph "Pandas Layer"
        PD1["pandas.DataFrame<br/>Partition 0"]
        PD2["pandas.DataFrame<br/>Partition 1"]
        PD3["pandas.DataFrame<br/>Partition N"]
    end
    
    User --> DF
    DF --> EXPR
    DF --> META
    DF --> DIV
    EXPR --> HLG
    HLG --> PARTS
    PARTS --> PD1
    PARTS --> PD2
    PARTS --> PD3
```

**Dask DataFrame Architecture Overview**

Sources: [dask/dataframe/core.py:1-486](), [dask/dataframe/__init__.py:25-54]()

### Relationship to Pandas

Dask DataFrame operations closely mirror Pandas operations but operate lazily - they build a task graph rather than executing immediately. When `.compute()` is called, the task graph is optimized and executed. Dask uses `pandas.set_option("compute.use_numexpr", False)` to ensure consistent behavior [dask/dataframe/core.py:32-32]().

| Dask DataFrame | Pandas DataFrame | Key Differences |
|----------------|------------------|-----------------|
| `dd.DataFrame` | `pd.DataFrame` | Partitioned, lazy evaluation |
| `dd.Series` | `pd.Series` | Partitioned, lazy evaluation |
| `dd.Index` | `pd.Index` | Partitioned, may have known divisions |
| `.compute()` | N/A | Triggers execution [dask/base.py:23-23]() |
| `.persist()` | N/A | Executes and keeps in memory |

Sources: [dask/dataframe/core.py:1-50](), [dask/dataframe/tests/test_dataframe.py:78-97]()

### The dask-expr Backend

Dask DataFrame uses `dask-expr` as its primary query planning backend. This is enforced by `_dask_expr_enabled()` which raises `NotImplementedError` if the legacy implementation is requested via config [dask/dataframe/__init__.py:4-11](). The `dask-expr` system represents operations as expression trees that can be optimized before execution.

```mermaid
graph LR
    subgraph "User Operations"
        OP1["df['x']"]
        OP2["filter"]
        OP3["groupby"]
        OP4["mean()"]
    end
    
    subgraph "Expression Tree"
        EXPR1["Projection 'x'"]
        EXPR2["Filter"]
        EXPR3["GroupBy"]
        EXPR4["Aggregation"]
    end
    
    subgraph "Optimization"
        OPT1["Column Pruning"]
        OPT2["Predicate Pushdown"]
        OPT3["Fusion"]
    end
    
    subgraph "Execution"
        TASKS["Task Graph<br/>Optimized Operations"]
    end
    
    OP1 --> EXPR1
    OP2 --> EXPR2
    OP3 --> EXPR3
    OP4 --> EXPR4
    
    EXPR1 --> OPT1
    EXPR2 --> OPT2
    EXPR3 --> OPT3
    EXPR4 --> OPT3
    
    OPT1 --> TASKS
    OPT2 --> TASKS
    OPT3 --> TASKS
```

**Expression-Based Query Planning in dask-expr**

Sources: [dask/dataframe/__init__.py:4-14](), [dask/dataframe/utils.py:57-59]()

## Core Concepts

### Partitions and Divisions

A Dask DataFrame is split into **partitions** - multiple Pandas DataFrames that collectively represent the full dataset. The boundaries between partitions are called **divisions**.

**Divisions** are the values of the index at partition boundaries. For a DataFrame with `npartitions=3`, there are 4 division values (including start and end). Divisions enable efficient operations when data is sorted by the index. `valid_divisions` is used to verify these boundaries [dask/dataframe/utils.py:30-30]().

- **Known divisions**: The DataFrame is sorted and division values are known (e.g., `[0, 10, 20, 30]`).
- **Unknown divisions**: Division values are `None` - operations requiring sorted data will trigger a shuffle.

```mermaid
graph TB
    subgraph "DataFrame with Known Divisions"
        DIV["divisions = [0, 100, 200, 300]"]
        
        P0["Partition 0<br/>Index: 0-99<br/>Length: 100"]
        P1["Partition 1<br/>Index: 100-199<br/>Length: 100"]
        P2["Partition 2<br/>Index: 200-299<br/>Length: 100"]
    end
    
    subgraph "DataFrame with Unknown Divisions"
        UDIV["divisions = [None, None, None, None]"]
        
        UP0["Partition 0<br/>Index: unknown<br/>Length: 100"]
        UP1["Partition 1<br/>Index: unknown<br/>Length: 100"]
        UP2["Partition 2<br/>Index: unknown<br/>Length: 100"]
    end
    
    DIV --> P0
    DIV --> P1
    DIV --> P2
    
    UDIV --> UP0
    UDIV --> UP1
    UDIV --> UP2
```

**Partitions and Divisions Structure**

Sources: [dask/dataframe/core.py:63-89](), [dask/dataframe/utils.py:30-30]()

### Metadata (_meta)

The `_meta` attribute stores an empty Pandas DataFrame/Series with the correct column names, dtypes, and index properties [dask/dataframe/utils.py:86-98](). This metadata enables Dask to validate operations and determine output types without computing actual data.

Metadata serves several purposes:
- **Type inference**: Determine result types of operations.
- **Column validation**: Ensure columns exist before computation via `check_matching_columns` [dask/dataframe/core.py:109-109]().
- **Schema enforcement**: Maintain consistent dtypes across partitions via `apply_and_enforce` [dask/dataframe/core.py:92-115]().

The `make_meta` function constructs metadata from various inputs (Pandas objects, dicts, tuples) [dask/dataframe/dispatch.py:95-136]().

Sources: [dask/dataframe/utils.py:86-98](), [dask/dataframe/dispatch.py:95-136](), [dask/dataframe/core.py:92-115]()

### Task Graph Representation

DataFrame operations build a task graph where each task operates on a single partition. The `HighLevelGraph` structure organizes tasks into layers, with dependencies between layers representing the computation flow.

```mermaid
graph TB
    subgraph "Task Graph Structure"
        READ["Read Layer<br/>read-csv-0<br/>read-csv-1<br/>read-csv-2"]
        
        FILTER["Filter Layer<br/>filter-0<br/>filter-1<br/>filter-2"]
        
        GROUPBY["GroupBy Layer<br/>chunk-0, chunk-1, chunk-2<br/>combine-0, combine-1<br/>aggregate-final"]
        
        RESULT["Result<br/>Single partition"]
    end
    
    READ --> FILTER
    FILTER --> GROUPBY
    GROUPBY --> RESULT
```

**Example Task Graph for GroupBy Operation**

Sources: [dask/dataframe/core.py:1-50](), [dask/dataframe/__init__.py:89-89]()

## DataFrame and Series Classes

The main user-facing classes are `DataFrame`, `Series`, `Index`, and `Scalar` [dask/dataframe/__init__.py:76-79](). These are exported from the `dask_expr` backend.

Key methods available on DataFrame/Series:
- **Selection**: `.loc[]`, `.iloc[]`, column access via `df['col']` [docs/source/dataframe-api.rst:55-67]().
- **Computation**: `.compute()`, `.persist()` [docs/source/dataframe-api.rst:24-89]().
- **Aggregation**: `.mean()`, `.sum()`, `.std()`, `.count()` [docs/source/dataframe-api.rst:27-141]().
- **GroupBy**: `.groupby()` [docs/source/dataframe-api.rst:50-50]().
- **Reshaping**: `.merge()`, `.join()`, `.concat()` [docs/source/dataframe-api.rst:64-83]().

Sources: [dask/dataframe/__init__.py:25-54](), [docs/source/dataframe-api.rst:1-345]()

## Core Operations

### Element-wise Operations

Element-wise operations (arithmetic, comparisons, string methods) execute independently on each partition. These operations preserve divisions and are embarrassingly parallel.

Sources: [dask/dataframe/tests/test_dataframe.py:85-99](), [docs/source/dataframe-api.rst:14-139]()

### Reductions

Reductions (sum, mean, var, std) use a tree reduction pattern with chunk, combine, and finalize stages. Variance and covariance require special handling to maintain numerical stability by computing sums and counts in chunks [dask/dataframe/core.py:163-200]().

```mermaid
graph TB
    subgraph "Chunk Phase"
        P0["Partition 0<br/>chunk_sum = 100<br/>chunk_count = 50"]
        P1["Partition 1<br/>chunk_sum = 150<br/>chunk_count = 50"]
        P2["Partition 2<br/>chunk_sum = 200<br/>chunk_count = 50"]
        P3["Partition 3<br/>chunk_sum = 250<br/>chunk_count = 50"]
    end
    
    subgraph "Combine Phase"
        C0["Combine 0+1<br/>sum = 250<br/>count = 100"]
        C1["Combine 2+3<br/>sum = 450<br/>count = 100"]
    end
    
    subgraph "Finalize Phase"
        F["Final Aggregate<br/>sum = 700<br/>count = 200<br/>mean = 3.5"]
    end
    
    P0 --> C0
    P1 --> C0
    P2 --> C1
    P3 --> C1
    
    C0 --> F
    C1 --> F
```

**Tree Reduction for Aggregations**

Sources: [dask/dataframe/core.py:163-219](), [dask/dataframe/core.py:316-365]()

### apply_and_enforce

The `apply_and_enforce` function applies a user-defined function to data and enforces that the output matches expected metadata [dask/dataframe/core.py:92-115]().

This function:
- Executes the user function on partition data.
- Checks if result matches expected metadata type (DataFrame/Series) via `is_dataframe_like` [dask/dataframe/core.py:101-101]().
- For empty results, returns the metadata structure [dask/dataframe/core.py:107-107]().
- Renames columns to match expected schema via `_rename` [dask/dataframe/core.py:113-113]().

Sources: [dask/dataframe/core.py:92-115](), [dask/dataframe/core.py:117-161]()

## GroupBy Operations

GroupBy operations split data by grouping keys, apply operations to each group, and combine results. Standard aggregations use the `Aggregation` class [dask/dataframe/groupby.py:55-55]().

### Aggregation Pattern

Aggregations use the chunk/agg/finalize stages. For details, see [GroupBy and Aggregation](#3.1.2).

Sources: [dask/dataframe/groupby.py:55-55](), [dask/dataframe/__init__.py:55-55]()

## Shuffling and Repartitioning

Shuffling redistributes data across partitions according to some key. This is necessary for operations like `set_index` and `merge` on non-aligned columns.

### Partition Quantiles

To determine new partition divisions when changing the index, Dask uses approximate percentiles calculated in one pass over the data [dask/dataframe/partitionquantiles.py:1-9](). The `sample_percentiles` function constructs these percentiles based on the number of old and new partitions [dask/dataframe/partitionquantiles.py:86-107]().

For details, see [Shuffling and Repartitioning](#3.1.3).

Sources: [dask/dataframe/partitionquantiles.py:1-142]()

## Multi-DataFrame Operations

Merge, join, and concat operations allow combining multiple DataFrames. Dask uses various strategies depending on partition alignment. For details, see [Multi-DataFrame Operations](#3.1.4).

Sources: [dask/dataframe/__init__.py:30-43]()

## DataFrame I/O Operations

Dask supports a wide variety of file formats and storage backends.

| Format | Read Function | Write Function |
|--------|---------------|----------------|
| Parquet | `read_parquet` | `to_parquet` |
| CSV | `read_csv` | `to_csv` |
| HDF5 | `read_hdf` | `to_hdf` |
| ORC | `read_orc` | `to_orc` |
| JSON | `read_json` | `to_json` |
| SQL | `read_sql` | `to_sql` |

Sources: [dask/dataframe/io/__init__.py:1-14](), [docs/source/dataframe-create.rst:26-44]()

For details, see [DataFrame I/O Operations](#3.1.6).

---

# Page: DataFrame Core Operations

# DataFrame Core Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dask/dataframe/accessor.py](dask/dataframe/accessor.py)
- [dask/dataframe/categorical.py](dask/dataframe/categorical.py)
- [dask/dataframe/core.py](dask/dataframe/core.py)
- [dask/dataframe/indexing.py](dask/dataframe/indexing.py)
- [dask/dataframe/rolling.py](dask/dataframe/rolling.py)
- [dask/dataframe/tests/test_accessors.py](dask/dataframe/tests/test_accessors.py)
- [dask/dataframe/tests/test_categorical.py](dask/dataframe/tests/test_categorical.py)
- [dask/dataframe/tests/test_dataframe.py](dask/dataframe/tests/test_dataframe.py)
- [dask/dataframe/tests/test_indexing.py](dask/dataframe/tests/test_indexing.py)
- [dask/dataframe/tests/test_reshape.py](dask/dataframe/tests/test_reshape.py)
- [dask/dataframe/tests/test_rolling.py](dask/dataframe/tests/test_rolling.py)
- [dask/dataframe/tests/test_ufunc.py](dask/dataframe/tests/test_ufunc.py)
- [dask/dataframe/tests/test_utils_dataframe.py](dask/dataframe/tests/test_utils_dataframe.py)
- [dask/dataframe/utils.py](dask/dataframe/utils.py)

</details>



## Purpose and Scope

This document covers the fundamental operations, metadata management, divisions, and partition-wise operations that form the foundation of Dask DataFrame and Series. These core concepts enable Dask to parallelize pandas-like operations across multiple partitions while maintaining correctness and type safety.

Related topics covered elsewhere:
- For groupby and aggregation operations, see [3.1.2]()
- For shuffling and repartitioning, see [3.1.3]()  
- For merge, join, and concat operations, see [3.1.4]()
- For query planning with dask-expr, see [3.1.5]()
- For I/O operations, see [3.1.6]()

## Metadata Management

### The _meta Attribute

Every Dask DataFrame and Series has a `_meta` attribute storing an empty pandas object with the same dtypes, column names, and index information as the expected result. This metadata is essential for:
- Type checking without triggering computation.
- Determining output structure before execution.
- Validating operations produce correct output types.

### Creating and Validating Metadata

The `make_meta` function [dask/dataframe/utils.py:23-24]() creates appropriate metadata objects from various inputs:
- Dict of `{column: dtype}` pairs [dask/dataframe/tests/test_utils_dataframe.py:88-96]().
- Iterable of `(column, dtype)` tuples [dask/dataframe/tests/test_utils_dataframe.py:99-107]().
- For Series: tuple of `(name, dtype)` [dask/dataframe/tests/test_utils_dataframe.py:110-114]().
- Empty pandas DataFrame/Series/Index [dask/dataframe/tests/test_utils_dataframe.py:35-81]().

The `check_meta` function [dask/dataframe/utils.py:20]() (tested in [dask/dataframe/tests/test_utils_dataframe.py:20]()) validates that computed results match expected metadata.

### Categorical Handling

Dask uses `UNKNOWN_CATEGORIES` [dask/dataframe/utils.py:173]() as a sentinel for categorical columns with unknown categories. This is critical because pandas often requires known categories for operations like `get_dummies` [dask/dataframe/tests/test_reshape.py:175-188]().

| Function | Location | Purpose |
|----------|----------|---------|
| `has_known_categories` | [dask/dataframe/utils.py:176-188]() | Returns True if `UNKNOWN_CATEGORIES` is not in the cat.categories. |
| `strip_unknown_categories` | [dask/dataframe/utils.py:191-217]() | Replaces unknown categoricals with empty categoricals to prevent leaking the sentinel into results. |

**Metadata Management Architecture**

```mermaid
graph TB
    UserOp["User Operation<br/>df.map_partitions(func)"]
    MetaInfer["Metadata Inference<br/>Sample Execution"]
    MakeMeta["make_meta()<br/>dask/dataframe/utils.py"]
    
    UserOp -->|"no meta provided"| MetaInfer
    UserOp -->|"meta provided"| MakeMeta
    MetaInfer -->|"raise_on_meta_error"| MakeMeta
    MakeMeta --> MetaStore["_meta attribute"]
    
    CheckMeta["check_meta()<br/>utils.py"]
    ComputeResult["Computed Result"]
    
    MetaStore --> CheckMeta
    ComputeResult --> CheckMeta
    CheckMeta -->|"types match"| ValidResult["Valid Result"]
    CheckMeta -->|"types differ"| ErrorMsg["Metadata Mismatch Error"]
    
    CatOps["Categorical Operations"]
    HasKnown["has_known_categories<br/>utils.py:176-188"]
    StripUnknown["strip_unknown_categories<br/>utils.py:191-217"]
    Sentinel["UNKNOWN_CATEGORIES sentinel"]
    
    MetaStore --> CatOps
    CatOps --> HasKnown
    CatOps --> StripUnknown
    HasKnown -.->|"checks for"| Sentinel
    StripUnknown -.->|"removes"| Sentinel
```
Sources: [dask/dataframe/utils.py:173-217](), [dask/dataframe/tests/test_utils_dataframe.py:35-200]()

## Divisions

Divisions are the boundaries between partitions that define which index values belong to which partition. They enable efficient partition pruning and aligned operations.

### Division Structure

For a DataFrame with `n` partitions, there are `n+1` division values: `[div0, div1, div2, ..., divn]` [dask/dataframe/indexing.py:18-26]().

- Partition 0: rows with index `div0 <= idx < div1`.
- Partition i: rows with index `divi <= idx < divi+1`.
- Partition n-1: rows with index `divn-1 <= idx <= divn` (inclusive both ends).

### Division Management

The `valid_divisions` function [dask/dataframe/utils.py:30]() checks if a sequence of divisions is valid. Divisions must be sorted and, except for the last element, unique [dask/dataframe/core.py:87-89]().

**Known vs Unknown Divisions**
- **Known divisions**: Specific values (e.g., timestamps or integers) allowing partition pruning in `.loc` [dask/dataframe/indexing.py:31-32]().
- **Unknown divisions**: Represented by `None` values (e.g., `[None, None, None]`) [dask/dataframe/indexing.py:27-29]().

### Index Value Mapping

Dask provides utilities to locate partitions for specific index values:
- `_partition_of_index_value`: Finds the single partition index for a value using `bisect_right` [dask/dataframe/indexing.py:15-32]().
- `_partitions_of_index_values`: Maps a list of values to their respective partitions [dask/dataframe/indexing.py:35-65]().

**Division System Diagram**

```mermaid
graph TB
    subgraph "Partition Layout"
        Div["Divisions:<br/>[0, 5, 10]"]
        P0["Partition 0<br/>index: [0, 5)"]
        P1["Partition 1<br/>index: [5, 10]"]
    end
    
    subgraph "Division Logic"
        PartVal["_partition_of_index_value()<br/>indexing.py:15-32"]
        PartsVals["_partitions_of_index_values()<br/>indexing.py:35-65"]
        Coerce["_coerce_loc_index()<br/>indexing.py:68-77"]
    end
    
    subgraph "Operations Using Divisions"
        LocIndexing["loc Indexing<br/>dask/dataframe/indexing.py"]
        Bisect["bisect_right"]
    end
    
    Div --> P0
    Div --> P1
    
    PartVal --> Bisect
    PartsVals --> Bisect
    PartVal --> Coerce
    
    LocIndexing --> PartVal
    LocIndexing --> PartsVals
```
Sources: [dask/dataframe/indexing.py:15-77](), [dask/dataframe/core.py:63-89]()

## Partition-wise Operations

Partition-wise operations apply functions independently to each partition, forming the foundation of Dask DataFrame's parallelism.

### The apply_and_enforce Pattern

The `apply_and_enforce` function [dask/dataframe/core.py:92-114]() wraps user functions to ensure outputs match metadata. It is frequently used in `map_partitions` to guarantee consistency.

1. Extracts `_func` and `_meta` from keyword arguments [dask/dataframe/core.py:96-97]().
2. Executes the function [dask/dataframe/core.py:98]().
3. If the result is a scalar but meta is a Series, it converts the scalar [dask/dataframe/core.py:104-105]().
4. Validates columns match via `check_matching_columns` [dask/dataframe/core.py:109]().
5. Renames the result to match the metadata's name or columns using `_rename` [dask/dataframe/core.py:113]().

### Concatenation with _concat

The `_concat` function [dask/dataframe/core.py:35-54]() combines partition results. It filters out empty partitions because pandas frequently has inconsistent dtypes in results between empty and non-empty frames [dask/dataframe/core.py:45-49]().

### Column and Name Management

The `_rename` function [dask/dataframe/core.py:117-160]() efficiently renames columns for DataFrames or the `name` attribute for Series/Indices. It uses `copy(deep=False)` for DataFrames to avoid expensive data copies [dask/dataframe/core.py:150-151]().

**Partition-wise Operation Flow**

```mermaid
graph TB
    subgraph "Input"
        UserFunc["User Function"]
        MapPart["map_partitions Call"]
    end
    
    subgraph "Per-Partition Execution"
        Wrap["apply_and_enforce<br/>core.py:92-114"]
        FuncExec["Execute _func"]
        CheckMatch["check_matching_columns<br/>utils.py"]
        RenameSub["_rename()<br/>core.py:117-160"]
        
        Wrap --> FuncExec
        FuncExec --> CheckMatch
        CheckMatch --> RenameSub
    end
    
    subgraph "Combination Phase"
        Concat["_concat()<br/>core.py:35-54"]
        FilterEmpty["Filter len(i) > 0"]
        ActualConcat["methods.concat()"]
        
        FilterEmpty --> ActualConcat
    end
    
    UserFunc --> MapPart
    MapPart --> Wrap
    RenameSub --> Concat
    Concat --> FilterEmpty
```
Sources: [dask/dataframe/core.py:35-160](), [dask/dataframe/utils.py:108-113]()

## Indexing Operations

### Label-based Indexing: loc

Dask supports `.loc` indexing for both known and unknown divisions.
- **Known Divisions**: Dask uses the divisions to determine which partitions to load [dask/dataframe/indexing.py:15-32]().
- **Partial String Selection**: Supported for `DatetimeIndex` and `PeriodIndex` via `_maybe_partial_time_string` [dask/dataframe/indexing.py:80-115](). This converts strings like "2023" into appropriate slices.

### Overlapping Operations

For operations that require data from adjacent partitions (e.g., rolling windows or shifts), Dask uses `map_overlap`.
- `overlap_chunk`: Handles the logic of combining data and trimming the result [dask/dataframe/rolling.py:8-32]().
- `CombinedOutput`: A specialized type used to pass partition length information alongside the data [dask/dataframe/rolling.py:5]().

## Covariance and Correlation

Dask implements covariance and correlation using a parallel chunk-combine pattern to handle large datasets that don't fit in memory.

### Implementation Pattern

1. **Chunk**: `_cov_corr_chunk` [dask/dataframe/core.py:163-199]() calculates sums, counts, and covariance matrices per partition. It converts data to `float64` for stability [dask/dataframe/core.py:167]().
2. **Combine**: `_cov_corr_combine` [dask/dataframe/core.py:202-235]() merges the statistics from all chunks.
3. **Aggregate**: `_cov_corr_agg` [dask/dataframe/core.py:238-254]() performs final normalization and division by degrees of freedom (`ddof`).

**Covariance/Correlation Pipeline**

```mermaid
graph LR
    subgraph "Stage 1: Chunk"
        Chunk["_cov_corr_chunk<br/>core.py:163-199"]
    end
    
    subgraph "Stage 2: Combine"
        Combine["_cov_corr_combine<br/>core.py:202-235"]
    end
    
    subgraph "Stage 3: Aggregate"
        Agg["_cov_corr_agg<br/>core.py:238-254"]
    end
    
    Chunk -->|"dict(sum, count, cov)"| Combine
    Combine --> Agg
    Agg -->|"pd.DataFrame"| Result["Final Matrix"]
```
Sources: [dask/dataframe/core.py:163-254]()

## Accessors and Extensions

Dask mirrors the pandas accessor pattern (`.str`, `.dt`, `.cat`) by registering custom accessors on Dask collections.

### Accessor Registration

Utilities in `dask/dataframe/accessor.py` allow registering custom accessors:
- `register_dataframe_accessor`: [dask/dataframe/accessor.py:105-113]()
- `register_series_accessor`: [dask/dataframe/accessor.py:116-124]()
- `register_index_accessor`: [dask/dataframe/accessor.py:127-135]()

These use `CachedAccessor` [dask/dataframe/accessor.py:57-85]() to ensure the accessor object is only created once per collection instance.

### Binding Methods and Properties

Accessors are built by binding pandas methods to Dask:
- `_bind_method`: Wraps a pandas method to call `_function_map` on the Dask object [dask/dataframe/accessor.py:12-22]().
- `_bind_property`: Wraps a pandas property to call `_property_map` [dask/dataframe/accessor.py:25-44]().

Sources: [dask/dataframe/accessor.py:1-135](), [dask/dataframe/tests/test_accessors.py:29-60]()

---

# Page: GroupBy and Aggregation

# GroupBy and Aggregation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dask/dataframe/_compat.py](dask/dataframe/_compat.py)
- [dask/dataframe/groupby.py](dask/dataframe/groupby.py)
- [dask/dataframe/tests/test_arithmetics_reduction.py](dask/dataframe/tests/test_arithmetics_reduction.py)
- [dask/dataframe/tests/test_groupby.py](dask/dataframe/tests/test_groupby.py)
- [docs/source/dataframe-groupby.rst](docs/source/dataframe-groupby.rst)

</details>



## Purpose and Scope

This document describes Dask DataFrame's GroupBy and Aggregation system, which implements split-apply-combine operations for distributed data analysis. The system provides pandas-compatible groupby functionality with parallel execution across partitions. This page details the implementation of the `Aggregation` class, the chunk/combine/agg/finalize pattern, and the mechanics of shuffling required for unaligned groupings.

## Overview

GroupBy operations in Dask DataFrame follow a map-reduce pattern optimized for distributed computation. The system decomposes aggregations into stages that can be executed in parallel across partitions, then combined to produce final results. This approach minimizes data movement while maintaining compatibility with pandas groupby semantics.

### Architecture Diagram: Natural Language to Code Entity Space

This diagram maps the high-level concepts of the GroupBy system to specific functions and classes in the codebase.

```mermaid
graph TB
    subgraph "User API (dask.dataframe.groupby)"
        GB["DataFrameGroupBy / SeriesGroupBy"]
        AGG_METHOD["Aggregation Methods<br/>.sum(), .mean(), .var()"]
        CUSTOM["Custom Aggregation<br/>Aggregation class"]
    end
    
    subgraph "Logic & Decomposition"
        NORMALIZE["_normalize_spec()<br/>dask/dataframe/groupby.py"]
        BUILD_ARGS["_build_agg_args()<br/>dask/dataframe/groupby.py"]
        RAISE_UNALIGNED["_groupby_raise_unaligned()<br/>dask/dataframe/groupby.py"]
    end
    
    subgraph "Execution Primitives"
        CHUNK["_apply_chunk()<br/>_var_chunk()<br/>_cov_chunk()"]
        COMBINE["_var_agg()<br/>_cov_agg()"]
        FINALIZE["_cov_finalizer()<br/>finalize callables"]
    end
    
    subgraph "Data Movement (dask.dataframe.shuffle)"
        PARTITION_IDX["partitioning_index()<br/>Deterministic Hashing"]
        SHUFFLE_GRP["shuffle_group()<br/>Data Redistribution"]
    end
    
    GB --> AGG_METHOD
    GB --> CUSTOM
    
    AGG_METHOD --> NORMALIZE
    CUSTOM --> BUILD_ARGS
    NORMALIZE --> BUILD_ARGS
    
    BUILD_ARGS --> CHUNK
    BUILD_ARGS --> COMBINE
    BUILD_ARGS --> FINALIZE
    
    RAISE_UNALIGNED -->|Check Alignment| GB
    GB -->|If Unaligned| PARTITION_IDX
    PARTITION_IDX --> SHUFFLE_GRP
    SHUFFLE_GRP --> CHUNK
```

**Sources:** [dask/dataframe/groupby.py:1-200](), [dask/dataframe/groupby.py:610-767](), [dask/dataframe/shuffle.py:69-212]()

## The Aggregation Pattern

Dask implements aggregations using a four-stage pattern: **chunk**, **combine**, **agg**, and **finalize**. This pattern allows parallel computation across partitions while producing correct results for both associative and non-associative operations.

### Pattern Stages

| Stage | Purpose | Execution |
|-------|---------|-----------|
| **chunk** | Process each partition independently | Parallel across all partitions |
| **combine** | Combine intermediate results from chunks | Tree reduction (optional) |
| **agg** | Final aggregation of combined results | Single partition operation |
| **finalize** | Transform aggregated data to final form | Post-processing step |

### The Aggregation Class

Custom aggregations are defined using the `Aggregation` class, which encapsulates the chunk/agg/finalize pattern [dask/dataframe/groupby.py:197-256]().

```mermaid
graph LR
    subgraph "Aggregation Class [dask/dataframe/groupby.py]"
        AGG_CLASS["Aggregation"]
        NAME["name: str<br/>Unique ID"]
        CHUNK_FUNC["chunk: callable<br/>Input: SeriesGroupBy"]
        AGG_FUNC["agg: callable<br/>Input: SeriesGroupBy"]
        FINAL_FUNC["finalize: callable<br/>Optional post-process"]
    end
    
    AGG_CLASS --> NAME
    AGG_CLASS --> CHUNK_FUNC
    AGG_CLASS --> AGG_FUNC
    AGG_CLASS --> FINAL_FUNC
    
    CHUNK_FUNC --> |"Per Partition"| CHUNK_OUT["Series/Tuple"]
    AGG_FUNC --> |"Combine Chunks"| AGG_OUT["Series/Tuple"]
    FINAL_FUNC --> |"Transform"| FINAL_OUT["Final Result"]
```

**Sources:** [dask/dataframe/groupby.py:197-256]()

## Aggregation Specification and Normalization

The system accepts multiple specification formats for aggregations, which are normalized into a standard form by `_normalize_spec()` [dask/dataframe/groupby.py:610-693]().

### Normalization Flow

The normalization process ensures that whether a user provides a string, a list, or a nested dictionary, the execution engine receives a uniform list of tuples containing `(result_column, function, input_column)`.

```mermaid
graph TD
    INPUT["User Spec<br/>(func, list, or dict)"]
    NORM["_normalize_spec()<br/>dask/dataframe/groupby.py:610"]
    
    subgraph "Normalization Logic"
        IS_DICT{"is dict?"}
        ITER_COLS["Iterate Columns"]
        MAP_NESTED["Map Nested Dicts"]
    end
    
    OUTPUT["List of Tuples<br/>(res_col, func, in_col)"]
    
    INPUT --> NORM
    NORM --> IS_DICT
    IS_DICT -->|No| ITER_COLS
    IS_DICT -->|Yes| MAP_NESTED
    ITER_COLS --> OUTPUT
    MAP_NESTED --> OUTPUT
```

**Sources:** [dask/dataframe/groupby.py:610-693]()

## Statistical Aggregation Implementations

### Variance and Standard Deviation
The variance computation uses a numerically stable two-pass algorithm tracking sums, squared sums, and counts [dask/dataframe/groupby.py:352-394]().
- **Chunk Stage (`_var_chunk`)**: Computes `sum(x)`, `sum(x^2)`, and `count(x)` per partition [dask/dataframe/groupby.py:352-370]().
- **Aggregate Stage (`_var_agg`)**: Sums the components across partitions and applies the variance formula: `(sum_x2 - sum_x^2 / n) / (n - ddof)` [dask/dataframe/groupby.py:373-394]().

### Covariance and Correlation
Covariance requires tracking pairwise products between columns [dask/dataframe/groupby.py:435-554]().
- **`_mul_cols`**: Generates all pairwise column products for the covariance matrix [dask/dataframe/groupby.py:435-452]().
- **`_cov_chunk`**: Computes sums and products per partition [dask/dataframe/groupby.py:455-501]().
- **`_cov_finalizer`**: Computes the final matrix entries and optionally applies standard deviations for correlation [dask/dataframe/groupby.py:397-432]().

**Sources:** [dask/dataframe/groupby.py:352-554]()

## Shuffling and Alignment

When grouping by a column that is not the index, Dask must shuffle data to ensure all records for a given key reside in the same partition.

### Alignment Enforcement
Dask enforces alignment between the DataFrame and the grouping keys via `_groupby_raise_unaligned()` [dask/dataframe/groupby.py:57-101](). This prevents non-thread-safe pandas reindexing issues [dask/dataframe/groupby.py:58-65]().

### Shuffle Logic
1. **`partitioning_index`**: Uses deterministic hashing to assign each row to a target partition based on the grouping keys [dask/dataframe/shuffle.py:69-95]().
2. **`shuffle_group`**: Redistributes the data according to these indices [dask/dataframe/shuffle.py:168-212]().

**Sources:** [dask/dataframe/groupby.py:57-101](), [dask/dataframe/shuffle.py:69-212]()

## Specialized GroupBy Operations

### nunique (Unique Value Counting)
`nunique` is implemented as a multi-stage reduction to avoid double-counting across partitions:
1. **Chunk**: `drop_duplicates` on `[group_keys + value_col]` [dask/dataframe/groupby.py:562-580]().
2. **Combine**: Aggregate unique values from chunks and call `unique()` again [dask/dataframe/groupby.py:583-590]().
3. **Aggregate**: Perform final `nunique()` count.

### Transform and Shift
- **`_groupby_slice_transform`**: Handles `transform` operations, which require the output to have the same length as the input. It uses shuffling to align groups before applying the pandas transform [dask/dataframe/groupby.py:125-148]().
- **`_groupby_slice_shift`**: Implements group-aware shifting. If data was shuffled, it performs a `sort_index()` within partitions to maintain order before shifting [dask/dataframe/groupby.py:151-172]().

**Sources:** [dask/dataframe/groupby.py:125-172](), [dask/dataframe/groupby.py:562-590]()

## Key Code Entities Reference

| Entity | Type | Location | Purpose |
|--------|------|----------|---------|
| `Aggregation` | Class | [dask/dataframe/groupby.py:197]() | User-defined aggregation specification |
| `_normalize_spec` | Function | [dask/dataframe/groupby.py:610]() | Normalizes aggregation inputs |
| `_build_agg_args` | Function | [dask/dataframe/groupby.py:696]() | Constructs the chunk/agg/finalize callables |
| `_var_chunk` / `_var_agg` | Functions | [dask/dataframe/groupby.py:352]() | Variance implementation |
| `_cov_chunk` / `_cov_agg` | Functions | [dask/dataframe/groupby.py:455]() | Covariance implementation |
| `_groupby_raise_unaligned`| Function | [dask/dataframe/groupby.py:57]() | Safety check for unaligned grouping keys |
| `partitioning_index` | Function | [dask/dataframe/shuffle.py:69]() | Deterministic hashing for shuffles |

**Sources:** [dask/dataframe/groupby.py:1-800](), [dask/dataframe/shuffle.py:1-241]()

---

# Page: Shuffling and Repartitioning

# Shuffling and Repartitioning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dask/dataframe/backends.py](dask/dataframe/backends.py)
- [dask/dataframe/dispatch.py](dask/dataframe/dispatch.py)
- [dask/dataframe/methods.py](dask/dataframe/methods.py)
- [dask/dataframe/multi.py](dask/dataframe/multi.py)
- [dask/dataframe/partitionquantiles.py](dask/dataframe/partitionquantiles.py)
- [dask/dataframe/shuffle.py](dask/dataframe/shuffle.py)
- [dask/dataframe/tests/test_hashing.py](dask/dataframe/tests/test_hashing.py)
- [dask/dataframe/tests/test_merge_column_and_index.py](dask/dataframe/tests/test_merge_column_and_index.py)
- [dask/dataframe/tests/test_multi.py](dask/dataframe/tests/test_multi.py)
- [dask/dataframe/tests/test_shuffle.py](dask/dataframe/tests/test_shuffle.py)

</details>



This document describes Dask DataFrame's shuffling and repartitioning system, which handles the redistribution of data across partitions. This includes hash-based shuffling for operations like `set_index`, merge/join operations on unpartitioned columns, and the calculation of optimal partition boundaries using approximate quantiles.

For information about merges and joins on partitioned (aligned) indices, see [Multi-DataFrame Operations](#3.1.4). For query planning optimizations, see [Query Planning with dask-expr](#3.1.5).

## Overview and Purpose

Shuffling and repartitioning are critical operations when:
- Setting a new index column that requires data movement (`set_index`).
- Performing hash joins on unpartitioned columns [dask/dataframe/multi.py:41-55]().
- Rebalancing partitions for better parallelism (`repartition`).
- Grouping data by specific columns when partitions aren't already aligned.

The system provides deterministic, hash-based data distribution that ensures rows with the same key values end up in the same partition, enabling efficient parallel operations.

Sources: [dask/dataframe/shuffle.py:1-241](), [dask/dataframe/multi.py:1-55]()

## System Architecture

```mermaid
graph TB
    subgraph "High-Level Operations"
        SetIndex["set_index()<br/>DataFrame method"]
        Shuffle["shuffle()<br/>DataFrame method"]
        Repartition["repartition()<br/>Partition balancing"]
    end
    
    subgraph "Partitioning Strategy"
        PartIndex["partitioning_index()<br/>dask/dataframe/shuffle.py:69-96"]
        SetPartPre["set_partitions_pre()<br/>dask/dataframe/shuffle.py:110-139"]
        CalcQuantiles["Partition Quantiles<br/>dask/dataframe/partitionquantiles.py"]
    end
    
    subgraph "Shuffle Execution"
        ShuffleGroup["shuffle_group()<br/>dask/dataframe/shuffle.py:168-213"]
        ShuffleGroup2["shuffle_group_2()<br/>dask/dataframe/shuffle.py:141-158"]
        HashDispatch["hash_object_dispatch()<br/>dask/dataframe/dispatch.py:18"]
        GroupSplit["group_split_dispatch()<br/>dask/dataframe/dispatch.py:19"]
    end
    
    subgraph "Storage Backend"
        Partd["maybe_buffered_partd<br/>dask/dataframe/shuffle.py:16-62"]
        Collect["collect()<br/>dask/dataframe/shuffle.py:103-108"]
        Barrier["barrier()<br/>dask/dataframe/shuffle.py:98-101"]
    end
    
    SetIndex --> CalcQuantiles
    SetIndex --> SetPartPre
    Shuffle --> ShuffleGroup
    Shuffle --> ShuffleGroup2
    Repartition --> CalcQuantiles
    
    ShuffleGroup --> HashDispatch
    ShuffleGroup --> GroupSplit
    ShuffleGroup2 --> HashDispatch
    ShuffleGroup2 --> GroupSplit
    
    PartIndex --> HashDispatch
    SetPartPre --> PartIndex
    
    ShuffleGroup --> Partd
    Partd --> Collect
    Collect --> Barrier
```

Sources: [dask/dataframe/shuffle.py:1-241](), [dask/dataframe/partitionquantiles.py:1-117](), [dask/dataframe/dispatch.py:1-32]()

## Core Concepts

### Partitioning Index

The `partitioning_index` function computes a deterministic mapping from each record to a partition number [dask/dataframe/shuffle.py:69-73](). It uses hash-based partitioning to ensure identical rows are mapped to the same partition.

**Key characteristics:**
- Returns an array of partition indices [dask/dataframe/shuffle.py:85-86]().
- Uses `hash_object_dispatch` for hash computation [dask/dataframe/shuffle.py:92]().
- Deterministic: same input always produces same output.
- Handles all dtypes by casting to avoid nullability issues if `cast_dtype` is provided [dask/dataframe/shuffle.py:88-91]().

Sources: [dask/dataframe/shuffle.py:69-96]()

### Division-Based Partitioning

The `set_partitions_pre` function determines partitions based on pre-computed division boundaries [dask/dataframe/shuffle.py:110](). This is used when divisions are known (e.g., from quantile calculation) rather than using hash-based assignment.

**Key features:**
- Performs binary search on sorted divisions using `searchsorted` [dask/dataframe/shuffle.py:113]().
- Handles null values using the `na_position` parameter [dask/dataframe/shuffle.py:137]().
- Supports ascending and descending sort orders [dask/dataframe/shuffle.py:112-115]().
- Gracefully handles mixed null and non-null string comparisons that would otherwise cause `TypeError` or `ValueError` [dask/dataframe/shuffle.py:116-130]().

Sources: [dask/dataframe/shuffle.py:110-139]()

## Shuffle Operations

### shuffle_group Function

```mermaid
graph LR
    Input["Input DataFrame<br/>partition"]
    Hash["Hash Computation<br/>hash_object_dispatch()"]
    Compute["Compute target<br/>partition index"]
    Split["Group Split<br/>group_split_dispatch()"]
    Output["Dict of partitions<br/>{0: df0, 1: df1, ...}"]
    
    Input --> Hash
    Hash --> Compute
    Compute --> Split
    Split --> Output
```

The `shuffle_group` function is the core shuffle operation that splits a single DataFrame partition into multiple output partitions based on hash values [dask/dataframe/shuffle.py:168](). It is used in multi-stage shuffles to avoid a quadratic number of tasks [dask/dataframe/shuffle.py:181-182]().

**Algorithm:**
1. Compute hash values for specified columns (or the entire DataFrame) using `hash_object_dispatch` [dask/dataframe/shuffle.py:203]().
2. Apply modulo operation to determine target partitions [dask/dataframe/shuffle.py:205]().
3. Adjust for multi-stage shuffling using the `stage` parameter and `k` splits [dask/dataframe/shuffle.py:211]().
4. Use `group_split_dispatch` to efficiently split the data into a dictionary of DataFrames [dask/dataframe/shuffle.py:212]().

Sources: [dask/dataframe/shuffle.py:168-213]()

### shuffle_group_2 Function

A simpler, single-stage shuffle variant used for hash-based splitting [dask/dataframe/shuffle.py:141]().

**Differences from shuffle_group:**
- No multi-stage logic; it directly hashes and splits based on `nparts` [dask/dataframe/shuffle.py:152]().
- Returns a tuple: `(grouped_dict, empty_df_head)` where the empty DataFrame preserves metadata [dask/dataframe/shuffle.py:157]().

Sources: [dask/dataframe/shuffle.py:141-158]()

## Set Index Implementation

The `set_index` operation can proceed through two paths:

**Path 1: Known Divisions**
When divisions are explicitly provided:
1. Use `set_partitions_pre` to assign rows to partitions via binary search [dask/dataframe/shuffle.py:110-115]().
2. No shuffling required - just index assignment and repartitioning.

**Path 2: Unknown Divisions (Default)**
When divisions must be computed:
1. Sample percentiles from each partition [dask/dataframe/partitionquantiles.py:86-107]().
2. Merge samples across partitions to determine global divisions.
3. Perform hash-based shuffle to redistribute data [dask/dataframe/shuffle.py:168-196]().

Sources: [dask/dataframe/shuffle.py:110-139](), [dask/dataframe/partitionquantiles.py:86-107](), [dask/dataframe/tests/test_shuffle.py:168-194]()

## Partition Quantile Calculation

The partition quantile system determines optimal division boundaries for balanced partitioning. It uses an approximate algorithm to provide robust results in one pass over the data [dask/dataframe/partitionquantiles.py:3-6]().

### Three-Part Algorithm

The algorithm follows the standard streaming percentile approach [dask/dataframe/partitionquantiles.py:12-16]():

**1. Summarize (per partition):**
- Calculate multiple percentiles using `sample_percentiles` [dask/dataframe/partitionquantiles.py:18]().
- Returned percentiles include equally spaced percentiles and random percentiles [dask/dataframe/partitionquantiles.py:90-91]().
- Weight each value proportional to the length of the partition [dask/dataframe/partitionquantiles.py:19-20]().

**2. Merge:**
- Combine summaries to make a new summary [dask/dataframe/partitionquantiles.py:15]().
- Use `merge_sorted` of the values and their weights, typically via a reduction tree [dask/dataframe/partitionquantiles.py:21-22]().

**3. Compress:**
- Periodically compress a summary into a smaller summary [dask/dataframe/partitionquantiles.py:16]().
- In the Dask implementation, this combines weights of equal values [dask/dataframe/partitionquantiles.py:65-66]().

Sources: [dask/dataframe/partitionquantiles.py:1-138]()

### sample_percentiles Function

```python
def sample_percentiles(num_old, num_new, chunk_length, upsample=1.0, random_state=None):
    """
    Construct percentiles for a chunk for repartitioning.
    """
```

Key features:
- Adaptive sampling: The ratio of fixed percentiles to random percentiles depends on the change in partition count [dask/dataframe/partitionquantiles.py:122-127]().
- Scaling: The total number of percentiles calculated across all partitions scales as `npartitions**1.5` [dask/dataframe/partitionquantiles.py:64]().
- Always includes 0th and 100th percentiles to capture overall min and max [dask/dataframe/partitionquantiles.py:52-53]().

Sources: [dask/dataframe/partitionquantiles.py:86-142]()

## Shuffle Methods and Configuration

### Storage Backend (partd)

The disk-based shuffle method uses the `partd` library to spill data to disk when memory is constrained.

**maybe_buffered_partd class** [dask/dataframe/shuffle.py:16-19]():
- Factory for creating `partd` instances.
- Supports compression via the `dataframe.shuffle.compression` configuration [dask/dataframe/shuffle.py:24]().
- Handles temporary directory management via `temporary_directory` config [dask/dataframe/shuffle.py:22]().
- If serialized, it returns a non-buffered `partd` instance [dask/dataframe/shuffle.py:18]().

**collect function** [dask/dataframe/shuffle.py:103]():
- Retrieves partitions from `partd` [dask/dataframe/shuffle.py:106]().
- Ensures cleanup on exceptions using `ensure_cleanup_on_exception` [dask/dataframe/shuffle.py:105]().

Sources: [dask/dataframe/shuffle.py:16-108]()

### Shuffle Utilities

**barrier function** [dask/dataframe/shuffle.py:98]():
- Synchronization primitive for shuffle operations; it consumes all arguments before returning [dask/dataframe/shuffle.py:99-100]().

**shuffle_group_get function** [dask/dataframe/shuffle.py:160]():
- Retrieves a specific partition index `i` from the results of a grouping operation [dask/dataframe/shuffle.py:162-165]().

Sources: [dask/dataframe/shuffle.py:98-166]()

## Integration with Multi-DataFrame Operations

When joining along an unpartitioned index or arbitrary column, Dask performs a hash-join by shuffling data in each input [dask/dataframe/multi.py:44-46]().

**Hash Join Stages** [dask/dataframe/multi.py:50-54]():
1. **Shuffle**: Each input is shuffled on the specified column using `dd.shuffle`.
2. **Parallel Join**: An embarrassingly parallel join is performed across the now-aligned shuffled inputs.

Sources: [dask/dataframe/multi.py:1-55]()

---

# Page: Multi-DataFrame Operations

# Multi-DataFrame Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dask/dataframe/dask_expr/_concat.py](dask/dataframe/dask_expr/_concat.py)
- [dask/dataframe/dask_expr/_merge.py](dask/dataframe/dask_expr/_merge.py)
- [dask/dataframe/dask_expr/_merge_asof.py](dask/dataframe/dask_expr/_merge_asof.py)
- [dask/dataframe/dask_expr/tests/test_concat.py](dask/dataframe/dask_expr/tests/test_concat.py)
- [dask/dataframe/dask_expr/tests/test_distributed.py](dask/dataframe/dask_expr/tests/test_distributed.py)
- [dask/dataframe/dask_expr/tests/test_merge_asof.py](dask/dataframe/dask_expr/tests/test_merge_asof.py)
- [dask/dataframe/methods.py](dask/dataframe/methods.py)
- [dask/dataframe/multi.py](dask/dataframe/multi.py)
- [dask/dataframe/shuffle.py](dask/dataframe/shuffle.py)
- [dask/dataframe/tests/test_merge_column_and_index.py](dask/dataframe/tests/test_merge_column_and_index.py)
- [dask/dataframe/tests/test_multi.py](dask/dataframe/tests/test_multi.py)
- [dask/dataframe/tests/test_shuffle.py](dask/dataframe/tests/test_shuffle.py)
- [docs/source/array-gufunc.rst](docs/source/array-gufunc.rst)
- [docs/source/dataframe-indexing.rst](docs/source/dataframe-indexing.rst)
- [docs/source/spark.rst](docs/source/spark.rst)
- [docs/source/support.rst](docs/source/support.rst)

</details>



## Purpose and Scope

This page documents operations that combine multiple DataFrames in Dask, including `merge`, `join`, and `concat`. These operations handle both aligned partitions (where divisions are known and compatible) and unaligned partitions (requiring shuffle operations). This implementation is primarily driven by the `dask-expr` query planning engine which optimizes these operations before graph construction.

## Architectural Overview

Multi-DataFrame operations in Dask fall into two fundamental categories based on how partitions interact:

**Aligned Partitions**: When DataFrames are joined on their index with known, compatible divisions, Dask can determine exactly which partitions interact with each other. This enables efficient, embarrassingly parallel operations.

**Unaligned Partitions**: When joining on arbitrary columns or when divisions are unknown, any partition from one DataFrame may interact with any partition from another. This requires a shuffle operation to redistribute data.

### High-Level Flow

```mermaid
graph TB
    Input["Multiple DataFrames"]
    CheckDivisions{"Known<br/>Divisions?"}
    CheckAligned{"Aligned<br/>on Index?"}
    AlignPath["Aligned Join Path"]
    ShufflePath["Shuffle Join Path"]
    AlignOp["Repartition / Align"]
    ParallelJoin["Parallel merge_chunk<br/>per partition"]
    ShuffleOp["RearrangeByColumn / Shuffle"]
    Result["Result DataFrame"]
    
    Input --> CheckDivisions
    CheckDivisions -->|Yes| CheckAligned
    CheckDivisions -->|No| ShufflePath
    CheckAligned -->|Yes| AlignPath
    CheckAligned -->|No| ShufflePath
    
    AlignPath --> AlignOp
    AlignOp --> ParallelJoin
    ParallelJoin --> Result
    
    ShufflePath --> ShuffleOp
    ShuffleOp --> ParallelJoin
    ParallelJoin --> Result
```

Sources: [dask/dataframe/multi.py:1-55](), [dask/dataframe/dask_expr/_merge.py:54-92]()

## Aligned Partition Joins

When DataFrames have known divisions and are joined on their index, Dask performs a process to ensure partition boundaries match.

### Partition Alignment

The system ensures all input DataFrames have matching partition boundaries. If divisions differ, Dask uses `Repartition` [dask/dataframe/dask_expr/_merge.py:29-29]() to split and concatenate existing partitions until they align. This step is relatively cheap compared to a full shuffle.

### Partition Filtering and Pushdown

The `Merge` expression in `dask-expr` supports filter pushdown through joins. If a filter is applied after a merge, Dask attempts to push that filter into the underlying DataFrames before the join occurs [dask/dataframe/dask_expr/_merge.py:100-124]().

- **Left Join**: Predicates on left-side columns can be pushed down [dask/dataframe/dask_expr/_merge.py:111-111]().
- **Right Join**: Predicates on right-side columns can be pushed down [dask/dataframe/dask_expr/_merge.py:113-113]().
- **Inner Join**: Predicates on either side can be pushed down.

### Parallel Merge

Once aligned, each partition pair is merged independently using `merge_chunk` [dask/dataframe/multi.py:77-144]().

```mermaid
graph LR
    L0["Left Partition 0"]
    L1["Left Partition 1"]
    R0["Right Partition 0"]
    R1["Right Partition 1"]
    
    MC0["merge_chunk"]
    MC1["merge_chunk"]
    
    O0["Output Partition 0"]
    O1["Output Partition 1"]
    
    L0 --> MC0
    R0 --> MC0
    MC0 --> O0
    
    L1 --> MC1
    R1 --> MC1
    MC1 --> O1
```

Sources: [dask/dataframe/multi.py:10-38](), [dask/dataframe/dask_expr/_merge.py:100-163]()

## Hash Joins via Shuffle

When joining on an arbitrary column or when divisions are unknown, Dask performs a hash join by shuffling data in each input by that column [dask/dataframe/multi.py:44-55]().

### Partitioning Index Algorithm

The `partitioning_index` function creates a deterministic mapping of rows to partitions [dask/dataframe/shuffle.py:69-95]().

**Process**:
1. Compute hash of the join column(s) using `hash_object_dispatch` [dask/dataframe/shuffle.py:92-92]().
2. Take modulo with number of partitions: `hash % npartitions` [dask/dataframe/shuffle.py:92-92]().
3. Return partition assignment array [dask/dataframe/shuffle.py:95-95]().

### Shuffle Group Implementation

The `shuffle_group` function splits a DataFrame into groups based on partition assignment [dask/dataframe/shuffle.py:168-212](). For large numbers of partitions, Dask uses multi-stage shuffling to avoid a quadratic number of tasks [dask/dataframe/shuffle.py:181-183]().

Sources: [dask/dataframe/shuffle.py:69-95](), [dask/dataframe/shuffle.py:168-212]()

## Merge Implementation Details

### merge_chunk Function

The core merge operation per partition is handled by `merge_chunk` [dask/dataframe/multi.py:77-144]().

**Key Responsibilities**:
1. **Categorical Dtype Handling**: Unions categorical columns from both DataFrames to ensure consistent categories [dask/dataframe/multi.py:89-122]().
2. **Left-Semi Join Support**: Converts left-semi joins to inner joins with de-duplicated right DataFrame [dask/dataframe/multi.py:123-131]().
3. **Empty Left Frame Workaround**: Corrects column order if the left frame is empty [dask/dataframe/multi.py:136-137]().
4. **Empty Output Workaround**: Ensures empty merge results maintain correct index dtypes [dask/dataframe/multi.py:142-143]().

### Dtype Mismatch Warning

The `warn_dtype_mismatch` function checks for merge column dtype mismatches and issues a warning with an ASCII table showing the differences [dask/dataframe/multi.py:147-173]().

Sources: [dask/dataframe/multi.py:77-144](), [dask/dataframe/multi.py:147-173]()

## Merge Asof Operations

Merge asof is a specialized ordered join that matches on the nearest key rather than exact equality.

### Partition Pairing

The `pair_partitions` function determines which partitions from the left and right DataFrames need to be joined based on their divisions [dask/dataframe/multi.py:181-214]().

### Implementation logic

```mermaid
graph TB
    L["Left Divisions"]
    R["Right Divisions"]
    Pair["pair_partitions"]
    M["merge_asof_padded"]
    
    L --> Pair
    R --> Pair
    Pair --> M
```

Sources: [dask/dataframe/multi.py:181-214](), [dask/dataframe/multi.py:217-231]()

## Concat Operations

The `Concat` expression [dask/dataframe/dask_expr/_concat.py:27-27]() handles combining multiple DataFrames along an axis.

### Division Logic
- **Axis 0**: If divisions are monotonic (last of previous < first of next), they are combined [dask/dataframe/dask_expr/_concat.py:98-104](). Otherwise, divisions are marked unknown [dask/dataframe/dask_expr/_concat.py:110-110]().
- **Axis 1**: If DataFrames are co-aligned, divisions from the first DataFrame are used [dask/dataframe/dask_expr/_concat.py:90-90]().

### Dtype Coherence
Before concatenation, Dask ensures that all DataFrames have coherent dtypes by inserting `AsType` expressions where necessary to match the output metadata [dask/dataframe/dask_expr/_concat.py:186-201]().

Sources: [dask/dataframe/dask_expr/_concat.py:27-110](), [dask/dataframe/dask_expr/_concat.py:186-201]()

## Broadcast Joins

Broadcast joins are an optimization where a small DataFrame is replicated to all partitions of a large DataFrame, avoiding shuffles.

### Implementation in dask-expr
The `Merge` expression supports a `broadcast` parameter [dask/dataframe/dask_expr/_merge.py:79-79](). When broadcasting, the system identifies the broadcast side and avoids rearranging that side by columns [dask/dataframe/dask_expr/_merge.py:211-222]().

```mermaid
graph TB
    subgraph "Broadcast Join"
        LargeDF["Large DataFrame<br/>(Partitions 0..N)"]
        SmallDF["Small DataFrame<br/>(Broadcasted)"]
        MC["merge_chunk"]
        
        LargeDF --> MC
        SmallDF -- "Replicated" --> MC
    end
```

Sources: [dask/dataframe/dask_expr/_merge.py:67-92](), [dask/dataframe/dask_expr/_merge.py:211-222]()

## Code Entity Mapping

| Concept | Code Entity | File |
| :--- | :--- | :--- |
| Partition Alignment | `Repartition` | [dask/dataframe/dask_expr/_repartition.py]() |
| Merge Expression | `Merge` | [dask/dataframe/dask_expr/_merge.py:54-54]() |
| Concat Expression | `Concat` | [dask/dataframe/dask_expr/_concat.py:27-27]() |
| Per-partition Merge | `merge_chunk` | [dask/dataframe/multi.py:77-77]() |
| Hash Calculation | `partitioning_index` | [dask/dataframe/shuffle.py:69-69]() |
| Grouping for Shuffle | `shuffle_group` | [dask/dataframe/shuffle.py:168-168]() |

Sources: [dask/dataframe/dask_expr/_merge.py](), [dask/dataframe/dask_expr/_concat.py](), [dask/dataframe/multi.py](), [dask/dataframe/shuffle.py]()

---

# Page: Query Planning with dask-expr

# Query Planning with dask-expr

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dask/_expr.py](dask/_expr.py)
- [dask/dataframe/dask_expr/_collection.py](dask/dataframe/dask_expr/_collection.py)
- [dask/dataframe/dask_expr/_expr.py](dask/dataframe/dask_expr/_expr.py)
- [dask/dataframe/dask_expr/_groupby.py](dask/dataframe/dask_expr/_groupby.py)
- [dask/dataframe/dask_expr/_indexing.py](dask/dataframe/dask_expr/_indexing.py)
- [dask/dataframe/dask_expr/_reductions.py](dask/dataframe/dask_expr/_reductions.py)
- [dask/dataframe/dask_expr/_repartition.py](dask/dataframe/dask_expr/_repartition.py)
- [dask/dataframe/dask_expr/_util.py](dask/dataframe/dask_expr/_util.py)
- [dask/dataframe/dask_expr/diagnostics/_analyze.py](dask/dataframe/dask_expr/diagnostics/_analyze.py)
- [dask/dataframe/dask_expr/io/_delayed.py](dask/dataframe/dask_expr/io/_delayed.py)
- [dask/dataframe/dask_expr/io/io.py](dask/dataframe/dask_expr/io/io.py)
- [dask/dataframe/dask_expr/io/parquet.py](dask/dataframe/dask_expr/io/parquet.py)
- [dask/dataframe/dask_expr/io/tests/test_distributed.py](dask/dataframe/dask_expr/io/tests/test_distributed.py)
- [dask/dataframe/dask_expr/io/tests/test_io.py](dask/dataframe/dask_expr/io/tests/test_io.py)
- [dask/dataframe/dask_expr/io/tests/test_parquet.py](dask/dataframe/dask_expr/io/tests/test_parquet.py)
- [dask/dataframe/dask_expr/tests/test_collection.py](dask/dataframe/dask_expr/tests/test_collection.py)
- [dask/dataframe/dask_expr/tests/test_core.py](dask/dataframe/dask_expr/tests/test_core.py)
- [dask/dataframe/dask_expr/tests/test_groupby.py](dask/dataframe/dask_expr/tests/test_groupby.py)
- [dask/dataframe/dask_expr/tests/test_indexing.py](dask/dataframe/dask_expr/tests/test_indexing.py)
- [dask/tests/test_expr.py](dask/tests/test_expr.py)
- [docs/source/dataframe-best-practices.rst](docs/source/dataframe-best-practices.rst)
- [docs/source/dataframe-categoricals.rst](docs/source/dataframe-categoricals.rst)
- [docs/source/dataframe-design.rst](docs/source/dataframe-design.rst)
- [docs/source/dataframe-hive.rst](docs/source/dataframe-hive.rst)
- [docs/source/dataframe-joins.rst](docs/source/dataframe-joins.rst)
- [docs/source/dataframe-parquet.rst](docs/source/dataframe-parquet.rst)
- [docs/source/how-to/selecting-the-collection-backend.rst](docs/source/how-to/selecting-the-collection-backend.rst)

</details>



## Purpose and Scope

This document covers the `dask-expr` backend for Dask DataFrame, which provides logical query planning and optimization. It explains how DataFrame operations are represented as expression trees, optimized through multiple passes (including column projection and predicate pushdown), and materialized into task graphs for execution.

The `dask-expr` system is built on a standalone expression engine designed to look and feel like a standard Dask DataFrame while providing a logical layer for query optimization [dask/dataframe/dask_expr/_expr.py:71-76]().

---

## Architecture Overview

The `dask-expr` system transforms DataFrame operations into an intermediate expression representation before generating task graphs. This enables global optimization across multiple operations before any execution planning occurs.

Title: Dask-Expr Architecture and Execution Flow
```mermaid
graph TB
    subgraph "User Code Space"
        API["FrameBase API Calls<br/>(dask/dataframe/dask_expr/_collection.py)"]
    end
    
    subgraph "Logical Planning Space"
        EXPR["Expr Tree Node<br/>(dask/dataframe/dask_expr/_expr.py)"]
        OPT["Optimizer.optimize()<br/>(dask/_expr.py)"]
    end
    
    subgraph "Physical Execution Space"
        HLG["HighLevelGraph<br/>(dask/highlevelgraph.py)"]
        TASK["Task Specification<br/>(dask/_task_spec.py)"]
        SCHED["Scheduler<br/>(distributed/scheduler.py)"]
    end
    
    API -- "instantiates" --> EXPR
    EXPR -- "optimized by" --> OPT
    OPT -- "materializes via _layer()" --> HLG
    HLG -- "converted to" --> TASK
    TASK -- "executed by" --> SCHED
```

**Key Components:**
- `dask/dataframe/dask_expr/_collection.py`: Contains the high-level API classes like `DataFrame`, `Series`, and `Index` which wrap expressions [dask/dataframe/dask_expr/_collection.py:25-27]().
- `dask/dataframe/dask_expr/_expr.py`: Defines the `Expr` base class and specific expression nodes for dataframe operations [dask/dataframe/dask_expr/_expr.py:71-76]().
- `dask/_expr.py`: The core expression engine providing tree traversal, hashing, and the base `optimize` function [dask/_expr.py:45-51]().

**Sources:** [dask/dataframe/dask_expr/_collection.py:160-169](), [dask/dataframe/dask_expr/_expr.py:71-99](), [dask/_expr.py:45-69]()

---

## Expression System

### Expression Tree Structure

Each DataFrame operation creates an `Expr` node that references parent expressions. Unlike eager evaluation, no task graph is built until `.compute()` or `.persist()` is called, allowing the optimizer to view and optimize the entire logical plan. Expressions are immutable and rely on `deterministic_token` for identification [dask/_expr.py:136-143]().

Title: Expression Entity Relationship
```mermaid
graph TD
    DF["DataFrame<br/>(dask_expr._collection)"]
    EXPR["Expr<br/>(dask_expr._expr)"]
    OPERANDS["operands list<br/>(dask._expr)"]
    
    DF -- "wraps .expr" --> EXPR
    EXPR -- "contains" --> OPERANDS
    OPERANDS -- "refers to" --> EXPR
```

**Common Expression Classes:**

| Expression Class | Purpose | Location |
|-----------------|---------|----------|
| `ReadParquet` | Logical read from Parquet | `dask/dataframe/dask_expr/io/parquet.py` |
| `Projection` | Column selection (`df[['a']]`) | `dask/dataframe/dask_expr/_expr.py` |
| `Filter` | Boolean indexing (`df[df.x > 0]`) | `dask/dataframe/dask_expr/_expr.py` |
| `Merge` | Join operations | `dask/dataframe/dask_expr/_merge.py` |
| `GroupByChunk` | Partition-wise grouping | `dask/dataframe/dask_expr/_groupby.py` |
| `BlockwiseIO` | Base for optimized I/O | `dask/dataframe/dask_expr/io/io.py` |

**Sources:** [dask/dataframe/dask_expr/_expr.py:163-168](), [dask/dataframe/dask_expr/io/parquet.py:30-46](), [dask/dataframe/dask_expr/io/io.py:69-71](), [dask/dataframe/dask_expr/_groupby.py:195-200]()

---

## Optimization Pipeline

The optimization process is triggered via `Expr.optimize()` [dask/dataframe/dask_expr/_expr.py:97-98](). It uses several `OptimizerStage` levels to transform the tree [dask/_expr.py:23-30]().

### Column Projection

Column projection (or "selection pushdown") is handled primarily in `BlockwiseIO._simplify_up` [dask/dataframe/dask_expr/io/io.py:76-94](). When a `Projection` is found above an I/O node, the I/O node is updated to only read the required columns.

- **Mechanism**: The function `determine_column_projection` calculates the minimal set of columns needed by the parent and its dependents [dask/dataframe/dask_expr/io/io.py:84-86]().
- **Benefit**: Reduces I/O bandwidth and memory usage by never loading unneeded data from the backend [dask/dataframe/dask_expr/io/parquet.py:120-137]().

### Predicate Pushdown

Predicate pushdown moves `Filter` expressions into the I/O layer. For Parquet, this is implemented in `ReadParquet` and `ReadParquetPyarrowFS` [dask/dataframe/dask_expr/io/parquet.py:193-205]().

- **Parquet Integration**: Filters are converted to PyArrow expressions and passed to the fragment reader [dask/dataframe/dask_expr/io/parquet.py:196-202]().
- **Row Group Skipping**: The engine uses Parquet statistics (min/max) to skip row groups that cannot satisfy the predicate [dask/dataframe/dask_expr/io/parquet.py:52-60]().

### Fusion and Tuning

- **Blockwise Fusion**: Adjacent partition-wise operations are fused into a single `Task` to reduce graph overhead [dask/dataframe/dask_expr/io/io.py:92-101]().
- **Tuning**: Expressions can implement `_tune_up` and `_tune_down` to suggest optimizations based on their position in the tree [dask/_expr.py:72-76](). For example, `FusedIO` uses `_fusion_buckets` to combine multiple small partitions into larger ones [dask/dataframe/dask_expr/io/io.py:154-172]().

**Sources:** [dask/dataframe/dask_expr/io/io.py:76-94](), [dask/dataframe/dask_expr/io/parquet.py:193-205](), [dask/_expr.py:72-76](), [dask/dataframe/dask_expr/io/io.py:154-172]()

---

## GroupBy and Aggregations

The `Aggregation` class allows defining custom map-reduce operations [dask/dataframe/dask_expr/_groupby.py:98-151](). The logical plan for a GroupBy operation typically involves:

1. **GroupByChunk**: Partition-wise grouping and partial aggregation [dask/dataframe/dask_expr/_groupby.py:195-200]().
2. **Shuffle/RearrangeByColumn**: Moving data across partitions so that all values for a key are co-located [dask/dataframe/dask_expr/_groupby.py:44-45]().
3. **Aggregation**: Final reduction on the shuffled data.

The optimizer can adjust `split_out` (the number of output partitions) based on the grouping keys to balance partition sizes [dask/dataframe/dask_expr/_groupby.py:92-96]().

**Sources:** [dask/dataframe/dask_expr/_groupby.py:98-151](), [dask/dataframe/dask_expr/_groupby.py:195-200](), [dask/dataframe/dask_expr/_groupby.py:92-96]()

---

## Materialization to Task Graphs

Once optimized, the `Expr` tree must be converted into a Dask `HighLevelGraph`.

1. **__dask_graph__**: The entry point for materialization [dask/dataframe/dask_expr/_expr.py:101-105]().
2. **_layer()**: Each expression node implements `_layer()` to return a dictionary of tasks or a `Blockwise` layer [dask/dataframe/dask_expr/io/io.py:60-66]().
3. **_task()**: Defines the actual Python function call and arguments for a specific partition [dask/dataframe/dask_expr/io/io.py:142-152]().

Title: Materialization Detail
```mermaid
graph LR
    subgraph "Expression Node"
        EX["Expr Instance"]
        L_FUNC["_layer()"]
        T_FUNC["_task(key, index)"]
    end
    
    subgraph "Task Spec"
        TASK["Task(fn, *args, **kwargs)"]
        EXEC["execute_graph()"]
    end
    
    EX -- "calls" --> L_FUNC
    L_FUNC -- "generates" --> T_FUNC
    T_FUNC -- "returns" --> TASK
    TASK -- "run by" --> EXEC
```

**Sources:** [dask/dataframe/dask_expr/_expr.py:101-105](), [dask/dataframe/dask_expr/io/io.py:60-66](), [dask/dataframe/dask_expr/io/io.py:142-152](), [dask/_expr.py:225-235]()

---

## Integration with Parquet I/O

The Parquet implementation in `dask-expr` is highly optimized to interact with the logical planner.

- **FragmentWrapper**: Wraps PyArrow fragments to delay serialization until the task is actually executed on a worker [dask/dataframe/dask_expr/io/parquet.py:115-130]().
- **FusedParquetIO**: A specialized I/O node that can load multiple Parquet files in a single task to reduce overhead [dask/dataframe/dask_expr/io/io.py:178-185]().
- **Metadata Management**: Uses `pq.FileMetaData` and global `_metadata` files to calculate divisions and partition boundaries without reading data [dask/dataframe/dask_expr/io/parquet.py:233-240]().

**Sources:** [dask/dataframe/dask_expr/io/parquet.py:115-130](), [dask/dataframe/dask_expr/io/io.py:178-185](), [dask/dataframe/dask_expr/io/parquet.py:233-240]()

---

# Page: DataFrame I/O Operations

# DataFrame I/O Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dask/_compatibility.py](dask/_compatibility.py)
- [dask/dataframe/_pyarrow.py](dask/dataframe/_pyarrow.py)
- [dask/dataframe/dask_expr/io/bag.py](dask/dataframe/dask_expr/io/bag.py)
- [dask/dataframe/dask_expr/tests/test_datasets.py](dask/dataframe/dask_expr/tests/test_datasets.py)
- [dask/dataframe/io/csv.py](dask/dataframe/io/csv.py)
- [dask/dataframe/io/demo.py](dask/dataframe/io/demo.py)
- [dask/dataframe/io/hdf.py](dask/dataframe/io/hdf.py)
- [dask/dataframe/io/io.py](dask/dataframe/io/io.py)
- [dask/dataframe/io/orc/core.py](dask/dataframe/io/orc/core.py)
- [dask/dataframe/io/sql.py](dask/dataframe/io/sql.py)
- [dask/dataframe/io/tests/test_csv.py](dask/dataframe/io/tests/test_csv.py)
- [dask/dataframe/io/tests/test_demo.py](dask/dataframe/io/tests/test_demo.py)
- [dask/dataframe/io/tests/test_hdf.py](dask/dataframe/io/tests/test_hdf.py)
- [dask/dataframe/io/tests/test_io.py](dask/dataframe/io/tests/test_io.py)
- [dask/dataframe/io/tests/test_orc.py](dask/dataframe/io/tests/test_orc.py)
- [dask/dataframe/io/tests/test_sql.py](dask/dataframe/io/tests/test_sql.py)
- [dask/datasets.py](dask/datasets.py)
- [dask/sizeof.py](dask/sizeof.py)
- [dask/tests/test_datasets.py](dask/tests/test_datasets.py)
- [dask/tests/test_sizeof.py](dask/tests/test_sizeof.py)

</details>



This page provides an overview of how Dask DataFrames can be read from and written to various storage formats. Dask provides a familiar API similar to pandas for I/O operations but with added capabilities for parallel and distributed computing.

## Overview of DataFrame I/O in Dask

Dask DataFrame provides I/O functions for reading from and writing to various file formats, including CSV, Parquet, HDF, JSON, ORC, and SQL databases. These functions operate similarly to their pandas counterparts but work in a distributed manner, allowing you to efficiently process datasets that are larger than memory.

```mermaid
graph TD
    subgraph "DataFrame I/O Operations"
        Read["Read Operations"]
        Write["Write Operations"]
    end

    subgraph "File Formats"
        CSV["CSV Files"]
        Parquet["Parquet Files"]
        HDF["HDF5 Files"]
        JSON["JSON Files"]
        SQL["SQL Database"]
        ORC["ORC Files"]
    end

    subgraph "Storage Backends"
        Local["Local File System"]
        S3["Amazon S3"]
        GCS["Google Cloud Storage"]
        HDFS["Hadoop Distributed File System"]
        Azure["Azure Blob Storage"]
    end

    Read --> |"read_csv()\nread_table()\nread_fwf()"| CSV
    Read --> |"read_parquet()"| Parquet
    Read --> |"read_hdf()"| HDF
    Read --> |"read_json()"| JSON
    Read --> |"read_sql_table()\nread_sql_query()"| SQL
    Read --> |"read_orc()"| ORC

    Write --> |"to_csv()"| CSV
    Write --> |"to_parquet()"| Parquet
    Write --> |"to_hdf()"| HDF
    Write --> |"to_json()"| JSON
    Write --> |"to_sql()"| SQL
    Write --> |"to_orc()"| ORC

    CSV --> Local
    CSV --> S3
    CSV --> GCS
    CSV --> HDFS
    CSV --> Azure
    
    Parquet --> Local
    Parquet --> S3
    Parquet --> GCS
    Parquet --> HDFS
    Parquet --> Azure
    
    HDF --> Local
    
    JSON --> Local
    JSON --> S3
    JSON --> GCS
    JSON --> HDFS
    JSON --> Azure
    
    ORC --> Local
    ORC --> S3
    ORC --> GCS
    ORC --> HDFS
    ORC --> Azure
```

Sources:
- [dask/dataframe/io/csv.py:39-49]()
- [dask/dataframe/io/sql.py:17-29]()
- [dask/dataframe/io/hdf.py:37-49]()

## I/O Processing Flow

When reading or writing data with Dask DataFrames, the operations follow a general flow that maintains Dask's lazy computation model. Files are processed in partitions, with each partition becoming a task in the Dask task graph. For instance, reading text data involves converting raw bytes into pandas DataFrames via `pandas_read_text` [dask/dataframe/io/csv.py:39-88]().

```mermaid
flowchart TD
    subgraph "Reading Data"
        Read["read_xxx() function call"] --> FileInspection["Inspect file structure & metadata"]
        FileInspection --> Partitioning["Determine partitioning strategy"]
        Partitioning --> TaskGraph["Create task graph for reading"]
        TaskGraph --> LazyDF["Return lazy Dask DataFrame"]
        LazyDF --> Compute["Compute() called"]
        Compute --> Execution["Execute task graph"]
        Execution --> Result["Return pandas DataFrame"]
    end

    subgraph "Writing Data"
        WriteFunc["to_xxx() function call"] --> Optimize["Optimize DataFrame"]
        Optimize --> WritePartitioning["Determine output partitioning"]
        WritePartitioning --> WriteTaskGraph["Create task graph for writing"]
        WriteTaskGraph --> WriteExecution["Execute task graph"]
        WriteExecution --> Written["Write partitions to storage"]
    end
```

Sources:
- [dask/dataframe/io/csv.py:180-217]()
- [dask/dataframe/io/hdf.py:37-135]()
- [dask/dataframe/io/sql.py:17-192]()

## Creation from Existing Objects

Beyond file-based I/O, Dask provides methods to create DataFrames from in-memory objects or other Dask collections.

### From Pandas and Arrays
- `from_pandas`: Converts a pandas DataFrame into a Dask DataFrame by splitting it into `npartitions` [dask/dataframe/io/tests/test_io.py:117-129]().
- `from_dask_array`: Converts a Dask Array into a Dask DataFrame or Series. It maps array chunks to DataFrame partitions and handles index creation based on whether array shapes are known [dask/dataframe/io/io.py:102-192]().

### From Delayed and Bags
- `from_delayed`: Creates a DataFrame from a list of `dask.delayed` objects, where each delayed object represents a single partition.
- `from_bag`: Converts a Dask Bag (often used for unstructured data) into a Dask DataFrame.

Sources:
- [dask/dataframe/io/io.py:102-145]()
- [dask/dataframe/io/tests/test_io.py:117-140]()

## Parquet I/O Operations

Parquet is a columnar storage format that is highly efficient for analytics workloads. Dask provides robust support for reading and writing Parquet files through the `read_parquet()` and `to_parquet()` functions.

Key features include:
- Support for partitioned datasets (Hive partitioning).
- Column projection and predicate pushdown.
- Metadata handling via specialized engines (e.g., Arrow).

For details, see [Parquet I/O](#3.1.6.1).

Sources:
- [dask/dataframe/io/tests/test_io.py:1-20]()

## CSV and Text I/O Operations

Dask provides `read_csv()`, `read_table()`, and `read_fwf()` for working with text-based tabular formats. The implementation relies on `read_bytes` to split files into chunks of a specific `blocksize` [dask/dataframe/io/csv.py:31](), which are then parsed by `pandas_read_text` [dask/dataframe/io/csv.py:39]().

Key features:
- **Byte-based partitioning**: Large files are split by bytes rather than lines to allow parallel access.
- **Dtype Inference**: Dask samples the beginning of files to infer types, which can be overridden via the `dtype` keyword [dask/dataframe/io/csv.py:148-154]().

For details, see [CSV and Text I/O](#3.1.6.2).

Sources:
- [dask/dataframe/io/csv.py:39-88]()
- [dask/dataframe/io/csv.py:180-217]()

## HDF5 and SQL I/O Operations

### HDF5
Dask supports HDF5 through `read_hdf()` and `to_hdf()`. Unlike CSV, HDF5 operations often require a `lock` to prevent concurrency issues when writing to the same file [dask/dataframe/io/hdf.py:25-35](). It supports the `table` format for parallel access [dask/dataframe/io/hdf.py:64-65]().

### SQL
`read_sql_table` and `read_sql_query` allow reading from databases using SQLAlchemy. Partitioning is typically handled by an `index_col`, where Dask splits the range of values in that column across partitions [dask/dataframe/io/sql.py:43-59]().

For details, see [HDF5 and SQL I/O](#3.1.6.3).

Sources:
- [dask/dataframe/io/hdf.py:37-135]()
- [dask/dataframe/io/sql.py:17-84]()

## Memory Management and Size Inference

Dask uses a specialized `sizeof` dispatcher to estimate the memory footprint of objects in the task graph [dask/sizeof.py:14](). This is critical for the scheduler to manage memory limits. It includes specific logic for:
- **Pandas Objects**: Estimates size by accounting for index, columns, and deep memory usage of object dtypes [dask/sizeof.py:177-217]().
- **NumPy/PyArrow**: Uses `.nbytes` or buffer sizes for accurate estimation [dask/sizeof.py:135-140]().

Sources:
- [dask/sizeof.py:14-22]()
- [dask/sizeof.py:177-217]()

## Generating Demo Data

Dask includes utilities for generating synthetic datasets for testing and benchmarking.
- `make_timeseries`: Creates a Dask DataFrame with a `DatetimeIndex` and random data [dask/dataframe/io/demo.py:19]().
- `DatasetSpec`: A dataclass used to define the schema, number of records, and partitioning for synthetic data generation [dask/dataframe/io/demo.py:124-144]().

Sources:
- [dask/dataframe/io/demo.py:19-25]()
- [dask/dataframe/io/demo.py:124-144]()

---

# Page: Parquet I/O

# Parquet I/O

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dask/dataframe/dask_expr/_reductions.py](dask/dataframe/dask_expr/_reductions.py)
- [dask/dataframe/dask_expr/diagnostics/_analyze.py](dask/dataframe/dask_expr/diagnostics/_analyze.py)
- [dask/dataframe/dask_expr/io/_delayed.py](dask/dataframe/dask_expr/io/_delayed.py)
- [dask/dataframe/dask_expr/io/io.py](dask/dataframe/dask_expr/io/io.py)
- [dask/dataframe/dask_expr/io/parquet.py](dask/dataframe/dask_expr/io/parquet.py)
- [dask/dataframe/dask_expr/io/tests/test_distributed.py](dask/dataframe/dask_expr/io/tests/test_distributed.py)
- [dask/dataframe/dask_expr/io/tests/test_io.py](dask/dataframe/dask_expr/io/tests/test_io.py)
- [dask/dataframe/dask_expr/io/tests/test_parquet.py](dask/dataframe/dask_expr/io/tests/test_parquet.py)
- [dask/dataframe/dask_expr/tests/test_core.py](dask/dataframe/dask_expr/tests/test_core.py)
- [dask/dataframe/io/parquet/arrow.py](dask/dataframe/io/parquet/arrow.py)
- [dask/dataframe/io/parquet/core.py](dask/dataframe/io/parquet/core.py)
- [dask/dataframe/io/parquet/utils.py](dask/dataframe/io/parquet/utils.py)
- [dask/dataframe/io/tests/test_parquet.py](dask/dataframe/io/tests/test_parquet.py)
- [dask/dataframe/io/utils.py](dask/dataframe/io/utils.py)

</details>



This page documents Dask's capabilities for reading and writing Parquet files with Dask DataFrame collections. Parquet is a columnar storage format that provides efficient data compression and encoding schemes with enhanced performance for analytics workloads.

## Overview

Dask's Parquet I/O system allows users to work with Parquet files that are larger than memory by reading and writing them in parallel chunks. The implementation leverages PyArrow as the default backend engine, providing optimized performance and compatibility with other systems like Apache Spark and Apache Arrow.

```mermaid
flowchart TB
    subgraph "Dask DataFrame Space"
        read_parquet["dd.read_parquet()"]
        to_parquet["ddf.to_parquet()"]
        read_parquet --> ParquetFunctionWrapper
        to_parquet --> ToParquetFunctionWrapper
    end

    subgraph "Engine Space"
        Engine["Engine (Abstract Base Class)"]
        ArrowDatasetEngine["ArrowDatasetEngine"]
        get_engine["get_engine()"]
        
        Engine <-- "implements" --- ArrowDatasetEngine
        get_engine --> ArrowDatasetEngine
    end

    subgraph "Execution Space"
        read_partition["read_partition()"]
        write_partition["write_partition()"]
        metadata_management["Metadata Management"]
    end

    subgraph "Storage Space"
        LocalFS["Local FileSystem"]
        S3["S3"]
        FSSpec["FSSpec"]
    end

    ParquetFunctionWrapper --> get_engine
    ToParquetFunctionWrapper --> get_engine
    ArrowDatasetEngine --> read_partition
    ArrowDatasetEngine --> write_partition
    ArrowDatasetEngine --> metadata_management
    metadata_management --> FSSpec
    read_partition --> FSSpec
    write_partition --> FSSpec
    FSSpec --> LocalFS
    FSSpec --> S3
```

Sources:
- [dask/dataframe/io/parquet/core.py:24-167]()
- [dask/dataframe/io/parquet/arrow.py:440-512]()
- [dask/dataframe/io/parquet/utils.py:15-110]()

## Engine System

Dask's Parquet I/O is built around an engine abstraction that defines the interface for reading and writing. The system uses `get_engine()` to select between implementations, with `ArrowDatasetEngine` being the primary PyArrow-based implementation.

```mermaid
classDiagram
    class Engine {
        <<Abstract>>
        +extract_filesystem()
        +read_partition()
        +write_partition()
        +initialize_write()
        +write_metadata()
        +collect_file_metadata()
        +aggregate_metadata()
    }
    
    class ArrowDatasetEngine {
        +extract_filesystem()
        +read_partition()
        +write_partition()
        +initialize_write()
        +write_metadata()
        +_collect_dataset_info()
        +_read_table()
    }
    
    class ParquetFunctionWrapper {
        -engine
        -fs
        -meta
        +project_columns()
        +__call__()
    }
    
    class ToParquetFunctionWrapper {
        -engine
        -path
        -fs
        +__call__()
    }
    
    Engine <|-- ArrowDatasetEngine
    ParquetFunctionWrapper o-- Engine
    ToParquetFunctionWrapper o-- Engine
```

Sources:
- [dask/dataframe/io/parquet/utils.py:15-110]()
- [dask/dataframe/io/parquet/arrow.py:440-512]()
- [dask/dataframe/io/parquet/core.py:24-167]()

### Engine Base Class
The `Engine` class [dask/dataframe/io/parquet/utils.py:15-293]() defines the interface:
- **`extract_filesystem()`**: Extracts filesystem objects from URL paths and storage options [dask/dataframe/io/parquet/utils.py:19-105]().
- **`read_partition()`**: Reads a single piece (row group or file) into a pandas DataFrame [dask/dataframe/io/parquet/utils.py:112-146]().
- **`write_partition()`**: Writes a single DataFrame partition to disk [dask/dataframe/io/parquet/utils.py:191-205]().

### ArrowDatasetEngine Implementation
`ArrowDatasetEngine` [dask/dataframe/io/parquet/arrow.py:440-1300]() is the default engine. It uses the PyArrow Dataset API for high-performance discovery and reading.
- **Dataset Discovery**: `_collect_dataset_info()` [dask/dataframe/io/parquet/arrow.py:901-1300]() discovers files and extracts metadata.
- **Filtering**: `_filters_to_expression()` [dask/dataframe/io/parquet/arrow.py:364-433]() converts Dask filters into PyArrow expressions for predicate pushdown.

### Function Wrappers
- **`ParquetFunctionWrapper`**: Handles partition-level reading. It supports column projection via `project_columns()` [dask/dataframe/io/parquet/core.py:61-76]().
- **`ToParquetFunctionWrapper`**: Handles partition-level writing. It uses `block_index` to generate unique filenames like `part.i.parquet` [dask/dataframe/io/parquet/core.py:148-166]().

Sources:
- [dask/dataframe/io/parquet/core.py:24-167]()
- [dask/dataframe/io/parquet/arrow.py:440-1300]()
- [dask/dataframe/io/parquet/utils.py:15-293]()

## Query Planning and Optimization

With the `dask-expr` backend, Parquet I/O benefits from logical query planning, including column projection and predicate pushdown.

### Predicate Pushdown
Filters are moved from the execution layer into the `read_parquet` call. The `apply_filters()` function [dask/dataframe/io/parquet/core.py:448-565]() uses row group statistics (min/max) to skip irrelevant data chunks.

### Column Projection
`ParquetFunctionWrapper.project_columns()` [dask/dataframe/io/parquet/core.py:61-76]() allows Dask to update the read task to only fetch required columns, reducing I/O and memory usage.

### IO Fusion
Dask-expr can fuse Parquet I/O with subsequent operations. `FusedParquetIO` [dask/dataframe/dask_expr/io/io.py:178-230]() represents a fused operation where multiple files or row groups are read and processed in a single task to reduce overhead.

Sources:
- [dask/dataframe/dask_expr/io/parquet.py:52-60]()
- [dask/dataframe/dask_expr/io/io.py:178-230]()
- [dask/dataframe/io/parquet/core.py:61-76]()
- [dask/dataframe/io/parquet/core.py:448-565]()

## Metadata Handling

Metadata is managed to facilitate fast dataset discovery and division calculation.

### Metadata Collection
Dask can read from a global `_metadata` file if present, which significantly speeds up initialization for large datasets [dask/dataframe/io/parquet/arrow.py:944-952](). If missing, Dask can aggregate metadata using `create_metadata_file()` [dask/dataframe/io/parquet/core.py:226-355]().

### Division Calculation
`sorted_columns()` [dask/dataframe/io/parquet/core.py:402-445]() identifies columns with global sorting information in the metadata to set DataFrame divisions, enabling optimized joins and indexing.

Sources:
- [dask/dataframe/io/parquet/core.py:226-355]()
- [dask/dataframe/io/parquet/core.py:402-445]()
- [dask/dataframe/io/parquet/arrow.py:944-952]()

## Partitioning and Row Groups

Parquet files are divided into Row Groups. Dask maps these to partitions based on `blocksize` and `split_row_groups` settings.

### Split Row Groups Strategy
The behavior is determined by a decision matrix in `ArrowDatasetEngine` [dask/dataframe/io/parquet/arrow.py:1005-1027]():
- **`split_row_groups=True`**: Maps each row group to a separate Dask partition.
- **`split_row_groups="adaptive"`**: Groups multiple row groups into a single partition until a `blocksize` threshold is reached [dask/dataframe/io/parquet/utils.py:754-762]().

### Hive Partitioning
Dask supports Hive-style directory structures (e.g., `year=2023/month=01/`).
- **Reading**: `PartitionObj` [dask/dataframe/io/parquet/arrow.py:176-192]() tracks partition columns discovered from directory names.
- **Writing**: `_write_partitioned()` [dask/dataframe/io/parquet/arrow.py:91-160]() handles the creation of subdirectories based on `partition_on` columns.

Sources:
- [dask/dataframe/io/parquet/arrow.py:91-160]()
- [dask/dataframe/io/parquet/arrow.py:176-192]()
- [dask/dataframe/io/parquet/arrow.py:1005-1027]()
- [dask/dataframe/io/parquet/utils.py:754-762]()

## Schema Management

Dask ensures schema consistency across partitions and provides mechanisms for type mapping.

### Type Mapping
`_get_pyarrow_dtypes()` [dask/dataframe/io/utils.py:39-90]() converts PyArrow schemas to pandas dtypes. When `dtype_backend="numpy_nullable"` is used, it applies `PYARROW_NULLABLE_DTYPE_MAPPING` [dask/dataframe/io/parquet/arrow.py:42-55]().

### Schema Consistency
When appending to a dataset, `initialize_write()` [dask/dataframe/io/parquet/arrow.py:639-763]() validates that the new data's schema matches the existing dataset to prevent corruption. `_append_row_groups()` [dask/dataframe/io/parquet/arrow.py:73-88]() raises a `RuntimeError` if schemas are inconsistent.

Sources:
- [dask/dataframe/io/parquet/arrow.py:42-55]()
- [dask/dataframe/io/parquet/arrow.py:73-88]()
- [dask/dataframe/io/parquet/arrow.py:639-763]()
- [dask/dataframe/io/utils.py:39-90]()

---

# Page: CSV and Text I/O

# CSV and Text I/O

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dask/bytes/core.py](dask/bytes/core.py)
- [dask/bytes/tests/test_local.py](dask/bytes/tests/test_local.py)
- [dask/bytes/tests/test_s3.py](dask/bytes/tests/test_s3.py)
- [dask/dataframe/io/csv.py](dask/dataframe/io/csv.py)
- [dask/dataframe/io/hdf.py](dask/dataframe/io/hdf.py)
- [dask/dataframe/io/io.py](dask/dataframe/io/io.py)
- [dask/dataframe/io/tests/test_csv.py](dask/dataframe/io/tests/test_csv.py)
- [dask/dataframe/io/tests/test_hdf.py](dask/dataframe/io/tests/test_hdf.py)
- [dask/dataframe/io/tests/test_io.py](dask/dataframe/io/tests/test_io.py)

</details>



## Purpose and Scope

This document covers CSV and text file I/O operations in Dask DataFrame, including reading delimited text files (`read_csv`, `read_table`, `read_fwf`) and writing DataFrames to CSV format (`to_csv`). These operations enable parallel reading and writing of text-based data formats by partitioning files into byte-aligned chunks.

For Parquet I/O operations, see [Parquet I/O](#3.1.6.1). For HDF5 and SQL operations, see [HDF5 and SQL I/O](#3.1.6.3).

## Architecture Overview

### Read Pipeline: Files to DataFrame

The CSV reading pipeline transforms byte streams from storage into partitioned Dask DataFrames through several stages:

```mermaid
graph TB
    FILES["File Paths / URLs<br/>(local, S3, GCS, etc.)"]
    FSSPEC["fsspec.open_files()<br/>Storage abstraction"]
    READ_BYTES["read_bytes()<br/>dask.bytes module<br/>Byte-level partitioning"]
    SAMPLE["Sample extraction<br/>Header detection<br/>Dtype inference"]
    BLOCKS["block_lists<br/>Delayed byte chunks<br/>Per-file partitioning"]
    PANDAS_READ["pandas_read_text()<br/>BytesIO + pd.read_csv/table"]
    TEXT_TO_PANDAS["text_blocks_to_pandas()<br/>Coordinates block reading"]
    FROM_MAP["dd.from_map()<br/>Creates DataFrame"]
    DASK_DF["Dask DataFrame<br/>Partitioned by blocksize"]
    
    FILES --> FSSPEC
    FSSPEC --> READ_BYTES
    READ_BYTES --> SAMPLE
    READ_BYTES --> BLOCKS
    SAMPLE --> TEXT_TO_PANDAS
    BLOCKS --> TEXT_TO_PANDAS
    TEXT_TO_PANDAS --> PANDAS_READ
    PANDAS_READ --> FROM_MAP
    FROM_MAP --> DASK_DF
    
    style READ_BYTES fill:#f9f9f9,stroke:#333
    style PANDAS_READ fill:#f9f9f9,stroke:#333
    style TEXT_TO_PANDAS fill:#f9f9f9,stroke:#333
```

**Sources:** [dask/dataframe/io/csv.py:418-636](), [dask/bytes/core.py:14-187]()

### Write Pipeline: DataFrame to CSV Files

```mermaid
graph TB
    DASK_DF["Dask DataFrame<br/>Multiple partitions"]
    TO_DELAYED["df.to_delayed()<br/>Convert to delayed tasks"]
    OPEN_FILES["fsspec.open_files()<br/>File handles per partition"]
    WRITE_CSV["_write_csv()<br/>pd.DataFrame.to_csv"]
    OUTPUT["Output CSV files<br/>One per partition or single file"]
    
    DASK_DF --> TO_DELAYED
    TO_DELAYED --> WRITE_CSV
    OPEN_FILES --> WRITE_CSV
    WRITE_CSV --> OUTPUT
    
    style TO_DELAYED fill:#f9f9f9,stroke:#333
    style WRITE_CSV fill:#f9f9f9,stroke:#333
```

**Sources:** [dask/dataframe/io/csv.py:764-967]()

## Reading CSV and Text Files

### Core Read Functions

Dask provides three main functions for reading text-based files, all implemented using the same underlying infrastructure:

| Function | Pandas Equivalent | Purpose | Key Parameter |
|----------|------------------|---------|---------------|
| `read_csv` | `pd.read_csv` | Comma-separated values | `sep=','` (default) |
| `read_table` | `pd.read_table` | Tab-separated or custom delimiters | `sep='\t'` (default) |
| `read_fwf` | `pd.read_fwf` | Fixed-width format files | Column widths |

All three functions are created by the `make_reader()` factory function [dask/dataframe/io/csv.py:714-745]() and delegate to `read_pandas()` for the actual implementation [dask/dataframe/io/csv.py:418-636]().

```mermaid
graph LR
    make_reader["make_reader(reader, reader_name, file_type)"]
    read_pandas["read_pandas()<br/>Core implementation"]
    
    read_csv["dd.read_csv"]
    read_table["dd.read_table"]
    read_fwf["dd.read_fwf"]
    
    pd_read_csv["pd.read_csv"]
    pd_read_table["pd.read_table"]
    pd_read_fwf["pd.read_fwf"]
    
    make_reader --> read_csv
    make_reader --> read_table
    make_reader --> read_fwf
    
    read_csv --> read_pandas
    read_table --> read_pandas
    read_fwf --> read_pandas
    
    read_pandas --> pd_read_csv
    read_pandas --> pd_read_table
    read_pandas --> pd_read_fwf
    
    style read_pandas fill:#f9f9f9,stroke:#333
    style make_reader fill:#f9f9f9,stroke:#333
```

**Sources:** [dask/dataframe/io/csv.py:714-756]()

### Blocksize and Byte-Based Partitioning

CSV files are partitioned by splitting them at byte boundaries aligned with line terminators. This is handled by `dask.bytes.read_bytes` [dask/bytes/core.py:14-187]().

#### Blocksize Calculation

The `blocksize` parameter controls partition size. If not specified, Dask automatically calculates it based on system resources:

```mermaid
graph TB
    AUTO["blocksize='default'"]
    INFER["_infer_block_size()"]
    PSUTIL["psutil.virtual_memory().total<br/>psutil.cpu_count()"]
    CALC["auto_blocksize(total_memory, cpu_count)<br/>Returns: min(memory / cpu / 10, 64MB)"]
    AUTO_SIZE["AUTO_BLOCKSIZE constant<br/>~32MB default"]
    
    USER_STR["blocksize='64MB'"]
    PARSE["parse_bytes()<br/>Convert to integer"]
    
    USER_INT["blocksize=67108864"]
    
    READ_BYTES["read_bytes(blocksize=...)<br/>Split file at line boundaries"]
    
    AUTO --> INFER
    INFER --> PSUTIL
    PSUTIL --> CALC
    CALC --> AUTO_SIZE
    AUTO_SIZE --> READ_BYTES
    
    USER_STR --> PARSE
    PARSE --> READ_BYTES
    USER_INT --> READ_BYTES
    
    style AUTO_SIZE fill:#f9f9f9,stroke:#333
    style CALC fill:#f9f9f9,stroke:#333
```

**Code Implementation:**
- Blocksize inference: [dask/dataframe/io/csv.py:394-415]()
- Auto blocksize calculation: [dask/dataframe/io/csv.py:394-397]()
- Byte partitioning logic: [dask/bytes/core.py:88-143]()

**Key Constraints:**
- Compressed files (`gzip`, `bz2`, `xz`, `zip`) do not support blocksize splitting; `blocksize=None` is forced to prevent errors [dask/dataframe/io/csv.py:503-511](), [dask/bytes/core.py:106-110]().
- `read_bytes` will shrink the blocksize to ensure an even distribution of partitions across the file [dask/bytes/core.py:124-127]().

### Header and Sample Processing

Before creating partitions, Dask samples the beginning of the file to infer metadata:

```mermaid
graph TB
    SAMPLE_BYTES["Sample bytes<br/>(first 256KB default)"]
    SPLIT["Split by line terminator<br/>Extract header + data rows"]
    HEADER["Header row<br/>Column names"]
    SAMPLE_ROWS["Sample rows<br/>(10 rows default)"]
    
    PD_READ["pd.read_csv(BytesIO(sample),<br/>nrows=sample_rows)"]
    META["DataFrame metadata<br/>dtypes, columns, index"]
    
    DTYPE_CHECK["Check specified dtypes<br/>vs inferred dtypes"]
    ASSUME_MISSING["assume_missing=True?<br/>Convert int -> float"]
    
    COERCE["coerce_dtypes()<br/>Force dtype conversions"]
    
    SAMPLE_BYTES --> SPLIT
    SPLIT --> HEADER
    SPLIT --> SAMPLE_ROWS
    HEADER --> PD_READ
    SAMPLE_ROWS --> PD_READ
    PD_READ --> META
    META --> DTYPE_CHECK
    DTYPE_CHECK --> ASSUME_MISSING
    ASSUME_MISSING --> COERCE
    
    style PD_READ fill:#f9f9f9,stroke:#333
    style COERCE fill:#f9f9f9,stroke:#333
```

**Sources:** 
- Sample extraction in `read_bytes`: [dask/bytes/core.py:163-184]()
- Metadata handling in `read_pandas`: [dask/dataframe/io/csv.py:548-599]()
- Dtype inference: [dask/dataframe/io/csv.py:607-615]()
- Dtype coercion: [dask/dataframe/io/csv.py:91-178]()

### Block Reading and Coordination

Each partition reads a byte range from the file. The function `pandas_read_text` manages prepending headers to byte blocks that don't contain them [dask/dataframe/io/csv.py:39-88]().

```mermaid
graph TB
    BLOCK_LISTS["block_lists<br/>List[List[Delayed]]<br/>Grouped by file"]
    FLATTEN["flatten(block_lists)<br/>Single list of blocks"]
    FIRST_MASK["block_mask()<br/>[True, False, False, True, False]<br/>Marks first block per file"]
    LAST_MASK["block_mask_last()<br/>[False, False, True, False, True]<br/>Marks last block per file"]
    
    READ_CSV["_read_csv(block, part, columns, ...)"]
    
    FIRST_CHECK{"is_first?"}
    HEADER_WRITE["Write header to BytesIO<br/>Include skiprows"]
    NO_HEADER["Skip header<br/>Remove skiprows from kwargs"]
    
    LAST_CHECK{"is_last?"}
    KEEP_FOOTER["Keep skipfooter"]
    DROP_FOOTER["Remove skipfooter"]
    
    PANDAS_READ["pandas_read_text(reader, block, header, kwargs)"]
    
    BLOCK_LISTS --> FLATTEN
    FLATTEN --> FIRST_MASK
    FLATTEN --> LAST_MASK
    FIRST_MASK --> READ_CSV
    LAST_MASK --> READ_CSV
    
    READ_CSV --> FIRST_CHECK
    FIRST_CHECK -->|Yes| HEADER_WRITE
    FIRST_CHECK -->|No| NO_HEADER
    
    READ_CSV --> LAST_CHECK
    LAST_CHECK -->|Yes| KEEP_FOOTER
    LAST_CHECK -->|No| DROP_FOOTER
    
    HEADER_WRITE --> PANDAS_READ
    NO_HEADER --> PANDAS_READ
    
    style READ_CSV fill:#f9f9f9,stroke:#333
    style PANDAS_READ fill:#f9f9f9,stroke:#333
```

**Sources:**
- Block mask functions: [dask/dataframe/io/csv.py:364-391]()
- Block reading logic: [dask/dataframe/io/csv.py:293-361]()
- Pandas text reading: [dask/dataframe/io/csv.py:39-88]()

### Multiple Files and Globbing

Dask can read multiple files in parallel using glob patterns. `read_bytes` handles the filesystem expansion via `fsspec.get_fs_token_paths` [dask/bytes/core.py:83]().

| Pattern | Description | Example |
|---------|-------------|---------|
| Wildcard | `*` matches any characters | `data/*.csv` |
| List | Explicit file list | `['file1.csv', 'file2.csv']` |
| URL schemes | Remote storage | `s3://bucket/*.csv`, `gcs://bucket/*.csv` |

**Implementation Details:**
- File expansion: [dask/dataframe/io/csv.py:488-490]()
- Each file is processed independently into block lists: [dask/dataframe/io/csv.py:521-529]()
- Blocks from all files are flattened and coordinated: [dask/dataframe/io/csv.py:243-270]()

### Compression Support

Supported compression formats are inferred from the filename or provided explicitly.

**Compression Inference:**
When `compression='infer'` (default), the format is detected from file extensions [dask/dataframe/io/csv.py:484-497]().
- `.gz` → `gzip`
- `.bz2` → `bz2`
- `.xz` → `xz`
- `.zip` → `zip`

**Limitation:** Compressed files cannot be split by blocksize because standard compression formats are not efficiently seekable for random access. `read_bytes` will raise a `ValueError` if chunked reads are attempted on compressed files [dask/bytes/core.py:106-110]().

### Path Column

The `include_path_column` parameter adds a column containing the source file path for each row:

```python
df = dd.read_csv('data/*.csv', include_path_column='source_file')
# Adds a categorical column 'source_file' with file paths
```

**Implementation:**
- Path information is passed through the pipeline: [dask/dataframe/io/csv.py:531-536]()
- Paths are stored as categorical dtype for efficiency: [dask/dataframe/io/csv.py:248-260](), [dask/dataframe/io/csv.py:82-87]().

## Writing CSV Files

### to_csv Function

The `to_csv()` method writes a Dask DataFrame to CSV files. It can write to a single file sequentially or multiple files in parallel [dask/dataframe/io/csv.py:764-967]().

```mermaid
graph TB
    DASK_DF["Dask DataFrame<br/>N partitions"]
    OPTIMIZE["df.optimize()<br/>Graph optimization"]
    TO_DELAYED["df.to_delayed()<br/>List of N delayed partitions"]
    
    MODE{"single_file=True?"}
    
    SINGLE_FIRST["open_file(filename, mode)<br/>First partition with header"]
    SINGLE_APPEND["open_file(filename, append mode)<br/>Remaining partitions without header"]
    SINGLE_LINK["_link() dependencies<br/>Enforce sequential writes"]
    
    MULTI_FILES["open_files(filename, num=N)<br/>N file handles"]
    MULTI_HEADER{"header_first_partition_only?"}
    MULTI_WRITE["_write_csv() in parallel<br/>Each partition → one file"]
    
    COMPUTE{"compute=True?"}
    EXECUTE["dask.compute(*values)<br/>Execute all writes"]
    RETURN_DELAYED["Return Delayed objects"]
    
    DASK_DF --> OPTIMIZE
    OPTIMIZE --> TO_DELAYED
    TO_DELAYED --> MODE
    
    MODE -->|Single| SINGLE_FIRST
    MODE -->|Single| SINGLE_APPEND
    SINGLE_FIRST --> SINGLE_LINK
    SINGLE_APPEND --> SINGLE_LINK
    
    MODE -->|Multiple| MULTI_FILES
    MULTI_FILES --> MULTI_HEADER
    MULTI_HEADER --> MULTI_WRITE
    
    SINGLE_LINK --> COMPUTE
    MULTI_WRITE --> COMPUTE
    
    COMPUTE -->|Yes| EXECUTE
    COMPUTE -->|No| RETURN_DELAYED
    
    style OPTIMIZE fill:#f9f9f9,stroke:#333
    style SINGLE_LINK fill:#f9f9f9,stroke:#333
    style MULTI_WRITE fill:#f9f9f9,stroke:#333
```

**Sources:** [dask/dataframe/io/csv.py:764-967]()

### Output Modes

| Mode | Description | File Pattern | Result |
|------|-------------|--------------|--------|
| **Multiple files** | Each partition → separate file | `'data-*.csv'` | `data-0.csv`, `data-1.csv`, ... |
| **Single file** | All partitions → one file (sequential) | `'data.csv'` | `data.csv` |
| **Directory** | Default naming in directory | `'output_dir/'` | `output_dir/0.part`, `output_dir/1.part`, ... |

**Sources:** [dask/dataframe/io/csv.py:834-876]()

### Implementation: _write_csv

The core write function uses `fsspec` file objects to write pandas DataFrames [dask/dataframe/io/csv.py:758-761]().

```python
def _write_csv(df, fil, *, depend_on=None, **kwargs):
    with fil as f:
        df.to_csv(f, **kwargs)
    return os.path.normpath(fil.path)
```

## Error Messages and Diagnostics

### Mismatched Dtypes Error

The `coerce_dtypes` function provides detailed diagnostics when inferred dtypes fail to match the actual data in a partition [dask/dataframe/io/csv.py:91-178]().

```
Mismatched dtypes found in `pd.read_csv`/`pd.read_table`.

+--------------+---------+----------+
| Column       | Found   | Expected |
+--------------+---------+----------+
| amount       | float64 | int64    |
+--------------+---------+----------+

Usually this is due to dask's dtype inference failing, and
*may* be fixed by specifying dtypes manually by adding:

dtype={'amount': 'float64'}
```

**Sources:** [dask/dataframe/io/csv.py:123-177]()

## Code Entity Reference

### Primary Functions

| Function | Location | Purpose |
|----------|----------|---------|
| `read_csv` | [dask/dataframe/io/csv.py:748-751]() | Read comma-separated files |
| `read_table` | [dask/dataframe/io/csv.py:754]() | Read tab-separated files |
| `read_fwf` | [dask/dataframe/io/csv.py:755]() | Read fixed-width format files |
| `to_csv` | [dask/dataframe/io/csv.py:764-967]() | Write DataFrame to CSV files |
| `read_bytes` | [dask/bytes/core.py:14-187]() | Byte-level partitioning of files |

### Internal Pipeline Functions

| Function | Location | Purpose |
|----------|----------|---------|
| `read_pandas` | [dask/dataframe/io/csv.py:418-636]() | Core CSV reading implementation |
| `pandas_read_text` | [dask/dataframe/io/csv.py:39-88]() | Convert bytes to pandas DataFrame |
| `text_blocks_to_pandas` | [dask/dataframe/io/csv.py:180-290]() | Coordinate block reading |
| `coerce_dtypes` | [dask/dataframe/io/csv.py:91-178]() | Enforce and validate dtypes |
| `_write_csv` | [dask/dataframe/io/csv.py:758-761]() | Write single partition to file |

**Sources:** [dask/dataframe/io/csv.py:1-967](), [dask/bytes/core.py:1-195]()

---

# Page: HDF5 and SQL I/O

# HDF5 and SQL I/O

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dask/_compatibility.py](dask/_compatibility.py)
- [dask/_pandas_compat.py](dask/_pandas_compat.py)
- [dask/array/tests/test_xarray.py](dask/array/tests/test_xarray.py)
- [dask/dataframe/_pyarrow.py](dask/dataframe/_pyarrow.py)
- [dask/dataframe/dask_expr/io/bag.py](dask/dataframe/dask_expr/io/bag.py)
- [dask/dataframe/dask_expr/tests/test_datetime.py](dask/dataframe/dask_expr/tests/test_datetime.py)
- [dask/dataframe/io/csv.py](dask/dataframe/io/csv.py)
- [dask/dataframe/io/hdf.py](dask/dataframe/io/hdf.py)
- [dask/dataframe/io/io.py](dask/dataframe/io/io.py)
- [dask/dataframe/io/json.py](dask/dataframe/io/json.py)
- [dask/dataframe/io/orc/core.py](dask/dataframe/io/orc/core.py)
- [dask/dataframe/io/sql.py](dask/dataframe/io/sql.py)
- [dask/dataframe/io/tests/test_csv.py](dask/dataframe/io/tests/test_csv.py)
- [dask/dataframe/io/tests/test_hdf.py](dask/dataframe/io/tests/test_hdf.py)
- [dask/dataframe/io/tests/test_io.py](dask/dataframe/io/tests/test_io.py)
- [dask/dataframe/io/tests/test_json.py](dask/dataframe/io/tests/test_json.py)
- [dask/dataframe/io/tests/test_orc.py](dask/dataframe/io/tests/test_orc.py)
- [dask/dataframe/io/tests/test_sql.py](dask/dataframe/io/tests/test_sql.py)
- [dask/sizeof.py](dask/sizeof.py)
- [dask/tests/test_sizeof.py](dask/tests/test_sizeof.py)

</details>



This document describes the HDF5 and SQL I/O subsystems in Dask DataFrame, which enable reading from and writing to HDF5 files and SQL databases. These I/O operations provide parallel data access while maintaining compatibility with pandas I/O interfaces. This page also covers other structured formats such as ORC and JSON.

For CSV and text-based I/O operations, see [3.1.6.2 CSV and Text I/O](). For Parquet I/O, see [3.1.6.1 Parquet I/O](). For general DataFrame I/O concepts, see [3.1.6 DataFrame I/O Operations]().

## Overview

Both HDF5 and SQL I/O systems in Dask extend pandas functionality to enable parallel reading and writing across multiple partitions. The key challenge is managing concurrent access to shared resources (files or database connections) while maintaining data consistency.

**Sources:** [dask/dataframe/io/sql.py:17-29](), [dask/dataframe/io/hdf.py:37-49]()

## HDF5 I/O Architecture

### Core Components

The HDF5 subsystem provides parallel access to HDF5 files through the `PyTables` library. The implementation wraps pandas' HDF operations with parallelization and locking mechanisms.

```mermaid
graph TB
    subgraph "Public API [hdf.py]"
        read_hdf["read_hdf()"]
        to_hdf["to_hdf()"]
    end
    
    subgraph "Read Implementation"
        build_parts["_build_parts()<br/>Build partition list"]
        get_keys["_get_keys_stops_divisions()<br/>Expand wildcards"]
        read_part["_read_hdf()<br/>Read single partition"]
        one_path["_one_path_one_key()<br/>Chunk single file"]
    end
    
    subgraph "Write Implementation"
        pd_to_hdf_wrap["_pd_to_hdf()<br/>Wrapper with locking"]
        link_fn["_link()<br/>Sequential dependency"]
    end
    
    subgraph "External/Storage"
        pd_hdf["pd.HDFStore<br/>PyTables backend"]
        files["HDF5 Files<br/>*.h5"]
    end
    
    read_hdf --> build_parts
    build_parts --> get_keys
    build_parts --> one_path
    get_keys --> pd_hdf
    read_part --> pd_hdf
    
    to_hdf --> pd_to_hdf_wrap
    pd_to_hdf_wrap --> link_fn
    pd_to_hdf_wrap --> pd_hdf
    pd_hdf --> files
```

**Sources:** [dask/dataframe/io/hdf.py:25-34](), [dask/dataframe/io/hdf.py:37-135](), [dask/dataframe/io/hdf.py:308-438](), [dask/dataframe/io/hdf.py:479-493]()

### Reading HDF5 Files

The `read_hdf()` function supports several access patterns, including single file/key access, multiple files with globbing, and multiple keys with wildcards [dask/dataframe/io/hdf.py:308-438]().

The function performs the following steps:
1. **Metadata Inference**: Reads metadata from the first file/key to determine schema.
2. **Key Expansion**: Expands wildcards in keys using `_expand_key()` [dask/dataframe/io/hdf.py:496-512]().
3. **Partition Building**: Creates partition specifications via `_build_parts()` [dask/dataframe/io/hdf.py:457-476]().
4. **Division Calculation**: Optionally computes divisions for sorted indexes.

**Sources:** [dask/dataframe/io/hdf.py:308-438](), [dask/dataframe/io/hdf.py:457-476](), [dask/dataframe/io/hdf.py:496-512]()

### Writing HDF5 Files

The `to_hdf()` function supports parallel writes. However, HDF5 write operations require careful lock management to prevent corruption. Dask only supports the pandas `'table'` format, not the `'fixed'` format [dask/dataframe/io/hdf.py:64-65]().

When writing to a single file or dataset, tasks must execute sequentially to avoid conflicts. This is achieved using the `_link()` function [dask/dataframe/io/io.py:228-234](), which creates a sequential dependency between tasks in the graph [dask/dataframe/io/hdf.py:224-267]().

**Sources:** [dask/dataframe/io/hdf.py:37-135](), [dask/dataframe/io/hdf.py:169-170](), [dask/dataframe/io/io.py:228-234]()

## SQL I/O Architecture

The SQL subsystem provides parallel reading from SQL databases using SQLAlchemy.

### Reading from SQL

Dask provides two primary ways to read from SQL: `read_sql_table` and `read_sql_query`.

*   **`read_sql_table`**: Reads an entire table. It requires an `index_col` to partition the data [dask/dataframe/io/sql.py:195-207]().
*   **`read_sql_query`**: Executes a custom query. If `divisions` or `npartitions` are not provided, Dask determines the memory footprint of the first few rows to estimate partition sizes [dask/dataframe/io/sql.py:17-35]().

```mermaid
graph TB
    subgraph "Public API [sql.py]"
        r_table["read_sql_table()"]
        r_query["read_sql_query()"]
    end
    
    subgraph "Execution Flow"
        infer["Metadata Inference<br/>(head_rows)"]
        calc_div["Division Calculation<br/>(np.linspace)"]
        chunk_read["_read_sql_chunk()"]
    end
    
    subgraph "Backend"
        sa_engine["sqlalchemy.engine"]
        pd_sql["pd.read_sql()"]
    end
    
    r_table --> infer
    r_query --> infer
    infer --> calc_div
    calc_div --> chunk_read
    chunk_read --> sa_engine
    sa_engine --> pd_sql
```

**Sources:** [dask/dataframe/io/sql.py:17-84](), [dask/dataframe/io/sql.py:122-140](), [dask/dataframe/io/sql.py:154-177](), [dask/dataframe/io/sql.py:195-212]()

### SQL Partitioning Logic

Parallelism in SQL is achieved by appending `WHERE` clauses to the SQL query for each partition. Dask calculates these boundaries using the index column:
1.  **Numeric/Datetime**: Uses `np.linspace` or `pd.date_range` to split the min/max range of the index column [dask/dataframe/io/sql.py:160-172]().
2.  **Manual Divisions**: Users can provide explicit `divisions` for non-numeric types [dask/dataframe/io/sql.py:49-55]().

**Sources:** [dask/dataframe/io/sql.py:49-55](), [dask/dataframe/io/sql.py:160-177]()

## Other I/O Formats

### ORC (Optimized Row Columnar)
Dask supports reading ORC files via `read_orc`. This typically uses the `pyarrow` engine to read stripes or files in parallel.

**Sources:** [dask/dataframe/io/orc/core.py:1-20]() (referenced), [dask/dataframe/io/tests/test_orc.py:1-10]()

### JSON
Dask can read line-delimited JSON files using `read_json`. It partitions files by byte offsets, similar to the CSV implementation, to allow parallel processing of large JSON files.

**Sources:** [dask/dataframe/io/json.py:1-15]() (referenced), [dask/dataframe/io/tests/test_json.py:1-10]()

## Memory Management and Size Estimation

Dask employs a specialized `sizeof` dispatcher to estimate the memory footprint of objects, which is critical for I/O operations that rely on `bytes_per_chunk` logic.

| Object Type | Logic |
| :--- | :--- |
| **NumPy Array** | Returns `nbytes` [dask/sizeof.py:136-140]() |
| **Pandas DataFrame** | Sums memory usage of columns and index, including deep inspection for object dtypes [dask/sizeof.py:177-197]() |
| **Python Dict** | Sums size of keys and values [dask/sizeof.py:91-98]() |

**Sources:** [dask/sizeof.py:14-21](), [dask/sizeof.py:91-98](), [dask/sizeof.py:136-140](), [dask/sizeof.py:177-197]()

## Locking Strategy

Because many I/O backends (like HDF5 or certain SQL drivers) are not thread-safe or process-safe for concurrent writes, Dask uses a locking mechanism:
*   **Threading**: Uses `threading.Lock`.
*   **Multiprocessing**: Uses `multiprocessing.Lock`.
*   **Distributed**: Uses `SerializableLock`.

Lock selection is handled automatically by `get_scheduler_lock` based on the active scheduler [dask/dataframe/io/hdf.py:20-22]().

**Sources:** [dask/dataframe/io/hdf.py:25-34](), [dask/dataframe/io/hdf.py:82-87](), [dask/dataframe/io/hdf.py:208-222]()

---

# Page: Array

# Array

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dask/array/__init__.py](dask/array/__init__.py)
- [dask/array/core.py](dask/array/core.py)
- [dask/array/tests/test_array_core.py](dask/array/tests/test_array_core.py)
- [docs/source/array-chunks.rst](docs/source/array-chunks.rst)
- [docs/source/array-creation.rst](docs/source/array-creation.rst)
- [docs/source/array.rst](docs/source/array.rst)
- [docs/source/bag-api.rst](docs/source/bag-api.rst)
- [docs/source/bag-creation.rst](docs/source/bag-creation.rst)
- [docs/source/bag.rst](docs/source/bag.rst)
- [docs/source/dataframe.rst](docs/source/dataframe.rst)

</details>



## Purpose and Scope

This page provides an introduction to Dask Array, Dask's implementation of a distributed, chunked, NumPy-compatible array interface. Dask Array enables parallel and out-of-core computation on large arrays by partitioning them into smaller chunks that can be processed independently.

This page covers the high-level architecture, core abstractions, and the relationship between Dask Array and the execution engine. For detailed information about specific subsystems, see:
- Array core concepts and primitives: [Array Core Concepts](#3.2.1)
- Array creation functions: [Array Creation and Initialization](#3.2.2)
- Indexing and slicing operations: [Slicing and Indexing](#3.2.3)
- Array operations and routines: [Array Operations and Routines](#3.2.4)
- Reductions and statistical operations: [Reductions and Statistical Operations](#3.2.5)
- Sparse arrays and backend extensions: [Sparse Arrays and Extensions](#3.2.6)
- Rechunking strategies: [Rechunking and Optimization](#3.2.7)

For information about the task graph execution model, see [Task Graph Representation](#2.1). For information about Dask DataFrame, see [DataFrame](#3.1).

## Overview

Dask Array provides a NumPy-like API for working with large multi-dimensional arrays that don't fit in memory. It does this by splitting arrays into chunks (also called blocks or partitions), operating on each chunk independently, and coordinating the results through a task graph that can be executed in parallel.

The key innovation is that operations on Dask Arrays are lazy - they build a task graph rather than immediately computing results. This allows Dask to optimize the computation and execute it efficiently across multiple cores or machines.

### Array in the Dask Ecosystem

```mermaid
graph TB
    User["User Code"]
    Array["dask.array.core.Array<br/>NumPy-like interface"]
    Base["dask.base.DaskMethodsMixin<br/>compute(), persist()"]
    HLG["dask.highlevelgraph.HighLevelGraph<br/>Task graph representation"]
    Blockwise["dask.layers.Blockwise<br/>Parallel primitive"]
    Scheduler["Scheduler<br/>threads/processes/distributed"]
    
    User --> Array
    Array --> Base
    Array --> HLG
    Array --> Blockwise
    HLG --> Scheduler
```

**Diagram: Dask Array in the execution pipeline**

Sources: [dask/array/core.py:1-100](), [dask/array/__init__.py:355-379](), [dask/base.py:55-63]()

## The Array Class

The `Array` class is the central abstraction in Dask Array, defined in [dask/array/core.py:385](). An `Array` object is characterized by:

| Property | Type | Description |
|----------|------|-------------|
| `dask` | `HighLevelGraph` | The task graph containing all operations [dask/array/core.py:69]() |
| `name` | `str` | Unique identifier for this array in the graph |
| `chunks` | `tuple` | Size of each chunk along each dimension [dask/array/core.py:303]() |
| `shape` | `tuple` | Total shape of the array |
| `dtype` | `np.dtype` | Data type of array elements |
| `ndim` | `int` | Number of dimensions |
| `_meta` | array-like | Small array for metadata inference [dask/array/utils.py:53]() |

Sources: [dask/array/core.py:385-407](), [dask/array/core.py:69]()

### Array Construction and Properties

```mermaid
graph LR
    subgraph "dask.array.core.Array"
        Name["name: str"]
        Chunks["chunks: tuple"]
        Shape["shape: tuple"]
        Graph["dask: HighLevelGraph"]
    end
    
    subgraph "Derived Properties"
        NumBlocks["numblocks: tuple"]
        ChunkSize["chunksize: tuple"]
        Size["size: int"]
        NBytes["nbytes: int"]
    end
    
    Chunks --> NumBlocks
    Chunks --> ChunkSize
    Shape --> Size
    Shape --> NBytes
```

**Diagram: Array object structure and derived properties**

The `numblocks` property indicates how many chunks exist along each dimension [dask/array/core.py:393](). For example, an array with `chunks=((3,3,4), (5,5))` has `numblocks=(3, 2)` - three chunks in the first dimension and two in the second.

Sources: [dask/array/core.py:385-411]()

## Chunking Strategy

Chunking is fundamental to how Dask Array achieves parallelism and manages memory. Each chunk is a NumPy array (or other array-like object) that can be processed independently.

### Chunk Representation

Each chunk corresponds to one or more tasks in the task graph. The key naming convention `(name, i, j, ...)` where `i, j, ...` are chunk indices allows efficient addressing and dependency tracking.

Sources: [dask/array/core.py:248-264](), [dask/array/core.py:425-438]()

### Chunk Normalization

The `normalize_chunks` function [dask/array/core.py:303]() converts various chunk specifications (integers, 'auto', -1, or explicit tuples) into a normalized tuple format.

Sources: [dask/array/core.py:303](), [dask/array/tests/test_array_core.py:409-411]()

## Core Primitives

Dask Array operations are built on several core primitives that define how operations map across chunks.

### blockwise: The Foundation

The `blockwise` function (also called `atop` in older code) is the fundamental primitive for element-wise and block-wise operations. It describes operations where output chunks depend on corresponding input chunks with simple alignment rules.

Sources: [dask/array/core.py:65](), [dask/array/__init__.py:357-358](), [dask/blockwise.py:65]()

### map_blocks: Flexible Block Operations

The `map_blocks` function [dask/array/core.py:549]() provides a higher-level interface for applying arbitrary functions to blocks, with automatic dtype inference via `compute_meta` [dask/array/utils.py:52]().

Sources: [dask/array/core.py:549-1023](), [dask/array/tests/test_array_core.py:625-698]()

## Array Creation

Arrays can be created from existing data or generated from scratch:

### From Existing Data

The `from_array` function [dask/array/core.py:1281]() wraps existing array-like objects. The `inline_array` parameter [dask/array/core.py:1286]() controls whether the source array is embedded directly in tasks or stored separately in a `MaterializedLayer`.

Sources: [dask/array/core.py:1281-1423](), [dask/array/core.py:267-352]()

### Generated Arrays

Array creation functions mirror NumPy's API, including `zeros`, `ones`, `arange`, and `linspace`. These are often implemented using `dask.array.wrap` or specialized creation logic.

Sources: [dask/array/__init__.py:333-336](), [dask/array/__init__.py:97-112]()

## Graph Construction

Dask Array operations build a `HighLevelGraph` composed of layers, each representing a logical operation.

```mermaid
graph TB
    subgraph "Array Operations"
        X["x = da.ones(...)"]
        Y["y = x + 1"]
        Z["z = y.sum()"]
    end
    
    subgraph "HighLevelGraph Layers"
        Layer1["dask.highlevelgraph.MaterializedLayer<br/>'ones'"]
        Layer2["dask.layers.Blockwise<br/>'add'"]
        Layer3["Reduction Layer<br/>'sum'"]
    end
    
    X --> Layer1
    Y --> Layer2
    Z --> Layer3
    Layer2 --> Layer3
```

**Diagram: Array operations build layered task graphs**

The `graph_from_arraylike` function [dask/array/core.py:267]() constructs the initial graph for wrapping existing arrays. For generated arrays, specialized layers like `Blockwise` [dask/layers.py:67]() provide more efficient representations.

Sources: [dask/array/core.py:267-352](), [dask/array/tests/test_array_core.py:106-129]()

## NumPy Compatibility

Dask Array implements the NumPy API as closely as possible, with several compatibility mechanisms:

### Array Protocol Support

The `__array_function__` protocol [dask/array/core.py:180]() allows Dask Arrays to intercept NumPy function calls. The `implements` decorator [dask/array/core.py:184]() registers Dask implementations for NumPy functions.

The `__array_ufunc__` protocol handles universal functions (ufuncs). Dask delegates to the `_should_delegate` logic [dask/array/core.py:207]() to determine whether to handle the operation or defer to another array type.

Sources: [dask/array/core.py:180-246]()

## Key Subsystems

The Array implementation is organized into several subsystems, each documented in detail in separate pages:

- **Array Core Concepts ([Array Core Concepts](#3.2.1))**: `Array` class, chunks, `map_blocks`, `blockwise`, and metadata.
- **Creation and Initialization ([Array Creation and Initialization](#3.2.2))**: `from_array`, `from_delayed`, and random number generation.
- **Slicing and Indexing ([Slicing and Indexing](#3.2.3))**: `slice_array`, fancy indexing, and coordinate handling.
- **Array Operations and Routines ([Array Operations and Routines](#3.2.4))**: Manipulation, ufuncs, and NumPy compatibility.
- **Reductions and Statistical Operations ([Reductions and Statistical Operations](#3.2.5))**: `sum`, `mean`, and the reduction framework.
- **Sparse Arrays and Extensions ([Sparse Arrays and Extensions](#3.2.6))**: `sparse.COO` integration and interoperability.
- **Rechunking and Optimization ([Rechunking and Optimization](#3.2.7))**: `rechunk` operations and `plan_rechunk` logic.

## Performance and Configuration

The `PerformanceWarning` [dask/array/core.py:117]() is raised when bad chunking may cause poor performance. Users can resolve unknown chunk sizes (often from DataFrames) using `compute_chunk_sizes()` [dask/array/core.py:112]().

Dask Array behavior can be configured through `dask.config`. Notably, the `array.query-planning` config [dask/array/__init__.py:16]() controls experimental query planning features, which must be set before `dask.array` is first imported [dask/array/__init__.py:35]().

Sources: [dask/array/core.py:107-118](), [dask/array/__init__.py:7-38]()

---

# Page: Array Core Concepts

# Array Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dask/array/__init__.py](dask/array/__init__.py)
- [dask/array/core.py](dask/array/core.py)
- [dask/array/tests/test_array_core.py](dask/array/tests/test_array_core.py)
- [dask/array/tests/test_atop.py](dask/array/tests/test_atop.py)
- [dask/blockwise.py](dask/blockwise.py)
- [dask/highlevelgraph.py](dask/highlevelgraph.py)
- [dask/tests/test_distributed.py](dask/tests/test_distributed.py)
- [dask/tests/test_highgraph.py](dask/tests/test_highgraph.py)
- [docs/source/array-design.rst](docs/source/array-design.rst)
- [docs/source/array-overlap.rst](docs/source/array-overlap.rst)

</details>



This page provides a comprehensive overview of Dask Array's core architecture and fundamental concepts. Dask Array is a parallel, larger-than-memory N-dimensional array library that mimics NumPy's API while distributing computation across multiple cores or machines.

## Core Architecture

Dask Array provides a NumPy-like interface for distributed array computation. It achieves this by breaking large arrays into many smaller chunks and organizing them into a task graph, which is then executed in parallel.

### Natural Language to Code Entity Mapping: Array System

The following diagram bridges high-level array concepts to the specific code entities in the `dask.array` module.

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User NumPy Code"]
        DistributedArray["Distributed N-D Array"]
        ComputationGraph["Computation Graph"]
        Subdivision["Chunking Strategy"]
    end

    subgraph "Code Entity Space"
        ArrayClass["dask.array.core.Array"]
        HLG["dask.highlevelgraph.HighLevelGraph"]
        ChunksTuple["Array.chunks (tuple[tuple[int, ...], ...])"]
        BlockwiseOp["dask.blockwise.Blockwise (Layer)"]
        MapBlocks["dask.array.core.map_blocks"]
    end

    User --> ArrayClass
    DistributedArray --> ArrayClass
    ComputationGraph --> HLG
    Subdivision --> ChunksTuple
    ArrayClass -->|"contains"| HLG
    ArrayClass -->|"defined by"| ChunksTuple
    MapBlocks -->|"generates"| BlockwiseOp
    BlockwiseOp -->|"member of"| HLG
```
Sources: [dask/array/core.py:383-402](), [dask/blockwise.py:123-130]()

### The Array Class

The `Array` class is the primary entry point for working with distributed arrays in Dask. It implements the `DaskMethodsMixin` to support standard operations like `compute` and `persist`.

```mermaid
classDiagram
    class Array {
        +name: str
        +chunks: tuple
        +dask: HighLevelGraph
        +dtype: numpy.dtype
        +shape: tuple
        +ndim: int
        +numblocks: tuple
        +__dask_keys__()
        +compute()
        +persist()
        +rechunk()
        +map_blocks()
        +map_overlap()
    }
```

The `Array` class represents a logical N-dimensional array composed of chunks, with the following key attributes:

| Attribute | Description |
|-----------|-------------|
| `name`    | Unique identifier for the array in the task graph [dask/array/core.py:383]() |
| `chunks`  | Tuple of tuples describing the chunk sizes along each dimension [dask/array/core.py:384]() |
| `dask`    | A `HighLevelGraph` representing the computation [dask/array/core.py:382]() |
| `dtype`   | NumPy data type of the array [dask/array/core.py:385]() |
| `_meta`   | Metadata propagation object (usually an empty NumPy array) [dask/array/core.py:1120-1130]() |

Sources: [dask/array/core.py:381-402](), [docs/source/array-design.rst:12-24]()

## Chunking and Metadata

Chunking is the strategy of dividing a large array into smaller, manageable blocks. Dask tracks the size of every block in every dimension.

### Normalizing Chunks
Dask Array uses `normalize_chunks` to convert various user inputs (like integers, dictionaries, or "auto") into a canonical `tuple[tuple[int, ...], ...]` format.
- `len(chunks) == ndim`: The number of outer tuples matches the dimensions [docs/source/array-design.rst:97]().
- `tuple(map(sum, chunks)) == shape`: The sum of chunk sizes equals the total array size [docs/source/array-design.rst:98]().

### Metadata Propagation
Dask Array uses a `_meta` attribute to track the underlying array type (e.g., NumPy, CuPy, Sparse) and its `dtype` without performing actual computation.
- Functions like `compute_meta` and `meta_from_array` ensure that Dask knows the result type of an operation (like `x + 1`) before it runs [dask/array/utils.py:52-54]().
- This allows Dask to dispatch to the correct backend (e.g., using `cupy` if the chunks are CuPy arrays) [dask/array/core.py:1120-1135]().

Sources: [dask/array/core.py:247-354](), [docs/source/array-design.rst:78-107](), [docs/source/array-design.rst:108-133]()

## Blockwise and map_blocks

`Blockwise` is the fundamental primitive for array operations in Dask. Most element-wise operations, simple re-arrangements, and `map_blocks` calls are implemented as `Blockwise` layers in the `HighLevelGraph`.

### Data Flow in Blockwise Operations

The following diagram shows how `Blockwise` layers bridge the logical indexing of an array to the physical task generation.

```mermaid
graph TD
    subgraph "Logic: Blockwise Layer"
        TaskTemplate["Task Template: func(_0, _1)"]
        OutputIndices["Output Indices: (i, j)"]
        InputA["Input A: (i, j)"]
        InputB["Input B: (j, k)"]
    end

    subgraph "Implementation: HighLevelGraph"
        Layer["dask.layers.Blockwise"]
        Gen["_make_blockwise_graph"]
    end

    subgraph "Materialized: Task Graph"
        Task1["('out', 0, 0): (func, ('A', 0, 0), ('B', 0, 0))"]
        Task2["('out', 0, 1): (func, ('A', 0, 1), ('B', 1, 0))"]
    end

    TaskTemplate --> Layer
    OutputIndices --> Layer
    Layer --> Gen
    Gen --> Task1
    Gen --> Task2
```
Sources: [dask/blockwise.py:123-130](), [dask/array/tests/test_array_core.py:131-158]()

### map_blocks
`map_blocks` is the user-facing API for applying a function to every chunk of a Dask array.
- It accepts a function `func` and applies it to each block independently [dask/array/core.py:551]().
- It can provide `block_id` or `block_info` to the function to allow coordinate-aware processing [docs/source/array-overlap.rst:137-147]().
- It handles multiple input arrays, provided they can be broadcast together [dask/array/core.py:560-580]().

Sources: [dask/array/core.py:551-1031](), [docs/source/array-overlap.rst:109-148]()

## HighLevelGraph for Arrays

Dask Array computations are represented as `HighLevelGraph` objects, which consist of high-level `Layer` objects rather than individual task dictionaries.

### Key Layer Types
1.  **MaterializedLayer**: A standard dictionary-backed layer for arbitrary tasks [dask/highlevelgraph.py:139]().
2.  **Blockwise**: A symbolic layer representing an operation applied across many blocks [dask/layers.py:67]().
3.  **ArrayBlockIdDep / ArraySliceDep**: Dependencies used within Blockwise layers to provide block indices or slices to tasks [dask/array/core.py:70]().

### Optimization
The `HighLevelGraph` allows for optimizations like **Layer Fusion**. If two `Blockwise` operations are sequential (e.g., `x + 1` followed by `x * 2`), Dask can fuse them into a single `Blockwise` layer that performs `(x + 1) * 2` in one task per chunk, reducing overhead [dask/array/optimization.py:178]().

Sources: [dask/highlevelgraph.py:51-65](), [dask/blockwise.py:16-17](), [dask/array/tests/test_atop.py:31-70]()

## Execution and Lazy Evaluation

Dask Arrays are lazy. No computation happens when defining the graph.

- **`compute()`**: Triggers the materialization of the graph and executes it using the configured scheduler (e.g., `threads`, `processes`, or `distributed`) [dask/array/core.py:375]().
- **`persist()`**: Similar to compute, but instead of returning a NumPy array to the local process, it triggers computation and keeps the resulting chunks in memory on the workers, returning a new Dask Array pointing to those materialized chunks [dask/array/core.py:376]().
- **`__array_function__`**: Dask Array implements this protocol to allow NumPy functions (like `np.sum(dask_array)`) to be redirected to Dask's distributed implementations [dask/array/core.py:184-204]().

Sources: [dask/array/core.py:375-402](), [dask/base.py:55-63](), [dask/array/tests/test_distributed.py:71-77]()

---

# Page: Array Creation and Initialization

# Array Creation and Initialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dask/array/creation.py](dask/array/creation.py)
- [dask/array/random.py](dask/array/random.py)
- [dask/array/tests/test_creation.py](dask/array/tests/test_creation.py)
- [dask/array/tests/test_cupy_random.py](dask/array/tests/test_cupy_random.py)
- [dask/array/tests/test_random.py](dask/array/tests/test_random.py)
- [dask/array/tests/test_wrap.py](dask/array/tests/test_wrap.py)
- [dask/array/wrap.py](dask/array/wrap.py)
- [docs/source/array-random.rst](docs/source/array-random.rst)
- [docs/source/array-stats.rst](docs/source/array-stats.rst)

</details>



This page documents the technical implementation of Dask array creation and initialization. Dask arrays are lazily evaluated collections of smaller array-like "chunks" (typically NumPy or CuPy arrays). The creation process involves defining a task graph that, when executed, generates these chunks in parallel.

## Overview of Creation Mechanisms

Dask mirrors the NumPy API for array creation while introducing a `chunks` parameter to manage data distribution. The system uses a dispatch mechanism to support multiple backends (e.g., NumPy, CuPy).

### Creation Data Flow

```mermaid
graph TD
    subgraph "Entry Points"
        F1["da.zeros, da.ones, da.empty"]
        F2["da.arange, da.linspace"]
        F3["da.random.Generator"]
        F4["da.from_array, da.from_delayed"]
    end

    subgraph "Processing Logic"
        PC["normalize_chunks()"]
        WP["_parse_wrap_args()"]
        BT["broadcast_trick()"]
    end

    subgraph "Graph Generation"
        BW["blockwise()"]
        HLG["HighLevelGraph"]
    end

    F1 --> WP
    F2 --> PC
    F3 --> HLG
    WP --> BT
    BT --> BW
    BW --> AR["dask.array.core.Array"]
```

Sources: [dask/array/creation.py:1-33](), [dask/array/wrap.py:18-45](), [dask/array/random.py:113-160]()

## Basic Constructors and the "Broadcast Trick"

Dask implements `zeros`, `ones`, and `empty` using a "broadcast trick" to minimize memory usage for uniform arrays.

### Implementation Details
Functions like `ones` and `zeros` are registered via `array_creation_dispatch` [dask/array/wrap.py:168-183](). They utilize `broadcast_trick`, a decorator that wraps common NumPy functions. Instead of creating a full chunk of data, it creates a 0-dimensional or 1-element array and uses `np.broadcast_to` to represent the full chunk shape [dask/array/wrap.py:143-165](). This ensures that Dask serialization is aware of the "real" size while only sending a single value across the network [dask/array/wrap.py:155-157]().

### Core Wrapper Functions
*   `wrap_func_shape_as_first_arg`: Used for functions where `shape` is the primary argument. It uses `blockwise` to generate the graph [dask/array/wrap.py:48-81]().
*   `wrap_func_like`: Used for `*_like` functions. It iterates over chunks and applies the creation function to each partition [dask/array/wrap.py:84-109]().

| Function | Source Definition | Logic |
| :--- | :--- | :--- |
| `ones` | [dask/array/wrap.py:168]() | `broadcast_trick(np.ones_like)` |
| `zeros` | [dask/array/wrap.py:174]() | `broadcast_trick(np.zeros_like)` |
| `full` | [dask/array/wrap.py:213]() | Validates scalar `fill_value`, then calls `_full` |
| `empty_like` | [dask/array/creation.py:60]() | Handles `NaN` shapes via `map_blocks` |

Sources: [dask/array/wrap.py:132-225](), [dask/array/creation.py:60-119]()

## Sequence and Grid Creation

### arange and linspace
`da.arange` calculates the number of elements based on `start`, `stop`, and `step`, then partitions the range into chunks [dask/array/creation.py:306-381](). `da.linspace` follows a similar pattern but focuses on the number of samples (`num`) and handles the `endpoint` logic [dask/array/creation.py:384-467]().

### Grid Generation
*   `meshgrid`: Takes 1D Dask arrays and creates coordinate matrices. It uses `broadcast_to` internally to expand vectors into the grid [dask/array/creation.py:470-506]().
*   `indices`: Generates a grid of indices for a given shape. It constructs 1D `arange` arrays for each dimension and passes them to `meshgrid` [dask/array/creation.py:509-559]().

Sources: [dask/array/creation.py:306-559]()

## Random Number Generation

Dask provides two primary interfaces for random numbers: the modern `Generator` and the legacy `RandomState`.

### The Generator Class
`dask.array.random.Generator` (instantiated via `default_rng`) is the recommended interface [dask/array/random.py:30-93](). It relies on a `BitGenerator` (like `PCG64`) to manage state.

**Key Design Patterns:**
1.  **BitGenerator Spawning:** To ensure independent random streams in parallel, Dask "spawns" new `BitGenerator` states for each chunk using `_spawn_bitgens` [dask/array/random.py:148]().
2.  **Function Wrapping:** Most distribution methods (e.g., `beta`, `normal`) use `_wrap_func`, which handles parameter broadcasting and graph construction [dask/array/random.py:114-124]().
3.  **Determinism:** Names for random tasks include tokens of the bit generator state and parameters to ensure consistency across re-computations [dask/array/random.py:150]().

### Backend Dispatch in Random
The `Generator` class determines its backend (NumPy or CuPy) by inspecting the type of the provided `bit_generator` [dask/array/random.py:102-112]().

```mermaid
graph LR
    subgraph "Random Graph Construction"
        DG["da.random.default_rng(seed)"]
        SP["_spawn_bitgens(n_chunks)"]
        TK["Task(key, _choice_rng, bitgen, ...)"]
        HLG["HighLevelGraph.from_collections"]
    end

    DG --> SP
    SP --> TK
    TK --> HLG
    HLG --> DA["dask.array.core.Array"]
```

Sources: [dask/array/random.py:30-158](), [docs/source/array-random.rst:1-55]()

## Backend Dispatch and Interoperability

Dask uses a dispatch system to allow different array libraries (like CuPy) to provide their own implementations of creation functions.

### `array_creation_dispatch`
This object manages the registration of backend-specific creation functions [dask/array/backends.py]().
*   `to_backend(x, backend=...)`: Moves an existing Dask array to a new backend (e.g., from CPU to GPU) by dispatching to the `to_backend` method of the target library's entrypoint [dask/array/creation.py:35-57]().
*   **Registration:** Backends register their functions (like `ones`, `zeros`) using `register_inplace` [dask/array/wrap.py:168-174]().

### Implementation of `empty_like` and `zeros_like`
These functions check for `NaN` shapes (common in Dask DataFrames). If a shape is unknown, they fall back to `map_blocks` to apply the underlying library's `like` function at compute time [dask/array/creation.py:109-110](), [dask/array/creation.py:164-165]().

Sources: [dask/array/creation.py:14-57](), [dask/array/wrap.py:168-185](), [dask/array/tests/test_cupy_random.py:16-36]()

## Summary of Key Classes and Functions

| Entity | File Path | Role |
| :--- | :--- | :--- |
| `Array` | [dask/array/core.py]() | The primary collection class returned by all creation functions. |
| `Generator` | [dask/array/random.py:30]() | Container for modern BitGenerators and random distributions. |
| `wrap_func_shape_as_first_arg` | [dask/array/wrap.py:48]() | Core utility for converting NumPy-style shape-based functions to Dask. |
| `array_creation_dispatch` | [dask/array/backends.py]() | Registry for backend-specific array creation logic. |
| `normalize_chunks` | [dask/array/core.py]() | Ensures chunk specifications are consistent with the array shape. |

Sources: [dask/array/creation.py:1-25](), [dask/array/random.py:30-93](), [dask/array/wrap.py:48-81]()

---

# Page: Slicing and Indexing

# Slicing and Indexing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dask/array/_array_expr/_shuffle.py](dask/array/_array_expr/_shuffle.py)
- [dask/array/_array_expr/_slicing.py](dask/array/_array_expr/_slicing.py)
- [dask/array/_shuffle.py](dask/array/_shuffle.py)
- [dask/array/einsumfuncs.py](dask/array/einsumfuncs.py)
- [dask/array/slicing.py](dask/array/slicing.py)
- [dask/array/tests/test_shuffle.py](dask/array/tests/test_shuffle.py)
- [dask/array/tests/test_slicing.py](dask/array/tests/test_slicing.py)
- [docs/source/array-slicing.rst](docs/source/array-slicing.rst)
- [docs/source/array-stack.rst](docs/source/array-stack.rst)

</details>



This page documents how Dask Array implements slicing and indexing operations across distributed arrays. It covers both basic slicing (with slice objects and integers) and advanced indexing (with lists, boolean arrays, and Dask arrays). For array creation, see [Array Creation and Initialization](#3.2.2). For reshaping operations like rechunking, see [Rechunking and Optimization](#3.2.7).

## Overview

Dask Array provides NumPy-compatible slicing and indexing semantics, but with the additional complexity of working with chunked, distributed data. When you slice a Dask array, the operation must be translated into tasks that apply the appropriate slices to each underlying chunk.

### Slicing Data Flow

The following diagram illustrates the transformation from a high-level user slice to a set of low-level tasks in the Dask graph.

```mermaid
flowchart TD
    subgraph "User API"
        UserSlice["Array.__getitem__(index)"]
    end
    
    subgraph "Normalization & Sanitization"
        NI["normalize_index()"]
        SI["sanitize_index()"]
    end
    
    subgraph "Core Logic (dask/array/slicing.py)"
        SA["slice_array()"]
        SWN["slice_with_newaxes()"]
        SWL["slice_wrap_lists()"]
        SSAI["slice_slices_and_integers()"]
    end
    
    subgraph "Graph Generation"
        GI["getitem()"]
        Task["Task(out_name, getitem, TaskRef(in_name), slice)"]
    end
    
    UserSlice --> NI
    NI --> SI
    SI --> SA
    SA --> SWN
    SWN --> SWL
    SWL --> SSAI
    SSAI --> Task
    Task --> GI
```

Sources: [dask/array/slicing.py:42-97](), [dask/array/slicing.py:101-175](), [dask/array/slicing.py:178-213](), [dask/array/slicing.py:233-288](), [dask/array/slicing.py:349-366]().

## Basic Slicing Operations

Basic slicing in Dask Array includes slices (`:`), integers, and `None` (newaxis). The implementation relies on `_slice_1d` to calculate how a slice across a dimension maps to the underlying chunks.

### 1D Slicing Logic
For a given slice operation, Dask identifies which chunks are affected and how to slice within each chunk. `_slice_1d` takes the total length, the list of chunk sizes (blockdims), and the indexer to return a dictionary mapping chunk indices to the relevant sub-slices.

```mermaid
graph TD
    subgraph "Original Array (Total length 100, Chunks [25, 25, 25, 25])"
        C0["Chunk 0\n[0-24]"]
        C1["Chunk 1\n[25-49]"]
        C2["Chunk 2\n[50-74]"]
        C3["Chunk 3\n[75-99]"]
    end
    
    subgraph "Operation: x[10:51]"
        OC0["Output Chunk 0\n[10-24]"]
        OC1["Output Chunk 1\n[25-49]"]
        OC2["Output Chunk 2\n[50-50]"]
    end
    
    C0 --"slice(10, 25, 1)"--> OC0
    C1 --"slice(None, None, None)"--> OC1
    C2 --"slice(0, 1, 1)"--> OC2
```

Sources: [dask/array/slicing.py:786-852](), [dask/array/tests/test_slicing.py:31-173]().

### Chunk Size Calculation
Slicing operations often change chunk sizes. The `new_blockdim` function calculates the new dimensions for each chunk after slicing. If a slice selects 15 elements from a chunk of 20, the new block dimension for that index will be 15.

Sources: [dask/array/slicing.py:702-726](), [dask/array/tests/test_slicing.py:21-27]().

## Advanced Indexing

Advanced indexing includes fancy indexing with lists or arrays, boolean indexing, and indexing with Dask arrays.

### Fancy Indexing with Lists
When indexing with a list of integers, Dask uses `slice_wrap_lists`. If only one list is present, it can often be handled by mapping indices to chunks. If multiple lists are used, Dask currently restricts this unless using `vindex`.

Dask partitions indices according to chunk boundaries. For example, if indexing `x[[5, 27]]` on an array with chunks of size 20, the index `5` maps to chunk 0 and `27` maps to chunk 1 (as index 7 within that chunk).

Sources: [dask/array/slicing.py:233-288](), [dask/array/slicing.py:566-634]().

### Boolean Indexing
Boolean indexing works by converting boolean masks into integer indices using `np.nonzero`.
1. **1D Boolean Indexing**: The boolean array is converted to integer indices, which are then handled by the fancy indexing logic.
2. **ND Boolean Indexing**: If the boolean array has the same shape as the Dask array, it triggers a more complex graph that filters elements chunk-wise.

Sources: [dask/array/slicing.py:77-85](), [dask/array/slicing.py:1047-1136]().

## Indexing with Dask Arrays

Dask supports indexing one Dask array with another. This is common in operations like `x[x > 0]`.

```mermaid
flowchart TD
    subgraph "Input Entities"
        X["Array: x"]
        IND["Array: index"]
    end
    
    subgraph "Processing (dask/array/_array_expr/_slicing.py)"
        SIDA["slice_with_int_dask_array()"]
        SIDAA["slice_with_int_dask_array_on_axis()"]
    end
    
    subgraph "Internal Mechanics"
        BW["blockwise()"]
        AOD["ArrayOffsetDep"]
        CSID["chunk.slice_with_int_dask_array"]
    end
    
    X --> SIDA
    IND --> SIDA
    SIDA --> SIDAA
    SIDAA --> BW
    BW --> AOD
    BW --> CSID
```

The implementation uses `blockwise` to align the chunks of the data array with the chunks of the indexer array. `ArrayOffsetDep` is used to track the cumulative offset of chunks so that local indices in the indexer array can be correctly mapped to the global data.

Sources: [dask/array/_array_expr/_slicing.py:29-79](), [dask/array/_array_expr/_slicing.py:151-210](), [dask/array/_array_expr/_slicing.py:213-223]().

## Shuffle Operations

Shuffling reorders elements along an axis based on a provided indexer (a list of lists of positional indices). Unlike simple slicing, shuffling is designed to reorganize data into specific chunk groups, often to prepare for operations like joins or to reduce fragmentation.

### Shuffle Logic
The `shuffle` function in `dask/array/_shuffle.py` performs the following:
1. **Validation**: Ensures the indexer is valid and chunk sizes are known [dask/array/_shuffle.py:74-79]().
2. **Rechunking**: Automatically rechunks other dimensions using `_rechunk_other_dimensions` to maintain consistent chunk sizes if the shuffle groups are large [dask/array/_shuffle.py:81]().
3. **Task Generation**: Creates `shuffle-split`, `shuffle-sorter`, and `shuffle-taker` nodes to move data between chunks [dask/array/_array_expr/_shuffle.py:116-121]().

### Chunk Size Tolerance
The configuration `array.chunk-size-tolerance` (default 1.25) controls how much a chunk is allowed to grow during shuffling before it is split. This prevents the creation of massive, unmanageable chunks during reordering.

Sources: [dask/array/_shuffle.py:20-93](), [dask/array/_shuffle.py:95-140](), [dask/array/_shuffle.py:142-163]().

## Efficiency and Performance

### Slicing Optimization
Dask attempts to avoid computation for no-op slices. If a slice is equivalent to `[:]` across all dimensions, `slice_array` raises a `SlicingNoop`, allowing the system to simply return the original array or an `Alias`.

Sources: [dask/array/slicing.py:161-164]().

### Large Chunk Warnings
If a slice (especially with repeated indices) would produce a chunk significantly larger than the configured `array.chunk-size`, Dask issues a warning. Users can control this behavior via the `array.slicing.split_large_chunks` configuration:
- `True`: Automatically split the large chunk into smaller ones.
- `False`: Allow the large chunk and silence the warning.

Sources: [docs/source/array-slicing.rst:71-98]().

## Summary of Key Functions

| Function | File | Description |
|:---|:---|:---|
| `slice_array` | `dask/array/slicing.py` | Primary entry point for generating the slicing task graph. |
| `_slice_1d` | `dask/array/slicing.py` | Computes the mapping of a 1D slice to a sequence of chunks. |
| `sanitize_index` | `dask/array/slicing.py` | Converts various index types (bool, float, etc.) into standard integer/slice forms. |
| `shuffle` | `dask/array/_shuffle.py` | Reorders an array along an axis based on grouped positional indices. |
| `normalize_index` | `dask/array/_array_expr/_slicing.py` | Handles Ellipsis, adds missing slices, and canonicalizes the index tuple. |

Sources: [dask/array/slicing.py:42-175](), [dask/array/slicing.py:786-852](), [dask/array/_shuffle.py:20-93](), [dask/array/_array_expr/_slicing.py:82-148]().

---

# Page: Array Operations and Routines

# Array Operations and Routines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dask/array/_array_expr/_gufunc.py](dask/array/_array_expr/_gufunc.py)
- [dask/array/blockwise.py](dask/array/blockwise.py)
- [dask/array/gufunc.py](dask/array/gufunc.py)
- [dask/array/numpy_compat.py](dask/array/numpy_compat.py)
- [dask/array/overlap.py](dask/array/overlap.py)
- [dask/array/routines.py](dask/array/routines.py)
- [dask/array/tests/test_array_function.py](dask/array/tests/test_array_function.py)
- [dask/array/tests/test_gufunc.py](dask/array/tests/test_gufunc.py)
- [dask/array/tests/test_map_blocks.py](dask/array/tests/test_map_blocks.py)
- [dask/array/tests/test_overlap.py](dask/array/tests/test_overlap.py)
- [dask/array/tests/test_routines.py](dask/array/tests/test_routines.py)
- [dask/array/tests/test_sparse.py](dask/array/tests/test_sparse.py)
- [dask/array/tests/test_ufunc.py](dask/array/tests/test_ufunc.py)
- [dask/array/ufunc.py](dask/array/ufunc.py)
- [dask/dataframe/tseries/tests/test_resample_expr.py](dask/dataframe/tseries/tests/test_resample_expr.py)
- [docs/source/array-api.rst](docs/source/array-api.rst)

</details>



This page explains Dask Array's manipulation functions, universal functions (ufuncs), generalized ufuncs (gufuncs), and interoperability protocols. Dask Array mirrors the NumPy API to provide a familiar interface for distributed array manipulation, including support for `einsum`, stacking, and axis swapping.

## Overview of Array Routines

Dask Array routines are high-level functions that manipulate the structure and content of arrays by coordinating operations across multiple chunks. These functions typically return a new `dask.array.Array` object with a task graph that represents the transformation.

```mermaid
flowchart TD
    subgraph "Manipulation Routines"
        trans["transpose() / swapaxes()"]
        stack["stack() / concatenate()"]
        flip["flip() / rot90()"]
    end

    subgraph "Element-wise & Ufuncs"
        ufunc["Universal Functions (ufunc)"]
        elem["elemwise()"]
        gufunc["apply_gufunc()"]
    end

    subgraph "Core Primitives"
        bw["blockwise()"]
        mb["map_blocks()"]
    end

    trans --> bw
    elem --> bw
    ufunc --> elem
    gufunc --> bw
    stack --> Array
```

Sources: [dask/array/routines.py:170-195](), [dask/array/ufunc.py:176-237](), [dask/array/gufunc.py:172-185]()

## Array Manipulation Functions

Manipulation routines allow for reordering axes, combining multiple arrays, or flipping data within chunks.

### Transpose and Axis Swapping
Transposition in Dask is implemented using `blockwise`, which reorders the indices of the chunks and applies `np.transpose` or `np.swapaxes` to each individual chunk during execution.

*   **`transpose(a, axes=None)`**: Reverses or permutes the axes of an array [dask/array/routines.py:185-195]().
*   **`swapaxes(a, axis1, axis2)`**: Interchanges two axes of an array [dask/array/routines.py:170-182]().
*   **`moveaxis(a, source, destination)`**: Moves axes of an array to new positions [dask/array/numpy_compat.py:155-170]().

### Joining and Splitting
Dask provides functions to combine arrays along existing or new axes.

*   **`concatenate(tup, axis=0)`**: Joins a sequence of arrays along an existing axis [dask/array/core.py:22]().
*   **`stack(tup, axis=0)`**: Joins a sequence of arrays along a new axis [dask/array/core.py:28]().
*   **`vstack`, `hstack`, `dstack`**: Specialized versions of concatenate that ensure minimum dimensionality (e.g., `vstack` uses `atleast_2d`) [dask/array/routines.py:131-167]().

### Flipping and Rotation
Flipping operations are implemented by slicing the array with a step of `-1` across the specified axes.

*   **`flip(m, axis=None)`**: Reverses the order of elements along the given axis [dask/array/routines.py:197-229]().
*   **`rot90(m, k=1, axes=(0, 1))`**: Rotates an array by 90 degrees in the plane specified by axes [dask/array/routines.py:242-270]().

Sources: [dask/array/routines.py:131-270](), [dask/array/numpy_compat.py:155-191]()

## Universal Functions (ufunc)

Dask supports NumPy universal functions (ufuncs) through the `dask.array.ufunc` module. These functions operate element-wise on arrays.

### Implementation and Data Flow
When a ufunc is called on a Dask Array, it is wrapped such that it calls `Array._elemwise`. This internal method dispatches the operation to `dask.array.core.elemwise`, which uses `blockwise` to apply the NumPy ufunc to every chunk in parallel.

```mermaid
sequenceDiagram
    participant User
    participant UFunc as da.log
    participant ArrayObj as dask.array.Array
    participant Elem as dask.array.core.elemwise
    participant BW as dask.array.core.blockwise

    User->>UFunc: call(dask_array)
    UFunc->>ArrayObj: _elemwise(np.log, ...)
    ArrayObj->>Elem: elemwise(np.log, ...)
    Elem->>BW: blockwise(np.log, ...)
    BW-->>User: Return new Dask Array
```

### Supported Ufuncs
Dask implements a vast majority of NumPy's ufuncs, including:
*   **Math**: `add`, `subtract`, `multiply`, `divide`, `log`, `exp`, `sqrt` [dask/array/ufunc.py:176-203]().
*   **Trigonometric**: `sin`, `cos`, `tan`, `arcsin` [dask/array/ufunc.py:205-221]().
*   **Comparison**: `greater`, `less`, `equal`, `not_equal` [dask/array/ufunc.py:223-237]().

Sources: [dask/array/ufunc.py:16-119](), [dask/array/ufunc.py:176-237]()

## Generalized Ufuncs (gufunc)

Generalized ufuncs (`gufuncs`) operate on "core dimensions" rather than just single elements. A common example is matrix multiplication (`(m,n),(n,p)->(m,p)`).

### `apply_gufunc`
The `apply_gufunc` function provides a way to apply functions that consume or produce core dimensions to Dask Arrays. It handles:
1.  **Signature Parsing**: Validates signatures like `(i)->()` [dask/array/gufunc.py:31-59]().
2.  **Dimension Alignment**: Ensures that core dimensions are not chunked (or rechunks them if `allow_rechunk=True`) [dask/array/gufunc.py:172-185]().
3.  **Loop Dimensions**: Automatically handles broadcasting of non-core (loop) dimensions across chunks [dask/array/gufunc.py:189-197]().

Sources: [dask/array/gufunc.py:31-185](), [dask/array/tests/test_gufunc.py:120-130]()

## Einstein Summation (`einsum`)

Dask Array provides an implementation of `einsum` for multi-dimensional linear algebra. It uses the `einsum` notation to specify complex contractions and summations.

Usage:
```python
import dask.array as da
result = da.einsum('ij,jk->ik', a, b)
```

The implementation dispatches to the optimized `einsum` functions of the underlying chunk library (like NumPy or CuPy).

Sources: [dask/array/routines.py:32](), [dask/array/einsumfuncs.py]()

## NumPy Compatibility via `__array_function__`

Dask Array implements the `__array_function__` protocol (NEP-18), allowing it to be passed directly into NumPy functions.

### How Dispatch Works
When a NumPy function (e.g., `np.concatenate([da1, da2])`) is called with Dask Arrays, NumPy delegates the execution to `dask.array.core.Array.__array_function__`. Dask then looks up its own implementation of that function and returns a Dask Array instead of a NumPy array.

```mermaid
flowchart LR
    subgraph "NumPy Space"
        np_call["np.sum(dask_array)"]
    end

    subgraph "Dask Dispatch"
        proto["Array.__array_function__"]
        lookup["Lookup 'sum' in dask.array"]
        da_impl["dask.array.reductions.sum"]
    end

    np_call --> proto
    proto --> lookup
    lookup --> da_impl
    da_impl -->|"Returns"| result["Dask Array"]
```

### Supported Protocols
*   **`__array_function__`**: Handles high-level NumPy functions [dask/array/tests/test_array_function.py:43-51]().
*   **`__array_ufunc__`**: Handles element-wise operations like `+`, `-`, and `np.log`.
*   **Type Precedence**: Dask Array respects type precedence, ensuring that if a Dask Array is mixed with a higher-priority type (like a sparse array), the correct dispatch occurs [dask/array/tests/test_array_function.py:223-230]().

Sources: [dask/array/tests/test_array_function.py:15-41](), [dask/array/tests/test_array_function.py:223-230]()

## Sparse and Custom Backends

Dask Array is backend-agnostic and can wrap any array-like object that follows the NumPy protocol, including `sparse.COO` or `cupy.ndarray`.

### Sparse Integration
When Dask Array wraps `sparse.COO` objects:
1.  Metadata (`_meta`) is stored as a zero-sized sparse array to track types and dtypes [dask/array/tests/test_sparse.py:113-132]().
2.  Operations like `transpose` or `sum` are performed by calling the corresponding method on the sparse chunk [dask/array/tests/test_sparse.py:21-75]().

Sources: [dask/array/tests/test_sparse.py:21-75](), [dask/array/tests/test_sparse.py:113-132]()

---

# Page: Reductions and Statistical Operations

# Reductions and Statistical Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dask/array/backends.py](dask/array/backends.py)
- [dask/array/chunk.py](dask/array/chunk.py)
- [dask/array/cupy_entry_point.py](dask/array/cupy_entry_point.py)
- [dask/array/dispatch.py](dask/array/dispatch.py)
- [dask/array/fft.py](dask/array/fft.py)
- [dask/array/numpy_compat.py](dask/array/numpy_compat.py)
- [dask/array/percentile.py](dask/array/percentile.py)
- [dask/array/reductions.py](dask/array/reductions.py)
- [dask/array/routines.py](dask/array/routines.py)
- [dask/array/stats.py](dask/array/stats.py)
- [dask/array/tests/test_array_function.py](dask/array/tests/test_array_function.py)
- [dask/array/tests/test_fft.py](dask/array/tests/test_fft.py)
- [dask/array/tests/test_percentiles.py](dask/array/tests/test_percentiles.py)
- [dask/array/tests/test_reductions.py](dask/array/tests/test_reductions.py)
- [dask/array/tests/test_routines.py](dask/array/tests/test_routines.py)
- [dask/array/tests/test_sparse.py](dask/array/tests/test_sparse.py)
- [dask/array/tests/test_stats.py](dask/array/tests/test_stats.py)
- [dask/cache.py](dask/cache.py)
- [dask/distributed.py](dask/distributed.py)
- [dask/ml.py](dask/ml.py)
- [docs/source/array-api.rst](docs/source/array-api.rst)

</details>



## Purpose and Scope

This document describes Dask Array's reduction and statistical operations system. Reductions are operations that compute aggregate values by combining data across one or more array axes (e.g., `sum`, `mean`, `std`). Statistical operations include reductions as well as cumulative operations (e.g., `cumsum`) and specialized functions (e.g., `topk`, `histogram`).

The reduction framework provides a generic pattern for implementing distributed reductions efficiently using a chunk-combine-aggregate approach. This enables parallel computation while maintaining correctness for various aggregation types.

For array creation and initialization, see [3.2.2](). For array operations and routines, see [3.2.4]().

## Reduction Framework Architecture

The core of Dask Array's reduction system is built around a generic `reduction` function that orchestrates distributed computation using a tree-based aggregation pattern.

### Natural Language to Code Entity Space: Reduction Orchestration
Title: Reduction System Mapping
```mermaid
graph TB
    subgraph "User API (Natural Language Space)"
        SUM["sum()"]
        MEAN["mean()"]
        STD["std()"]
        VAR["var()"]
        MIN["min()"]
        MAX["max()"]
        PROD["prod()"]
    end
    
    subgraph "Dask Core (Code Entity Space)"
        REDUCTION["dask.array.reductions.reduction<br/>Core orchestration"]
        TREE_REDUCE["dask.array._reductions_generic._tree_reduce<br/>Build reduction tree"]
    end
    
    subgraph "Computation Logic (Code Entity Space)"
        CHUNK["dask.array.reductions.mean_chunk<br/>dask.array.reductions.moment_chunk"]
        COMBINE["dask.array.reductions.mean_combine<br/>dask.array.reductions.moment_combine"]
        AGG["dask.array.reductions.mean_agg<br/>dask.array.reductions.moment_agg"]
    end
    
    subgraph "Graph Execution (Code Entity Space)"
        HLG["dask.highlevelgraph.HighLevelGraph"]
        BLOCKWISE["dask.array.core.blockwise<br/>Parallel primitives"]
    end
    
    SUM --> REDUCTION
    MEAN --> REDUCTION
    STD --> REDUCTION
    VAR --> REDUCTION
    MIN --> REDUCTION
    MAX --> REDUCTION
    PROD --> REDUCTION
    
    REDUCTION --> TREE_REDUCE
    REDUCTION --> CHUNK
    REDUCTION --> COMBINE
    REDUCTION --> AGG
    
    TREE_REDUCE --> HLG
    CHUNK --> BLOCKWISE
    COMBINE --> BLOCKWISE
    AGG --> BLOCKWISE
```
Sources: [dask/array/reductions.py:1-81](), [dask/array/reductions.py:102-115](), [dask/array/reductions.py:47-51]()

### The Reduction Function

The `reduction` function is the core abstraction that handles the complexity of distributed reductions. It is imported from either `dask.array._reductions_generic` or `dask.array._array_expr` depending on whether query planning is enabled [dask/array/reductions.py:47-51]().

Title: reduction() Execution Flow
```mermaid
graph LR
    subgraph "reduction() Parameters"
        X["x: Array<br/>Input array"]
        CHUNK_F["chunk: callable<br/>Per-chunk operation"]
        AGG_F["aggregate: callable<br/>Final aggregation"]
        COMBINE_F["combine: callable<br/>Tree combine (optional)"]
        AXIS["axis: int | tuple<br/>Reduction axes"]
        KEEPDIMS["keepdims: bool<br/>Preserve dimensions"]
        DTYPE["dtype<br/>Output type"]
        SPLIT_EVERY["split_every: int<br/>Tree branching factor"]
    end
    
    subgraph "Execution Flow"
        APPLY_CHUNK["Apply chunk() to<br/>each input block"]
        BUILD_TREE["Build reduction tree<br/>using split_every"]
        APPLY_COMBINE["Apply combine() at<br/>intermediate levels"]
        APPLY_AGG["Apply aggregate() at<br/>root level"]
    end
    
    X --> APPLY_CHUNK
    CHUNK_F --> APPLY_CHUNK
    AXIS --> APPLY_CHUNK
    
    APPLY_CHUNK --> BUILD_TREE
    SPLIT_EVERY --> BUILD_TREE
    
    BUILD_TREE --> APPLY_COMBINE
    COMBINE_F --> APPLY_COMBINE
    
    APPLY_COMBINE --> APPLY_AGG
    AGG_F --> APPLY_AGG
    KEEPDIMS --> APPLY_AGG
    DTYPE --> APPLY_AGG
```
Sources: [dask/array/reductions.py:68-81](), [dask/array/reductions.py:102-115]()

## Basic Reductions

Basic reductions are operations that reduce arrays to scalars or lower-dimensional arrays using simple aggregation functions.

### Sum and Product

The `sum` and `prod` functions reduce arrays by addition and multiplication respectively. Both use the same chunk function for the initial reduction and the tree combination [dask/array/reductions.py:68-99]().

| Function | Chunk Function | Aggregate Function | Identity | Handles NaN |
|----------|---------------|-------------------|----------|-------------|
| `sum` | `chunk.sum` | `chunk.sum` | 0 | No |
| `prod` | `chunk.prod` | `chunk.prod` | 1 | No |
| `nansum` | `chunk.nansum` | `chunk.sum` | 0 | Yes |
| `nanprod` | `chunk.nanprod` | `chunk.prod` | 1 | Yes |

```python
# Implementation of sum in dask/array/reductions.py
@derived_from(np)
def sum(a, axis=None, dtype=None, keepdims=False, split_every=None, out=None):
    if dtype is None:
        dtype = getattr(np.zeros(1, dtype=a.dtype).sum(), "dtype", object)
    result = reduction(
        a,
        chunk.sum,
        chunk.sum,
        axis=axis,
        keepdims=keepdims,
        dtype=dtype,
        split_every=split_every,
        out=out,
    )
    return result
```
Sources: [dask/array/reductions.py:68-81](), [dask/array/reductions.py:178-194]()

### Min and Max

Min and max reductions require special handling for empty chunks to avoid introducing spurious values [dask/array/reductions.py:118-124]().

Title: Min/Max Empty Handling
```mermaid
graph TB
    subgraph "Min/Max Pattern"
        INPUT["Input chunks"]
        CHUNK_MIN["chunk_min()<br/>Skip empty chunks"]
        COMBINE["chunk.min/max<br/>Combine results"]
        OUTPUT["Final result"]
    end
    
    INPUT --> CHUNK_MIN
    CHUNK_MIN --> |"size > 0"| COMBINE
    CHUNK_MIN --> |"size == 0"| EMPTY["Return empty array"]
    COMBINE --> OUTPUT
    EMPTY -.-> OUTPUT
```
Sources: [dask/array/reductions.py:102-115](), [dask/array/reductions.py:118-124]()

### Boolean Reductions

The `any` and `all` functions check for boolean conditions across arrays using the `chunk.any` and `chunk.all` primitives [dask/array/reductions.py:150-175]().

## Statistical Operations

### Mean Calculation

Mean is computed using a chunk-combine-aggregate pattern that tracks both the sum and count separately to handle distributed computation correctly [dask/array/reductions.py:332-402]().

Title: Mean Computation Logic
```mermaid
graph TB
    subgraph "Chunk Phase"
        C1["Chunk 1<br/>sum=50, n=10"]
        C2["Chunk 2<br/>sum=30, n=5"]
        C3["Chunk 3<br/>sum=20, n=4"]
    end
    
    subgraph "Combine Phase"
        COMB1["Combine<br/>sum=80, n=15"]
        COMB2["Combine<br/>sum=20, n=4"]
    end
    
    subgraph "Aggregate Phase"
        AGG["Aggregate<br/>sum=100, n=19<br/>mean=5.26"]
    end
    
    C1 --> COMB1
    C2 --> COMB1
    C3 --> COMB2
    
    COMB1 --> AGG
    COMB2 --> AGG
```
Sources: [dask/array/reductions.py:332-380]()

### Variance and Standard Deviation

Variance and standard deviation use the `moment` computation framework, which tracks multiple statistical moments simultaneously using Welford's online algorithm [dask/array/reductions.py:425-548]().

Title: Variance/Std Logic Mapping
```mermaid
graph LR
    subgraph "Moment Logic (Natural Language)"
        INPUT["Input array"]
        MOMENT_CHUNK["Compute sum, n, M2"]
        MOMENT_COMBINE["Combine moments"]
        MOMENT_AGG["Final calculation"]
        OUTPUT["Variance/Std"]
    end
    
    subgraph "Code Entities (Code Space)"
        D_M_C["dask.array.reductions.moment_chunk"]
        D_M_CO["dask.array.reductions.moment_combine"]
        D_M_A["dask.array.reductions.moment_agg"]
        D_VAR["dask.array.reductions.var"]
    end
    
    INPUT --> D_M_C
    D_M_C --> D_M_CO
    D_M_CO --> D_M_A
    D_M_A --> D_VAR
    D_VAR --> OUTPUT
```
Sources: [dask/array/reductions.py:425-548](), [dask/array/reductions.py:550-677]()

## Cumulative Operations

Cumulative operations (cumsum, cumprod, nancumsum, nancumprod) compute running aggregates along an axis. Unlike reductions, they preserve the array shape [dask/array/reductions.py:729-904]().

Title: Cumulative Reduction Methods
```mermaid
graph TB
    subgraph "Cumulative Operation Methods"
        SEQUENTIAL["method='sequential'<br/>Process each block<br/>with prior total"]
        BLELLOCH["method='blelloch'<br/>Work-efficient parallel<br/>tree-based algorithm"]
    end
    
    subgraph "Sequential Method"
        B1["Block 1<br/>cumsum"]
        B2["Block 2<br/>offset + cumsum"]
        B3["Block 3<br/>offset + cumsum"]
        
        B1 --> |"last value"| B2
        B2 --> |"last value"| B3
    end
    
    subgraph "Blelloch Method"
        UP["Upsweep<br/>Compute block sums"]
        TREE["Tree reduction<br/>Cumulative sums"]
        DOWN["Downsweep<br/>Apply offsets"]
        
        UP --> TREE
        TREE --> DOWN
    end
```
Sources: [dask/array/reductions.py:214-237](), [dask/array/reductions.py:729-904]()

## Specialized Reductions

### Top-K Operations

The `topk` and `argtopk` functions extract the k largest (or smallest) elements from an array along an axis [dask/array/reductions.py:907-1040]().

Title: topk() Implementation
```mermaid
graph LR
    subgraph "topk() Implementation"
        INPUT["Input array"]
        PARTITION["np.partition()<br/>Per-chunk top-k"]
        COMBINE["Combine top-k<br/>from each chunk"]
        SORT["np.sort()<br/>Final sorting"]
        OUTPUT["Top k elements"]
    end
    
    INPUT --> PARTITION
    PARTITION --> COMBINE
    COMBINE --> SORT
    SORT --> OUTPUT
```
Sources: [dask/array/chunk.py:173-189](), [dask/array/chunk.py:191-207]()

### Histogram Functions

Histogram operations bin data and count frequencies. The implementation handles both 1D and multidimensional histograms (`histogram`, `histogram2d`, `histogramdd`) [dask/array/routines.py:697-943]().

Title: Histogram Computation
```mermaid
graph TB
    subgraph "Histogram Computation"
        INPUT["Input data"]
        CHUNK_HIST["Per-chunk histogram<br/>with shared bins"]
        COMBINE["Sum histograms<br/>across chunks"]
        OUTPUT["Final histogram"]
    end
    
    subgraph "Bin Determination"
        AUTO_BINS["Automatic binning<br/>(sample data)"]
        MANUAL_BINS["Manual bins<br/>(user-provided)"]
    end
    
    AUTO_BINS --> CHUNK_HIST
    MANUAL_BINS --> CHUNK_HIST
    INPUT --> CHUNK_HIST
    CHUNK_HIST --> COMBINE
    COMBINE --> OUTPUT
```
Sources: [dask/array/routines.py:720-740](), [dask/array/routines.py:760-780]()

## Implementation Details

### Key Files and Components

| File | Key Components | Description |
|------|---------------|-------------|
| [dask/array/reductions.py]() | `reduction`, `sum`, `mean`, `var`, `std`, `moment` | Main reduction implementations. |
| [dask/array/chunk.py]() | `sum`, `mean`, `topk`, `argtopk` | Per-chunk NumPy wrappers ensuring `keepdims` support [dask/array/chunk.py:16-47](). |
| [dask/array/percentile.py]() | `percentile`, `quantile` | Approximate percentile algorithms [dask/array/percentile.py:70-204](). |
| [dask/array/routines.py]() | `histogram`, `atleast_nd` | Statistical routines and shape utilities [dask/array/routines.py:71-127](). |
| [dask/array/dispatch.py]() | `numel_lookup`, `divide_lookup` | Dispatch mechanism for different backend arrays (NumPy, CuPy, Sparse) [dask/array/reductions.py:28-28](). |

### Split-Every Parameter

The `split_every` parameter controls the branching factor of the reduction tree. It determines how many intermediate results are combined at each level of the tree-reduction [dask/array/reductions.py:68-81]().

Sources: [dask/array/reductions.py:1-1250](), [dask/array/chunk.py:1-249](), [dask/array/routines.py:1-3000](), [dask/array/percentile.py:1-250]()

---

# Page: Sparse Arrays and Extensions

# Sparse Arrays and Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dask/array/chunk_types.py](dask/array/chunk_types.py)
- [dask/array/ma.py](dask/array/ma.py)
- [dask/array/numpy_compat.py](dask/array/numpy_compat.py)
- [dask/array/routines.py](dask/array/routines.py)
- [dask/array/tests/test_array_function.py](dask/array/tests/test_array_function.py)
- [dask/array/tests/test_cupy_core.py](dask/array/tests/test_cupy_core.py)
- [dask/array/tests/test_cupy_creation.py](dask/array/tests/test_cupy_creation.py)
- [dask/array/tests/test_cupy_linalg.py](dask/array/tests/test_cupy_linalg.py)
- [dask/array/tests/test_cupy_overlap.py](dask/array/tests/test_cupy_overlap.py)
- [dask/array/tests/test_cupy_percentile.py](dask/array/tests/test_cupy_percentile.py)
- [dask/array/tests/test_cupy_routines.py](dask/array/tests/test_cupy_routines.py)
- [dask/array/tests/test_dispatch.py](dask/array/tests/test_dispatch.py)
- [dask/array/tests/test_masked.py](dask/array/tests/test_masked.py)
- [dask/array/tests/test_routines.py](dask/array/tests/test_routines.py)
- [dask/array/tests/test_sparse.py](dask/array/tests/test_sparse.py)
- [docs/source/array-api.rst](docs/source/array-api.rst)

</details>



**Purpose**: This document explains Dask Array's support for sparse arrays and extension array types through the `__array_function__` protocol. It covers integration with the `sparse` library (particularly `sparse.COO`), type precedence mechanisms, and interoperability with alternative backends like CuPy and custom array types.

For core array concepts and metadata propagation, see [Array Core Concepts](#3.2.1). For array creation and backend dispatch basics, see [Array Creation and Initialization](#3.2.2).

## Overview

Dask Array extends beyond standard NumPy arrays to support alternative array implementations through two main mechanisms:

1. **Sparse Array Integration**: Native support for `sparse.COO` sparse arrays from the `sparse` library.
2. **`__array_function__` Protocol**: NumPy's extension mechanism for custom array types, enabling interoperability with CuPy, custom wrappers, and other NumPy-compatible libraries.

These extension mechanisms allow Dask to operate on specialized array types while preserving their semantics and storage characteristics throughout the computation graph.

Sources: [dask/array/tests/test_sparse.py:1-192](), [dask/array/tests/test_array_function.py:1-266]()

## Sparse Array Integration

### Sparse Array Support Architecture

```mermaid
graph TB
    subgraph "User Operations"
        DenseArray["Dask Array<br/>(dense)"]
        SparseArray["Dask Array<br/>(sparse.COO)"]
        Operations["Operations<br/>arithmetic, slicing,<br/>reductions, rechunking"]
    end
    
    subgraph "Conversion Layer"
        MapBlocks["map_blocks()<br/>sparse.COO.from_numpy"]
        FromArray["from_array()<br/>sparse.COO object"]
        FromDelayed["from_delayed()<br/>meta=sparse.COO"]
    end
    
    subgraph "Metadata System"
        MetaAttr["_meta attribute<br/>sparse.COO instance"]
        MetaFromArray["meta_from_array()<br/>sparse type handling"]
        MetaPropagation["Metadata Propagation<br/>through operations"]
    end
    
    subgraph "Operation Dispatch"
        BlockwisePrim["blockwise primitive<br/>preserves sparsity"]
        Reductions["Reduction functions<br/>sum, mean, var, etc."]
        ArrayFunc["__array_function__<br/>protocol dispatch"]
    end
    
    DenseArray --> MapBlocks
    MapBlocks --> SparseArray
    FromArray --> SparseArray
    FromDelayed --> SparseArray
    
    SparseArray --> MetaAttr
    MetaAttr --> MetaPropagation
    MetaFromArray --> MetaAttr
    
    SparseArray --> Operations
    Operations --> BlockwisePrim
    Operations --> Reductions
    BlockwisePrim --> ArrayFunc
    Reductions --> ArrayFunc
    
    ArrayFunc --> MetaPropagation
```

Sources: [dask/array/tests/test_sparse.py:79-94](), [dask/array/tests/test_sparse.py:147-171]()

### Creating Sparse Dask Arrays

Dask supports three primary methods for creating sparse arrays:

#### Method 1: Converting Existing Arrays with `map_blocks`

The most common approach uses `map_blocks` to convert dense blocks to sparse:

```python
# Convert dense array to sparse by applying sparse.COO to each block
x = da.random.random((100, 100), chunks=(50, 50))
x[x < 0.9] = 0  # Make mostly sparse
y = x.map_blocks(sparse.COO.from_numpy)
```

This approach is demonstrated in `test_basic` in [dask/array/tests/test_sparse.py:79-84]().

#### Method 2: Using `from_array`

When you already have a sparse array object:

```python
x = sparse.COO.from_numpy(np.eye(10))
d = da.from_array(x, chunks=(5, 5))
# d._meta is automatically a sparse.COO instance
```

The `from_array` function automatically detects and preserves the sparse type, as tested in [dask/array/tests/test_sparse.py:157-164]().

#### Method 3: Using `from_delayed` with Meta

For lazy construction from delayed objects:

```python
def f():
    return sparse.COO.from_numpy(np.eye(3))

d = dask.delayed(f)()
x = da.from_delayed(d, shape=(3, 3), meta=sparse.COO.from_numpy(np.eye(1)))
```

The `meta` parameter must be provided to establish the sparse type, as shown in [dask/array/tests/test_sparse.py:147-155]().

Sources: [dask/array/tests/test_sparse.py:147-171]()

### Metadata Propagation

The `_meta` attribute is critical for preserving sparse types through operations. Dask ensures that the chunk type remains consistent across transformations.

| Operation Type | Metadata Behavior | Test Reference |
|---------------|-------------------|----------------|
| Arithmetic (`y + 1`) | Preserves `sparse.COO` | [dask/array/tests/test_sparse.py:120]() |
| Reductions (`y.sum(axis=0)`) | Returns `sparse.COO` | [dask/array/tests/test_sparse.py:121]() |
| Statistical (`y.var(axis=0)`) | Returns `sparse.COO` | [dask/array/tests/test_sparse.py:122]() |
| Slicing (`y[:5, ::2]`) | Preserves `sparse.COO` | [dask/array/tests/test_sparse.py:123]() |
| Rechunking (`y.rechunk((2, 2))`) | Preserves `sparse.COO` | [dask/array/tests/test_sparse.py:124]() |
| Mixed ops (`y - z`) | Preserves `sparse.COO` | [dask/array/tests/test_sparse.py:125]() |
| Concatenate (`np.concatenate([y, y])`) | Returns `sparse.COO` | [dask/array/tests/test_sparse.py:127]() |
| Stack (`np.stack([y, y])`) | Returns `sparse.COO` | [dask/array/tests/test_sparse.py:129]() |

The metadata system ensures type consistency throughout the computation graph. The `meta_from_array` utility specifically handles sparse types as tested in [dask/array/tests/test_sparse.py:173-177]().

Sources: [dask/array/tests/test_sparse.py:113-132](), [dask/array/tests/test_sparse.py:173-177]()

### Supported Operations on Sparse Arrays

#### Arithmetic and Element-wise Operations

```mermaid
graph LR
    SparseInput["sparse.COO<br/>Dask Array"]
    
    subgraph "Element-wise"
        Arithmetic["2 * x, x / 2, x + x"]
        Comparison["x > 0.5"]
        Unary["abs(x), x**2"]
        UFuncs["da.expm1(x)"]
    end
    
    subgraph "Array Manipulation"
        Indexing["x[0], x[:, 1]<br/>x[:1, None, 1:3]"]
        Transpose["x.T<br/>da.transpose(x)"]
        Reshape["x.reshape(...)"]
    end
    
    subgraph "Reductions"
        BasicRed["sum(), mean()<br/>std(), var()"]
        NanRed["nanmean(), nanmax()<br/>nanmin(), nansum()"]
        AxisRed["sum(axis=0)<br/>mean(axis=1)"]
    end
    
    SparseInput --> Arithmetic
    SparseInput --> Comparison
    SparseInput --> Unary
    SparseInput --> UFuncs
    SparseInput --> Indexing
    SparseInput --> Transpose
    SparseInput --> Reshape
    SparseInput --> BasicRed
    SparseInput --> NanRed
    SparseInput --> AxisRed
```

The test suite in [dask/array/tests/test_sparse.py:21-75]() defines a comprehensive list of supported operations, including:

- **Arithmetic**: `2 * x`, `x / 2`, `x**2`, `x + x`, `x * x`.
- **Indexing**: `x[0]`, `x[:, 1]`, `x[:1, None, 1:3]`.
- **Transpose**: `x.T`, `da.transpose(x, (1, 2, 0))`.
- **Reductions**: `nanmean`, `nanmax`, `nanmin`, `nanprod`, `nanstd`, `nanvar`, `nansum`, `sum`, `mean`, `std`, `var`.
- **Linear Algebra**: `x.dot(array)`, `da.tensordot(x, y, axes=...)`.
- **Utilities**: `astype`, `map_blocks`, `map_overlap`, `round`, `abs`, `rechunk`.
- **Creation**: `np.zeros_like(x)`, `np.ones_like(x)`, `np.full_like(x, fill_value=2)`.

Sources: [dask/array/tests/test_sparse.py:21-94](), [dask/array/tests/test_sparse.py:96-111]()

#### Linear Algebra Operations

Sparse arrays support tensor operations with special handling:

```python
# Dot product
result = x.dot(np.arange(x.shape[-1]))

# Tensor dot with multiple axes
result = da.tensordot(x, y, axes=(2, 0))
result = da.tensordot(x, y, axes=((1, 2), (1, 0)))
```

The `tensordot` operation preserves sparsity when both inputs are sparse, as demonstrated in [dask/array/tests/test_sparse.py:96-111]().

Sources: [dask/array/tests/test_sparse.py:54-56](), [dask/array/tests/test_sparse.py:96-111]()

#### Special Reductions: numel and nannumel

Sparse arrays require special handling for counting elements:

```python
from dask.array.reductions import numel, nannumel

# Count total elements (handles sparse fill values)
total = numel(sparse_array, axis=None, keepdims=False)

# Count non-NaN elements (sparse-aware)
non_nan = nannumel(sparse_array, axis=0, keepdims=True)
```

These functions are tested across various axis configurations and keepdims settings in [dask/array/tests/test_sparse.py:179-192]().

Sources: [dask/array/tests/test_sparse.py:179-192]()

## Masked Arrays and Sparsity

Dask provides a `da.ma` module for masked arrays, which often interact with sparse workflows. Masked arrays are registered as valid chunk types via `register_chunk_type(np.ma.MaskedArray)` [dask/array/chunk_types.py:6]().

Operations on masked arrays like `da.ma.masked_equal` [dask/array/ma.py:51-56]() or `da.ma.masked_where` [dask/array/ma.py:77-90]() use `blockwise` or `map_blocks` to preserve the masking logic across partitions. Mixed operations between dense and masked arrays result in masked output types [dask/array/tests/test_masked.py:159-170]().

Sources: [dask/array/ma.py:1-229](), [dask/array/tests/test_masked.py:1-250]()

## The `__array_function__` Protocol

### Protocol Overview

The `__array_function__` protocol (NEP 18) allows custom array types to override NumPy function behavior. When a NumPy function is called with a Dask array or other custom array type, NumPy delegates to the type's `__array_function__` implementation.

```mermaid
graph TB
    subgraph "Function Call"
        NPFunc["np.concatenate([x, y])"]
        NPMean["np.mean(x)"]
        NPDot["np.dot(x, y)"]
    end
    
    subgraph "Dispatch Mechanism"
        ArrayFunc["__array_function__<br/>protocol check"]
        TypeCheck["Type precedence<br/>evaluation"]
        Delegate["Delegate to<br/>appropriate implementation"]
    end
    
    subgraph "Implementations"
        DaskImpl["Dask Array<br/>implementation"]
        SparseImpl["sparse.COO<br/>implementation"]
        CuPyImpl["CuPy<br/>implementation"]
        CustomImpl["Custom type<br/>implementation"]
        FallbackNumPy["Fallback to<br/>NumPy (with warning)"]
    end
    
    NPFunc --> ArrayFunc
    NPMean --> ArrayFunc
    NPDot --> ArrayFunc
    
    ArrayFunc --> TypeCheck
    TypeCheck --> Delegate
    
    Delegate --> DaskImpl
    Delegate --> SparseImpl
    Delegate --> CuPyImpl
    Delegate --> CustomImpl
    Delegate --> FallbackNumPy
```

Sources: [dask/array/tests/test_array_function.py:15-51]()

### Dask Array Protocol Implementation

Dask implements `__array_function__` to support a wide range of NumPy functions. This allows users to pass Dask arrays directly to NumPy routines:

| Function Category | Examples | Test Reference |
|------------------|----------|----------------|
| Array creation | `append`, `block` | [dask/array/tests/test_array_function.py:18-28]() |
| Concatenation | `concatenate`, `hstack`, `vstack`, `dstack`, `stack` | [dask/array/tests/test_array_function.py:19-31]() |
| Linear algebra | `dot`, `matmul`, `linalg.norm` | [dask/array/tests/test_array_function.py:21-32]() |
| Statistics | `mean`, `var`, `sum`, `cov` | [dask/array/tests/test_array_function.py:20-30]() |
| Manipulation | `flip`, `transpose`, `round`, `insert`, `delete`, `select` | [dask/array/tests/test_array_function.py:23-40]() |
| Reductions | `min`, `amin`, `max` | [dask/array/tests/test_array_function.py:33-34]() |
| FFT | `fft.fft`, `fft.fft2` | [dask/array/tests/test_array_function.py:71-81]() |

Sources: [dask/array/tests/test_array_function.py:15-81]()

### Not Implemented Functions

For functions Dask hasn't implemented, a `FutureWarning` is issued and the function falls back to NumPy (potentially triggering computation or raising errors if the array cannot be converted):

```python
# Functions that trigger warnings
np.min_scalar_type(dask_array)  # Warns: not implemented by Dask
np.linalg.det(dask_array)       # Warns: not implemented by Dask
np.sort(dask_array)             # Warns: not implemented by Dask
```

This behavior is tested in [dask/array/tests/test_array_function.py:83-99]() and [dask/array/tests/test_array_function.py:187-194]().

Sources: [dask/array/tests/test_array_function.py:83-99](), [dask/array/tests/test_array_function.py:187-194]()

### Type Precedence and Interoperability

Dask manages a registry of "handled" chunk types. By default, this includes `numpy.ndarray`, `numpy.ma.MaskedArray`, `cupy.ndarray`, and `sparse.SparseArray` [dask/array/chunk_types.py:6-37]().

#### Type Precedence Hierarchy
Dask follows NEP 13/18 type casting hierarchies. Dask defers to types that wrap it (upcast types) and expects types it wraps (downcast types) to defer to Dask.

```mermaid
graph LR
    subgraph "Type Precedence"
        Upcast["WrappedArray<br/>(Wraps Dask)"]
        DaskArray["Dask Array"]
        Downcast["EncapsulateNDArray<br/>(Registered Chunk Type)"]
    end
    
    Upcast -- "Highest" --> DaskArray
    DaskArray -- "Medium" --> Downcast
    
    subgraph "Binary Operations"
        BinOp["np.matmul(x, y)"]
    end
    
    BinOp --> ResultType["Returns highest<br/>precedence type"]
```

If a type is registered via `register_chunk_type` [dask/array/chunk_types.py:9](), Dask treats it as a valid internal chunk type and does not defer to it in arithmetic operations. If a type is unknown and below Dask in the hierarchy, a `TypeError` is raised as both types return `NotImplemented` [dask/array/chunk_types.py:87-94]().

Sources: [dask/array/chunk_types.py:1-158](), [dask/array/tests/test_array_function.py:197-229]()

## Interoperability with GPU Arrays (CuPy)

Dask Array supports GPU-backed chunks via CuPy. This is achieved by registering `cupy.ndarray` as a valid chunk type [dask/array/chunk_types.py:112]() and using `asarray=False` during creation:

```python
import cupy
import dask.array as da

# Create CuPy array on GPU
c = cupy.random.default_rng().random((100, 100))

# Wrap in Dask without moving to CPU
dc = da.from_array(c, chunks=(50, 50), asarray=False)

# Operations maintain GPU residence
result = dc.sum(axis=0)
assert type(result._meta) is cupy.ndarray
```

Dask also supports GPU-specific reductions like `da.percentile` for CuPy [dask/array/tests/test_cupy_percentile.py:18-35]() and linear algebra routines like `da.linalg.svd` [dask/array/tests/test_array_function.py:132-145]().

Sources: [dask/array/tests/test_cupy_core.py:128-146](), [dask/array/tests/test_cupy_percentile.py:1-85](), [dask/array/chunk_types.py:109-114]()

## Implementation Details

### Valid Chunk Types
The system maintains `_HANDLED_CHUNK_TYPES` [dask/array/chunk_types.py:6](). Functions like `is_valid_chunk_type(type)` [dask/array/chunk_types.py:145]() and `is_valid_array_chunk(array)` [dask/array/chunk_types.py:155]() are used to validate if an object can be stored inside a Dask Array partition.

### Backend Dispatch
Dask Array uses a dispatch mechanism for backend-specific logic. For example, `register_cupy()` [dask/array/tests/test_cupy_percentile.py:15]() configures Dask to use CuPy-specific implementations for certain routines.

### HTML Representation for Sparse Arrays
Sparse Dask arrays provide specialized HTML representations in Jupyter. This is important because sparse arrays do not have a fixed byte size in the same way dense arrays do, so the "Bytes" field is often omitted or replaced with sparsity metrics [dask/array/tests/test_sparse.py:134-145]().

Sources: [dask/array/chunk_types.py:1-158](), [dask/array/tests/test_sparse.py:134-145](), [dask/array/ma.py:1-229]()

---

# Page: Rechunking and Optimization

# Rechunking and Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dask/array/_array_expr/__init__.py](dask/array/_array_expr/__init__.py)
- [dask/array/_array_expr/_blockwise.py](dask/array/_array_expr/_blockwise.py)
- [dask/array/_array_expr/_collection.py](dask/array/_array_expr/_collection.py)
- [dask/array/_array_expr/_creation.py](dask/array/_array_expr/_creation.py)
- [dask/array/_array_expr/_expr.py](dask/array/_array_expr/_expr.py)
- [dask/array/_array_expr/_io.py](dask/array/_array_expr/_io.py)
- [dask/array/_array_expr/_map_blocks.py](dask/array/_array_expr/_map_blocks.py)
- [dask/array/_array_expr/_ufunc.py](dask/array/_array_expr/_ufunc.py)
- [dask/array/_array_expr/tests/test_collection.py](dask/array/_array_expr/tests/test_collection.py)
- [dask/array/optimization.py](dask/array/optimization.py)
- [dask/array/rechunk.py](dask/array/rechunk.py)
- [dask/array/reshape.py](dask/array/reshape.py)
- [dask/array/tests/test_optimization.py](dask/array/tests/test_optimization.py)
- [dask/array/tests/test_rechunk.py](dask/array/tests/test_rechunk.py)
- [dask/array/tests/test_reshape.py](dask/array/tests/test_reshape.py)
- [dask/layers.py](dask/layers.py)
- [dask/tests/test_layers.py](dask/tests/test_layers.py)
- [dask/tests/test_spark_compat.py](dask/tests/test_spark_compat.py)

</details>



## Purpose and Scope

This document describes Dask Array's rechunking system, which redistributes data across different chunk patterns to optimize computation and memory usage. Rechunking transforms an array from one chunking scheme to another while preserving the array's logical shape and values.

For general information about Dask Array chunking concepts, see [Array Core Concepts](#3.2.1). For information about array creation with initial chunk specifications, see [Array Creation and Initialization](#3.2.2).

## Rechunk Operation Overview

The `rechunk()` function is the primary interface for changing an array's chunk structure. It takes an existing Dask array and produces a new array with different chunk boundaries.

**Key Use Cases:**
- Preparing data for operations that require specific chunk patterns (e.g., matrix multiplication).
- Reducing memory usage by splitting large chunks.
- Improving parallelism by creating more uniform chunks.
- Consolidating small chunks to reduce task graph overhead.

```python
# Basic rechunking examples
x = da.ones((1000, 1000), chunks=(100, 100))  # 10x10 grid of chunks
y = x.rechunk((1000, 10))  # Rechunk to 1x100 grid
z = x.rechunk({0: -1, 1: 'auto'})  # Single chunk in axis 0, auto in axis 1
```

The rechunk operation accepts several formats for specifying target chunks:
- **Tuple**: Explicit chunk sizes per dimension.
- **Dict**: Specify chunks for specific axes only.
- **Integer**: Uniform chunk size.
- **Special values**: `-1` (single chunk), `'auto'` (automatic sizing), `None` (preserve current).

Sources: [dask/array/rechunk.py:270-391]()

## Rechunk Function Parameters

The `rechunk()` function provides several parameters to control the rechunking behavior:

| Parameter | Type | Description |
|-----------|------|-------------|
| `x` | Array | The Dask array to rechunk. |
| `chunks` | int, tuple, dict, or str | Target chunk specification (default: `"auto"`). |
| `threshold` | int | Graph growth factor threshold for intermediate steps. |
| `block_size_limit` | int | Maximum block size in bytes (default: config `array.chunk-size`). |
| `balance` | bool | Whether to make chunks uniformly sized (default: `False`). |
| `method` | str | Rechunking method: `'tasks'` or `'p2p'` (default: automatic). |

The `balance` parameter is particularly useful when you want evenly-sized chunks:

```python
# Without balance: leftover chunks may be small
x.rechunk(chunks=(400, -1)).chunks  # ((400, 400, 200), (1000,))

# With balance: chunks are more uniform
x.rechunk(chunks=(400, -1), balance=True).chunks  # ((500, 500), (1000,))
```

Sources: [dask/array/rechunk.py:270-391](), [dask/array/rechunk.py:617-644]()

## Rechunk Planning Algorithm

### Multi-Step Planning

Rechunking can be computationally expensive when converting between very different chunk patterns. The `plan_rechunk()` function implements a planning algorithm that may introduce intermediate rechunking steps to optimize both memory usage and task graph size.

**Planning Goals:**
1. Minimize peak memory usage during rechunking.
2. Minimize the total number of tasks in the computation graph.
3. Balance these two competing objectives.

Title: Rechunk Planning Decision Flow
```mermaid
graph TB
    subgraph "Planning_Process"
        Start["Input: old_chunks, new_chunks"]
        CheckDirect["Check if direct<br/>rechunk is feasible"]
        Estimate["estimate_graph_size()"]
        FindIntermediate["find_merge_rechunk()"]
        MultiStep["Generate intermediate steps"]
        SingleStep["Single-step rechunk"]
        End["Output: List of chunk steps"]
        
        Start --> CheckDirect
        CheckDirect -->|"Same chunks"| End
        CheckDirect -->|"Different"| Estimate
        Estimate -->|"Small graph"| SingleStep
        Estimate -->|"Large graph"| FindIntermediate
        FindIntermediate --> MultiStep
        SingleStep --> End
        MultiStep --> End
    end
```

Sources: [dask/array/rechunk.py:501-616]()

### Memory-Aware Intermediate Steps

When direct rechunking would create excessive memory pressure or graph complexity, the planner introduces intermediate chunk patterns.

Title: Multi-Step Rechunking Example
```mermaid
graph LR
    Old["Old Chunks:<br/>(2,2,...) x1000<br/>Fine-grained"] 
    Inter1["Intermediate 1:<br/>(10,10,...) x100<br/>Merged"]
    Inter2["Intermediate 2:<br/>(100,2,...)<br/>Partially split"]
    New["New Chunks:<br/>(1000,2,...)<br/>Coarse-grained"]
    
    Old -->|"merge_to_number()"| Inter1
    Inter1 -->|"divide_to_width()"| Inter2
    Inter2 -->|"Final step"| New
```

Each intermediate step either:
- **Merges** adjacent chunks via `merge_to_number()` to reduce the number of chunks (reduces graph size).
- **Splits** large chunks via `divide_to_width()` to respect memory limits.

Sources: [dask/array/rechunk.py:432-499](), [dask/array/rechunk.py:501-616]()

## Chunk Mapping and Intersection

### Old-to-New Chunk Mapping

The `old_to_new()` function computes how old chunks map to new chunks. This mapping is the foundation for constructing the rechunking task graph.

Title: Chunk Intersection Algorithm Components
```mermaid
graph TB
    subgraph "Chunk_Intersection_Logic"
        OldChunks["old_chunks = ((10,10,10), (5,5,5,5))"]
        NewChunks["new_chunks = ((15,15), (10,10))"]
        
        CumDims["cumdims_label()<br/>Cumulative breakpoints"]
        Breakpoints["_breakpoints()<br/>Merge and sort breakpoints"]
        Intersect["_intersect_1d()<br/>Compute slice intersections"]
        CrossProd["Cross product of dimensions<br/>intersect_chunks()"]
        
        OldChunks --> CumDims
        NewChunks --> CumDims
        CumDims --> Breakpoints
        Breakpoints --> Intersect
        Intersect --> CrossProd
    end
```

The intersection algorithm works in multiple stages:
1. **Cumulative dimensions** (`cumdims_label()`): Convert chunk sizes to cumulative breakpoint positions [dask/array/rechunk.py:33-43]().
2. **Breakpoint merging** (`_breakpoints()`): Combine old and new breakpoints into a sorted list [dask/array/rechunk.py:46-58]().
3. **1D intersection** (`_intersect_1d()`): For each dimension, determine which old chunks contribute to each new chunk [dask/array/rechunk.py:60-157]().
4. **Cross-product** (`intersect_chunks()`): Combine 1D intersections across all dimensions [dask/array/rechunk.py:218-241]().

Sources: [dask/array/rechunk.py:33-241]()

### Handling Unknown Chunk Sizes

When arrays have unknown chunk sizes (represented as `np.nan`), rechunking requires special handling. The `old_to_new()` function validates that dimensions with unknown sizes remain unchanged [dask/array/rechunk.py:159-216](). The algorithm treats unknown chunks as full slices `slice(0, None)` that capture all data in that dimension.

Sources: [dask/array/rechunk.py:159-216]()

## Optimization Strategies

### Graph Size Reduction with Merging

The `merge_to_number()` function reduces the number of chunks by merging adjacent chunks while minimizing the maximum chunk size [dask/array/rechunk.py:447-499]().

**Algorithm:**
1. If target number of chunks is sufficient, return original chunks.
2. For homogeneous chunks, compute balanced distribution directly.
3. For heterogeneous chunks, use a greedy heap-based approach to merge the smallest adjacent pairs.

Sources: [dask/array/rechunk.py:447-499]()

### Memory Limits with Division

The `divide_to_width()` function splits chunks that exceed a maximum width constraint, ensuring memory limits are respected [dask/array/rechunk.py:432-444]().

Sources: [dask/array/rechunk.py:432-444]()

### Chunk Balance Optimization

The `balance` parameter triggers an additional optimization pass using `_balance_chunksizes()` [dask/array/rechunk.py:617-644](). This function redistributes elements across chunks to make them more uniform in size.

Sources: [dask/array/rechunk.py:617-644]()

## Rechunking Methods

### Task-Based Rechunking

The default `'tasks'` method constructs a task graph that explicitly represents data movement between old and new chunks.

Title: Task-Based Rechunk Execution
```mermaid
graph TB
    subgraph "Task-Based_Rechunk_Execution"
        OldChunks["Old Array Chunks<br/>(source tasks)"]
        GetItem["getitem tasks<br/>Slice old chunks"]
        Concat["concatenate tasks<br/>Assemble new chunks"]
        NewChunks["New Array Chunks<br/>(result)"]
        
        OldChunks --> GetItem
        GetItem --> Concat
        Concat --> NewChunks
    end
    
    subgraph "Implementation_Entities"
        ComputeRechunk["_compute_rechunk()"]
        IntersectChunks["intersect_chunks()"]
        BuildGraph["Build task graph"]
        
        ComputeRechunk --> IntersectChunks
        IntersectChunks --> BuildGraph
    end
```

Sources: [dask/array/rechunk.py:647-732]()

### Distributed and P2P Rechunking

The `'p2p'` (peer-to-peer) method is designed for distributed execution on Dask clusters. It uses the distributed shuffle infrastructure to move data directly between workers [dask/array/rechunk.py:378-407]().

Title: Rechunking Method Selection
```mermaid
graph TD
    Start["rechunk() called"]
    CheckConfig["Check config<br/>array.rechunk.method"]
    CheckClient["Check for<br/>distributed client"]
    EstimateSize["Estimate graph size"]
    CompareThreshold["Size > threshold?"]
    UseTasks["Use 'tasks' method"]
    UseP2P["Use 'p2p' method"]
    
    Start --> CheckConfig
    CheckConfig -->|"Set in config"| UseTasks
    CheckConfig -->|"Not set"| CheckClient
    CheckClient -->|"No client"| UseTasks
    CheckClient -->|"Client active"| EstimateSize
    EstimateSize --> CompareThreshold
    CompareThreshold -->|"No"| UseTasks
    CompareThreshold -->|"Yes"| UseP2P
```

Sources: [dask/array/rechunk.py:393-407]()

## Reshape-Related Rechunking

The `reshape_rechunk()` function in `dask/array/reshape.py` handles the specialized rechunking logic required when changing an array's shape [dask/array/reshape.py:33-126](). It calculates necessary input and output chunk adjustments to ensure that reshaped blocks align with the target dimensions while respecting C-contiguous constraints via `_smooth_chunks()` [dask/array/reshape.py:140-170]().

Sources: [dask/array/reshape.py:33-170]()

## Optimization Framework Integration

Rechunking is also optimized within the broader array optimization framework in `dask/array/optimization.py`. This includes:
- **Slice Fusion**: Merging repeated slice operations (e.g., `x[5:][2:6]` into `x[7:11]`) via `_optimize_slices()` [dask/array/optimization.py:94-187]().
- **Linear Fusion**: Fusing linear task specifications to reduce graph size [dask/array/optimization.py:37-65]().

Sources: [dask/array/optimization.py:37-187]()

## Expression-Based Rechunking

In the `dask-expr` backend, rechunking is represented as a high-level `Rechunk` expression [dask/array/_array_expr/_expr.py:113-129](). This allows for logical optimization before the graph is materialized.

Sources: [dask/array/_array_expr/_expr.py:113-129]()

---

# Page: Bag

# Bag

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dask/bag/__init__.py](dask/bag/__init__.py)
- [dask/bag/core.py](dask/bag/core.py)
- [dask/bag/tests/test_bag.py](dask/bag/tests/test_bag.py)
- [dask/tests/test_utils.py](dask/tests/test_utils.py)
- [dask/utils.py](dask/utils.py)
- [docs/source/array-chunks.rst](docs/source/array-chunks.rst)
- [docs/source/array-creation.rst](docs/source/array-creation.rst)
- [docs/source/array.rst](docs/source/array.rst)
- [docs/source/bag-api.rst](docs/source/bag-api.rst)
- [docs/source/bag-creation.rst](docs/source/bag-creation.rst)
- [docs/source/bag.rst](docs/source/bag.rst)
- [docs/source/dataframe.rst](docs/source/dataframe.rst)

</details>



Dask Bag provides a parallel collection for processing unordered collections of Python objects. Unlike DataFrame (for tabular data) and Array (for numeric multi-dimensional data), Bag is designed for semi-structured or unstructured data such as log files, JSON records, text documents, or arbitrary Python objects. Bag is one of Dask's three main user-facing collections.

This page introduces the Bag collection, its use cases, and how it compares to other Dask collections. For detailed information about Bag operations and implementation, see page [Bag Core Concepts](#3.3.1).

## What is Dask Bag?

**Dask Bag Architecture Overview**

```mermaid
graph TB
    subgraph "Dask Collections Comparison"
        DF["DataFrame<br/>Structured/Tabular<br/>Pandas-like"]
        ARR["Array<br/>Numeric/Multi-dimensional<br/>NumPy-like"]
        BAG["Bag<br/>Unordered/Semi-structured<br/>Python objects"]
    end
    
    subgraph "Bag Core Components"
        BAG_CLASS["Bag class<br/>dask/bag/core.py:455"]
        ITEM_CLASS["Item class<br/>dask/bag/core.py:367"]
        PART["npartitions attribute<br/>Parallel processing"]
    end
    
    subgraph "Common Operations"
        MAP["map/filter/remove"]
        REDUCE["fold/reduction"]
        GROUP["groupby/foldby"]
        FREQ["frequencies/distinct/topk"]
    end
    
    subgraph "I/O Layer"
        READ_TEXT["read_text()<br/>dask/bag/text.py"]
        FROM_SEQ["from_sequence()<br/>dask/bag/core.py"]
        TO_TEXT["to_textfiles()<br/>dask/bag/core.py:191"]
        TO_AVRO["to_avro()<br/>dask/bag/avro.py"]
    end
    
    BAG --> BAG_CLASS
    BAG_CLASS --> ITEM_CLASS
    BAG_CLASS --> PART
    
    BAG_CLASS --> MAP
    BAG_CLASS --> REDUCE
    BAG_CLASS --> GROUP
    BAG_CLASS --> FREQ
    
    BAG_CLASS --> READ_TEXT
    BAG_CLASS --> FROM_SEQ
    BAG_CLASS --> TO_TEXT
    BAG_CLASS --> TO_AVRO
```

Dask Bag represents an unordered collection of Python objects distributed across multiple partitions. The `Bag` class in [dask/bag/core.py:455-522]() inherits from `DaskMethodsMixin` and maintains three key attributes:

- **dask**: The `HighLevelGraph` representing computations [dask/bag/core.py:476-478]().
- **name**: Unique identifier for the collection [dask/bag/core.py:480-482]().
- **npartitions**: Number of partitions for parallel processing [dask/bag/core.py:485-490]().

Sources: [dask/bag/core.py:455-522](), [dask/bag/__init__.py:1-19]()

## Use Cases for Bag

Bag is optimized for scenarios where data does not fit into structured formats:

| Use Case | Description | Example |
|----------|-------------|---------|
| **Log Processing** | Parse and analyze unstructured log files | Processing server logs, error logs, audit trails |
| **Text Analysis** | Process documents, tweets, or text data | Word counting, sentiment analysis, NLP preprocessing |
| **JSON/Semi-structured** | Handle nested or varying JSON structures | API responses, configuration files, NoSQL exports |
| **Web Scraping** | Process scraped web data | HTML parsing, link extraction, content analysis |
| **ETL Preprocessing** | Clean and transform data before loading to structured formats | Data validation, type conversion, filtering |
| **Custom Python Objects** | Work with complex Python objects that don't fit arrays/dataframes | Processing custom classes, mixed-type data |

**Common Bag Operations Pattern**

```mermaid
flowchart LR
    subgraph "Input Sources"
        TXT["Text Files<br/>read_text()"]
        SEQ["Python Collections<br/>from_sequence()"]
        URL["URLs<br/>from_url()"]
    end
    
    subgraph "Bag Operations"
        MAP["Transform<br/>.map()"]
        FILT["Filter<br/>.filter()"]
        FOLD["Aggregate<br/>.fold()"]
        GROUP["Group<br/>.groupby()"]
    end
    
    subgraph "Output"
        COMP["Compute<br/>.compute()"]
        DF["To DataFrame<br/>.to_dataframe()"]
        TXT_OUT["Write Files<br/>.to_textfiles()"]
    end
    
    TXT --> MAP
    SEQ --> MAP
    URL --> MAP
    
    MAP --> FILT
    FILT --> FOLD
    FILT --> GROUP
    
    FOLD --> COMP
    GROUP --> COMP
    MAP --> DF
    FILT --> TXT_OUT
```

Sources: [dask/bag/core.py:455-522](), [dask/bag/tests/test_bag.py:690-726](), [docs/source/bag.rst:40-46]()

## Comparison with DataFrame and Array

**Collection Type Decision Matrix**

| Characteristic | DataFrame | Array | Bag |
|---------------|-----------|-------|-----|
| **Data Structure** | Tabular with named columns | N-dimensional numeric arrays | Unordered Python objects |
| **Typical Data** | CSV, Parquet, SQL tables | NumPy arrays, scientific data | JSON, logs, text, custom objects |
| **Operations** | SQL-like queries, joins, groupby | Linear algebra, slicing, broadcasting | map, filter, fold, groupby |
| **Type Constraints** | Column-based dtypes | Single dtype per array | Arbitrary Python types |
| **Memory Layout** | Columnar | Contiguous blocks | Object references |
| **Indexing** | Row/column labels | Integer indices | None (unordered) |
| **Best For** | Structured analytics | Numeric computation | ETL and preprocessing |

**When to Choose Bag over DataFrame or Array:**

1. **Unstructured or varying schema**: When records don't have consistent fields [docs/source/bag.rst:43-46]().
2. **Complex Python objects**: When working with custom classes or nested structures [docs/source/bag.rst:11-14]().
3. **Pre-ETL processing**: Before data is cleaned enough for DataFrame [docs/source/bag.rst:79-82]().
4. **Text-heavy workloads**: Log processing, document analysis [docs/source/bag-creation.rst:34-45]().
5. **No need for indexing**: When order doesn't matter [docs/source/bag.rst:115-117]().

**Example Comparison: Processing Log Data**

```mermaid
graph TB
    subgraph "Raw Log Files"
        LOG1["server.log<br/>(unstructured text)"]
        LOG2["error.log<br/>(unstructured text)"]
    end
    
    subgraph "Bag Processing"
        BAG_READ["db.read_text('*.log')"]
        BAG_PARSE["bag.map(parse_log_line)"]
        BAG_FILTER["bag.filter(is_error)"]
        BAG_TO_DF["bag.to_dataframe()"]
    end
    
    subgraph "DataFrame Processing"
        DF["DataFrame<br/>(structured data)"]
        DF_OPS["SQL-like queries<br/>aggregations<br/>joins"]
    end
    
    LOG1 --> BAG_READ
    LOG2 --> BAG_READ
    BAG_READ --> BAG_PARSE
    BAG_PARSE --> BAG_FILTER
    BAG_FILTER --> BAG_TO_DF
    BAG_TO_DF --> DF
    DF --> DF_OPS
```

Sources: [dask/bag/core.py:455-522](), [docs/source/bag.rst:79-82](), [docs/source/dataframe.rst:160-174](), [docs/source/array.rst:97-113]()

## Creating Bags

Dask Bag provides several factory functions for creation, all available through `dask.bag`:

**Bag Creation Methods**

| Method | Purpose | Reference |
|--------|---------|-----------|
| `from_sequence()` | Create from Python iterable | [dask/bag/core.py:1848]() |
| `read_text()` | Read text files (local or remote) | [dask/bag/text.py:36]() |
| `from_url()` | Create from web URLs | [dask/bag/core.py:2146]() |
| `from_delayed()` | Create from Delayed objects | [dask/bag/core.py:2057]() |
| `range()` | Create range of numbers | [dask/bag/core.py:2173]() |
| `read_avro()` | Read binary Avro files | [dask/bag/avro.py:22]() |

All creation methods are exposed in [dask/bag/__init__.py:1-46]() and implemented across `dask/bag/core.py`, `dask/bag/text.py`, and `dask/bag/avro.py`.

Sources: [dask/bag/__init__.py:1-46](), [docs/source/bag-creation.rst:1-110]()

## Basic Operations Overview

Bag operations follow functional programming patterns. All operations are lazy and build a task graph until explicitly computed. The main operation categories are:

**Operation Categories**

```mermaid
graph LR
    subgraph "Transformation Operations"
        MAP["map()<br/>Apply function"]
        FILTER["filter()<br/>Select elements"]
        REMOVE["remove()<br/>Exclude elements"]
        PLUCK["pluck()<br/>Extract fields"]
    end
    
    subgraph "Aggregation Operations"
        FOLD["fold()<br/>Custom reduction"]
        SUM["sum()/min()/max()"]
        COUNT["count()"]
        FREQ["frequencies()"]
        TOPK["topk()"]
    end
    
    subgraph "Grouping Operations"
        GROUPBY["groupby()<br/>Group by key"]
        FOLDBY["foldby()<br/>Grouped reduction"]
        JOIN["join()<br/>Combine collections"]
    end
    
    BAG["Bag Instance"] --> MAP
    BAG --> FILTER
    BAG --> PLUCK
    
    MAP --> FOLD
    FILTER --> SUM
    MAP --> GROUPBY
```

For detailed information on operation implementations, patterns like `chunk/agg/finalize`, and advanced usage, see page [Bag Core Concepts](#3.3.1).

Sources: [dask/bag/core.py:526-584](), [dask/bag/core.py:655-672](), [dask/bag/core.py:1006-1074](), [docs/source/bag-api.rst:66-109]()

## Partitioning Strategy

Bags distribute data across `npartitions` for parallel processing. The partitioning strategy affects both parallelism and overhead:

**Partition Trade-offs**

| Aspect | Few Partitions | Many Partitions |
|--------|---------------|-----------------|
| **Parallelism** | Limited by partition count | High parallelism possible |
| **Overhead** | Low scheduling overhead | Higher task scheduling overhead |
| **Memory** | Larger chunks per worker | Smaller chunks per worker |

The `npartitions` attribute on the `Bag` class [dask/bag/core.py:485-490]() controls parallelism. By default, Dask tries to partition data into about 100 partitions [docs/source/bag-creation.rst:22-23]().

Sources: [dask/bag/core.py:485-490](), [docs/source/bag-creation.rst:16-23](), [docs/source/bag.rst:50-56]()

## Integration with Dask Ecosystem

Bag integrates with other Dask collections and the broader execution framework:

**Bag in the Dask Execution Flow**

```mermaid
graph TB
    subgraph "Collection Layer"
        BAG["Bag Collection"]
        DF["DataFrame"]
        ARR["Array"]
    end
    
    subgraph "Base Infrastructure"
        DASKMIXIN["DaskMethodsMixin<br/>dask/base.py"]
        HLG["HighLevelGraph<br/>dask/highlevelgraph.py"]
    end
    
    subgraph "Optimization"
        OPT["optimize()<br/>dask/bag/core.py:162"]
        LAZIFY["lazify()<br/>dask/bag/core.py:151"]
    end
    
    subgraph "Execution"
        SCHEDULER["Scheduler Selection<br/>DEFAULT_GET"]
        COMPUTE["compute()"]
        PERSIST["persist()"]
    end
    
    BAG --> DASKMIXIN
    BAG --> HLG
    HLG --> OPT
    OPT --> LAZIFY
    LAZIFY --> SCHEDULER
```

**Conversion Methods:**

- `bag.to_dataframe()`: Convert to DataFrame [dask/bag/core.py:1738]().
- `bag.to_delayed()`: Convert to Delayed objects [dask/bag/core.py:2026]().
- `from_delayed()`: Create Bag from Delayed objects [dask/bag/core.py:2057]().

Sources: [dask/bag/core.py:53-59](), [dask/bag/core.py:83](), [dask/bag/core.py:504-505](), [docs/source/bag-creation.rst:143-158]()

## Optimization Strategy

Bag implements specific optimizations in the `optimize()` function [dask/bag/core.py:162-169]():

**Optimization Pipeline**

```mermaid
flowchart LR
    INPUT["Task Graph<br/>Input"]
    
    CONVERT["convert_legacy_graph()"]
    CULL["cull()"]
    FUSE["fuse_linear_task_spec()"]
    LAZIFY["lazify()"]
    
    OUTPUT["Optimized Graph"]
    
    INPUT --> CONVERT
    CONVERT --> CULL
    CULL --> FUSE
    FUSE --> LAZIFY
    LAZIFY --> OUTPUT
```

**Lazification** [dask/bag/core.py:90-159]() is a key Bag-specific optimization that removes unnecessary calls to `list()` and `reify()`, avoiding premature materialization of intermediate iterators. This keeps data in lazy iterator form as long as possible, reducing memory pressure.

Sources: [dask/bag/core.py:162-169](), [dask/bag/core.py:90-159]()

## Item Class

The `Item` class represents a single-element Bag, useful for delayed scalar computations resulting from reductions [dask/bag/core.py:366-452]().

```python
# Get a single-element result
max_value = bag.max()  # Returns an Item instance [dask/bag/core.py:1173]
```

Sources: [dask/bag/core.py:366-452](), [dask/bag/core.py:1173]()

---

# Page: Bag Core Concepts

# Bag Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dask/bag/__init__.py](dask/bag/__init__.py)
- [dask/bag/avro.py](dask/bag/avro.py)
- [dask/bag/core.py](dask/bag/core.py)
- [dask/bag/random.py](dask/bag/random.py)
- [dask/bag/tests/test_avro.py](dask/bag/tests/test_avro.py)
- [dask/bag/tests/test_bag.py](dask/bag/tests/test_bag.py)
- [dask/bag/tests/test_random.py](dask/bag/tests/test_random.py)
- [dask/bag/tests/test_text.py](dask/bag/tests/test_text.py)
- [dask/bag/text.py](dask/bag/text.py)
- [dask/bytes/__init__.py](dask/bytes/__init__.py)
- [dask/bytes/tests/test_bytes_utils.py](dask/bytes/tests/test_bytes_utils.py)
- [dask/bytes/utils.py](dask/bytes/utils.py)
- [dask/dataframe/dask_expr/tests/test_format.py](dask/dataframe/dask_expr/tests/test_format.py)
- [dask/tests/test_utils.py](dask/tests/test_utils.py)
- [dask/utils.py](dask/utils.py)

</details>



## Purpose and Scope

This document explains the core concepts of Dask Bag, a parallel collection of Python objects designed for processing unstructured or semi-structured data. It covers the main components, operations, and execution model of Dask Bag, including specific support for text I/O and Avro. For information about other Dask collections, see [Data Collections](3), [DataFrame Core Operations](3.1.1), or [Array Core Concepts](3.2.1).

## What is Dask Bag?

Dask Bag provides a high-level API for parallel computing on Python objects, similar to Python's built-in iterators, lists, and set objects, but with parallel execution. It is especially useful for processing:

- Text data (log files, JSON records) [dask/bag/text.py:17-28]()
- Streams of Python objects [dask/bag/core.py:454-460]()
- Semi-structured or irregular data [dask/bag/avro.py:73-84]()
- Any data that naturally fits into Python dicts, lists, tuples, or sets [dask/bag/core.py:454-460]()

Dask Bag implements operations like `map`, `filter`, `fold`, `groupby`, and aggregations in a parallel and memory-efficient way.

### Code Entity Space Mapping

The following diagram maps high-level Bag concepts to the specific code entities in the `dask.bag` module.

```mermaid
graph TD
    subgraph "dask.bag Core Entities"
        BagClass["Bag (dask/bag/core.py)"]
        ItemClass["Item (dask/bag/core.py)"]
        StringAcc["StringAccessor (dask/bag/core.py)"]
        
        Creation["Creation API
        from_sequence()
        read_text()
        read_avro()
        from_url()"]
        
        Operations["Functional API
        bag_map()
        bag_range()
        bag_zip()
        fold()
        foldby()"]
    end
    
    subgraph "Execution & Optimization"
        TaskGraph["HighLevelGraph (dask/highlevelgraph.py)"]
        Optimization["optimize() (dask/bag/core.py)"]
        Lazify["lazify_task() (dask/bag/core.py)"]
        Fuse["fuse_linear_task_spec()"]
    end
    
    Creation --> BagClass
    BagClass --> Operations
    BagClass --> |"str property"| StringAcc
    Operations --> |"Builds"| TaskGraph
    ItemClass --> |"Represents"| TaskGraph
    TaskGraph --> Optimization
    Optimization --> Lazify
    Optimization --> Fuse
```

Sources: [dask/bag/core.py:454-521](), [dask/bag/__init__.py:1-45](), [dask/bag/core.py:162-170]()

## Core Data Structures

### Bag Class
The `Bag` class represents a collection of Python objects distributed across multiple partitions. It inherits from `DaskMethodsMixin` to support standard Dask operations like `compute()` and `persist()`. [dask/bag/core.py:454-521]()

### Item Class
The `Item` class represents a single result value, typically the output of a reduction (e.g., `sum`, `count`, `max`). While a `Bag` represents many items across many partitions, an `Item` represents a single value computed from those partitions. [dask/bag/core.py:366-451]()

## Creation and I/O

### Text I/O
Dask Bag is frequently used for text processing via `read_text`. It supports:
- **Block-based reading**: Large files can be split into chunks of a specific `blocksize` (e.g., "128MiB"). [dask/bag/text.py:38-41]()
- **Compression**: Automatic detection and handling of formats like `gzip`, `bz2`, `xz`, and `zip`. [dask/bytes/utils.py:20-27]()
- **Delimiter Handling**: Support for custom line delimiters and complex multi-character delimiters. [dask/bag/text.py:46-47](), [dask/bag/tests/test_text.py:138-154]()

### Avro Support
Dask Bag includes specialized support for the Avro binary format via `read_avro` and `to_avro`.
- **`read_avro`**: Uses `fastavro` to parse arbitrary nested schemas into Python dictionaries. [dask/bag/avro.py:73-93]()
- **`to_avro`**: Writes a Bag of dictionaries to Avro files, requiring a schema definition. [dask/bag/avro.py:173-205]()

### Relationship with dask.utils
Bag operations rely heavily on `dask.utils` for low-level tasks:
- **Tokenization**: `tokenize` is used to generate unique keys for the task graph based on function and data identity. [dask/bag/core.py:58]()
- **Function Introspection**: `takes_multiple_arguments` and `funcname` help Bag manage complex mapping operations. [dask/bag/core.py:72](), [dask/bag/core.py:80]()
- **Byte Parsing**: `parse_bytes` converts string representations like "10MB" into integer byte counts for I/O. [dask/bag/core.py:78]()

Sources: [dask/bag/text.py:17-161](), [dask/bag/avro.py:73-205](), [dask/utils.py:47-81]()

## Operations and Data Flow

### Map, Filter, and Fold
Bag provides a functional programming interface for distributed data.

| Operation | Function/Method | Description |
| :--- | :--- | :--- |
| **Map** | `bag_map` | Applies a function to every element. Supports multiple Bags. [dask/bag/core.py:2287-2365]() |
| **Filter** | `filter` | Retains elements where a predicate returns `True`. [dask/bag/core.py:654-671]() |
| **Fold** | `fold` | Parallel reduction using an associative binary operator. [dask/bag/core.py:865-931]() |
| **Foldby** | `foldby` | Combined `groupby` and `fold` for efficient key-based reduction. [dask/bag/core.py:1003-1073]() |

### The Reduction Pattern
Reductions in Dask Bag often follow a "chunk-combine" pattern to minimize data transfer.

```mermaid
graph TD
    subgraph "Partition 0"
        P0["Data"] --> C0["chunk()
        (Local Reduction)"]
    end
    subgraph "Partition 1"
        P1["Data"] --> C1["chunk()
        (Local Reduction)"]
    end
    
    C0 --> COMB["combine()
    (Tree Aggregation)"]
    C1 --> COMB
    
    COMB --> FIN["finalize()
    (Final Result)"]
    
    style FIN stroke-width:2px
```

Sources: [dask/bag/core.py:1075-1147](), [dask/bag/random.py:66-101]()

## Optimization and Lazification

Before a Bag computation is executed, Dask performs several optimization steps specifically tuned for Bag workloads.

### Lazify
The `lazify` optimization removes unnecessary `list` or `reify` calls in the task graph. This is critical for Bag because it often operates on iterators; forcing these into lists too early can cause memory spikes. [dask/bag/core.py:151-159]()

### Task Graph Fusion
Linear chains of operations (e.g., `b.map(f).map(g).filter(h)`) are fused into a single task per partition to reduce scheduler overhead. [dask/bag/core.py:162-170]()

```python
def optimize(dsk, keys, fuse_keys=None, **kwargs):
    """Optimize a dask from a dask Bag."""
    dsk = convert_legacy_graph(dsk)
    keys = list(flatten(keys))
    dsk2 = cull(dsk, keys)
    dsk3 = fuse_linear_task_spec(dsk2, keys + (fuse_keys or []))
    dsk4 = lazify(dsk3)
    return dsk4
```

Sources: [dask/bag/core.py:90-170]()

## Random Sampling
Dask Bag supports random sampling without requiring the full dataset to be in memory.
- **`sample`**: Chooses `k` unique random elements using a reservoir sampling strategy. [dask/bag/random.py:12-38]()
- **`choices`**: Returns `k` elements chosen with replacement. [dask/bag/random.py:40-63]()

These operations use a multi-stage reduction where each partition performs a local sample before a global reduction selects the final `k` items. [dask/bag/random.py:113-121]()

Sources: [dask/bag/random.py:12-195]()

---

# Page: Cross-Cutting Concerns

# Cross-Cutting Concerns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dask/bag/__init__.py](dask/bag/__init__.py)
- [dask/bag/core.py](dask/bag/core.py)
- [dask/bag/tests/test_bag.py](dask/bag/tests/test_bag.py)
- [dask/tests/test_tokenize.py](dask/tests/test_tokenize.py)
- [dask/tests/test_utils.py](dask/tests/test_utils.py)
- [dask/tokenize.py](dask/tokenize.py)
- [dask/utils.py](dask/utils.py)

</details>



## Purpose and Scope

This page documents the utilities, compatibility layers, and infrastructure components that span multiple collection types (Array, DataFrame, Bag) in Dask. These systems provide foundational capabilities for serialization, filesystem abstraction, type dispatch, function introspection, and version compatibility.

For details on specific utilities, see [Utilities and Compatibility](#4.1). For storage abstractions, see [Storage and Filesystem Abstraction](#4.2). For monitoring tools, see [Diagnostics and Visualization](#4.3).

---

## Overview of Cross-Cutting Systems

```mermaid
graph TB
    subgraph "Collection Layer"
        DF["DataFrame"]
        ARR["Array"]
        BAG["Bag"]
    end
    
    subgraph "Utility Systems"
        DISPATCH["Dispatch<br/>dask.utils.Dispatch<br/>Type-based dispatch"]
        FUNCTOOLS["Function Tools<br/>funcname, getargspec<br/>takes_multiple_arguments"]
        TOKEN["Tokenization<br/>dask.tokenize.tokenize<br/>Deterministic hashing"]
    end
    
    subgraph "Compatibility Systems"
        NUMPY_COMPAT["NumPy Compatibility<br/>numpy_compat.py<br/>Version handling"]
        PANDAS_COMPAT["Pandas/PyArrow Compat<br/>_pyarrow_compat.py<br/>Version handling"]
        PY_VERSION["Python Version<br/>_compatibility.py<br/>Feature detection"]
    end
    
    subgraph "I/O Systems"
        FSSPEC["fsspec<br/>Filesystem abstraction<br/>open_files"]
        STORAGE_OPTIONS["storage_options<br/>S3, GCS, Azure, HDFS"]
        SERIALIZE["Serialization<br/>cloudpickle<br/>ensure_bytes/unicode"]
    end
    
    subgraph "Configuration"
        CONFIG["dask.config<br/>Runtime settings<br/>YAML-based"]
        LOCKS["SerializableLock<br/>Thread-safe locks"]
    end
    
    DF --> DISPATCH
    DF --> TOKEN
    DF --> PANDAS_COMPAT
    DF --> FSSPEC
    DF --> CONFIG
    
    ARR --> DISPATCH
    ARR --> TOKEN
    ARR --> NUMPY_COMPAT
    ARR --> FSSPEC
    ARR --> CONFIG
    
    BAG --> DISPATCH
    BAG --> TOKEN
    BAG --> FSSPEC
    BAG --> CONFIG
    
    DISPATCH --> FUNCTOOLS
    TOKEN --> SERIALIZE
    FSSPEC --> STORAGE_OPTIONS
```

**Sources:** [dask/utils.py:1-42](), [dask/bag/core.py:53-81](), [dask/tokenize.py:1-26]()

---

## Type Dispatch System

Dask uses a custom dispatch system to provide polymorphic behavior across different data types. The `Dispatch` class enables registration of type-specific implementations.

### Dispatch Architecture

```mermaid
graph LR
    subgraph "dask.utils.Dispatch"
        DISPATCH_CLASS["Dispatch"]
        REGISTRY["_lookup dict<br/>type → function"]
        LAZY_REG["_lazy dict<br/>module → register_fn"]
    end
    
    subgraph "Registration Methods"
        REGISTER["register(type, func)<br/>dask.utils.Dispatch.register"]
        REGISTER_LAZY["register_lazy(module)<br/>dask.utils.Dispatch.register_lazy"]
    end
    
    subgraph "Dispatch Resolution"
        CALL["__call__(obj, *args)<br/>type(obj) lookup"]
        MRO["Walk MRO<br/>Check parent classes"]
        LAZY_LOAD["Import module<br/>if lazy registered"]
    end
    
    DISPATCH_CLASS --> REGISTRY
    DISPATCH_CLASS --> LAZY_REG
    
    REGISTER --> REGISTRY
    REGISTER_LAZY --> LAZY_REG
    
    CALL --> MRO
    MRO --> LAZY_LOAD
    LAZY_LOAD --> REGISTRY
```

### Implementation Details

The `Dispatch` class provides single-argument type dispatch with lazy module loading:

- **Registration**: `register(type, func)` stores implementations in a local registry [dask/utils.py:1024-1040]().
- **Lazy Loading**: `register_lazy(module)` allows Dask to support optional dependencies like `pandas` or `cupy` without importing them at startup [dask/utils.py:1042-1070]().
- **Resolution**: The `dispatch` method walks the Method Resolution Order (MRO) to find the most specific implementation for a given type [dask/utils.py:1001-1022]().

**Sources:** [dask/utils.py:961-1100](), [dask/tests/test_utils.py:152-246]()

---

## Tokenization and Determinism

Tokenization generates deterministic, unique identifiers for Python objects, which is critical for task graph stability and caching.

### Tokenization Flow

```mermaid
graph TB
    OBJ["Python Object"]
    
    TOKENIZE["dask.tokenize.tokenize<br/>Entry point"]
    NORMALIZE["normalize_token<br/>Dispatch-based"]
    
    subgraph "dask.tokenize.normalize_token"
        INT["int → str(x)"]
        STR["str → x"]
        BYTES["bytes → x"]
        TUPLE["tuple → recursively normalize"]
        DICT["dict → sorted items"]
        CUSTOM["__dask_tokenize__<br/>Custom method"]
    end
    
    HASH_OBJ["hashlib.md5"]
    TOKEN["Unique Token String"]
    
    OBJ --> TOKENIZE
    TOKENIZE --> NORMALIZE
    
    NORMALIZE --> INT
    NORMALIZE --> STR
    NORMALIZE --> BYTES
    NORMALIZE --> TUPLE
    NORMALIZE --> DICT
    NORMALIZE --> CUSTOM
    
    INT --> HASH_OBJ
    STR --> HASH_OBJ
    BYTES --> HASH_OBJ
    TUPLE --> HASH_OBJ
    DICT --> HASH_OBJ
    CUSTOM --> HASH_OBJ
    
    HASH_OBJ --> TOKEN
```

**Key Functions:**
- `tokenize(*args, **kwargs)`: The main entry point that produces an MD5 hex digest [dask/tokenize.py:47-80]().
- `normalize_token(obj)`: A `Dispatch` object that converts complex Python objects into stable, hashable primitives [dask/tokenize.py:108-112]().
- `__dask_tokenize__`: A protocol allowing custom classes to define their own stable representation [dask/tokenize.py:196-199]().

For more details, see [Utilities and Compatibility](#4.1).

**Sources:** [dask/tokenize.py:33-218](), [dask/tests/test_tokenize.py:51-112]()

---

## Storage and Filesystem Abstraction

Dask relies on `fsspec` to provide a uniform interface for local and cloud storage (S3, GCS, Azure, HDFS).

- **Storage Options**: The `storage_options` dictionary is passed through collection I/O methods (like `read_csv` or `to_textfiles`) to the underlying filesystem backend [dask/bag/core.py:198-200]().
- **Byte I/O**: Dask provides utilities like `ensure_bytes` and `ensure_unicode` to handle the conversion of various buffer types (memoryviews, pyarrow buffers, etc.) into standard formats [dask/utils.py:1178-1232]().
- **Lazy File Access**: `fsspec.open_files` is used to create lazy file handles that can be distributed across workers [dask/bag/core.py:16]().

For more details, see [Storage and Filesystem Abstraction](#4.2).

**Sources:** [dask/bag/core.py:191-201](), [dask/utils.py:1178-1232](), [dask/tests/test_utils.py:53-95]()

---

## Diagnostics and Visualization

Dask includes a suite of tools for profiling and visualizing task execution:

- **Profiling**: Built-in profilers like `Profiler`, `ResourceProfiler`, and `CacheProfiler` monitor task duration and resource usage.
- **Visualization**: Integration with `graphviz` allows for the visualization of task graphs via `.visualize()` methods.
- **Progress Monitoring**: Console-based and Jupyter-based (widgets) progress bars provide real-time feedback on computation status.

For more details, see [Diagnostics and Visualization](#4.3).

**Sources:** [dask/bag/core.py:54-56](), [dask/bag/__init__.py:18-38]()

---

## Serialization and Locking

### SerializableLock
`SerializableLock` provides a mechanism for thread-safe locking that can survive pickling and transmission between processes. It uses a `WeakValueDictionary` to ensure that locks with the same token reference the same underlying `threading.Lock` object within a single process [dask/utils.py:1234-1293]().

### Function Introspection
Utilities like `funcname` [dask/utils.py:1102-1162]() and `getargspec` [dask/utils.py:641-650]() allow Dask to inspect user-provided functions, ensuring they are compatible with the execution engine's requirements (e.g., checking if they accept multiple arguments via `takes_multiple_arguments` [dask/utils.py:653-697]()).

**Sources:** [dask/utils.py:641-697](), [dask/utils.py:1102-1162](), [dask/utils.py:1234-1293]()

---

# Page: Utilities and Compatibility

# Utilities and Compatibility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dask/_compatibility.py](dask/_compatibility.py)
- [dask/array/_array_expr/_rechunk.py](dask/array/_array_expr/_rechunk.py)
- [dask/array/_array_expr/_reductions.py](dask/array/_array_expr/_reductions.py)
- [dask/array/_array_expr/random.py](dask/array/_array_expr/random.py)
- [dask/array/_reductions_generic.py](dask/array/_reductions_generic.py)
- [dask/array/tests/test_api.py](dask/array/tests/test_api.py)
- [dask/bag/__init__.py](dask/bag/__init__.py)
- [dask/bag/core.py](dask/bag/core.py)
- [dask/bag/tests/test_bag.py](dask/bag/tests/test_bag.py)
- [dask/dataframe/_pyarrow.py](dask/dataframe/_pyarrow.py)
- [dask/dataframe/dask_expr/_shuffle.py](dask/dataframe/dask_expr/_shuffle.py)
- [dask/dataframe/io/sql.py](dask/dataframe/io/sql.py)
- [dask/dataframe/io/tests/test_sql.py](dask/dataframe/io/tests/test_sql.py)
- [dask/dataframe/tests/test_api.py](dask/dataframe/tests/test_api.py)
- [dask/graph_manipulation.py](dask/graph_manipulation.py)
- [dask/sizeof.py](dask/sizeof.py)
- [dask/tests/test_graph_manipulation.py](dask/tests/test_graph_manipulation.py)
- [dask/tests/test_sizeof.py](dask/tests/test_sizeof.py)
- [dask/tests/test_tokenize.py](dask/tests/test_tokenize.py)
- [dask/tests/test_utils.py](dask/tests/test_utils.py)
- [dask/tokenize.py](dask/tokenize.py)
- [dask/typing.py](dask/typing.py)
- [dask/utils.py](dask/utils.py)

</details>



## Purpose and Scope

This page documents the utility functions and compatibility layers that span multiple Dask collection types (DataFrame, Array, Bag). These cross-cutting concerns provide essential infrastructure for function dispatch, deterministic hashing, memory measurement, version compatibility, and graph manipulation.

---

## Core Utility Systems

### Type Dispatch System

Dask uses a single-dispatch system to handle operations on different types without requiring explicit type checking. The `Dispatch` class provides a registry-based dispatch mechanism that can be extended with lazy registration for optional dependencies.

```mermaid
graph TB
    subgraph "Dispatch System [dask.utils:710-791]"
        Dispatch["Dispatch"]
        register["register()<br/>Immediate Registration"]
        register_lazy["register_lazy()<br/>Deferred Registration"]
        dispatch_method["dispatch()<br/>Lookup Logic"]
    end
    
    subgraph "Concrete Instances"
        tokenize_dispatch["normalize_token<br/>dask.tokenize:108"]
        sizeof_dispatch["sizeof<br/>dask.sizeof:14"]
    end
    
    subgraph "Backend Registration"
        numpy_reg["register_numpy()<br/>dask.sizeof:131"]
        pandas_reg["register_pandas()<br/>dask.sizeof:143"]
        cupy_reg["register_cupy()<br/>dask.sizeof:101"]
    end
    
    Dispatch --> register
    Dispatch --> register_lazy
    Dispatch --> dispatch_method
    
    tokenize_dispatch -- "Inherits" --> Dispatch
    sizeof_dispatch -- "Inherits" --> Dispatch
    
    register_lazy --> numpy_reg
    register_lazy --> pandas_reg
    register_lazy --> cupy_reg
```

**Sources**: [dask/utils.py:710-791](), [dask/sizeof.py:12-15](), [dask/tokenize.py:108-112]()

The `Dispatch` class allows registering type-specific implementations:
- **Direct Registration**: `register(type, func)` immediately registers a function for a type [dask/utils.py:734-754]().
- **Lazy Registration**: `register_lazy(module, func)` defers registration until the module is successfully imported [dask/utils.py:756-774]().
- **MRO Traversal**: The `dispatch()` method automatically searches the Method Resolution Order (MRO) to find the most specific handler for a given class [dask/utils.py:776-791]().

---

### Deterministic Tokenization

The `tokenize` system generates stable, deterministic hashes for Python objects. This is critical for generating consistent task keys and identifying identical computations.

```mermaid
graph TB
    subgraph "Tokenization Entry [dask.tokenize:47]"
        tokenize["tokenize(*args, **kwargs)"]
        lock["tokenize_lock (RLock)"]
    end

    subgraph "Normalization Dispatch [dask.tokenize:108]"
        normalize["normalize_token(obj)"]
        norm_dict["normalize_dict"]
        norm_seq["normalize_seq"]
        norm_pickle["_normalize_pickle"]
    end

    subgraph "Hashing [dask.tokenize:33]"
        md5["hashlib.md5"]
        hex["hexdigest()"]
    end

    tokenize --> lock
    lock --> normalize
    normalize --> norm_dict
    normalize --> norm_seq
    normalize --> norm_pickle
    norm_pickle --> md5
    md5 --> hex
```

**Sources**: [dask/tokenize.py:33-80](), [dask/tokenize.py:108-217](), [dask/base.py:58-59]()

Key features:
- **Global Lock**: Uses `tokenize_lock` to ensure thread-safety during stateful normalization [dask/tokenize.py:42]().
- **Seen Objects**: Maintains a `_SEEN` dictionary to handle circular references and avoid redundant hashing of the same object in a single sequence [dask/tokenize.py:43]().
- **Dask Protocol**: Objects can define `__dask_tokenize__` to provide their own deterministic representation [dask/tokenize.py:196-198]().
- **Pickle Fallback**: If no specific normalizer exists, Dask attempts a deterministic pickle dump [dask/tokenize.py:233-258]().

---

### Memory Measurement (sizeof)

The `sizeof` utility provides a more accurate measurement of an object's memory footprint than `sys.getsizeof`, specifically by traversing containers and accounting for specialized library buffers (NumPy, Pandas, PyArrow).

| Type | Measurement Logic | Source |
| :--- | :--- | :--- |
| `list`/`tuple`/`set` | Samples up to 10 items to estimate total size if large. | [dask/sizeof.py:40-60]() |
| `dict` | Sums keys and values, accounting for dictionary overhead. | [dask/sizeof.py:91-99]() |
| `np.ndarray` | Uses `.nbytes`, with special handling for 0-strided broadcasts. | [dask/sizeof.py:132-141]() |
| `pd.DataFrame` | Sums index, columns, and accounts for object-dtype deduplication. | [dask/sizeof.py:177-198]() |
| `pa.Table` | Sums the size of all underlying buffers. | [dask/sizeof.py:247-253]() |

**Sources**: [dask/sizeof.py:14-253](), [dask/tests/test_sizeof.py:21-209]()

---

## Compatibility Layers

### Version and Dependency Management

Dask maintains a compatibility layer in `dask._compatibility` to manage optional dependencies and minimum versions across the ecosystem.

- **import_optional_dependency**: Centralized function to import libraries like `numpy`, `pandas`, or `sqlalchemy`, raising helpful `ImportError` messages if versions are below the required thresholds defined in `VERSIONS` [dask/_compatibility.py:69-154]().
- **NumPy Version Flags**: Dask Array uses flags like `NUMPY_GE_200` to toggle logic for NumPy 2.0+ [dask/array/numpy_compat.py:13-18]().
- **Pandas Compatibility**: `PANDAS_GE_300` is used to handle breaking changes in Pandas 3.0, particularly in SQL and I/O operations [dask/dataframe/_compat.py:11]().

**Sources**: [dask/_compatibility.py:24-31](), [dask/array/numpy_compat.py:1-192](), [dask/dataframe/io/sql.py:11]()

### Documentation and Naming

- **funcname()**: Extracts a human-readable name from callables. It handles `functools.partial`, lambdas, and classes by inspecting `__name__`, `__qualname__`, or the class name [dask/utils.py:1246-1283]().
- **@derived_from()**: A decorator used to copy docstrings from upstream libraries (like NumPy or Pandas) while appending Dask-specific disclaimers and skipping incompatible doctests [dask/utils.py:1561-1629]().

---

## Serialization and Graph Utilities

### SerializableLock

`SerializableLock` provides a thread-safe lock that can be safely pickled. It uses a global registry and a unique token to ensure that when a lock is unpickled, it refers to the same underlying `threading.Lock` instance if it exists in the same process.

**Sources**: [dask/utils.py:1700-1815](), [dask/tests/test_utils.py:367-427]()

### Graph Manipulation

Dask provides low-level utilities for inspecting and modifying task graphs:
- **apply()**: A utility to call `func(*args, **kwargs)` which is often used as a primitive in task graphs to inject keyword arguments [dask/utils.py:47-81]().
- **lazify()**: Used in Dask Bag to optimize graphs by removing unnecessary `list()` and `reify()` calls in task sequences [dask/bag/core.py:151-159]().
- **key_split()**: Splits a dask key (like `('inc-123', 0)`) to extract the functional prefix (`inc`), used for diagnostics and profiling [dask/utils.py:1484-1510]().

---

## Utility Function Reference

| Function | Description | Source |
| :--- | :--- | :--- |
| `ensure_bytes` | Coerces various inputs (str, memoryview, ndarray) into `bytes`. | [dask/utils.py:1402-1435]() |
| `ensure_unicode` | Coerces inputs into UTF-8 encoded `str`. | [dask/utils.py:1437-1465]() |
| `parse_bytes` | Converts strings like "100MB" or "1GiB" into integer byte counts. | [dask/utils.py:1088-1110]() |
| `tmpfile` | Context manager for creating a temporary file that is deleted on exit. | [dask/utils.py:334-376]() |
| `methodcaller` | Efficiently creates a function that calls a specific method on its input. | [dask/utils.py:1344-1361]() |
| `takes_multiple_arguments` | Inspects a callable to see if it accepts more than one positional argument. | [dask/utils.py:653-698]() |

**Sources**: [dask/utils.py:1-1815](), [dask/tests/test_utils.py:1-288]()

---

# Page: Storage and Filesystem Abstraction

# Storage and Filesystem Abstraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dask/bag/tests/test_text.py](dask/bag/tests/test_text.py)
- [dask/bag/text.py](dask/bag/text.py)
- [dask/bytes/__init__.py](dask/bytes/__init__.py)
- [dask/bytes/core.py](dask/bytes/core.py)
- [dask/bytes/tests/test_bytes_utils.py](dask/bytes/tests/test_bytes_utils.py)
- [dask/bytes/tests/test_http.py](dask/bytes/tests/test_http.py)
- [dask/bytes/tests/test_local.py](dask/bytes/tests/test_local.py)
- [dask/bytes/tests/test_s3.py](dask/bytes/tests/test_s3.py)
- [dask/bytes/utils.py](dask/bytes/utils.py)

</details>



## Purpose and Scope

This document describes Dask's filesystem abstraction layer, which enables transparent access to data stored in local filesystems, cloud storage (S3, GCS, Azure Blob Storage), and distributed filesystems (HDFS). The abstraction layer is built primarily on [fsspec](https://filesystem-spec.readthedocs.io/) and provides a unified interface for byte-based I/O operations across all Dask collections (DataFrame, Array, Bag).

The core of this abstraction is the `read_bytes` function, which handles path expansion, protocol inference, and block-based partitioning for parallel processing. [dask/bytes/core.py:14-187]()

## Filesystem Abstraction Architecture

Dask uses a layered approach to filesystem abstraction. While `fsspec` serves as the primary interface, Dask provides high-level utilities to manage the transition from URL strings to delayed byte blocks.

### Data Flow: From URL to Delayed Bytes

```mermaid
graph TD
    subgraph "Natural Language / User Space"
        URL["'s3://bucket/*.csv'"]
        SO["storage_options={'anon': True}"]
    end

    subgraph "Code Entity Space: dask.bytes.core"
        RB["read_bytes()"]
        GFTP["fsspec.core.get_fs_token_paths()"]
        OF["fsspec.core.OpenFile"]
        RBF["read_block_from_file()"]
    end

    subgraph "Execution Space"
        DaskDelayed["dask.Delayed objects"]
        FSSPEC_FS["fsspec.AbstractFileSystem"]
    end

    URL --> RB
    SO --> RB
    RB --> GFTP
    GFTP --> FSSPEC_FS
    RB --> OF
    OF --> RBF
    RBF --> DaskDelayed
```

**Sources:** [dask/bytes/core.py:14-187](), [dask/bytes/core.py:190-194]()

## The `read_bytes` Interface

The `read_bytes` function is the primary entry point for byte-based I/O in Dask. It takes a URL (or list of URLs) and returns a sample of the data along with a list of delayed objects. [dask/bytes/core.py:14-79]()

### Implementation Details

1.  **Filesystem Resolution**: It uses `get_fs_token_paths` to instantiate the appropriate `fsspec` filesystem based on the protocol (e.g., `s3://`). [dask/bytes/core.py:83-83]()
2.  **Chunking Logic**: If a `blocksize` is provided, Dask calculates byte offsets for each file to create partitions. It ensures that files are split into roughly equal parts while respecting the `blocksize`. [dask/bytes/core.py:95-143]()
3.  **Delayed Reading**: It wraps `read_block_from_file` in `dask.delayed`. Each delayed object represents a specific range of bytes (offset and length) within a file. [dask/bytes/core.py:145-161]()
4.  **Sampling**: To assist with metadata inference (like CSV headers), it reads a small `sample` from the beginning of the first file. [dask/bytes/core.py:163-184]()

### Block and Delimiter Handling

Dask can split files at specific delimiters (e.g., `b'\n'`). When a delimiter is provided, the `read_block` utility ensures that a block starts immediately after a delimiter and ends on a delimiter, preventing records from being split across partitions. [dask/bytes/core.py:32-34](), [dask/bytes/tests/test_bytes_utils.py:16-35]()

**Sources:** [dask/bytes/core.py:14-187](), [dask/bytes/tests/test_bytes_utils.py:16-35]()

## fsspec Integration and Cloud Storage

Dask relies on `fsspec` to handle the specificities of different storage backends. This allows Dask to support any storage system that has an `fsspec` implementation.

### Supported Protocols and Libraries

| Protocol | Backend Library | Usage Example |
| :--- | :--- | :--- |
| `s3://` | `s3fs` | `read_bytes('s3://bucket/data.json')` |
| `gs://` / `gcs://` | `gcsfs` | `read_bytes('gs://bucket/data.csv')` |
| `http://` / `https://` | `requests` / `aiohttp` | `read_bytes('https://example.com/file.txt')` |
| `file://` | Local Filesystem | `read_bytes('/home/user/data/*.csv')` |

**Sources:** [dask/bytes/tests/test_s3.py:18-26](), [dask/bytes/tests/test_http.py:16-17](), [dask/bytes/tests/test_local.py:14-18]()

### storage_options Parameter

The `storage_options` dictionary is passed directly to the underlying filesystem constructor. This is used for authentication and backend-specific configuration. [dask/bytes/core.py:58-60]()

```python
# Example: S3 with custom endpoint and credentials
storage_options = {
    "key": "my_access_key",
    "secret": "my_secret_key",
    "client_kwargs": {"endpoint_url": "http://localhost:5555/"}
}
sample, blocks = read_bytes("s3://bucket/*.json", **storage_options)
```

**Sources:** [dask/bytes/tests/test_s3.py:74-75](), [dask/bytes/core.py:83-83]()

## Byte-Based I/O for Dask Bag

`dask.bag.read_text` is a high-level wrapper around `read_bytes` that converts raw byte blocks into a collection of strings (lines). [dask/bag/text.py:17-161]()

### Data Flow: read_text

```mermaid
graph LR
    subgraph "Input"
        Path["urlpath"]
        BS["blocksize"]
    end

    subgraph "Processing: dask.bag.text"
        RB["read_bytes()"]
        Dec["decode()"]
        FD["from_delayed()"]
    end

    subgraph "Output"
        Bag["dask.bag.Bag"]
    end

    Path --> RB
    BS --> RB
    RB --> Dec
    Dec --> FD
    FD --> Bag
```

**Sources:** [dask/bag/text.py:133-146](), [dask/bag/text.py:158-161]()

### Decoding and Line Delimiters

When `blocksize` is used, `read_text` performs the following:
1.  Calls `read_bytes` to get raw chunks. [dask/bag/text.py:133-141]()
2.  Applies a `decode` function to each block to handle character encoding (e.g., UTF-8). [dask/bag/text.py:143-146]()
3.  Splits the resulting text into lines based on the `linedelimiter`. [dask/bag/text.py:186-199]()

**Sources:** [dask/bag/text.py:186-199]()

## Compression Support

Dask supports reading compressed files (gzip, bz2, xz, zip). [dask/bytes/utils.py:20-26]()

*   **Non-Splittable**: Most compression formats do not support efficient random access. In these cases, `blocksize` must be set to `None`, and each file is processed as a single partition. [dask/bytes/core.py:107-110]()
*   **Inference**: Dask can often infer the compression type from the file extension using `fsspec.utils.infer_compression`. [dask/bytes/core.py:102-103]()

**Sources:** [dask/bytes/utils.py:20-26](), [dask/bytes/core.py:102-110]()

## Key Functions and Classes

| Entity | Location | Role |
| :--- | :--- | :--- |
| `read_bytes` | [dask/bytes/core.py:14]() | Primary function to convert URLs to delayed byte blocks. |
| `read_block_from_file` | [dask/bytes/core.py:190]() | Helper that performs the actual `read()` or `read_block()` on an open file. |
| `read_block` | `fsspec.utils` | Low-level utility to read a range of bytes respecting delimiters. |
| `compress` | [dask/bytes/utils.py:20]() | Registry of supported compression functions. |
| `read_text` | [dask/bag/text.py:17]() | High-level API for reading text lines from any filesystem. |

**Sources:** [dask/bytes/core.py:14-194](), [dask/bytes/utils.py:20-26](), [dask/bag/text.py:17-161]()

---

# Page: Diagnostics and Visualization

# Diagnostics and Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dask/_collections.py](dask/_collections.py)
- [dask/array/svg.py](dask/array/svg.py)
- [dask/array/tests/test_svg.py](dask/array/tests/test_svg.py)
- [dask/callbacks.py](dask/callbacks.py)
- [dask/diagnostics/__init__.py](dask/diagnostics/__init__.py)
- [dask/diagnostics/profile.py](dask/diagnostics/profile.py)
- [dask/diagnostics/profile_visualize.py](dask/diagnostics/profile_visualize.py)
- [dask/diagnostics/progress.py](dask/diagnostics/progress.py)
- [dask/diagnostics/tests/test_profiler.py](dask/diagnostics/tests/test_profiler.py)
- [dask/diagnostics/tests/test_progress.py](dask/diagnostics/tests/test_progress.py)
- [dask/dot.py](dask/dot.py)
- [dask/tests/test_cache.py](dask/tests/test_cache.py)
- [dask/tests/test_callbacks.py](dask/tests/test_callbacks.py)
- [dask/tests/test_dot.py](dask/tests/test_dot.py)
- [docs/source/_static/profile.html](docs/source/_static/profile.html)
- [docs/source/_static/stacked_profile.html](docs/source/_static/stacked_profile.html)
- [docs/source/dashboard.rst](docs/source/dashboard.rst)
- [docs/source/images/dashboard_memory_new.gif](docs/source/images/dashboard_memory_new.gif)
- [docs/source/images/dashboard_task_processing.png](docs/source/images/dashboard_task_processing.png)

</details>



## Purpose and Scope

This page documents the profiling and visualization infrastructure in Dask. This system provides tools for monitoring task execution, resource usage, and memory behavior, as well as visualizing task graphs and array structures. The diagnostics system is built primarily on a callback mechanism that hooks into Dask's schedulers to record metadata during computation.

---

## Profiling System

Dask's profiling system consists of three main classes—`Profiler`, `ResourceProfiler`, and `CacheProfiler`—all of which inherit from the `Callback` base class. These profilers can be used as context managers or registered globally to capture execution data.

### Implementation Architecture

The profiling system relies on the `Callback` mechanism defined in `dask/callbacks.py`. Schedulers call specific methods at lifecycle stages of a task: `_start`, `_pretask`, `_posttask`, and `_finish`.

```mermaid
graph TD
    subgraph "Execution Hooks (dask/callbacks.py)"
        CB_Base["Callback Base Class"]
        _start["_start(dsk)"]
        _pretask["_pretask(key, dsk, state)"]
        _posttask["_posttask(key, value, dsk, state, id)"]
        _finish["_finish(dsk, state, failed)"]
    end

    subgraph "Profilers (dask/diagnostics/profile.py)"
        Profiler["Profiler<br/>Records task-level timing"]
        ResProfiler["ResourceProfiler<br/>Records CPU/Mem via _Tracker"]
        CacheProfiler["CacheProfiler<br/>Records cache hits/metrics"]
    end

    CB_Base --> Profiler
    CB_Base --> ResProfiler
    CB_Base --> CacheProfiler

    Profiler --> |_pretask| T_Start["Record start_time"]
    Profiler --> |_posttask| T_End["Record end_time + worker_id"]
    
    ResProfiler --> |_start| Tracker_Start["Spawn _Tracker Process"]
    ResProfiler --> |_finish| Tracker_Stop["Retrieve ResourceData"]
```

**Sources**: [dask/callbacks.py:10-48](), [dask/diagnostics/profile.py:18-159](), [dask/diagnostics/profile.py:122-232]()

### Profiler Classes

| Class | Data Captured | Implementation Detail |
| :--- | :--- | :--- |
| `Profiler` | Key, Task, Start Time, End Time, Worker ID | Stores results in `TaskData` namedtuples. [dask/diagnostics/profile.py:13-15]() |
| `ResourceProfiler` | Time, Memory (MB), CPU (%) | Uses a background `_Tracker` process (subclass of `multiprocessing.Process`) to sample system stats. [dask/diagnostics/profile.py:234-243]() |
| `CacheProfiler` | Key, Task, Metric (e.g., nbytes), Start/End Time | Useful for tracking the effectiveness of Dask's internal caching. [dask/diagnostics/profile.py:330-380]() |

**Sources**: [dask/diagnostics/profile.py:18-118](), [dask/diagnostics/profile.py:122-232]()

---

## Visualization and Plotting

Dask uses `bokeh` to generate interactive visualizations of profiling results.

### Task Stream Visualization
The `visualize()` function (and the `.visualize()` method on profiler objects) generates a Bokeh figure. For the `Profiler`, it creates a "Task Stream" plot where the y-axis represents worker IDs/threads and the x-axis represents time.

```mermaid
graph LR
    subgraph "Data Flow: Profile to Plot"
        Results["Profiler.results<br/>(TaskData)"]
        PlotTasks["plot_tasks()<br/>dask/diagnostics/profile_visualize.py:139"]
        Colors["get_colors()<br/>Maps funcs to palette"]
        Bokeh["bokeh.plotting.figure"]
    end

    Results --> PlotTasks
    PlotTasks --> Colors
    Colors --> Bokeh
    PlotTasks -->|rect glyphs| Bokeh
```

**Sources**: [dask/diagnostics/profile_visualize.py:67-136](), [dask/diagnostics/profile_visualize.py:139-223]()

### Color Mapping
Functions are mapped to colors using `get_colors()`, which retrieves palettes from `bokeh.palettes`. It ensures that the same function name consistently receives the same color within a plot.

**Sources**: [dask/diagnostics/profile_visualize.py:39-64]()

---

## Progress Bars

The `ProgressBar` class provides a text-based visual representation of computation progress in a terminal or notebook.

### Implementation
- **Threaded Updates**: It spawns a background thread (`_timer_func`) that periodically calculates the fraction of completed tasks. [dask/diagnostics/progress.py:99-101]()
- **State Tracking**: It uses the `state` dictionary provided by the scheduler to calculate `ndone / ntasks`. [dask/diagnostics/progress.py:132-140]()
- **Thresholding**: The `minimum` parameter allows suppressing the bar for very fast computations. [dask/diagnostics/progress.py:88]()

**Sources**: [dask/diagnostics/progress.py:32-80](), [dask/diagnostics/progress.py:123-130]()

---

## Task Graph Visualization

Dask can visualize its underlying Directed Acyclic Graphs (DAGs) using `graphviz`.

### to_graphviz and dot_graph
The primary entry point is `dot_graph()`, which calls `to_graphviz()`. 

- **Node Types**: Data keys are represented as rectangles (boxes), and functions/tasks are represented as circles. [dask/dot.py:172-185]()
- **Labeling**: `task_label()` extracts readable names from tasks, handling `partial` functions and nested tasks. [dask/dot.py:12-40]()
- **Deduplication**: The `name()` function generates unique identifiers for nodes using hashes to ensure the graph structure is preserved without redundant nodes. [dask/dot.py:53-58]()

```mermaid
graph TD
    subgraph "Graph Generation (dask/dot.py)"
        DSK["Dask Graph (dict)"]
        TGV["to_graphviz()"]
        TL["task_label()"]
        BL["box_label()"]
    end

    subgraph "Graphviz Entities"
        Circle(("Circle<br/>(Function/Task)"))
        Box["Box<br/>(Data/Key)"]
    end

    DSK --> TGV
    TGV --> TL
    TGV --> BL
    TL --> Circle
    BL --> Box
```

**Sources**: [dask/dot.py:126-203](), [dask/dot.py:240-270]()

---

## Jupyter Integration and Widgets

Dask provides specialized visualizations for Jupyter environments, including HTML representations and SVG diagrams for arrays.

### Array SVG
Dask Arrays implement an `_repr_svg_` method that uses `dask/array/svg.py` to produce a 2D or 3D diagram of the array's chunk structure.

- **svg_2d**: Draws a grid representing the partitions of a 2D array. [dask/array/svg.py:49-85]()
- **svg_3d**: Uses skewed grids to simulate a 3D perspective of chunks. [dask/array/svg.py:88-143]()

**Sources**: [dask/array/svg.py:13-44](), [dask/array/svg.py:208-250]()

### Cytoscape Integration
In addition to Graphviz, Dask supports `ipycytoscape` for interactive graph visualizations in Jupyter. The `cytoscape_graph()` function converts a Dask graph into a JSON format compatible with Cytoscape.

**Sources**: [dask/dot.py:302-348](), [dask/tests/test_dot.py:104-127]()

---

# Page: Development and Testing

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/additional.yml](.github/workflows/additional.yml)
- [.github/workflows/conda.yml](.github/workflows/conda.yml)
- [.github/workflows/pre-commit.yml](.github/workflows/pre-commit.yml)
- [.github/workflows/test-report.yaml](.github/workflows/test-report.yaml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.github/workflows/upstream.yml](.github/workflows/upstream.yml)
- [codecov.yml](codecov.yml)
- [dask/tests/test_docs.py](dask/tests/test_docs.py)
- [docs/source/develop.rst](docs/source/develop.rst)
- [pixi.lock](pixi.lock)
- [pixi.toml](pixi.toml)

</details>



## Purpose and Scope

This document covers the development infrastructure, testing practices, continuous integration (CI) configuration, versioning strategy, and release management for the Dask project. Dask utilizes a modern development stack centered around `pixi` for environment management, `pytest` for testing, and `ruff` for linting.

For detailed technical explanations of specific areas, see the child pages:
- **[Testing Infrastructure](#5.1)**: Explains testing patterns (like `assert_eq`), parametrization, test organization, and how tests validate correctness across collection types.
- **[Versioning and Release Management](#5.2)**: Documents the versioning strategy (`setuptools-scm`), changelog practices, breaking change policies, and the release procedure.

For information about the build system configuration and dependency management, see **[Configuration and Build System](#1.1)**.

## Development Environment

Dask uses [pixi](https://pixi.prefix.dev/) to manage development environments and lock dependencies. This ensures that all developers and CI runners use identical environments.

### Pixi Environments and Tasks
The project defines several environments in `pixi.toml` to test against different Python versions and dependency sets [pixi.toml:182-219]().

| Environment | Purpose |
| :--- | :--- |
| `default` | Standard development environment. |
| `py310` - `py314` | Tests against specific Python versions [pixi.toml:182-213](). |
| `mindeps-*` | Tests against minimum supported versions of dependencies [pixi.toml:36-56](). |
| `nightly` | Tests against upstream development versions of NumPy, Pandas, etc [pixi.toml:220-237](). |
| `py314t` | Experimental free-threading (GIL-less) Python 3.14 support [pixi.toml:214-219](). |

Common development tasks are defined as pixi commands [docs/source/develop.rst:125-168]():
- `pixi run test`: Runs the standard test suite.
- `pixi run test-ci`: Runs tests in parallel with coverage and slow tests.
- `pixi run lint`: Executes linting checks.
- `pixi run doctest`: Validates code examples in documentation.

Sources: [pixi.toml:1-237](), [docs/source/develop.rst:104-168]()

## Testing Infrastructure Overview

Dask employs an extensive unit testing suite to ensure correctness across its various collections (Array, DataFrame, Bag).

### Test Configuration
The primary testing framework is `pytest`. Configuration is managed in `pyproject.toml`, including timeout settings and warning filters [pyproject.toml:148-194](). In CI, the timeout method is dynamically reconfigured from `thread` to `signal` for Unix platforms to ensure more reliable test termination [ .github/workflows/tests.yml:85-88]().

### CI/CD Workflows
Dask uses GitHub Actions for continuous integration.

```mermaid
graph TD
    subgraph "CI Pipeline [.github/workflows/]"
        Push["git push / PR"] --> Lint["Linting (ruff) [pre-commit.yml]"]
        Push --> Build["Conda Build [conda.yml]"]
        Push --> Tests["Test Matrix [tests.yml]"]
    end

    subgraph "Test Matrix Details"
        Tests --> PyVersions["Python 3.10 - 3.14 [tests.yml:32]"]
        Tests --> OS["Ubuntu, Windows, macOS [tests.yml:31]"]
        Tests --> Variants["mindeps, array-expr, spark [tests.yml:40-67]"]
    end

    subgraph "Scheduled Jobs"
        Daily["Daily Cron"] --> Upstream["Upstream CI [upstream.yml]"]
        Daily --> Report["Test Report [test-report.yaml]"]
    end

    Upstream --> Failure["Open Issue on Failure [upstream.yml:53-63]"]
```

Sources: [.github/workflows/tests.yml:1-108](), [.github/workflows/upstream.yml:1-63](), [.github/workflows/pre-commit.yml:1-19]()

## Code Quality and Linting

Dask maintains high code quality standards through automated linting and formatting.

### Tools and Enforcement
- **Ruff**: Acts as the primary linter and import sorter, replacing several older tools [pyproject.toml:96-136]().
- **Black**: Enforces a consistent code style.
- **Mypy**: Performs static type checking, with strict enforcement on specific modules like `dask.order` [pyproject.toml:196-217]().
- **Pre-commit**: Hooks are used to run these checks locally before every commit [.github/workflows/pre-commit.yml:18-19]().

### Documentation Testing
Documentation is treated as code. `test_docs.py` ensures that the list of pixi environments in the development guidelines matches the actual configuration in `pixi.toml` [dask/tests/test_docs.py:16-31]().

Sources: [pyproject.toml:96-217](), [dask/tests/test_docs.py:1-31](), [.github/workflows/pre-commit.yml:1-19]()

## Versioning and Release Management Overview

Dask uses a calendar-based versioning scheme (e.g., `2024.12.0`).

### Automatic Versioning
The project uses `setuptools-scm` to automatically derive version strings from Git tags [pyproject.toml:145-146](). In the development environment via pixi, a placeholder version `2099.0.0` is used to satisfy internal dependencies during builds [pixi.toml:9-11]().

### Release Process
Releases are coordinated with the `distributed` library. The CI system handles the creation of Conda packages and uploads them to the Dask channel upon successful builds on the `main` branch or when tags are pushed [.github/workflows/conda.yml:32-52]().

For a detailed breakdown of release practices, see **[Versioning and Release Management](#5.2)**.

Sources: [pyproject.toml:145-146](), [pixi.toml:9-11](), [.github/workflows/conda.yml:1-52]()

## Code Entity to System Mapping

This diagram maps specific code entities and files to the development and testing systems described above.

```mermaid
graph LR
    subgraph "Environment & Build"
        PIXI["pixi.toml"] -- "Defines" --> ENVS["Environments (py312, mindeps, etc.)"]
        PYPROJ["pyproject.toml"] -- "Configures" --> BUILD["setuptools-scm [pyproject.toml:145]"]
    end

    subgraph "Testing & Quality"
        PYPROJ -- "Rules" --> RUFF["Ruff Linter [pyproject.toml:96]"]
        PYPROJ -- "Settings" --> PYTEST["pytest [pyproject.toml:148]"]
        PRECOMMIT[".pre-commit-config.yaml"] -- "Hooks" --> RUFF
    end

    subgraph "Automation (CI)"
        TEST_YML[".github/workflows/tests.yml"] -- "Runs" --> PIXI_TASK["pixi run test-ci [tests.yml:92]"]
        UPSTREAM_YML[".github/workflows/upstream.yml"] -- "Monitors" --> NIGHTLY["Nightly Deps [upstream.yml:27]"]
    end

    ENVS --> PIXI_TASK
    PYTEST --> PIXI_TASK
```

Sources: [pixi.toml:1-237](), [pyproject.toml:1-217](), [.github/workflows/tests.yml:1-108]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/additional.yml](.github/workflows/additional.yml)
- [.github/workflows/conda.yml](.github/workflows/conda.yml)
- [.github/workflows/pre-commit.yml](.github/workflows/pre-commit.yml)
- [.github/workflows/test-report.yaml](.github/workflows/test-report.yaml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.github/workflows/upstream.yml](.github/workflows/upstream.yml)
- [codecov.yml](codecov.yml)
- [conftest.py](conftest.py)
- [dask/config.py](dask/config.py)
- [dask/dask-schema.yaml](dask/dask-schema.yaml)
- [dask/dask.yaml](dask/dask.yaml)
- [dask/tests/test_config.py](dask/tests/test_config.py)
- [dask/tests/test_docs.py](dask/tests/test_docs.py)
- [docs/source/configuration.rst](docs/source/configuration.rst)
- [docs/source/develop.rst](docs/source/develop.rst)
- [pixi.lock](pixi.lock)
- [pixi.toml](pixi.toml)

</details>



This document explains the testing patterns, utilities, and organization used in Dask's test suite. It focuses on how tests validate correctness across Dask's collection types (DataFrame, Array, Bag) and the common patterns used throughout the codebase.

For information about the release process, see [Versioning and Release Management](5.2).

## 1. Testing Philosophy

Dask's testing strategy is built on the principle that Dask collections should produce identical results to their non-parallel equivalents (pandas DataFrames, NumPy arrays, Python iterables). The test suite validates this invariant across thousands of operations and edge cases. Dask uses `pytest` for its testing framework [docs/source/develop.rst:122-123]().

### Natural Language to Code Entity Space: Collection Validation

The following diagram maps the high-level testing strategy to the specific code entities responsible for validation.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Strategy["Testing Strategy"]
        Inv["Collection Invariant"]
    end

    subgraph "Code Entity Space"
        direction TB
        Pytest["pytest (Test Runner)"]
        AssertEqDF["dask.dataframe.utils.assert_eq"]
        AssertEqArr["dask.array.utils.assert_eq"]
        AssertEqBag["dask.bag.utils.assert_eq"]
        
        DF_Tests["dask/dataframe/tests/"]
        Arr_Tests["dask/array/tests/"]
        Bag_Tests["dask/bag/tests/"]
    end

    Strategy --> Pytest
    Inv --> AssertEqDF
    Inv --> AssertEqArr
    Inv --> AssertEqBag
    
    Pytest --> DF_Tests
    Pytest --> Arr_Tests
    Pytest --> Bag_Tests
    
    DF_Tests -.-> AssertEqDF
    Arr_Tests -.-> AssertEqArr
    Bag_Tests -.-> AssertEqBag
```

Sources: [docs/source/develop.rst:122-123](), [conftest.py:5-7]()

## 2. Core Testing Utilities

### 2.1 The `assert_eq` Pattern

The `assert_eq` function is the primary testing utility in Dask. It compares Dask collections to their pandas/NumPy/Python equivalents after computing the Dask result. To ensure these utilities provide helpful error messages, Dask registers them for `pytest` assertion rewriting in `conftest.py` [conftest.py:5-7]().

**DataFrame assert_eq**

The DataFrame `assert_eq` performing comprehensive checks:
- Computes Dask collections automatically.
- Validates index alignment and column names.
- Compares dtypes across columns.
- Handles special cases like categorical dtypes and nullable integer dtypes.

**Array assert_eq**

Focuses on:
- NumPy array equality (values, shape, dtype).
- Handling of NaN values.
- Chunk alignment validation.

### 2.2 Task Graph and Configuration Validation

Dask includes specialized utilities to validate the underlying task graphs and system configuration.

**Task Spec Comparison**
In `conftest.py`, Dask defines `pytest_assertrepr_compare` to provide detailed diffs when comparing two `dask._task_spec.Task` objects [conftest.py:72-98](). This helps developers debug unexpected changes in the generated task graph.

**Config Testing**
The `dask/config.py` module includes several functions designed for testing purposes:
- `_get_paths()`: Isolated logic to get YAML search locations [dask/config.py:21-25]().
- `canonical_name()`: Ensures consistent key naming (hyphen vs underscore) [dask/config.py:60-67]().
- `collect_yaml()`: Can return the paths of files being collected for verification [dask/config.py:209-211]().

Sources: [conftest.py:5-7](), [conftest.py:72-98](), [dask/config.py:21-25](), [dask/config.py:60-67](), [dask/config.py:209-211]()

## 3. Test Parametrization and Execution

Dask makes extensive use of `pytest` parametrization to test many variations of operations efficiently.

### 3.1 Execution Control

Dask uses custom `pytest` options and hooks to manage long-running or experimental tests:
- `--runslow`: Flag to include tests marked with `@pytest.mark.slow` [conftest.py:58-64]().
- `--runarrayexpr`: Flag to specifically run or skip tests related to the `array-expr` experimental backend [conftest.py:59-67]().
- `pytest_runtest_setup`: A hook that enforces these rules, skipping tests if the appropriate flags are not provided [conftest.py:62-70]().

### 3.2 Developer Workflow

Developers typically run tests using `pixi`, which manages environments and dependencies [docs/source/develop.rst:107-109]().

| Command | Purpose |
|---------|---------|
| `pixi run test` | Run basic test suite [docs/source/develop.rst:125](). |
| `pixi run test-ci` | Run parallel tests with coverage and slow tests [docs/source/develop.rst:135-138](). |
| `pixi run doctest` | Run documentation examples as tests [docs/source/develop.rst:143-145](). |
| `pixi run test-spark` | Run specialty Spark integration tests [docs/source/develop.rst:165-166](). |

Sources: [conftest.py:58-70](), [docs/source/develop.rst:107-166]()

## 4. CI/CD Infrastructure

Dask's CI/CD is primarily hosted on GitHub Actions, using a complex matrix to ensure compatibility across environments.

### 4.1 Test Matrix Strategy

The primary test workflow (`tests.yml`) executes a matrix across multiple dimensions [ .github/workflows/tests.yml:21-67]():
- **Operating Systems**: `ubuntu-latest`, `ubuntu-24.04-arm`, `windows-latest`, `macos-latest`.
- **Python Versions**: 3.10 through 3.14.
- **Environments**: Specific sets of dependencies including `mindeps` (minimum supported versions) for array, dataframe, and distributed components.
- **Experimental**: `test-array-expr` for the new expression-based array backend.

### 4.2 Upstream and Nightly Testing

To detect regressions caused by changes in dependencies (like NumPy or Pandas), Dask runs an `Upstream` workflow daily [ .github/workflows/upstream.yml:1-5](). This workflow:
1. Invalidates the `pixi.lock` file to pull the latest available packages [ .github/workflows/upstream.yml:35-36]().
2. Runs the full test suite [ .github/workflows/upstream.yml:49-51]().
3. Automatically opens or updates a GitHub issue if failures are detected [ .github/workflows/upstream.yml:53-63]().

### 4.3 Build and Report Pipeline

Dask also automates the creation of build artifacts and health reports.

```mermaid
graph LR
    subgraph "CI Pipeline"
        direction TB
        Tests["tests.yml (Unit Tests)"]
        Conda["conda.yml (Build)"]
        Report["test-report.yaml (Analytics)"]
    end

    subgraph "Artifacts & Outputs"
        direction TB
        XML["pytest.xml (Results)"]
        CondaPkg["Conda Package (.tar.bz2)"]
        HTML["test_report.html (Dashboard)"]
    end

    Tests --> XML
    Conda --> CondaPkg
    Report --> HTML
```

- **Conda Build**: Automatically builds and uploads packages to Anaconda Cloud on pushes to the main branch [ .github/workflows/conda.yml:16-52]().
- **Test Reporting**: A scheduled job that generates a long-term (90-day) health report of the test suite, deployed to GitHub Pages [ .github/workflows/test-report.yaml:1-66]().

Sources: [ .github/workflows/tests.yml:21-67](), [ .github/workflows/upstream.yml:1-63](), [ .github/workflows/conda.yml:16-52](), [ .github/workflows/test-report.yaml:1-66]()

## 5. Test Environment Configuration

Dask's behavior during tests is often modified via the configuration system.

- **Async Fallback**: In `conftest.py`, the `admin.async-client-fallback` is set to `sync` for the entire session to ensure consistent behavior with distributed clients [conftest.py:101-106]().
- **Config Search**: Tests validate that Dask correctly merges configuration from YAML files, environment variables, and defaults [dask/config.py:27-39]().
- **Ignored Tests**: `conftest.py` contains a `collect_ignore` list to skip doctests or files that require non-standard dependencies (e.g., `hdfs3`, `s3fs`, `tiledb`) if they are not present [conftest.py:9-55]().

Sources: [conftest.py:9-55](), [conftest.py:101-106](), [dask/config.py:27-39]()

---

# Page: Versioning and Release Management

# Versioning and Release Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/release-drafter.yml](.github/release-drafter.yml)
- [.github/workflows/release-drafter.yml](.github/workflows/release-drafter.yml)
- [.github/workflows/release-publish.yml](.github/workflows/release-publish.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [continuous_integration/recipe/meta.yaml](continuous_integration/recipe/meta.yaml)
- [dask/__init__.py](dask/__init__.py)
- [dask/rewrite.py](dask/rewrite.py)
- [dask/tests/test_rewrite.py](dask/tests/test_rewrite.py)
- [docs/release-procedure.md](docs/release-procedure.md)
- [docs/source/changelog.rst](docs/source/changelog.rst)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/install.rst](docs/source/install.rst)
- [pyproject.toml](pyproject.toml)

</details>



This document describes Dask's versioning strategy, release management practices, and the infrastructure supporting version generation and tracking. It covers the Calendar Versioning (CalVer) scheme, the `setuptools-scm` integration for automated version generation, Python version support policy, dependency versioning constraints, and changelog maintenance practices.

---

## Version Scheme

Dask uses **Calendar Versioning (CalVer)** with the format `YYYY.MM.PATCH`, where:
- `YYYY`: Four-digit year
- `MM`: Month number (1-12)
- `PATCH`: Patch number within the month (0, 1, 2, ...)

Examples from the changelog [docs/source/changelog.rst:10-67]():
- `2026.3.0` - March 2026, first release
- `2026.1.2` - January 2026, third release (patch 2)

This scheme provides clear temporal ordering and indicates the release age.

**Version Generation Workflow**

```mermaid
graph TD
    GIT["Git Repository<br/>Tags (e.g. 2026.3.0)"]
    SCM["setuptools-scm<br/>(tool.setuptools_scm)"]
    PYPROJECT["pyproject.toml<br/>(build-system)"]
    VERSION_FILE["dask/_version.py<br/>(version_file)"]
    BUILD["Build Process<br/>(setuptools.build_meta)"]
    DIST["Distribution Package<br/>(sdist/wheel)"]
    
    GIT --> SCM
    PYPROJECT --> SCM
    SCM --> VERSION_FILE
    VERSION_FILE --> BUILD
    BUILD --> DIST
    
    subgraph "Version Resolution"
        GIT
        SCM
        VERSION_FILE
    end
```

Sources: [pyproject.toml:146-148](), [docs/source/changelog.rst:10-67]()

---

## Version Generation with setuptools-scm

Dask utilizes `setuptools-scm` to derive version strings directly from Git metadata.

### Configuration
The configuration is defined in `pyproject.toml`, specifying the output file for the generated version and the version scheme [pyproject.toml:146-148]():

```toml
[tool.setuptools_scm]
version_file = "dask/_version.py"
version_scheme = "post-release"
```

### Build System Integration
The build system requires `setuptools-scm` as a build dependency [pyproject.toml:1-3]():

```toml
[build-system]
requires = ["setuptools>=80", "setuptools-scm>=9"]
build-backend = "setuptools.build_meta"
```

### Internal Version Access
The package exposes version information through `dask.__version__`. The implementation attempts to import from the generated `_version.py` file [dask/__init__.py:6-12]():

```python
try:
    from dask._version import __commit_id__ as __git_revision__
    from dask._version import __version__
except ImportError:
    __git_revision__ = "unknown"
    __version__ = "unknown"
```

Sources: [pyproject.toml:1-3](), [pyproject.toml:146-148](), [dask/__init__.py:6-12]()

---

## Python Version Support

Dask maintains a rolling window of Python support, targeting recent stable releases and early testing for upcoming versions.

### Current Support
The project currently supports Python 3.10 and later [pyproject.toml:34](). Support is explicitly declared for:
- Python 3.10, 3.11, 3.12, 3.13 [pyproject.toml:23-26]()
- Python 3.14 (experimental/early testing) [pyproject.toml:27]()
- Free Threading (Python 3.14 Unstable) [pyproject.toml:28]()

### Version-Specific Logic
Dependency constraints are sometimes adjusted based on the Python version. For example, `importlib_metadata` is only required for Python versions older than 3.12 [pyproject.toml:45-50]().

Recent releases have introduced specific fixes for Python 3.14, including pickle compatibility [docs/source/changelog.rst:122]() and disabling the GIL in CI [docs/source/changelog.rst:37]().

Sources: [pyproject.toml:23-34](), [pyproject.toml:45-50](), [docs/source/changelog.rst:122]()

---

## Dependency Management

Dask categorizes dependencies into core requirements and optional extras for specific collections or features.

### Core Dependencies
Required for any Dask installation [pyproject.toml:35-51]():

| Dependency | Min Version | Purpose |
|------------|-------------|---------|
| `click` | 8.1 | CLI interface [dask/__main__.py:89]() |
| `cloudpickle`| 3.0.0 | Serialization |
| `fsspec` | 2021.09.0 | Filesystem abstraction |
| `packaging` | 20.0 | Version handling |
| `partd` | 1.4.0 | Key-value byte store |
| `pyyaml` | 5.4.1 | Configuration |
| `toolz` | 0.12.0 | Functional utilities |

### Optional Dependencies (Extras)
Features are organized into optional groups [pyproject.toml:54-73]():
- `array`: Requires `numpy >= 1.24`.
- `dataframe`: Requires `dask[array]`, `pandas >= 2.0`, and `pyarrow >= 16.0`.
- `distributed`: Requires a synchronized version of `distributed` (e.g., `distributed >= 2026.3.0,<2026.3.1`).
- `diagnostics`: Requires `bokeh >= 3.1.0` and `jinja2 >= 2.10.3`.

### Distributed Synchronization
Dask and `distributed` releases are tightly coupled. The `distributed` extra usually enforces a narrow version range to ensure compatibility between the scheduler, workers, and client [pyproject.toml:63]().

Sources: [pyproject.toml:35-73](), [docs/source/changelog.rst:73]()

---

## Release Procedure

The release process involves coordination across repositories and automated publishing.

### Pre-Release Steps
1. **Changelog Update**: Update `docs/source/changelog.rst` using Git log scripts to collect PRs since the last tag [docs/release-procedure.md:12-15]().
2. **Version Pinning**: Update the `distributed` version in `dask/pyproject.toml` and vice versa [docs/release-procedure.md:26-30]().
3. **Tagging**: Commit changes and create a signed Git tag following the `YYYY.M.X` format [docs/release-procedure.md:34-38]().

### Publishing Workflow
1. **PyPI**: Build and upload the source distribution and wheel [docs/release-procedure.md:47-50]().
2. **GitHub**: Pushing tags triggers the `Release Publisher` workflow [ .github/workflows/release-publish.yml:1-34]().
3. **Conda-Forge**: Update feedstocks for `dask-core`, `distributed`, and `dask` [docs/release-procedure.md:52-89]().

**Release Automation Entities**

```mermaid
graph LR
    TAG["Git Tag<br/>(v2026.3.0)"]
    RD["Release Drafter<br/>(release-drafter.yml)"]
    RP["Release Publisher<br/>(release-publish.yml)"]
    GH_REL["GitHub Release<br/>(Draft/Published)"]
    PYPI["PyPI<br/>(twine upload)"]

    TAG --> RP
    RP --> GH_REL
    RD --> GH_REL
    GH_REL -.->|Reflects| PYPI
```

Sources: [docs/release-procedure.md:5-50](), [.github/workflows/release-publish.yml:1-34]()

---

## Changelog and Breaking Changes

The changelog tracks highlights, breaking changes, and detailed PR lists.

### Breaking Changes and Deprecations
Dask uses the changelog to signal significant API shifts. Recent examples include:
- **Zarr API Changes**: Renaming `**kwargs` to `**zarr_array_kwargs` in `to_zarr` and removing `read_kwargs` [docs/source/changelog.rst:74-88]().
- **Dependency Bumps**: Minimum version increases for `scipy`, `h5py`, and `pyarrow` are documented as highlights or additional changes [docs/source/changelog.rst:30, 63, 73, 93]().
- **Removal of Compatibility Layers**: Removing obsolete code like `dask._compatibility.entry_points` [docs/source/changelog.rst:123]().

### Automated Drafting
The `Release Drafter` workflow automatically categorizes PRs into a draft release on GitHub as they are merged into `main` [.github/workflows/release-drafter.yml:1-33]().

Sources: [docs/source/changelog.rst:73-96](), [.github/workflows/release-drafter.yml:1-33]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [continuous_integration/recipe/meta.yaml](continuous_integration/recipe/meta.yaml)
- [dask/_task_spec.py](dask/_task_spec.py)
- [dask/array/__init__.py](dask/array/__init__.py)
- [dask/array/core.py](dask/array/core.py)
- [dask/array/tests/test_array_core.py](dask/array/tests/test_array_core.py)
- [dask/array/tests/test_atop.py](dask/array/tests/test_atop.py)
- [dask/bag/__init__.py](dask/bag/__init__.py)
- [dask/bag/core.py](dask/bag/core.py)
- [dask/bag/tests/test_bag.py](dask/bag/tests/test_bag.py)
- [dask/base.py](dask/base.py)
- [dask/blockwise.py](dask/blockwise.py)
- [dask/dataframe/_compat.py](dask/dataframe/_compat.py)
- [dask/dataframe/core.py](dask/dataframe/core.py)
- [dask/dataframe/dask_expr/io/tests/test_delayed.py](dask/dataframe/dask_expr/io/tests/test_delayed.py)
- [dask/dataframe/groupby.py](dask/dataframe/groupby.py)
- [dask/dataframe/methods.py](dask/dataframe/methods.py)
- [dask/dataframe/multi.py](dask/dataframe/multi.py)
- [dask/dataframe/shuffle.py](dask/dataframe/shuffle.py)
- [dask/dataframe/tests/test_arithmetics_reduction.py](dask/dataframe/tests/test_arithmetics_reduction.py)
- [dask/dataframe/tests/test_dataframe.py](dask/dataframe/tests/test_dataframe.py)
- [dask/dataframe/tests/test_groupby.py](dask/dataframe/tests/test_groupby.py)
- [dask/dataframe/tests/test_merge_column_and_index.py](dask/dataframe/tests/test_merge_column_and_index.py)
- [dask/dataframe/tests/test_multi.py](dask/dataframe/tests/test_multi.py)
- [dask/dataframe/tests/test_shuffle.py](dask/dataframe/tests/test_shuffle.py)
- [dask/dataframe/tests/test_utils_dataframe.py](dask/dataframe/tests/test_utils_dataframe.py)
- [dask/dataframe/utils.py](dask/dataframe/utils.py)
- [dask/delayed.py](dask/delayed.py)
- [dask/highlevelgraph.py](dask/highlevelgraph.py)
- [dask/optimization.py](dask/optimization.py)
- [dask/rewrite.py](dask/rewrite.py)
- [dask/tests/test_base.py](dask/tests/test_base.py)
- [dask/tests/test_delayed.py](dask/tests/test_delayed.py)
- [dask/tests/test_distributed.py](dask/tests/test_distributed.py)
- [dask/tests/test_highgraph.py](dask/tests/test_highgraph.py)
- [dask/tests/test_optimization.py](dask/tests/test_optimization.py)
- [dask/tests/test_rewrite.py](dask/tests/test_rewrite.py)
- [dask/tests/test_task_spec.py](dask/tests/test_task_spec.py)
- [dask/tests/test_utils.py](dask/tests/test_utils.py)
- [dask/utils.py](dask/utils.py)
- [docs/source/changelog.rst](docs/source/changelog.rst)
- [pyproject.toml](pyproject.toml)

</details>



This glossary defines core terms, jargon, and architectural concepts used within the Dask codebase. It is intended for onboarding engineers to bridge the gap between high-level concepts and specific code entities.

## Core Execution Engine Concepts

### Task Graph
A Directed Acyclic Graph (DAG) representing a computation. In Dask, this is often represented as a dictionary-like object where keys are task names and values are tuples containing functions and their arguments (which can be other keys).
*   **Implementation**: Traditionally a dictionary; evolved into `HighLevelGraph` for better optimization.
*   **Code Pointers**: [dask/highlevelgraph.py:1-50](), [dask/core.py:1-30]()
*   **Key Class**: `HighLevelGraph` [dask/highlevelgraph.py:69]()

### Layer
A component of a `HighLevelGraph` representing a single high-level operation (e.g., a `map_blocks` on an array). Layers allow Dask to perform optimizations like fusion without materializing the full task graph dictionary.
*   **MaterializedLayer**: A layer where the task dictionary is explicitly defined [dask/highlevelgraph.py:69]().
*   **Blockwise Layer**: A layer representing an N-dimensional grid operation, optimized for performance [dask/layers.py:67]().

### Scheduler
The engine that executes a task graph. Dask supports multiple schedulers: `threads`, `processes`, `sync` (synchronous), and `distributed`.
*   **Default Schedulers**: Defined in `dask.base.named_schedulers` [dask/base.py:12]().
*   **Code Pointers**: [dask/base.py:55-65](), [dask/local.py:1-20]()

### Tokenization
The process of generating unique, deterministic identifiers for Dask objects based on their state and dependencies. This ensures that the same computation results in the same task keys.
*   **Function**: `tokenize` [dask/base.py:68](), [dask/utils.py:62]()

---

## Data Collection Concepts

### Partition / Chunk
The fundamental unit of data in Dask. 
*   **DataFrame**: Data is split into `partitions`, each being a Pandas DataFrame [dask/dataframe/core.py:35-54]().
*   **Array**: Data is split into `chunks`, each being a NumPy-like array [dask/array/core.py:37-39]().

### Metadata (`_meta`)
A small, empty version of the underlying data (e.g., an empty Pandas DataFrame or a zero-length NumPy array) used to propagate dtypes and column names through the graph without computing data.
*   **Code Pointers**: `make_meta` [dask/dataframe/utils.py:45](), `compute_meta` [dask/array/utils.py:52]()

### Divisions
In Dask DataFrames, `divisions` define the index boundaries of each partition. If divisions are known, operations like `loc` can be optimized to only look at relevant partitions.
*   **Validation**: `valid_divisions` [dask/dataframe/utils.py:25]()
*   **Mapping**: `_get_divisions_map_partitions` [dask/dataframe/core.py:63-89]()

---

## System Architecture Diagrams

### From Collection to Result
This diagram illustrates how a user-facing collection call (like `.sum()`) transforms into a result via the `HighLevelGraph` and `Scheduler`.

```mermaid
graph TD
    UserCode["User Collection (dd.DataFrame/da.Array)"] -- "Call .compute()" --> Base["dask.base.compute()"]
    Base -- "Extract Graph" --> HLG["HighLevelGraph [dask.highlevelgraph]"]
    HLG -- "Optimize" --> Opt["optimize() [dask.optimization]"]
    Opt -- "Task Graph" --> Sched["Scheduler (e.g., dask.local.get_async)"]
    Sched -- "Execute Tasks" --> Workers["Workers/Threads"]
    Workers -- "Result" --> UserCode
```
**Sources**: [dask/base.py:55-65](), [dask/highlevelgraph.py:69](), [dask/core.py:11-30]()

### DataFrame Aggregation Pattern (Chunk-Combine-Aggregate)
Dask uses a multi-stage pattern for reductions like `sum` or `mean` to minimize data transfer.

```mermaid
graph TD
    subgraph Partitions
        P1["Partition 0 (pd.DataFrame)"]
        P2["Partition 1 (pd.DataFrame)"]
    end

    P1 --> C1["chunk() [dask.dataframe.groupby]"]
    P2 --> C2["chunk() [dask.dataframe.groupby]"]

    C1 --> COMB["combine()"]
    C2 --> COMB

    COMB --> AGG["agg() / finalize()"]
    AGG --> Res["Final Result (pd.Series/Scalar)"]
```
**Sources**: [dask/dataframe/groupby.py:197-220](), [dask/dataframe/core.py:163-200]()

---

## Technical Terms & Code Entities

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Blockwise** | A primitive for applying a function across multiple arrays with matching dimensions. | `dask.blockwise.blockwise` [dask/blockwise.py:65]() |
| **Delayed** | A decorator/class that wraps any Python function to make it lazy. | `dask.delayed.Delayed` [dask/delayed.py:68]() |
| **Bag** | A collection for unordered data, often used for initial processing of logs or JSON. | `dask.bag.core.Bag` [dask/bag/core.py:24]() |
| **Fusion** | An optimization that combines multiple task graph nodes into a single node to reduce overhead. | `fuse_linear_task_spec` [dask/bag/core.py:49]() |
| **Map Partitions** | The core method for applying a function to every partition of a Dask collection. | `map_partitions` [dask/dataframe/core.py:63]() |
| **Rechunking** | The process of changing the chunk boundaries of a Dask Array. | `plan_rechunk` [dask/array/core.py:178]() |
| **Shuffling** | Redistributing data between partitions, usually required for `set_index` or `merge`. | `dask.dataframe.shuffle` [dask/dataframe/shuffle.py:1]() |

---

## Infrastructure and Configuration

### Configuration System
Dask uses a global configuration dictionary that can be overridden by environment variables or YAML files.
*   **Access**: `dask.config` [dask/utils.py:30]()
*   **Usage**: [dask/dataframe/core.py:32](), [dask/array/core.py:35]()

### Build and Dependency Management
The project uses `setuptools` with `pyproject.toml` for metadata and dependency definitions.
*   **Build System**: `setuptools.build_meta` [pyproject.toml:1-4]()
*   **Python Support**: `>=3.10` [pyproject.toml:34]()
*   **Core Dependencies**: `click`, `cloudpickle`, `fsspec`, `toolz`, `partd` [pyproject.toml:35-51]()

**Sources**: [pyproject.toml:1-80](), [dask/utils.py:1-45]()